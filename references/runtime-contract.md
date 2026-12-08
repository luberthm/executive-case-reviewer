# Runtime contract — 1.0.0

Requires Python 3.9+ and `requirements.txt`. All paths in commands below are relative to the skill directory. The consuming agent provides input files in its own appropriate temporary workspace; the helpers only read files and write stdout. Do not use this repository for real candidate artifacts. None of these CLI commands invokes an LLM.

## Input and assignment profile

`schemas/contracts.schema.json` uses JSON Schema Draft 2020-12. Its root accepts either an assessment or a validation error. Named `$defs` define `input`, `profile`, `context`, `draft`, `assessment`, and `error`; Python helpers validate each at its boundary. Unknown fields are rejected.

Input:

```json
{"assignment":"Describe an initiative and its achieved outcome.","submission":"Original text here.","configuration":{"output_language":"en","max_words":100}}
```

### Materializing parameters

Apply the [parameters, defaults and methodology](evaluation-rules.md#parameters-defaults-and-methodology) before `prepare`. Preserve original assignment and submission text; include general instructions alongside the case question or encode their explicit requirements in configuration without duplication. The agent resolves semantic defaults; the helper only validates supplied data.

Set `configuration.max_characters` to the effective character maximum unless it already occurs as a configured count requirement or extracted profile requirement. For company/year not already required or explicitly waived, add semantic configuration requirements with IDs `default_company` and `default_year`, localized descriptions, `essential: false`, `kind: "semantic"` and `limit: null`. Choose a distinct ID if one is occupied for another purpose. Never invent an assignment quotation for a default. Direct CLI callers must materialize the effective configuration themselves.

New `prepare` calls use rubric 1.1.0. Saved 1.0.0 contexts retain their original weights, requirements, fingerprint and rubric digest when validated or rendered; no defaults are injected and no historical scores are migrated. The helper reconstructs only the known published 1.0.0 rubric under its pinned digest, with unchanged anchors and bands. Other historical versions require their own frozen runtime. The JSON contract remains 1.0.0 because file shapes are unchanged.

Optional configuration: `target_role`, `intended_audience`, `max_characters`, `max_words`, `requirements`, `weights`, `output_language` (`en` or `es`). Weight overrides must supply all six criterion IDs, finite nonnegative weights summing exactly to 100; zero weights are permitted. Six ratings are still required. Assignment and submission must contain non-whitespace text. All limits are inclusive maxima.

Configuration requirements and extracted profile requirements have `id`, `description`, `essential`, `kind`, and `limit`. IDs use lowercase ASCII letters, digits and underscores, starting with a letter. `kind` is `semantic`, `characters`, or `words`; `limit` is null for semantic requirements and a nonnegative integer for count requirements. Profile requirements additionally include `source_quote`, an exact substring of the assignment. Absence of requirements is an empty array, not a license to invent some.

```json
{"requirements":[{"id":"outcome","description":"Describe the achieved outcome","essential":false,"kind":"semantic","limit":null,"source_quote":"its achieved outcome"}]}
```

Quotation presence is mechanically checked; requirement entailment and essential designation are model-assisted and must be reviewed. Contradictory numerical limits are rejected. Semantic contradictions require a structured `configuration_conflict` error from the agent before scoring. Configuration must not silently supersede contradictory assignment constraints. Do not extract a configured requirement a second time.

```sh
python scripts/reviewer.py prepare /tmp/request.json --profile /tmp/profile.json > /tmp/context.json
python scripts/reviewer.py finalize /tmp/context.json /tmp/draft.json > /tmp/assessment.json
python scripts/reviewer.py validate /tmp/context.json /tmp/assessment.json
python scripts/reviewer.py render /tmp/context.json /tmp/assessment.json > /tmp/report.md
```

Use these illustrative `/tmp` names only in a caller-controlled per-evaluation workspace, not shared filenames in concurrent evaluations. Return code 0 means success; 2 means structured validation failure. Check each command's status before continuing. Missing dependencies fail closed. Standard CLI syntax errors use argparse's help/error channel; data validation errors use the JSON envelope.

The context captures original inputs, extracted requirements, weights, exact counts, rubric version and SHA-256. Its fingerprint detects inconsistent artifacts and binds the draft to the prepared inputs. It is not a signature, authorization mechanism or protection against an actor replacing both the context and draft. The agent must preserve the original context. Rubric byte-integrity is checked against a release constant in the helper.

## Draft and output

Inspect `examples/en/draft.json` or `examples/es/draft.json` for a complete synthetic draft. It contains:

- Context fingerprint; semantic language detections (`en`, `es`, `und`) and selected output language.
- Semantic compliance results for exactly the frozen semantic IDs.
- Six unique criterion IDs, integer ratings, justifications, verbatim evidence arrays, and `material_finding` flags.
- Current/recommended narrative structure, change flag, rationale and materiality flag.
- Optional `withheld_guidance`: an array of `{ "finding_id": "compliance.limit.characters", "reason": "..." }` records; defaults to an empty array and is always included in finalized section D.
- One or two `summary_sentences`, up to three recommendations, and `no_improvement_reason` (null when recommendations exist).

Each summary item must be one sentence. Avoid dotted abbreviations and multiple sentence terminators followed by text; deterministic validation rejects those patterns conservatively. Human/model review must still verify semantic sentence count, claim support and absence of hidden coaching. Validation is not a linguistic proof.

A finding reference is `compliance.<requirement_id>`, `competency.<criterion_id>` or `narrative.structure`. Direct configuration count limits use `compliance.limit.characters` / `compliance.limit.words`. Recommendation references must point to failed requirements or material competency findings with positive headroom or a material narrative finding. Multiple recommendations cannot reuse a finding or deduplication key. For an existing actionable finding with no materially useful submission-level improvement, record its ID and a nonblank reason in `withheld_guidance`. The finding, compliance status, materiality and score remain unchanged. Withheld IDs must be unique and cannot also appear in recommendation references. Reasons explain the absence of useful guidance, not hide additional advice. The helper validates references and structure, not semantic usefulness. Zero recommendations require a `no_improvement_reason` and an explicit withheld reason for every otherwise actionable finding. A structural change still requires a recommendation and cannot be withheld.

### Withholding example

`withheld_guidance` uses the same eligible finding set as recommendations: failed compliance requirements, material competency findings with positive headroom, or material narrative findings. A required narrative structure change must still be recommended, never withheld. Nonmaterial observations and headroom alone are not eligible. Do not alter materiality or ratings to make a reference eligible.

For example, an impact finding marked `material_finding: false` cannot be referenced in `withheld_guidance`, even if its rating is below 5. Leave that observation in the assessment and omit the withholding entry. If the original evidence instead supports a material impact deficiency with positive headroom, but useful advice would require inventing an achieved outcome, a withholding entry for `competency.impact` explaining that limitation is valid. These are distinct evidence-based situations, not instructions to relabel a finding. If no recommendations are warranted, use `no_improvement_reason` and retain any withholding entries required for eligible findings.

The helper rejects guidance that skips a higher-priority eligible material finding in favor of a lower-priority one; equal-priority ties need not all be selected. Semantic duplication across differently named findings requires model review. Structural changes must reference `narrative.structure` in the maximum three recommendations.

Output has sections `A`, `B`, `C`, `D`, plus stable metadata. The report renderer escapes untrusted Markdown/HTML and derives displayed facts from the validated output. JSON remains the complete machine-readable representation, including IDs, language basis and rubric hash. No raw submission is included beyond evidence quotations.

## Counting and arithmetic

Count Unicode code points of the original decoded text without normalization. Spaces, punctuation, combining marks, variation selectors and line-ending characters each count. `é` is one; `e` + combining acute accent is two. CRLF counts as two characters, LF as one. Emoji sequences may contain several code points. JSON escape syntax itself is not counted. Unpaired surrogates are invalid. Words are nonempty whitespace-delimited tokens according to Python `str.split()`; punctuation remains part of a token and hyphenated text without spaces is one token. This is an explicit portable convention, not linguistic word segmentation; Unicode whitespace classification can depend on the Python Unicode version.

Decimal arithmetic uses the decimal spelling of validated numeric weights. Contribution = weight × integer rating / 5; headroom = weight − contribution. Score interpretation is selected before any display conversion, using the canonical rubric thresholds. The helpers do not round scores to choose bands. JSON numeric serialization uses standard Python numbers; exceptionally long fractional weights are subject to normal JSON float precision at ingestion. Use ordinary finite percentage precision; input numbers are interpreted from their parsed JSON representation. Zero weights contribute zero and provide no score headroom.

No score adjustment follows a compliance or narrative failure. The only criterion cap is assignment alignment ≤2 for an explicitly essential unmet requirement. A draft violating the cap is rejected rather than silently assigned a different judgment.

## Validation errors

```json
{"status":"validation_error","errors":[{"code":"empty_input","path":"","message":"Assignment and submission must contain text."}]}
```

Agent-detected errors use the same envelope and are validated against `$defs.error`. Do not quote candidate text in errors. No question or coaching follows the error. Schema validation and exact quotations cannot prove truthful claims, anchor fit, fairness, substantive compliance, injection resistance or useful recommendations.

