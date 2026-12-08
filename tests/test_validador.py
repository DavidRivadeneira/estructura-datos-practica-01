"""Pruebas de la clase Validador (conversiones y reglas de cada dato)."""

import unittest

from validaciones.validador import Validador


class PruebasCedula(unittest.TestCase):
    def test_cedula_valida(self):
        self.assertEqual(Validador.validar_cedula("1712345675"), "1712345675")

    def test_cedula_conserva_cero_inicial(self):
        # Por eso la cédula es texto: como int perdería el 0 inicial.
        self.assertEqual(Validador.validar_cedula(" 0204187355 "), "0204187355")

    def test_digito_verificador_modulo_10(self):
        self.assertEqual(Validador.calcular_digito_verificador("171234567"), 5)

    def test_cedulas_no_validas(self):
        casos = [
            "",              # vacía
            "171234567",     # 9 dígitos
            "17123456751",   # 11 dígitos
            "17123A5675",    # contiene una letra
            "2512345675",    # provincia 25 no existe
            "1762345675",    # tercer dígito mayor que 5
            "1712345674",    # dígito verificador incorrecto
        ]
        for caso in casos:
            with self.subTest(cedula=caso):
                with self.assertRaises(ValueError):
                    Validador.validar_cedula(caso)


class PruebasTexto(unittest.TestCase):
    def test_nombres_se_normalizan(self):
        self.assertEqual(Validador.validar_nombres("  maría   josé  pérez "), "María José Pérez")

    def test_nombres_no_validos(self):
        for caso in ["Ana", "Ana123 Pérez", "Ana_Pérez", "A" * 61 + " B", "   "]:
            with self.subTest(nombres=caso):
                with self.assertRaises(ValueError):
                    Validador.validar_nombres(caso)

    def test_cargo(self):
        self.assertEqual(Validador.validar_cargo("TESORERA"), "Tesorera")
        with self.assertRaises(ValueError):
            Validador.validar_cargo("T1")


class PruebasConversiones(unittest.TestCase):
    def test_convertir_entero(self):
        self.assertEqual(Validador.convertir_entero(" 7 "), 7)
        self.assertIsInstance(Validador.convertir_entero("12"), int)
        for caso in ["7.5", "", "siete", "1e2"]:
            with self.subTest(texto=caso):
                with self.assertRaises(ValueError):
                    Validador.convertir_entero(caso)

    def test_convertir_real_admite_coma_y_signo_dolar(self):
        self.assertEqual(Validador.convertir_real("15,50"), 15.5)
        self.assertEqual(Validador.convertir_real("$ 20"), 20.0)
        self.assertIsInstance(Validador.convertir_real("20"), float)

    def test_convertir_real_rechaza_texto_y_valores_especiales(self):
        for caso in ["abc", "nan", "inf", "1e3", "", "12.5.3"]:
            with self.subTest(texto=caso):
                with self.assertRaises(ValueError):
                    Validador.convertir_real(caso)

    def test_convertir_caracter(self):
        self.assertEqual(Validador.convertir_caracter(" a "), "A")
        for caso in ["", "AP", "  "]:
            with self.subTest(texto=caso):
                with self.assertRaises(ValueError):
                    Validador.convertir_caracter(caso)


class PruebasRangos(unittest.TestCase):
    def test_mes(self):
        self.assertEqual(Validador.validar_mes(1), 1)
        self.assertEqual(Validador.validar_mes(12), 12)
        for caso in [0, 13, -1, True, 5.0]:
            with self.subTest(mes=caso):
                with self.assertRaises(ValueError):
                    Validador.validar_mes(caso)

    def test_valor(self):
        self.assertEqual(Validador.validar_valor(15.5), 15.5)
        resultado = Validador.validar_valor(20)            # int -> float
        self.assertIsInstance(resultado, float)
        for caso in [0, -5, 500.01, 15.555, True]:
            with self.subTest(valor=caso):
                with self.assertRaises(ValueError):
                    Validador.validar_valor(caso)

    def test_estado(self):
        self.assertEqual(Validador.validar_estado("A"), "A")
        self.assertEqual(Validador.validar_estado("p"), "P")
        for caso in ["X", "", "AP", 1]:
            with self.subTest(estado=caso):
                with self.assertRaises(ValueError):
                    Validador.validar_estado(caso)

    def test_opcion_de_menu(self):
        self.assertEqual(Validador.validar_opcion("3", 1, 6), 3)
        for caso in ["0", "7", "x", ""]:
            with self.subTest(opcion=caso):
                with self.assertRaises(ValueError):
                    Validador.validar_opcion(caso, 1, 6)


if __name__ == "__main__":
    unittest.main()
