"""Registro (estructura) de un aporte mensual."""

from validaciones.validador import Validador


class Aporte:
    """[REGISTRO] Aporte de un integrante en un mes determinado.

    Combina cuatro tipos de datos:
    - cedula (str): referencia al integrante que aporta.
    - mes (int): número del mes, de 1 a 12.
    - valor (float): monto en dólares.
    - estado (carácter): 'A' al día o 'P' pendiente.
    El valor lógico `al_dia` (bool) se obtiene a partir del estado.
    """

    __slots__ = ("__cedula", "__mes", "__valor", "__estado")

    def __init__(self, cedula: str, mes: int, valor: float, estado: str) -> None:
        self.__cedula = Validador.validar_cedula(cedula)
        self.__mes = Validador.validar_mes(mes)
        self.valor = valor              # setters con validación
        self.estado = estado

    @property
    def cedula(self) -> str:
        """Cédula del integrante (solo lectura)."""
        return self.__cedula

    @property
    def mes(self) -> int:
        """Mes del aporte, de 1 a 12 (solo lectura)."""
        return self.__mes

    @property
    def valor(self) -> float:
        """Valor del aporte en dólares."""
        return self.__valor

    @valor.setter
    def valor(self, nuevo_valor: float) -> None:
        self.__valor = Validador.validar_valor(nuevo_valor)

    @property
    def estado(self) -> str:
        """Estado como carácter: 'A' o 'P'."""
        return self.__estado

    @estado.setter
    def estado(self, nuevo_estado: str) -> None:
        self.__estado = Validador.validar_estado(nuevo_estado)

    @property
    def al_dia(self) -> bool:
        """[CONVERSIÓN] carácter -> bool: True si el estado es 'A'."""
        return self.__estado == Validador.ESTADO_AL_DIA

    @property
    def descripcion_estado(self) -> str:
        """Texto legible del estado, para las tablas."""
        return "Al día" if self.al_dia else "Pendiente"

    def __str__(self) -> str:
        return f"{self.__cedula} | mes {self.__mes:02d} | ${self.__valor:.2f} | {self.descripcion_estado}"
