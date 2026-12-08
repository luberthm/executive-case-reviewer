# Ejemplos de uso / Usage examples

Estos ejemplos conservan la rúbrica 1.0.0 y sus pesos originales; validarlos o renderizarlos no los migra a la rúbrica actual. Una nueva preparación usa los pesos actuales y no debe combinarse con sus contextos o borradores guardados.

Estos casos sintéticos muestran los archivos de entrada y salida de Executive Case Study Reviewer. Empiece por [el caso en español](es/input.json) y [su informe](es/report.md). También hay un [caso en inglés](en/input.json) y [su informe](en/report.md).

## Qué contiene cada carpeta

| Archivo | Propósito |
|---|---|
| `input.json` | Consigna, respuesta original y configuración del idioma. |
| `profile.json` | Requisitos extraídos de la consigna antes de evaluar. |
| `context.json` | Contexto preparado: entradas, requisitos, pesos y recuentos que utiliza el programa. |
| `draft.json` | Juicios y evidencia del ejemplo, antes de calcular y validar el resultado final. |
| `assessment.json` | Evaluación estructurada validada, con puntuaciones calculadas. |
| `report.md` | Informe legible generado a partir de la evaluación validada. |

## Cómo utilizarlos

Desde la raíz de la habilidad, complete la instalación indicada en el [README en español](../README.es.md). Después puede validar y visualizar el ejemplo sin llamar a un modelo ni modificar los archivos:

```sh
.venv/bin/python scripts/reviewer.py validate examples/es/context.json examples/es/assessment.json
.venv/bin/python scripts/reviewer.py render examples/es/context.json examples/es/assessment.json
```

Para reconstruir el cálculo original del ejemplo sin modificarlo:

```sh
.venv/bin/python scripts/reviewer.py finalize examples/es/context.json examples/es/draft.json
```

El programa valida y calcula; no genera por sí solo los juicios cualitativos. Para una evaluación nueva, proporcione al agente la consigna y la respuesta originales y solicite que siga `SKILL.md`. Guarde sus archivos de trabajo fuera del repositorio y no sobrescriba los ejemplos.

## Alcance

Son demostraciones preparadas, no casos reales, respuestas ideales ni mediciones independientes de fiabilidad. Sus puntuaciones ilustran el formato y no deben copiarse para calificar otras respuestas. Consulte el [contrato técnico](../references/runtime-contract.md) para el flujo completo.

## English quick start

The `es/` and `en/` folders contain authored synthetic examples with the same file roles: original input, extracted requirements, prepared context, illustrative judgments, validated assessment and rendered report. Follow the [English installation guide](../README.md), then use the commands above with `en` instead of `es` for the English example.

These commands replay saved artifacts locally; they do not invoke a model or establish scoring reliability. For a fresh review, ask your agent to follow `SKILL.md` with the original assignment and submission, using a workspace outside this repository.
