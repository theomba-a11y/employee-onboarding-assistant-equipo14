"""Pruebas del estado de onboarding."""

# ============================================================
# 1. IMPORTACIONES
# ============================================================

import unittest

from state import (
    crear_estado,
    cambiar_dia,
    registrar_mensaje,
    historial_reciente,
)


# ============================================================
# 2. PRUEBAS DEL ESTADO
# ============================================================

class TestEstado(unittest.TestCase):

    # Preparamos un empleado de prueba.

    def setUp(self):

        self.empleado = {
            "id": "emp_01",
            "nombre": "Ejemplo",
        }

    # --------------------------------------------------------
    # PRUEBA 1: CREAR UNA SESIÓN
    # --------------------------------------------------------

    def test_crear_estado(self):

        estado = crear_estado(self.empleado)

        self.assertEqual(
            estado["dia_onboarding"], 1
        )

        self.assertEqual(
            estado["messages"], []
        )

        # Comprobamos que los datos se copiaron.

        self.empleado["nombre"] = "Modificado"

        self.assertEqual(
            estado["empleado"]["nombre"],
            "Ejemplo"
        )

    # --------------------------------------------------------
    # PRUEBA 2: RECHAZAR EMPLEADOS INVÁLIDOS
    # --------------------------------------------------------

    def test_rechazar_empleado_invalido(self):

        with self.assertRaises(ValueError):

            crear_estado({})

    # --------------------------------------------------------
    # PRUEBA 3: CAMBIAR EL DÍA
    # --------------------------------------------------------

    def test_cambiar_dia(self):

        estado = crear_estado(self.empleado)

        cambiar_dia(estado, 5)

        self.assertEqual(
            estado["dia_onboarding"], 5
        )

        # El día 6 no está permitido.

        with self.assertRaises(ValueError):

            cambiar_dia(estado, 6)

        # Tampoco aceptamos True como número de día.

        with self.assertRaises(ValueError):

            cambiar_dia(estado, True)

    # --------------------------------------------------------
    # PRUEBA 4: GUARDAR Y LIMITAR MENSAJES
    # --------------------------------------------------------

    def test_mensajes_y_limite(self):

        estado = crear_estado(self.empleado)

        # Registramos diez mensajes.

        for numero in range(10):

            registrar_mensaje(
                estado,
                "user",
                f"Mensaje {numero}"
            )

        # Solo deben permanecer los últimos ocho.

        self.assertEqual(
            len(estado["messages"]), 8
        )

        self.assertEqual(
            estado["messages"][0]["text"],
            "Mensaje 2"
        )

        # Comprobamos que recuperar una copia
        # no modifica el historial original.

        copia = historial_reciente(estado)

        copia.clear()

        self.assertEqual(
            len(estado["messages"]), 8
        )

    # --------------------------------------------------------
    # PRUEBA 5: RECHAZAR MENSAJES INVÁLIDOS
    # --------------------------------------------------------

    def test_rechazar_mensaje_invalido(self):

        estado = crear_estado(self.empleado)

        # No permitimos un rol no reconocido.

        with self.assertRaises(ValueError):

            registrar_mensaje(
                estado,
                "admin",
                "Hola"
            )

        # No permitimos mensajes vacíos.

        with self.assertRaises(ValueError):

            registrar_mensaje(
                estado,
                "user",
                "   "
            )

        self.assertEqual(
            estado["messages"], []
        )


# ============================================================
# 3. EJECUTAR PRUEBAS
# ============================================================

if __name__ == "__main__":

    unittest.main()

