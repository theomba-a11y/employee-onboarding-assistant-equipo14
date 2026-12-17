"""Gestión del estado de onboarding de empleados."""

from copy import deepcopy
import config


# Número máximo de mensajes que conservaremos.
MAX_HISTORY = getattr(config, "MAX_HISTORY", 8)

# Días de incorporación permitidos.
DIAS_PERMITIDOS = range(1, 6)

# Roles que pueden escribir mensajes.
ROLES_PERMITIDOS = {"user", "assistant"}


# ============================================================
# FUNCIÓN 1 — CREAR ESTADO
# ============================================================

def crear_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """Crea una sesión nueva para un empleado."""

    # Comprobamos que el empleado tenga identificador.
    if not isinstance(empleado, dict) or not empleado.get("id"):
        raise ValueError("El empleado necesita un identificador.")

    # Comprobamos el día de incorporación.
    if type(dia_onboarding) is not int or dia_onboarding not in DIAS_PERMITIDOS:
        raise ValueError("El día debe estar entre 1 y 5.")

    # Creamos el estado inicial.
    return {
        "empleado": deepcopy(empleado),
        "dia_onboarding": dia_onboarding,
        "messages": [],
    }


# ============================================================
# FUNCIÓN 2 — CAMBIAR DÍA
# ============================================================

def cambiar_dia(state: dict, nuevo_dia: int) -> dict:
    """Actualiza el día de onboarding."""

    if type(nuevo_dia) is not int or nuevo_dia not in DIAS_PERMITIDOS:
        raise ValueError("El día debe estar entre 1 y 5.")

    state["dia_onboarding"] = nuevo_dia

    return state


# ============================================================
# FUNCIÓN 3 — REGISTRAR MENSAJE
# ============================================================

def registrar_mensaje(state: dict, rol: str, texto: str) -> dict:
    """Añade un mensaje al historial."""

    # Comprobamos el rol.
    if not isinstance(rol, str) or rol not in ROLES_PERMITIDOS:
        raise ValueError("El rol debe ser 'user' o 'assistant'.")

    # Comprobamos el contenido.
    if not isinstance(texto, str) or not texto.strip():
        raise ValueError("El mensaje no puede estar vacío.")

    # Recuperamos el historial.
    historial = state.setdefault("messages", [])

    if not isinstance(historial, list):
        raise ValueError("El historial debe ser una lista.")

    # Guardamos el nuevo mensaje.
    historial.append({
        "role": rol,
        "text": texto.strip(),
    })

    # Conservamos los últimos mensajes.
    state["messages"] = historial[-MAX_HISTORY:]

    return state


# ============================================================
# FUNCIÓN 4 — RECUPERAR HISTORIAL
# ============================================================

def historial_reciente(state: dict) -> list[dict]:
    """Devuelve una copia de los últimos mensajes."""

    historial = state.get("messages", [])

    if not isinstance(historial, list):
        raise ValueError("El historial debe ser una lista.")

    return deepcopy(historial[-MAX_HISTORY:])

# ============================================================
# COMPATIBILIDAD CON EL PROGRAMA PRINCIPAL
# ============================================================

def inicializar_estado(
    empleado: dict,
    dia_onboarding: int = 1
) -> dict:
    """Inicializa el estado utilizando la función existente."""

    return crear_estado(
        empleado=empleado,
        dia_onboarding=dia_onboarding
    )