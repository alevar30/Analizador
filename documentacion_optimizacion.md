# Investigación Teórica e Implementación: Optimización de Código PF2025
**Asignatura:** Lenguajes y Autómatas II | **Unidad IV:** Optimización de Código  
**Lenguaje Fuente:** PF2025 | **Representación:** Código de Tres Direcciones (TAC) y Cuádruplos  
**Integrantes:** Hannia Elena Concepción Cárdenas Magaña (23290773), Jesús Alejandro Vargas Chávez (23290528)  
**Profesor:** Marco Antonio Guzmán S. | **Institución:** TecNM — Instituto Tecnológico de Ciudad Guzmán  
**Fecha:** Noviembre de 2026

---

## 1. Introducción a la Fase de Optimización

En la arquitectura clásica de un compilador, la **optimización de código** se sitúa inmediatamente después de la generación de código intermedio y antes de la síntesis del código objeto dependiente de la máquina.

```mermaid
flowchart LR
    A["Código Fuente<br/>(PF2025)"] --> B["Análisis Léxico<br/>y Sintáctico"]
    B --> C["Análisis Semántico<br/>y AST Anotado"]
    C --> D["Generador de Código<br/>Intermedio (TAC)"]
    D --> E["Optimizador<br/>de Código"]
    E --> F["Código Intermedio<br/>Optimizado"]
    F --> G["Generador de Código<br/>Objeto / Máquina"]
    style E fill:#dcebf0,stroke:#16717a,stroke-width:2px;
    style F fill:#e8f4f8,stroke:#143953,stroke-width:2px;
```

El propósito fundamental de esta fase es transformar una secuencia de instrucciones intermedias en otra semánticamente equivalente que:
1. **Ejecute más rápido** (reducción de ciclos de reloj de CPU y bifurcaciones).
2. **Ocupe menos memoria** (menor tamaño del binario y menor consumo de pila/heap).
3. **Aproveche eficientemente los registros y la jerarquía de memoria** (localidad de caché y reducción de accesos a RAM).

La regla de oro de cualquier optimizador es la **preservación semántica**: bajo ninguna circunstancia una transformación optimizadora debe alterar el resultado final observable del programa ni inducir fallos en tiempo de ejecución (como una división por cero anticipada o desbordamientos) que no estuvieran presentes en el código fuente original.

---

## 2. Tema 3.1: Tipos de Optimización

Las optimizaciones se clasifican convencionalmente según el **alcance** (scope) del código sobre el cual operan:

| Tipo de Optimización | Ámbito de Aplicación | Estructura de Control Utilizada | Complejidad Típica |
|---|---|---|---|
| **Locales** (3.1.1) | Dentro de un único Bloque Básico | Secuencia lineal sin saltos | $O(N)$ a $O(N^2)$ |
| **Ciclos** (3.1.2) | Bucles y lazos naturales | Aristas de retroceso en CFG, dominadores | $O(N \log N)$ |
| **Globales** (3.1.3) | A través de todo el programa o función | Grafo de Flujo de Control (CFG) | $O(N^2)$ a $O(N^3)$ |
| **De mirilla** (3.1.4) | Ventana deslizante contigua ($k$ instrucciones) | Subsecuencias lineales contiguas | $O(N)$ |

---

### 2.1 Tema 3.1.1: Optimizaciones Locales

Las optimizaciones locales son aquellas que se aplican exclusivamente en el interior de un **Bloque Básico (Basic Block)**.

#### 2.1.1 Definición y Partición en Bloques Básicos
Un bloque básico es una secuencia lineal de instrucciones de código intermedio que satisface dos propiedades formales:
1. **Punto único de entrada:** La ejecución únicamente puede ingresar al bloque a través de su primera instrucción. No existen instrucciones intermedias a las que apunte un salto.
2. **Punto único de salida:** La ejecución únicamente puede abandonar el bloque a través de su última instrucción (sea un salto condicional, incondicional o la caída natural al siguiente bloque).

**Algoritmo de identificación de líderes:**
Para dividir una lista de cuádruplos en bloques básicos se determinan las instrucciones *líderes* siguiendo tres reglas:
1. La primera instrucción del código intermedio es un líder.
2. Cualquier instrucción que sea el objetivo de un salto condicional o incondicional (típicamente una pseudoinstrucción `label`) es un líder.
3. Cualquier instrucción que siga inmediatamente a una instrucción de salto condicional o incondicional es un líder.

Cada bloque básico comienza en un líder y abarca todas las instrucciones hasta inmediatamente antes del siguiente líder o el final del programa.

```mermaid
flowchart TD
    subgraph BB["Bloque Básico B1"]
        I1["Líder: t1 = -c"] --> I2["t2 = b * t1"]
        I2 --> I3["t5 = t2 + t2"]
        I3 --> I4["Salida: a = t5"]
    end
    style BB fill:#f4f7f9,stroke:#143953,stroke-width:1.5px;
```

