"""Pruebas de personalización de la Demo 3."""

import unittest
from unittest.mock import patch

from context import cargar_docs
from demo3_personalizacion import (
    EMPLEADOS,
    PREGUNTA,
    preparar_caso,
)


class TestDemo3Personalizacion(unittest.TestCase):

    # ========================================================
    # PRUEBA 1 — DOS EMPLEADOS DIFERENTES
    # ========================================================

    def test_perfiles_diferentes(self):

        pablo = preparar_caso(EMPLEADOS[0])
        sofia = preparar_caso(EMPLEADOS[1])

        self.assertNotEqual(
            pablo["empleado"]["id"],
            sofia["empleado"]["id"],
        )

        self.assertNotEqual(
            pablo["empleado"]["departamento"],
            sofia["empleado"]["departamento"],
        )

    # ========================================================
    # PRUEBA 2 — PERFIL INCLUIDO EN EL PROMPT
    # ========================================================

    def test_prompt_personalizado(self):

        for empleado_id in EMPLEADOS:

            caso = preparar_caso(empleado_id)

            empleado = caso["empleado"]
            prompt = caso["prompt"]

            self.assertIn(
                empleado["nombre"],
                prompt,
            )

            self.assertIn(
                empleado["departamento"],
                prompt,
            )

            self.assertIn(
                PREGUNTA,
                prompt,
            )

    # ========================================================
    # PRUEBA 3 — DOCUMENTOS CON REFERENCIAS REALES
    # ========================================================

    def test_documentos_existentes(self):

        identificadores = {
            documento["id"]
            for documento in cargar_docs()
        }

        for empleado_id in EMPLEADOS:

            caso = preparar_caso(empleado_id)

            self.assertTrue(caso["documentos"])

            for documento in caso["documentos"]:

                self.assertIn(
                    documento["id"],
                    identificadores,
                )

    # ========================================================
    # PRUEBA 4 — SIN LLAMADAS EXTERNAS
    # ========================================================

    def test_preparacion_no_consume_api(self):

        with patch("logic.llamar_llm") as modelo:

            preparar_caso(EMPLEADOS[0])
            preparar_caso(EMPLEADOS[1])

        modelo.assert_not_called()


if __name__ == "__main__":
    unittest.main()
