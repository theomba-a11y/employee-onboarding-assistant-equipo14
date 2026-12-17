"""Pruebas del sistema de selección de contexto."""

import unittest
from copy import deepcopy

from config import MAX_DOCS, MAX_FAQ

from context import (
    cargar_docs,
    cargar_faq,
    buscar_empleado,
    seleccionar_contexto,
)


# ============================================================
# PRUEBAS DEL MÓDULO DE CONTEXTO
# ============================================================

class TestContexto(unittest.TestCase):

    # Preparamos los datos antes de cada prueba.

    def setUp(self):

        self.empleado = buscar_empleado("emp_01")

        self.consulta = (
            "¿A qué canales de Slack tengo que unirme hoy?"
        )

    # ========================================================
    # PRUEBA 1: CARGAR DOCUMENTOS
    # ========================================================

    def test_cargar_documentos(self):

        documentos = cargar_docs()

        self.assertIsInstance(documentos, list)

        self.assertEqual(len(documentos), 13)

    # ========================================================
    # PRUEBA 2: CARGAR FAQ
    # ========================================================

    def test_cargar_faq(self):

        preguntas = cargar_faq()

        self.assertIsInstance(preguntas, list)

        self.assertEqual(len(preguntas), 16)

    # ========================================================
    # PRUEBA 3: BUSCAR EMPLEADO
    # ========================================================

    def test_buscar_empleado(self):

        self.assertEqual(
            self.empleado["id"],
            "emp_01"
        )

        self.assertEqual(
            self.empleado["nombre"],
            "Laura Méndez"
        )

    # ========================================================
    # PRUEBA 4: EMPLEADO INEXISTENTE
    # ========================================================

    def test_empleado_inexistente(self):

        with self.assertRaises(ValueError):

            buscar_empleado("empleado_inexistente")

    # ========================================================
    # PRUEBA 5: RESPETAR LÍMITES
    # ========================================================

    def test_limites_contexto(self):

        documentos, preguntas = seleccionar_contexto(
            self.consulta,
            self.empleado,
            1
        )

        # Máximo tres documentos.

        self.assertLessEqual(
            len(documentos),
            MAX_DOCS
        )

        # Máximo dos preguntas frecuentes.

        self.assertLessEqual(
            len(preguntas),
            MAX_FAQ
        )

    # ========================================================
    # PRUEBA 6: PRIORIDAD DEL DOCUMENTO DE SLACK
    # ========================================================

    def test_prioridad_slack(self):

        documentos, preguntas = seleccionar_contexto(
            self.consulta,
            self.empleado,
            1
        )

        # Comprobamos que hay documentos.

        self.assertTrue(documentos)

        # El documento de Slack debe ser el primero.

        self.assertEqual(
            documentos[0]["id"],
            "doc_it_02"
        )

    # ========================================================
    # PRUEBA 7: FAQ RELEVANTE
    # ========================================================

    def test_faq_relevante(self):

        documentos, preguntas = seleccionar_contexto(
            self.consulta,
            self.empleado,
            1
        )

        # Comprobamos que hay preguntas frecuentes.

        self.assertTrue(preguntas)

        # La primera FAQ debe tratar sobre Slack.

        self.assertEqual(
            preguntas[0]["id"],
            "faq_03"
        )

    # ========================================================
    # PRUEBA 8: CONSULTA VACÍA
    # ========================================================

    def test_consulta_vacia(self):

        documentos, preguntas = seleccionar_contexto(
            "",
            self.empleado,
            1
        )

        self.assertEqual(documentos, [])

        self.assertEqual(preguntas, [])

    # ========================================================
    # PRUEBA 9: DÍA INVÁLIDO
    # ========================================================

    def test_dia_invalido(self):

        with self.assertRaises(ValueError):

            seleccionar_contexto(
                self.consulta,
                self.empleado,
                8
            )

    # ========================================================
    # PRUEBA 10: NO MODIFICAR AL EMPLEADO
    # ========================================================

    def test_empleado_no_modificado(self):

        # Creamos una copia independiente.

        copia = deepcopy(self.empleado)

        # Ejecutamos la selección de contexto.

        seleccionar_contexto(
            self.consulta,
            self.empleado,
            1
        )

        # Comprobamos que los datos siguen iguales.

        self.assertEqual(
            self.empleado,
            copia
        )


# ============================================================
# EJECUTAR PRUEBAS
# ============================================================

if __name__ == "__main__":

    unittest.main()