# Práctica 8 · Puntaje adicional. Máquina de Turing universal

[← Volver al índice](../../README.md)

El software se amplió con una **máquina de Turing universal** U: una sola máquina, con una tabla de transiciones
fija, que recibe en su cinta la codificación ⟨M, w⟩ de otra máquina de Turing M y de una entrada w, y se comporta
como M con w. Acepta si M acepta, rechaza si M rechaza y no se detiene si M no se detiene.

| Parte | Archivo |
|---|---|
| Codificación, decodificación y la máquina U (sin interfaz) | [`src/universal.py`](../../src/universal.py) |
| Máquina multicinta que ejecuta a U | [`src/turing.py`](../../src/turing.py) (`MaquinaMulticinta`) |
| Sección «Máquina de Turing universal» de la pestaña 12 | [`src/app.py`](../../src/app.py) |
| U en formato de JFLAP y el código ⟨M⟩ de cada máquina de la Lista 7 | [`turing/universal/`](../../turing/universal/) |
| Pruebas | [`tests/test_practica8.py`](../../tests/test_practica8.py) (sección «Codificación y máquina universal») |
| Este documento | lo escribe `herramientas/practica8_universal.py` |

## Qué hace universal a U

U no está construida para ningún problema. Sus estados y sus transiciones son siempre los mismos; lo único que
cambia de una ejecución a otra es el contenido de su cinta de entrada. La máquina que se quiere ejecutar no está
«dentro» de U: es un **dato**, igual que w. Por eso no basta con que un programa sepa simular máquinas de Turing
(eso lo hace el simulador de la pestaña 12, que recibe la máquina como un objeto de Python): aquí la máquina
simulada llega como una cadena de ceros y unos y quien la interpreta es otra máquina de Turing.

## Codificación ⟨M, w⟩

Se usa la codificación binaria de Hopcroft, Motwani y Ullman (2007, §9.1.2):

1. **Estados**: q₁, q₂, …, qᵣ. q₁ es el estado inicial y q₂ el único estado de aceptación.
2. **Símbolos de cinta**: X₁, X₂, …, Xₛ. X₁ es 0, X₂ es 1 y X₃ es el blanco B; los demás símbolos reciben los
   números siguientes.
3. **Direcciones**: D₁ = L y D₂ = R.
4. **Una transición** δ(qᵢ, Xⱼ) = (qₖ, Xₗ, Dₘ) se escribe `0ⁱ 1 0ʲ 1 0ᵏ 1 0ˡ 1 0ᵐ`. Como i, j, k, l y m son al
   menos 1, dentro del código de una transición nunca hay dos unos seguidos.
5. **La máquina**: ⟨M⟩ = C₁ `11` C₂ `11` ⋯ `11` Cₙ, los códigos de sus transiciones separados por `11`.
6. **La pareja**: ⟨M, w⟩ = ⟨M⟩ `111` ⟨w⟩. El primer `111` de la cadena marca dónde termina la máquina.

Dos ajustes respecto del libro, necesarios porque las máquinas de la Lista 7 no son todas binarias:

* **La entrada.** HMU escribe w tal cual porque supone Σ = {0, 1}. Aquí Σ puede tener otros símbolos (`a`, `(`,
  `+`, …), así que w se codifica con los mismos números: ⟨w⟩ = `0^{j₁} 1 0^{j₂} 1 ⋯ 1 0^{jₙ}`, donde el símbolo
  k-ésimo de w es X_{jₖ}. La cadena vacía se codifica como la cadena vacía.
* **Varios estados de aceptación.** Todos reciben el número 2. La máquina se detiene en cuanto entra en
  cualquiera de ellos, así que fundirlos no cambia el lenguaje ni la cinta final. Si el estado inicial es de
  aceptación la codificación no se puede aplicar (q₁ y q₂ deben ser distintos) y el software lo indica.

Si en Γ no están 0 o 1, los números 1 y 2 se dan a los primeros símbolos que no sean el blanco; B siempre es X₃.
Los nombres originales de los estados y de los símbolos no forman parte del código: `decodificar` devuelve una
máquina equivalente con estados q1, q2, … y símbolos 0, 1, B, a, b, …

