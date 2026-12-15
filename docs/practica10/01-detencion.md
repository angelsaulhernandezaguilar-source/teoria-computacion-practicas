# Práctica 10 · Ejercicio 1. Detención de máquinas de Turing en problemas decidibles

[← Volver al índice](../../README.md)

Se eligieron dos problemas decidibles definidos por una propiedad matemática, tomados de la Lista 7: el ejercicio 395 (aⁿbⁿcⁿ, una igualdad entre tres cantidades) y el ejercicio 406 (paréntesis balanceados, una propiedad de todos los prefijos de la cadena). Ninguno de los dos lenguajes es regular, y el primero tampoco es independiente del contexto, así que hace falta una máquina de Turing para decidirlo.

## Convenciones

* **Notación.** M = (Q, Σ, Γ, δ, q0, B, F), como en Hopcroft, Motwani y Ullman (2007, §8.2.2). El blanco B pertenece a Γ y no a Σ. La cabeza comienza sobre el primer símbolo de la entrada y la cinta es infinita en los dos sentidos.
* **Detención.** La máquina se detiene cuando δ no está definida para el estado y el símbolo actuales. **Acepta** si se detiene en un estado de F y **rechaza** si se detiene en otro estado. De los estados de F no sale ninguna transición. Sipser (2013, §3.1) usa dos estados de parada, q_acepta y q_rechaza; las dos convenciones son equivalentes: basta dirigir cada transición no definida a un estado q_rechaza.
* **Tres resultados posibles.** Con una entrada, una máquina de Turing puede *aceptar*, *rechazar* o *no detenerse*. Reconocer un lenguaje solo exige aceptar sus cadenas; decidirlo exige, además, detenerse con todas las demás.
* **Herramientas.** Las máquinas se ejecutaron en JFLAP 7.1 (*Input > Multiple Run* para todas las cadenas e *Input > Step* para las corridas paso a paso). En JFLAP el blanco se dibuja □; en este documento se escribe B. Las tablas de pasos y las descripciones instantáneas de este documento las calcula el simulador del repositorio (`src/turing.py`, Práctica 8) con la misma definición; así cualquier persona puede reconstruir y volver a ejecutar las máquinas sin JFLAP. Las capturas y lo que respondió JFLAP están en [`evidencias/practica10/jflap/`](../../evidencias/practica10/jflap/).

## 1.1. Problema 1: L₁ = {aⁿbⁿcⁿ : n ≥ 0}

**Problema de decisión.** Dada w ∈ {a, b, c}*, ¿w está formada por n letras a, luego n letras b y luego n letras c? El lenguaje asociado es L₁ = {aⁿbⁿcⁿ : n ≥ 0}. Sale del ejercicio 395 de la Lista 7; la máquina es la que se construyó en la Práctica 8 ([`turing/practica8/L7-395.jff`](../../turing/practica8/L7-395.jff)), ejecutada ahora en JFLAP 7.1.

### 1.1.1. La máquina

M = (Q, Σ, Γ, δ, q0, B, F), con:

* Q = {q0, q1, q2, q3, q4, q5, qf}
* Σ = {a, b, c}
* Γ = {a, b, c, X, Y, Z, B}
* q0 = q0
* B = B (el blanco: está en Γ y no en Σ)
* F = {qf}
* δ: la tabla siguiente (18 transiciones). Una celda (p, Y, D) significa δ(q, X) = (p, Y, D): pasar al estado p, escribir Y y mover la cabeza a la izquierda (L) o a la derecha (R). Una celda «—» significa que δ no está definida: la máquina se detiene.

| δ | `a` | `b` | `c` | `X` | `Y` | `Z` | `B` |
|---|---|---|---|---|---|---|---|
| →q0 | (q1, X, R) | — | — | — | (q4, Y, R) | — | (qf, B, R) |
| q1 | (q1, a, R) | (q2, Y, R) | — | — | (q1, Y, R) | — | — |
| q2 | — | (q2, b, R) | (q3, Z, L) | — | — | (q2, Z, R) | — |
| q3 | (q3, a, L) | (q3, b, L) | — | (q0, X, R) | (q3, Y, L) | (q3, Z, L) | — |
| q4 | — | — | — | — | (q4, Y, R) | (q5, Z, R) | — |
| q5 | — | — | — | — | — | (q5, Z, R) | (qf, B, R) |
| \*qf | — | — | — | — | — | — | — |

(→ señala el estado inicial y \* los de aceptación.) La misma definición está, como texto, en [`turing/practica10/anbncn.txt`](../../turing/practica10/anbncn.txt), y en el formato de JFLAP en [`anbncn.jff`](../../turing/practica10/anbncn.jff).

Diagrama de estados (cada flecha: símbolo leído / símbolo escrito, movimiento):

