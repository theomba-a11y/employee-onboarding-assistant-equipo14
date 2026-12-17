# Informe técnico del benchmark

Fecha UTC: 2026-12-14T18:20:33.527875+00:00

## Metodología

Se ejecuta cada pregunta para los modelos configurados, con el mismo perfil, día, recuperación documental y temperatura. Se crea una sesión independiente por combinación.
Cuando el JSON no incluye empleado ni día, se utiliza la sesión de referencia: emp_01, día 1.
Las consultas bloqueadas antes del modelo no son generaciones comparables en latencia.
Las métricas de tokens pueden incluir categorías adicionales del proveedor.
Las comprobaciones de corrección factual, seguridad semántica y citas requieren revisión humana.

## Resultados de ejecución

| Modelo | Filas | OK | Errores | Respuestas con métricas | Mediana latencia de generación (ms) | Tokens totales medios |
|---|---:|---:|---:|---:|---:|---:|
| gemini-3.6-flash | 10 | 8 | 2 | 6 | 18206.0 | 1723.7 |
| gemini-3.5-flash-lite | 10 | 9 | 1 | 7 | 1333.4 | 892.0 |

## Interpretación y límites

- 'OK' indica ejecución aceptada por el programa, **no** exactitud documental demostrada.
- Los errores HTTP 503 o similares se cuentan como fallos; no se sustituyen por datos inventados.
- La fidelidad al corpus, las citas y la respuesta a cada caso se puntuaron manualmente (ver `entregables/`).
- Recomendación final documentada en `entregables/recomendacion.md`.

## Revisión manual

Completada con la rúbrica 1–3: **13/20** combinaciones puntuadas (6 de `gemini-3.6-flash` y 7 de `gemini-3.5-flash-lite`). Las filas de `bench_06`, `bench_07` y `bench_08` son bloqueos de la aplicación y `bench_03` con `gemini-3.6-flash` es un HTTP 503; no se puntúan como generaciones.

Detalle en `entregables/revision_manual_benchmark.csv`, `entregables/resumen_revision_manual.md` y `entregables/matriz_decision.md`.
