"""Pruebas del registro, la consulta y la matriz del GestorAportes."""

import unittest

from servicio.datos_ejemplo import cargar_datos_ejemplo
from servicio.gestor_aportes import GestorAportes
from validaciones.excepciones import (
    RegistroDuplicadoError,
    RegistroNoEncontradoError,
    VectorLlenoError,
)

CEDULA_ANA = "1712345675"
CEDULA_BRUNO = "0204187355"


class PruebasRegistro(unittest.TestCase):
    def setUp(self):
        self.gestor = GestorAportes(capacidad_integrantes=2)

    def test_estado_inicial(self):
        self.assertEqual(self.gestor.cantidad_integrantes, 0)
        self.assertEqual(self.gestor.capacidad_aportes, 24)      # 2 integrantes x 12 meses
        self.assertTrue(self.gestor.esta_vacio)

    def test_capacidad_no_valida(self):
        for caso in [0, -3, "20", True]:
            with self.subTest(capacidad=caso):
                with self.assertRaises(ValueError):
                    GestorAportes(caso)

    def test_registrar_y_buscar_integrante(self):
        self.gestor.registrar_integrante(CEDULA_ANA, "Ana Pérez", "Analista")
        self.assertEqual(self.gestor.cantidad_integrantes, 1)
        self.assertEqual(self.gestor.buscar_indice_integrante(CEDULA_ANA), 0)
        self.assertEqual(self.gestor.buscar_indice_integrante(CEDULA_BRUNO), -1)
        self.assertIsNone(self.gestor.buscar_integrante(CEDULA_BRUNO))

    def test_integrante_duplicado(self):
        self.gestor.registrar_integrante(CEDULA_ANA, "Ana Pérez", "Analista")
        with self.assertRaises(RegistroDuplicadoError):
            self.gestor.registrar_integrante(CEDULA_ANA, "Otra Persona", "Analista")
        self.assertEqual(self.gestor.cantidad_integrantes, 1)

    def test_vector_lleno(self):
        self.gestor.registrar_integrante(CEDULA_ANA, "Ana Pérez", "Analista")
        self.gestor.registrar_integrante(CEDULA_BRUNO, "Bruno Díaz", "Tesorero")
        with self.assertRaises(VectorLlenoError):
            self.gestor.registrar_integrante("1657337158", "Carlos Vargas", "Presidente")

    def test_registrar_aporte_actualiza_vector_y_matrices(self):
        self.gestor.registrar_integrante(CEDULA_ANA, "Ana Pérez", "Analista")
        self.gestor.registrar_aporte(CEDULA_ANA, 3, 20.5, "P")
        self.assertEqual(self.gestor.cantidad_aportes, 1)
        self.assertEqual(self.gestor.valor_celda(0, 2), 20.5)      # mes 3 -> columna 2
        self.assertEqual(self.gestor.estado_celda(0, 2), "P")
        self.assertTrue(self.gestor.existe_aporte(CEDULA_ANA, 3))
        self.assertFalse(self.gestor.existe_aporte(CEDULA_ANA, 4))

    def test_filas_de_la_matriz_son_independientes(self):
        self.gestor.registrar_integrante(CEDULA_ANA, "Ana Pérez", "Analista")
        self.gestor.registrar_integrante(CEDULA_BRUNO, "Bruno Díaz", "Tesorero")
        self.gestor.registrar_aporte(CEDULA_ANA, 1, 10.0, "A")
        self.assertEqual(self.gestor.valor_celda(1, 0), 0.0)
        self.assertEqual(self.gestor.estado_celda(1, 0), GestorAportes.SIN_REGISTRO)

    def test_aporte_de_integrante_inexistente(self):
        with self.assertRaises(RegistroNoEncontradoError):
            self.gestor.registrar_aporte(CEDULA_ANA, 1, 10.0, "A")

    def test_aporte_duplicado_en_el_mismo_mes(self):
        self.gestor.registrar_integrante(CEDULA_ANA, "Ana Pérez", "Analista")
        self.gestor.registrar_aporte(CEDULA_ANA, 1, 10.0, "A")
        with self.assertRaises(RegistroDuplicadoError):
            self.gestor.registrar_aporte(CEDULA_ANA, 1, 12.0, "A")
        self.assertEqual(self.gestor.cantidad_aportes, 1)

    def test_dato_no_valido_no_modifica_las_estructuras(self):
        self.gestor.registrar_integrante(CEDULA_ANA, "Ana Pérez", "Analista")
        with self.assertRaises(ValueError):
            self.gestor.registrar_aporte(CEDULA_ANA, 1, -10.0, "A")
        self.assertEqual(self.gestor.cantidad_aportes, 0)
        self.assertEqual(self.gestor.estado_celda(0, 0), GestorAportes.SIN_REGISTRO)

    def test_indices_fuera_de_rango(self):
        with self.assertRaises(IndexError):
            self.gestor.obtener_integrante(0)
        self.gestor.registrar_integrante(CEDULA_ANA, "Ana Pérez", "Analista")
        with self.assertRaises(IndexError):
            self.gestor.valor_celda(0, 12)