```mermaid
flowchart LR
    inicio(( )) --> s0
    s0(("q0"))
    s1(("q1"))
    s2(("q2"))
    s3(("q3"))
    s4(("q4"))
    s5(("q5"))
    s6((("qf")))
    s0 -- "a / X, R" --> s1
    s0 -- "Y / Y, R" --> s4
    s0 -- "B / B, R" --> s6
    s1 -- "a / a, R<br/>Y / Y, R" --> s1
    s1 -- "b / Y, R" --> s2
    s2 -- "b / b, R<br/>Z / Z, R" --> s2
    s2 -- "c / Z, L" --> s3
    s3 -- "a / a, L<br/>b / b, L<br/>Y / Y, L<br/>Z / Z, L" --> s3
    s3 -- "X / X, R" --> s0
    s4 -- "Y / Y, R" --> s4
    s4 -- "Z / Z, R" --> s5
    s5 -- "Z / Z, R" --> s5
    s5 -- "B / B, R" --> s6
```

![La máquina en el editor de JFLAP 7.1 (L₁ = {aⁿbⁿcⁿ : n ≥ 0})](../../evidencias/practica10/jflap/anbncn/diagrama.png)

*La máquina en el editor de JFLAP 7.1 (L₁ = {aⁿbⁿcⁿ : n ≥ 0}).*

### 1.1.2. Estados, transiciones, aceptación y rechazo

| Estado | Qué significa estar en él | Qué hace |
|---|---|---|
| q0 | Inicio de cada vuelta. La cabeza está sobre el primer símbolo sin marcar de la zona de las a. | Con `a` la marca (X) y sale a buscar una b; con `Y` ya no quedan a y pasa a la comprobación final; con `B` la entrada es λ y acepta. |
| q1 | Busca hacia la derecha la primera b sin marcar. | Salta las `a` y las `Y`; marca la `b` con Y. |
| q2 | Busca hacia la derecha la primera c sin marcar. | Salta las `b` y las `Z`; marca la `c` con Z y da la vuelta. |
| q3 | Regresa hacia la izquierda hasta la última X. | Al leer `X` avanza una celda y vuelve a q0. |
| q4 | Comprobación final: recorre las Y. | Solo admite `Y` y, al terminar, una `Z`. |
| q5 | Comprobación final: recorre las Z. | Solo admite `Z`; con `B` acepta. |
| qf | Aceptación. | No tiene transiciones: la máquina se detiene. |

**Aceptación.** La máquina acepta cuando entra en qf. De qf no sale ninguna transición, así que al aceptar se detiene.

**Rechazo.** No hay estado de rechazo: la máquina **rechaza cuando se detiene en un estado que no es qf**, es decir, cuando δ no está definida para el estado y el símbolo actuales. Cada celda «—» de la tabla es un motivo de rechazo concreto:

* δ(q0, b), δ(q0, c): la cadena empieza con b o c, o después de las a marcadas viene algo que no es a.
* δ(q1, B), δ(q1, c): se marcó una a y no hay una b que le corresponda (faltan b).
* δ(q2, B), δ(q2, a): se marcaron una a y una b y no hay una c que les corresponda (faltan c, o hay una a después de las b).
* δ(q4, b) y δ(q5, a), δ(q5, b), δ(q5, c): ya no quedan a, pero sobran b o c, o el orden no es a…b…c…

### 1.1.3. Simulaciones

Se simularon 5 cadenas que la máquina acepta y 8 que rechaza. Casos límite: λ es el caso n = 0 y `abc` el menor caso con n > 0; `a` y `c` son las cadenas más cortas fuera del lenguaje; `ab`, `abcc` y `aabbc` fallan por una sola letra (falta o sobra); `acb`, `abcabc` y `cba` tienen las cantidades correctas en un orden incorrecto.

| Cadena | ¿Pertenece a L? | Resultado | Pasos | Estado final | Cinta final |
|---|---|---|---|---|---|
| λ | sí | acepta | 1 | qf | (en blanco) |
| `abc` | sí | acepta | 8 | qf | `XYZ` |
| `aabbcc` | sí | acepta | 23 | qf | `XXYYZZ` |
| `aaabbbccc` | sí | acepta | 46 | qf | `XXXYYYZZZ` |
| `aaaabbbbcccc` | sí | acepta | 77 | qf | `XXXXYYYYZZZZ` |
| `a` | no | rechaza | 1 | q1 | `X` |
| `c` | no | rechaza | 0 | q0 | `c` |
| `ab` | no | rechaza | 2 | q2 | `XY` |
| `abcc` | no | rechaza | 7 | q5 | `XYZc` |
| `aabbc` | no | rechaza | 13 | q2 | `XXYYZ` |
| `acb` | no | rechaza | 1 | q1 | `Xcb` |
| `abcabc` | no | rechaza | 7 | q5 | `XYZabc` |
| `cba` | no | rechaza | 0 | q0 | `cba` |

Con las 13 cadenas la máquina se detuvo; la corrida más larga fue de 77 pasos.

