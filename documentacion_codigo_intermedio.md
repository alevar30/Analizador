# Generador de código intermedio PF2025

Lenguajes y Autómatas | Fase de generación de código intermedio | 26 de octubre de 2026

## 1. Objetivo y alcance

Esta fase traduce el AST anotado por el analizador semántico a **código de tres direcciones (TAC)** y lo presenta también como **cuádruplos**. El generador no ejecuta el programa: recorre el AST y emite instrucciones con, como máximo, tres direcciones.

PF2025 permite asignaciones, expresiones aritméticas, relacionales y lógicas, condicionales `si ... sino ... finsi`, ciclos `mientras ... hacer ... finmientras` y llamadas de entrada/salida. No incluye arreglos, registros, apuntadores, procedimientos definidos por el usuario ni ciclos `for`; por eso algunos puntos de la rúbrica se marcan como **no aplicables** y se justifican en la sección 8.

El generador se ejecuta después del análisis semántico y agrega dos archivos a la salida:

| Archivo | Contenido |
|---|---|
| `salida/progfte.ic` | Listado legible de código de tres direcciones, con renglón de origen |
| `salida/progfte.cuad` | Tabla de direcciones y tabla de cuádruplos |

Para el ejemplo de la rúbrica se incluye `ejemplos/codigo_intermedio.txt`, que contiene la expresión `a := b * -c + b * -c`, un condicional con `sino` y un ciclo `mientras`. No se modifica `entrada/progfte.txt`.

## 2. Direcciones

El modelo distingue las tres direcciones de valor que pide la rúbrica y una dirección auxiliar para los saltos:

| Tipo | Ejemplos | Origen |
|---|---|---|
| Nombre | `a`, `resultado`, `nombreUsuario` | Variable declarada en el programa |
| Constante | `10`, `"Hola"`, `verdadero`, `falso` | Literal del programa |
| Temporal | `t1`, `t2`, `t3` | Valor generado por el compilador |
| Etiqueta | `L1`, `L2`, `L3` | Destino de un salto; no representa un valor |

Los temporales y las etiquetas se generan con numeración consecutiva. Antes de crear `t1` o `L1` se comprueba que el nombre no coincida con una variable declarada, de modo que una variable llamada `t1` o `L1` nunca se confunda con un valor generado. La tabla de direcciones de `.cuad` clasifica cada dirección exactamente en uno de estos tipos.

## 3. Instrucciones y cuádruplos

Cada instrucción se almacena internamente como un registro con operador, dos argumentos y resultado. Esa representación es el cuádruplo; el archivo `.ic` muestra la misma información en notación de tres direcciones. Se eligió la alternativa de **registros con campos** (`op`, `arg1`, `arg2`, `resultado`) en lugar de una jerarquía de clases, tal como permite la rúbrica.

| Forma de la rúbrica | Cuádruplo | Notación TAC |
|---|---|---|
| Asignación binaria `x = y op z` | `(op, y, z, x)` | `x = y op z` |
| Asignación unaria `x = op y` | `(uminus, y, -, x)` | `x = -y` |
| Copia `x = y` | `(=, y, -, x)` | `x = y` |
| Salto incondicional | `(goto, -, -, L)` | `goto L` |
| Salto condicional `if x goto L` | `(if, x, -, L)` | `if x goto L` |
| Salto condicional `ifFalse x goto L` | `(ifFalse, x, -, L)` | `ifFalse x goto L` |
| Salto condicional `if x relop y goto L` | `(if<, x, y, L)` | `if x < y goto L` |
| Llamada: parámetro | `(param, x, -, -)` | `param x` |
| Llamada: invocación | `(call, f, n, -)` | `call f, n` |
| Definición de etiqueta | `(label, -, -, L)` | `L:` |

`label` es una pseudoinstrucción: no se ejecuta, solo marca el destino de un salto. Por eso la tabla de cuádruplos informa cuántas instrucciones son ejecutables y cuántas son etiquetas.

Las llamadas de PF2025 son las funciones integradas de entrada/salida (`leerdig`, `leercad`, `impdig`, `impcad`, `impBool`). Se traducen como `param` + `call`; en las lecturas, el parámetro es el nombre de la variable que recibe el dato. No hay procedimientos definidos por el usuario ni retornos explícitos en el lenguaje.

## 4. Traducción de expresiones

El recorrido es postorden: primero se generan los operandos y luego la operación. Cada operación produce un temporal nuevo.

