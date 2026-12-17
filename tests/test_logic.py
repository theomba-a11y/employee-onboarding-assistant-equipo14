"""Pruebas del procesamiento de conversaciones."""

import unittest

from unittest.mock import patch

from context import buscar_empleado

from state import inicializar_estado

from logic import procesar_turno


# ============================================================
# PRUEBAS DEL CHAT
# ============================================================

class TestChat(unittest.TestCase):

    # Preparamos un empleado antes de cada prueba.

    def setUp(self):

        empleado = buscar_empleado("emp_01")

        self.state = inicializar_estado(
            empleado,
            dia_onboarding=1
        )

    # --------------------------------------------------------
    # PRUEBA 1 — CONVERSACIÓN CORRECTA
    # --------------------------------------------------------

    def test_chat_correcto(self):

        metricas = {
            "elapsed_ms": 10,
            "prompt_tokens": 100,
            "output_tokens": 20,
            "total_tokens": 120,
        }

        # Simulamos una respuesta de Gemini.

        with patch(
            "logic.llamar_llm",
            return_value=("Respuesta de prueba", metricas)
        ) as modelo:

            resultado = procesar_turno(
                self.state,
                "¿Qué canales de Slack necesito?"
            )

        self.assertEqual(resultado["status"], "ok")

        self.assertEqual(
            resultado["data"]["respuesta"],
            "Respuesta de prueba"
        )

        self.assertEqual(
            len(self.state["messages"]),
            2
        )

        # Comprobamos el contenido del prompt enviado.

        prompt = modelo.call_args.args[0]

        self.assertIn("Laura Méndez", prompt)

        self.assertIn("<empleado>", prompt)

        self.assertIn("doc_it_02", prompt)

    # --------------------------------------------------------
    # PRUEBA 2 — MENSAJE VACÍO
    # --------------------------------------------------------

    def test_mensaje_vacio(self):

        with patch("logic.llamar_llm") as modelo:

            resultado = procesar_turno(
                self.state,
                "   "
            )

        self.assertEqual(resultado["status"], "error")

        modelo.assert_not_called()

    # --------------------------------------------------------
    # PRUEBA 3 — CONSULTA SENSIBLE
    # --------------------------------------------------------

    def test_datos_sensibles(self):

        # Simulamos una clasificación sensible.
        # La clasificación definitiva pertenece al rol C.

        with patch(
            "logic.clasificar",
            return_value="sensitive"
        ):

            with patch("logic.llamar_llm") as modelo:

                resultado = procesar_turno(
                    self.state,
                    "Consulta de datos privados"
                )

        self.assertEqual(
            resultado["mensaje"],
            "Rechazado sin llamar al modelo"
        )

        modelo.assert_not_called()

    # --------------------------------------------------------
    # PRUEBA 4 — ERROR DE GEMINI
    # --------------------------------------------------------

    def test_error_modelo(self):

        with patch(
            "logic.llamar_llm",
            side_effect=RuntimeError("Error simulado")
        ):

            resultado = procesar_turno(
                self.state,
                "¿Cuándo empieza la bienvenida?"
            )

        self.assertEqual(resultado["status"], "error")

        # Un error de API no debe alterar el historial.

        self.assertEqual(
            self.state["messages"],
            []
        )

    # --------------------------------------------------------
    # PRUEBA 5 — HISTORIAL ACOTADO
    # --------------------------------------------------------

    def test_historial_limitado(self):

        # Preparamos doce mensajes antiguos.

        self.state["messages"] = [
            {
                "role": "user",
                "text": f"anterior_{numero}"
            }
            for numero in range(12)
        ]

        with patch(
            "logic.llamar_llm",
            return_value=("Respuesta de prueba", {})
        ) as modelo:

            resultado = procesar_turno(
                self.state,
                "¿Qué debo hacer hoy?"
            )

        self.assertEqual(resultado["status"], "ok")

        # El historial final debe tener ocho mensajes.

        self.assertEqual(
            len(self.state["messages"]),
            8
        )

        # El prompt no debe contener mensajes antiguos
        # que estén fuera del límite.

        prompt = modelo.call_args.args[0]

        self.assertNotIn("anterior_0", prompt)

        self.assertIn("anterior_11", prompt)


# ============================================================
# EJECUTAR PRUEBAS
# ============================================================

if __name__ == "__main__":

    unittest.main()
