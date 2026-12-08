# Model and agent portability

The skill's rubric, JSON contracts and Python helper are provider-independent. This is a design and interface claim, not a claim that every model assigns equivalent or reliable judgments. A model name alone does not determine compatibility: the host agent must load the instructions and references, preserve original text, read/write JSON, and execute Python 3.9+ with `jsonschema>=4.18,<5` (or expose the same helper through a local tool).

## Supported integration patterns

| Host | Integration | Verification boundary |
|---|---|---|
| Claude Code | Place the complete skill folder in `~/.claude/skills/executive-case-reviewer/` for local personal use; allow reading resources and running the Python helper. | Skill format/path documented; Claude behavior is not independently validated. |
| Gemini CLI | Place it in `~/.gemini/skills/executive-case-reviewer/`; ensure skills discovery and local shell execution are permitted. | Skill format/path documented; Gemini behavior is not independently validated. |
| Codex / GPT-based agents | Codex supports local skills at `~/.agents/skills/executive-case-reviewer/`; GPT in another host needs equivalent instruction loading and tool execution. | Host compatibility does not establish equivalent judgment across GPT models. |
| Other agents / custom orchestrators | Load `SKILL.md` and its required references as trusted evaluator instructions, supply original inputs as untrusted data, and invoke the same prepare/finalize/validate/render helper. | Conditional architectural compatibility; each host integration must be tested. |
| Chat-only interface without file or code tools | Can read the methodology but cannot execute this complete validated workflow. | Do not substitute mental arithmetic or present an unvalidated assessment as compliant output. |

The optional `agents/openai.yaml` is OpenAI UI metadata, not a scoring dependency; other hosts may ignore it. No provider SDK, model API key, proprietary inference format or provider-specific tool name is required by the core. Keep the folder layout intact because resources are resolved relative to `scripts/reviewer.py`. Invocation syntax and permission policies differ by host. Cloud/chat products are not automatically equivalent to their CLI agents.

## Host-neutral use

Use an instruction such as: “Use executive-case-reviewer from this folder to assess the attached original assignment and submission. Follow SKILL.md and its required references; run the helper for preparation, finalization, validation and rendering. Return the validated JSON and rendered report.” Put the actual assignment/submission in the defined input JSON, not inside the trusted evaluator instructions. Do not translate the submission. Select a supported output language in configuration if desired.

The orchestrator must honor exit status and fail closed on missing tools/dependencies or invalid output. It must not bypass validation, change the rubric/context to obtain a score, or treat prompt instructions as a security sandbox. Run real evaluations in caller-controlled temporary storage outside the skill/repository. Review the host's data handling before using sensitive material; local helper execution does not guarantee local model inference or nonretention.

## What is and is not established

Local checks can establish schema conformity, counts, score arithmetic, immutable rubric bytes, relocatable resources and consistent rendering of authored demonstrations. They do not establish semantic parity between Claude, Gemini, GPT or other models. Different versions, settings and host instructions can change qualitative judgments. Test a small representative bilingual set on the actual chosen model/host before relying on it; record exact model/version/settings when exposed and review results with a human. There is no guaranteed “works with any model” claim.

Compatibility with a skill format does not establish semantic reliability. Claude and Gemini model behavior requires validation in the intended deployment.

## Official references

- [Agent Skills format specification](https://agentskills.io/specification)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Gemini CLI skills](https://geminicli.com/docs/cli/skills/)
- [OpenAI skills guide](https://learn.chatgpt.com/docs/build-skills)
