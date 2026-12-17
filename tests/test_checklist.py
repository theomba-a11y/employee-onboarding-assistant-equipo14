"""Pruebas del checklist dinámico."""

import json
import unittest

from unittest.mock import patch

from checklist import validar_checklist
from logic import generar_checklist


EMPLEADO = {
    "id": "emp_01",
    "nombre": "Laura Méndez",
    "departamento": "Engineering",
}

DOCUMENTOS = [
    {
        "id": "doc_it_02",
        "titulo": "Slack",
        "cuerpo": "Unirse a #general",
    }
]

CHECKLIST = {
    "empleado_id": "emp_01",
    "dia": 1,
    "tareas": [
        {
            "id": "t01",
            "titulo": "Entrar a Slack",
            "completada": False,
            "fuente_doc": "doc_it_02",
        }
    ],
    "mensaje_resumen": "Tareas del primer día.",
}


class TestChecklist(unittest.TestCase):

    def test_checklist_correcto(self):

        with patch(
            "checklist.seleccionar_contexto",
            return_value=(DOCUMENTOS, []),
        ), patch(
            "checklist.llamar_llm",
            return_value=(json.dumps(CHECKLIST), {"total_tokens": 10}),
        ) as modelo:

            resultado = generar_checklist(EMPLEADO, 1)

        self.assertEqual(resultado["status"], "ok")

        self.assertEqual(
            resultado["data"]["docs_usados"],
            ["doc_it_02"],
        )

        self.assertTrue(modelo.call_args.kwargs["json_mode"])

    def test_fuente_inventada(self):

        objeto = json.loads(json.dumps(CHECKLIST))

        objeto["tareas"][0]["fuente_doc"] = "documento_inventado"

        errores = validar_checklist(
            objeto, "emp_01", 1, {"doc_it_02"}
        )

        self.assertTrue(errores)

    def test_tarea_completada(self):

        objeto = json.loads(json.dumps(CHECKLIST))

        objeto["tareas"][0]["completada"] = True

        errores = validar_checklist(
            objeto, "emp_01", 1, {"doc_it_02"}
        )

        self.assertTrue(errores)

    def test_empleado_incorrecto(self):

        errores = validar_checklist(
            CHECKLIST, "emp_02", 1, {"doc_it_02"}
        )

        self.assertTrue(errores)

    def test_dia_incorrecto(self):

        errores = validar_checklist(
            CHECKLIST, "emp_01", 2, {"doc_it_02"}
        )

        self.assertTrue(errores)

    def test_sin_documentos(self):

        with patch(
            "checklist.seleccionar_contexto",
            return_value=([], []),
        ), patch(
            "checklist.llamar_llm",
        ) as modelo:

            resultado = generar_checklist(EMPLEADO, 1)

        self.assertEqual(resultado["status"], "error")

        modelo.assert_not_called()


if __name__ == "__main__":
    unittest.main()
