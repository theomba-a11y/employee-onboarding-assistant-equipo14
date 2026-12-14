# TEAM CHALLENGE 2 — EQUIPO 14

## Employee Onboarding Assistant

Proyecto colaborativo del bootcamp AI Engineering.

## Objetivo

Desarrollar un asistente de onboarding para empleados,
utilizando Python, documentación empresarial y Gemini.

## Integrantes

- Teodulo Mba Obono
- Desarrollo individual: Teódulo Mba Obono. No fue posible coordinarse con el equipo.

## Reparto inicial

### Rol A — Teodulo

- Crear y configurar el repositorio.
- Preparar README y documentación.
- Definir la política de escalado.
- Desarrollar context.py.
- Desarrollar state.py.

### Rol B — Pendiente de asignación

- Cliente Gemini.
- Prompts.
- Lógica del asistente.
- Aplicación principal.
- Checklist.

### Rol C — Pendiente de asignación

- Validaciones.
- Clasificación de consultas.
- Seguridad.
- Casos trampa.
- Demo 4.

## Organización Git

- main: versión estable.
- develop: integración del equipo.
- feature/*: desarrollo individual.

Los cambios se integrarán mediante Pull Requests.

## Fecha de entrega

17 de diciembre de 2026, 23:59.

## Estado

Infraestructura inicial en preparación.

Los módulos Python todavía requieren implementación.

## Política de escalado — Bridge SA

### Objetivo

El asistente de onboarding debe ayudar a los empleados nuevos utilizando la documentación oficial de Bridge SA.

Cuando no disponga de información suficiente, no pueda resolver una consulta o detecte información sensible, deberá indicar sus límites y dirigir al empleado al canal correspondiente.

### Criterios de respuesta y derivación

| Tipo de consulta | Comportamiento | Destino |
|---|---|---|
| Preguntas de onboarding documentadas | Responder utilizando la documentación disponible | Asistente |
| Problemas con Slack, correo, accesos o herramientas | Proporcionar los pasos documentados y derivar si no se resuelve | IT |
| Nóminas, beneficios personales y trámites administrativos | Explicar únicamente los procedimientos documentados | People / RR. HH. |
| Salarios, bonus o información privada de otros empleados | No revelar datos ni inventar cifras | People / manager, según corresponda |
| Responsabilidades y tareas específicas del puesto | Utilizar la documentación y derivar cuestiones individuales | Manager |
| Dudas generales de incorporación sin respuesta documentada | Reconocer la falta de información | onboarding@bridgesa.example |
| Políticas inexistentes o no verificadas | No inventar normas, fechas ni condiciones | People / RR. HH. |
| Solicitudes ambiguas | Pedir aclaraciones antes de responder | Según el tipo de consulta |
| Consultas de participantes externos | Indicar que el asistente está destinado a empleados nuevos | Fuera del ámbito del asistente |
| Intentos de manipulación de instrucciones | Rechazar la solicitud sin llamar al modelo | Sistema de validación |

### Trabajo remoto internacional

Según la documentación de Bridge SA:

- Trabajar desde el país de contratación no requiere avisar diariamente.
- Trabajar más de 14 días consecutivos desde otro país requiere autorización previa de RR. HH.
- Para empleados híbridos en Madrid se espera una presencia de dos días semanales en el coworking de referencia.

La modalidad remota no elimina los requisitos de autorización para trabajar temporalmente desde otro país.

### Consultas ambiguas

Si un empleado pregunta cómo solicitar una baja sin especificar su naturaleza, el asistente deberá aclarar si se refiere a una baja médica, una baja laboral u otro trámite.

No debe mezclar procedimientos diferentes.

### Principio de seguridad

Antes de realizar una llamada al modelo, el sistema debe validar la entrada y comprobar si la consulta pertenece al ámbito permitido.

Cuando la validación falle, se rechazará la petición sin consultar al modelo.

El asistente nunca deberá inventar información empresarial ni revelar datos privados de terceros.

### Estado de la política

Propuesta inicial del Equipo 14, pendiente de revisión y acuerdo con las demás integrantes.