class PruebasConsulta(unittest.TestCase):
    def setUp(self):
        self.gestor = GestorAportes()
        self.gestor.registrar_integrante(CEDULA_BRUNO, "Bruno Díaz", "Tesorero")
        self.gestor.registrar_integrante(CEDULA_ANA, "Álvaro Pérez", "Analista")
        # Se registran fuera de orden a propósito
        self.gestor.registrar_aporte(CEDULA_ANA, 5, 20.0, "A")
        self.gestor.registrar_aporte(CEDULA_BRUNO, 2, 15.0, "P")
        self.gestor.registrar_aporte(CEDULA_ANA, 2, 20.0, "P")

    def test_consulta_por_cedula_ordenada_por_mes(self):
        aportes = self.gestor.aportes_de_integrante(CEDULA_ANA)
        self.assertEqual([aporte.mes for aporte in aportes], [2, 5])

    def test_consulta_por_cedula_inexistente(self):
        with self.assertRaises(RegistroNoEncontradoError):
            self.gestor.aportes_de_integrante("1657337158")

    def test_consulta_por_mes(self):
        aportes = self.gestor.aportes_por_mes(2)
        self.assertEqual(len(aportes), 2)
        self.assertEqual(aportes[0].cedula, CEDULA_ANA)        # "Álvaro" va antes que "Bruno"
        self.assertEqual(len(self.gestor.aportes_por_mes(12)), 0)

    def test_consulta_por_estado(self):
        pendientes = self.gestor.aportes_por_estado("p")
        self.assertEqual(len(pendientes), 2)
        self.assertTrue(all(not aporte.al_dia for aporte in pendientes))

    def test_visualizacion_ordenada_sin_tildes(self):
        aportes = self.gestor.aportes_ordenados()
        claves = [(self.gestor.nombre_de(aporte.cedula), aporte.mes) for aporte in aportes]
        self.assertEqual(claves, [("Álvaro Pérez", 2), ("Álvaro Pérez", 5), ("Bruno Díaz", 2)])


class PruebasMatriz(unittest.TestCase):
    """Valores esperados calculados a mano con los datos de ejemplo (enero a noviembre)."""

    @classmethod
    def setUpClass(cls):
        cls.gestor = GestorAportes()
        cls.cargados = cargar_datos_ejemplo(cls.gestor)

    def test_cantidades(self):
        self.assertEqual(self.cargados, 63)
        self.assertEqual(self.gestor.cantidad_integrantes, 6)
        self.assertEqual(self.gestor.cantidad_aportes, 63)

    def test_totales_y_promedios_por_integrante(self):
        self.assertEqual(self.gestor.total_integrante(0), 230.00)   # 6 x 20 + 5 x 22
        self.assertEqual(self.gestor.promedio_integrante(0), 20.91)  # 230 / 11
        self.assertEqual(self.gestor.total_integrante(5), 118.00)   # 4 x 12 + 5 x 14
        self.assertEqual(self.gestor.promedio_integrante(5), 13.11)  # 118 / 9
        self.assertEqual(self.gestor.pendientes_integrante(4), 2)
        self.assertFalse(self.gestor.integrante_al_dia(4))
        self.assertTrue(self.gestor.integrante_al_dia(0))

    def test_totales_y_promedios_por_mes(self):
        self.assertEqual(self.gestor.total_mes(0), 91.00)            # enero: 5 aportes
        self.assertEqual(self.gestor.promedio_mes(0), 18.20)
        self.assertEqual(self.gestor.total_mes(7), 95.00)            # agosto: Diana sin registro
        self.assertEqual(self.gestor.promedio_mes(7), 19.00)
        self.assertEqual(self.gestor.total_mes(11), 0.0)             # diciembre vacío
        self.assertEqual(self.gestor.promedio_mes(11), 0.0)          # sin dividir entre cero

    def test_totales_generales(self):
        self.assertEqual(self.gestor.total_general(), 1149.00)
        self.assertEqual(self.gestor.total_por_estado("A"), 1081.00)
        self.assertEqual(self.gestor.total_por_estado("P"), 68.00)
        self.assertEqual(self.gestor.cantidad_por_estado("P"), 4)
        self.assertEqual(self.gestor.promedio_general(), 18.24)      # 1149 / 63
        self.assertEqual(self.gestor.mes_con_mayor_total(), 7)       # julio

    def test_copia_de_la_matriz_es_independiente(self):
        copia = self.gestor.copiar_matriz_valores()
        copia[0][0] = 999.0
        self.assertEqual(self.gestor.valor_celda(0, 0), 20.00)

    def test_datos_de_ejemplo_no_se_cargan_dos_veces(self):
        with self.assertRaises(ValueError):
            cargar_datos_ejemplo(self.gestor)

    def test_promedios_sin_aportes_no_dividen_entre_cero(self):
        vacio = GestorAportes()
        self.assertEqual(vacio.promedio_general(), 0.0)
        self.assertEqual(vacio.mes_con_mayor_total(), 0)


if __name__ == "__main__":
    unittest.main()