![JFLAP, Input > Multiple Run: las 13 cadenas, con Accept o Reject](../../evidencias/practica10/jflap/anbncn/multiple.png)

*JFLAP, Input > Multiple Run: las 13 cadenas, con Accept o Reject.*

Lo que respondió JFLAP con cada cadena (resultado, pasos, estado y cinta finales) está en [`corridas.tsv`](../../evidencias/practica10/jflap/anbncn/corridas.tsv) y coincide con la tabla.

**Corrida aceptada: `aabbcc`** (23 pasos; termina en qf). Descripciones instantáneas (el estado se escribe antes del símbolo que lee la cabeza):

`q0 aabbcc` ⊢ `X q1 abbcc` ⊢ `Xa q1 bbcc` ⊢ `XaY q2 bcc` ⊢ `XaYb q2 cc` ⊢ `XaY q3 bZc` ⊢ `Xa q3 YbZc` ⊢ `X q3 aYbZc` ⊢ `q3 XaYbZc` ⊢ `X q0 aYbZc` ⊢ `XX q1 YbZc` ⊢ `XXY q1 bZc` ⊢ `XXYY q2 Zc` ⊢ `XXYYZ q2 c` ⊢ `XXYY q3 ZZ` ⊢ `XXY q3 YZZ` ⊢ `XX q3 YYZZ` ⊢ `X q3 XYYZZ` ⊢ `XX q0 YYZZ` ⊢ `XXY q4 YZZ` ⊢ `XXYY q4 ZZ` ⊢ `XXYYZ q5 Z` ⊢ `XXYYZZ q5 B` ⊢ `XXYYZZB qf B`

![JFLAP, Input > Step: la corrida de aabbcc termina en qf y es aceptada](../../evidencias/practica10/jflap/anbncn/paso-si.png)

*JFLAP, Input > Step: la corrida de aabbcc termina en qf y es aceptada.*

**Corrida rechazada: `aabbc`** (13 pasos; se detiene en q2 leyendo `B`, donde δ no está definida).

`q0 aabbc` ⊢ `X q1 abbc` ⊢ `Xa q1 bbc` ⊢ `XaY q2 bc` ⊢ `XaYb q2 c` ⊢ `XaY q3 bZ` ⊢ `Xa q3 YbZ` ⊢ `X q3 aYbZ` ⊢ `q3 XaYbZ` ⊢ `X q0 aYbZ` ⊢ `XX q1 YbZ` ⊢ `XXY q1 bZ` ⊢ `XXYY q2 Z` ⊢ `XXYYZ q2 B`

![JFLAP, Input > Step: la corrida de aabbc se detiene en q2 y es rechazada](../../evidencias/practica10/jflap/anbncn/paso-no.png)

*JFLAP, Input > Step: la corrida de aabbc se detiene en q2 y es rechazada.*

### 1.1.4. Por qué la máquina se detiene con toda entrada

Las 13 simulaciones solo muestran 13 casos; Σ* es infinito. La detención se justifica con un argumento que vale para cualquier w.

Sea n = |w|. Se define la **medida** μ = número de letras a, b y c que quedan sin marcar en la cinta.

1. **Ninguna transición aumenta μ.** Las únicas transiciones que cambian la cinta son δ(q0, a) = (q1, X, R),
   δ(q1, b) = (q2, Y, R) y δ(q2, c) = (q3, Z, L), y cada una sustituye una letra por una marca: μ baja en 1. Las
   demás reescriben el mismo símbolo que leen.
2. **Cada vuelta baja μ.** A q0 solo se llega desde q3 (y al inicio). Para ir de q0 a q0 la máquina tiene que
   pasar por δ(q0, a), que marca una a. Como al inicio μ = n y μ nunca es negativa, **hay a lo más n vueltas**.
3. **Cada vuelta es finita.** Dentro de una vuelta, q1 y q2 solo se mueven a la derecha y q3 solo a la izquierda.
   La máquina nunca escribe sobre un blanco, así que la parte no blanca de la cinta siempre mide n celdas: q1 y q2
   juntos dan a lo más n + 1 pasos antes de salirse al blanco (donde δ no está definida y la máquina se detiene),
   y q3 da a lo más n pasos antes de encontrar la X que dejó q0 en esa misma vuelta. Una vuelta completa cuesta,
   entonces, a lo más 2n + 2 pasos.
4. **El final es finito.** q4 y q5 solo se mueven a la derecha: a lo más n + 2 pasos.

En total, la máquina da a lo más n(2n + 2) + n + 2 ≤ **2(n + 1)² pasos** y se detiene. La cota no depende del
contenido de w, solo de su longitud: es una función de n, como pide el argumento.

**Comprobación (no sustituye al argumento).** `tests/test_practica10.py` ejecuta la máquina con todas las cadenas de Σ* de longitud ≤ 7 (3 280 cadenas): con todas se detiene dentro de la cota, y responde lo que dice la definición del lenguaje. Otra prueba comprueba el punto 2: μ es menor cada vez que la máquina vuelve a q0.