- Un literal o una variable se usa directamente como dirección.
- Un paréntesis se elimina y se traduce su expresión interna.
- `-E` genera `t = -E`.
- `E1 op E2` genera el código de `E1`, el código de `E2` y `t = E1 op E2`.
- Una comparación usada como valor genera `t = E1 relop E2`; en una condición se traduce como salto `if E1 relop E2 goto L`.
- `y` y `o` se traducen con corto circuito y etiquetas intermedias.
- `no E` usa `ifFalse` cuando `E` es un valor booleano simple; si `E` es compuesta, intercambia las etiquetas de verdadero y falso.

Ejemplo exacto de la rúbrica, tomado de `ejemplos/codigo_intermedio.txt`:

```text
a := b * -c + b * -c;
```

```text
t1 = -c
t2 = b * t1
t3 = -c
t4 = b * t3
t5 = t2 + t4
a = t5
```

No se aplica eliminación de subexpresiones comunes: `b * -c` aparece dos veces en la fuente y se generan dos temporales distintos. El objetivo es conservar la estructura de la expresión, no optimizarla.

## 5. Control de flujo

### Condicional con `sino`

Para `si C entonces A sino B finsi` se generan dos etiquetas y una de fin:

```text
if C goto Ltrue
goto Lfalse
Ltrue:
  código de A
  goto Lfin
Lfalse:
  código de B
Lfin:
```

Resultado real del ejemplo para `si a > b entonces ... sino ... finsi`:

```text
if a > b goto L1
goto L2
L1:
  t6 = a - b
  resultado = t6
  goto L3
L2:
  t7 = b - a
  resultado = t7
L3:
```

### Ciclo `mientras`

Para `mientras C hacer A finmientras` se coloca la etiqueta de inicio antes de la condición y un salto incondicional al final del cuerpo:

```text
L4:
  if C goto Lcuerpo
  goto Lfin
Lcuerpo:
  código de A
  goto L4
Lfin:
```

Resultado real del ciclo del ejemplo, que además usa `y` con corto circuito:

```text
L4:
  if a > 0 goto L5
  goto L9
L5:
  if activo goto L6
  goto L9
L6:
  t8 = a - 1
  a = t8
  if a == 5 goto L7
  goto L8
L7:
  activo = falso
L8:
  goto L4
L9:
```

En `a > 0 y activo`, si la primera comparación es falsa se salta directamente a `L9` sin evaluar `activo`; si es verdadera, se evalúa la segunda condición. Ese es el corto circuito.

## 6. Resultado sobre el programa de referencia

En `entrada/progfte.txt`, la asignación

```text
resultado := (a + b) * 2 - 4;
```

se traduce como:

```text
t5 = a + b
t6 = t5 * 2
t7 = t6 - 4
resultado = t7
```

Una asignación directa, como `a := 10;`, produce una instrucción de copia:

```text
a = 10
```

Una condición relacional, como la del primer `si`, produce el salto de la rúbrica:

```text
if a == b goto L1
goto L2
```

Los dos `si` con `no` del programa de referencia permiten verificar la forma `ifFalse`:

```text
ifFalse esValido goto L20
goto L21
```

```text
ifFalse terminado goto L22
goto L24
```

La salida vigente del programa de referencia contiene **122 instrucciones** (98 ejecutables y 24 etiquetas), **7 temporales** y **24 etiquetas**. El ejemplo adicional contiene **35 instrucciones** (26 ejecutables y 9 etiquetas) y **8 temporales**.

## 7. Formato de los archivos

`progfte.ic` presenta una línea por instrucción con el renglón del programa fuente que la originó:

```text
Reng.   No.  Instruccion
   72   118  t5 = a + b
   72   119  t6 = t5 * 2
```

`progfte.cuad` contiene primero la tabla de direcciones y después la tabla de cuádruplos:

```text
Direccion  Tipo
--------------------
a          nombre
10         constante
t1         temporal
L1         etiqueta

No.  Op      Arg1  Arg2  Resultado  Renglon
11   +       a     b     t1         18
12   =       t1    -     resultado  18
37   if==    a     b     L1         34
```

## 8. Correspondencia con la rúbrica

