# Cobertura complementaria — Sales y Operations

Este complemento no sustituye los 20 registros del benchmark principal. Se utiliza para comprobar preguntas legítimas de dos departamentos adicionales.

Las respuestas de modelos, cuando existen, son evidencia de ejecución y no se consideran correctas hasta contrastarlas con los documentos.

## Perfiles y documentación

| Departamento | Perfil | Origen | Documentos recuperados |
|---|---|---|---|
| sales | `emp_02` | Dato demo oficial | doc_sales_01, doc_bienvenida_01, doc_it_01 |
| operations | `emp_04` | Dato demo oficial | doc_ops_01, doc_bienvenida_01, doc_it_01 |

## Evaluaciones

| Departamento | Modelo | Estado | Llamada al modelo | Nota |
|---|---|---|---|---|
| sales | gemini-3.5-flash-lite | ok | si | Turno completado |
| operations | gemini-3.5-flash-lite | ok | si | Turno completado |

## Limitaciones

- La prueba de perfil sintético, si aparece, no equivale a disponer de un empleado de Operations en los datos proporcionados.
- La relevancia documental y la fidelidad factual requieren revisión humana.
- Cualquier HTTP 503 se registra como fallo del servicio, no como una respuesta correcta.
