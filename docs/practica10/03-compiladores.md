# Práctica 10 · Ejercicio 3. La Teoría de la Computación y los compiladores

[← Volver al índice](../../README.md)

Un compilador traduce un programa escrito en un lenguaje fuente a un programa equivalente en un lenguaje objeto. Lo hace por fases (Aho et al., 2007, §1.2), y casi cada fase es la aplicación directa de un modelo de este curso. Los ejemplos de este documento los calcula [`src/compilador.py`](../../src/compilador.py), que reutiliza el software de las prácticas anteriores (expresiones regulares de la Práctica 4 y gramáticas de la Práctica 5).

## 3.1. Las fases de un compilador

Se sigue una sola instrucción, `total = precio + iva * 2`, por las seis fases. Todas consultan la **tabla de símbolos** (los nombres declarados, con su tipo y su ubicación) y el **manejador de errores**.

| Fase | Entrada → salida | Qué hace | Con el ejemplo |
|---|---|---|---|
| 1. Análisis léxico | Caracteres → componentes léxicos (*tokens*) | Agrupa los caracteres en lexemas, descarta espacios y comentarios y clasifica cada lexema | `id(total)` `=` `id(precio)` `+` `id(iva)` `*` `num(2)` |
| 2. Análisis sintáctico | Componentes léxicos → árbol sintáctico | Comprueba que la secuencia de componentes se pueda derivar con la gramática del lenguaje y construye el árbol | `=`(total, `+`(precio, `*`(iva, 2))): el producto queda debajo de la suma |
| 3. Análisis semántico | Árbol → árbol anotado | Comprueba lo que la gramática no puede expresar: que los nombres estén declarados, que los tipos sean compatibles; inserta conversiones | Si `iva` es flotante, 2 se convierte: `*`(iva, enteroAFlotante(2)) |
| 4. Generación de código intermedio | Árbol anotado → código de tres direcciones | Traduce a una representación sencilla, independiente de la máquina | `t1 = enteroAFlotante(2)`; `t2 = iva * t1`; `t3 = precio + t2`; `total = t3` |
| 5. Optimización | Código intermedio → código intermedio mejor | Transforma el código para que sea más rápido o más corto **sin cambiar lo que calcula** | `t2 = iva * 2.0`; `total = precio + t2` (la conversión se hace al compilar y se elimina una copia) |
| 6. Generación de código | Código intermedio → código objeto | Elige instrucciones de la máquina y asigna registros | `LDF R2, iva`; `MULF R2, R2, #2.0`; `LDF R1, precio`; `ADDF R1, R1, R2`; `STF total, R1` |

Las fases 1 a 3 forman el *análisis* (dependen del lenguaje fuente) y las fases 4 a 6 la *síntesis* (dependen de la máquina objeto).

## 3.2. El modelo teórico de cada fase

| Fase | Modelo que la sustenta | Clase de lenguaje | Qué garantiza la teoría |
|---|---|---|---|
| Análisis léxico | Expresiones regulares y autómatas finitos | Regulares (tipo 3) | Toda expresión regular tiene un AFD equivalente (teorema de Kleene), que se puede minimizar; reconoce en tiempo lineal con memoria constante |
| Análisis sintáctico | Gramáticas independientes del contexto y autómatas de pila | Independientes del contexto (tipo 2) | Gramática y autómata de pila son equivalentes; para las gramáticas LL y LR el autómata es determinista y analiza en tiempo lineal |
| Análisis semántico | Gramáticas con atributos, tabla de símbolos, sistemas de tipos | Propiedades dependientes del contexto | Lo que se comprueba es decidible porque el lenguaje se diseña para que lo sea; las propiedades del *comportamiento* no lo son (teorema de Rice) |
| Código intermedio | Traducción dirigida por la sintaxis (un transductor sobre el árbol) | — | Es una función calculable y total: un recorrido del árbol |
| Optimización | Gráficas de flujo de control, análisis de flujo de datos | — | Límite: ninguna optimización puede ser completa, porque equivalencia, alcanzabilidad y terminación de programas son indecidibles; se usan aproximaciones seguras |
| Generación de código | Gráficas (coloreo para asignar registros), reescritura de árboles | — | Es decidible, pero la versión óptima es NP-completa: se usan heurísticas |
| El compilador completo | Máquina de Turing | Funciones calculables | El compilador debe ser un *decididor*: detenerse con todo programa fuente, correcto o no |

