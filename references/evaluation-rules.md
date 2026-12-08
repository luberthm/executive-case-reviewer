# Evaluation rules

Methodology, version 1.1.0. Read with the single canonical [rubric](rubric.json).

## Parameters, defaults and methodology

Resolve parameters before evaluation by combining the original general instructions and specific question. Explicit instructions take precedence over defaults; contradictory explicit constraints produce a configuration error. Never infer company, year, achievements or intentions from outside information.

| Parameter | Default and application |
|---|---|
| Character maximum | Use the explicit maximum; otherwise 600 Unicode code points, including spaces and punctuation. An explicit waiver overrides the fallback. A word limit alone does not waive it; both apply. |
| Company / organization | Required unless waived. Accept an unequivocal contextual identification of the organization, including a descriptive or anonymized identification; a proper or legal name is required only when explicitly requested. Merely saying “the company” without identifying context is insufficient. Apply the same standard across languages. |
| Year | Require a year or year range unless waived. A relative period such as “next quarter” alone does not identify a year. |
| Impact metrics | A single relevant achieved metric and its context can support the highest impact anchor. Judge its significance, not the number of metrics; do not require another metric, monetization or a separate downstream result unless requested. An achieved measured value is needed for impact 3–5; a tangible qualitative result can support 2. Projections are not achieved results. This scoring distinction does not invent a compliance requirement for a metric when the assignment permits qualitative results or proposals. |
| Role and audience | Use supplied context to calibrate expectations, not to add requirements or scoring dimensions. Require role content only when requested. |
| Weights | Use the six defaults in the canonical rubric: alignment 25, impact 25, ownership 15, strategic judgment 15, execution 10, communication 10. Any supplied override must include all six and total 100, frozen before evaluation. |
| Narrative method | Recognize STAR (Situation, Task, Action, Result), CAR (Challenge, Action, Result), PREP (Point, Reason, Example, Point), hybrid or unstructured. Assess communicative usefulness, not adherence; no method is superior or separately scored. Retain an effective structure, without requiring labels or extra sections. |