| # | Aspecto solicitado | Estado | Evidencia |
|---|---|---|---|
| 1 | Asignación `x = y op z` | Implementado | `t2 = b * t1`, `t5 = t2 + t4` |
| 2 | Asignación unaria `x = op y` | Implementado | `t1 = -c` |
| 3 | Copia `x = y` | Implementado | `a = t5`, `a = 10` |
| 4 | Salto incondicional `goto L` | Implementado | `goto L4` al final del ciclo |
| 5 | `if x goto L` e `ifFalse x goto L` | Implementado | `if activo goto L6`; `ifFalse esValido goto L20` |
| 6 | `if x relop y goto L` | Implementado | `if a > b goto L1`, `if a == 5 goto L8` |
| 7 | Llamadas y retornos | Parcial: llamadas implementadas; retornos no aplicables | `param resultado` + `call impdig, 1`; PF2025 no define procedimientos de usuario |
| 8 | Copia indexada `x = y[i]`, `x[i] = y` | No aplicable | PF2025 no tiene arreglos ni indexación |
| 9 | Direcciones y apuntadores `&`, `*` | No aplicable | PF2025 no tiene apuntadores; `leerdig`/`leercad` reciben el nombre de la variable |
| — | Expresión aritmética en TAC y cuádruplos | Implementado | Sección 4 y archivos `.ic`/`.cuad` |
| — | Salto condicional | Implementado | Secciones 5 y 6 |
| — | Ciclo `while` | Implementado | `mientras` en la sección 5 |
| — | Ciclo `for` | No aplicable | PF2025 no incluye `for`; el ciclo disponible es `mientras` |

Se eligió **cuádruplos** como representación de la rúbrica. Un triplo equivalente se obtiene al omitir la columna `Resultado` y referenciar cada resultado por el número de la instrucción que lo produjo; los cuádruplos se conservaron porque muestran explícitamente la dirección destino y facilitan la lectura de los saltos.

## 9. Ejecución y verificación

```bash
python3 src/analizador_lexico.py
```

El comando anterior sigue procesando `entrada/progfte.txt` y escribe en `salida/`. Para el ejemplo adicional:

```bash
python3 src/analizador_lexico.py --entrada ejemplos/codigo_intermedio.txt --salida salida
```

El nombre base del archivo de entrada determina los nombres de salida; por eso el ejemplo genera `codigo_intermedio.ic` y `codigo_intermedio.cuad` sin sobrescribir los de `progfte`.

Comprobaciones realizadas:

- El analizador conserva su comportamiento anterior: 292 tokens, 64 símbolos, 6 variables y 0 errores con la entrada vigente.
- El generador consume el AST y no vuelve a analizar el texto fuente.
- La tabla de direcciones contiene las cuatro categorías: nombre, constante, temporal y etiqueta.
- El ejemplo de la rúbrica produce exactamente dos negaciones unarias, dos multiplicaciones, una suma y una copia final.
- El condicional con `sino`, el `si` anidado y el ciclo `mientras` generan etiquetas y saltos balanceados.
- Los nodos marcados como error por la fase semántica se neutralizan y no interrumpen la generación; los diagnósticos siguen apareciendo en `.sem` y `.tok`.

## 10. Decisiones y limitaciones

- **Cuádruplos, no triples.** Se documenta la equivalencia, pero se entrega una sola representación para evitar duplicar la tabla.
- **Sin optimización.** No se hace eliminación de subexpresiones comunes, propagación de constantes ni plegado; el código refleja la estructura del AST. La propagación de valores del analizador semántico se conserva en `.sem` y `.ast.json`, no se usa para reescribir el código intermedio.
- **Etiquetas.** Son direcciones auxiliares de control, no valores; se listan aparte en la tabla de direcciones.
- **Constructos ausentes.** Los puntos 8 y 9 de la rúbrica no pueden implementarse sin extender la gramática de PF2025. El punto 7 queda cubierto en su parte de llamadas mediante las funciones integradas de E/S.
- **Entrada inválida.** Si el AST contiene nodos `Error`, el generador emite `0` como dirección neutra y continúa; la causa ya fue reportada por las fases anteriores.

## 11. Conclusión

El generador completa la cadena léxico → sintáctico → semántico → código intermedio. Cubre las formas de instrucción aplicables a PF2025, representa direcciones y cuádruplos de manera explícita y demuestra la traducción de expresiones aritméticas, saltos condicionales y ciclos `mientras`. Los puntos de la rúbrica que dependen de arreglos, apuntadores o procedimientos de usuario se declaran no aplicables porque el lenguaje fuente no los define.