### Análisis léxico: expresiones regulares y autómatas finitos

Los componentes léxicos de un lenguaje de programación (identificadores, números, palabras reservadas, operadores) se describen con **expresiones regulares**. Un generador de analizadores léxicos como Lex aplica el teorema de Kleene tal como se hizo en las Prácticas 3 y 4: expresión regular → AFN-λ (construcción de Thompson) → AFD (subconjuntos) → AFD mínimo (Hopcroft et al., 2007, §3.3; Aho et al., 2007, §3.7). El analizador que resulta es una tabla de transiciones y un ciclo: lee cada carácter una sola vez. Para decidir dónde termina un lexema se usa la regla del lexema más largo: el autómata avanza mientras tenga transición y se queda con el último estado de aceptación por el que pasó.

Un autómata finito no puede contar sin límite, y por eso el analizador léxico no comprueba, por ejemplo, que los paréntesis estén balanceados: ese lenguaje no es regular (es el L₂ del Ejercicio 1).

### Análisis sintáctico: gramáticas y autómatas de pila

La estructura anidada de los programas (expresiones dentro de expresiones, bloques dentro de bloques) se describe con una **gramática independiente del contexto**; la notación BNF de los manuales es eso. El analizador sintáctico es un **autómata de pila**: la pila guarda lo que falta por reconocer (análisis descendente, LL) o lo ya reconocido (análisis ascendente, LR). La equivalencia entre gramáticas y autómatas de pila de la Práctica 7 (Hopcroft et al., 2007, §6.3) es la que garantiza que para toda gramática existe un analizador (los generadores como YACC lo construyen; Hopcroft et al., 2007, §5.3). En la práctica se exige además que el autómata sea **determinista**, para analizar en tiempo lineal; por eso las gramáticas de los lenguajes se escriben sin ambigüedad y, para el análisis descendente, sin recursión por la izquierda. Un árbol de derivación (Hopcroft et al., 2007, §5.2) es el árbol sintáctico que el compilador construye.

### Análisis semántico: lo que la gramática no alcanza

«Toda variable se declara antes de usarse» no es una propiedad independiente del contexto: se parece al lenguaje {wcw}, que no lo es. En vez de usar gramáticas dependientes del contexto, el compilador recorre el árbol con una **tabla de símbolos** y calcula atributos (tipos). Esas comprobaciones son decidibles porque el lenguaje se diseña con reglas sintácticas sobre el texto del programa, que se verifican recorriendo el árbol.

Lo que no se puede comprobar es el **comportamiento**. El teorema de Rice (Rice, 1953; Hopcroft et al., 2007, §9.3.3) dice que toda propiedad no trivial del lenguaje que reconoce una máquina de Turing es indecidible; para programas: ninguna propiedad no trivial de la función que calcula un programa se puede decidir examinando su texto. Por eso un compilador rechaza `x = "a" * 2.5` por una regla de tipos, pero no puede saber en general si un índice se saldrá de un arreglo: lo primero es una propiedad del texto y lo segundo, de la ejecución.

### Optimización y generación de código: indecidibilidad e intratabilidad

Optimizar es sustituir un programa por otro *equivalente* y mejor. La equivalencia de programas es indecidible, así que no existe el optimizador perfecto: si existiera, compilaría todo programa que no se detiene (y no produce salida) al mismo ciclo vacío mínimo, y eso decidiría el problema de la detención. Los compiladores usan **aproximaciones conservadoras**: un análisis de flujo de datos sobre la gráfica de flujo de control que puede decir «no sé» pero nunca afirma algo falso. Si no puede demostrar que una transformación conserva el significado, no la aplica.

En la generación de código el límite es otro. Asignar variables a k registros equivale a colorear una gráfica con k colores, que es NP-completo (Garey y Johnson, 1979): decidible, pero sin algoritmo eficiente conocido, como la mochila del Ejercicio 2. Ahí se usan heurísticas.

## 3.3. Ejemplos concretos

### a) Una expresión regular para los identificadores y su autómata

En C, Java o Python (limitados a ASCII), un identificador empieza con una letra o un guion bajo y sigue con letras, dígitos o guiones bajos:

```text
[A-Za-z_][A-Za-z0-9_]*
```

Con la notación del curso, agrupando los caracteres en tres clases (`l` = cualquier letra, `d` = cualquier dígito):

```text
(l+_)(l+d+_)*
```