### Ejemplo: la máquina L7-404 con w = `0110`

L7-404 es la máquina del ejercicio 404 (Máquina dada: cambia por 0 los unos primero, tercero, quinto, …).

**Numeración de los estados y de los símbolos:**

| Estado de M | Número | Código |
|---|---|---|
| q0 (inicial) | q1 | `0` |
| q1 | q3 | `000` |
| q2 (aceptación) | q2 | `00` |

| Símbolo de M | Número | Código |
|---|---|---|
| 0 | X1 | `0` |
| 1 | X2 | `00` |
| B (blanco) | X3 | `000` |

**Código de cada transición:**

| Transición de M | Con números | Código |
|---|---|---|
| δ(q0, 0) = (q0, 0, R) | δ(q1, X1) = (q1, X1, D2) | `0101010100` |
| δ(q0, 1) = (q1, 0, R) | δ(q1, X2) = (q3, X1, D2) | `0100100010100` |
| δ(q0, B) = (q2, B, R) | δ(q1, X3) = (q2, X3, D2) | `010001001000100` |
| δ(q1, 0) = (q1, 0, R) | δ(q3, X1) = (q3, X1, D2) | `00010100010100` |
| δ(q1, 1) = (q0, 1, R) | δ(q3, X2) = (q1, X2, D2) | `00010010100100` |
| δ(q1, B) = (q2, B, R) | δ(q3, X3) = (q2, X3, D2) | `00010001001000100` |

**⟨M⟩** (los códigos anteriores separados por `11`; 93 bits):

```
010101010011010010001010011010001001000100110001010001010011000100101001001100010001001000100
```

**⟨w⟩** = `010010010` (cada símbolo Xⱼ de `0110` como 0ʲ, separados por 1), y **⟨M, w⟩** = ⟨M⟩ `111` ⟨w⟩, de 105 bits.

**Ejecución.** U acepta después de 733 pasos propios, en los que simuló 5 pasos de M. La simulación directa de M acepta en 5 pasos, con la cinta `0010`. Cada renglón es el inicio de un ciclo de U: las cintas 2, 3 y 4 en ese momento y la descripción instantánea de M que se lee en ellas.

| Paso de M | Pasos de U | Cinta 2 (izquierda) | Cinta 3 (estado) | Cinta 4 (celda leída y derecha) | Decodificado | M directa | ¿Igual? |
|---|---|---|---|---|---|---|---|
| 0 | 214 | — | `0` | `0100100101` | `q0 0110` | `q0 0110` | sí |
| 1 | 255 | `01` | `0` | `01001001` | `0 q0 110` | `0 q0 110` | sí |
| 2 | 341 | `0101` | `000` | `01001` | `00 q1 10` | `00 q1 10` | sí |
| 3 | 550 | `0101001` | `0` | `01` | `001 q0 0` | `001 q0 0` | sí |
| 4 | 591 | `010100101` | `0` | — | `0010 q0 B` | `0010 q0 B` | sí |
| 5 | 730 | `0101001010001` | `00` | — | `0010B q2 B` | `0010B q2 B` | sí |
## Diseño de U

U sigue la construcción de HMU §9.2.3: una máquina multicinta que guarda en cintas separadas la descripción de
M, la cinta de M y el estado de M. Es una `MaquinaMulticinta` de **cuatro cintas** con alfabeto {0, 1, B},
49 estados y 3195 transiciones (la tabla completa: toda combinación de símbolos leídos tiene
su renglón).

| Cinta | Contenido |
|---|---|
| 1 | ⟨M, w⟩. Solo se lee |
| 2 | Las celdas de M que están **a la izquierda** de su cabeza, cada una como 0ʲ1, en orden |
| 3 | El estado de M, como 0ⁱ |
| 4 | La celda que M **está leyendo** y las que están a su derecha, cada una como 0ʲ1, en orden inverso: la celda leída es el último bloque |

