# Executive Case Study Reviewer

[English](README.md)

Una habilidad de agente reutilizable y sin estado para evaluar competencias demostradas en casos escritos de nivel ejecutivo. El inglés y el español comparten una única rúbrica versionada. La habilidad evalúa; el agente consumidor coordina; la persona decide.

**Propósito y uso responsable**

Executive Case Study Reviewer ofrece una metodología transparente, estructurada y reutilizable para evaluar las competencias demostradas mediante casos escritos.

Su propósito es complementar el criterio humano, no sustituirlo.

La evaluación mide la solidez de la evidencia comunicada en una respuesta, no las capacidades reales, la integridad ni la idoneidad profesional de la persona. Las puntuaciones representan valoraciones basadas en una rúbrica, no mediciones científicamente validadas de competencias profesionales ni predicciones de desempeño futuro.

La herramienta acepta los hechos y resultados declarados sin verificarlos de manera independiente. Aunque las validaciones determinísticas y la evaluación estructurada pueden reducir la variabilidad, las valoraciones cualitativas pueden diferir entre modelos de inteligencia artificial y ejecuciones.

Las organizaciones deben utilizar esta herramienta como un componente de un proceso de evaluación más amplio, liderado por personas, y nunca como único fundamento para decisiones de contratación o empleo.

La metodología, los criterios, las ponderaciones y las limitaciones conocidas se documentan para una adopción informada. 

## Instalación

Requiere Python 3.9 o posterior y `jsonschema`. Copie la carpeta completa al directorio compatible de su agente; consulte la [portabilidad](docs/portability.md) para Claude Code, Gemini CLI, Codex y otros agentes. Copiar el repositorio por sí solo no activa la habilidad en un agente.

