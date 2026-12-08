"""Registro (estructura) de un integrante de la asociación de empleados."""

from validaciones.validador import Validador


class Integrante:
    """[REGISTRO] Agrupa datos de distinto tipo que describen a un integrante.

    Python no tiene `struct` como C o C#. Su equivalente es una clase cuyos
    objetos reúnen campos con nombre. `__slots__` fija esos campos, como en
    un registro: no se pueden agregar atributos nuevos en tiempo de
    ejecución. Los atributos son privados (doble guion bajo) y se leen o
    modifican mediante propiedades que validan el dato (encapsulamiento).
    """

    __slots__ = ("__cedula", "__nombres", "__cargo")

    def __init__(self, cedula: str, nombres: str, cargo: str) -> None:
        # La cédula es la clave del registro: se valida una sola vez y no tiene setter.
        self.__cedula = Validador.validar_cedula(cedula)
        self.nombres = nombres          # pasa por el setter, que valida
        self.cargo = cargo

    @property
    def cedula(self) -> str:
        """Cédula de 10 dígitos (texto). Es de solo lectura."""
        return self.__cedula

    @property
    def nombres(self) -> str:
        """Nombres y apellidos completos."""
        return self.__nombres

    @nombres.setter
    def nombres(self, valor: str) -> None:
        self.__nombres = Validador.validar_nombres(valor)

    @property
    def cargo(self) -> str:
        """Cargo que ocupa en la institución."""
        return self.__cargo

    @cargo.setter
    def cargo(self, valor: str) -> None:
        self.__cargo = Validador.validar_cargo(valor)

    @property
    def nombre_corto(self) -> str:
        """Primer nombre y primer apellido, para tablas angostas."""
        palabras = self.__nombres.split()
        if len(palabras) >= 4:
            return f"{palabras[0]} {palabras[2]}"
        return self.__nombres

    def __str__(self) -> str:
        return f"{self.__cedula} | {self.__nombres} | {self.__cargo}"
