# Analizador PF2025

Analizador léxico, sintáctico y semántico educativo en Python 3. Usa únicamente la biblioteca estándar. Las fases se ejecutan juntas; el programa analiza tipos y construye un AST, no ejecuta el código PF2025.

## Ejecutar

Desde esta carpeta:

```powershell
python src/analizador_lexico.py
```

El analizador localiza sus archivos respecto a `src/analizador_lexico.py`, independientemente del directorio de ejecución. **No modificar `entrada/progfte.txt`**, entrada fija de la práctica.

## Compilar y ejecutar el .exe en DOSBox

```powershell
compilar_exe.bat
```

El script hace todo en un solo paso:

1. Ejecuta el analizador y regenera `salida/progfte.asm`.
2. Copia `macros/macros.lib` a `salida/macros/` para resolver el `INCLUDE`.
3. Abre DOSBox, ensambla con TASM (`tools/TASM.EXE`), enlaza con TLINK (`tools/TLINK.EXE`) y ejecuta `salida/progfte.exe`.

Sin argumento compila `entrada/progfte.txt`. Para otro fuente se pasa el nombre:

```powershell
compilar_exe.bat calc
compilar_exe.bat prom
```

o, para la calculadora, doble clic en `compilar_calc.bat` (es el mismo comando).

Requisitos: Python en el PATH y DOSBox 0.74-3 instalado en `C:\Program Files (x86)\DOSBox-0.74-3\DOSBox.exe` (si cambia, edita `DOSBOXPATH` al inicio del `.bat`).

`MASM.EXE` / `LINK` no son necesarios: son programas de 16 bits y Windows de 64 bits no los ejecuta fuera de DOSBox.

### Compilar a mano dentro de DOSBox

`compilar_exe.bat` hace esto; para reproducirlo manualmente, **la línea `path d:\` es obligatoria** (sin ella DOS responde `Illegal command: tasm`):

```dos
mount c C:\Users\Vargas\Documents\Analizador
mount d C:\Users\Vargas\Documents\Analizador\tools
path d:\
c:
cd salida
tasm calc.asm
tlink calc
calc.exe
```

El `tasm` resuelve el `INCLUDE macros\macros.lib` porque el `.bat` copia la librería a `salida\macros\`; si compilas a mano desde cero, crea esa carpeta y copia `macros\macros.lib` dentro. `TLINK` busca `DPMI16BI.OVL` en `tools\`, por eso también necesita el `path d:\`.

Los nombres deben caber en 8.3 (`calc`, `prom`, `progfte`), porque TASM corre dentro de DOS.

## Calculadora de ejemplo (`calc.txt`)

`entrada/calc.txt` es un segundo programa PF2025: pide dos números, muestra un menú de operaciones y al final imprime todos los resultados dentro de un marco de 60 columnas centrado en la pantalla de 80.

```powershell
compilar_exe.bat calc
```

o doble clic en `compilar_calc.bat`.

Genera `salida/calc.dep|tab|tok|sem|ast.json|ic|cuad|int|trip|asm`, ensambla y enlaza `salida/CALC.EXE` y lo ejecuta en DOSBox. Sin argumento, `compilar_exe.bat` sigue compilando `progfte.txt`.

Salida real del ejecutable en DOSBox (`salida/calc.log`, imagen en `build/calc_salida.png`):

```text
          +=============== CALCULADORA BASICA PF2025 ================+
          +----------------------------------------------------------+
          |          Primer numero              :  12
          +----------------------------------------------------------+
          |          Segundo numero             : 4
          +----------------------------------------------------------+
          +------------------ MENU DE OPERACIONES -------------------+
          |                1) Suma                                   |
          |                2) Resta                                  |
          |                3) Multiplicacion                         |
          |                4) Division                               |
          |          Seleccione una opcion      : 1
          +----------------------- RESULTADOS -----------------------+
          |          Operacion elegida ........ : Suma               |
          |          Suma ..................... : 16                 |
          |          Resta .................... : 8                  |
          |          Multiplicacion ........... : 48                 |
          |          Division ................. : 3                  |
          +==========================================================+
