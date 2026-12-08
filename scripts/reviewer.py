#!/usr/bin/env python3
"""Stateless mechanics for model-assisted case review; no model or network calls."""
import argparse
import copy
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = '1.0.0'
EXPECTED_RUBRIC_SHA256 = '00f2cf60ab8be414fc6c4466fccf3dc0e66fcaa04be18cf60dd31ca34609f1e9'
LEGACY_RUBRIC_SHA256 = '2fcb192e3f180d4496761e3f0d38b96978a568ca3eeff710e11ab461d3fc2267'

class ReviewError(ValueError):
    def __init__(self, code, message, path=''):
        super().__init__(message)
        self.code, self.path = code, path


def require(condition, code, message, path=''):
    if not condition:
        raise ReviewError(code, message, path)


def load_json(path):
    # newline='' preserves CRLF in JSON strings and rejects duplicate object keys.
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'duplicate_key', 'Duplicate JSON object key.')
            result[key] = value
        return result
    with open(path, encoding='utf-8', newline='') as stream:
        return json.load(stream, object_pairs_hook=pairs,
                         parse_constant=lambda _: (_ for _ in ()).throw(
                             ReviewError('nonfinite_number', 'Nonfinite numbers are forbidden.')))


def validate_schema(name, value):
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        raise ReviewError('dependency_missing', 'Install requirements.txt before evaluation.')
    schema = load_json(ROOT / 'schemas/contracts.schema.json')
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator({'$ref': '#/$defs/' + name, '$defs': schema['$defs']})
    errors = sorted(validator.iter_errors(value), key=lambda e: str(list(e.path)))
    if errors:
        error = errors[0]
        # Do not echo candidate content into validation errors.
        raise ReviewError('schema_invalid', 'Value violates the ' + str(error.validator) + ' constraint.',
                          '/' + '/'.join(str(p) for p in error.path))


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode('utf-8')).hexdigest()


def rubric(version=None):
    raw = (ROOT / 'references/rubric.json').read_bytes()
    require(hashlib.sha256(raw).hexdigest() == EXPECTED_RUBRIC_SHA256,
            'rubric_integrity', 'Canonical rubric differs from the approved release.')
    source = json.loads(raw)
    if version is None or version == source['version']:
        return source
    require(version == '1.0.0', 'rubric_version', 'Unsupported rubric version; use its frozen runtime.')
    # Replay the published 1.0.0 contexts without duplicating unchanged anchors.
    # The pinned byte digest rejects compatibility if any other rubric content changes.
    source['version'] = '1.0.0'
    for criterion in source['criteria']:
        if criterion['id'] == 'assignment_alignment': criterion['weight'] = 15
        elif criterion['id'] == 'strategic_judgment': criterion['weight'] = 25
    require(rubric_digest(source) == LEGACY_RUBRIC_SHA256,
            'rubric_integrity', 'Historical rubric reconstruction differs from the approved release.')
    return source


def rubric_digest(source):
    return hashlib.sha256((json.dumps(source, ensure_ascii=False, indent=2) + '\n').encode('utf-8')).hexdigest()


def counts(text):
    return {'characters': len(text), 'words': len(text.split())}


def number(value):
    return int(value) if value == value.to_integral_value() else float(value)


def interpret(score):
    score = Decimal(str(score))
    require(score.is_finite() and 0 <= score <= 100, 'invalid_score', 'Score must be between 0 and 100.')
    return next(b['id'] for b in reversed(rubric()['bands']) if score >= b['minimum'])


def score_ratings(weights, ratings):
    criteria = [c['id'] for c in rubric()['criteria']]
    require(set(weights) == set(criteria) == set(ratings), 'criterion_ids', 'Exactly the six canonical criteria are required.')
    require(all(type(v) in (int, float) and Decimal(str(v)).is_finite() and 0 <= v <= 100 for v in weights.values()),
            'invalid_weights', 'Weights must be finite nonnegative numbers.')
    require(sum(Decimal(str(v)) for v in weights.values()) == 100, 'weight_total', 'Weights must total exactly 100.')
    require(all(type(v) is int and 0 <= v <= 5 for v in ratings.values()), 'invalid_rating', 'Ratings must be integers from 0 to 5.')
    values = {k: Decimal(str(weights[k])) * ratings[k] / 5 for k in criteria}
    total = sum(values.values())
    return values, total, interpret(total)


