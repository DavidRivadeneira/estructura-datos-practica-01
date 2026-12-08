"""Pruebas de los registros Integrante y Aporte (encapsulamiento y validación)."""

import unittest

from modelo.aporte import Aporte
from modelo.integrante import Integrante


class PruebasIntegrante(unittest.TestCase):
    def setUp(self):
        self.integrante = Integrante("1712345675", "ana lucía pérez mora", "analista")

    def test_propiedades(self):
        self.assertEqual(self.integrante.cedula, "1712345675")
        self.assertEqual(self.integrante.nombres, "Ana Lucía Pérez Mora")
        self.assertEqual(self.integrante.cargo, "Analista")
        self.assertEqual(self.integrante.nombre_corto, "Ana Pérez")

    def test_setter_rechaza_dato_no_valido_y_conserva_el_anterior(self):
        with self.assertRaises(ValueError):
            self.integrante.nombres = "Ana"
        self.assertEqual(self.integrante.nombres, "Ana Lucía Pérez Mora")

    def test_cedula_es_de_solo_lectura(self):
        with self.assertRaises(AttributeError):
            self.integrante.cedula = "0204187355"

    def test_atributos_privados_no_accesibles(self):
        with self.assertRaises(AttributeError):
            _ = self.integrante.__cedula

    def test_slots_impiden_agregar_campos(self):
        with self.assertRaises(AttributeError):
            self.integrante.telefono = "0991234567"

    def test_cedula_no_valida_no_crea_el_registro(self):
        with self.assertRaises(ValueError):
            Integrante("1712345674", "Ana Pérez", "Analista")


class PruebasAporte(unittest.TestCase):
    def test_estado_caracter_se_convierte_en_logico(self):
        aporte = Aporte("1712345675", 3, 20, "A")
        self.assertIs(aporte.al_dia, True)
        self.assertIsInstance(aporte.valor, float)
        aporte.estado = "p"
        self.assertEqual(aporte.estado, "P")
        self.assertIs(aporte.al_dia, False)
        self.assertEqual(aporte.descripcion_estado, "Pendiente")

    def test_mes_es_de_solo_lectura(self):
        aporte = Aporte("1712345675", 3, 20.0, "A")
        with self.assertRaises(AttributeError):
            aporte.mes = 4

    def test_datos_no_validos(self):
        casos = [
            ("1712345675", 0, 20.0, "A"),
            ("1712345675", 3, -1.0, "A"),
            ("1712345675", 3, 20.0, "X"),
            ("123", 3, 20.0, "A"),
        ]
        for caso in casos:
            with self.subTest(datos=caso):
                with self.assertRaises(ValueError):
                    Aporte(*caso)


if __name__ == "__main__":
    unittest.main()
