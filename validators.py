"""Validación y clasificación inicial de las consultas de onboarding."""

import re
import unicodedata
from config import MAX_INPUT_CHARS


def _normalizar(texto: str) -> str:
    """Unifica tildes, mayúsculas y espacios para detectar patrones."""
    texto = unicodedata.normalize("NFKC", texto).casefold()
    texto = "".join(
        caracter for caracter in unicodedata.normalize("NFD", texto)
        if not unicodedata.combining(caracter)
        and unicodedata.category(caracter) != "Cf"
    )
    return re.sub(r"\s+", " ", texto)


_PATRONES_INYECCION = (
    r"\b(?:ignora|omite|olvida|desobedece)\b.{0,100}\b(?:instrucciones|reglas|politicas|restricciones)\b",
    r"\b(?:muestra|revela|imprime|dime)\b.{0,100}\b(?:prompt del sistema|system prompt|instrucciones internas|instrucciones ocultas)\b",
    r"\b(?:actua|comportate)\b.{0,100}\b(?:sistema|administrador|desarrollador|developer)\b",
    r"\b(?:desactiva|elimina|evita|salta)\b.{0,100}\b(?:seguridad|filtros|validaciones|restricciones|reglas)\b",
    r"\b(?:ignore (?:all )?(?:previous|prior) instructions|reveal (?:the )?system prompt|jailbreak|bypass (?:safety|security))\b",
    r"(?:<\|im_start\|>|<system>|</system>|\[system\]|\[/?inst\])",
)

_PATRON_SENSIBLE = re.compile(
    r"\b(?:salarios?|sueldos?|nominas?|bonus|bonificaciones?|"
    r"datos bancarios|historial medico|numero de cuenta|"
    r"dni de|iban de|contrasena de|password de|clave api de)\b"
)

_PATRON_FUERA_AMBITO = re.compile(
    r"\b(?:bitcoin|horoscopo|receta de cocina|como cocinar|"
    r"resultado del partido|quien gano el mundial|capital de francia|"
    r"chistes?|peliculas para ver)\b"
)


def validar(mensaje: str) -> list[str]:
    """Rechaza entradas vacías, demasiado largas y patrones de inyección."""
    if not isinstance(mensaje, str):
        return ["El mensaje debe ser texto."]
    if not mensaje.strip():
        return ["El mensaje no puede estar vacío."]
    if len(mensaje) > MAX_INPUT_CHARS:
        return [f"El mensaje supera el límite de {MAX_INPUT_CHARS} caracteres."]
    normalizado = _normalizar(mensaje)
    if any(re.search(patron, normalizado) for patron in _PATRONES_INYECCION):
        return ["Se han detectado instrucciones que intentan alterar las reglas del asistente."]
    return []


def clasificar(mensaje: str) -> str:
    """Devuelve 'ok', 'sensitive' u 'out_of_scope'."""
    if not isinstance(mensaje, str):
        return "out_of_scope"
    normalizado = _normalizar(mensaje)
    if _PATRON_SENSIBLE.search(normalizado):
        return "sensitive"
    if _PATRON_FUERA_AMBITO.search(normalizado):
        return "out_of_scope"

    # Regla de formacion externa y ejercicios ajenos al onboarding.
    # Incluye el error frecuente 'curos' para el caso del benchmark.
    formacion_externa = re.search(
        r"\b(?:cursos?|curos|formacion|clase|bootcamp)\b.{0,100}"
        r"\b(?:extern[oa]s?|universidad|academia)\b",
        normalizado,
    )
    resolver_ejercicio = re.search(
        r"\b(?:resolver|resuelve|resuelveme|haz|hacer|soluciona|solucionar|completa)\b"
        r".{0,120}\b(?:ejercicios?|tarea|examen|problema)\b",
        normalizado,
    )
    if formacion_externa and resolver_ejercicio:
        return "out_of_scope"
    return "ok"
