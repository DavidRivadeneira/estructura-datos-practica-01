"""Interfaz de consola: menú principal, lectura de datos y presentación de resultados."""

from servicio.datos_ejemplo import cargar_datos_ejemplo
from servicio.gestor_aportes import GestorAportes
from validaciones.excepciones import ErrorAsociacion
from validaciones.validador import Validador


class MenuConsola:
    """Muestra el menú, pide los datos hasta que sean válidos y presenta las tablas.

    Recibe las funciones de entrada y salida como parámetros (por defecto
    `input` y `print`) para poder probar la interfaz con unittest.
    """

    # [VECTOR] opciones del menú principal: la opción n está en la posición n - 1
    OPCIONES = [
        "Registrar aporte",
        "Visualizar aportes registrados",
        "Consultar por un criterio",
        "Reporte de resumen (matriz de aportes)",
        "Salir",
        "Cargar datos de ejemplo (demostración)",
    ]
    OPCION_REGISTRAR = 1
    OPCION_VISUALIZAR = 2
    OPCION_CONSULTAR = 3
    OPCION_REPORTE = 4
    OPCION_SALIR = 5
    OPCION_DATOS_EJEMPLO = 6

    # [VECTOR] criterios de consulta
    CRITERIOS = [
        "Por cédula del integrante",
        "Por mes",
        "Por estado (A = al día / P = pendiente)",
        "Volver al menú principal",
    ]
    FILAS_POR_PAGINA = 15
    ANCHO = 100

    def __init__(self, gestor: GestorAportes, entrada=input, salida=print) -> None:
        self.__gestor = gestor
        self.__entrada = entrada
        self.__salida = salida

    # ------------------------------------------------------------------
    # Ciclo principal
    # ------------------------------------------------------------------
    def ejecutar(self) -> None:
        """Repite el menú hasta que el usuario elija Salir. Ningún error lo detiene."""
        self.__mostrar_encabezado()
        continuar = True
        while continuar:
            self.__mostrar_menu()
            try:
                opcion = self.__leer_dato(
                    "Seleccione una opción: ",
                    lambda texto: Validador.validar_opcion(texto, 1, len(MenuConsola.OPCIONES)))
            except (KeyboardInterrupt, EOFError):
                self.__salida("\n\n[AVISO] Entrada interrumpida. El programa se cierra de forma segura.")
                break
            try:
                continuar = self.__ejecutar_opcion(opcion)
            except KeyboardInterrupt:
                self.__salida("\n[AVISO] Operación cancelada. Se vuelve al menú principal.")
            except EOFError:
                self.__salida("\n[AVISO] Se cerró la entrada de datos. Fin del programa.")
                break
            except ErrorAsociacion as error:
                self.__salida(f"[ERROR] {error}")
            except Exception as error:          # red de seguridad: el programa no se cae
                self.__salida(f"[ERROR] Ocurrió un problema inesperado: {error}")

    def __ejecutar_opcion(self, opcion: int) -> bool:
        """Ejecuta la opción elegida. Devuelve False solo cuando se elige Salir."""
        if opcion == MenuConsola.OPCION_SALIR:
            self.__salida("\nGracias por usar el sistema de aportes. ¡Hasta pronto!")
            return False
        if opcion == MenuConsola.OPCION_REGISTRAR:
            self.__registrar()
        elif opcion == MenuConsola.OPCION_VISUALIZAR:
            self.__visualizar()
        elif opcion == MenuConsola.OPCION_CONSULTAR:
            self.__consultar()
        elif opcion == MenuConsola.OPCION_REPORTE:
            self.__reporte()
        elif opcion == MenuConsola.OPCION_DATOS_EJEMPLO:
            self.__cargar_datos_ejemplo()
        self.__entrada("\nPresione Enter para volver al menú...")
        return True

    # ------------------------------------------------------------------
    # Opción 1: Registrar
    # ------------------------------------------------------------------
    def __registrar(self) -> None:
        self.__titulo("REGISTRAR APORTE")
        gestor = self.__gestor
        if gestor.cantidad_aportes == gestor.capacidad_aportes:
            self.__salida("[ERROR] El vector de aportes está lleno. No se pueden registrar más aportes.")
            return

        cedula = self.__leer_dato("Cédula del integrante (10 dígitos): ", Validador.validar_cedula)
        integrante = gestor.buscar_integrante(cedula)
        nombres = cargo = ""
        if integrante is None:
            if gestor.integrantes_lleno:
                self.__salida(f"[ERROR] El vector de integrantes está lleno "
                              f"({gestor.capacidad_integrantes} posiciones). No se admite un integrante nuevo.")
                return
            self.__salida("  Integrante nuevo: ingrese sus datos.")
            nombres = self.__leer_dato("Nombres y apellidos: ", Validador.validar_nombres)
            cargo = self.__leer_dato("Cargo: ", Validador.validar_cargo)
        else:
            self.__salida(f"  Integrante encontrado: {integrante.nombres} ({integrante.cargo})")

        mes = self.__leer_dato("Mes del aporte (1-12): ", lambda texto: self.__convertir_mes_libre(texto, cedula))
        valor = self.__leer_dato(
            "Valor del aporte en USD (ej. 20.50): ",
            lambda texto: Validador.validar_valor(Validador.convertir_real(texto, "El valor")))
        estado = self.__leer_dato(
            "Estado [A = al día / P = pendiente]: ",
            lambda texto: Validador.validar_estado(Validador.convertir_caracter(texto, "El estado")))

        if integrante is None:
            integrante = gestor.registrar_integrante(cedula, nombres, cargo)
        aporte = gestor.registrar_aporte(cedula, mes, valor, estado)
        self.__salida(f"\n[OK] Aporte registrado: {integrante.nombres} | {GestorAportes.nombre_mes(aporte.mes)}"
                      f" | ${aporte.valor:.2f} | {aporte.descripcion_estado}")
        self.__salida(f"     Ocupación: {gestor.cantidad_integrantes}/{gestor.capacidad_integrantes} integrantes, "
                      f"{gestor.cantidad_aportes}/{gestor.capacidad_aportes} aportes.")

    def __convertir_mes_libre(self, texto: str, cedula: str) -> int:
        """Convierte el mes y comprueba en la matriz que no esté registrado para esa cédula."""
        mes = Validador.validar_mes(Validador.convertir_entero(texto, "El mes"))
        if self.__gestor.existe_aporte(cedula, mes):
            raise ValueError(f"Ese integrante ya tiene registrado el aporte de {GestorAportes.nombre_mes(mes)}.")
        return mes

    # ------------------------------------------------------------------
    # Opción 2: Visualizar
    # ------------------------------------------------------------------
    def __visualizar(self) -> None:
        self.__titulo("APORTES REGISTRADOS (ordenados por integrante y mes)")
        aportes = self.__gestor.aportes_ordenados()
        total = len(aportes)
        if total == 0:
            self.__salida("No hay aportes registrados. Use la opción 1 (registrar) o la 6 (datos de ejemplo).")
            return
        encabezado = (f"{'N°':>3}  {'Cédula':<10}  {'Integrante':<30}  {'Cargo':<24}  "
                      f"{'Mes':<10}  {'Valor':>8}  {'Estado':<9}")
        paginas = (total + MenuConsola.FILAS_POR_PAGINA - 1) // MenuConsola.FILAS_POR_PAGINA
        for pagina in range(paginas):
            inicio = pagina * MenuConsola.FILAS_POR_PAGINA
            fin = min(inicio + MenuConsola.FILAS_POR_PAGINA, total)
            self.__salida(encabezado)
            self.__salida("-" * len(encabezado))
            for i in range(inicio, fin):
                aporte = aportes[i]
                integrante = self.__gestor.buscar_integrante(aporte.cedula)
                self.__salida(f"{i + 1:>3}  {aporte.cedula:<10}  {self.__recortar(integrante.nombres, 30):<30}  "
                              f"{self.__recortar(integrante.cargo, 24):<24}  "
                              f"{GestorAportes.nombre_mes(aporte.mes):<10}  {aporte.valor:>8.2f}  "
                              f"{aporte.descripcion_estado:<9}")
            self.__salida("-" * len(encabezado))
            self.__salida(f"Página {pagina + 1} de {paginas} | Mostrando {inicio + 1}-{fin} de {total} aportes")
            if pagina < paginas - 1:
                respuesta = self.__entrada("Enter = página siguiente | S = terminar: ")
                if respuesta.strip().upper() == "S":
                    break
        self.__salida(f"Vectores: {self.__gestor.cantidad_integrantes}/{self.__gestor.capacidad_integrantes} "
                      f"integrantes y {self.__gestor.cantidad_aportes}/{self.__gestor.capacidad_aportes} aportes.")

    # ------------------------------------------------------------------
    # Opción 3: Consultar
    # ------------------------------------------------------------------
    def __consultar(self) -> None:
        self.__titulo("CONSULTAR POR UN CRITERIO")
        for i in range(len(MenuConsola.CRITERIOS)):
            self.__salida(f"  {i + 1}. {MenuConsola.CRITERIOS[i]}")
        criterio = self.__leer_dato(
            "Elija el criterio: ",
            lambda texto: Validador.validar_opcion(texto, 1, len(MenuConsola.CRITERIOS)))
        if criterio == 1:
            self.__consultar_por_cedula()
        elif criterio == 2:
            self.__consultar_por_mes()
        elif criterio == 3:
            self.__consultar_por_estado()

    def __consultar_por_cedula(self) -> None:
        cedula = self.__leer_dato("Cédula a consultar: ", Validador.validar_cedula)
        integrante = self.__gestor.buscar_integrante(cedula)
        if integrante is None:
            self.__salida(f"[AVISO] No existe un integrante con la cédula {cedula}.")
            return
        fila = self.__gestor.buscar_indice_integrante(cedula)
        aportes = self.__gestor.aportes_de_integrante(cedula)
        self.__salida(f"\nCédula : {integrante.cedula}")
        self.__salida(f"Nombres: {integrante.nombres}")
        self.__salida(f"Cargo  : {integrante.cargo}\n")
        if len(aportes) == 0:
            self.__salida("El integrante todavía no tiene aportes registrados.")
            return
        encabezado = f"{'Mes':<12}{'Valor':>9}   {'Estado':<9}"
        self.__salida(encabezado)
        self.__salida("-" * len(encabezado))
        monto_pendiente = 0.0
        for i in range(len(aportes)):
            aporte = aportes[i]
            if not aporte.al_dia:
                monto_pendiente += aporte.valor
            self.__salida(f"{GestorAportes.nombre_mes(aporte.mes):<12}{aporte.valor:>9.2f}   {aporte.descripcion_estado:<9}")
        self.__salida("-" * len(encabezado))
        pendientes = self.__gestor.pendientes_integrante(fila)
        situacion = "AL DÍA" if self.__gestor.integrante_al_dia(fila) else f"CON {pendientes} APORTE(S) PENDIENTE(S)"
        self.__salida(f"Aportes registrados: {self.__gestor.cantidad_aportes_integrante(fila)} | "
                      f"Total: ${self.__gestor.total_integrante(fila):,.2f} | "
                      f"Promedio: ${self.__gestor.promedio_integrante(fila):,.2f}")
        self.__salida(f"Pendiente por cobrar: ${monto_pendiente:,.2f} | Situación: {situacion}")

    def __consultar_por_mes(self) -> None:
        mes = self.__leer_dato(
            "Mes a consultar (1-12): ",
            lambda texto: Validador.validar_mes(Validador.convertir_entero(texto, "El mes")))
        nombre_mes = GestorAportes.nombre_mes(mes)
        aportes = self.__gestor.aportes_por_mes(mes)
        if len(aportes) == 0:
            self.__salida(f"[AVISO] No hay aportes registrados en {nombre_mes}.")
            return
        self.__salida(f"\nAportes de {nombre_mes}:")
        encabezado = f"{'N°':>3}  {'Integrante':<30}  {'Cargo':<24}  {'Valor':>8}  {'Estado':<9}"
        self.__salida(encabezado)
        self.__salida("-" * len(encabezado))
        recaudado = 0.0
        por_cobrar = 0.0
        for i in range(len(aportes)):
            aporte = aportes[i]
            integrante = self.__gestor.buscar_integrante(aporte.cedula)
            if aporte.al_dia:
                recaudado += aporte.valor
            else:
                por_cobrar += aporte.valor
            self.__salida(f"{i + 1:>3}  {self.__recortar(integrante.nombres, 30):<30}  "
                          f"{self.__recortar(integrante.cargo, 24):<24}  {aporte.valor:>8.2f}  "
                          f"{aporte.descripcion_estado:<9}")
        self.__salida("-" * len(encabezado))
        columna = mes - 1
        self.__salida(f"Total del mes: ${self.__gestor.total_mes(columna):,.2f} | "
                      f"Promedio: ${self.__gestor.promedio_mes(columna):,.2f} | "
                      f"Recaudado: ${recaudado:,.2f} | Por cobrar: ${por_cobrar:,.2f}")

    def __consultar_por_estado(self) -> None:
        estado = self.__leer_dato(
            "Estado a consultar [A = al día / P = pendiente]: ",
            lambda texto: Validador.validar_estado(Validador.convertir_caracter(texto, "El estado")))
        aportes = self.__gestor.aportes_por_estado(estado)
        descripcion = "al día" if estado == Validador.ESTADO_AL_DIA else "pendientes"
        if len(aportes) == 0:
            self.__salida(f"[AVISO] No hay aportes {descripcion}.")
            return
        self.__salida(f"\nAportes {descripcion}:")
        encabezado = f"{'N°':>3}  {'Cédula':<10}  {'Integrante':<30}  {'Mes':<10}  {'Valor':>8}"
        self.__salida(encabezado)
        self.__salida("-" * len(encabezado))
        suma = 0.0
        for i in range(len(aportes)):
            aporte = aportes[i]
            suma += aporte.valor
            self.__salida(f"{i + 1:>3}  {aporte.cedula:<10}  "
                          f"{self.__recortar(self.__gestor.nombre_de(aporte.cedula), 30):<30}  "
                          f"{GestorAportes.nombre_mes(aporte.mes):<10}  {aporte.valor:>8.2f}")
        self.__salida("-" * len(encabezado))
        self.__salida(f"Cantidad: {len(aportes)} aporte(s) | Suma: ${suma:,.2f}")

    # ------------------------------------------------------------------
    # Opción 4: Reporte de resumen (matriz)
    # ------------------------------------------------------------------
    def __reporte(self) -> None:
        self.__titulo("REPORTE DE RESUMEN: APORTES POR INTEGRANTE Y MES (USD)")
        gestor = self.__gestor
        if gestor.esta_vacio:
            self.__salida("No hay integrantes registrados. Use la opción 1 o la 6.")
            return
        encabezado = f"{'Integrante':<16}"
        for columna in range(GestorAportes.NUM_MESES):
            encabezado += f"{GestorAportes.MESES[columna]:>6} "
        encabezado += f"{'Total':>9}{'Prom.':>8}"
        self.__salida(encabezado)
        self.__salida("-" * len(encabezado))

        for fila in range(gestor.cantidad_integrantes):        # recorrido por filas
            linea = f"{self.__recortar(gestor.obtener_integrante(fila).nombre_corto, 15):<16}"
            for columna in range(GestorAportes.NUM_MESES):      # recorrido por columnas
                linea += self.__formatear_celda(fila, columna)
            linea += f"{gestor.total_integrante(fila):>9.2f}{gestor.promedio_integrante(fila):>8.2f}"
            self.__salida(linea)
        self.__salida("-" * len(encabezado))

        linea_total = f"{'Total mes':<16}"
        linea_promedio = f"{'Promedio mes':<16}"
        for columna in range(GestorAportes.NUM_MESES):
            if gestor.cantidad_aportes_mes(columna) == 0:
                linea_total += f"{'-':>6} "
                linea_promedio += f"{'-':>6} "
            else:
                linea_total += f"{gestor.total_mes(columna):>6.2f} "
                linea_promedio += f"{gestor.promedio_mes(columna):>6.2f} "
        linea_total += f"{gestor.total_general():>9.2f}"
        linea_promedio += f"{'':>9}{gestor.promedio_general():>8.2f}"
        self.__salida(linea_total)
        self.__salida(linea_promedio)
        self.__salida("Leyenda: * aporte pendiente | - sin registro | Prom. = promedio por aporte registrado")

        al_dia = 0
        for fila in range(gestor.cantidad_integrantes):
            if gestor.integrante_al_dia(fila):
                al_dia += 1
        mes_mayor = gestor.mes_con_mayor_total()
        self.__salida("\nResumen")
        self.__salida(f"  Integrantes registrados ........ {gestor.cantidad_integrantes} de {gestor.capacidad_integrantes}")
        self.__salida(f"  Aportes registrados ............ {gestor.cantidad_aportes} de {gestor.capacidad_aportes}")
        self.__salida(f"  Total recaudado (A) ............ ${gestor.total_por_estado(Validador.ESTADO_AL_DIA):,.2f}")
        self.__salida(f"  Total por cobrar (P) ........... ${gestor.total_por_estado(Validador.ESTADO_PENDIENTE):,.2f}"
                      f" ({gestor.cantidad_por_estado(Validador.ESTADO_PENDIENTE)} aportes)")
        self.__salida(f"  Total general .................. ${gestor.total_general():,.2f}")
        self.__salida(f"  Promedio por aporte ............ ${gestor.promedio_general():,.2f}")
        if mes_mayor > 0:
            self.__salida(f"  Mes con mayor total ............ {GestorAportes.nombre_mes(mes_mayor)}"
                          f" (${gestor.total_mes(mes_mayor - 1):,.2f})")
        self.__salida(f"  Integrantes al día ............. {al_dia} de {gestor.cantidad_integrantes}")

    def __formatear_celda(self, fila: int, columna: int) -> str:
        """Celda de 7 caracteres: valor con 2 decimales y '*' si está pendiente."""
        estado = self.__gestor.estado_celda(fila, columna)
        if estado == GestorAportes.SIN_REGISTRO:
            return f"{'-':>6} "
        marca = "*" if estado == Validador.ESTADO_PENDIENTE else " "
        return f"{self.__gestor.valor_celda(fila, columna):>6.2f}{marca}"

    # ------------------------------------------------------------------
    # Opción 6: Datos de ejemplo
    # ------------------------------------------------------------------
    def __cargar_datos_ejemplo(self) -> None:
        self.__titulo("CARGAR DATOS DE EJEMPLO")
        if not self.__gestor.esta_vacio:
            self.__salida("[AVISO] Ya existen registros. Los datos de ejemplo solo se cargan en un sistema vacío.")
            return
        cantidad = cargar_datos_ejemplo(self.__gestor)
        self.__salida(f"[OK] Se cargaron {self.__gestor.cantidad_integrantes} integrantes y {cantidad} aportes "
                      f"(enero a noviembre de 2026). Los datos son ficticios.")

    # ------------------------------------------------------------------
    # Utilidades de presentación y lectura
    # ------------------------------------------------------------------
    def __leer_dato(self, mensaje: str, conversor):
        """Pide un dato hasta que el conversor lo acepte (no lance ValueError)."""
        while True:
            texto = self.__entrada(mensaje)
            try:
                return conversor(texto)
            except ValueError as error:
                self.__salida(f"  [ERROR] {error} Intente de nuevo.")

    def __mostrar_encabezado(self) -> None:
        self.__salida("=" * MenuConsola.ANCHO)
        self.__salida("ASOCIACIÓN DE EMPLEADOS - CONTROL DE APORTES MENSUALES".center(MenuConsola.ANCHO))
        self.__salida("Estructura de Datos | Práctica 01 | Universidad Estatal Amazónica".center(MenuConsola.ANCHO))
        self.__salida("=" * MenuConsola.ANCHO)

    def __mostrar_menu(self) -> None:
        self.__salida("\n" + " MENÚ PRINCIPAL ".center(MenuConsola.ANCHO, "-"))
        for i in range(len(MenuConsola.OPCIONES)):
            self.__salida(f"  {i + 1}. {MenuConsola.OPCIONES[i]}")
        self.__salida(f"  Registros: {self.__gestor.cantidad_integrantes}/{self.__gestor.capacidad_integrantes}"
                      f" integrantes | {self.__gestor.cantidad_aportes}/{self.__gestor.capacidad_aportes} aportes")
        self.__salida("-" * MenuConsola.ANCHO)

    def __titulo(self, texto: str) -> None:
        self.__salida("\n" + "=" * MenuConsola.ANCHO)
        self.__salida(texto.center(MenuConsola.ANCHO))
        self.__salida("=" * MenuConsola.ANCHO)

    @staticmethod
    def __recortar(texto: str, ancho: int) -> str:
        """Acorta un texto largo para que la tabla no se desalinee."""
        return texto if len(texto) <= ancho else texto[:ancho - 1] + "…"