Las cintas 2 y 4 funcionan como dos pilas cuyos topes son las celdas vecinas a la cabeza de M. Es la diferencia
con el libro, que guarda toda la cinta de M en una sola cinta y usa la cuarta como auxiliar para recorrer el
contenido cuando el código de una celda cambia de longitud. Con dos pilas, cambiar un símbolo o mover la cabeza
de M es quitar el último bloque de una cinta y agregar un bloque al final de otra, y nunca hay que desplazar el
resto. Una pila vacía representa blancos: si M visita una celda nueva, U crea el bloque `0001` (X₃ = B). Así la
cinta simulada crece hacia ambos lados.

**Preparación.** U va al final de la cinta 1 y copia ⟨w⟩ a la cinta 4 de derecha a izquierda, hasta encontrar el
`111`; el primer símbolo de w queda al final de la cinta 4. Después regresa al inicio de ⟨M⟩ y escribe `0` (q₁)
en la cinta 3.

**Un ciclo de U simula un paso de M:**

1. **¿M ya aceptó?** Si la cinta 3 contiene exactamente `00` (q₂), U pasa a su estado `acepta` y se detiene.
2. **Celda leída.** Si la cinta 4 está vacía, la cabeza de M está sobre un blanco nuevo: se escribe `0001`.
3. **Buscar la transición.** Para cada código de la cinta 1, U compara 0ⁱ con la cinta 3 y 0ʲ con el último
   bloque de la cinta 4. Si alguna de las dos comparaciones falla, devuelve las cabezas 3 y 4 a su lugar y avanza
   en la cinta 1 hasta pasar el siguiente `11`.
4. **Sin transición.** Si en lugar de otro código encuentra `111`, M no tiene movimiento: M se detiene sin
   aceptar y U pasa a su estado `rechaza`, del que no sale ninguna transición.
5. **Aplicar la transición.** U borra el bloque de la celda leída; borra la cinta 3 y copia en ella 0ᵏ; agrega
   0ˡ1 al final de la cinta 4 (la celda con el símbolo nuevo) y lee 0ᵐ:
   * si es `00` (R), ese bloque pasa de la cinta 4 a la cinta 2: la celda escrita queda a la izquierda y la
     celda leída es la siguiente de la cinta 4;
   * si es `0` (L), el último bloque de la cinta 2 pasa a la cinta 4: la celda de la izquierda es ahora la
     leída (si la cinta 2 está vacía, se agrega `0001`).
6. **Otro ciclo.** La cabeza 1 regresa al inicio de ⟨M⟩.

Si M no se detiene, U repite ciclos para siempre. Cada paso de M cuesta a U un recorrido de ⟨M⟩, es decir, un
número de pasos proporcional a la longitud del código.

### Estados de U

El nombre de cada estado empieza con la letra de su fase:

* `i…`: preparación: recorre ⟨M, w⟩.
* `w…`: preparación: copia ⟨w⟩ a la cinta 4.
* `a…`: ¿el estado de M es q2?.
* `b…`: ¿hay celda bajo la cabeza de M?.
* `c…`: compara el estado con el código.
* `d…`: compara el símbolo con el código.
* `u…`: no coincide: regresa la cabeza 4.
* `t…`: no coincide: regresa la cabeza 3.
* `v…`: no coincide: avanza al código siguiente.
* `e…`: coincide: quita la celda leída.
* `f…`: escribe el estado nuevo.
* `g…`: escribe el símbolo nuevo y lee la dirección.
* `h…`: mueve la cabeza de M a la derecha.
* `k…`: mueve la cabeza de M a la izquierda.
* `z…`: regresa al inicio de ⟨M⟩.
* `acepta` y `rechaza`: los dos estados en los que U se detiene; solo `acepta` es de aceptación.

### Reglas de U

Cada regla resume varias transiciones: una cinta que no se menciona se lee con cualquier símbolo, no se
modifica y su cabeza no se mueve (S). `construir_universal` las desarrolla en la tabla completa, que es la que
se ejecuta y la que contiene [`turing/universal/U.jff`](../../turing/universal/U.jff).

<details><summary>Las 79 reglas</summary>

