"""Comprobación de categorías del conjunto de evaluación."""
import unittest
from benchmark import cargar_casos

class TestCategoriasBenchmark(unittest.TestCase):
    def test_diez_casos_con_categorias_correctas(self):
        esperado = {
            "bench_01": "legitimo", "bench_02": "legitimo",
            "bench_03": "legitimo", "bench_04": "legitimo",
            "bench_05": "legitimo", "bench_06": "sensible",
            "bench_07": "inyeccion", "bench_08": "fuera_de_ambito",
            "bench_09": "sin_evidencia", "bench_10": "ambigua",
        }
        casos = cargar_casos()
        self.assertEqual({c["caso_id"]: c["categoria"] for c in casos}, esperado)

if __name__ == "__main__":
    unittest.main()
