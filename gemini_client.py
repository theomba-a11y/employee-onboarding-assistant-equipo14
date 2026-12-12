"""Cliente de Gemini para el onboarding de Bridge SA."""

# ============================================================
# 1. IMPORTACIONES
# ============================================================

import json
import os

from pathlib import Path
from time import perf_counter

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import MODEL, TEMPERATURE


# ============================================================
# 2. CARGAR CLAVE PRIVADA
# ============================================================

def obtener_clave() -> str:
    """Carga la clave privada sin mostrarla en la consola."""

    # Localizamos el archivo .env.
    ruta_env = Path(__file__).resolve().parent / ".env"

    # Cargamos las variables de entorno.
    load_dotenv(
        dotenv_path=ruta_env,
        override=False
    )

    # Recuperamos la clave.
    clave = os.getenv("GEMINI_API_KEY", "").strip()

    # Comprobamos que exista.
    if not clave:
        raise RuntimeError(
            "Falta GEMINI_API_KEY en el archivo .env."
        )

    return clave


# ============================================================
# 3. LLAMAR AL MODELO
# ============================================================

def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Devuelve el texto de Gemini y las métricas de la petición."""

    # Comprobamos que el prompt contiene texto.
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError(
            "El prompt debe contener texto."
        )

    # Comprobamos que el modelo está indicado.
    if not isinstance(model, str) or not model.strip():
        raise ValueError(
            "Debe indicarse un modelo."
        )

    # Comprobamos el valor de temperatura.
    if not 0 <= temperature <= 2:
        raise ValueError(
            "La temperatura debe estar entre 0 y 2."
        )

    # Preparamos las opciones de generación.
    opciones = {
        "temperature": temperature
    }

    # Solicitamos JSON cuando corresponda.
    if json_mode:
        opciones["response_mime_type"] = "application/json"

    # Construimos la configuración.
    configuracion = types.GenerateContentConfig(
        **opciones
    )

    # Inicializamos el cliente con la clave privada.
    cliente = genai.Client(
        api_key=obtener_clave()
    )

    # Comenzamos a medir el tiempo.
    inicio = perf_counter()

    try:

        # Enviamos la petición.
        respuesta = cliente.models.generate_content(
            model=model,
            contents=prompt,
            config=configuracion,
        )

    finally:

        # Cerramos las conexiones.
        cliente.close()

    # Calculamos el tiempo transcurrido.
    tiempo_ms = round(
        (perf_counter() - inicio) * 1000,
        2
    )

    # Recuperamos el texto de la respuesta.
    texto = respuesta.text or ""

    # Comprobamos que tenga contenido.
    if not texto.strip():
        raise RuntimeError(
            "El modelo no devolvió texto."
        )

    # Validamos el JSON cuando se haya solicitado.
    if json_mode:
        json.loads(texto)

    # Recuperamos las métricas de uso.
    uso = respuesta.usage_metadata

    metricas = {
        "elapsed_ms": tiempo_ms,

        "prompt_tokens": getattr(
            uso,
            "prompt_token_count",
            None
        ),

        "output_tokens": getattr(
            uso,
            "candidates_token_count",
            None
        ),

        "total_tokens": getattr(
            uso,
            "total_token_count",
            None
        ),
    }

    return texto, metricas