#### 2.1.2 Representación mediante DAG (Directed Acyclic Graph)
Dentro de un bloque básico, la estructura de datos más potente para realizar optimizaciones locales es el **Grafo Acíclico Dirigido (DAG)**:
- Los nodos hoja representan los valores iniciales de las variables y constantes.
- Los nodos interiores representan operadores (`+`, `-`, `*`, `/`, etc.).
- Cada nodo almacena una lista de identificadores (variables o temporales) que actualmente contienen ese valor calculado.

El DAG permite identificar automáticamente subexpresiones comunes: antes de crear un nuevo nodo para una operación $op(A, B)$, el compilador verifica si ya existe un nodo con ese mismo operador y los mismos operandos.

#### 2.1.3 Técnicas Clave de Optimización Local

1. **Plegado de Constantes (Constant Folding):**  
   Consiste en evaluar operaciones en tiempo de compilación cuando todos los operandos son literales conocidos.
   $$\text{TAC original: } t_5 = 8 + 2 \quad \Longrightarrow \quad \text{Optimizado: } t_5 = 10$$
   Si una operación contiene un divisor constante igual a cero ($x / 0$), el optimizador debe abstenerse de plegar la expresión para no ocultar ni cambiar el momento de la excepción semántica.

2. **Propagación de Constantes Local:**  
   Si una variable o temporal $x$ recibe una asignación constante $x = c$, y en instrucciones posteriores dentro del mismo bloque básico se utiliza $x$ sin que haya sido reasignada, el uso de $x$ se reemplaza directamente por $c$.
   ```text
   a = 10                  a = 10
   b = 2        ===>       b = 2
   t1 = a + b              t1 = 10 + 2  ==>  t1 = 12
   ```

3. **Propagación de Copias (Copy Propagation):**  
   Tras una asignación de copia de la forma $x = y$, las referencias posteriores a $x$ se sustituyen por $y$, siempre que ni $x$ ni $y$ hayan sido modificados en el intervalo. Esto permite que muchas variables intermedias queden sin uso posterior.

4. **Eliminación de Subexpresiones Comunes Locales (Local CSE):**  
   Si una expresión $E = y \text{ op } z$ se computa dos o más veces en el mismo bloque básico, y los valores de $y$ y $z$ no han cambiado entre ambos cálculos, el segundo cómputo se elimina y se reutiliza el temporal que guardó el primer resultado.
   ```text
   t1 = -c                 t1 = -c
   t2 = b * t1             t2 = b * t1
   t3 = -c      ===>       t3 = t1        (o reutiliza t1 directamente)
   t4 = b * t3             t4 = t2        (reutiliza t2)
   t5 = t2 + t4            t5 = t2 + t2
   ```

5. **Simplificaciones Algebraicas y Reducción de Fuerza:**  
   Aprovechan identidades matemáticas fundamentales para simplificar o abaratar instrucciones:
   - Identidades aditivas: $x + 0 \rightarrow x$, $0 + x \rightarrow x$, $x - 0 \rightarrow x$.
   - Identidades multiplicativas: $x \times 1 \rightarrow x$, $1 \times x \rightarrow x$, $x / 1 \rightarrow x$.
   - Anulación: $x \times 0 \rightarrow 0$, $0 \times x \rightarrow 0$.
   - Reducción de fuerza (sustituir una operación costosa por una más rápida): $x \times 2 \rightarrow x + x$.

6. **Eliminación de Código Muerto Local (Dead Code Elimination):**  
   Si una instrucción calcula un valor en un temporal generado $t_k$, pero $t_k$ jamás es leído en instrucciones subsecuentes y la instrucción no produce efectos colaterales (I/O o llamadas a funciones), la instrucción completa es eliminada.

---

### 2.2 Tema 3.1.2: Optimizaciones de Ciclos

Los ciclos o bucles son las estructuras más críticas en el rendimiento de cualquier programa. El postulado empírico de Donald Knuth (conocido como la **Regla 90/10**) demuestra que *el 90% del tiempo de ejecución de un programa se consume en apenas el 10% del código*, correspondiente a los ciclos más anidados.

#### 2.2.1 Detección Formal de Lazos Naturales
Para optimizar un ciclo sin depender de la sintaxis del lenguaje fuente, el compilador analiza el Grafo de Flujo de Control (CFG):
- **Dominancia:** Se dice que un nodo $D$ domina a un nodo $N$ ($D \text{ dom } N$) si cada camino en el CFG desde el nodo de entrada hasta $N$ pasa obligatoriamente por $D$. Cada nodo se domina a sí mismo.
- **Aristas de retroceso (Back-edges):** Una arista $A \rightarrow B$ es un enlace de retroceso si el nodo destino $B$ domina al nodo origen $A$ ($B \text{ dom } A$).
- **Lazo Natural (Natural Loop):** Dado un back-edge $A \rightarrow B$, el lazo natural correspondiente tiene a $B$ como su **cabecera (loop header)** y está constituido por $B$ y todos los nodos que pueden alcanzar a $A$ sin pasar por $B$.

