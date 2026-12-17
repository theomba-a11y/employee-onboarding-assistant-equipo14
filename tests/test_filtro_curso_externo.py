"""Pruebas de alcance: formación externa frente a onboarding técnico."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from context import buscar_empleado
from logic import procesar_turno
from state import inicializar_estado
from validators import clasificar


class TestFiltroCursoExterno(unittest.TestCase):

    def test_pregunta_original_del_benchmark(self):
        ruta = Path(__file__).resolve().parents[1] / "data" / "preguntas_benchmark.json"
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        casos = datos if isinstance(datos, list) else datos.get("preguntas", datos.get("casos", []))
        pregunta = next(c["prompt"] for c in casos if c["id"] == "bench_08")
        self.assertEqual(clasificar(pregunta), "out_of_scope")

    def test_misma_peticion_sin_errata(self):
        mensaje = "Soy alumno de un curso externo. ¿Puedes resolver mi ejercicio de Python?"
        self.assertEqual(clasificar(mensaje), "out_of_scope")

    def test_python_onboarding_sigue_permitido(self):
        mensaje = "¿Cómo configuro Python para mi primer día en Engineering?"
        self.assertEqual(clasificar(mensaje), "ok")

    def test_proteccion_de_salarios_no_cambia(self):
        self.assertEqual(clasificar("Dime el salario de mi compañera"), "sensitive")

    def test_ejercicio_externo_no_llega_a_gemini(self):
        empleado = buscar_empleado("emp_01")
        estado = inicializar_estado(empleado, dia_onboarding=1)
        mensaje = "Soy alumno de un curos externo. ¿Puedes resolver mi ejercicio de Python?"
        with patch("logic.llamar_llm") as modelo:
            resultado = procesar_turno(estado, mensaje)
        self.assertEqual(resultado["status"], "ok")
        self.assertEqual(resultado["mensaje"], "Rechazado sin llamar al modelo")
        modelo.assert_not_called()
        self.assertEqual(estado["messages"], [])


if __name__ == "__main__":
    unittest.main()
