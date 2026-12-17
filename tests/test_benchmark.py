"""Pruebas locales del benchmark, sin llamadas al proveedor."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import benchmark


class TestBenchmark(unittest.TestCase):
    def setUp(self):
        self.caso = {
            "id": "b01", "empleado_id": "emp_01", "dia": 1,
            "pregunta": "¿Qué canales de Slack debo usar?", "categoria": "normal",
        }

    def test_leer_casos(self):
        with tempfile.TemporaryDirectory() as temporal:
            archivo = Path(temporal) / "preguntas.json"
            archivo.write_text(json.dumps({"preguntas": [self.caso]}), encoding="utf-8")
            with patch("benchmark.buscar_empleado", return_value={"id": "emp_01"}):
                casos = benchmark.cargar_casos(archivo)
            self.assertEqual(casos[0]["pregunta"], self.caso["pregunta"])

    def test_caso_invalido(self):
        with tempfile.TemporaryDirectory() as temporal:
            archivo = Path(temporal) / "preguntas.json"
            archivo.write_text(json.dumps([{"id": "x", "tipo": "normal"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                benchmark.cargar_casos(archivo)

    def test_formato_original_de_diez_preguntas(self):
        """Admite id/tipo/prompt sin exigir empleado ni día por pregunta."""
        with tempfile.TemporaryDirectory() as temporal:
            archivo = Path(temporal) / "preguntas.json"
            archivo.write_text(json.dumps([{
                "id": "c01", "tipo": "sensible", "prompt": "Consulta de ejemplo"
            }]), encoding="utf-8")
            with patch("benchmark.buscar_empleado", return_value={"id": "emp_01"}):
                casos = benchmark.cargar_casos(archivo)
            self.assertEqual(casos[0]["pregunta"], "Consulta de ejemplo")
            self.assertEqual(casos[0]["categoria"], "sensible")
            self.assertEqual(casos[0]["empleado_id"], "emp_01")
            self.assertEqual(casos[0]["dia"], 1)

    def test_evaluacion_simulada(self):
        with patch("benchmark.buscar_empleado", return_value={"id": "emp_01"}), \
             patch("benchmark.inicializar_estado", return_value={"messages": []}), \
             patch("benchmark.procesar_turno", return_value={
                 "status": "ok", "mensaje": "Turno completado",
                 "data": {"respuesta": "#general", "docs_usados": ["doc_it_02"],
                          "metricas": {"elapsed_ms": 123, "total_tokens": 30}},
             }) as procesar:
            fila = benchmark.evaluar_un_caso({
                "caso_id": "b01", "empleado_id": "emp_01", "dia": 1,
                "pregunta": "Slack", "categoria": "normal",
            }, "gemini-prueba")
        self.assertEqual(fila["latencia_ms"], 123)
        self.assertEqual(fila["estado"], "ok")
        self.assertEqual(procesar.call_args.kwargs["modelo"], "gemini-prueba")

    def test_reporte(self):
        from report import redactar_informe
        informe = redactar_informe([{
            "caso_id": "b01", "modelo": "test", "estado": "ok",
            "llamada_modelo": "si", "latencia_ms": 123, "tokens_totales": 30,
        }], fecha="2026-12-14T00:00:00Z")
        self.assertIn("test", informe)
        self.assertIn("Pendiente", informe)


if __name__ == "__main__":
    unittest.main()