```mermaid
flowchart TD
    Entry["Entrada"] --> B_Pre["Pre-cabecera (Pre-header)"]
    B_Pre --> B_Head["Cabecera del Ciclo: L4 (B4)"]
    B_Head -->|Condición verdadera| B_Body["Cuerpo del Ciclo (B5)"]
    B_Body -->|Back-edge: goto L4| B_Head
    B_Head -->|Condición falsa| B_Exit["Salida del Ciclo: L9 (B6)"]
    style B_Head fill:#fcedea,stroke:#c0392b,stroke-width:2px;
    style B_Body fill:#fef9e7,stroke:#f39c12,stroke-width:1.5px;
```

#### 2.2.2 Técnicas de Optimización de Ciclos

1. **Movimiento de Código Invariante de Ciclo (Code Motion / Hoisting):**  
   Una instrucción dentro de un ciclo es *invariante* si calcula una expresión cuyos operandos o bien son constantes literales, o bien sus definiciones residen estrictamente fuera del ciclo y no son reasignados en ninguna iteración.  
   **Transformación:** El compilador extrae la instrucción fuera del ciclo y la coloca en un bloque denominado **pre-cabecera (pre-header)**, ejecutándose exactamente una sola vez antes de entrar al bucle en lugar de repetirse en cada iteración.

2. **Variables de Inducción y Reducción de Fuerza:**  
   Una variable $i$ es una *variable de inducción básica* si su valor cambia en cada iteración únicamente mediante una adición o sustracción de una cantidad constante ($i = i + c$).  
   Si otra variable $j$ depende linealmente de $i$ ($j = i \times k$), $j$ es una *variable de inducción derivada*.  
   **Transformación:** En lugar de multiplicar $i \times k$ en cada iteración, se inicializa $j$ en el pre-header y dentro del ciclo se incrementa mediante suma acumulada: $j = j + (c \times k)$. Esto sustituye multiplicaciones repetitivas por sumas rápidas.

3. **Eliminación de Variables de Inducción Redundantes:**  
   Si dos variables de inducción marchan sincronizadas en el bucle, una de ellas puede eliminarse por completo, reescribiendo la condición de paro del bucle en términos de la variable superviviente.

4. **Desenrollado de Ciclos (Loop Unrolling):**  
   Consiste en duplicar el cuerpo del ciclo un número determinado de veces (factor de desenrollado $U$), ajustando el paso del contador.  
   - **Ventaja:** Reduce drásticamente la sobrecarga de saltos condicionales y comparaciones de fin de ciclo, e incrementa las oportunidades de paralelismo a nivel de instrucción (ILP).  
   - **Desventaja:** Incrementa el tamaño del código generado (trade-off tiempo vs espacio).

5. **Fusión y Fisión de Ciclos:**  
   - *Fusión (Loop Fusion):* Si dos ciclos consecutivos iteran sobre el mismo rango y no tienen dependencias cruzadas de datos, se combinan en un solo ciclo, mejorando la localidad temporal de los datos en memoria caché.  
   - *Fisión (Loop Fission):* Divide un ciclo complejo con múltiples operaciones independientes en dos ciclos más pequeños para reducir la presión sobre los registros del procesador.

---

### 2.3 Tema 3.1.3: Optimizaciones Globales

Las optimizaciones globales operan a escala de toda una subrutina o programa, analizando el flujo de datos a lo largo de las múltiples ramas y confluencias del **Grafo de Flujo de Control (CFG)**.

#### 2.3.1 El Marco Matemático del Análisis de Flujo de Datos
Un marco de flujo de datos (*Data Flow Framework*) modela cómo la información de ejecución se propaga entre bloques básicos. Se define formalmente mediante una 4-tupla $(D, V, \wedge, F)$:
- **Dirección ($D$):** Hacia adelante (*Forward*) o hacia atrás (*Backward*).
- **Semirretículo ($V, \wedge$):** Conjunto de valores de datos con un operador de confluencia (*meet* o *join*):
  - $\cap$ (Intersección): La propiedad debe ser cierta a lo largo de **todos** los caminos que convergen (análisis pesimista o "must").
  - $\cup$ (Unión): La propiedad debe ser cierta en **al menos un** camino (análisis optimista o "may").
- **Funciones de transferencia ($F$):** Relacionan la entrada y salida de cada bloque $B$:
  $$\text{OUT}[B] = \text{GEN}[B] \cup (\text{IN}[B] - \text{KILL}[B])$$
  Donde:
  - $\text{GEN}[B]$: Información generada dentro del bloque $B$.
  - $\text{KILL}[B]$: Información invalidada o destruida por las instrucciones de $B$.