| Estado | Lee | Pasa a | Hace |
|---|---|---|---|
| i0 | cinta 1: 0 o 1 | i0 | cinta 1: R |
| i0 | cinta 1: B | i1 | cinta 1: L |
| i1 | cinta 1: 1 | i4 | nada |
| i1 | cinta 1: 0 | w0 | nada |
| w0 | cinta 1: 0 | w0 | cinta 1: L; cinta 4: escribe 0, R |
| w0 | cinta 1: 1 | w1 | cinta 1: L; cinta 4: escribe 1, R |
| w1 | cinta 1: 0 | w0 | cinta 1: L; cinta 4: escribe 0, R |
| w1 | cinta 1: 1 | i4 | nada |
| i4 | cinta 1: 0 o 1 | i4 | cinta 1: L |
| i4 | cinta 1: B | a0 | cinta 1: R; cinta 3: escribe 0, S |
| a0 | cinta 3: 0 | a1 | cinta 3: R |
| a1 | cinta 3: B | b0 | cinta 3: L |
| a1 | cinta 3: 0 | a2 | cinta 3: R |
| a2 | cinta 3: B | acepta | nada |
| a2 | cinta 3: 0 | a3 | cinta 3: L |
| a3 | cinta 3: 0 | a3 | cinta 3: L |
| a3 | cinta 3: B | b0 | cinta 3: R |
| b0 | cualquier cosa | b1 | cinta 4: L |
| b1 | cinta 4: 1 | c0 | cinta 4: R |
| b1 | cinta 4: B | b2 | cinta 4: R |
| b2 | cualquier cosa | b3 | cinta 4: escribe 0, R |
| b3 | cualquier cosa | b4 | cinta 4: escribe 0, R |
| b4 | cualquier cosa | b5 | cinta 4: escribe 0, R |
| b5 | cualquier cosa | c0 | cinta 4: escribe 1, R |
| c0 | cinta 1: 0, cinta 3: 0 | c0 | cinta 1: R; cinta 3: R |
| c0 | cinta 1: 1, cinta 3: B | d0 | cinta 1: R |
| c0 | cinta 1: 0, cinta 3: B | t0 | nada |
| c0 | cinta 1: 1, cinta 3: 0 | t0 | nada |
| d0 | cualquier cosa | d1 | cinta 4: L |
| d1 | cualquier cosa | d2 | cinta 4: L |
| d2 | cinta 1: 0, cinta 4: 0 | d2 | cinta 1: R; cinta 4: L |
| d2 | cinta 1: 1, cinta 4: 1 o B | e0 | nada |
| d2 | cinta 1: 0, cinta 4: 1 o B | u0 | nada |
| d2 | cinta 1: 1, cinta 4: 0 | u0 | nada |
| u0 | cualquier cosa | u1 | cinta 4: R |
| u1 | cinta 4: 0 o 1 | u1 | cinta 4: R |
| u1 | cinta 4: B | t0 | nada |
| t0 | cinta 3: B | t1 | cinta 3: L |
| t0 | cinta 3: 0 | t1 | nada |
| t1 | cinta 3: 0 | t1 | cinta 3: L |
| t1 | cinta 3: B | v0 | cinta 3: R |
| v0 | cinta 1: 0 | v0 | cinta 1: R |
| v0 | cinta 1: 1 | v1 | cinta 1: R |
| v1 | cinta 1: 0 | v0 | cinta 1: R |
| v1 | cinta 1: 1 | v2 | cinta 1: R |
| v2 | cinta 1: 0 | c0 | nada |
| v2 | cinta 1: 1 | rechaza | nada |
| e0 | cualquier cosa | e1 | cinta 4: R |
| e1 | cinta 4: 0 | e1 | cinta 4: R |
| e1 | cinta 4: 1 | e2 | cinta 4: escribe B, L |
| e2 | cinta 4: 0 | e2 | cinta 4: escribe B, L |
| e2 | cinta 4: 1 o B | f0 | cinta 4: R |
| f0 | cualquier cosa | f1 | cinta 1: R; cinta 3: L |
| f1 | cinta 3: 0 | f1 | cinta 3: escribe B, L |
| f1 | cinta 3: B | f2 | cinta 3: R |
| f2 | cinta 1: 0 | f2 | cinta 1: R; cinta 3: escribe 0, R |
| f2 | cinta 1: 1 | f3 | cinta 1: R; cinta 3: L |
| f3 | cinta 3: 0 | f3 | cinta 3: L |
| f3 | cinta 3: B | g0 | cinta 3: R |
| g0 | cinta 1: 0 | g0 | cinta 1: R; cinta 4: escribe 0, R |
| g0 | cinta 1: 1 | g1 | cinta 1: R; cinta 4: escribe 1, R |
| g1 | cualquier cosa | g2 | cinta 1: R |
| g2 | cinta 1: 0 | h0 | nada |
| g2 | cinta 1: 1 o B | k0 | nada |
| h0 | cualquier cosa | h1 | cinta 4: L |
| h1 | cualquier cosa | h2 | cinta 4: escribe B, L |
| h2 | cinta 4: 0 | h2 | cinta 2: escribe 0, R; cinta 4: escribe B, L |
| h2 | cinta 4: 1 o B | z0 | cinta 2: escribe 1, R; cinta 4: R |
| k0 | cualquier cosa | k1 | cinta 2: L |
| k1 | cinta 2: 1 | k2 | cinta 2: escribe B, L |
| k1 | cinta 2: B | k3 | cinta 2: R |
| k2 | cinta 2: 0 | k2 | cinta 2: escribe B, L; cinta 4: escribe 0, R |
| k2 | cinta 2: 1 o B | z0 | cinta 2: R; cinta 4: escribe 1, R |
| k3 | cualquier cosa | k4 | cinta 4: escribe 0, R |
| k4 | cualquier cosa | k5 | cinta 4: escribe 0, R |
| k5 | cualquier cosa | k6 | cinta 4: escribe 0, R |
| k6 | cualquier cosa | z0 | cinta 4: escribe 1, R |
| z0 | cinta 1: 0 o 1 | z0 | cinta 1: L |
| z0 | cinta 1: B | a0 | cinta 1: R |