| Longitud n | Cadenas | Máximo de pasos observado | Cota del argumento |
|---|---|---|---|
| 0 | 1 | 1 | 2 |
| 1 | 3 | 1 | 8 |
| 2 | 9 | 2 | 18 |
| 3 | 27 | 8 | 32 |
| 4 | 81 | 9 | 50 |
| 5 | 243 | 13 | 72 |
| 6 | 729 | 23 | 98 |
| 7 | 2187 | 25 | 128 |

### 1.1.5. Por qué el problema es decidible

Falta ver que, al detenerse, responde bien. Después de k vueltas, la cinta tiene la forma XᵏaⁱYᵏbʲZᵏ⋯: en cada vuelta se marcan la primera a, la primera b y la primera c libres, en ese orden. La máquina solo llega a q4 cuando no quedan a, y q4 y q5 solo dejan pasar una cinta de la forma XᵏYᵏZᵏ con k ≥ 1; eso ocurre exactamente cuando w = aᵏbᵏcᵏ. El caso k = 0 lo acepta δ(q0, B). Cualquier otra cadena se queda sin transición antes de llegar a qf.

Entonces M acepta exactamente las cadenas de L₁ y **se detiene con toda entrada**: acepta las que pertenecen y rechaza las que no. Una máquina así es un *decididor* y el lenguaje que reconoce es *decidible* (Sipser, 2013, definición 3.6); Hopcroft, Motwani y Ullman (2007, §9.2.1) lo llaman *recursivo*. El problema de decisión es decidible porque existe este algoritmo, que siempre termina con la respuesta correcta.

### 1.1.6. Una variante que reconoce el mismo lenguaje pero no lo decide

La variante es la misma máquina con **una transición más**: **δ(q1, B) = (q1, B, R)**. En el decididor, q1 se detiene (y rechaza) si llega al blanco sin encontrar una b. La variante «sigue buscando»: al leer un blanco avanza a la derecha y se queda en q1. Es un descuido verosímil: quien diseña q1 piensa «avanza hasta encontrar la b» y olvida que la b puede no existir.

Definición completa: [`turing/practica10/anbncn-reconocedor.txt`](../../turing/practica10/anbncn-reconocedor.txt) (y `.jff`). Q, Σ, Γ, q0, B y F no cambian; en la tabla solo cambia la celda de q1 y B:

| δ | `a` | `b` | `c` | `X` | `Y` | `Z` | `B` |
|---|---|---|---|---|---|---|---|
| →q0 | (q1, X, R) | — | — | — | (q4, Y, R) | — | (qf, B, R) |
| q1 | (q1, a, R) | (q2, Y, R) | — | — | (q1, Y, R) | — | (q1, B, R) |
| q2 | — | (q2, b, R) | (q3, Z, L) | — | — | (q2, Z, R) | — |
| q3 | (q3, a, L) | (q3, b, L) | — | (q0, X, R) | (q3, Y, L) | (q3, Z, L) | — |
| q4 | — | — | — | — | (q4, Y, R) | (q5, Z, R) | — |
| q5 | — | — | — | — | — | (q5, Z, R) | (qf, B, R) |
| \*qf | — | — | — | — | — | — | — |

**Reconoce el mismo lenguaje.** La transición nueva solo se usa en una configuración en la que el decididor ya se había detenido para rechazar. Hasta ese momento las dos máquinas hacen exactamente lo mismo; así, toda cadena que el decididor acepta la acepta también la variante, con los mismos pasos. Y la transición nueva no lleva a la aceptación: se queda en q1 para siempre.

**No se detiene.** Una vez que q1 lee el primer blanco a la derecha de la entrada, todo lo que hay a la derecha de la cabeza es blanco. La única transición aplicable es δ(q1, B) = (q1, B, R), que deja a la máquina otra vez en q1 leyendo un blanco. Por inducción, en todos los pasos siguientes la máquina está en q1 leyendo B: nunca se detiene. Esto pasa con toda cadena en la que alguna a marcada se queda sin b: `a`, `aa`, `aaa`, `aabc`…

| Cadena | ¿Pertenece a L? | Resultado | Pasos | Estado final | Cinta final |
|---|---|---|---|---|---|
| `a` | no | no se detiene (se cortó a los 1000 pasos) | 1000 | q1 | `X` |
| `aa` | no | no se detiene (se cortó a los 1000 pasos) | 1000 | q1 | `Xa` |
| `aaa` | no | no se detiene (se cortó a los 1000 pasos) | 1000 | q1 | `Xaa` |
| `aabbcc` | sí | acepta | 23 | qf | `XXYYZZ` |
| `aabbc` | no | rechaza | 13 | q2 | `XXYYZ` |

Primeros pasos con `a`:

`q0 a` ⊢ `X q1 B` ⊢ `XB q1 B` ⊢ `XBB q1 B` ⊢ `XBBB q1 B` ⊢ `XBBBB q1 B` ⊢ `XBBBBB q1 B` ⊢ …