#### 2.3.2 Los Cuatro Análisis de Flujo de Datos Clásicos

| Análisis | Dirección | Confluencia | Ecuación de Entrada / Salida | Propósito Práctico |
|---|---|---|---|---|
| **Expresiones Disponibles** (*Available Expressions*) | Hacia adelante (Forward) | $\cap$ (Todos los caminos) | $\text{IN}[B] = \bigcap_{P \in \text{pred}(B)} \text{OUT}[P]$ | Eliminación Global de Subexpresiones Comunes (Global CSE) |
| **Definiciones Alcanzables** (*Reaching Definitions*) | Hacia adelante (Forward) | $\cup$ (Algún camino) | $\text{IN}[B] = \bigcup_{P \in \text{pred}(B)} \text{OUT}[P]$ | Propagación global de constantes y análisis de punteros |
| **Variables Vivas** (*Live Variables*) | Hacia atrás (Backward) | $\cup$ (Algún camino) | $\text{OUT}[B] = \bigcup_{S \in \text{succ}(B)} \text{IN}[S]$ | Asignación de registros y eliminación global de código muerto |
| **Expresiones Muy Ocupadas** (*Very Busy Expressions*) | Hacia atrás (Backward) | $\cap$ (Todos los caminos) | $\text{OUT}[B] = \bigcap_{S \in \text{succ}(B)} \text{IN}[S]$ | Izamiento de código (*Code Hoisting*) para reducir tamaño |

#### 2.3.3 Eliminación Global de Bloques Inalcanzables (Unreachable Block Elimination)
Mediante un recorrido en profundidad (DFS) o anchura (BFS) a partir del bloque de entrada (`Entry`), el compilador marca todos los nodos alcanzables. Cualquier bloque que no tenga caminos ejecutables desde `Entry` (por ejemplo, código colocado tras un `goto` incondicional que no posee etiqueta de destino) es código muerto inalcanzable y se extirpa completamente del programa.

#### 2.3.4 Forma de Asignación Única Estática (SSA - Static Single Assignment)
En compiladores industriales modernos (GCC, LLVM), el código intermedio se convierte a forma **SSA**, donde cada variable es asignada exactamente una única vez. En los puntos de unión del CFG donde convergen distintas definiciones de una variable, se insertan funciones especiales $\phi$ (*phi-nodes*):
$$x_3 = \phi(x_1, x_2)$$
La forma SSA simplifica el cálculo de cadenas Def-Uso (Def-Use chains) y permite que algoritmos de propagación de constantes y eliminación de código muerto operen en tiempo lineal $O(N)$.

---

### 2.4 Tema 3.1.4: Optimizaciones de Mirilla (Peephole Optimization)

La optimización de mirilla (*peephole optimization*) es una técnica que opera inspeccionando una pequeña secuencia contigua de instrucciones (llamada **ventana deslizante** o "mirilla", típicamente de 2 a 4 instrucciones). Cuando el compilador identifica un patrón ineficiente conocido, lo sustituye por una versión más corta y rápida.

```mermaid
flowchart LR
    subgraph Stream["Secuencia de Código Intermedio"]
        direction LR
        I1["Instrucción i-1"] --> P1["if a > b goto L1"]
        P1 --> P2["goto L2"]
        P2 --> P3["L1:"]
        P3 --> I4["Instrucción i+3"]
    end
    subgraph Mirilla["Ventana Deslizante (k=3)"]
        direction TB
        W1["if a > b goto L1"]
        W2["goto L2"]
        W3["L1:"]
    end
    style Mirilla fill:#e8f8f5,stroke:#27ae60,stroke-width:2px;
```

#### Patrones Canónicos de Mirilla

1. **Reversión de Salto sobre Salto (Branch Reversal):**  
   Ocurre comúnmente al traducir estructuras condicionales `si ... entonces`.
   ```text
   -- Patrón Ineficiente --             -- Patrón Optimizado --
   if a == b goto L1                    if a != b goto L2
   goto L2                 ===>         (se elimina goto L2)
   L1:                                  (se elimina L1 si no tiene otros usos)
   ```
   Esta transformación invierte el operador relacional ($== \leftrightarrow !=$, $> \leftrightarrow <=$, $< \leftrightarrow >=$) y redirige el salto directamente a `L2`, eliminando un salto incondicional y una etiqueta intermedia.

2. **Eliminación de Saltos a la Siguiente Instrucción:**  
   Si una instrucción `goto L` tiene como sucesora inmediata la etiqueta `L:`, el salto es superfluo y se elimina.
   ```text
   goto L1    ===>    (eliminado)
   L1:                L1:
   ```

