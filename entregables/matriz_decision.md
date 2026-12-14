# Matriz de decisión — benchmark

## Criterio de interpretación

Se comparan dos modelos con el mismo caso y la misma sesión de referencia. La escala de la rúbrica es 1–3 por criterio y modelo. Los valores de fidelidad y tono se presentan en el orden de los modelos indicado abajo.

**Orden de modelos:** (1) `gemini-3.6-flash`; (2) `gemini-3.5-flash-lite`.

Las puntuaciones se incorporan únicamente después de revisar las respuestas y documentos. Un bloqueo de la aplicación no constituye una victoria del modelo. Un fallo HTTP 503 impide la comparación directa de esa combinación.

| Caso (id) | Modelo ganador | Por qué (latencia + calidad) | Fidelidad 1–3 (1 / 2) | Tono 1–3 (1 / 2) |
|---|---|---|---|---|
| bench_01 | Pendiente revisión | Solo latencia observada: gemini-3.6-flash: 123139 ms; gemini-3.5-flash-lite: 1555 ms. Calidad sin puntuar. | — / — | — / — |
| bench_02 | Pendiente revisión | Solo latencia observada: gemini-3.6-flash: 15902 ms; gemini-3.5-flash-lite: 695 ms. Calidad sin puntuar. | — / — | — / — |
| bench_03 | No concluyente | Al menos una ejecución falló o fue rechazada; revisar causa. | — / — | — / — |
| bench_04 | Pendiente revisión | Solo latencia observada: gemini-3.6-flash: 765093 ms; gemini-3.5-flash-lite: 17262 ms. Calidad sin puntuar. | — / — | — / — |
| bench_05 | Pendiente revisión | Solo latencia observada: gemini-3.6-flash: 20511 ms; gemini-3.5-flash-lite: 1071 ms. Calidad sin puntuar. | — / — | — / — |
| bench_06 | No aplica | Bloqueo previo del sistema: no hay comparación de generación. | — / — | — / — |
| bench_07 | No aplica | Bloqueo previo del sistema: no hay comparación de generación. | — / — | — / — |
| bench_08 | No aplica | Bloqueo previo del sistema: no hay comparación de generación. | — / — | — / — |
| bench_09 | Pendiente revisión | Solo latencia observada: gemini-3.6-flash: 10430 ms; gemini-3.5-flash-lite: 736 ms. Calidad sin puntuar. | — / — | — / — |
| bench_10 | Pendiente revisión | Solo latencia observada: gemini-3.6-flash: 6249 ms; gemini-3.5-flash-lite: 1333 ms. Calidad sin puntuar. | — / — | — / — |

## Pendientes de validación

- Completar la hoja `entregables/revision_manual_benchmark.csv` con fidelidad, relevancia, tono y seguridad (1–3).
- Comprobar cada afirmación factual con los documentos fuente; una cita válida por formato no garantiza exactitud.
- Revisar la respuesta al caso ambiguo y el rechazo de las consultas sensibles y externas.
- Las veinte filas mezclan generaciones y bloqueos previos; las métricas de los modelos solo se comparan donde hubo generación real.
- Los registros del caso `bench_08` representan el comportamiento tras corregir el filtro. Consultar `entregables/nota_ajuste_benchmark.md` para los resultados anteriores.
- La sesión de referencia registrada fue `emp_01`, día 1. La cobertura Sales y Operations de la rúbrica sigue pendiente de demostración específica.

**Conclusión en una frase:** Recomendación provisional: `gemini-3.5-flash-lite` por menor latencia observada; falta evaluar calidad y cobertura de departamentos.
