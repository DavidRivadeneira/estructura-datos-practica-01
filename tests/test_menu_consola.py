"""Pruebas de la interfaz: se simula el teclado para recorrer el menú completo."""

import io
import unittest

from interfaz.menu_consola import MenuConsola
from servicio.gestor_aportes import GestorAportes


def crear_entrada(respuestas):
    """Devuelve una función que reemplaza a input(); al agotarse simula Ctrl+Z (EOF)."""
    iterador = iter(respuestas)

    def entrada(mensaje=""):
        try:
            return next(iterador)
        except StopIteration:
            raise EOFError from None
    return entrada


class PruebasMenuConsola(unittest.TestCase):
    def ejecutar(self, respuestas):
        pantalla = io.StringIO()              # captura lo que el programa imprime
        gestor = GestorAportes()
        menu = MenuConsola(gestor, entrada=crear_entrada(respuestas),
                           salida=lambda texto="": pantalla.write(f"{texto}\n"))
        menu.ejecutar()
        return gestor, pantalla.getvalue()

    def test_registro_con_entradas_no_validas(self):
        gestor, salida = self.ejecutar([
            "1",                         # Registrar
            "123",                       # cédula corta
            "1712345674",                # dígito verificador incorrecto
            "1712345675",                # cédula válida
            "Anabel",                    # falta el apellido
            "Ana Lucía Pérez Mora",
            "Analista de datos",
            "13",                        # mes fuera de rango
            "12",
            "-5",                        # valor negativo
            "18,50",
            "X",                         # estado no válido
            "a",
            "",                          # pausa
            "5",                         # Salir
        ])
        self.assertIn("La cédula debe tener exactamente 10 dígitos", salida)
        self.assertIn("dígito verificador no coincide", salida)
        self.assertIn("mínimo dos palabras", salida)
        self.assertIn("El mes debe estar entre 1", salida)
        self.assertIn("mayor que 0", salida)
        self.assertIn("El estado debe ser A (al día) o P (pendiente)", salida)
        self.assertIn("[OK] Aporte registrado: Ana Lucía Pérez Mora | Diciembre | $18.50 | Al día", salida)
        self.assertIn("Hasta pronto", salida)
        self.assertEqual(gestor.cantidad_aportes, 1)

    def test_mes_duplicado_se_rechaza_al_escribirlo(self):
        gestor, salida = self.ejecutar([
            "6", "",                      # datos de ejemplo
            "1", "1657337158", "1", "12", "20", "A", "",
            "5",
        ])
        self.assertIn("ya tiene registrado el aporte de Enero", salida)
        self.assertEqual(gestor.cantidad_aportes, 64)

    def test_todas_las_opciones(self):
        _, salida = self.ejecutar([
            "9", "x",                    # opción fuera de rango y texto
            "6", "",                     # datos de ejemplo
            "2", "", "S", "",            # visualizar: página 2 y terminar
            "3", "1", "0204187355", "",  # consulta por cédula
            "3", "2", "8", "",           # consulta por mes
            "3", "3", "P", "",           # consulta por estado
            "4", "",                     # reporte
            "5",
        ])
        self.assertIn("Opción fuera de rango", salida)
        self.assertIn("La opción debe ser un número entero", salida)
        self.assertIn("Página 1 de 5", salida)
        self.assertIn("Página 2 de 5", salida)
        self.assertIn("CON 2 APORTE(S) PENDIENTE(S)", salida)
        self.assertIn("Aportes de Agosto", salida)
        self.assertIn("Cantidad: 4 aporte(s) | Suma: $68.00", salida)
        self.assertIn("Total recaudado (A) ............ $1,081.00", salida)

    def test_fin_de_entrada_no_cierra_con_error(self):
        _, salida = self.ejecutar(["1", "1712345675"])   # se acaba la entrada a mitad del registro
        self.assertIn("Fin del programa", salida)

    def test_opciones_sin_datos(self):
        _, salida = self.ejecutar(["2", "", "4", "", "3", "1", "1712345675", "", "5"])
        self.assertIn("No hay aportes registrados", salida)
        self.assertIn("No hay integrantes registrados", salida)
        self.assertIn("No existe un integrante con la cédula 1712345675", salida)


if __name__ == "__main__":
    unittest.main()