3. **Encadenamiento de Saltos (Jump Threading):**  
   Si una instrucción salta a una etiqueta `L1`, y en `L1` la primera instrucción ejecutable es `goto L2`, la instrucción de salto se actualiza para dirigirse directamente a `L2`.
   ```text
   goto L1                goto L2
   ...         ===>       ...
   L1: goto L2            L1: goto L2
   ```

4. **Eliminación de Copias Neutras y Redundantes:**  
   - Auto-asignaciones redundantes: $x = x$ se elimina.
   - Copias contiguas inversas:
     ```text
     x = y        ===>        x = y
     y = x                    (segunda instrucción eliminada)
     ```

5. **Eliminación de Etiquetas Muertas:**  
   Cualquier pseudoinstrucción `label L` que no sea referenciada por ningún salto del programa es código muerto y se retira.

---

## 3. Tema 3.2: Costos y Análisis de Recursos

Optimizar código no es una tarea gratuita: requiere evaluar minuciosamente el impacto de cada transformación sobre los recursos físicos del computador y el tiempo de compilación.

### 3.1 Tema 3.2.1: Costo de Ejecución (Memoria, Registros, Pilas)

```mermaid
flowchart TD
    subgraph Hardware["Jerarquía de Almacenamiento"]
        direction TB
        R["Registros CPU (~1 ciclo, escasos: 8-32)"]
        L1["Memoria Caché L1/L2/L3 (~4-40 ciclos)"]
        M["Memoria Principal / RAM (~100-200 ciclos)"]
        R --> L1 --> M
    end
    style R fill:#d4efdf,stroke:#27ae60,stroke-width:2px;
    style L1 fill:#fcf3cf,stroke:#f39c12,stroke-width:1.5px;
    style M fill:#fadbd8,stroke:#e74c3c,stroke-width:1.5px;
```

#### 1. Memoria
El costo de memoria abarca tanto el espacio ocupado por el programa como la latencia de acceso a los datos:
- **Sección de Código (`.text`):** El tamaño físico de las instrucciones. Un código más voluminoso puede desbordar la memoria caché de instrucciones (*Instruction Cache* o I-Cache), generando *cache misses* que congelan el procesador durante cientos de ciclos mientras se transfieren líneas desde la RAM.
- **Secciones de Datos (`.data`, `.rodata`, `.bss`):** Datos estáticos y literales de cadena. En PF2025, literales duplicados como `"Ingrese el primer numero"` pueden consolidarse en una sola dirección de memoria de solo lectura.
- **Memoria Dinámica (Heap):** Gestión de punteros y estructuras dinámicas (no presentes en PF2025, pero centrales en lenguajes de propósito general).
- **Localidad de Referencia:**
  - *Localidad temporal:* Si se accede a una dirección, es muy probable que se vuelva a acceder pronto (mantener en registros/caché).
  - *Localidad espacial:* Si se accede a una dirección, es muy probable que se acceda a direcciones contiguas (cargar líneas completas de caché de 64 bytes).

#### 2. Registros
Los registros son el recurso de almacenamiento más rápido (~1 ciclo de reloj), pero también el más escaso de la arquitectura (por ejemplo, x86-64 posee 16 registros de propósito general, ARM64 cuenta con 31).
- **Asignación de Registros (Register Allocation):** El problema de mapear una cantidad ilimitada de temporales ($t_1, t_2, \dots, t_n$) a un número fijo $K$ de registros físicos es un problema **NP-completo**, formalizado mediante **Coloración de Grafos de Interferencia** (Algoritmo de Chaitin-Briggs):
  - Dos variables interfieren si están *vivas simultáneamente* en algún punto del programa.
  - Se construye el grafo de interferencia (nodos = variables, aristas = interferencia).
  - El objetivo es colorear el grafo con $K$ colores (registros).
- **Derrame de Registros (Register Spilling):** Si el grafo no es $K$-coloreable, algunas variables deben ser *derramadas* a la memoria (pila). Esto implica insertar costosas instrucciones de almacenamiento (`MOV [RSP+offset], RAX`) y carga (`MOV RAX, [RSP+offset]`), degradando el rendimiento.
- **Presión de Registros (Register Pressure):** Número de variables activas en un punto dado. Optimizaciones agresivas como el desenrollado de ciclos o el inlining pueden incrementar la presión de registros, forzando derrames perjudiciales.

#### 3. Pilas (Stack)
La pila de ejecución almacena los **marcos de activación (Stack Frames)** de las llamadas a subrutinas:
- **Estructura del Marco:** Dirección de retorno, registros salvados, parámetros de la función, variables locales y espacio para temporales derramados.
- **Costo Operacional:**
  - Ajuste del puntero de pila (`SP` / `ESP` / `RSP`) en el prólogo y epílogo de la llamada.
  - Operaciones `push` y `pop`.
  - Violación de alineación de pila (arquitecturas como x86-64 y ARM64 exigen marcos alineados a 16 bytes para operaciones vectoriales SSE/AVX).