En el software, la corrida se cortó a los 100, a los 1 000 y a los 10 000 pasos, y en los tres casos la máquina seguía en q1 con la cabeza cada vez más lejos. Ningún número de pasos simulados permite distinguir, mirando solo la simulación, entre «no se detiene» y «todavía no se ha detenido»: por eso hace falta el argumento de arriba.

![JFLAP, Input > Step: los primeros pasos de la variante con la cadena a, que no pertenece al lenguaje](../../evidencias/practica10/jflap/anbncn-reconocedor/paso-ciclo.png)

*JFLAP, Input > Step: los primeros pasos de la variante con la cadena a, que no pertenece al lenguaje.*

**Lo que muestra la herramienta.**

Con *Input > Step*, JFLAP avanza una configuración cada vez que se pulsa *Step*. Después de 12 pulsaciones con `a`, la configuración seguía activa en q1: JFLAP no la marcó como aceptada ni como detenida, y la cabeza estaba cada vez más lejos de la entrada ([`paso-ciclo.tsv`](../../evidencias/practica10/jflap/anbncn-reconocedor/paso-ciclo.tsv)). Con el simulador de JFLAP, las corridas de `a`, `aa`, `aaa` se cortaron a los 1000 pasos y las 3 seguían en ejecución, en q1 ([`corridas.tsv`](../../evidencias/practica10/jflap/anbncn-reconocedor/corridas.tsv)). JFLAP no dice que la máquina no se detiene: solo sigue produciendo configuraciones mientras se le pida.

## 1.2. Problema 2: L₂ = {w ∈ {(, )}* : los paréntesis de w están balanceados}

**Problema de decisión.** Dada w ∈ {(, )}*, ¿todo prefijo de w tiene al menos tantos «(» como «)» y en total hay los mismos? El lenguaje asociado es L₂ = {w ∈ {(, )}* : los paréntesis de w están balanceados}. Sale del ejercicio 406 de la Lista 7; la máquina es la que se construyó en la Práctica 8 ([`turing/practica8/L7-406.jff`](../../turing/practica8/L7-406.jff)), ejecutada ahora en JFLAP 7.1.

### 1.2.1. La máquina

M = (Q, Σ, Γ, δ, q0, B, F), con:

* Q = {q0, q1, q2, qf}
* Σ = {(, )}
* Γ = {(, ), X, B}
* q0 = q0
* B = B (el blanco: está en Γ y no en Σ)
* F = {qf}
* δ: la tabla siguiente (8 transiciones). Una celda (p, Y, D) significa δ(q, X) = (p, Y, D): pasar al estado p, escribir Y y mover la cabeza a la izquierda (L) o a la derecha (R). Una celda «—» significa que δ no está definida: la máquina se detiene.

| δ | `(` | `)` | `X` | `B` |
|---|---|---|---|---|
| →q0 | (q0, (, R) | (q1, X, L) | (q0, X, R) | (q2, B, L) |
| q1 | (q0, X, R) | — | (q1, X, L) | — |
| q2 | — | — | (q2, X, L) | (qf, B, R) |
| \*qf | — | — | — | — |

(→ señala el estado inicial y \* los de aceptación.) La misma definición está, como texto, en [`turing/practica10/parentesis.txt`](../../turing/practica10/parentesis.txt), y en el formato de JFLAP en [`parentesis.jff`](../../turing/practica10/parentesis.jff).

Diagrama de estados (cada flecha: símbolo leído / símbolo escrito, movimiento):

```mermaid
flowchart LR
    inicio(( )) --> s0
    s0(("q0"))
    s1(("q1"))
    s2(("q2"))
    s3((("qf")))
    s0 -- "( / (, R<br/>X / X, R" --> s0
    s0 -- ") / X, L" --> s1
    s0 -- "B / B, L" --> s2
    s1 -- "X / X, L" --> s1
    s1 -- "( / X, R" --> s0
    s2 -- "X / X, L" --> s2
    s2 -- "B / B, R" --> s3
```

![La máquina en el editor de JFLAP 7.1 (L₂ = {w ∈ {(, )}* : los paréntesis de w están balanceados})](../../evidencias/practica10/jflap/parentesis/diagrama.png)

*La máquina en el editor de JFLAP 7.1 (L₂ = {w ∈ {(, )}* : los paréntesis de w están balanceados}).*

### 1.2.2. Estados, transiciones, aceptación y rechazo

| Estado | Qué significa estar en él | Qué hace |
|---|---|---|
| q0 | Busca hacia la derecha el primer «)» sin marcar. | Salta los `(` y las `X`; marca el `)` con X y sale a buscar su pareja. Con `B` ya no hay «)» y pasa a la comprobación final. |
| q1 | Busca hacia la izquierda el «(» sin marcar más cercano, que es la pareja del «)» recién marcado. | Salta las `X`; marca el `(` con X y vuelve a q0. |
| q2 | Comprobación final: recorre la cinta hacia la izquierda. | Solo admite `X`; con `B` acepta. |
| qf | Aceptación. | No tiene transiciones: la máquina se detiene. |

