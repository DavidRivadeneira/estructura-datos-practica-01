"""Capa de validaciones: reglas de los datos de entrada y excepciones propias."""

from validaciones.excepciones import (
    ErrorAsociacion,
    RegistroDuplicadoError,
    RegistroNoEncontradoError,
    VectorLlenoError,
)
from validaciones.validador import Validador

__all__ = [
    "ErrorAsociacion",
    "RegistroDuplicadoError",
    "RegistroNoEncontradoError",
    "Validador",
    "VectorLlenoError",
]
