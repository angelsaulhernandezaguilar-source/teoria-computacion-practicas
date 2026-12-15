# Práctica 10 · Ejercicio 2. Modelado de problemas computacionales

[← Volver al índice](../../README.md)

Se modelan tres problemas de la lista: **la mochila**, **los jarrones** y **los hobbits y los ogros**. Los tres se plantean primero como lenguajes y después se modelan con conceptos del curso: máquinas de Turing (deterministas y no deterministas), gráficas, autómatas finitos y el anillo de los enteros. Se eligieron porque dan tres respuestas distintas a la pregunta «¿decidible es lo mismo que eficiente?».

Todo lo que aparece en las tablas lo calcula [`src/problemas.py`](../../src/problemas.py) y lo comprueba `tests/test_practica10.py`.

| Problema | Lenguaje | Modelo | ¿Decidible? | ¿Eficiente? |
|---|---|---|---|---|
| Mochila | L_MOCHILA: instancias con un subconjunto de peso ≤ W y valor ≥ K | Máquina de Turing no determinista (adivinar y verificar) y máquina determinista (programación dinámica) | Sí | No se conoce algoritmo polinomial: es NP-completo |
| Jarrones | L_JARRONES: ternas (a, b, c) en las que se puede medir c | Gráfica de estados, autómata finito y el ideal aℤ + bℤ del anillo ℤ | Sí | Sí: basta el algoritmo de Euclides |
| Hobbits y ogros | L_SOL: secuencias de viajes que resuelven el problema; L_HOBBITS: instancias con solución | Gráfica de estados y autómata finito | Sí | Sí: el número de estados es polinomial |

## 2.1. El problema de la mochila

### Como problema de decisión

Hay n objetos; el objeto i pesa pᵢ y vale vᵢ. La versión de optimización pregunta por el mayor valor que cabe en una mochila de capacidad W. Un lenguaje necesita una pregunta de sí o no, así que se usa la **versión de decisión con cota**:

> Dados (p₁, v₁), …, (pₙ, vₙ), una capacidad W y una cota K, ¿existe un conjunto S ⊆ {1, …, n} con Σ_{i∈S} pᵢ ≤ W y Σ_{i∈S} vᵢ ≥ K?

* **Instancia:** la lista de objetos y los números W y K (enteros no negativos).
* **Codificación:** ⟨I⟩ = `p1,v1;p2,v2;…;pn,vn#W#K` sobre el alfabeto Σ = {0, 1, `,`, `;`, `#`}, con cada número en binario sin ceros a la izquierda.
* **Lenguaje:** L_MOCHILA = {⟨I⟩ : I tiene un subconjunto de peso ≤ W y valor ≥ K}. Las cadenas mal formadas no pertenecen.

Las dos versiones se resuelven una con la otra: el valor óptimo es el mayor K con ⟨I⟩ ∈ L_MOCHILA, y se encuentra con una búsqueda binaria sobre K (un número polinomial de preguntas).

**Ejemplo.** Cinco objetos (peso, valor): (12, 4), (2, 2), (1, 1), (1, 2), (4, 10); W = 15, K = 15.

```text
1100,100;10,10;1,1;1,10;100,1010#1111#1111
```

Pertenece al lenguaje: los objetos 2, 3, 4, 5 pesan 8 ≤ 15 y valen 15 ≥ 15. Con los mismos objetos:

| Capacidad W | Cota K | Cadena ⟨I⟩ | Mayor valor posible | ¿⟨I⟩ ∈ L_MOCHILA? |
|---|---|---|---|---|
| 15 | 15 | `1100,100;10,10;1,1;1,10;100,1010#1111#1111` | 15 | sí |
| 15 | 16 | `1100,100;10,10;1,1;1,10;100,1010#1111#10000` | 15 | no |
| 3 | 5 | `1100,100;10,10;1,1;1,10;100,1010#11#101` | 4 | no |
| 3 | 6 | `1100,100;10,10;1,1;1,10;100,1010#11#110` | 4 | no |
| 0 | 0 | `1100,100;10,10;1,1;1,10;100,1010#0#0` | 0 | sí |
| 0 | 1 | `1100,100;10,10;1,1;1,10;100,1010#0#1` | 0 | no |
| 20 | 19 | `1100,100;10,10;1,1;1,10;100,1010#10100#10011` | 19 | sí |
| 20 | 20 | `1100,100;10,10;1,1;1,10;100,1010#10100#10100` | 19 | no |

### Modelo: máquinas de Turing