**Aceptación.** La máquina acepta cuando entra en qf. De qf no sale ninguna transición, así que al aceptar se detiene.

**Rechazo.** No hay estado de rechazo: la máquina **rechaza cuando se detiene en un estado que no es qf**. Hay dos motivos, uno por cada celda «—» alcanzable:

* δ(q1, B): q1 llegó al blanco de la izquierda sin encontrar un «(» libre. El «)» recién marcado no tiene pareja (se cierra un paréntesis que no se abrió).
* δ(q2, `(`): en la comprobación final queda un «(» sin marcar (se abrió un paréntesis que no se cerró).

Las otras celdas vacías (δ(q1, `)`) y δ(q2, `)`)) no se alcanzan nunca: a la izquierda de la cabeza de q1 y de q2 ya no quedan «)» sin marcar.

### 1.2.3. Simulaciones

Se simularon 6 cadenas que la máquina acepta y 7 que rechaza. Casos límite: λ es la cadena balanceada más corta y `()` la siguiente; `(` y `)` son las más cortas fuera del lenguaje; `(()` y `())` fallan por un solo paréntesis; `)(` tiene las mismas cantidades en un orden incorrecto; `())()` y `(()))(` cierran un paréntesis que no se abrió, a la mitad de la cadena.

| Cadena | ¿Pertenece a L? | Resultado | Pasos | Estado final | Cinta final |
|---|---|---|---|---|---|
| λ | sí | acepta | 2 | qf | (en blanco) |
| `()` | sí | acepta | 8 | qf | `XX` |
| `()()` | sí | acepta | 14 | qf | `XXXX` |
| `(())` | sí | acepta | 18 | qf | `XXXX` |
| `(()())` | sí | acepta | 28 | qf | `XXXXXX` |
| `()((()))` | sí | acepta | 38 | qf | `XXXXXXXX` |
| `(` | no | rechaza | 2 | q2 | `(` |
| `)` | no | rechaza | 1 | q1 | `X` |
| `(()` | no | rechaza | 8 | q2 | `(XX` |
| `())` | no | rechaza | 7 | q1 | `XXX` |
| `)(` | no | rechaza | 1 | q1 | `X(` |
| `())()` | no | rechaza | 7 | q1 | `XXX()` |
| `(()))(` | no | rechaza | 17 | q1 | `XXXXX(` |

Con las 13 cadenas la máquina se detuvo; la corrida más larga fue de 38 pasos.

![JFLAP, Input > Multiple Run: las 13 cadenas, con Accept o Reject](../../evidencias/practica10/jflap/parentesis/multiple.png)

*JFLAP, Input > Multiple Run: las 13 cadenas, con Accept o Reject.*

Lo que respondió JFLAP con cada cadena (resultado, pasos, estado y cinta finales) está en [`corridas.tsv`](../../evidencias/practica10/jflap/parentesis/corridas.tsv) y coincide con la tabla.

**Corrida aceptada: `(())`** (18 pasos; termina en qf). Descripciones instantáneas (el estado se escribe antes del símbolo que lee la cabeza):

`q0 (())` ⊢ `( q0 ())` ⊢ `(( q0 ))` ⊢ `( q1 (X)` ⊢ `(X q0 X)` ⊢ `(XX q0 )` ⊢ `(X q1 XX` ⊢ `( q1 XXX` ⊢ `q1 (XXX` ⊢ `X q0 XXX` ⊢ `XX q0 XX` ⊢ `XXX q0 X` ⊢ `XXXX q0 B` ⊢ `XXX q2 X` ⊢ `XX q2 XX` ⊢ `X q2 XXX` ⊢ `q2 XXXX` ⊢ `q2 BXXXX` ⊢ `qf XXXX`

![JFLAP, Input > Step: la corrida de (()) termina en qf y es aceptada](../../evidencias/practica10/jflap/parentesis/paso-si.png)

*JFLAP, Input > Step: la corrida de (()) termina en qf y es aceptada.*

**Corrida rechazada: `(()`** (8 pasos; se detiene en q2 leyendo `(`, donde δ no está definida).

`q0 (()` ⊢ `( q0 ()` ⊢ `(( q0 )` ⊢ `( q1 (X` ⊢ `(X q0 X` ⊢ `(XX q0 B` ⊢ `(X q2 X` ⊢ `( q2 XX` ⊢ `q2 (XX`

