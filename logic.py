"""Lógica de conversación y checklist de Bridge SA."""

# ============================================================
# 1. IMPORTACIONES
# ============================================================

from config import MAX_HISTORY

from context import seleccionar_contexto

from gemini_client import llamar_llm

from prompts import construir_prompt_chat

from validators import clasificar, validar


# ============================================================
# 2. MENSAJES DE RECHAZO
# ============================================================

MENSAJES_RECHAZO = {
    "sensitive": (
        "No puedo proporcionar datos privados de otros "
        "empleados. Consulta con People o tu manager."
    ),

    "out_of_scope": (
        "Este asistente atiende consultas de onboarding "
        "de Bridge SA. Para otras cuestiones, escribe a "
        "onboarding@bridgesa.example."
    ),
}


# ============================================================
# 3. RESPUESTAS ESTANDARIZADAS
# ============================================================

def respuesta_ok(
    mensaje: str,
    data: dict | None = None
) -> dict:
    """Construye una respuesta correcta."""

    return {
        "status": "ok",
        "mensaje": mensaje,
        "data": data or {},
    }


def respuesta_error(
    mensaje: str,
    errores: list[str]
) -> dict:
    """Construye una respuesta de error."""

    return {
        "status": "error",
        "mensaje": mensaje,
        "data": {
            "errores": errores
        },
    }


# ============================================================
# 4. PROCESAR UN TURNO DE CONVERSACIÓN
# ============================================================

def procesar_turno(
    state: dict,
    mensaje: str
) -> dict:
    """Valida la consulta y genera una respuesta."""

    # --------------------------------------------------------
    # PASO 1 — VALIDAR LA ENTRADA
    # --------------------------------------------------------

    errores = validar(mensaje)

    if errores:
        return respuesta_error(
            "Input rechazado",
            errores
        )

    # --------------------------------------------------------
    # PASO 2 — CLASIFICAR LA CONSULTA
    # --------------------------------------------------------

    categoria = clasificar(mensaje)

    # Rechazamos categorías no reconocidas.

    if categoria not in (
        "ok",
        "sensitive",
        "out_of_scope",
    ):
        return respuesta_error(
            "Clasificación no reconocida",
            ["No se puede procesar la consulta."]
        )

    # Rechazamos las consultas no permitidas
    # antes de llamar al modelo.

    if categoria != "ok":
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": MENSAJES_RECHAZO[categoria],
                "docs_usados": [],
                "metricas": None,
            }
        )

    # --------------------------------------------------------
    # PASO 3 — COMPROBAR EL ESTADO DE LA SESIÓN
    # --------------------------------------------------------

    if not isinstance(state, dict):
        return respuesta_error(
            "Estado incorrecto",
            ["El estado debe ser un diccionario."]
        )

    if not isinstance(state.get("messages"), list):
        return respuesta_error(
            "Estado incorrecto",
            ["El historial debe ser una lista."]
        )

    if not isinstance(state.get("empleado"), dict):
        return respuesta_error(
            "Estado incorrecto",
            ["Falta el perfil del empleado."]
        )

    # --------------------------------------------------------
    # PASO 4 — RECUPERAR EL PERFIL
    # --------------------------------------------------------

    empleado = state["empleado"]

    dia = state.get("dia_onboarding", 1)

    historial = state["messages"][-MAX_HISTORY:]

    # --------------------------------------------------------
    # PASO 5 — RECUPERAR EL CONTEXTO
    # --------------------------------------------------------

    try:

        docs, faq = seleccionar_contexto(
            mensaje,
            empleado,
            dia
        )

        # ----------------------------------------------------
        # PASO 6 — CONSTRUIR EL PROMPT DINÁMICO
        # ----------------------------------------------------

        prompt = construir_prompt_chat(
            empleado,
            dia,
            docs,
            faq,
            mensaje,
            historial
        )

        # ----------------------------------------------------
        # PASO 7 — CONSULTAR EL MODELO
        # ----------------------------------------------------

        texto, metricas = llamar_llm(prompt)

    except Exception as error:

        # No mostramos claves ni contenido privado
        # de las peticiones en los mensajes de error.

        detalle = type(error).__name__

        codigo = getattr(error, "code", None)

        if isinstance(codigo, int):
            detalle += f" (HTTP {codigo})"

        return respuesta_error(
            "No se pudo completar la consulta",
            [detalle]
        )

    # --------------------------------------------------------
    # PASO 8 — COMPROBAR LA RESPUESTA
    # --------------------------------------------------------

    if not isinstance(texto, str) or not texto.strip():
        return respuesta_error(
            "Respuesta vacía",
            ["El modelo no devolvió una respuesta válida."]
        )

    # --------------------------------------------------------
    # PASO 9 — ACTUALIZAR EL HISTORIAL
    # --------------------------------------------------------

    state["messages"].append({
        "role": "user",
        "text": mensaje
    })

    state["messages"].append({
        "role": "assistant",
        "text": texto
    })

    # Conservamos únicamente los últimos ocho mensajes.

    state["messages"] = state["messages"][-MAX_HISTORY:]

    # --------------------------------------------------------
    # PASO 10 — DEVOLVER EL RESULTADO
    # --------------------------------------------------------

    return respuesta_ok(
        "Turno completado",
        {
            "respuesta": texto,

            "docs_usados": [
                documento["id"]
                for documento in docs
            ],

            "metricas": metricas,
        }
    )


# ============================================================
# 5. CHECKLIST PROVISIONAL
# ============================================================

def generar_checklist(
    empleado: dict,
    dia: int
) -> dict:
    """Devuelve un checklist provisional.

    La generación dinámica y su validación se incorporarán
    en el siguiente módulo de trabajo.
    """

    checklist = {
        "empleado_id": empleado.get("id"),

        "dia": dia,

        "tareas": [
            {
                "id": "t01",

                "titulo": (
                    "Unirse a los canales obligatorios de Slack"
                ),

                "completada": False,

                "fuente_doc": "doc_it_02",
            }
        ],

        "mensaje_resumen": (
            "Checklist provisional del primer día."
        ),
    }

    return respuesta_ok(
        "Checklist provisional",
        {
            "checklist": checklist,

            "docs_usados": ["doc_it_02"],

            "metricas": None,
        }
    )