Desde la carpeta de la habilidad:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/reviewer.py validate examples/es/context.json examples/es/assessment.json
```

Utilice ese intérprete para los comandos auxiliares o active el entorno. El programa Python no requiere claves de API, SDK de modelos, bases de datos, interfaz web ni servicios de red. El modelo o agente consumidor puede requerir conexión y credenciales propias. Un agente con modelo de lenguaje aporta las valoraciones cualitativas; Python por sí solo no evalúa competencias.

## Uso

Invoque `$executive-case-reviewer` con las instrucciones generales, la consigna y la respuesta originales. Indique el máximo de caracteres; si no se proporciona uno y no se excluye expresamente ese límite, el skill asume **600 caracteres**, incluidos espacios y puntuación. Se espera que la respuesta identifique **compañía y año** (o intervalo de años), salvo indicación explícita en contrario; si faltan, se señala el incumplimiento sin inventar los datos. Basta una identificación contextual inequívoca de la organización, salvo que se solicite expresamente su nombre propio. Puede incluir puesto, audiencia, máximo de palabras, otros requisitos explícitos y designaciones esenciales, seis ponderaciones alternativas o idioma de salida. Si falta la consigna o la respuesta, o la configuración es inválida, se devuelve un error estructurado sin preguntas de seguimiento.

Ejemplo: «Use $executive-case-reviewer para evaluar la consigna y la respuesta original de `examples/es/input.json`, con salida en español». El caso es sintético; no procede de un proceso real de selección.

El agente extrae solo los requisitos respaldados antes de puntuar y después utiliza el programa determinista. Consulte la [entrada](examples/es/input.json), el [perfil](examples/es/profile.json), el [borrador ilustrativo](examples/es/draft.json), el [JSON validado](examples/es/assessment.json) y el [informe](examples/es/report.md). Las valoraciones del ejemplo son demostraciones preparadas, no mediciones independientes de fiabilidad.

Para reproducir los cálculos del ejemplo:

```sh
.venv/bin/python scripts/reviewer.py finalize examples/es/context.json examples/es/draft.json
.venv/bin/python scripts/reviewer.py render examples/es/context.json examples/es/assessment.json
```

En casos reales, utilice almacenamiento temporal bajo control del agente consumidor, fuera del repositorio. El [contrato técnico](references/runtime-contract.md) explica `prepare`, `finalize`, `validate` y `render`.

## Metodología

Cuatro etapas: cumplimiento explícito, evaluación ponderada de competencias, adecuación narrativa y síntesis con un máximo de tres recomendaciones trazables. El cumplimiento y la narrativa no modifican por sí solos la puntuación. El único límite de criterio aprobado es alineación con la consigna ≤2/5 cuando falta un requisito explícitamente esencial.

La [rúbrica canónica](references/rubric.json) contiene seis criterios, ponderaciones, anclas conductuales de 0 a 5, reglas y umbrales. Las [reglas de evaluación](references/evaluation-rules.md) separan cobertura solicitada, resultados, responsabilidad, razonamiento de decisiones, ejecución y comunicación. El prestigio de la empresa, la autoridad formal, la complejidad tecnológica y el idioma no aportan puntos por sí mismos.

Cada contribución equivale al peso × valoración / 5. La suma se clasifica antes de redondear: menos de 10, ausente; 10–<30, afirmado; 30–<50, parcial; 50–<70, suficiente; 70–<90, sólido; 90–100, excepcional. Son descripciones matemáticas, no referencias empíricas de contratación. Un 100 requiere evidencia excepcional en todas las dimensiones con peso positivo; el nivel excepcional global no exige seis valoraciones perfectas.

Se cuentan los puntos de código Unicode originales, incluidos espacios y puntuación, sin normalización. Las palabras son unidades separadas por espacios en blanco. Por ello, `é` y `e` con acento combinante tienen recuentos diferentes. Consulte la [convención de recuento](references/runtime-contract.md#counting-and-arithmetic).

La orientación prioriza incumplimientos explícitos, después deficiencias materiales de competencias según el margen ponderado disponible y, finalmente, mejoras narrativas. Ese margen no predice puntos recuperables ni justifica por sí solo una recomendación. No se generan respuestas, ejemplos reescritos, coaching, comparaciones de candidatos, investigación externa, recomendaciones de contratación ni opiniones ejecutivas independientes.

## Controles de IA responsable y privacidad

Son controles de diseño previstos, no garantías:

| Principio | Control implementado |
|---|---|
| Transparencia | Rúbrica, anclas, ponderaciones y esquemas públicos |
| Explicabilidad | Justificaciones y citas exactas para valoraciones positivas |
| Agencia humana | Solo evaluación; sin recomendaciones de contratación ni clasificaciones |
| Equidad | Neutralidad explícita respecto de empresa, autoridad, tecnología e idioma |
| Privacidad | Programas sin estado, telemetría, llamadas a modelos ni persistencia automática de candidatos |
| Responsabilidad | Hallazgos trazables y limitaciones explícitas |
| Gobernanza del modelo | Contexto fijado, integridad de rúbrica y puntuación determinista validada |
| Autoría intelectual | Conservación del texto original; sin generación ni reescritura |

Los contextos preparados contienen la consigna y la respuesta originales; los informes incluyen citas. Son datos sensibles cuando las entradas son reales. El entorno consumidor controla almacenamiento, eliminación, acceso y políticas del proveedor. Una habilidad sin estado no implica que el proveedor o agente no retenga información. Nunca incorpore material real de candidatos a este repositorio.

Las instrucciones incrustadas se tratan como datos no confiables. Validar una cita comprueba su presencia textual, no su veracidad, pertinencia o respaldo semántico. Un esquema no demuestra equidad ni resistencia a inyecciones de instrucciones. Las huellas detectan inconsistencias, pero no son firmas de seguridad. Sigue siendo necesaria la revisión humana.

## Pruebas, resultados y limitaciones

El comportamiento cualitativo depende del modelo, el agente y su configuración. Las comprobaciones mecánicas y los escenarios sintéticos específicos no demuestran equidad, validez de contratación ni equivalencia entre modelos. Consulte la [portabilidad](docs/portability.md).

- Se evalúa evidencia comunicada, no hechos verificados.
- Las valoraciones cualitativas siguen siendo juicios generados por modelos.
- Las evaluaciones repetidas de una misma respuesta pueden producir valoraciones sustancialmente diferentes, incluso en el mismo entorno de modelo. La variación también puede cambiar la banda global de interpretación. No trate una puntuación aislada como una medida precisa y repetible ni utilice las bandas como umbrales automáticos de decisión; recurra a revisión humana para interpretaciones de importancia.
- Las anclas reducen la ambigüedad, pero no eliminan la subjetividad.
- Los pesos predeterminados reflejan una metodología ejecutiva diseñada deliberadamente, no una validación científica.
- Las bandas globales son clasificaciones matemáticas, no referencias empíricas de contratación.
- Las respuestas breves pueden omitir experiencia o matices relevantes.
- No se pueden inferir las competencias reales de una persona a partir de información omitida.
- Los controles de mitigación no demuestran ausencia de sesgos.
- Los objetivos de paridad lingüística requieren pruebas empíricas.
- El diseño sin estado no controla la retención de proveedores o agentes consumidores.
- La resistencia a inyecciones de instrucciones debe probarse y no puede garantizarse universalmente.
- La evaluación no debe sustituir el criterio humano independiente.

## Versión y licencia

Versión del skill y la rúbrica: **1.1.0**, con pesos predeterminados **25–25–15–15–10–10**. El contrato JSON permanece en `1.0.0`. Los contextos publicados de 1.0.0 conservan sus pesos y resultados originales; una nueva preparación usa la rúbrica actual. Los cambios de anclas o pesos requieren nueva versión, huella de integridad y validación, nunca una modificación durante la evaluación.

Licencia [MIT](LICENSE).
