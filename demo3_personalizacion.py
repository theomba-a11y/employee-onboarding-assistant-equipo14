"""Demo 3: personalización del asistente de onboarding."""

import argparse
from config import MODELS

from context import buscar_empleado, seleccionar_contexto
from prompts import construir_prompt_chat
from state import inicializar_estado
from logic import procesar_turno


# ============================================================
# 1. CONFIGURACIÓN DE LA DEMOSTRACIÓN
# ============================================================

EMPLEADOS = ("emp_02", "emp_03")

DIA = 1

PREGUNTA = (
    "¿Puedo trabajar desde otro país durante tres semanas?"
)


# ============================================================
# 2. PREPARAR UN EMPLEADO
# ============================================================

def preparar_caso(empleado_id):
    """Construye el contexto personalizado sin usar la API."""

    empleado = buscar_empleado(empleado_id)

    if not isinstance(empleado, dict):
        raise ValueError("Empleado inexistente.")

    documentos, preguntas_frecuentes = seleccionar_contexto(
        PREGUNTA,
        empleado,
        DIA,
    )

    prompt = construir_prompt_chat(
        empleado,
        DIA,
        documentos,
        preguntas_frecuentes,
        PREGUNTA,
        [],
    )

    # Comprobamos que el prompt contiene el perfil.
    for campo in ("nombre", "departamento", "modalidad"):

        valor = empleado.get(campo)

        if valor and str(valor) not in prompt:
            raise AssertionError(
                f"Falta personalización del campo: {campo}"
            )

    if PREGUNTA not in prompt:
        raise AssertionError(
            "La pregunta no aparece en el prompt."
        )

    return {
        "empleado": empleado,
        "documentos": documentos,
        "faq": preguntas_frecuentes,
        "prompt": prompt,
    }


# ============================================================
# 3. EJECUTAR LA DEMOSTRACIÓN
# ============================================================

def ejecutar(real=False, modelo=None):
    """Compara dos perfiles sobre la misma política."""

    errores = []

    for empleado_id in EMPLEADOS:

        caso = preparar_caso(empleado_id)

        empleado = caso["empleado"]

        print("\n" + "=" * 55)
        print("EMPLEADO:", empleado.get("nombre"))
        print("DEPARTAMENTO:", empleado.get("departamento"))
        print("MODALIDAD:", empleado.get("modalidad"))
        print("DÍA:", DIA)
        print("PREGUNTA:", PREGUNTA)

        print(
            "DOCUMENTOS:",
            [
                documento.get("id")
                for documento in caso["documentos"]
            ],
        )

        print(
            "FAQ:",
            [
                pregunta.get("id")
                for pregunta in caso["faq"]
            ],
        )

        print(
            "PROMPT PERSONALIZADO:",
            "CORRECTO",
        )

        # La primera ejecución es completamente local.
        if not real:
            continue

        # Creamos una sesión independiente por empleado.
        estado = inicializar_estado(
            empleado,
            dia_onboarding=DIA,
        )

        # Ejecutamos una consulta real a Gemini.
        resultado = procesar_turno(
            estado,
            PREGUNTA,
            modelo=modelo,
        )

        print("\nESTADO:", resultado.get("status"))
        print("MENSAJE:", resultado.get("mensaje"))

        datos = resultado.get("data", {})

        if (
            resultado.get("status") == "ok"
            and resultado.get("mensaje") == "Turno completado"
        ):
            print("\nRESPUESTA:")
            print(datos.get("respuesta"))

            print("\nMÉTRICAS:")
            print(datos.get("metricas"))

            print(
                "\nMENSAJES EN HISTORIAL:",
                len(estado["messages"]),
            )

        else:
            print("ERRORES:", datos.get("errores", []))

            errores.append(empleado_id)

    if errores:
        raise SystemExit(
            "Demo 3 incompleta. Revisar empleados: "
            + ", ".join(errores)
        )

    print("\nDEMOSTRACIÓN FINALIZADA")


# ============================================================
# 4. ENTRADA DEL PROGRAMA
# ============================================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--real",
        action="store_true",
        help="Realiza dos consultas reales a Gemini.",
    )

    parser.add_argument(
        "--modelo",
        choices=MODELS,
        default=None,
        help="Modelo Gemini para la demostración real.",
    )

    argumentos = parser.parse_args()

    ejecutar(real=argumentos.real, modelo=argumentos.modelo)