El AFD mínimo que la reconoce, obtenido con el software (`de_expresion_a_minimo`, Práctica 4) y abierto en JFLAP, es M = ({inicio, ident, error}, {l, d, _}, δ, inicio, {ident}):

| Estado | `l` (letra) | `d` (dígito) | `_` |
|---|---|---|---|
| →inicio | ident | error | ident |
| \*ident | ident | ident | ident |
| error | error | error | error |

```mermaid
flowchart LR
    inicio(( )) --> s0
    s0(("inicio"))
    s1((("ident")))
    s2(("error"))
    s1 -- "_, d, l" --> s1
    s0 -- "_, l" --> s1
    s0 -- "d" --> s2
    s2 -- "_, d, l" --> s2
```

* `inicio`: todavía no se ha leído nada. Un dígito lleva a `error`, porque un identificador no puede empezar con dígito (así se distingue de un número).
* `ident`: lo leído es un identificador; cualquier letra, dígito o guion bajo lo prolonga.
* `error`: estado sumidero.

El autómata está en formato de JFLAP en [`automatas/practica10/identificador.jff`](../../automatas/practica10/identificador.jff).

![JFLAP, Input > Step with Closure: el AFD acepta ld_ (por ejemplo, x1_)](../../evidencias/practica10/jflap/identificador/paso-si.png)

*JFLAP, Input > Step with Closure: el AFD acepta ld_ (por ejemplo, x1_).*

![JFLAP, Input > Step with Closure: el AFD rechaza dl (por ejemplo, 1x)](../../evidencias/practica10/jflap/identificador/paso-no.png)

*JFLAP, Input > Step with Closure: el AFD rechaza dl (por ejemplo, 1x).*

| Cadena | Clases | Recorrido en el AFD | ¿Identificador? |
|---|---|---|---|
| `x` | `l` | inicio → ident | sí |
| `total` | `lllll` | inicio → ident → ident → ident → ident → ident | sí |
| `_tmp1` | `_llld` | inicio → ident → ident → ident → ident → ident | sí |
| `iva_2026` | `lll_dddd` | inicio → ident → ident → ident → ident → ident → ident → ident → ident | sí |
| `__` | `__` | inicio → ident → ident | sí |
| `2x` | `dl` | inicio → error → error | no |
| `a-b` | — | un carácter no está en el alfabeto: se rechaza | no |
| `x y` | — | un carácter no está en el alfabeto: se rechaza | no |
| λ | λ | inicio | no |

Las pruebas comparan este AFD con la expresión regular de Python (`re.fullmatch`) en las 19 608 cadenas de longitud ≤ 5 sobre siete caracteres representativos: coinciden en todas.

El analizador léxico (`analizador_lexico`) usa este autómata y otro para los números. Con `precio + iva * 2`:

| Lexema | Componente léxico | Terminal de la gramática |
|---|---|---|
| `precio` | ID | `i` |
| `+` | MAS | `+` |
| `iva` | ID | `i` |
| `*` | POR | `*` |
| `2` | NUM | `i` |

### b) Una gramática para las expresiones aritméticas y una derivación

G = ({E, T, F}, {+, \*, (, ), i}, P, E), donde `i` es el componente léxico «identificador o número» y P es:

```text
E → E+T | T
T → T*F | F
F → (E) | i
```

E es una *expresión* (suma de términos), T un *término* (producto de factores) y F un *factor*. Los tres niveles hacen que la gramática no sea ambigua y que el producto tenga precedencia sobre la suma; la recursión por la izquierda (E → E+T) hace que las operaciones se asocien por la izquierda.

El analizador léxico convierte `precio + iva * 2` en `i+i*i`. Su **derivación por la izquierda** (en cada paso se sustituye la variable que está más a la izquierda):

| Paso | Forma sentencial | Producción aplicada |
|---|---|---|
| 0 | `E` | (símbolo inicial) |
| 1 | `E+T` | E → E+T |
| 2 | `T+T` | E → T |
| 3 | `F+T` | T → F |
| 4 | `i+T` | F → i |
| 5 | `i+T*F` | T → T*F |
| 6 | `i+F*F` | T → F |
| 7 | `i+i*F` | F → i |
| 8 | `i+i*i` | F → i |

E ⇒ E+T ⇒ T+T ⇒ F+T ⇒ i+T ⇒ i+T*F ⇒ i+F*F ⇒ i+i*F ⇒ i+i*i

