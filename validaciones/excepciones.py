"""Excepciones propias del sistema de aportes.

Se definen como subclases de Exception para que la interfaz pueda
distinguir los errores de negocio (vector lleno, duplicados, registros
inexistentes) de los errores de formato, que se informan con ValueError.
"""


class ErrorAsociacion(Exception):
    """Clase base de los errores de negocio de la asociación."""


class VectorLlenoError(ErrorAsociacion):
    """Se lanza cuando un vector de capacidad fija ya no tiene posiciones libres."""


class RegistroDuplicadoError(ErrorAsociacion):
    """Se lanza al intentar registrar un dato que ya existe (cédula o aporte del mismo mes)."""


class RegistroNoEncontradoError(ErrorAsociacion):
    """Se lanza cuando se busca un integrante que no está registrado."""