def prepare(request, profile=None, *, rubric_version=None):
    validate_schema('input', request)
    profile = copy.deepcopy(profile if profile is not None else {'requirements': []})
    validate_schema('profile', profile)
    require(request['assignment'].strip() and request['submission'].strip(), 'empty_input', 'Assignment and submission must contain text.')
    require(not any(0xD800 <= ord(c) <= 0xDFFF for c in request['assignment'] + request['submission']),
            'invalid_unicode', 'Input must contain valid Unicode scalar values.')
    config = request.get('configuration', {})
    for name in ('max_characters', 'max_words'):
        if name in config:
            require(type(config[name]) is int, 'invalid_limit', 'Limits must be nonnegative integers.', '/configuration/' + name)
    source = rubric(rubric_version)
    weights = copy.deepcopy(config.get('weights', {c['id']: c['weight'] for c in source['criteria']}))
    score_ratings(weights, {c['id']: 0 for c in source['criteria']})
    requirements = []
    for item in config.get('requirements', []):
        requirements.append(dict(item, source='configuration', source_quote=None))
    for item in profile['requirements']:
        require(item['source_quote'] in request['assignment'], 'unsupported_requirement', 'Extracted requirements need an exact assignment quotation.')
        requirements.append(dict(item, source='assignment'))
    for item in requirements:
        require((item['kind'] == 'semantic' and item['limit'] is None) or
                (item['kind'] != 'semantic' and type(item['limit']) is int),
                'requirement_kind', 'Semantic requirements have null limits; count requirements have integer limits.')
    for unit in ('characters', 'words'):
        limits = [r['limit'] for r in requirements if r['kind'] == unit]
        if 'max_' + unit in config:
            limits.append(config['max_' + unit])
        require(len(set(limits)) <= 1, 'conflicting_limits', 'Conflicting explicit count limits must be resolved before evaluation.')
    ids = [r['id'] for r in requirements]
    require(len(ids) == len(set(ids)), 'duplicate_requirement', 'Requirement IDs must be unique across configuration and extraction.')
    context = dict(status='prepared', schema_version=SCHEMA_VERSION, rubric_version=source['version'],
                   rubric_sha256=rubric_digest(source), input=copy.deepcopy(request), profile=profile,
                   weights=weights, requirements=requirements, counts=counts(request['submission']))
    context['context_id'] = digest(context)
    validate_schema('context', context)
    return context


def verified_context(context):
    validate_schema('context', context)
    expected = prepare(context['input'], context['profile'], rubric_version=context['rubric_version'])
    require(context == expected, 'context_changed', 'Prepared context is inconsistent; restart evaluation from original inputs.')
    return expected


def check_evidence(evidence, submission):
    for quote in evidence:
        require(quote.strip() and quote in submission, 'unsupported_evidence', 'Evidence must be a nonempty exact quotation from the original submission.')


