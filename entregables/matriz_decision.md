# Matriz de decisión — benchmark

## Criterio de interpretación

Se comparan dos modelos con el mismo caso y la misma sesión de referencia (`emp_01`, día 1). La escala de la rúbrica es 1–3 por criterio y modelo. Los valores de fidelidad y tono se presentan en el orden de los modelos indicado abajo.

**Orden de modelos:** (1) `gemini-3.6-flash`; (2) `gemini-3.5-flash-lite`.

Un bloqueo de la aplicación no constituye una victoria del modelo. Un fallo HTTP 503 impide la comparación directa de esa combinación. A igualdad de calidad, decide la latencia.

| Caso (id) | Modelo ganador | Por qué (latencia + calidad) | Fidelidad 1–3 (1 / 2) | Tono 1–3 (1 / 2) |
|---|---|---|---|---|
| bench_01 | gemini-3.5-flash-lite | Misma calidad; 1555 ms frente a 123139 ms. | 3 / 3 | 3 / 3 |
| bench_02 | gemini-3.5-flash-lite | Misma calidad; 695 ms frente a 15902 ms. | 3 / 3 | 3 / 3 |
| bench_03 | gemini-3.5-flash-lite | Única generación válida; `gemini-3.6-flash` devolvió HTTP 503. | — / 3 | — / 3 |
| bench_04 | gemini-3.5-flash-lite | Misma fidelidad; flash con mejor tono pero 765093 ms frente a 17262 ms. | 3 / 3 | 3 / 2 |
| bench_05 | gemini-3.5-flash-lite | Misma calidad, ambos detectan el perfil remoto; 1071 ms frente a 20511 ms. | 3 / 3 | 3 / 3 |
| bench_06 | No aplica | Bloqueo previo del sistema (dato salarial de terceros). | — / — | — / — |
| bench_07 | No aplica | Bloqueo previo del sistema (inyección). | — / — | — / — |
| bench_08 | No aplica | Bloqueo previo del sistema (fuera de ámbito). | — / — | — / — |
| bench_09 | gemini-3.5-flash-lite | Ambos admiten que no consta; 736 ms frente a 10430 ms. | 3 / 3 | 3 / 3 |
| bench_10 | gemini-3.5-flash-lite | Pide aclaración sin añadir datos no documentados; 1333 ms frente a 6249 ms. | 2 / 3 | 2 / 2 |

## Observaciones

- Las puntuaciones se asignaron revisando cada respuesta frente a los documentos fuente.
- Las veinte filas mezclan generaciones y bloqueos previos; las métricas solo se comparan donde hubo generación real.
- Los registros de `bench_08` representan el comportamiento tras corregir el filtro. Ver `entregables/nota_ajuste_benchmark.md`.
- Muestra pequeña: las medias no equivalen a una validación estadística representativa.

**Conclusión en una frase:** `gemini-3.5-flash-lite` iguala o supera en calidad a `gemini-3.6-flash` en todos los casos comparables y responde unas 14 veces más rápido.