```

### Marco con valores en la misma línea

`impcad`/`impdig` terminan la línea, así que un valor imprimido después de un encabezado caería en el renglón siguiente. Para que quede dentro del marco, el generador detecta los literales que terminan en `": "` (encabezado de una fila) y:

- emite `IMP_CAD_LIT_FILA`, que imprime el texto **sin** salto de línea (la fila queda abierta para el dato o para lo que teclee el usuario con `leerdig`/`leercad`);
- si el siguiente valor es un `impdig`/`impBool`, emite `IMP_DIG_FILA`/`IMP_BOOL_FILA`, que imprimen el valor, rellenan con espacios hasta la columna 69 y escriben el borde derecho `|`.

La columna sale de `GeneradorCodigoObjeto.COL_BORDE_MARCO` (margen de 10 + 59 = 69). El conteo de columnas lo lleva la variable `_COL_ACT` del runtime, porque `INT 10h` no es fiable cuando la salida está redirigida a un archivo.

## Promedio de x alumnos (`prom.txt`)

`entrada/prom.txt` es un tercer programa PF2025: pregunta cuántos alumnos se van a promediar (valida el rango 1–99), pide cada nota entera de 0 a 100 y vuelve a pedirla si está fuera de rango. Antes de cada nota muestra el número de alumno (`Alumno : N`), así se ve el avance. Al final muestra, dentro del mismo marco de 60 columnas centrado, cuántos alumnos fueron, la suma de notas, el promedio entero, la nota mayor, la menor y cuántos aprobaron (>= 70) y reprobaron.

```powershell
compilar_exe.bat prom
```

Genera `salida/prom.dep|tab|tok|sem|ast.json|ic|cuad|int|trip|asm`, ensambla y enlaza `salida/PROM.EXE` y lo ejecuta en DOSBox. El promedio es división entera (`suma / alumnos`), por eso se valida antes que `alumnos >= 1`.

Salida con 3 alumnos y notas 85, 62 y 91 (se comprobó que `0` y `150` se rechazan y vuelven a pedir el dato):

```text
          +=============== PROMEDIO DE CALIFICACIONES ===============+
          +----------------------------------------------------------+
          |          Cuantos alumnos (1-99)     : 0
          |          Cantidad invalida (1-99)   : 3
          +----------------------------------------------------------+
          |          Alumno                     : 1                  |
          |          Nota del alumno            : 150
          |          Nota invalida (0-100)      : 85
          |          Alumno                     : 2                  |
          |          Nota del alumno            : 62
          |          Alumno                     : 3                  |
          |          Nota del alumno            : 91
          +----------------------- RESULTADOS -----------------------+
          |          Alumnos .................. : 3                  |
          |          Suma de notas ............ : 238                |
          |          Promedio (entero) ........ : 79                 |
          |          Nota mayor ............... : 91                 |
          |          Nota menor ............... : 62                 |
          |          Aprobados ................ : 2                  |
          |          Reprobados ............... : 1                  |
          +==========================================================+
```

Las filas de captura (`leerdig`) quedan abiertas por la derecha a propósito: el número se teclea en esa misma línea y el Enter del usuario avanza el cursor. Las filas de resultado se cierran con `|` en la columna 70.

## Archivos

| Archivo | Contenido |
|---|---|
| `src/analizador_lexico.py` | Analizador y generación de resultados |
| `entrada/progfte.txt` | Programa de referencia |
| `entrada/calc.txt` | Calculadora de ejemplo (marco centrado, menú y resultados) |
| `entrada/prom.txt` | Promedio de x alumnos (marco centrado, validación y resultados) |
| `salida/progfte.dep` | Vista del código sin comentarios y con espacios normalizados |
| `salida/progfte.tab` | Tabla léxica: lexema, token y referencia |
| `salida/progfte.tok` | Tokens y errores unificados |
| `salida/progfte.sem` | Tabla semántica: ámbito, declaraciones, valor propagado y errores |
| `salida/progfte.ast.json` | AST jerárquico con tipos, posiciones y valores constantes |
| `documentacion_semantica.md` | Informe editable |
| `docs/generar_pdf.py` | Generador del informe; requiere ReportLab |
| `output/pdf/Documentacion_PF2025.pdf` | Informe sin portada |

Los archivos de salida son generados automáticamente. Con la entrada vigente el ejemplo conserva **306 tokens, 65 símbolos, 6 variables y 1 error**: lectura incompatible en el renglón 14 (`leerdig` sobre una variable `cad`).

## Lenguaje

```text
pf2025 nombre
decl
Ent contador;
Bool activo;
cad mensaje;
inicio
contador := 3;
activo := verdadero;
mientras contador > 0 y activo hacer
    impdig(contador);
    contador := contador - 1;
finmientras;
fin
```

- Tipos: `Ent`, `cad`, `Bool`; tipos internos: `ent`, `cad`, `bool`.
- Variables globales, declaradas antes de `inicio`; no se permiten declaraciones locales.
- Identificador: una letra seguida de letras o dígitos; `_` no permitido. Se admiten letras Unicode mediante `isalpha`/`isalnum`.
- Palabras reservadas originales: códigos 100-120; `mientras`, `hacer`, `finmientras`: 121-123.
- Operadores y delimitadores: 500-514. Identificadores: desde 600; enteros: desde 700; cadenas: desde 800.
- Condicional: `si ... entonces ... [sino ...] finsi`.
- Lectura: `leerdig(variableEnt)`, `leercad(variableCad)`.
- Impresión: `impcad(expresionCad)`. Por indicación de la práctica, **no se exige tipo de salida en `impdig` ni `impBool`**, aunque sus expresiones y variables sí se revisan.
- Cadenas de una línea entre comillas dobles, sin escapes. Comentarios `/* ... */`, no anidados.
- Columnas desde 1 sobre caracteres originales; un tabulador cuenta como un carácter.

Cada error se imprime con renglón, columna, tipo de error, tipos implicados y descripción; la fase (`Lexico`/`Sintactico`/`Semantico`) se conserva internamente para clasificación y orden. Las variables `Ent` asignadas a expresiones constantes propagan su valor: `a := 10; b := 2;` hace evaluable `a / b`, y un divisor calculado en cero (p. ej. `a / (b - 2)` con `b = 2`) se reporta como `Division por cero`; `leerdig`/`leercad` y las asignaciones dentro de `si`/`mientras` dejan el valor en desconocido. El valor final de cada variable se muestra en `progfte.sem` (`Valor:`) y la evaluación de cada operación, en `progfte.ast.json` (`valor`).

## Generar el informe

```powershell
python docs/generar_pdf.py
```

El informe se basa en la rúbrica U1 proporcionada, sin las dos restricciones de impresión indicadas y sin portada por solicitud del usuario. La reflexión personal propuesta debe adaptarse a la experiencia de cada integrante. La explicación individual y la entrega en plataforma son responsabilidad del equipo.