def finalize(context, draft):
    context = verified_context(context)
    validate_schema('draft', draft)
    require(draft['context_id'] == context['context_id'], 'context_changed', 'Draft does not match the prepared context.')
    config = context['input'].get('configuration', {})
    fallback = draft['submission_language'] if draft['submission_language'] != 'und' else draft['assignment_language']
    language = config.get('output_language', fallback)
    require(language in ('en', 'es'), 'language_indeterminate', 'Specify en or es when both input languages are indeterminate.')
    require(draft['language'] == language, 'language_precedence', 'Output language violates language precedence.')
    submission = context['input']['submission']
    semantic = {s['id']: s for s in draft['semantic_compliance']}
    require(len(semantic) == len(draft['semantic_compliance']) and set(semantic) == {r['id'] for r in context['requirements'] if r['kind'] == 'semantic'},
            'requirement_ids', 'Semantic results must match the frozen requirement IDs exactly.')
    results = []
    for name, unit in [('max_characters', 'characters'), ('max_words', 'words')]:
        if name in config and not any(r['kind'] == unit for r in context['requirements']):
            actual, limit = context['counts'][unit], config[name]
            results.append(dict(id='limit.' + unit, finding_id='compliance.limit.' + unit,
                                description=labels(language)[unit], essential=False, method='deterministic',
                                status='pass' if actual <= limit else 'fail',
                                justification=labels(language)['count_rule'], evidence=[], actual=actual, limit=limit))
    for req in context['requirements']:
        if req['kind'] == 'semantic':
            item = semantic[req['id']]
            check_evidence(item['evidence'], submission)
            method, actual, limit = 'model_assisted', None, None
        else:
            method, actual, limit = 'deterministic', context['counts'][req['kind']], req['limit']
            item = dict(id=req['id'], status='pass' if actual <= limit else 'fail',
                        justification=labels(language)['count_rule'], evidence=[])
        results.append(dict(item, finding_id='compliance.' + req['id'], description=req['description'],
                            essential=req['essential'], method=method, actual=actual, limit=limit))
    missing = [r['id'] for r in results if r['status'] == 'fail']
    essential = [r['finding_id'] for r in results if r['essential'] and r['status'] == 'fail']
    entries = {c['id']: c for c in draft['criteria']}
    require(len(entries) == 6, 'criterion_ids', 'Each criterion must occur once.')
    ratings = {k: c['rating'] for k, c in entries.items()}
    values, total, interpretation = score_ratings(context['weights'], ratings)
    require(not essential or ratings['assignment_alignment'] <= 2, 'alignment_cap', 'Missing essential requirements cap assignment alignment at 2.')
    criteria = []
    for definition in rubric()['criteria']:
        key = definition['id']
        entry = entries[key]
        check_evidence(entry['evidence'], submission)
        require(entry['rating'] == 0 or entry['evidence'], 'evidence_required', 'Positive ratings require supporting submission quotations.')
        criteria.append(dict(entry, finding_id='competency.' + key, weight=context['weights'][key],
                             weighted_contribution=number(values[key]),
                             improvement_opportunity=number(Decimal(str(context['weights'][key])) - values[key])))
    narrative = dict(draft['narrative'], finding_id='narrative.structure')
    changed = narrative['structural_change_warranted']
    require(changed == (narrative['current_structure'] != narrative['recommended_structure']),
            'narrative_consistency', 'A structural change must match a different recommended structure.')
    require(not changed or narrative['material_finding'], 'narrative_materiality', 'Structural recommendations must have material benefit.')
    findings = {r['finding_id']: (0, Decimal(0), i) for i, r in enumerate(results) if r['status'] == 'fail'}
    findings.update({c['finding_id']: (1, -Decimal(str(c['improvement_opportunity'])), i)
                     for i, c in enumerate(criteria) if c['material_finding'] and c['improvement_opportunity'] > 0})
    if narrative['material_finding']:
        findings['narrative.structure'] = (2, Decimal(0), 0)
    withheld = copy.deepcopy(draft.get('withheld_guidance', []))
    withheld_refs = set()
    for item in withheld:
        ref = item['finding_id']
        require(ref in findings, 'finding_reference', 'Withheld guidance must reference an existing actionable finding.')
        require(ref not in withheld_refs, 'duplicate_feedback', 'Each withheld finding must occur once.')
        require(bool(item['reason'].strip()), 'feedback_consistency', 'Explain why guidance for this finding is not materially useful.')
        withheld_refs.add(ref)
    eligible = {ref: priority for ref, priority in findings.items() if ref not in withheld_refs}
    recs = copy.deepcopy(draft['recommendations'])
    groups, used_refs = set(), set()
    for rec in recs:
        refs = rec['references']
        require(len(set(refs)) == len(refs) and all(r in findings for r in refs),
                'finding_reference', 'Recommendations must reference existing actionable findings.')
        require(not withheld_refs.intersection(refs), 'feedback_consistency', 'A finding cannot have both recommended and withheld guidance.')
        require(rec['deduplication_key'] not in groups and not used_refs.intersection(refs),
                'duplicate_feedback', 'Merge recommendations that overlap in findings or subject.')
        groups.add(rec['deduplication_key']); used_refs.update(refs)
    require(not changed or 'narrative.structure' in used_refs, 'unbudgeted_narrative', 'A structural change must count toward the maximum three recommendations.')
    # No hidden recommendation may be placed in the narrative rationale or summary.
    recs.sort(key=lambda rec: min(findings[r] for r in rec['references']))
    if recs:
        lowest_selected = max(min(findings[r][:2] for r in rec['references']) for rec in recs)
        require(not any(priority[:2] < lowest_selected for ref, priority in eligible.items() if ref not in used_refs),
                'feedback_priority', 'Address higher-priority material findings before lower-priority guidance.')
    require(bool(recs) == (draft['no_improvement_reason'] is None), 'feedback_consistency', 'Provide a no-improvement reason only when recommendations are empty.')
    if not recs:
        require(not eligible, 'feedback_consistency', 'Explain withheld guidance for each finding without a materially useful recommendation.')
        require(bool(draft['no_improvement_reason'].strip()), 'feedback_consistency', 'Explain why no meaningful improvement is warranted.')
    for sentence in draft['summary_sentences']:
        require('\n' not in sentence and not re.search(r'[.!?](?:["”\']*)\s+\S', sentence),
                'summary_sentences', 'Use one sentence per summary item; avoid dotted abbreviations.')
    report = dict(status='ok', schema_version=SCHEMA_VERSION, context_id=context['context_id'], language=language,
                  language_basis=dict(submission=draft['submission_language'], assignment=draft['assignment_language']),
                  A=dict(status='fail' if missing else 'pass', counts=context['counts'], requirements=results, missing_requirements=missing),
                  B=dict(rubric_version=context['rubric_version'], rubric_sha256=context['rubric_sha256'], overall_score=number(total),
                         interpretation=interpretation, criteria=criteria,
                         caps=[dict(criterion_id='assignment_alignment', maximum=2, references=essential)] if essential else []),
                  C=narrative, D=dict(summary_sentences=draft['summary_sentences'], recommendations=recs,
                                     no_improvement_reason=draft['no_improvement_reason'], withheld_guidance=withheld))
    validate_schema('assessment', report)
    return report


