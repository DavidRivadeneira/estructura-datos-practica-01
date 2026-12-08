# Sistema de control de aportes de una asociación de empleados

Aplicación de consola en **Python 3** que registra y consulta los aportes mensuales de los integrantes de una asociación de empleados. Muestra además un reporte de resumen en forma de **matriz integrante × mes**, con totales y promedios.

Es la **Guía de Prácticas #01 – Identificación y aplicación de tipos de datos en la resolución de problemas**, de la asignatura **Estructura de Datos (UEA-L-UFB-032)** de la Universidad Estatal Amazónica, periodo octubre 2026 – abril 2027. Corresponde al **problema C: Aportes de una asociación de empleados**.

## Problema

Una asociación de empleados cobra a cada integrante un aporte mensual. Para cada aporte se registran estos datos:

- la cédula, los nombres y el cargo del integrante;
- el mes y el valor del aporte;
- su estado: **al día** o **pendiente**.

La directiva necesita saber cuánto aportó cada integrante y cuánto se reunió cada mes, con sus promedios, y quién tiene aportes pendientes. El programa organiza esa información con **vectores**, **matrices** y **registros**, como pide la guía, sin reemplazarlos por otras colecciones.

## Requisitos

- **Python 3.10 o superior** (probado con Python 3.14.3 en Windows 11).
- No usa librerías externas: solo la biblioteca estándar (`re`, `unicodedata`, `unittest`).
- Una consola de al menos **120 columnas** para que el reporte se vea completo (en Windows, CMD y la terminal de VS Code tienen ese ancho por defecto o se pueden ensanchar).

## Cómo ejecutarlo en Windows (paso a paso)