El concepto que representa este problema es la **máquina de Turing**, en dos versiones. Un autómata finito o de pila no basta: hay que comparar sumas de números de tamaño arbitrario, y eso requiere una memoria que no esté acotada ni restringida a una pila.

**a) Máquina no determinista (adivinar y verificar).** Una máquina de dos cintas:

```text
N = «Con la entrada ⟨I⟩:
  1. Si ⟨I⟩ está mal formada, RECHAZAR.
  2. Recorrer los objetos; ante cada uno, elegir de forma no determinista si entra en S.
     Si entra, sumar su peso en la cinta 2 (acumulador P) y su valor (acumulador V).
  3. Si P ≤ W y V ≥ K, ACEPTAR; si no, RECHAZAR.»
```

Cada rama hace una pasada por la entrada y sumas en binario: tiempo polinomial. N acepta ⟨I⟩ si y solo si **alguna** rama acepta, es decir, si existe S. Por eso L_MOCHILA ∈ **NP**. Dicho de otro modo, S es un *certificado* que se verifica en tiempo polinomial; `verificar_mochila` es ese verificador.

**b) Máquina determinista (decididor).**

```text
D = «Con la entrada ⟨I⟩:
  1. Si ⟨I⟩ está mal formada, RECHAZAR.
  2. mejor[0..W] ← 0                      # mejor[c] = mayor valor con peso ≤ c
  3. Para cada objeto (p, v):
        para c ← W, W−1, …, p:
            mejor[c] ← máx(mejor[c], mejor[c − p] + v)
  4. Si mejor[W] ≥ K, ACEPTAR; si no, RECHAZAR.»
```

Es `decidir_mochila`. El modelo de máquina de Turing es adecuado porque la pregunta de fondo —cuántos pasos necesita la mejor máquina posible— es justamente la que define las clases P y NP.

### Decidible, pero no se sabe si eficiente

**Es decidible.** D siempre se detiene: el paso 3 son dos ciclos anidados con n y a lo más W + 1 repeticiones. También se detiene la búsqueda exhaustiva (`decidir_mochila_exhaustivo`), que prueba los 2ⁿ subconjuntos: un número finito de casos, cada uno con una verificación finita. Las pruebas comparan los dos decididores en 20 736 instancias y coinciden en todas.

**No se conoce un algoritmo eficiente.** La búsqueda exhaustiva tarda Θ(2ⁿ). La programación dinámica tarda O(n · W), que parece polinomial pero no lo es respecto a la longitud de la entrada: W se escribe con log₂ W bits, así que W es exponencial en el tamaño de su representación (el algoritmo es *pseudopolinomial*). El problema es **NP-completo** (Garey y Johnson, 1979, problema MP9): SUBSET-SUM, que Sipser (2013, teorema 7.56) demuestra NP-completo, es el caso particular en el que pᵢ = vᵢ y W = K = t. Si existiera un algoritmo polinomial para la mochila, existiría para todo NP y P = NP. Decidible quiere decir que hay un algoritmo que siempre termina; eficiente, que termina en tiempo polinomial. La mochila es lo primero y no se sabe si es lo segundo.

## 2.2. El problema de los jarrones

### Como problema de decisión

Hay dos jarrones sin marcas, de a y b litros, y agua sin límite. Se puede llenar un jarrón, vaciarlo o verter uno en el otro hasta que el primero se vacíe o el segundo se llene. ¿Se pueden dejar exactamente c litros en alguno de los dos?

