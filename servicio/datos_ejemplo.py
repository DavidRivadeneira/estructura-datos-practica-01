"""Datos de ejemplo para la demostración del programa.

Los nombres y las cédulas son FICTICIOS: las cédulas se generaron solo para
que cumplan el algoritmo módulo 10. Los datos pasan por los mismos métodos
de registro que usa el menú, así que también se validan.

Escenario: aportes de enero a noviembre de 2026. En julio la asamblea
subió la cuota en $2.00. Rosa ingresó en marzo y Diana no registró agosto.
"""

from servicio.gestor_aportes import GestorAportes

# [VECTOR] de registros literales: (cédula, nombres, cargo, cuota de enero a junio)
INTEGRANTES_EJEMPLO = [
    ("1657337158", "Carlos Andrés Vargas Tapia", "Presidente", 20.00),
    ("1603104041", "María Fernanda Cuji Shiguango", "Tesorera", 20.00),
    ("1549430450", "Luis Alberto Grefa Andi", "Secretario", 18.00),
    ("1629987684", "Diana Carolina Santi Gualinga", "Contadora", 18.00),
    ("0204187355", "Jorge Enrique Tanguila Cerda", "Asistente administrativo", 15.00),
    ("1621139607", "Rosa Elena Aguinda Vargas", "Auxiliar de servicios", 12.00),
]

ULTIMO_MES_EJEMPLO = 11          # noviembre
MES_INCREMENTO = 7               # desde julio
INCREMENTO_CUOTA = 2.00

# Excepciones del escenario, como (índice del integrante, mes)
MESES_SIN_REGISTRO = [(5, 1), (5, 2), (3, 8)]
MESES_PENDIENTES = [(4, 10), (4, 11), (2, 11), (5, 11)]


def _esta_en(pares: list, indice: int, mes: int) -> bool:
    """Búsqueda lineal en un vector de pares (índice, mes)."""
    for i in range(len(pares)):
        if pares[i][0] == indice and pares[i][1] == mes:
            return True
    return False


def cargar_datos_ejemplo(gestor: GestorAportes) -> int:
    """Registra los integrantes y sus aportes. Devuelve la cantidad de aportes cargados."""
    if not gestor.esta_vacio:
        raise ValueError("Los datos de ejemplo solo se cargan cuando no hay registros.")
    aportes_cargados = 0
    for indice in range(len(INTEGRANTES_EJEMPLO)):
        cedula, nombres, cargo, cuota = INTEGRANTES_EJEMPLO[indice]
        gestor.registrar_integrante(cedula, nombres, cargo)
        for mes in range(1, ULTIMO_MES_EJEMPLO + 1):
            if _esta_en(MESES_SIN_REGISTRO, indice, mes):
                continue
            valor = cuota + INCREMENTO_CUOTA if mes >= MES_INCREMENTO else cuota
            estado = "P" if _esta_en(MESES_PENDIENTES, indice, mes) else "A"
            gestor.registrar_aporte(cedula, mes, valor, estado)
            aportes_cargados += 1
    return aportes_cargados
