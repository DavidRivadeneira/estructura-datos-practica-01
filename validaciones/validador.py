"""Reglas de validación y conversión de los datos de entrada.

Todo lo que el usuario escribe llega como texto (str). Esta clase lo
convierte al tipo que corresponde (int, float, carácter) y comprueba
que el valor tenga sentido para el problema. Si algo no cumple, lanza
ValueError con un mensaje claro, que la interfaz muestra antes de
volver a pedir el dato.
"""

import re


class Validador:
    """Agrupa las validaciones; todos sus métodos son estáticos."""

    MES_MINIMO = 1
    MES_MAXIMO = 12
    VALOR_MINIMO = 0.01          # un aporte no puede ser cero ni negativo
    VALOR_MAXIMO = 500.00        # tope razonable para un aporte mensual
    ESTADO_AL_DIA = "A"          # carácter que representa "al día"
    ESTADO_PENDIENTE = "P"       # carácter que representa "pendiente"
    LONGITUD_CEDULA = 10

    # [VECTOR] coeficientes del algoritmo módulo 10 de la cédula ecuatoriana
    COEFICIENTES_CEDULA = [2, 1, 2, 1, 2, 1, 2, 1, 2]

    _LETRAS = "A-Za-zÁÉÍÓÚÜÑáéíóúüñ"
    _PATRON_NOMBRES = re.compile(rf"[{_LETRAS}]+(?: [{_LETRAS}]+)+")   # dos o más palabras
    _PATRON_CARGO = re.compile(rf"[{_LETRAS}]+(?: [{_LETRAS}]+)*")
    _PATRON_ENTERO = re.compile(r"[+-]?[0-9]+")
    _PATRON_REAL = re.compile(r"-?[0-9]+(?:\.[0-9]+)?")

    # ------------------------------------------------------------------
    # Conversiones de texto a tipos primitivos
    # ------------------------------------------------------------------
    @staticmethod
    def convertir_entero(texto: str, sujeto: str = "El dato") -> int:
        """Convierte un texto en entero (int) o lanza ValueError."""
        limpio = texto.strip()
        if not Validador._PATRON_ENTERO.fullmatch(limpio):
            raise ValueError(f"{sujeto} debe ser un número entero.")
        return int(limpio)                      # [CONVERSIÓN] str -> int

    @staticmethod
    def convertir_real(texto: str, sujeto: str = "El dato") -> float:
        """Convierte un texto en real (float). Acepta coma o punto decimal y el signo $."""
        limpio = texto.strip().replace(",", ".")
        if limpio.startswith("$"):
            limpio = limpio[1:].strip()
        if not Validador._PATRON_REAL.fullmatch(limpio):
            raise ValueError(f"{sujeto} debe ser un número, por ejemplo 15.50.")
        return float(limpio)                    # [CONVERSIÓN] str -> float

    @staticmethod
    def convertir_caracter(texto: str, sujeto: str = "El dato") -> str:
        """Devuelve un único carácter en mayúscula (Python no tiene tipo char)."""
        limpio = texto.strip().upper()
        if len(limpio) != 1:
            raise ValueError(f"{sujeto} debe ser un solo carácter.")
        return limpio

    # ------------------------------------------------------------------
    # Validaciones de cada dato del problema
    # ------------------------------------------------------------------
    @staticmethod
    def calcular_digito_verificador(cedula: str) -> int:
        """Aplica el algoritmo módulo 10 a los nueve primeros dígitos de la cédula."""
        suma = 0
        for i in range(len(Validador.COEFICIENTES_CEDULA)):
            producto = int(cedula[i]) * Validador.COEFICIENTES_CEDULA[i]   # [CONVERSIÓN] carácter -> int
            if producto > 9:
                producto -= 9
            suma += producto
        return (10 - suma % 10) % 10

    @staticmethod
    def validar_cedula(texto: str) -> str:
        """Valida una cédula ecuatoriana. Se guarda como texto para no perder el 0 inicial."""
        cedula = texto.strip()
        if len(cedula) != Validador.LONGITUD_CEDULA or not cedula.isascii() or not cedula.isdigit():
            raise ValueError("La cédula debe tener exactamente 10 dígitos numéricos.")
        provincia = int(cedula[0:2])            # [CONVERSIÓN] str -> int
        if not (1 <= provincia <= 24 or provincia == 30):
            raise ValueError("Los dos primeros dígitos (provincia) deben estar entre 01 y 24, o ser 30.")
        if int(cedula[2]) >= 6:
            raise ValueError("El tercer dígito de una cédula de persona natural debe ser menor que 6.")
        if Validador.calcular_digito_verificador(cedula) != int(cedula[9]):
            raise ValueError("Cédula no válida: el dígito verificador no coincide (módulo 10).")
        return cedula

    @staticmethod
    def validar_nombres(texto: str) -> str:
        """Exige al menos un nombre y un apellido, solo con letras."""
        nombres = " ".join(texto.split())       # quita espacios repetidos
        if not 5 <= len(nombres) <= 60:
            raise ValueError("Los nombres deben tener entre 5 y 60 caracteres.")
        if not Validador._PATRON_NOMBRES.fullmatch(nombres):
            raise ValueError("Escriba nombres y apellidos solo con letras (mínimo dos palabras).")
        return nombres.title()

    @staticmethod
    def validar_cargo(texto: str) -> str:
        """El cargo es un texto corto, solo con letras."""
        cargo = " ".join(texto.split())
        if not 3 <= len(cargo) <= 40:
            raise ValueError("El cargo debe tener entre 3 y 40 caracteres.")
        if not Validador._PATRON_CARGO.fullmatch(cargo):
            raise ValueError("El cargo solo puede contener letras y espacios.")
        return cargo[0].upper() + cargo[1:].lower()

    @staticmethod
    def validar_mes(mes: int) -> int:
        """El mes es un entero de 1 (enero) a 12 (diciembre)."""
        if isinstance(mes, bool) or not isinstance(mes, int):
            raise ValueError("El mes debe ser un número entero.")
        if not Validador.MES_MINIMO <= mes <= Validador.MES_MAXIMO:
            raise ValueError("El mes debe estar entre 1 (enero) y 12 (diciembre).")
        return mes

    @staticmethod
    def validar_valor(valor: float) -> float:
        """El valor es un real positivo, con dos decimales como máximo."""
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise ValueError("El valor debe ser numérico.")
        valor = float(valor)                    # [CONVERSIÓN] int -> float si llega un entero
        if valor < Validador.VALOR_MINIMO:
            raise ValueError("El valor del aporte debe ser mayor que 0.")
        if valor > Validador.VALOR_MAXIMO:
            raise ValueError(f"El valor del aporte no puede superar ${Validador.VALOR_MAXIMO:.2f}.")
        if abs(valor * 100 - round(valor * 100)) > 1e-6:
            raise ValueError("Un valor en dólares admite como máximo dos decimales.")
        return round(valor, 2)

    @staticmethod
    def validar_estado(estado: str) -> str:
        """El estado es un carácter: 'A' (al día) o 'P' (pendiente)."""
        if not isinstance(estado, str) or len(estado) != 1:
            raise ValueError("El estado debe ser un solo carácter.")
        estado = estado.upper()
        if estado != Validador.ESTADO_AL_DIA and estado != Validador.ESTADO_PENDIENTE:
            raise ValueError("El estado debe ser A (al día) o P (pendiente).")
        return estado

    @staticmethod
    def validar_opcion(texto: str, minimo: int, maximo: int) -> int:
        """Valida que la opción de un menú sea un entero dentro del rango."""
        opcion = Validador.convertir_entero(texto, "La opción")
        if not minimo <= opcion <= maximo:
            raise ValueError(f"Opción fuera de rango: elija un número entre {minimo} y {maximo}.")
        return opcion