</details>

## Demostración con las máquinas de la Lista 7

Cada máquina de una cinta del Ejercicio 1 se codificó y se ejecutó en U con las mismas cadenas que se probaron en JFLAP. «U = simulación directa» significa que, para todas las cadenas, U da el mismo resultado (acepta, rechaza o inconcluso) y que las descripciones instantáneas reconstruidas de sus cintas son, una por una, las de la simulación directa. Las máquinas 402 y 403 no se detienen: U tampoco, y se comparan los pasos que alcanza a simular con el límite dado.

| Máquina | Estados | Símbolos | Transiciones | Bits de ⟨M⟩ | Cadenas | Pasos de M (total) | Pasos de U (total) | U = simulación directa |
|---|---|---|---|---|---|---|---|---|
| [L7-393](01-maquinas-de-turing-jflap.md#l7-393--ejercicio-393) | 5 | 4 | 14 | 278 | 12 | 124 | 51909 | sí |
| [L7-394](01-maquinas-de-turing-jflap.md#l7-394--ejercicio-394) | 7 | 4 | 18 | 403 | 13 | 151 | 83981 | sí |
| [L7-395](01-maquinas-de-turing-jflap.md#l7-395--ejercicio-395) | 7 | 7 | 18 | 460 | 12 | 186 | 115429 | sí |
| [L7-396](01-maquinas-de-turing-jflap.md#l7-396--ejercicio-396) | 6 | 3 | 14 | 263 | 8 | 60 | 21989 | sí |
| [L7-397](01-maquinas-de-turing-jflap.md#l7-397--ejercicio-397) | 7 | 3 | 17 | 344 | 7 | 48 | 23169 | sí |
| [L7-398](01-maquinas-de-turing-jflap.md#l7-398--ejercicio-398) | 8 | 5 | 30 | 684 | 6 | 130 | 116802 | sí |
| [L7-399](01-maquinas-de-turing-jflap.md#l7-399--ejercicio-399) | 7 | 4 | 20 | 420 | 7 | 248 | 98391 | sí |
| [L7-400](01-maquinas-de-turing-jflap.md#l7-400--ejercicio-400) | 8 | 4 | 23 | 497 | 6 | 178 | 108322 | sí |
| [L7-401](01-maquinas-de-turing-jflap.md#l7-401--ejercicio-401) | 6 | 4 | 8 | 166 | 8 | 42 | 12490 | sí |
| [L7-402](01-maquinas-de-turing-jflap.md#l7-402--ejercicio-402) | 7 | 4 | 16 | 360 | 1 (no se detiene) | 81 | 40000 | sí |
| [L7-403](01-maquinas-de-turing-jflap.md#l7-403--ejercicio-403) | 9 | 6 | 31 | 739 | 1 (no se detiene) | 44 | 40000 | sí |
| [L7-404](01-maquinas-de-turing-jflap.md#l7-404--ejercicio-404) | 3 | 3 | 6 | 93 | 7 | 26 | 5163 | sí |
| [L7-405](01-maquinas-de-turing-jflap.md#l7-405--ejercicio-405) | 5 | 3 | 7 | 128 | 9 | 55 | 13582 | sí |
| [L7-406](01-maquinas-de-turing-jflap.md#l7-406--ejercicio-406) | 4 | 4 | 8 | 144 | 12 | 144 | 32939 | sí |

Los códigos ⟨M⟩ están en [`turing/universal/`](../../turing/universal/), un archivo por máquina. `tests/test_practica8.py` repite esta comparación en cada ejecución de las pruebas.

### Ejemplo: la máquina L7-406 con w = `(()`

L7-406 es la máquina del ejercicio 406 (L = cadenas de paréntesis balanceados).

**Numeración de los estados y de los símbolos:**

| Estado de M | Número | Código |
|---|---|---|
| q0 (inicial) | q1 | `0` |
| q1 | q3 | `000` |
| q2 | q4 | `0000` |
| qf (aceptación) | q2 | `00` |

| Símbolo de M | Número | Código |
|---|---|---|
| ( | X1 | `0` |
| ) | X2 | `00` |
| B (blanco) | X3 | `000` |
| X | X4 | `0000` |

**Código de cada transición:**

| Transición de M | Con números | Código |
|---|---|---|
| δ(q0, () = (q0, (, R) | δ(q1, X1) = (q1, X1, D2) | `0101010100` |
| δ(q0, X) = (q0, X, R) | δ(q1, X4) = (q1, X4, D2) | `0100001010000100` |
| δ(q0, )) = (q1, X, L) | δ(q1, X2) = (q3, X4, D1) | `010010001000010` |
| δ(q0, B) = (q2, B, L) | δ(q1, X3) = (q4, X3, D1) | `0100010000100010` |
| δ(q1, X) = (q1, X, L) | δ(q3, X4) = (q3, X4, D1) | `0001000010001000010` |
| δ(q1, () = (q0, X, R) | δ(q3, X1) = (q1, X4, D2) | `000101010000100` |
| δ(q2, X) = (q2, X, L) | δ(q4, X4) = (q4, X4, D1) | `000010000100001000010` |
| δ(q2, B) = (qf, B, R) | δ(q4, X3) = (q2, X3, D2) | `000010001001000100` |

**⟨M⟩** (los códigos anteriores separados por `11`; 144 bits):

```
010101010011010000101000010011010010001000010110100010000100010110001000010001000010110001010100001001100001000010000100001011000010001001000100
```

**⟨w⟩** = `010100` (cada símbolo Xⱼ de `(()` como 0ʲ, separados por 1), y **⟨M, w⟩** = ⟨M⟩ `111` ⟨w⟩, de 153 bits.

**Ejecución.** U rechaza después de 1976 pasos propios, en los que simuló 8 pasos de M. La simulación directa de M rechaza en 8 pasos, con la cinta `(XX`. Cada renglón es el inicio de un ciclo de U: las cintas 2, 3 y 4 en ese momento y la descripción instantánea de M que se lee en ellas.

| Paso de M | Pasos de U | Cinta 2 (izquierda) | Cinta 3 (estado) | Cinta 4 (celda leída y derecha) | Decodificado | M directa | ¿Igual? |
|---|---|---|---|---|---|---|---|
| 0 | 310 | — | `0` | `0010101` | `q0 (()` | `q0 (()` | sí |
| 1 | 351 | `01` | `0` | `00101` | `( q0 ()` | `( q0 ()` | sí |
| 2 | 392 | `0101` | `0` | `001` | `(( q0 )` | `(( q0 )` | sí |
| 3 | 532 | `01` | `000` | `0000101` | `( q1 (X` | `( q1 (X` | sí |
| 4 | 801 | `0100001` | `0` | `00001` | `(X q0 X` | `(X q0 X` | sí |
| 5 | 898 | `010000100001` | `0` | — | `(XX q0 B` | `(XX q0 B` | sí |
| 6 | 1097 | `0100001` | `0000` | `000100001` | `(X q2 X` | `(X q2 X` | sí |
| 7 | 1427 | `01` | `0000` | `00010000100001` | `( q2 XX` | `( q2 XX` | sí |
| 8 | 1754 | — | `0000` | `0001000010000101` | `q2 (XX` | `q2 (XX` | sí |
## Uso en el software

En la pestaña **12. Máquina de Turing**, sección *Máquina de Turing universal*:

1. Defina o cargue la máquina M (arriba, en la misma pestaña).
2. Escriba la cadena w y, si hace falta, cambie el *Límite de pasos de U*.
3. Pulse *Codificar y ejecutar en U*. Se muestran la numeración de estados y símbolos, el código de cada
   transición, ⟨M⟩, ⟨w⟩, el resultado de U con el número de pasos propios y de pasos de M simulados, las cintas
   2, 3 y 4 de U al terminar, y una tabla que empareja cada descripción instantánea de la simulación directa con
   la que se reconstruye de las cintas de U.
4. *Guardar ⟨M, w⟩ (.txt)* exporta la cadena binaria.

![Codificación de la máquina 404](../../evidencias/practica8/app/404-universal-codificacion.png)

![U y la simulación directa, paso a paso](../../evidencias/practica8/app/404-universal-comparacion.png)

Una cadena que M rechaza: U llega a `111` sin encontrar transición y rechaza también.

![U rechaza cuando M rechaza](../../evidencias/practica8/app/406-universal-rechaza.png)

Desde Python:

```python
from turing import cargar
from universal import codificar, comparar, decodificar, ejecutar_universal

m = cargar("turing/practica8/L7-406.jff")        # paréntesis balanceados
cod = codificar(m)
pareja = cod.pareja("(())")                      # ⟨M, w⟩: una cadena de ceros y unos
r = ejecutar_universal(pareja)                   # U no recibe nada más que esa cadena
print(r.resultado, r.pasos_m, r.pasos_u)         # acepta 18 3968
print(r.final.descripcion(cod))                  # la última descripción instantánea de M
print(decodificar(cod.codigo).resumen())         # la máquina que describe ⟨M⟩
print(comparar(m, "(()").coinciden)              # True: U y M rechazan con el mismo recorrido
```

## Limitaciones

* U simula máquinas de **una cinta, deterministas y con movimientos L y R**, que es lo que la codificación de
  HMU describe. Una máquina multicinta o con movimiento S se convierte antes a una de una cinta.
* El límite de pasos se aplica a U, no a M: como cada paso de M cuesta muchos pasos de U, una ejecución larga
  de M puede quedar **inconclusa** con el límite predeterminado (2 000 000). Es el mismo tercer resultado del
  simulador directo, y por la misma razón: no se puede saber de antemano si M se detendrá.
* U no comprueba que su entrada sea una codificación bien formada (esa comprobación la hace `separar_pareja`
  antes de ejecutarla).

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley. (§9.1.2, Codes for Turing machines; §9.2.3, The universal
language.)

Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning. (§4.2.)

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