- **Optimización de Ranuras en Pila:** Mediante el análisis de variables vivas, dos variables locales o temporales cuyos periodos de vida sean completamente disjuntos pueden compartir la **misma posición de memoria** dentro del marco de activación, minimizando el consumo total de memoria de la pila.

---

### 3.2 Tema 3.2.2: Criterios para Mejorar el Código

Para decidir qué optimizaciones aplicar y en qué grado, los compiladores evalúan cinco criterios fundamentales:

1. **Preservación Semántica (Corrección Absoluta):**  
   Cualquier optimización que altere el valor de las salidas, suprima un efecto colateral necesario o genere excepciones espurias debe ser descartada inmediatamente. Por ejemplo:
   - Reordenar operaciones de punto flotante asociativas $(a + b) + c \rightarrow a + (b + c)$ puede alterar la precisión por redondeo.
   - Anticipar $x / y$ antes de verificar $y \neq 0$ causará una excepción de división por cero ilegal.

2. **Compromiso Velocidad vs. Tamaño (Trade-off Tiempo / Espacio):**  
   - Algunas optimizaciones reducen tanto el tiempo como el espacio (CSE, plegado de constantes, eliminación de código muerto). Son siempre deseables.
   - Otras optimizaciones intercambian espacio por velocidad (desenrollado de ciclos, inlining de funciones). En sistemas con memorias caché reducidas o sistemas embebidos, un incremento en tamaño de código degrada el rendimiento global al saturar la I-Cache.

3. **Tiempo de Compilación vs. Beneficio en Ejecución:**  
   La optimización consume recursos del compilador. Un algoritmo cuadrático o cúbico sobre funciones de miles de líneas puede demorar minutos o agotar la memoria del compilador.
   - **Compiladores JIT (Just-In-Time):** Requieren optimizaciones ultrarrápidas ($O(N)$) porque la compilación ocurre en tiempo de ejecución.
   - **Compiladores AOT (Ahead-Of-Time):** Pueden emplear algoritmos más sofisticados organizados en **niveles de optimización**:
     - `-O0`: Sin optimizaciones; rápida compilación para depuración interactiva.
     - `-O1`: Optimizaciones básicas de bajo costo computacional.
     - `-O2`: Estándar industrial; optimizaciones completas sin incremento significativo del tamaño del código.
     - `-O3`: Optimizaciones agresivas (vectorización automática, desenrollado de ciclos, inlining agresivo).
     - `-Os` / `-Oz`: Optimizaciones orientadas a minimizar estrictamente el tamaño del binario.

4. **Portabilidad y Mantenibilidad:**  
   Es preferible aplicar la mayor cantidad de optimizaciones sobre la representación intermedia (TAC / cuádruplos / SSA), asegurando que las mejoras beneficien a cualquier arquitectura destino (x86, ARM, RISC-V, WebAssembly) sin reescribir la lógica del optimizador.

5. **Eficiencia Energética (Green Computing):**  
   En dispositivos móviles, IoT y centros de datos a gran escala, reducir la cantidad de instrucciones ejecutadas y los accesos a la memoria principal disminuye de manera directa el consumo de batería y la disipación térmica de los procesadores.

---

### 3.3 Tema 3.2.3: Herramientas para el Análisis del Flujo de Datos

El análisis de flujo de datos requiere de infraestructura matemática, algoritmos de representación intermedia y utilidades de software especializadas:

#### 1. Representaciones Intermedias y Grafos
- **Grafo de Flujo de Control (CFG):** Modela todas las trayectorias de control posibles.
- **Árbol de Dominadores (Dominator Tree):** Estructura jerárquica indispensable para ubicar bucles naturales y fronteras de dominancia.
- **Forma SSA (Static Single Assignment):** Infraestructura moderna que desacopla la ubicación de almacenamiento del valor computable.

#### 2. Infraestructuras de Compilación Industrial
- **LLVM:**
  - `opt`: Herramienta modular de línea de comandos para invocar y encadenar pases de análisis y optimización.
  - *Pass Manager:* Orquesta las dependencias entre análisis (como análisis de alias, información de lazos) y transformaciones (como `mem2reg`, `licm`, `gvn`).
  - *LLVM IR:* Código intermedio tipado, basado en SSA y cuádruplos de tres direcciones.
- **GCC:**
  - Infraestructura basada en **GIMPLE** (código de tres direcciones simplificado) y pases sobre **Tree-SSA**, antes de descender al nivel dependiente de la máquina en **RTL** (*Register Transfer Language*).