![JFLAP, Input > Step: la corrida de (() se detiene en q2 y es rechazada](../../evidencias/practica10/jflap/parentesis/paso-no.png)

*JFLAP, Input > Step: la corrida de (() se detiene en q2 y es rechazada.*

### 1.2.4. Por qué la máquina se detiene con toda entrada

Las 13 simulaciones solo muestran 13 casos; Σ* es infinito. La detención se justifica con un argumento que vale para cualquier w.

Sea n = |w|. Se define la **medida** μ = número de paréntesis («(» y «)») que quedan sin marcar en la cinta.

1. **Ninguna transición aumenta μ.** Las únicas transiciones que cambian la cinta son δ(q0, `)`) = (q1, X, L) y
   δ(q1, `(`) = (q0, X, R), y cada una sustituye un paréntesis por una X: μ baja en 1.
2. **Cada vuelta baja μ.** De q0 solo se sale a q1 marcando un «)», y de q1 solo se vuelve a q0 marcando un «(».
   Una vuelta q0 → q1 → q0 baja μ en 2. Como al inicio μ = n, **hay a lo más n/2 vueltas completas** (y a lo más
   n salidas de q0 hacia q1).
3. **Cada tramo es finito.** q0 solo se mueve a la derecha y q1 solo a la izquierda. La máquina nunca escribe
   sobre un blanco, así que la parte no blanca de la cinta siempre mide n celdas: cada tramo de q0 dura a lo más
   n + 1 pasos (llega al blanco de la derecha) y cada tramo de q1 a lo más n + 1 pasos (llega al blanco de la
   izquierda, donde δ no está definida y la máquina se detiene).
4. **El final es finito.** q2 solo se mueve a la izquierda: a lo más n + 2 pasos.

En total, la máquina da a lo más n(2n + 2) + 2n + 4 ≤ **2(n + 2)² pasos** y se detiene. La cota depende solo de
la longitud de la entrada.

**Comprobación (no sustituye al argumento).** `tests/test_practica10.py` ejecuta la máquina con todas las cadenas de Σ* de longitud ≤ 10 (2 047 cadenas): con todas se detiene dentro de la cota, y responde lo que dice la definición del lenguaje. Otra prueba comprueba el punto 2: μ es menor cada vez que la máquina vuelve a q0.

| Longitud n | Cadenas | Máximo de pasos observado | Cota del argumento |
|---|---|---|---|
| 0 | 1 | 2 | 8 |
| 1 | 2 | 2 | 18 |
| 2 | 4 | 8 | 32 |
| 3 | 8 | 8 | 50 |
| 4 | 16 | 18 | 72 |
| 5 | 32 | 18 | 98 |
| 6 | 64 | 32 | 128 |
| 7 | 128 | 32 | 162 |
| 8 | 256 | 50 | 200 |
| 9 | 512 | 50 | 242 |
| 10 | 1024 | 72 | 288 |

### 1.2.5. Por qué el problema es decidible

Falta ver que, al detenerse, responde bien. q0 siempre marca el «)» libre más a la izquierda, y q1 lo empareja con el «(» libre más cercano a su izquierda, que es la pareja que le corresponde en una cadena balanceada. Si algún «)» no encuentra pareja, hay un prefijo con más «)» que «(» y la máquina rechaza en q1. Si todos los «)» encuentran pareja, w es balanceada exactamente cuando no sobra ningún «(», que es lo que comprueba q2.

Entonces M acepta exactamente las cadenas de L₂ y **se detiene con toda entrada**: acepta las que pertenecen y rechaza las que no. Una máquina así es un *decididor* y el lenguaje que reconoce es *decidible* (Sipser, 2013, definición 3.6); Hopcroft, Motwani y Ullman (2007, §9.2.1) lo llaman *recursivo*. El problema de decisión es decidible porque existe este algoritmo, que siempre termina con la respuesta correcta.

### 1.2.6. Una variante que reconoce el mismo lenguaje pero no lo decide

La variante es la misma máquina con **una transición más**: **δ(q1, B) = (q1, B, L)**. En el decididor, q1 se detiene (y rechaza) si llega al blanco de la izquierda sin encontrar un «(» libre. La variante sigue buscando hacia la izquierda sin fin.

Definición completa: [`turing/practica10/parentesis-reconocedor.txt`](../../turing/practica10/parentesis-reconocedor.txt) (y `.jff`). Q, Σ, Γ, q0, B y F no cambian; en la tabla solo cambia la celda de q1 y B:

| δ | `(` | `)` | `X` | `B` |
|---|---|---|---|---|
| →q0 | (q0, (, R) | (q1, X, L) | (q0, X, R) | (q2, B, L) |
| q1 | (q0, X, R) | — | (q1, X, L) | (q1, B, L) |
| q2 | — | — | (q2, X, L) | (qf, B, R) |
| \*qf | — | — | — | — |

**Reconoce el mismo lenguaje.** La transición nueva solo se usa en una configuración en la que el decididor ya se había detenido para rechazar. Hasta ese momento las dos máquinas hacen exactamente lo mismo; así, toda cadena que el decididor acepta la acepta también la variante, con los mismos pasos. Y la transición nueva no lleva a la aceptación: se queda en q1 para siempre.

**No se detiene.** Cuando q1 lee el blanco que está a la izquierda de la entrada, todo lo que hay a la izquierda de la cabeza es blanco. La única transición aplicable es δ(q1, B) = (q1, B, L), que deja a la máquina en q1 leyendo otro blanco. Por inducción, la máquina nunca se detiene. Esto pasa con toda cadena en la que algún «)» no tiene pareja: `)`, `())`, `)(`, `())()`…

| Cadena | ¿Pertenece a L? | Resultado | Pasos | Estado final | Cinta final |
|---|---|---|---|---|---|
| `)` | no | no se detiene (se cortó a los 1000 pasos) | 1000 | q1 | `X` |
| `())` | no | no se detiene (se cortó a los 1000 pasos) | 1000 | q1 | `XXX` |
| `)(` | no | no se detiene (se cortó a los 1000 pasos) | 1000 | q1 | `X(` |
| `(())` | sí | acepta | 18 | qf | `XXXX` |
| `(()` | no | rechaza | 8 | q2 | `(XX` |

Primeros pasos con `)`:

`q0 )` ⊢ `q1 BX` ⊢ `q1 BBX` ⊢ `q1 BBBX` ⊢ `q1 BBBBX` ⊢ `q1 BBBBBX` ⊢ `q1 BBBBBBX` ⊢ …

En el software, la corrida se cortó a los 100, a los 1 000 y a los 10 000 pasos, y en los tres casos la máquina seguía en q1 con la cabeza cada vez más lejos. Ningún número de pasos simulados permite distinguir, mirando solo la simulación, entre «no se detiene» y «todavía no se ha detenido»: por eso hace falta el argumento de arriba.

![JFLAP, Input > Step: los primeros pasos de la variante con la cadena ), que no pertenece al lenguaje](../../evidencias/practica10/jflap/parentesis-reconocedor/paso-ciclo.png)

*JFLAP, Input > Step: los primeros pasos de la variante con la cadena ), que no pertenece al lenguaje.*

