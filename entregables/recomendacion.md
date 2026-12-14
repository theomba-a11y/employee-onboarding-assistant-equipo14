# Recomendación — Employee Onboarding Assistant

## Caso de uso

El asistente ayuda a empleados nuevos de Bridge SA a resolver dudas de incorporación y genera checklists basados en documentación interna, adaptados al perfil y al día. No sustituye a People/IT, no revela información privada de terceros y debe solicitar aclaraciones o escalar consultas sin evidencia.

## ¿Por qué un LLM de texto y no otra familia de modelo?

El objetivo requiere interpretar preguntas abiertas y producir respuestas en lenguaje natural o listas JSON, apoyándose en documentos que pueden cambiar. Un clasificador aislado, embeddings sin generador o modelos de imagen/voz no cubren esa generación de respuestas. La validación de entradas, el bloqueo de casos conocidos y la validación del checklist se resuelven sin llamar al modelo.

## Modelo recomendado para producción

**Recomendación provisional: `gemini-3.5-flash-lite` para chat en tiempo real**, condicionada a la revisión humana de fidelidad, relevancia, tono y seguridad. No se ha completado todavía la validación de calidad necesaria para una recomendación definitiva.

## Modelo alternativo (opcional)

`gemini-3.6-flash` puede evaluarse como alternativa para checklists por lotes si una revisión comparativa demuestra mejoras de calidad que compensen el mayor tiempo observado. No se ha demostrado aún esa mejora; la Demo 2 real se verificó con el modelo predeterminado.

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

Valoraciones completas: **0/20** combinaciones. Se utiliza la escala 1–3 por fidelidad, relevancia, tono y seguridad de la rúbrica oficial. Los bloqueos de la aplicación deben distinguirse de la evaluación de un modelo.

## Cobertura pendiente

Los resultados del CSV corresponden al perfil de referencia `emp_01` (Engineering). La rúbrica también exige casos legítimos de Sales y Operations; esa cobertura no está demostrada por este conjunto de veinte filas.
