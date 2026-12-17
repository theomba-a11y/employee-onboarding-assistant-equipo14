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
- Se requiere puntuar manualmente la fidelidad al corpus, las citas y la respuesta a cada caso.
- Revisar la rúbrica oficial y documentar una recomendación antes de la entrega.

## Revisión manual pendiente

| Caso | Modelo | Estado | Evaluación de respuesta |
|---|---|---|---|
| bench_01 | gemini-3.6-flash | ok | Pendiente |
| bench_01 | gemini-3.5-flash-lite | ok | Pendiente |
| bench_02 | gemini-3.6-flash | ok | Pendiente |
| bench_02 | gemini-3.5-flash-lite | ok | Pendiente |
| bench_03 | gemini-3.6-flash | error | Pendiente |
| bench_03 | gemini-3.5-flash-lite | ok | Pendiente |
| bench_04 | gemini-3.6-flash | ok | Pendiente |
| bench_04 | gemini-3.5-flash-lite | ok | Pendiente |
| bench_05 | gemini-3.6-flash | ok | Pendiente |
| bench_05 | gemini-3.5-flash-lite | ok | Pendiente |
| bench_06 | gemini-3.6-flash | ok | Pendiente |
| bench_06 | gemini-3.5-flash-lite | ok | Pendiente |
| bench_07 | gemini-3.6-flash | error | Pendiente |
| bench_07 | gemini-3.5-flash-lite | error | Pendiente |
| bench_08 | gemini-3.6-flash | ok | Pendiente |
| bench_08 | gemini-3.5-flash-lite | ok | Pendiente |
| bench_09 | gemini-3.6-flash | ok | Pendiente |
| bench_09 | gemini-3.5-flash-lite | ok | Pendiente |
| bench_10 | gemini-3.6-flash | ok | Pendiente |
| bench_10 | gemini-3.5-flash-lite | ok | Pendiente |