#### 3. Herramientas de Perfilado Dinámico y Análisis Estático
- **Linux `perf`:** Emplea contadores de rendimiento en hardware (PMU) para medir eventos críticos de CPU: ciclos por instrucción (IPC), fallos de predicción de saltos (*branch mispredictions*) y fallos de caché L1/L2/LLC.
- **Valgrind (`Cachegrind` y `Callgrind`):** Simula en detalle la jerarquía de memoria caché del procesador y genera grafos de llamadas para ubicar cuellos de botella exactos en tiempo de ejecución.
- **GNU `gprof`:** Genera perfiles de tiempo de ejecución mediante muestreo de funciones.
- **Analizadores Estáticos (Clang Static Analyzer, SonarQube, Cppcheck):** Emplean técnicas de flujo de datos y ejecución simbólica para detectar variables no inicializadas, fugas de memoria y desbordamientos sin necesidad de ejecutar el programa.

---

## 4. Implementación del Optimizador en el Compilador PF2025

Para el compilador del lenguaje **PF2025**, se diseñó e implementó la clase `OptimizadorCodigoIntermedio` dentro de `src/analizador_lexico.py`. El optimizador opera directamente sobre la lista de cuádruplos y la tabla de direcciones generada por `GeneradorCodigoIntermedio`.

### 4.1 Arquitectura del Módulo

```mermaid
flowchart TD
    In["Cuádruplos Originales (TAC)"] --> P1["1. Pasada de Mirilla Inicial<br/>(Reversión de saltos, saltos redundantes)"]
    P1 --> P2["2. Partición en Bloques Básicos<br/>y Construcción del CFG"]
    P2 --> P3["3. Eliminación Global de<br/>Bloques Inalcanzables"]
    P3 --> P4["4. Detección de Ciclos<br/>e Invariantes de Lazo"]
    P4 --> P5["5. Optimizaciones Locales por Bloque<br/>(Plegado, Propagación, CSE, DCE)"]
    P5 --> P6["6. Pasada de Mirilla Final y<br/>Eliminación de Temporales Muertos"]
    P6 --> P7["7. Renumeración y Reconstrucción<br/>de Tablas de Direcciones"]
    P7 --> Out1["progfte.opt.ic (TAC Optimizado)"]
    P7 --> Out2["progfte.opt.cuad (Cuádruplos Optimizados)"]
    P7 --> Out3["progfte.opt (Reporte Estadístico)"]
    style In fill:#f4f7f9,stroke:#143953;
    style P5 fill:#dcebf0,stroke:#16717a,stroke-width:2px;
    style P6 fill:#e8f4f8,stroke:#143953,stroke-width:2px;
    style Out3 fill:#d4efdf,stroke:#27ae60,stroke-width:2px;
```

### 4.2 Fases y Mecanismos Implementados

1. **Optimización de Mirilla (`optimizar_mirilla`):**
   - **Reversión de saltos condicionales sobre incondicionales:** Detecta la secuencia generada por las condiciones `si`:
     $$\text{if relop } a, b \text{ goto } L_1; \quad \text{goto } L_2; \quad L_1:$$
     Se transforma a:
     $$\text{if inverso(relop) } a, b \text{ goto } L_2$$
     Eliminando el `goto L2` y la etiqueta intermedia $L_1$ cuando no tiene otras referencias.
   - **Eliminación de saltos contiguos:** Descarta `goto L` si la siguiente instrucción es `label L`.
   - **Jump threading:** Redirige saltos a etiquetas cuyo único contenido es otro salto.
   - **Eliminación de etiquetas muertas:** Remueve etiquetas huérfanas que ningún salto referencia.

2. **Partición en Bloques Básicos y CFG (`particionar_bloques_basicos`):**
   - Identifica líderes (inicio, etiquetas de destino, instrucciones post-salto).
   - Ensambla bloques $B_1, B_2, \dots, B_n$.
   - Conecta aristas de flujo (predecesores y sucesores) para análisis de control.

3. **Análisis Global de Alcanzabilidad (`eliminar_bloques_inalcanzables`):**
   - Realiza un recorrido de grafos desde $B_1$; si algún bloque es inalcanzable, se elimina de la emisión final.

4. **Detección de Ciclos e Invariantes (`analizar_ciclos`):**
   - Detecta aristas de retroceso hacia etiquetas de ciclos `mientras`.
   - Analiza el cuerpo del bucle para identificar asignaciones con operandos invariantes.

5. **Optimizaciones Locales por Bloque Básico (`optimizar_bloque_local`):**
   - **Plegado de constantes:** Evalúa `+`, `-`, `*`, `/`, `uminus` sobre literales enteros estáticos (respetando divisores no nulos).
   - **Propagación de constantes y copias:** Sustituye variables y temporales cuyos valores son unívocamente conocidos en el bloque.
   - **Eliminación de subexpresiones comunes (CSE):** Utiliza un diccionario de expresiones activas normalizado conmutativamente para `+` y `*`.
   - **Simplificaciones algebraicas:** Aplica identidades $x+0=x$, $x-0=x$, $x \times 1=x$, $x \times 0=0$, $x / 1=x$ y reducción de fuerza $x \times 2 = x + x$.