1. **Instale Python** desde [python.org/downloads](https://www.python.org/downloads/). En el instalador, marque **"Add python.exe to PATH"**.
2. **Abra CMD**: presione `Win + R`, escriba `cmd` y presione Enter.
3. **Verifique la instalación**:
   ```cmd
   python --version
   ```
4. **Descargue el proyecto**, con Git:
   ```cmd
   git clone https://github.com/DavidRivadeneira/estructura-datos-practica-01.git
   cd estructura-datos-practica-01
   ```
   O, sin Git: en GitHub use **Code → Download ZIP**, descomprima el archivo y entre a la carpeta con `cd`.
5. **Ejecute el programa**:
   ```cmd
   python main.py
   ```
6. En el menú, la opción **6** carga datos de ejemplo **ficticios**: 6 integrantes y 63 aportes de enero a noviembre de 2026. Sirven para probar enseguida las opciones 2, 3 y 4.

> Si `python` no se reconoce, use `py main.py` (lanzador de Python para Windows).

## Funcionalidades del menú

```
------------------------------------------ MENÚ PRINCIPAL ------------------------------------------
  1. Registrar aporte
  2. Visualizar aportes registrados
  3. Consultar por un criterio
  4. Reporte de resumen (matriz de aportes)
  5. Salir
  6. Cargar datos de ejemplo (demostración)
  Registros: 6/20 integrantes | 63/240 aportes
```

| Opción | Qué hace |
|---|---|
| **1. Registrar** | Pide la cédula. Si el integrante no existe, pide también sus nombres y su cargo. Después pide el mes, el valor y el estado. Valida cada dato y vuelve a pedirlo si es incorrecto. |
| **2. Visualizar** | Muestra todos los aportes en una tabla **ordenada por integrante y mes** (ordenamiento por inserción), en páginas de 15 filas. |
| **3. Consultar** | Busca por **cédula** (con total, promedio y situación del integrante), por **mes** (con total, promedio, monto recaudado y monto por cobrar) o por **estado** (al día o pendiente). |
| **4. Reporte** | Imprime la **matriz integrante × mes** con el total y el promedio de cada fila y de cada columna. Añade un resumen: recaudado, por cobrar, total general, promedio por aporte, mes con mayor total e integrantes al día. |
| **5. Salir** | Termina el programa. |
| 6. Datos de ejemplo | Opción adicional para la demostración. Solo funciona si el sistema está vacío. |

Ejemplo del reporte (opción 4) con los datos de ejemplo:

```
Integrante         Ene    Feb    Mar    Abr    May    Jun    Jul    Ago    Sep    Oct    Nov    Dic     Total   Prom.
---------------------------------------------------------------------------------------------------------------------
Carlos Vargas    20.00  20.00  20.00  20.00  20.00  20.00  22.00  22.00  22.00  22.00  22.00      -    230.00   20.91
María Cuji       20.00  20.00  20.00  20.00  20.00  20.00  22.00  22.00  22.00  22.00  22.00      -    230.00   20.91
Luis Grefa       18.00  18.00  18.00  18.00  18.00  18.00  20.00  20.00  20.00  20.00  20.00*     -    208.00   18.91
Diana Santi      18.00  18.00  18.00  18.00  18.00  18.00  20.00      -  20.00  20.00  20.00      -    188.00   18.80
Jorge Tanguila   15.00  15.00  15.00  15.00  15.00  15.00  17.00  17.00  17.00  17.00* 17.00*     -    175.00   15.91
Rosa Aguinda         -      -  12.00  12.00  12.00  12.00  14.00  14.00  14.00  14.00  14.00*     -    118.00   13.11
---------------------------------------------------------------------------------------------------------------------
Total mes        91.00  91.00 103.00 103.00 103.00 103.00 115.00  95.00 115.00 115.00 115.00      -   1149.00
Promedio mes     18.20  18.20  17.17  17.17  17.17  17.17  19.17  19.00  19.17  19.17  19.17      -             18.24
Leyenda: * aporte pendiente | - sin registro | Prom. = promedio por aporte registrado
```

## Estructura del proyecto

El código está ordenado por capas: modelo, validaciones, servicio e interfaz.

```
estructura-datos-practica-01/
├── main.py                     # Punto de entrada: python main.py
├── modelo/                     # Capa de modelo (registros)
│   ├── integrante.py           #   clase Integrante
│   └── aporte.py               #   clase Aporte
├── validaciones/               # Capa de validaciones
│   ├── validador.py            #   clase Validador (conversiones y reglas)
│   └── excepciones.py          #   errores propios del sistema
├── servicio/                   # Capa de servicio (lógica y estructuras)
│   ├── gestor_aportes.py       #   clase GestorAportes (vectores y matrices)
│   └── datos_ejemplo.py        #   datos ficticios para la demostración
├── interfaz/                   # Capa de interfaz
│   └── menu_consola.py         #   clase MenuConsola
├── tests/                      # Pruebas unitarias (unittest)
│   ├── test_validador.py
│   ├── test_modelo.py
│   ├── test_gestor_aportes.py
│   └── test_menu_consola.py
├── README.md
└── .gitignore
```

## Datos del problema y su tipo

| Dato | Tipo en Python | Ejemplo | Justificación |
|---|---|---|---|
| Cédula | `str` (texto) | `"0204187355"` | Es un identificador, no una cantidad: no se suma ni se promedia. Como `int` perdería el **0 inicial** de las provincias 01 a 09. |
| Nombres | `str` (texto) | `"Rosa Elena Aguinda Vargas"` | Secuencia de caracteres de longitud variable. |
| Cargo | `str` (texto) | `"Tesorera"` | Texto descriptivo. |
| Mes | `int` (entero) | `11` | Valor discreto de 1 a 12. Sirve directamente como índice de columna (`mes - 1`). |
| Valor del aporte | `float` (real) | `22.00` | Cantidad en dólares con decimales. Se redondea a 2 decimales (ver nota). |
| Estado | carácter (`str` de longitud 1) | `'A'` / `'P'` | Solo admite dos símbolos: `A` (al día) o `P` (pendiente). Python no tiene un tipo `char`, así que se valida que sea un único carácter. |
| Al día | `bool` (lógico) | `True` | Se obtiene del estado (`estado == 'A'`) y se usa en decisiones: situación del integrante y montos recaudados o por cobrar. |
| Contadores, índices, capacidad | `int` | `63`, `20` | Cuentan posiciones usadas y recorren vectores y matrices. |
| Totales y promedios | `float` | `1149.00`, `18.24` | Resultados de sumas y divisiones con decimales. |

**Conversiones de tipos** (marcadas en el código con `# [CONVERSIÓN]`):

- `int(texto)`: el mes y la opción del menú (`Validador.convertir_entero`).
- `float(texto)`: el valor del aporte; acepta `15,50`, `15.50` o `$15` (`Validador.convertir_real`).
- `int(caracter)`: cada dígito de la cédula en el algoritmo módulo 10.
- carácter → `bool`: `Aporte.al_dia` devuelve `estado == 'A'`.
- `int` → `float`: si el valor llega como entero, `Validador.validar_valor` lo convierte con `float()`.
- número → texto: `f"{valor:.2f}"` al imprimir las tablas.

> **Nota sobre el dinero.** `float` almacena muchos decimales de forma aproximada. Por eso cada valor se redondea a 2 decimales y se rechazan los montos con más decimales. En un sistema contable real convendría usar `decimal.Decimal`.

## Estructuras de datos utilizadas

| Estructura | Dónde está | Cómo se usa |
|---|---|---|
| **Vector** de integrantes | `GestorAportes.__integrantes` | Arreglo de **capacidad fija** (`[None] * 20`) con un contador de posiciones usadas. Inserta al final en O(1) y busca por cédula con búsqueda lineal O(n). No usa `append`. |
| **Vector** de aportes | `GestorAportes.__aportes` | Capacidad fija de 240 (20 integrantes × 12 meses). Guarda los registros en el orden de ingreso. Las consultas crean vectores del tamaño exacto. |
| Vectores de encabezados | `GestorAportes.MESES`, `NOMBRES_MESES`, `MenuConsola.OPCIONES`, `Validador.COEFICIENTES_CEDULA` | Vectores constantes: nombres de las columnas, opciones del menú y coeficientes del módulo 10. |
| **Matriz** de valores | `GestorAportes.__matriz_valores` | Arreglo bidimensional `float` de **20 × 12**. Fila = integrante (misma posición que en el vector), columna = mes − 1. Permite sumas y promedios por fila y por columna. |
| **Matriz** de estados | `GestorAportes.__matriz_estados` | Matriz de caracteres de 20 × 12 (`'-'`, `'A'` o `'P'`). Detecta en O(1) si un mes ya está registrado y marca los pendientes en el reporte. |
| **Registros** | `Integrante`, `Aporte` | Equivalen a `struct`: agrupan campos de distinto tipo. Usan `__slots__` para fijar los campos y atributos privados `__` con `@property`. |
| **Clases (POO)** | 5 clases | Ver diagrama. Cada una tiene una responsabilidad. |

Las filas de cada matriz se crean una por una (`[[0.0] * 12 for _ in range(20)]`). Con `[[0.0] * 12] * 20` todas las filas serían la misma lista.

### Diagrama de clases

```mermaid
classDiagram
    class Integrante {
        -str cedula
        -str nombres
        -str cargo
        +nombre_corto() str
    }
    class Aporte {
        -str cedula
        -int mes
        -float valor
        -str estado
        +al_dia() bool
        +descripcion_estado() str
    }
    class Validador {
        +validar_cedula(texto) str
        +validar_nombres(texto) str
        +validar_mes(mes) int
        +validar_valor(valor) float
        +validar_estado(estado) str
        +convertir_entero(texto) int
        +convertir_real(texto) float
        +convertir_caracter(texto) str
    }
    class GestorAportes {
        -list integrantes
        -list aportes
        -list matriz_valores
        -list matriz_estados
        +registrar_integrante()
        +registrar_aporte()
        +aportes_ordenados() list
        +aportes_de_integrante(cedula) list
        +aportes_por_mes(mes) list
        +aportes_por_estado(estado) list
        +total_integrante(fila) float
        +promedio_mes(columna) float
    }
    class MenuConsola {
        -GestorAportes gestor
        +ejecutar()
    }
    MenuConsola --> GestorAportes : usa
    GestorAportes o-- Integrante : vector de 20
    GestorAportes o-- Aporte : vector de 240
    Integrante ..> Validador : valida
    Aporte ..> Validador : valida
    MenuConsola ..> Validador : valida entradas
```

## Validación y control de errores

- **Cédula ecuatoriana**: 10 dígitos, provincia entre 01 y 24 (o 30), tercer dígito menor que 6 y **dígito verificador módulo 10**.
- **Nombres**: solo letras, con al menos un nombre y un apellido. **Cargo**: solo letras.
- **Mes**: entero de 1 a 12. **Valor**: número mayor que 0 y hasta $500, con 2 decimales como máximo (rechaza `nan`, `inf` y notación científica).
- **Estado**: un solo carácter, `A` o `P`. **Menú**: opción entera dentro del rango.
- **Vector lleno**, **integrante duplicado** y **aporte duplicado en el mismo mes**: excepciones propias (`VectorLlenoError`, `RegistroDuplicadoError`, `RegistroNoEncontradoError`).
- Cada dato no válido muestra un mensaje claro y **se vuelve a pedir**. Los promedios no dividen entre cero.
- `Ctrl+C` cancela la operación en curso. El fin de entrada y los errores inesperados también se controlan: **el programa no se cierra por un error**.

## Pruebas

Desde la carpeta del proyecto:

```cmd
python -m unittest -v
```

Son **52 pruebas** de validaciones, registros, consultas, cálculos de la matriz y recorridos completos del menú (con el teclado simulado, incluidas entradas no válidas). Resultado esperado: `OK`.

## Declaración de uso de inteligencia artificial

Este proyecto se desarrolló con apoyo de **Claude**, asistente de inteligencia artificial de Anthropic, como lo permite la guía de la práctica.

- **Para qué se usó:** analizar la guía y la rúbrica, proponer el diseño por capas, generar el código, las pruebas y este README, y redactar el borrador del informe.
- **Instrucciones principales:** resolver uno de los tres problemas de la guía en Python con POO y atributos encapsulados; usar vectores de capacidad fija, matrices de dimensiones fijas y registros, sin otras colecciones; usar los cinco tipos de datos con conversiones explícitas; validar la cédula con el módulo 10; y escribir pruebas con `unittest`.
- **Cómo se verificó:** ejecutando el programa en CMD y probando cada opción y entradas no válidas; con las 52 pruebas unitarias; calculando a mano los totales y promedios de la matriz; y revisando el código.

Las decisiones finales, la revisión y la validación las hizo el autor, que comprende la solución y puede explicarla.

## Autor

**Juan David Rivadeneira Cuascota**
Carrera de Tecnologías de la Información, 3.er semestre, Universidad Estatal Amazónica.
Asignatura: Estructura de Datos (paralelo A). Docente: Ing. Santiago Israel Nogales Guerrero, Mgs.
Periodo académico: octubre 2026 – abril 2027.

## Referencias

- Anthropic. (2026). *Claude* [Modelo de lenguaje grande]. https://claude.ai
- Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4.ª ed.). MIT Press. https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/
- Miller, B. N., Ranum, D. L., & Yasinovskyy, R. (2023). *Problem solving with algorithms and data structures using Python* (3.ª ed.). Franklin, Beedle & Associates. https://fbeedle.com/home/30-problem-solving-with-algorithms-and-data-structures-using-python3rd-edition-9781590282830.html
- Python Software Foundation. (2026a). *Built-in types*. Documentación de Python 3.15. https://docs.python.org/es/3/builtins/stdtypes.html
- Python Software Foundation. (2026b). *Clases*. Documentación de Python 3.15. https://docs.python.org/es/3/tutorial/classes.html
- Python Software Foundation. (2026c). *Errores y excepciones*. Documentación de Python 3.15. https://docs.python.org/es/3/tutorial/errors.html
- Python Software Foundation. (2026d). *Estructuras de datos*. Documentación de Python 3.15. https://docs.python.org/es/3/tutorial/datastructures.html
- Python Software Foundation. (2026e). *Una introducción informal a Python*. Documentación de Python 3.15. https://docs.python.org/es/3/tutorial/introduction.html
- Python Software Foundation. (2026f). *unittest — Unit testing framework*. Documentación de Python 3.15. https://docs.python.org/es/3/library/unittest.html