Missing company/year produces a compliance finding, not an input error or an automatic essential-requirement cap. Defaults are never marked essential; preserve only explicit essential designations. Configuration requirements must not be duplicated in the extracted profile. The [runtime contract](runtime-contract.md#materializing-parameters) defines how the agent serializes these parameters before calling the helper; the helper does not infer them.

Keep length compliance, content coverage and communication distinct. Report excess length and recommend meeting the limit briefly, without phrase deletions or a cutting plan. Neither length failure nor narrative choice independently changes competency scores. Missing required content may affect assignment alignment under its anchors; explain that content omission, not the character count. A simple, clear response is not capped for lacking complexity.

Feedback centers on the substance requested and feasible improvements within the limit. Higher-anchor distinctions are not extra assignment requirements. No new evidence, additional metric or longer narrative is owed merely because scoring headroom remains. See the [anchor decision guide](anchor-decisions.md) for adjacent-anchor decisions and the material-benefit check.

## Evaluation pipeline

Execute four assessment stages:

1. Compliance validation.
2. Weighted competency assessment.
3. Narrative framework assessment.
4. Final assessment and improvement guidance.

Each stage has a distinct purpose.

Compliance and narrative assessment must not independently modify the weighted competency score.

The final assessment synthesizes previous findings and must not introduce new evaluation criteria or independent judgments.

## Compliance validation

Evaluate the submission against explicit assignment requirements.

Possible requirements include:

- Character limits.
- Word limits.
- Required company information.
- Required year or timeframe.
- Required role information.
- Required metrics.
- Required substantive elements.
- Other explicitly stated constraints.

Do not introduce unstated requirements beyond the declared input defaults; explicit case instructions take precedence over defaults.

Distinguish between:

**Deterministic validation:** Character counting, word counting and other mechanically verifiable constraints.

**Semantic validation:** Determining whether a required decision, migration strategy, governance approach or other substantive element is communicated.

Semantic compliance judgments remain model-assisted and must not be presented as mechanically verified facts.

Return:

- Overall compliance status: Pass or Fail.
- Individual requirement results.
- Actual character or word counts where applicable.
- Configured limits.
- Missing requirements.
- Concise evidence references where appropriate.

A compliance failure does not automatically invalidate, reduce or cap the overall competency score.

Any explicitly defined criterion-specific scoring rule remains applicable.

## Cross-criterion evaluation rules

Maintain clear separation between the dimensions:

- Assignment alignment: What was requested?
- Impact: What resulted?
- Ownership: Who contributed and was accountable?
- Strategic judgment: Why did the decision make sense?
- Execution credibility: How was it implemented?
- Communication effectiveness: How effectively was the evidence communicated?

The same evidence may support multiple criteria when it demonstrates distinct competencies.

Avoid penalizing the same deficiency multiple times merely because it appears relevant to multiple dimensions.

Where an omission legitimately affects distinct constructs, explain the separate basis for each assessment.

Flag explicit internal contradictions without speculating about their causes or the candidate's honesty.

Do not consider employer prestige, candidate identity, demographic characteristics or irrelevant organizational context as proxies for demonstrated competency.

## Narrative framework assessment

Apply the methods in the parameter section. Return the current and recommended structure, whether a change is warranted, and a concise rationale. Recommend a change only for a material communication benefit feasible within the limit. It counts toward the maximum three final recommendations; do not generate alternative wording or a numerical framework score.

## Final assessment and improvement guidance

The final assessment must synthesize existing compliance, competency and narrative findings.

It must not introduce new evaluation criteria, independent executive judgments or hypothetical hiring expectations.

Return:

- An overall assessment of no more than two sentences.
- Zero to three prioritized improvement recommendations.
- Traceable source references connecting each recommendation to an existing evaluation finding.

### Feedback prioritization

Apply the following ordering:

1. Explicit compliance failures.
2. Material competency deficiencies, prioritized using weighted improvement opportunity.
3. Material narrative improvements.

Calculate weighted improvement opportunity deterministically:

`improvement_opportunity = criterion_weight - weighted_contribution`

This represents available scoring headroom, not a prediction that those points can be recovered.

Use it as a prioritization mechanism among material competency findings.

Do not recommend a change solely because a criterion has remaining scoring headroom.

### Feedback rules

- Maximum three recommendations.
- Deduplicate overlapping findings.
- Every recommendation must reference an existing assessment finding.
- Guidance must remain submission-centric rather than candidate-centric.
- Describe what the response lacks, communicates poorly or could improve.
- Do not provide rewritten examples or alternative answer formulations.
- Do not initiate coaching or further questioning.
- Apply the parameters and methodology above consistently; do not turn higher-anchor conditions into new requirements.
- Do not recommend changes without material benefit and feasibility within the applicable length limit. Assess feasibility internally, without turning feedback into a cutting plan. Follow the assignment-priority and feasible-feedback procedure in [anchor-decisions.md](anchor-decisions.md#assignment-priority-and-feasible-feedback).
- Explain principal score-limiting findings even when no useful, feasible recommendation is available; keep compliance distinct from higher-anchor evidence.

If no meaningful improvement is warranted, state that conclusion and stop.

## Bilingual support

Support Spanish and English as first-class evaluation languages.

The canonical skill instructions, scoring anchors and internal configuration may remain in English.

Support:

- English assignments with English submissions.
- Spanish assignments with Spanish submissions.
- English assignments with Spanish submissions.
- Spanish assignments with English submissions.
- Submissions containing appropriate mixed-language professional or technical terminology.

### Output language precedence

1. Explicit language preference provided by the case owner or evaluator.
2. Dominant language of the submission.
3. Language of the assignment when submission language is indeterminate.

Preserve direct evidence quotations in their original language.

Do not translate the submission before evaluating it.

Use the same canonical scoring methodology across languages.

Language choice must not independently influence competency scores.

Do not penalize commonly accepted English technical or business terminology within Spanish submissions.

## Universal anchor semantics

The criterion-specific anchors in the canonical rubric govern each judgment. Their universal meanings are 0: absent; 1: asserted or weak; 2: partial; 3: sufficient; 4: strong; 5: exceptional. Award the highest fully supported anchor, with a concise evidence-based justification. Missing evidence is not evidence of personal incompetence. Exceptional scores must remain achievable within the assignment’s length constraints.