**Lo que muestra la herramienta.**

Con *Input > Step*, JFLAP avanza una configuración cada vez que se pulsa *Step*. Después de 12 pulsaciones con `)`, la configuración seguía activa en q1: JFLAP no la marcó como aceptada ni como detenida, y la cabeza estaba cada vez más lejos de la entrada ([`paso-ciclo.tsv`](../../evidencias/practica10/jflap/parentesis-reconocedor/paso-ciclo.tsv)). Con el simulador de JFLAP, las corridas de `)`, `())`, `)(` se cortaron a los 1000 pasos y las 3 seguían en ejecución, en q1 ([`corridas.tsv`](../../evidencias/practica10/jflap/parentesis-reconocedor/corridas.tsv)). JFLAP no dice que la máquina no se detiene: solo sigue produciendo configuraciones mientras se le pida.

## 1.3. Reconocer y decidir

| | Con w ∈ L | Con w ∉ L |
|---|---|---|
| M **reconoce** L | se detiene y acepta | rechaza **o no se detiene** |
| M **decide** L | se detiene y acepta | se detiene y rechaza |

* El lenguaje de una máquina es el conjunto de cadenas que **acepta**. Las cuatro máquinas de este ejercicio tienen, por parejas, el mismo lenguaje: el decididor y su variante aceptan exactamente las mismas cadenas.
* La diferencia está en las cadenas que **no** pertenecen. El decididor siempre contesta «no». La variante a veces contesta «no» y a veces no contesta: quien la usa no puede saber, después de esperar cualquier cantidad de pasos, si la respuesta va a ser «sí» o si nunca va a llegar.
* Un lenguaje es **reconocible** (recursivamente enumerable) si alguna máquina lo reconoce, y **decidible** (recursivo) si alguna máquina lo decide. Todo lenguaje decidible es reconocible. L₁ y L₂ son decidibles **aunque** existan máquinas que los reconocen sin decidirlos: basta con que exista *un* decididor. La variante muestra que «no detenerse» puede ser un defecto de la máquina y no del problema.
* Lo contrario no siempre tiene arreglo. El lenguaje A_MT = {⟨M, w⟩ : M acepta w} es reconocible (lo reconoce la máquina universal de la Práctica 9) pero no es decidible (Sipser, 2013, teorema 4.11): ninguna máquina que lo reconozca puede detenerse con todas las entradas. Ahí «no detenerse» es inevitable.
* Una simulación, en JFLAP o en cualquier otra herramienta, puede **confirmar** una aceptación o un rechazo (basta ver que la máquina se detiene), pero **no puede confirmar** que una máquina no se detiene: solo muestra que no se ha detenido todavía. La detención con toda entrada se demuestra con un argumento, como la medida μ de las secciones 1.1.4 y 1.2.4; la no detención, con un invariante, como el de las secciones 1.1.6 y 1.2.6.

## Referencias

Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and computation* (3.ª ed.). Pearson Addison-Wesley.

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

La lista completa está en la [bibliografía](../bibliografia.md).
