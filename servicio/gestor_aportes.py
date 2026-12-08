"""Servicio que administra los vectores y las matrices de la asociación."""

import unicodedata

from modelo.aporte import Aporte
from modelo.integrante import Integrante
from validaciones.excepciones import (
    RegistroDuplicadoError,
    RegistroNoEncontradoError,
    VectorLlenoError,
)
from validaciones.validador import Validador


class GestorAportes:
    """Registra, consulta y resume los aportes de los integrantes.

    Estructuras que administra (todas de tamaño fijo):
    - Vector de integrantes: `[None] * capacidad` y un contador de posiciones usadas.
    - Vector de aportes: guarda cada registro en el orden en que se ingresó.
    - Matriz de valores (float) de capacidad x 12: fila = integrante, columna = mes.
    - Matriz de estados (carácter) de las mismas dimensiones: '-', 'A' o 'P'.
    La fila i de las matrices corresponde a la posición i del vector de integrantes.
    """

    MAX_INTEGRANTES = 20
    NUM_MESES = 12
    SIN_REGISTRO = "-"

    # [VECTOR] encabezados de las columnas de la matriz (abreviados para la consola)
    MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
             "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    # [VECTOR] nombres completos de los meses (el índice es mes - 1)
    NOMBRES_MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
                     "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

    def __init__(self, capacidad_integrantes: int = MAX_INTEGRANTES) -> None:
        if (isinstance(capacidad_integrantes, bool) or not isinstance(capacidad_integrantes, int)
                or capacidad_integrantes < 1):
            raise ValueError("La capacidad debe ser un entero mayor que 0.")
        self.__capacidad_integrantes = capacidad_integrantes
        # Cada integrante tiene como máximo un aporte por mes.
        self.__capacidad_aportes = capacidad_integrantes * GestorAportes.NUM_MESES

        # [VECTOR] integrantes: capacidad fija y contador de elementos usados
        self.__integrantes = [None] * self.__capacidad_integrantes
        self.__cantidad_integrantes = 0

        # [VECTOR] aportes, en el orden de registro
        self.__aportes = [None] * self.__capacidad_aportes
        self.__cantidad_aportes = 0

        # [MATRIZ] valores en dólares. Cada fila se crea por separado: con
        # [[0.0] * 12] * n todas las filas serían la misma lista.
        self.__matriz_valores = [[0.0] * GestorAportes.NUM_MESES
                                 for _ in range(self.__capacidad_integrantes)]
        # [MATRIZ] estado de cada celda: '-' sin registro, 'A' al día, 'P' pendiente
        self.__matriz_estados = [[GestorAportes.SIN_REGISTRO] * GestorAportes.NUM_MESES
                                 for _ in range(self.__capacidad_integrantes)]

    # ------------------------------------------------------------------
    # Propiedades de solo lectura
    # ------------------------------------------------------------------
    @property
    def capacidad_integrantes(self) -> int:
        return self.__capacidad_integrantes

    @property
    def capacidad_aportes(self) -> int:
        return self.__capacidad_aportes

    @property
    def cantidad_integrantes(self) -> int:
        return self.__cantidad_integrantes

    @property
    def cantidad_aportes(self) -> int:
        return self.__cantidad_aportes

    @property
    def esta_vacio(self) -> bool:
        return self.__cantidad_integrantes == 0

    @property
    def integrantes_lleno(self) -> bool:
        return self.__cantidad_integrantes == self.__capacidad_integrantes

    @staticmethod
    def nombre_mes(mes: int) -> str:
        """Devuelve el nombre del mes (1 -> 'Enero') usando el vector de nombres."""
        return GestorAportes.NOMBRES_MESES[Validador.validar_mes(mes) - 1]

    # ------------------------------------------------------------------
    # Integrantes (vector 1)
    # ------------------------------------------------------------------
    def buscar_indice_integrante(self, cedula: str) -> int:
        """Búsqueda lineal en el vector de integrantes: O(n). Devuelve -1 si no existe."""
        for i in range(self.__cantidad_integrantes):
            if self.__integrantes[i].cedula == cedula:
                return i
        return -1

    def buscar_integrante(self, cedula: str) -> Integrante | None:
        indice = self.buscar_indice_integrante(cedula)
        return None if indice == -1 else self.__integrantes[indice]

    def obtener_integrante(self, indice: int) -> Integrante:
        """Acceso directo por índice: O(1)."""
        self.__validar_fila(indice)
        return self.__integrantes[indice]

    def registrar_integrante(self, cedula: str, nombres: str, cargo: str) -> Integrante:
        """Crea el registro y lo guarda en la primera posición libre del vector."""
        nuevo = Integrante(cedula, nombres, cargo)          # valida antes de tocar el vector
        if self.buscar_indice_integrante(nuevo.cedula) != -1:
            raise RegistroDuplicadoError(f"Ya existe un integrante con la cédula {nuevo.cedula}.")
        if self.integrantes_lleno:
            raise VectorLlenoError(
                f"El vector de integrantes está lleno ({self.__capacidad_integrantes} posiciones).")
        self.__integrantes[self.__cantidad_integrantes] = nuevo
        self.__cantidad_integrantes += 1
        return nuevo

    def listar_integrantes(self) -> list:
        """Copia la parte usada del vector para no exponer el original."""
        copia = [None] * self.__cantidad_integrantes
        for i in range(self.__cantidad_integrantes):
            copia[i] = self.__integrantes[i]
        return copia

    # ------------------------------------------------------------------
    # Aportes (vector 2 y matrices)
    # ------------------------------------------------------------------
    def existe_aporte(self, cedula: str, mes: int) -> bool:
        """Consulta la matriz de estados en O(1) para detectar duplicados."""
        fila = self.buscar_indice_integrante(cedula)
        if fila == -1:
            return False
        return self.__matriz_estados[fila][Validador.validar_mes(mes) - 1] != GestorAportes.SIN_REGISTRO

    def registrar_aporte(self, cedula: str, mes: int, valor: float, estado: str) -> Aporte:
        """Guarda el aporte en el vector y actualiza las dos matrices."""
        aporte = Aporte(cedula, mes, valor, estado)          # valida los cuatro campos
        fila = self.buscar_indice_integrante(aporte.cedula)
        if fila == -1:
            raise RegistroNoEncontradoError(
                f"No existe un integrante con la cédula {aporte.cedula}. Regístrelo primero.")
        columna = aporte.mes - 1                             # el mes 1 ocupa la columna 0
        if self.__matriz_estados[fila][columna] != GestorAportes.SIN_REGISTRO:
            nombre = self.__integrantes[fila].nombre_corto
            raise RegistroDuplicadoError(
                f"{nombre} ya tiene registrado el aporte de {GestorAportes.NOMBRES_MESES[columna]}.")
        if self.__cantidad_aportes == self.__capacidad_aportes:
            raise VectorLlenoError(f"El vector de aportes está lleno ({self.__capacidad_aportes} posiciones).")

        self.__aportes[self.__cantidad_aportes] = aporte
        self.__cantidad_aportes += 1
        self.__matriz_valores[fila][columna] = aporte.valor
        self.__matriz_estados[fila][columna] = aporte.estado
        return aporte

    def aportes_ordenados(self) -> list:
        """Todos los aportes ordenados por nombre del integrante y por mes."""
        copia = self.__filtrar_aportes(lambda aporte: True)
        return self.__ordenar_por_insercion(copia, self.__clave_nombre_mes)

    def aportes_de_integrante(self, cedula: str) -> list:
        """Consulta por cédula: aportes del integrante ordenados por mes."""
        if self.buscar_indice_integrante(cedula) == -1:
            raise RegistroNoEncontradoError(f"No existe un integrante con la cédula {cedula}.")
        encontrados = self.__filtrar_aportes(lambda aporte: aporte.cedula == cedula)
        return self.__ordenar_por_insercion(encontrados, lambda aporte: aporte.mes)

    def aportes_por_mes(self, mes: int) -> list:
        """Consulta por mes: aportes de ese mes ordenados por nombre."""
        Validador.validar_mes(mes)
        encontrados = self.__filtrar_aportes(lambda aporte: aporte.mes == mes)
        return self.__ordenar_por_insercion(encontrados, self.__clave_nombre_mes)

    def aportes_por_estado(self, estado: str) -> list:
        """Consulta por estado ('A' o 'P'), ordenada por nombre y mes."""
        estado = Validador.validar_estado(estado)
        encontrados = self.__filtrar_aportes(lambda aporte: aporte.estado == estado)
        return self.__ordenar_por_insercion(encontrados, self.__clave_nombre_mes)

    def nombre_de(self, cedula: str) -> str:
        integrante = self.buscar_integrante(cedula)
        return integrante.nombres if integrante else "(sin registro)"

    # ------------------------------------------------------------------
    # Cálculos sobre la matriz (reporte de resumen)
    # ------------------------------------------------------------------
    def valor_celda(self, fila: int, columna: int) -> float:
        self.__validar_fila(fila)
        self.__validar_columna(columna)
        return self.__matriz_valores[fila][columna]

    def estado_celda(self, fila: int, columna: int) -> str:
        self.__validar_fila(fila)
        self.__validar_columna(columna)
        return self.__matriz_estados[fila][columna]

    def total_integrante(self, fila: int) -> float:
        """Suma de la fila: total aportado por un integrante."""
        self.__validar_fila(fila)
        total = 0.0
        for columna in range(GestorAportes.NUM_MESES):
            total += self.__matriz_valores[fila][columna]
        return round(total, 2)

    def cantidad_aportes_integrante(self, fila: int) -> int:
        self.__validar_fila(fila)
        cantidad = 0
        for columna in range(GestorAportes.NUM_MESES):
            if self.__matriz_estados[fila][columna] != GestorAportes.SIN_REGISTRO:
                cantidad += 1
        return cantidad

    def promedio_integrante(self, fila: int) -> float:
        """Promedio por aporte registrado; 0.0 si no hay aportes (evita dividir entre cero)."""
        cantidad = self.cantidad_aportes_integrante(fila)
        if cantidad == 0:
            return 0.0
        return round(self.total_integrante(fila) / cantidad, 2)

    def pendientes_integrante(self, fila: int) -> int:
        self.__validar_fila(fila)
        pendientes = 0
        for columna in range(GestorAportes.NUM_MESES):
            if self.__matriz_estados[fila][columna] == Validador.ESTADO_PENDIENTE:
                pendientes += 1
        return pendientes

    def integrante_al_dia(self, fila: int) -> bool:
        """True si el integrante no tiene aportes pendientes."""
        return self.pendientes_integrante(fila) == 0

    def total_mes(self, columna: int) -> float:
        """Suma de la columna: total aportado en un mes (solo filas usadas)."""
        self.__validar_columna(columna)
        total = 0.0
        for fila in range(self.__cantidad_integrantes):
            total += self.__matriz_valores[fila][columna]
        return round(total, 2)

    def cantidad_aportes_mes(self, columna: int) -> int:
        self.__validar_columna(columna)
        cantidad = 0
        for fila in range(self.__cantidad_integrantes):
            if self.__matriz_estados[fila][columna] != GestorAportes.SIN_REGISTRO:
                cantidad += 1
        return cantidad

    def promedio_mes(self, columna: int) -> float:
        cantidad = self.cantidad_aportes_mes(columna)
        if cantidad == 0:
            return 0.0
        return round(self.total_mes(columna) / cantidad, 2)

    def total_general(self) -> float:
        total = 0.0
        for fila in range(self.__cantidad_integrantes):
            for columna in range(GestorAportes.NUM_MESES):
                total += self.__matriz_valores[fila][columna]
        return round(total, 2)

    def promedio_general(self) -> float:
        """Promedio de todos los aportes registrados."""
        if self.__cantidad_aportes == 0:
            return 0.0
        return round(self.total_general() / self.__cantidad_aportes, 2)

    def total_por_estado(self, estado: str) -> float:
        """Suma los valores cuyo estado coincide: 'A' = recaudado, 'P' = por cobrar."""
        estado = Validador.validar_estado(estado)
        total = 0.0
        for fila in range(self.__cantidad_integrantes):
            for columna in range(GestorAportes.NUM_MESES):
                if self.__matriz_estados[fila][columna] == estado:
                    total += self.__matriz_valores[fila][columna]
        return round(total, 2)

    def cantidad_por_estado(self, estado: str) -> int:
        estado = Validador.validar_estado(estado)
        cantidad = 0
        for fila in range(self.__cantidad_integrantes):
            for columna in range(GestorAportes.NUM_MESES):
                if self.__matriz_estados[fila][columna] == estado:
                    cantidad += 1
        return cantidad

    def mes_con_mayor_total(self) -> int:
        """Número del mes (1-12) con el mayor total; 0 si todavía no hay aportes."""
        mejor_columna = -1
        mejor_total = 0.0
        for columna in range(GestorAportes.NUM_MESES):
            total = self.total_mes(columna)
            if total > mejor_total:
                mejor_total = total
                mejor_columna = columna
        return mejor_columna + 1

    def copiar_matriz_valores(self) -> list:
        """Copia de las filas usadas de la matriz de valores."""
        copia = [None] * self.__cantidad_integrantes
        for fila in range(self.__cantidad_integrantes):
            copia[fila] = [0.0] * GestorAportes.NUM_MESES
            for columna in range(GestorAportes.NUM_MESES):
                copia[fila][columna] = self.__matriz_valores[fila][columna]
        return copia

    # ------------------------------------------------------------------
    # Métodos auxiliares privados
    # ------------------------------------------------------------------
    def __validar_fila(self, fila: int) -> None:
        if not 0 <= fila < self.__cantidad_integrantes:
            raise IndexError("La fila no corresponde a un integrante registrado.")

    @staticmethod
    def __validar_columna(columna: int) -> None:
        if not 0 <= columna < GestorAportes.NUM_MESES:
            raise IndexError("La columna debe estar entre 0 y 11.")

    def __filtrar_aportes(self, condicion) -> list:
        """Recorre el vector dos veces: cuenta las coincidencias y luego llena un
        vector del tamaño exacto (sin usar append)."""
        cantidad = 0
        for i in range(self.__cantidad_aportes):
            if condicion(self.__aportes[i]):
                cantidad += 1
        resultado = [None] * cantidad
        posicion = 0
        for i in range(self.__cantidad_aportes):
            if condicion(self.__aportes[i]):
                resultado[posicion] = self.__aportes[i]
                posicion += 1
        return resultado

    @staticmethod
    def __ordenar_por_insercion(vector: list, clave) -> list:
        """Ordenamiento por inserción sobre el mismo vector: O(n²) en el peor caso."""
        for i in range(1, len(vector)):
            actual = vector[i]
            clave_actual = clave(actual)
            j = i - 1
            while j >= 0 and clave(vector[j]) > clave_actual:
                vector[j + 1] = vector[j]          # desplaza a la derecha
                j -= 1
            vector[j + 1] = actual
        return vector

    def __clave_nombre_mes(self, aporte: Aporte) -> tuple:
        """Clave de orden: nombre sin tildes en minúsculas y luego el mes."""
        nombre = unicodedata.normalize("NFD", self.nombre_de(aporte.cedula))
        sin_tildes = "".join(c for c in nombre if unicodedata.category(c) != "Mn")
        return (sin_tildes.lower(), aporte.mes)
