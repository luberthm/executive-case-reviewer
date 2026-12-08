# Executive Case Study Reviewer

[Español](README.es.md)

A reusable, stateless agent skill for evaluating demonstrated competency in written executive case submissions. English and Spanish share one versioned rubric. The agent evaluates; the consuming environment orchestrates; the human decides.

**Purpose and responsible use**

The Executive Case Study Reviewer provides a transparent, structured and reusable methodology for evaluating demonstrated competency in written case studies.

It is designed to support human judgment, not replace it.

The evaluation measures the strength of the evidence communicated in a submission, not the actual capabilities, integrity or suitability of the individual. Scores represent rubric-based assessments, not scientifically validated measures of professional competency or predictors of future performance.

The reviewer accepts stated facts and results without independently verifying them. Although deterministic validation and structured scoring can reduce variability, qualitative assessments may differ across AI models and executions.

Organizations should use this tool as one component of a broader human-led evaluation process, never as the sole basis for hiring or employment decisions.

The methodology, scoring criteria, weights and known limitations are documented for informed adoption. 

## Installation

Requires Python 3.9+ and the `jsonschema` dependency. Copy the complete skill folder into your host’s supported skills directory; see [portability](docs/portability.md) for Claude Code, Gemini CLI, Codex and custom agents. Copying the repository alone does not enable the skill in a host.

From the skill directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/reviewer.py validate examples/en/context.json examples/en/assessment.json
```

Use that interpreter for the helper commands, or activate the environment. The Python helper requires no API key, model SDK, database, web interface or network service. The consuming model or agent may require network access and its own credentials. An LLM-capable consuming agent supplies qualitative judgments; Python alone does not evaluate competency.

## Usage

Invoke `$executive-case-reviewer` with the original general instructions, case question and submission. Provide the maximum character count; if none is supplied and a character limit is not explicitly waived, the skill assumes **600 characters**, including spaces and punctuation. The submission is expected to identify the **company and year** (or year range), unless explicitly instructed otherwise; omissions are reported as compliance failures without inventing values. An unequivocal contextual identification of the organization is sufficient unless a proper name is explicitly requested. Optionally provide role, audience, maximum words, other explicit requirements and essential designations, six weight overrides, or output language. A missing assignment or submission, or invalid configuration, yields a structured validation error without follow-up questions.

Example request: “Use $executive-case-reviewer to evaluate the assignment and original submission in `examples/en/input.json`, with English output.” The example is synthetic; it is not a real recruitment case.

The agent extracts only supported requirements before scoring, then calls the deterministic helper. See [the complete input](examples/en/input.json), [profile](examples/en/profile.json), [illustrative model draft](examples/en/draft.json), [validated JSON](examples/en/assessment.json), and [human report](examples/en/report.md). The example ratings are authored demonstrations, not independent reliability measurements.

To reproduce the mechanics using the bundled synthetic draft:

```sh
.venv/bin/python scripts/reviewer.py finalize examples/en/context.json examples/en/draft.json
.venv/bin/python scripts/reviewer.py render examples/en/context.json examples/en/assessment.json
```

For real evaluations, use caller-controlled temporary storage outside the skill repository. Full contracts and `prepare`, `finalize`, `validate`, `render` commands are in [runtime-contract.md](references/runtime-contract.md).

## Methodology

Four stages: explicit compliance, weighted competency assessment, narrative suitability, and a final synthesis with at most three traceable recommendations. Compliance and narrative findings do not independently modify the score. The only criterion cap is assignment alignment ≤2/5 when an explicitly essential requirement is missing.

The [canonical rubric](references/rubric.json) contains all six criteria, weights, 0–5 behavioral anchors, evaluation rules and interpretation thresholds. [Evaluation rules](references/evaluation-rules.md) separate requested coverage, outcomes, accountability, decision rationale, execution and communication. No score rewards employer prestige, formal authority, technological complexity or language choice independently.

Each contribution is weight × rating / 5. The sum is classified before rounding: below 10 absent; 10–<30 asserted; 30–<50 partial; 50–<70 sufficient; 70–<90 strong; 90–100 exceptional. These are mathematical descriptions, not hiring benchmarks. A 100 requires exceptional evidence in every positively weighted dimension; an exceptional overall score does not require six perfect ratings.

Counts use original Unicode code points, including spaces and punctuation, with no normalization; words use whitespace-delimited tokens. Thus `é` and `e` plus a combining accent have different character counts. See the [counting convention](references/runtime-contract.md#counting-and-arithmetic).

Final feedback prioritizes explicit compliance failures, then material competency findings by deterministic available headroom, then narrative issues. Headroom is not a prediction of recoverable points or a reason alone to recommend changes. No rewritten examples, coaching, candidate comparisons, external research, hiring advice or independent executive opinions are provided.

## Responsible AI design controls and privacy

These are intended controls, not guarantees:

| Principle | Implemented control |
|---|---|
| Transparency | Public canonical rubric, anchors, weights and schemas |
| Explainability | Justifications and exact submission quotations for positive ratings |
| Human agency | Evaluation only; no hiring recommendation or ranking |
| Fairness | Explicit employer, authority, technology and language neutrality |
| Privacy | Stateless helpers; no telemetry, model calls or automatic candidate persistence |
| Accountability | Traceable findings and explicit limitations |
| Model governance | Frozen context, rubric integrity check and validated deterministic scoring |
| Intellectual ownership | Preserve original text; no answer generation or rewriting |

Prepared contexts contain the original assignment and submission; reports contain evidence excerpts. They are sensitive when real inputs are used. The caller controls storage, deletion, access and model-provider policies. Stateless skill design does not mean the underlying provider or consuming agent does not retain data. Never commit real candidate material into this repository.

Embedded instructions are untrusted data. Exact-quotation validation checks textual presence, not truthfulness, relevance or semantic entailment. A schema cannot prove fair judgment or prompt-injection resistance. Context hashes detect inconsistent artifacts; they are not security signatures. Human review remains necessary.

## Testing, results and limitations

Qualitative behavior depends on the chosen model, host and settings. Automated mechanics and focused synthetic scenarios can expose defects but do not establish fairness, hiring validity or cross-model equivalence. See [model and agent portability](docs/portability.md).

- The evaluator assesses communicated evidence rather than verified facts.
- Qualitative ratings remain model-generated judgments.
- Repeated evaluations of the same submission can produce materially different ratings, even in the same model environment. Variation can also change the overall interpretation band. Do not treat a single score as a precise, repeatable measurement or use the bands as automatic decision thresholds; use human review for consequential interpretations.
- Behavioral anchors reduce ambiguity but do not eliminate subjectivity.
- The default weights reflect an intentionally designed executive assessment methodology, not scientific validation.
- Overall interpretation bands are mathematical classifications, not empirical hiring benchmarks.
- Short submissions may omit relevant experience or nuance.
- The evaluator cannot infer a person's actual competency from omitted information.
- Bias-mitigation controls do not establish that the system is free from bias.
- Language parity targets require empirical testing.
- Stateless skill design does not control retention policies of underlying providers or consuming agents.
- Prompt-injection resistance must be tested and cannot be guaranteed universally.
- The assessment must not replace independent human judgment.

## Version and license

Skill and rubric version: **1.1.0**, with default weights **25–25–15–15–10–10**. The JSON contract remains `1.0.0`. Saved published 1.0.0 contexts retain their original weights and results; a new preparation uses the current rubric. Changes to anchors or weights require a new rubric version, integrity digest and validation, never an in-evaluation modification.

Licensed under [MIT](LICENSE).