* **Instancia:** tres enteros a ≥ 1, b ≥ 1, c ≥ 0.
* **Codificación:** ⟨a, b, c⟩ = 1ᵃ#1ᵇ#1ᶜ sobre Σ = {1, #}. La instancia clásica (4, 3, 2) es `1111#111#11`.
* **Lenguaje:** L_JARRONES = {1ᵃ#1ᵇ#1ᶜ : desde los jarrones vacíos se llega a un estado con c litros en alguno}.

### Modelo 1: una gráfica dirigida

Un **estado** es un par (x, y): los litros de cada jarrón, con 0 ≤ x ≤ a y 0 ≤ y ≤ b. Los vértices son los estados y hay una arista (x, y) → (x′, y′) por cada acción que lleva de uno a otro. Resolver el problema es **encontrar un camino** del vértice (0, 0) a un vértice que contenga c. La gráfica representa bien el problema porque en él no importa cómo se llegó a un estado, solo qué estado es: toda la información está en el par (x, y).

Con a = 4, b = 3 y c = 2, la búsqueda en anchura encuentra el camino más corto, de 4 acciones:

| Paso | Acción | Símbolo | Jarrón A (4 L) | Jarrón B (3 L) |
|---|---|---|---|---|
| 0 | — | — | 0 | 0 |
| 1 | llenar el jarrón B | `B` | 0 | 3 |
| 2 | verter de B en A | `<` | 3 | 0 |
| 3 | llenar el jarrón B | `B` | 3 | 3 |
| 4 | verter de B en A | `<` | 4 | 2 |

### Modelo 2: un autómata finito

Si cada acción es un símbolo, la gráfica es un **autómata finito determinista**: Q = estados alcanzables, Σ = {`A`, `B`, `a`, `b`, `>`, `<`} (`A` = llenar el jarrón A; `B` = llenar el jarrón B; `a` = vaciar el jarrón A; `b` = vaciar el jarrón B; `>` = verter de A en B; `<` = verter de B en A), q0 = (0, 0), F = estados con c litros en algún jarrón, y δ((x, y), acción) = estado que resulta. El lenguaje del autómata es el conjunto de **secuencias de acciones que resuelven el problema**; por ejemplo, `B<B<`. La instancia tiene solución si y solo si ese lenguaje no es vacío, y el vacío de un lenguaje regular es decidible (Hopcroft et al., 2007, §4.3.2).

Para (4, 3, 2) el autómata tiene 14 estados (de los 20 pares posibles, 6 no se alcanzan: siempre hay un jarrón lleno o vacío) y es completo:

| Estado (A,B) | `A` | `B` | `a` | `b` | `>` | `<` |
|---|---|---|---|---|---|---|
| →0,0 | 4,0 | 0,3 | 0,0 | 0,0 | 0,0 | 0,0 |
| 4,0 | 4,0 | 4,3 | 0,0 | 4,0 | 1,3 | 4,0 |
| 0,3 | 4,3 | 0,3 | 0,3 | 0,0 | 0,3 | 3,0 |
| 4,3 | 4,3 | 4,3 | 0,3 | 4,0 | 4,3 | 4,3 |
| 1,3 | 4,3 | 1,3 | 0,3 | 1,0 | 1,3 | 4,0 |
| 3,0 | 4,0 | 3,3 | 0,0 | 3,0 | 0,3 | 3,0 |
| 1,0 | 4,0 | 1,3 | 0,0 | 1,0 | 0,1 | 1,0 |
| 3,3 | 4,3 | 3,3 | 0,3 | 3,0 | 3,3 | 4,2 |
| 0,1 | 4,1 | 0,3 | 0,1 | 0,0 | 0,1 | 1,0 |
| \*4,2 | 4,2 | 4,3 | 0,2 | 4,0 | 3,3 | 4,2 |
| 4,1 | 4,1 | 4,3 | 0,1 | 4,0 | 2,3 | 4,1 |
| \*0,2 | 4,2 | 0,3 | 0,2 | 0,0 | 0,2 | 2,0 |
| \*2,3 | 4,3 | 2,3 | 0,3 | 2,0 | 2,3 | 4,1 |
| \*2,0 | 4,0 | 2,3 | 0,0 | 2,0 | 0,2 | 2,0 |

Diagrama (se omiten las acciones que dejan el estado igual):

```mermaid
flowchart LR
    inicio(( )) --> s0
    s0(("0,0"))
    s1(("4,0"))
    s2(("0,3"))
    s3(("4,3"))
    s4(("1,3"))
    s5(("3,0"))
    s6(("1,0"))
    s7(("3,3"))
    s8(("0,1"))
    s9((("4,2")))
    s10(("4,1"))
    s11((("0,2")))
    s12((("2,3")))
    s13((("2,0")))
    s0 -- "llenar A" --> s1
    s0 -- "llenar B" --> s2
    s1 -- "llenar B" --> s3
    s1 -- "vaciar A" --> s0
    s1 -- "A→B" --> s4
    s2 -- "llenar A" --> s3
    s2 -- "vaciar B" --> s0
    s2 -- "B→A" --> s5
    s3 -- "vaciar A" --> s2
    s3 -- "vaciar B" --> s1
    s4 -- "llenar A" --> s3
    s4 -- "vaciar A" --> s2
    s4 -- "vaciar B" --> s6
    s4 -- "B→A" --> s1
    s5 -- "llenar A" --> s1
    s5 -- "llenar B" --> s7
    s5 -- "vaciar A" --> s0
    s5 -- "A→B" --> s2
    s6 -- "llenar A" --> s1
    s6 -- "llenar B" --> s4
    s6 -- "vaciar A" --> s0
    s6 -- "A→B" --> s8
    s7 -- "llenar A" --> s3
    s7 -- "vaciar A" --> s2
    s7 -- "vaciar B" --> s5
    s7 -- "B→A" --> s9
    s8 -- "llenar A" --> s10
    s8 -- "llenar B" --> s2
    s8 -- "vaciar B" --> s0
    s8 -- "B→A" --> s6
    s9 -- "llenar B" --> s3
    s9 -- "vaciar A" --> s11
    s9 -- "vaciar B" --> s1
    s9 -- "A→B" --> s7
    s10 -- "llenar B" --> s3
    s10 -- "vaciar A" --> s8
    s10 -- "vaciar B" --> s1
    s10 -- "A→B" --> s12
    s11 -- "llenar A" --> s9
    s11 -- "llenar B" --> s2
    s11 -- "vaciar B" --> s0
    s11 -- "B→A" --> s13
    s12 -- "llenar A" --> s3
    s12 -- "vaciar A" --> s2
    s12 -- "vaciar B" --> s13
    s12 -- "B→A" --> s10
    s13 -- "llenar A" --> s1
    s13 -- "llenar B" --> s12
    s13 -- "vaciar A" --> s0
    s13 -- "A→B" --> s11
```

### Modelo 3: el anillo de los enteros

Toda cantidad que aparece en un jarrón es una combinación entera de a y b, es decir, un elemento del **ideal** aℤ + bℤ del anillo ℤ. Como ℤ es un dominio de ideales principales, aℤ + bℤ = dℤ con d = mcd(a, b) (identidad de Bézout). De ahí sale un criterio que no necesita recorrer la gráfica:

> c se puede medir si y solo si c ≤ máx(a, b) y mcd(a, b) divide a c.

La condición es necesaria por lo anterior, y es suficiente porque llenar un jarrón y verterlo en el otro repetidamente produce los múltiplos de a módulo b, que recorren todos los múltiplos de d. Las pruebas comparan el criterio con la búsqueda en la gráfica para todos los a, b ≤ 9 y c ≤ 10 (891 instancias): coinciden siempre.

| a | b | c | Cadena | mcd(a, b) | Criterio | Búsqueda en la gráfica |
|---|---|---|---|---|---|---|
| 4 | 3 | 2 | `1111#111#11` | 1 | sí | sí, en 4 acciones (`B<B<`) |
| 5 | 3 | 4 | `11111#111#1111` | 1 | sí | sí, en 6 acciones (`A>b>A>`) |
| 6 | 4 | 2 | `111111#1111#11` | 2 | sí | sí, en 2 acciones (`A>`) |
| 6 | 4 | 3 | `111111#1111#111` | 2 | no | no hay camino |
| 6 | 4 | 5 | `111111#1111#11111` | 2 | no | no hay camino |
| 9 | 6 | 3 | `111111111#111111#111` | 3 | sí | sí, en 2 acciones (`A>`) |
| 4 | 3 | 5 | `1111#111#11111` | 1 | no | no hay camino |
| 2 | 2 | 1 | `11#11#1` | 2 | no | no hay camino |

### Decidible y eficiente

**Es decidible.** La gráfica tiene a lo más (a + 1)(b + 1) vértices y la búsqueda en anchura visita cada uno una sola vez: siempre termina (`decidir_jarrones`).

**Y es eficiente, pero no por la búsqueda.** Con la entrada en unario, (a + 1)(b + 1) es polinomial en la longitud de la cadena. Si a y b se escribieran en binario, la gráfica tendría un número de vértices exponencial en el número de bits y la búsqueda dejaría de ser eficiente. El criterio aritmético sí lo es en los dos casos: el algoritmo de Euclides calcula mcd(a, b) con un número de divisiones proporcional al número de bits. El mismo problema puede tener un decididor lento y otro rápido: la eficiencia es una propiedad del problema (del mejor algoritmo), no de un algoritmo particular.

## 2.3. El problema de los hobbits y los ogros

### Como problema de decisión

Tres hobbits y tres ogros están en la orilla izquierda de un río, con una barca en la que caben dos. La barca no cruza sola. Si en alguna orilla hay más ogros que hobbits (y hay algún hobbit), los ogros se los comen. ¿Cómo pasan todos a la otra orilla?

Se plantean dos lenguajes:

* **L_SOL** (¿esta secuencia de viajes resuelve el problema?). Σ = {`h`, `H`, `o`, `O`, `m`}: `h` = cruza un hobbit; `H` = cruza dos hobbits; `o` = cruza un ogro; `O` = cruza dos ogros; `m` = cruza un hobbit y un ogro. El sentido no hace falta escribirlo: los viajes alternan, empezando de izquierda a derecha. L_SOL es el conjunto de palabras que representan una secuencia de viajes válida que termina con todos a la derecha.
* **L_HOBBITS** (¿esta instancia tiene solución?). La instancia general tiene n hobbits, n ogros y una barca para k; se codifica como 1ⁿ#1ᵏ. L_HOBBITS = {1ⁿ#1ᵏ : el problema con n y k tiene solución}. La instancia clásica es `111#11`.

### Modelo: gráfica de estados y autómata finito

Un **estado** es (h, o, lado): los hobbits y los ogros que hay en la orilla izquierda y dónde está la barca (I o D). Los de la orilla derecha son 3 − h y 3 − o. Un estado es **seguro** si en cada orilla no hay hobbits o hay al menos tantos hobbits como ogros. De los 32 estados posibles, 16 son seguros y alcanzables desde el inicial.

El modelo es un **autómata finito determinista** M = (Q, Σ, δ, q0, F):

* Q = los 16 estados seguros alcanzables, escritos `hoL` (por ejemplo, `31D`: tres hobbits y un ogro a la izquierda, barca a la derecha);
* Σ = {`h`, `H`, `o`, `O`, `m`};
* q0 = `33I`, F = {`00D`};
* δ(q, viaje) = el estado que resulta, **si es seguro**. Si el viaje es imposible o deja a alguien en peligro, δ no está definida y la palabra se rechaza (es un AFD parcial; se completa con un estado sumidero).

Entonces **L(M) = L_SOL**: el lenguaje de las soluciones es regular. El autómata finito representa bien el problema porque el número de configuraciones es finito y el futuro depende solo de la configuración actual, no de la historia: es exactamente la definición de estado. Vista sin etiquetas, la misma estructura es una gráfica, y como cada viaje se puede deshacer con el mismo viaje en sentido contrario, la gráfica es **no dirigida**.

```mermaid
flowchart LR
    inicio(( )) --> s0
    s0(("33I"))
    s1(("32D"))
    s2(("31D"))
    s3(("22D"))
    s4(("32I"))
    s5(("30D"))
    s6(("31I"))
    s7(("11D"))
    s8(("22I"))
    s9(("02D"))
    s10(("03I"))
    s11(("01D"))
    s12(("11I"))
    s13(("02I"))
    s14((("00D")))
    s15(("01I"))
    s0 -- "o" --> s1
    s0 -- "O" --> s2
    s0 -- "m" --> s3
    s1 -- "o" --> s0
    s2 -- "o" --> s4
    s2 -- "O" --> s0
    s3 -- "h" --> s4
    s3 -- "m" --> s0
    s4 -- "h" --> s3
    s4 -- "o" --> s2
    s4 -- "O" --> s5
    s5 -- "o" --> s6
    s5 -- "O" --> s4
    s6 -- "H" --> s7
    s6 -- "o" --> s5
    s7 -- "H" --> s6
    s7 -- "m" --> s8
    s8 -- "H" --> s9
    s8 -- "m" --> s7
    s9 -- "H" --> s8
    s9 -- "o" --> s10
    s10 -- "o" --> s9
    s10 -- "O" --> s11
    s11 -- "h" --> s12
    s11 -- "o" --> s13
    s11 -- "O" --> s10
    s12 -- "h" --> s11
    s12 -- "m" --> s14
    s13 -- "o" --> s11
    s13 -- "O" --> s14
    s14 -- "o" --> s15
    s14 -- "O" --> s13
    s14 -- "m" --> s12
    s15 -- "o" --> s14
```

El autómata, con sus 16 estados y 5 símbolos, está en formato de JFLAP en [`automatas/practica10/hobbits.jff`](../../automatas/practica10/hobbits.jff).

La búsqueda en anchura encuentra la solución más corta, de **11 viajes**: la palabra `OoOoHmHoOhm`.

| Viaje | Símbolo | Quién cruza | Sentido | Orilla izquierda (H, O) | Orilla derecha (H, O) | Estado |
|---|---|---|---|---|---|---|
| 0 | — | — | — | 3, 3 | 0, 0 | `33I` |
| 1 | `O` | dos ogros | → | 3, 1 | 0, 2 | `31D` |
| 2 | `o` | un ogro | ← | 3, 2 | 0, 1 | `32I` |
| 3 | `O` | dos ogros | → | 3, 0 | 0, 3 | `30D` |
| 4 | `o` | un ogro | ← | 3, 1 | 0, 2 | `31I` |
| 5 | `H` | dos hobbits | → | 1, 1 | 2, 2 | `11D` |
| 6 | `m` | un hobbit y un ogro | ← | 2, 2 | 1, 1 | `22I` |
| 7 | `H` | dos hobbits | → | 0, 2 | 3, 1 | `02D` |
| 8 | `o` | un ogro | ← | 0, 3 | 3, 0 | `03I` |
| 9 | `O` | dos ogros | → | 0, 1 | 3, 2 | `01D` |
| 10 | `h` | un hobbit | ← | 1, 1 | 2, 2 | `11I` |
| 11 | `m` | un hobbit y un ogro | → | 0, 0 | 3, 3 | `00D` |

![JFLAP, Input > Step with Closure: el autómata recorre la solución OoOoHmHoOhm y termina en el estado de aceptación 00D](../../evidencias/practica10/jflap/hobbits/paso-si.png)

*JFLAP, Input > Step with Closure: el autómata recorre la solución OoOoHmHoOhm y termina en el estado de aceptación 00D.*

Las pruebas comprueban que el autómata acepta exactamente las soluciones (lo comparan, con las 97 656 palabras de longitud ≤ 7, contra una función que aplica las reglas directamente), que no hay soluciones de menos de 11 viajes y que hay exactamente cuatro de 11.

### Decidible y eficiente

**L_SOL es decidible** porque es regular: el AFD lee la palabra una vez, un paso por símbolo, y se detiene al terminarla. Es el caso más simple de decididor: tiempo lineal y memoria constante.

**L_HOBBITS es decidible**: para cada n y k la gráfica tiene a lo más 2(n + 1)² estados, y la búsqueda en anchura visita cada uno una vez (`decidir_hobbits`). También es eficiente: el número de estados es polinomial en n, a diferencia de la mochila, donde el espacio de búsqueda (los subconjuntos) es exponencial.

| n (hobbits = ogros) | Capacidad k | Cadena | ¿Tiene solución? | Viajes mínimos |
|---|---|---|---|---|
| 1 | 2 | `1#11` | sí | 1 |
| 2 | 2 | `11#11` | sí | 5 |
| 3 | 2 | `111#11` | sí | 11 |
| 4 | 2 | `1111#11` | no | — |
| 4 | 3 | `1111#111` | sí | 9 |
| 5 | 3 | `11111#111` | sí | 11 |
| 6 | 3 | `111111#111` | no | — |
| 6 | 4 | `111111#1111` | sí | 9 |
| 3 | 1 | `111#1` | no | — |

Con barca para dos, cuatro parejas ya no pueden cruzar; con barca para tres pueden hasta cinco. (Cuando caben tres o más se pide, además, que en la barca no haya más ogros que hobbits.)

## 2.4. Comparación

Los tres problemas son decidibles, y los tres decididores hacen en el fondo lo mismo: buscar en un espacio finito. La diferencia está en el tamaño de ese espacio respecto a la entrada:

| Problema | Espacio de búsqueda | Tamaño | Atajo conocido |
|---|---|---|---|
| Hobbits y ogros | Estados (h, o, lado) | 2(n + 1)²: polinomial | No hace falta |
| Jarrones | Estados (x, y) | (a + 1)(b + 1): exponencial si a y b van en binario | Sí: mcd(a, b), por la estructura de anillo de ℤ |
| Mochila | Subconjuntos de objetos | 2ⁿ: exponencial | No se conoce; si lo hubiera, P = NP |

Ninguno es indecidible, porque en los tres el espacio es finito y se puede recorrer completo. La indecidibilidad aparece cuando no hay cota para la búsqueda, como en el problema de la detención: no hay un número de pasos después del cual se pueda afirmar que una máquina ya no se detendrá ([Ejercicio 1, sección 1.3](01-detencion.md#13-reconocer-y-decidir)).

## Referencias

Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4.ª ed.). MIT Press.

Garey, M. R., & Johnson, D. S. (1979). *Computers and intractability: A guide to the theory of NP-completeness*. W. H. Freeman.

Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and computation* (3.ª ed.). Pearson Addison-Wesley.

Russell, S., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4.ª ed.). Pearson.

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