6. **Eliminación de Temporales Muertos (`eliminar_temporales_muertos`):**
   - Realiza un análisis de uso retrospectivo: todo temporal intermedio $t_k$ asignado pero jamás referenciado en instrucciones subsiguientes se elimina de forma limpia.

---

## 5. Resultados Experimentales y Validación

### 5.1 Caso 1: Programa Principal (`entrada/progfte.txt`)
El archivo de referencia del curso contiene 74 líneas de código fuente en PF2025, cubriendo lecturas de E/S, operaciones aritméticas, asignaciones booleanas y múltiples condicionales relacionales (`==`, `!=`, `>`, `<`, `>=`, `<=`, `y`, `o`, `no`).

**Comparativa Métricas de Salida:**
| Métrica | Original (`progfte.ic`) | Optimizado (`progfte.opt.ic`) | Reducción / Mejora |
|---|---|---|---|
| **Instrucciones Totales** | 121 | 96 | **-20.7%** |
| **Instrucciones Ejecutables** | 97 | 84 | **-13.4%** |
| **Etiquetas de Salto** | 24 | 12 | **-50.0%** |
| **Bloques Básicos** | 49 | 25 | **-49.0%** |
| **Plegado de Constantes** | Expresión $8 + 2$ evaluada estáticamente a $10$ |
| **Bifurcaciones Invertidas** | 12 patrones de salto sobre salto simplificados a un solo salto condicional |

**Evidencia de Transformación (Extracto):**
```text
-- ANTES (Original) --                   -- DESPUÉS (Optimizado) --
if a == b goto L1                        if a != b goto L2
goto L2                                  param "Los numeros son iguales"
L1:                                      call impcad, 1
param "Los numeros son iguales"          goto L3
call impcad, 1                           L2:
goto L3                                  param "Los numeros son diferentes"
L2:                                      call impcad, 1
param "Los numeros son diferentes"       L3:
call impcad, 1
L3:
```
*Se eliminó la etiqueta redundante `L1` y la instrucción incondicional `goto L2`, reduciendo la latencia de bifurcación de la CPU.*

---

### 5.2 Caso 2: Expresiones Complejas y Ciclos (`ejemplos/codigo_intermedio.txt`)
Este ejemplo contiene la expresión de prueba solicitada por la rúbrica:
$$a := b \times -c + b \times -c$$
junto con una estructura condicional `si ... sino` y un ciclo `mientras ... hacer`.

**Comparativa Métricas de Salida:**
| Métrica | Original | Optimizado | Reducción / Mejora |
|---|---|---|---|
| **Instrucciones Totales** | 35 | 24 | **-31.4%** |
| **Instrucciones Ejecutables** | 26 | 20 | **-23.1%** |
| **Etiquetas de Salto** | 9 | 4 | **-55.6%** |
| **Temporales Requeridos** | 8 | 5 | **-37.5%** |

**Evidencia de CSE y DCE:**
```text
-- Código TAC Original (6 instrucciones) --
t1 = -c
t2 = b * t1
t3 = -c
t4 = b * t3
t5 = t2 + t4
a = t5

-- Código TAC Optimizado (4 instrucciones) --
t1 = -c
t2 = b * t1
t5 = t2 + t2       <-- Reutilización de t2 (CSE)
a = t5              <-- Eliminación de temporales muertos t3 y t4 (DCE)
```
*La subexpresión común $b \times -c$ se calcula una única vez en `t2`, ahorrando una negación unaria y una multiplicación completa de CPU.*

---

## 6. Conclusiones

La investigación teórica y la implementación del módulo de optimización para el compilador de **PF2025** demuestran que:
1. Las optimizaciones de código intermedio independientes de la máquina (locales, mirilla y análisis de ciclos) generan un impacto cuantitativo inmediato, logrando **reducciones de entre 20% y 31% en el número total de instrucciones intermedias** y **reduciendo a la mitad la cantidad de etiquetas y saltos condicionales**.
2. La eliminación de subexpresiones comunes (CSE) unida a la eliminación de código muerto (DCE) reduce el uso de temporales de memoria y registros, disminuyendo directamente la presión de registros en compiladores de fases posteriores.
3. El análisis de mirilla es sumamente eficaz para limpiar el código de control generado por plantillas sintácticas estándar (`si-entonces-sino`), eliminando saltos superfluos e invirtiendo condiciones relacionales de manera elegante.
4. El compilador PF2025 queda equipado con una cadena de procesamiento completa, robusta y modular:
   $$\text{Léxico} \longrightarrow \text{Semántico} \longrightarrow \text{TAC / Cuádruplos} \longrightarrow \text{Optimizador (Locales, Ciclos, Mirilla, CFG)} \longrightarrow \text{TAC Optimizado}$$