def validate_report(context, report):
    validate_schema('assessment', report)
    def select(item, keys): return {k: item[k] for k in keys}
    draft = dict(context_id=report['context_id'], language=report['language'],
                 submission_language=report['language_basis']['submission'], assignment_language=report['language_basis']['assignment'],
                 semantic_compliance=[select(r, ('id', 'status', 'justification', 'evidence')) for r in report['A']['requirements'] if r['method'] == 'model_assisted'],
                 criteria=[select(c, ('id', 'rating', 'justification', 'evidence', 'material_finding')) for c in report['B']['criteria']],
                 narrative=select(report['C'], ('current_structure', 'recommended_structure', 'structural_change_warranted', 'rationale', 'material_finding')),
                 **report['D'])
    require(report == finalize(context, draft), 'report_inconsistent', 'Report differs from its validated deterministic reconstruction.')
    return report


def labels(language):
    if language == 'es':
        return dict(A='A. Validación de cumplimiento', B='B. Evaluación de competencias', C='C. Evaluación narrativa', D='D. Evaluación final',
                    characters='Caracteres', words='Palabras', count_rule='El recuento debe ser menor o igual al límite.', pass_='Cumple', fail='No cumple',
                    none='Ninguno', missing='Requisitos incumplidos', criterion='Criterio', rating='Valoración', weight='Peso', contribution='Contribución',
                    current='Estructura actual', recommended='Estructura recomendada', change='Cambio justificado', yes='Sí', no='No',
                    deterministic='Determinista', model_assisted='Asistido por modelo', evidence='Evidencia', cap='Límite de valoración',
                    rubric='Rúbrica', score='Puntuación', headroom='Margen disponible', limit='Límite', actual='Recuento', references='Referencias', withheld='Sin recomendación de mejora')
    return dict(A='A. Compliance validation', B='B. Competency assessment', C='C. Narrative assessment', D='D. Final assessment',
                characters='Characters', words='Words', count_rule='Observed count must be at or below the limit.', pass_='Pass', fail='Fail',
                none='None', missing='Unmet requirements', criterion='Criterion', rating='Rating', weight='Weight', contribution='Contribution',
                current='Current structure', recommended='Recommended structure', change='Change warranted', yes='Yes', no='No',
                deterministic='Deterministic', model_assisted='Model-assisted', evidence='Evidence', cap='Rating cap',
                rubric='Rubric', score='Score', headroom='Available headroom', limit='Limit', actual='Observed', references='References', withheld='Guidance withheld')