El árbol de derivación correspondiente:

```text
            E
          / | \
         E  +  T
         |   / | \
         T  T  *  F
         |  |     |
         F  F     i   (2)
         |  |
         i  i
   (precio) (iva)
```

El producto `iva * 2` queda en un subárbol propio (T → T\*F) debajo de la suma: el árbol ya contiene el orden de evaluación, sin que nadie lo haya programado aparte. En cambio, `precio + * iva` pasa el análisis léxico (todos sus lexemas son válidos) y falla en el sintáctico: `i+*i` no se puede derivar de E. Las pruebas comprueban la derivación paso por paso y que, para todas las cadenas de longitud ≤ 5 sobre {i, +, \*, (, )}, existe una derivación exactamente cuando la cadena pertenece a L(G).

### c) Una propiedad que ningún compilador puede decidir

**«El programa P se detiene con toda entrada.»** Es una propiedad no trivial del comportamiento (hay programas que la cumplen y programas que no), así que por el teorema de Rice es indecidible. Tampoco es decidible la versión con una sola entrada, que es el problema de la detención (Turing, 1937; Sipser, 2013, teorema 4.11).

Consecuencia práctica: ningún compilador puede avisar siempre de un ciclo infinito, ni saber siempre si una instrucción es alcanzable. En

```c
while (n != 1)
    n = (n % 2 == 0) ? n / 2 : 3 * n + 1;
imprimir("fin");        // ¿es alcanzable para todo n ≥ 1?
```

decidir si la última línea es código muerto para toda n ≥ 1 equivale a resolver la conjetura de Collatz, que sigue abierta. Un compilador puede detectar casos particulares (`while (true) {}` sin salida), porque esos se reconocen en el texto; no puede detectarlos todos. Es la misma distinción del Ejercicio 1: la variante que no se detiene con `a` se detecta con un argumento hecho a la medida de esa máquina, no con un procedimiento general. Otras propiedades indecidibles por la misma razón: que dos programas sean equivalentes, que una variable llegue a usarse sin valor en alguna ejecución, que un apuntador llegue a ser nulo.

## 3.4. Discusión: lo que la teoría aporta al diseño de compiladores

1. **Da los modelos.** La jerarquía de Chomsky reparte el trabajo: lo regular va al analizador léxico, lo independiente del contexto al sintáctico y lo demás al semántico. La separación no es arbitraria: cada nivel usa la máquina más débil que basta, y por eso la más rápida y la más fácil de analizar.
2. **Convierte especificaciones en programas.** Como las equivalencias son constructivas (expresión regular ↔ AFD, gramática ↔ autómata de pila), existen los generadores de analizadores: se escribe la expresión o la gramática y la herramienta construye el autómata. El diseñador especifica *qué* es un identificador o una expresión, no *cómo* reconocerlo.
3. **Da garantías.** El AFD mínimo es único, así que el analizador léxico generado es el más pequeño posible. Se puede decidir si una gramática es LL(1) o LR(1) antes de construir el analizador. El análisis de un programa de n componentes toma tiempo O(n).
4. **Marca los límites.** La indecidibilidad dice qué no vale la pena intentar: un verificador general de terminación, un optimizador perfecto, un detector exacto de código muerto. Gracias a eso el diseño se dirige a aproximaciones seguras y a restricciones del lenguaje (sistemas de tipos decidibles). Y la NP-completitud dice dónde conformarse con heurísticas, como en la asignación de registros.
5. **Justifica que compilar tenga sentido.** La tesis de Church-Turing y la máquina universal de la Práctica 9 explican por qué un programa puede ser dato de otro programa y por qué todos los lenguajes de propósito general calculan las mismas funciones: traducir de uno a otro siempre es posible. Un compilador es una función calculable y total entre dos lenguajes Turing-completos.

## Referencias

Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2007). *Compilers: Principles, techniques, and tools* (2.ª ed.). Pearson Addison-Wesley.

Garey, M. R., & Johnson, D. S. (1979). *Computers and intractability: A guide to the theory of NP-completeness*. W. H. Freeman.

Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and computation* (3.ª ed.). Pearson Addison-Wesley.

Rice, H. G. (1953). Classes of recursively enumerable sets and their decision problems. *Transactions of the American Mathematical Society, 74*(2), 358–366. https://doi.org/10.1090/S0002-9947-1953-0053041-6

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the London Mathematical Society, s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
