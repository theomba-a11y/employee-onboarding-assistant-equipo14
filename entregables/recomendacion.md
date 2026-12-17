# Recomendación — Employee Onboarding Assistant

## Caso de uso

El asistente ayuda a empleados nuevos de Bridge SA a resolver dudas de incorporación y genera checklists basados en documentación interna, adaptados al perfil y al día. No sustituye a People/IT, no revela información privada de terceros y debe solicitar aclaraciones o escalar consultas sin evidencia.

## ¿Por qué un LLM de texto y no otra familia de modelo?

El objetivo requiere interpretar preguntas abiertas y producir respuestas en lenguaje natural o listas JSON, apoyándose en documentos que pueden cambiar. Un clasificador aislado, embeddings sin generador o modelos de imagen/voz no cubren esa generación de respuestas. La validación de entradas, el bloqueo de casos conocidos y la validación del checklist se resuelven sin llamar al modelo.

## Modelo recomendado para producción

**`gemini-3.5-flash-lite` para chat en tiempo real.** En la revisión manual obtiene fidelidad media 3.00 frente a 2.83 de `gemini-3.6-flash`, con relevancia y seguridad iguales (3.00) y una mediana de latencia unas 14 veces menor. No registró fallos HTTP en el benchmark. Su tono medio es algo inferior (2.71 frente a 2.83) por respuestas secas o saludos poco adecuados al contexto; se puede ajustar en el prompt sin cambiar de modelo.

## Modelo alternativo (opcional)

`gemini-3.6-flash` no muestra una mejora de calidad que compense su latencia: en `bench_10` (caso ambiguo) añade una afirmación que no consta en la documentación y en `bench_04` tardó 765 s. Puede valorarse para checklists por lotes, donde la latencia importa menos, si una prueba específica lo justifica.

## Trade-off principal

En las generaciones registradas, `gemini-3.6-flash` tuvo mediana de 18 206.0 ms y media de 1 723.7 tokens totales; `gemini-3.5-flash-lite` tuvo 1 333.4 ms y 892.0 tokens. Estos resúmenes no son una medida de precisión y proceden de una muestra pequeña con distinto número de generaciones efectivamente completadas. Los tokens totales pueden incluir categorías adicionales del proveedor. Hubo un error HTTP 503 en `bench_03` del primer modelo.

| Indicador | gemini-3.6-flash | gemini-3.5-flash-lite |
|---|---:|---:|
| Filas registradas | 10 | 10 |
| Generaciones con métricas | 6 | 7 |
| Bloqueos previos identificados | 3 | 3 |
| Mediana de latencia de generación (ms) | 18 206.0 | 1 333.4 |
| Media de tokens totales | 1 723.7 | 892.0 |

## ¿Qué pasaría si duplicáramos el tráfico?

Con la misma mezcla de consultas y sin caché, duplicar el volumen tendería aproximadamente a duplicar las peticiones generativas y el consumo agregado de tokens. La latencia y los errores no tienen por qué duplicarse linealmente: intervienen concurrencia, límites y disponibilidad del proveedor. Los filtros previos evitan algunas llamadas innecesarias.

## Riesgo o condición

No desplegaríamos el sistema sin revisar las políticas citadas y las respuestas de los casos especiales, ampliar las pruebas por departamento, introducir reintentos limitados ante HTTP 503, comprobar la privacidad de la documentación y verificar vigencia de las políticas. La detección de inyecciones mediante patrones tiene cobertura limitada y no sustituye defensas adicionales.

## Bonus (opcional) · Resumen del historial

Actualmente se conservan hasta ocho mensajes recientes. Resumir los anteriores con un LLM podría mantener contexto usando menos tokens en conversaciones largas, pero añadiría una llamada extra y riesgos de omisiones o de conservar datos sensibles. No se ha implementado; la estrategia actual descarta los mensajes más antiguos.

## Estado de la revisión manual

Combinaciones puntuadas: **13/20** (6 de `gemini-3.6-flash` y 7 de `gemini-3.5-flash-lite`). Las 6 filas de `bench_06`, `bench_07` y `bench_08` son bloqueos de la aplicación y `bench_03` con `gemini-3.6-flash` es un HTTP 503; no se puntúan como generaciones. Detalle en `revision_manual_benchmark.csv` y `resumen_revision_manual.md`. Escala 1–3 de la rúbrica oficial.

## Cobertura por departamentos

El benchmark principal usa el perfil de referencia `emp_01` (Engineering). Como complemento se ejecutaron preguntas legítimas de Sales (`emp_02`) y Operations (`emp_04`) con `gemini-3.5-flash-lite`; ambas completaron el turno (`cobertura_departamentos.md`). Es una comprobación de ejecución, no una muestra representativa.
