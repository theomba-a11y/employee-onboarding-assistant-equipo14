"""Carga y selección de contexto (dueño: A).

STUB del día 1: la carga de datos ya funciona; la selección devuelve los primeros
documentos sin filtrar. Mantened la firma de seleccionar_contexto.
"""

import json

from config import DATA_DIR, MAX_DOCS, MAX_FAQ


def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")


def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes para la consulta, el empleado y el día.

    TODO (A, D2): filtrar por departamento del empleado, keywords de la consulta
    y día de onboarding; máximo MAX_DOCS docs y MAX_FAQ FAQ.
    """
    return cargar_docs()[:MAX_DOCS], cargar_faq()[:MAX_FAQ]
"""Carga y selección de documentos para el onboarding."""

import json
import re
import unicodedata

from config import DATA_DIR, MAX_DOCS, MAX_FAQ


# ============================================================
# 1. PALABRAS POCO INFORMATIVAS
# ============================================================

# Estas palabras aparecen con mucha frecuencia.
# No resultan útiles para decidir qué documento recuperar.

STOPWORDS = {
    "que", "como", "cuando", "donde", "cual",
    "para", "con", "por", "del", "las", "los",
    "una", "uno", "unos", "unas", "este",
    "esta", "esto", "soy", "necesito",
    "quiero", "tengo", "puedo", "debo",
    "hoy", "mis", "tus", "sus", "dia",
    "dias", "sobre", "hacer", "desde",
    "hasta", "entre", "pero", "porque",
    "empresa", "empleado", "empleados",
    "onboarding"
}


# ============================================================
# 2. NORMALIZACIÓN
# ============================================================

def normalizar(texto: str) -> str:
    """Convierte a minúsculas y elimina tildes."""

    texto = unicodedata.normalize(
        "NFKD",
        str(texto).casefold()
    )

    return "".join(
        caracter
        for caracter in texto
        if not unicodedata.combining(caracter)
    )


def palabras_clave(texto) -> set[str]:
    """Extrae palabras relevantes de un texto."""

    # Las etiquetas pueden venir como una lista.
    if isinstance(texto, (list, tuple, set)):
        texto = " ".join(map(str, texto))

    texto = normalizar(texto)

    palabras = re.findall(r"[a-z0-9]+", texto)

    return {
        palabra
        for palabra in palabras
        if len(palabra) >= 3
        and palabra not in STOPWORDS
    }


# ============================================================
# 3. CARGA DE ARCHIVOS JSON
# ============================================================

def _cargar(nombre: str) -> list[dict]:
    """Carga una lista de registros desde data/."""

    ruta = DATA_DIR / nombre

    with ruta.open(encoding="utf-8") as archivo:
        datos = json.load(archivo)

    # Comprobamos la estructura recibida.
    if not isinstance(datos, list):
        raise ValueError(
            f"{nombre} debe contener una lista."
        )

    if not all(isinstance(item, dict) for item in datos):
        raise ValueError(
            f"{nombre} contiene registros incorrectos."
        )

    return datos


def cargar_docs() -> list[dict]:
    """Carga los documentos del onboarding."""

    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    """Carga las preguntas frecuentes."""

    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    """Busca un empleado por su identificador."""

    empleados = _cargar("empleados_demo.json")

    for empleado in empleados:

        if empleado.get("id") == empleado_id:
            return empleado

    raise ValueError(
        f"Empleado no encontrado: {empleado_id}"
    )


# ============================================================
# 4. CALCULAR COINCIDENCIAS
# ============================================================

def coincidencias(consulta: set[str], texto) -> int:
    """Cuenta palabras compartidas."""

    palabras = palabras_clave(texto)

    return len(consulta.intersection(palabras))


def puntuar(
    registro: dict,
    consulta: set[str],
    campos: tuple
) -> int:
    """Calcula la relevancia de un registro."""

    puntuacion = 0

    for campo, peso in campos:

        contenido = registro.get(campo, "")

        puntuacion += (
            coincidencias(consulta, contenido) * peso
        )

    return puntuacion


# ============================================================
# 5. COMPROBAR EL DÍA DE INCORPORACIÓN
# ============================================================

def corresponde_dia(documento: dict, dia: int) -> bool:
    """Busca etiquetas relacionadas con el día actual."""

    etiquetas = {
        normalizar(etiqueta)
        for etiqueta in documento.get("tags", [])
    }

    posibles = {
        f"dia_{dia}",
        f"dia{dia}",
        f"d{dia}"
    }

    if dia == 1:
        posibles.add("primer_dia")

    return bool(etiquetas.intersection(posibles))


# ============================================================
# 6. SELECCIONAR CONTEXTO
# ============================================================

def seleccionar_contexto(
    consulta: str,
    empleado: dict,
    dia: int
) -> tuple[list[dict], list[dict]]:
    """Selecciona documentos y FAQ relevantes."""

    # Validamos los parámetros.

    if not isinstance(consulta, str):
        raise ValueError("La consulta debe ser texto.")

    if not isinstance(empleado, dict):
        raise ValueError("El empleado debe ser un diccionario.")

    if type(dia) is not int or not 1 <= dia <= 5:
        raise ValueError("El día debe estar entre 1 y 5.")

    # Obtenemos las palabras importantes.

    palabras = palabras_clave(consulta)

    if not palabras:
        return [], []

    # Recuperamos los documentos originales.

    documentos = cargar_docs()
    preguntas = cargar_faq()

    # --------------------------------------------------------
    # PRIMERO: ORDENAR LAS FAQ
    # --------------------------------------------------------

    ranking_faq = []

    for faq in preguntas:

        puntos = puntuar(
            faq,
            palabras,
            (
                ("pregunta", 5),
                ("tags", 4),
                ("respuesta_corta", 1)
            )
        )

        if puntos > 0:
            ranking_faq.append((puntos, faq))

    # Mayor puntuación primero.
    # El identificador resuelve posibles empates.

    ranking_faq.sort(
        key=lambda item: (
            -item[0],
            str(item[1].get("id", ""))
        )
    )

    faq_elegidas = [
        faq
        for _, faq in ranking_faq[:MAX_FAQ]
    ]

    # Identificamos los documentos relacionados
    # con las preguntas frecuentes seleccionadas.

    referencias = {
        faq.get("doc_id")
        for faq in faq_elegidas
        if faq.get("doc_id")
    }

    # --------------------------------------------------------
    # SEGUNDO: ORDENAR LOS DOCUMENTOS
    # --------------------------------------------------------

    ranking_docs = []

    departamento = normalizar(
        empleado.get("departamento", "")
    )

    for documento in documentos:

        puntos = puntuar(
            documento,
            palabras,
            (
                ("titulo", 4),
                ("tags", 6),
                ("cuerpo", 1)
            )
        )

        relacionado = (
            documento.get("id") in referencias
        )

        # No incluimos documentos sin relación
        # con la consulta ni con las FAQ.

        if puntos == 0 and not relacionado:
            continue

        # Priorizamos el departamento del empleado.

        departamento_doc = normalizar(
            documento.get("departamento", "")
        )

        if departamento and departamento == departamento_doc:
            puntos += 2

        # Priorizamos el día correspondiente.

        if corresponde_dia(documento, dia):
            puntos += 2

        # Priorizamos documentos citados por las FAQ.

        if relacionado:
            puntos += 7

        ranking_docs.append(
            (puntos, documento)
        )

    ranking_docs.sort(
        key=lambda item: (
            -item[0],
            str(item[1].get("id", ""))
        )
    )

    # Aplicamos los límites del profesor.

    docs_elegidos = [
        documento
        for _, documento in ranking_docs[:MAX_DOCS]
    ]

    return docs_elegidos, faq_elegidas