def render(context, report):
    validate_report(context, report)
    lang = report['language']; l = labels(lang)
    def safe(text):
        # Keep untrusted quotations literal, including HTML and Markdown links.
        text = str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return re.sub(r'([\\`*_{}\[\]()#+.!|~-])', r'\\\1', text).replace('\n', ' ⏎ ').replace('\r', ' ␍ ')
    def status(value): return l['pass_'] if value == 'pass' else l['fail']
    quotations = {}
    for item in report['A']['requirements'] + report['B']['criteria']:
        for quote in item['evidence']:
            if quote not in quotations:
                quotations[quote] = 'E' + str(len(quotations) + 1)
    def evidence_refs(item):
        return (' [' + ', '.join(quotations[q] for q in item['evidence']) + ']') if item['evidence'] else ''
    lines = ['## ' + l['A'], '', status(report['A']['status']), '',
             '{}: {} · {}: {}'.format(l['characters'], report['A']['counts']['characters'], l['words'], report['A']['counts']['words']), '']
    for req in report['A']['requirements']:
        detail = ('; {}: {}; {}: {}'.format(l['actual'], req['actual'], l['limit'], req['limit'])) if req['limit'] is not None else ''
        lines.append('- [{}] {} — {} ({}){}: {}'.format(req['finding_id'], safe(req['description']), status(req['status']), l[req['method']], detail, safe(req['justification']) + evidence_refs(req)))
    lines += ['', l['missing'] + ': ' + (', '.join(report['A']['missing_requirements']) or l['none']), '', '## ' + l['B'], '']
    definitions = {c['id']: c for c in rubric()['criteria']}
    band = next(b for b in rubric()['bands'] if b['id'] == report['B']['interpretation'])
    lines += ['{} {} · {}: {}/100 — {}'.format(l['rubric'], report['B']['rubric_version'], l['score'], report['B']['overall_score'], band['label'][lang]), '',
              '| {} | {} | {} | {} |'.format(l['criterion'], l['rating'], l['weight'], l['contribution']), '|---|---:|---:|---:|']
    for c in report['B']['criteria']:
        lines.append('| {} | {}/5 | {}% | {} |'.format(definitions[c['id']]['label'][lang], c['rating'], c['weight'], c['weighted_contribution']))
    lines.append('')
    for c in report['B']['criteria']:
        lines.append('- [{}] {} ({}: {}).'.format(c['finding_id'], safe(c['justification']) + evidence_refs(c), l['headroom'], c['improvement_opportunity']))

    for cap in report['B']['caps']:
        lines += ['', '{}: {} ≤ 2/5 ({})'.format(l['cap'], definitions[cap['criterion_id']]['label'][lang], ', '.join(cap['references']))]
    if quotations:
        lines += ['', '**' + l['evidence'] + '**', '']
        for quote, ident in quotations.items():
            lines.append('- [' + ident + '] “' + safe(quote) + '”')
    n = report['C']
    def structure(key):
        return {'star':'STAR','car':'CAR','prep':'PREP','hybrid':'Híbrida' if lang=='es' else 'Hybrid','unstructured':'Sin estructura predefinida' if lang=='es' else 'Unstructured'}[key]
    lines += ['', '## ' + l['C'], '', '{}: {} · {}: {} · {}: {}'.format(l['current'], structure(n['current_structure']), l['recommended'], structure(n['recommended_structure']), l['change'], l['yes'] if n['structural_change_warranted'] else l['no']),
              '', '[narrative.structure] ' + safe(n['rationale']), '', '## ' + l['D'], '', ' '.join(safe(s) for s in report['D']['summary_sentences']), '']
    for i, rec in enumerate(report['D']['recommendations'], 1):
        lines.append('{}. {} ({}: {})'.format(i, safe(rec['text']), l['references'], ', '.join(rec['references'])))
    for item in report['D']['withheld_guidance']:
        lines.append('{} [{}]: {}'.format(l['withheld'], item['finding_id'], safe(item['reason'])))
    if not report['D']['recommendations']: lines.append(safe(report['D']['no_improvement_reason']))
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['prepare', 'finalize', 'validate', 'render'])
    parser.add_argument('source', help='Input JSON for prepare; prepared context JSON otherwise')
    parser.add_argument('artifact', nargs='?', help='Draft or report JSON')
    parser.add_argument('--profile', help='Assignment requirements extracted before scoring')
    args = parser.parse_args()
    try:
        source = load_json(args.source)
        if args.command == 'prepare':
            result = prepare(source, load_json(args.profile) if args.profile else None)
        else:
            require(args.artifact is not None, 'missing_artifact', 'This command requires a draft or report JSON.')
            artifact = load_json(args.artifact)
            if args.command == 'finalize': result = finalize(source, artifact)
            elif args.command == 'validate': result = validate_report(source, artifact)
            else:
                sys.stdout.write(render(source, artifact)); return 0
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        return 0
    except (ReviewError, OSError, ValueError, TypeError, KeyError) as exc:
        result = {'status': 'validation_error', 'errors': [{'code': getattr(exc, 'code', 'invalid_input'),
                   'path': getattr(exc, 'path', ''), 'message': str(exc) if isinstance(exc, ReviewError) else 'Input could not be read or processed.'}]}
        # The error envelope remains available even if jsonschema is unavailable.
        print(json.dumps(result, ensure_ascii=False)); return 2

if __name__ == '__main__':
    sys.exit(main())
