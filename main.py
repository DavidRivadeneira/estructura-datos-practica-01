"""Punto de entrada del sistema de aportes de una asociación de empleados.

Ejecución (CMD de Windows, dentro de la carpeta del proyecto):
    python main.py
"""

import sys

from interfaz.menu_consola import MenuConsola
from servicio.gestor_aportes import GestorAportes


def main() -> int:
    # Si la consola no admite algún carácter, se reemplaza en lugar de cerrar el programa.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    gestor = GestorAportes()            # vectores y matrices de tamaño fijo
    menu = MenuConsola(gestor)
    menu.ejecutar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
