# Práctica 8 · Ejercicio 1. Máquinas de Turing en JFLAP

[← Volver al índice](../../README.md)

Se resuelven los ejercicios 393 a 408 de la Lista 7: catorce máquinas de una cinta (393 a 406) y dos multicinta
(407 y 408). Se sigue la notación de Hopcroft, Motwani y Ullman (2007, cap. 8): una máquina de Turing es
M = (Q, Σ, Γ, δ, q0, B, F); el blanco B pertenece a Γ pero no a Σ, y la cabeza comienza sobre el primer símbolo de
la entrada.

Las máquinas están en [`turing/practica8/`](../../turing/practica8/) en el formato `.jff` de JFLAP 7.1 y se abren
con *File > Open* (JFLAP pregunta el tipo: *Standard Turing Machine*). Las capturas son de la ventana de JFLAP y
están en [`evidencias/practica8/jflap/`](../../evidencias/practica8/jflap/), una carpeta por máquina con:

| Archivo | Contenido |
|---|---|
| `diagrama.png` | La máquina en el editor |
| `multiple.png` y `resultado.tsv` | *Input > Multiple Run* (o *Multiple Run (Transducer)* si la máquina calcula una función) con todas las cadenas, y las columnas *Output* y *Result* leídas de esa tabla |
| `corridas.tsv` | Cada cadena recorrida con el simulador de JFLAP hasta que se detiene: resultado, número de pasos, estado y contenido final de cada cinta |
| `paso-si.png`, `paso-no.png` y sus `.tsv` | *Input > Step* con una cadena aceptada y una rechazada: la vista de cada pulsación de *Step* y la configuración (estado, cinta y posición de la cabeza) que JFLAP muestra en cada una. En las máquinas que generan cadenas, `paso-gen` |

Para no repetir a mano los mismos clics en las 16 máquinas, las transiciones se escriben una vez en
[`herramientas/practica8_catalogo.py`](../../herramientas/practica8_catalogo.py), que genera los `.jff`, y
[`herramientas/JflapTuring.java`](../../herramientas/JflapTuring.java) abre cada uno en la ventana de JFLAP, elige
las opciones del menú y guarda las capturas; se ejecuta con `python herramientas/practica8_jflap.py`. Este
documento lo escribe `herramientas/practica8_documentos.py` a partir de esos resultados.

## Convenciones

* **Etiqueta de una transición.** JFLAP la escribe `lee ; escribe , movimiento`; en las tablas y en el software
  se escribe `lee / escribe, movimiento`, y δ(q, X) = (p, Y, D) en el texto.
* **Blanco.** En los documentos y en el software es `B`; JFLAP lo dibuja como `□` y en el archivo `.jff` es el
  elemento vacío (`<read/>`).
* **Aceptación y detención.** Como en HMU §8.2.5 y en JFLAP, la máquina se detiene al entrar en un estado de
  aceptación (de ellos no sale ninguna transición) y también cuando δ no está definida. **Acepta** si se
  detiene en un estado de F y **rechaza** si se detiene en otro. No hay un estado de rechazo explícito: rechazar
  es quedarse sin transición.
* **Descripción instantánea.** X₁ ⋯ Xᵢ₋₁ q Xᵢ ⋯ Xₙ: el estado se escribe justo antes del símbolo que lee la
  cabeza, y la cinta se muestra desde el primer símbolo no blanco (o la cabeza, si está más a la izquierda)
  hasta el último (o la cabeza). ⊢ separa un paso del siguiente.
* **Máquinas que calculan una función.** Terminan en un estado de aceptación con la cabeza sobre el primer
  símbolo del resultado, que es como *Multiple Run (Transducer)* lee la salida (desde la cabeza hasta el primer
  blanco). Una entrada mal formada se rechaza.
* **Máquinas que generan cadenas.** Empiezan con la cinta en blanco, escriben las cadenas una tras otra
  separadas por `#` y no se detienen. Se muestran después de los pasos suficientes para ver las primeras.
* **ℕ = {0, 1, 2, …}**, como en las prácticas anteriores.

### El movimiento S

JFLAP admite un tercer movimiento, `S` (*stay*), que deja la cabeza en su lugar. **Las catorce máquinas de una
cinta solo usan `L` y `R`**, como en la definición de HMU, así que se pueden capturar en el software sin cambios.
Cuando conviene «escribir sin moverse» se obtiene el mismo efecto con dos pasos: la transición
δ(q, X) = (p, Y, S) se sustituye por δ(q, X) = (p′, Y, R) y, para **todo** símbolo Z de Γ, δ(p′, Z) = (p, Z, L),
donde p′ es un estado nuevo. La cabeza da un paso a la derecha y regresa sin modificar la celda que visita, de
modo que al llegar a p la cinta y la cabeza están exactamente como las habría dejado S. El costo es un estado y
un paso más por cada uso. Por ejemplo, la 401 termina con δ(q1, B) = (q4, 1, L) y δ(q4, B) = (qf, B, R): escribe
el residuo, se aparta y regresa, en lugar de usar S. El software hace esta sustitución automáticamente al
importar un `.jff` que use S (`sin_estacionarios` en `src/turing.py`).

Las dos máquinas **multicinta** sí usan S: con varias cabezas es normal que una avance mientras otra espera
(HMU §8.4.1 lo incluye en la definición de la máquina multicinta). El mismo truco lo elimina, cinta por cinta, a
cambio de más estados.

### Nota sobre las máquinas multicinta en JFLAP 7.1

Al probar la máquina de dos cintas (408), la tabla de *Input > Multiple Run* marcó `abab` como **Accept**, aunque
la cadena no pertenece al lenguaje. Recorrida con *Input > Step*, la misma cadena en la misma máquina se detiene
en q1 sin aceptar, que es lo correcto (la captura está en la sección de la 408). La diferencia es un defecto de
JFLAP 7.1: con más de una cinta, su simulador agrega una configuración a la lista de resultados por cada cinta, y
todas comparten las mismas cintas; la vista *Step* las muestra como una sola, pero *Multiple Run* las sigue por
separado y aplica cada transición varias veces sobre las mismas cintas. Por eso, en las máquinas 407 y 408 el
resultado que se compara con el software es el de *Step* (`corridas.tsv`), y la tabla de *Multiple Run* se
conserva solo como evidencia del defecto. En las máquinas de una cinta, *Multiple Run* y *Step* coinciden
siempre.

## Resumen

| Máquina | Ejercicio | Qué hace | Cintas | Estados | Transiciones | Cadenas probadas | ¿Se detiene siempre? | JFLAP = software |
|---|---|---|---|---|---|---|---|---|
| [L7-393](#l7-393--ejercicio-393) | 393 | L = {w ∈ {0,1}* : w tiene la misma cantidad de 0 que de 1} | 1 | 5 | 14 | 12 | sí | sí |
| [L7-394](#l7-394--ejercicio-394) | 394 | L = {w ∈ {0,1}* : w tiene n ceros y n + 1 unos, n ≥ 0} | 1 | 7 | 18 | 13 | sí | sí |
| [L7-395](#l7-395--ejercicio-395) | 395 | L = {aⁿbⁿcⁿ : n ≥ 0} | 1 | 7 | 18 | 12 | sí | sí |
| [L7-396](#l7-396--ejercicio-396) | 396 | f(n) = n + 100₂ (n + 4), con n en binario | 1 | 6 | 14 | 8 | sí | sí |
| [L7-397](#l7-397--ejercicio-397) | 397 | f(n) = n + 11₂ (n + 3), con n en binario | 1 | 7 | 17 | 7 | sí | sí |
| [L7-398](#l7-398--ejercicio-398) | 398 | f(w) = ww′, con w ∈ {0,1}* y w′ la reversa de w | 1 | 8 | 30 | 6 | sí | sí |
| [L7-399](#l7-399--ejercicio-399) | 399 | Convierte n en unario (1ⁿ) a binario | 1 | 7 | 20 | 7 | sí | sí |
| [L7-400](#l7-400--ejercicio-400) | 400 | f(w) = wᴿ, con w ∈ {a,b}* | 1 | 8 | 23 | 6 | sí | sí |
| [L7-401](#l7-401--ejercicio-401) | 401 | f(1ⁿ) = n mod 3, con n ≥ 1 en unario; el residuo queda como un dígito | 1 | 6 | 8 | 8 | sí | sí |
| [L7-402](#l7-402--ejercicio-402) | 402 | Genera L = {a²ⁱ : i ≥ 1}: escribe aa#aaaa#aaaaaa#… | 1 | 7 | 16 | 1 | no (genera cadenas) | sí |
| [L7-403](#l7-403--ejercicio-403) | 403 | Genera {0,1}* en orden canónico: escribe #0#1#00#01#10#11#… | 1 | 9 | 31 | 1 | no (genera cadenas) | sí |
| [L7-404](#l7-404--ejercicio-404) | 404 | Máquina dada: cambia por 0 los unos primero, tercero, quinto, … | 1 | 3 | 6 | 7 | sí | sí |
| [L7-405](#l7-405--ejercicio-405) | 405 | f(1ᵐ+1ⁿ) = 1ᵐ⁺ⁿ: suma en unario | 1 | 5 | 7 | 9 | sí | sí |
| [L7-406](#l7-406--ejercicio-406) | 406 | L = cadenas de paréntesis balanceados | 1 | 4 | 8 | 12 | sí | sí |
| [L7-407](#l7-407--ejercicio-407) | 407 | f(1ᵐ*1ⁿ) = 1ᵐⁿ: multiplicación en unario, con tres cintas | 3 | 4 | 10 | 11 | sí | sí |
| [L7-408](#l7-408--ejercicio-408) | 408 | L = {aⁱbaⁱ : i ≥ 0}, con dos cintas | 2 | 3 | 4 | 13 | sí | sí |

## L7-393 · Ejercicio 393

> Diseñe una Máquina de Turing que detecte los números binarios con la misma cantidad de 0's que de 1's.

**Qué hace:** L = {w ∈ {0,1}* : w tiene la misma cantidad de 0 que de 1}.

**Idea del procedimiento.** Se emparejan los símbolos de dos en dos. En q0 la cabeza avanza sobre las X hasta el primer símbolo sin marcar y lo marca con X: si era un 0 busca hacia la derecha un 1 (q1) y si era un 1 busca un 0 (q2). Al encontrar la pareja la marca también y regresa al extremo izquierdo (q3). Si en q0 ya no queda nada sin marcar (se llega a B), había tantos ceros como unos y se acepta. Si a un símbolo le falta pareja, q1 o q2 llegan a B, donde δ no está definida, y la máquina se detiene sin aceptar.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, qf, q3} |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de cinta Γ | {0, 1, X, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 0 | 1 | X | B |
|---|---|---|---|---|
| →q0 | (q1, X, R) | (q2, X, R) | (q0, X, R) | (qf, B, R) |
| q1 | (q1, 0, R) | (q3, X, L) | (q1, X, R) | — |
| q2 | (q3, X, L) | (q2, 1, R) | (q2, X, R) | — |
| *qf | — | — | — | — |
| q3 | (q3, 0, L) | (q3, 1, L) | (q3, X, L) | (q0, B, R) |

Archivo: [`turing/practica8/L7-393.jff`](../../turing/practica8/L7-393.jff)

![L7-393 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-393/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `ejecutar` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software | Pasos |
|---|---|---|---|---|
| `λ` | sí | Accept | acepta | 1 |
| `01` | sí | Accept | acepta | 7 |
| `10` | sí | Accept | acepta | 7 |
| `0011` | sí | Accept | acepta | 19 |
| `0110` | sí | Accept | acepta | 17 |
| `100110` | sí | Accept | acepta | 31 |
| `0` | no | Reject | rechaza | 1 |
| `1` | no | Reject | rechaza | 1 |
| `00` | no | Reject | rechaza | 2 |
| `011` | no | Reject | rechaza | 7 |
| `0010` | no | Reject | rechaza | 10 |
| `11010` | no | Reject | rechaza | 21 |

![Multiple Run de L7-393](../../evidencias/practica8/jflap/L7-393/multiple.png)

**Descripciones instantáneas de la cadena aceptada `10`** (7 pasos):

`q0 10 ⊢ X q2 0 ⊢ q3 XX ⊢ q3 BXX ⊢ q0 XX ⊢ X q0 X ⊢ XX q0 B ⊢ XXB qf B`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 10 en L7-393](../../evidencias/practica8/jflap/L7-393/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-393/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `011`** (7 pasos):

`q0 011 ⊢ X q1 11 ⊢ q3 XX1 ⊢ q3 BXX1 ⊢ q0 XX1 ⊢ X q0 X1 ⊢ XX q0 1 ⊢ XXX q2 B`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 011 en L7-393](../../evidencias/practica8/jflap/L7-393/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-393/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí. En cada vuelta (q0 → q1 o q2 → q3 → q0) se marcan dos símbolos más y las marcas nunca se quitan; entre dos marcas la cabeza solo recorre la cinta en un sentido. Con una entrada de longitud n hay a lo más n/2 vueltas. El lenguaje es **recursivo**.

## L7-394 · Ejercicio 394

> Diseñe una Máquina de Turing que detecte los números binarios con n 0's y n + 1 1's, para algún número natural n.

**Qué hace:** L = {w ∈ {0,1}* : w tiene n ceros y n + 1 unos, n ≥ 0}.

El enunciado no fija el orden de los símbolos, así que se toma, como en el 393, cualquier cadena binaria con un 1 más que ceros.

**Idea del procedimiento.** Primero se aparta el 1 que sobra: q0 avanza sobre los ceros hasta el primer 1, lo marca con X y q1 regresa al inicio. Lo que queda debe tener tantos ceros como unos, y eso se comprueba con la máquina del 393 (q2 a q5 hacen el papel de q0 a q3). Si la cadena no tiene ningún 1, q0 llega a B y la máquina se detiene sin aceptar.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3, q4, qf, q5} |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de cinta Γ | {0, 1, X, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 0 | 1 | X | B |
|---|---|---|---|---|
| →q0 | (q0, 0, R) | (q1, X, L) | — | — |
| q1 | (q1, 0, L) | — | — | (q2, B, R) |
| q2 | (q3, X, R) | (q4, X, R) | (q2, X, R) | (qf, B, R) |
| q3 | (q3, 0, R) | (q5, X, L) | (q3, X, R) | — |
| q4 | (q5, X, L) | (q4, 1, R) | (q4, X, R) | — |
| *qf | — | — | — | — |
| q5 | (q5, 0, L) | (q5, 1, L) | (q5, X, L) | (q2, B, R) |

Archivo: [`turing/practica8/L7-394.jff`](../../turing/practica8/L7-394.jff)

![L7-394 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-394/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `ejecutar` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software | Pasos |
|---|---|---|---|---|
| `1` | sí | Accept | acepta | 4 |
| `011` | sí | Accept | acepta | 14 |
| `101` | sí | Accept | acepta | 12 |
| `110` | sí | Accept | acepta | 12 |
| `01011` | sí | Accept | acepta | 28 |
| `11100` | sí | Accept | acepta | 26 |
| `λ` | no | Reject | rechaza | 0 |
| `0` | no | Reject | rechaza | 1 |
| `01` | no | Reject | rechaza | 6 |
| `11` | no | Reject | rechaza | 4 |
| `0011` | no | Reject | rechaza | 18 |
| `0111` | no | Reject | rechaza | 14 |
| `1101` | no | Reject | rechaza | 12 |

![Multiple Run de L7-394](../../evidencias/practica8/jflap/L7-394/multiple.png)

**Descripciones instantáneas de la cadena aceptada `101`** (12 pasos):

`q0 101 ⊢ q1 BX01 ⊢ q2 X01 ⊢ X q2 01 ⊢ XX q3 1 ⊢ X q5 XX ⊢ q5 XXX ⊢ q5 BXXX ⊢ q2 XXX ⊢ X q2 XX ⊢ XX q2 X ⊢ XXX q2 B ⊢ XXXB qf B`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 101 en L7-394](../../evidencias/practica8/jflap/L7-394/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-394/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `0011`** (18 pasos):

`q0 0011 ⊢ 0 q0 011 ⊢ 00 q0 11 ⊢ 0 q1 0X1 ⊢ q1 00X1 ⊢ q1 B00X1 ⊢ q2 00X1 ⊢ X q3 0X1 ⊢ X0 q3 X1 ⊢ X0X q3 1 ⊢ X0 q5 XX ⊢ X q5 0XX ⊢ q5 X0XX ⊢ q5 BX0XX ⊢ q2 X0XX ⊢ X q2 0XX ⊢ XX q3 XX ⊢ XXX q3 X ⊢ XXXX q3 B`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 0011 en L7-394](../../evidencias/practica8/jflap/L7-394/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-394/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí. q0 y q1 recorren la entrada una vez y lo demás es la máquina del 393, que siempre se detiene. El lenguaje es **recursivo**.

## L7-395 · Ejercicio 395

> Diseñe una Máquina de Turing que detecte las palabras de la forma aⁿbⁿcⁿ para algún número natural n.

**Qué hace:** L = {aⁿbⁿcⁿ : n ≥ 0}.

Se toma ℕ = {0, 1, 2, …}, así que λ pertenece al lenguaje.

**Idea del procedimiento.** En cada vuelta se marca una a con X, la primera b con Y y la primera c con Z (q0, q1 y q2), y q3 regresa hasta la última X. Cuando en q0 ya no quedan a (se lee Y), q4 y q5 comprueban que lo que sigue sean solo Y y después solo Z hasta el blanco: así no sobran b ni c y el orden es el correcto. Con la cadena vacía q0 lee B y acepta de inmediato (n = 0).

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q4, qf, q2, q3, q5} |
| Alfabeto de entrada Σ | {a, b, c} |
| Alfabeto de cinta Γ | {a, b, c, X, Y, Z, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | a | b | c | X | Y | Z | B |
|---|---|---|---|---|---|---|---|
| →q0 | (q1, X, R) | — | — | — | (q4, Y, R) | — | (qf, B, R) |
| q1 | (q1, a, R) | (q2, Y, R) | — | — | (q1, Y, R) | — | — |
| q4 | — | — | — | — | (q4, Y, R) | (q5, Z, R) | — |
| *qf | — | — | — | — | — | — | — |
| q2 | — | (q2, b, R) | (q3, Z, L) | — | — | (q2, Z, R) | — |
| q3 | (q3, a, L) | (q3, b, L) | — | (q0, X, R) | (q3, Y, L) | (q3, Z, L) | — |
| q5 | — | — | — | — | — | (q5, Z, R) | (qf, B, R) |

Archivo: [`turing/practica8/L7-395.jff`](../../turing/practica8/L7-395.jff)

![L7-395 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-395/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `ejecutar` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software | Pasos |
|---|---|---|---|---|
| `λ` | sí | Accept | acepta | 1 |
| `abc` | sí | Accept | acepta | 8 |
| `aabbcc` | sí | Accept | acepta | 23 |
| `aaabbbccc` | sí | Accept | acepta | 46 |
| `aaaabbbbcccc` | sí | Accept | acepta | 77 |
| `a` | no | Reject | rechaza | 1 |
| `ab` | no | Reject | rechaza | 2 |
| `abcc` | no | Reject | rechaza | 7 |
| `aabbc` | no | Reject | rechaza | 13 |
| `acb` | no | Reject | rechaza | 1 |
| `abcabc` | no | Reject | rechaza | 7 |
| `cba` | no | Reject | rechaza | 0 |

![Multiple Run de L7-395](../../evidencias/practica8/jflap/L7-395/multiple.png)

**Descripciones instantáneas de la cadena aceptada `abc`** (8 pasos):

`q0 abc ⊢ X q1 bc ⊢ XY q2 c ⊢ X q3 YZ ⊢ q3 XYZ ⊢ X q0 YZ ⊢ XY q4 Z ⊢ XYZ q5 B ⊢ XYZB qf B`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de abc en L7-395](../../evidencias/practica8/jflap/L7-395/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-395/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `abcc`** (7 pasos):

`q0 abcc ⊢ X q1 bcc ⊢ XY q2 cc ⊢ X q3 YZc ⊢ q3 XYZc ⊢ X q0 YZc ⊢ XY q4 Zc ⊢ XYZ q5 c`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de abcc en L7-395](../../evidencias/practica8/jflap/L7-395/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-395/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí. Cada vuelta marca una a, una b y una c, y hay a lo más n/3 vueltas; la comprobación final (q4, q5) recorre la cinta una vez. El lenguaje es **recursivo** (aunque no es independiente del contexto).

## L7-396 · Ejercicio 396

> Diseñe una Máquina de Turing que tome como entrada la representación binaria de un número natural n y deje en la cinta n + 100. Recuerde que el número 100 en notación binaria es equivalente al 4 en notación decimal.

**Qué hace:** f(n) = n + 100₂ (n + 4), con n en binario.

La cadena vacía no es la representación de ningún número: la máquina se detiene en q1 sin aceptar.

**Idea del procedimiento.** Sumar 100₂ es sumar 1 en el tercer bit contando desde la derecha. q0 lleva la cabeza al final del número; q1 y q2 pasan sobre los dos bits menos significativos sin cambiarlos (si el número tiene un solo bit, q2 escribe el 0 que falta). q3 suma 1 con acarreo: un 1 se vuelve 0 y el acarreo sigue a la izquierda; un 0 o un blanco se vuelve 1 y la suma termina. q4 regresa al primer símbolo del resultado.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3, q4, qf} |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de cinta Γ | {0, 1, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 0 | 1 | B |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | (q1, B, L) |
| q1 | (q2, 0, L) | (q2, 1, L) | — |
| q2 | (q3, 0, L) | (q3, 1, L) | (q3, 0, L) |
| q3 | (q4, 1, L) | (q3, 0, L) | (q4, 1, L) |
| q4 | (q4, 0, L) | (q4, 1, L) | (qf, B, R) |
| *qf | — | — | — |

Archivo: [`turing/practica8/L7-396.jff`](../../turing/practica8/L7-396.jff)

![L7-396 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-396/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run (Transducer)* en JFLAP y `ejecutar` en el software):

| Entrada (cinta antes) | ¿Válida? | JFLAP | Software | Pasos | Cinta después |
|---|---|---|---|---|---|
| `0` | sí | Accept | acepta | 6 | `100` |
| `1` | sí | Accept | acepta | 6 | `101` |
| `11` | sí | Accept | acepta | 7 | `111` |
| `100` | sí | Accept | acepta | 9 | `1000` |
| `111` | sí | Accept | acepta | 9 | `1011` |
| `1100` | sí | Accept | acepta | 11 | `10000` |
| `1111` | sí | Accept | acepta | 11 | `10011` |
| `λ` | no | Reject | rechaza | 1 | — |

![Multiple Run (Transducer) de L7-396](../../evidencias/practica8/jflap/L7-396/multiple.png)

**Descripciones instantáneas de la cadena aceptada `1`** (6 pasos):

`q0 1 ⊢ 1 q0 B ⊢ q1 1 ⊢ q2 B1 ⊢ q3 B01 ⊢ q4 B101 ⊢ qf 101`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 1 en L7-396](../../evidencias/practica8/jflap/L7-396/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-396/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `λ`** (1 pasos):

`q0 B ⊢ q1 B`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de λ en L7-396](../../evidencias/practica8/jflap/L7-396/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-396/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí. Hace un recorrido a la derecha y otro a la izquierda; el acarreo termina a más tardar en el primer blanco.

## L7-397 · Ejercicio 397

> Diseñe una Máquina de Turing que a un número binario le sume 11 (equivalente a 3 en decimal).

**Qué hace:** f(n) = n + 11₂ (n + 3), con n en binario.

La cadena vacía se rechaza, como en el 396.

**Idea del procedimiento.** Es la suma binaria con el sumando 11 guardado en los estados. q1 suma el primer 1 al bit menos significativo: sin acarreo pasa a q2 y con acarreo a q3. q2 y q3 suman el segundo 1 al bit siguiente (q3 con el acarreo anterior: 1 + 1 + bit). Si aún queda acarreo, q5 lo propaga hacia la izquierda; q4 regresa al primer símbolo del resultado.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3, q4, q5, qf} |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de cinta Γ | {0, 1, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 0 | 1 | B |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | (q1, B, L) |
| q1 | (q2, 1, L) | (q3, 0, L) | — |
| q2 | (q4, 1, L) | (q5, 0, L) | (q4, 1, L) |
| q3 | (q5, 0, L) | (q5, 1, L) | (q5, 0, L) |
| q4 | (q4, 0, L) | (q4, 1, L) | (qf, B, R) |
| q5 | (q4, 1, L) | (q5, 0, L) | (q4, 1, L) |
| *qf | — | — | — |

Archivo: [`turing/practica8/L7-397.jff`](../../turing/practica8/L7-397.jff)

![L7-397 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-397/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run (Transducer)* en JFLAP y `ejecutar` en el software):

| Entrada (cinta antes) | ¿Válida? | JFLAP | Software | Pasos | Cinta después |
|---|---|---|---|---|---|
| `0` | sí | Accept | acepta | 5 | `11` |
| `1` | sí | Accept | acepta | 6 | `100` |
| `10` | sí | Accept | acepta | 7 | `101` |
| `101` | sí | Accept | acepta | 9 | `1000` |
| `111` | sí | Accept | acepta | 9 | `1010` |
| `1101` | sí | Accept | acepta | 11 | `10000` |
| `λ` | no | Reject | rechaza | 1 | — |

![Multiple Run (Transducer) de L7-397](../../evidencias/practica8/jflap/L7-397/multiple.png)

**Descripciones instantáneas de la cadena aceptada `1`** (6 pasos):

`q0 1 ⊢ 1 q0 B ⊢ q1 1 ⊢ q3 B0 ⊢ q5 B00 ⊢ q4 B100 ⊢ qf 100`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 1 en L7-397](../../evidencias/practica8/jflap/L7-397/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-397/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `λ`** (1 pasos):

`q0 B ⊢ q1 B`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de λ en L7-397](../../evidencias/practica8/jflap/L7-397/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-397/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí, por la misma razón que la del 396: un recorrido de ida y otro de regreso.

## L7-398 · Ejercicio 398

> Diseñe una Máquina de Turing que reciba una cadena binaria w y, al terminar el procedimiento, devuelva ww′, donde w′ es la palabra w escrita al revés.

**Qué hace:** f(w) = ww′, con w ∈ {0,1}* y w′ la reversa de w.

**Idea del procedimiento.** La reversa se escribe a la derecha de w copiando sus símbolos del último al primero. q1 busca hacia la izquierda el último símbolo de w que no se ha copiado y lo marca (0 con X, 1 con Y); q2 o q3 llevan ese símbolo hasta el primer blanco de la derecha y lo escriben; q4 regresa sobre las copias hasta las marcas. Cuando q1 llega al blanco de la izquierda ya se copió todo: q5 devuelve las marcas a 0 y 1 y q6 deja la cabeza sobre el primer símbolo.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3, q5, q4, q6, qf} |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de cinta Γ | {0, 1, X, Y, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 0 | 1 | X | Y | B |
|---|---|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | — | — | (q1, B, L) |
| q1 | (q2, X, R) | (q3, Y, R) | (q1, X, L) | (q1, Y, L) | (q5, B, R) |
| q2 | (q2, 0, R) | (q2, 1, R) | (q2, X, R) | (q2, Y, R) | (q4, 0, L) |
| q3 | (q3, 0, R) | (q3, 1, R) | (q3, X, R) | (q3, Y, R) | (q4, 1, L) |
| q5 | (q6, 0, L) | (q6, 1, L) | (q5, 0, R) | (q5, 1, R) | (q6, B, L) |
| q4 | (q4, 0, L) | (q4, 1, L) | (q1, X, L) | (q1, Y, L) | — |
| q6 | (q6, 0, L) | (q6, 1, L) | — | — | (qf, B, R) |
| *qf | — | — | — | — | — |

Archivo: [`turing/practica8/L7-398.jff`](../../turing/practica8/L7-398.jff)

![L7-398 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-398/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run (Transducer)* en JFLAP y `ejecutar` en el software):

| Entrada (cinta antes) | ¿Válida? | JFLAP | Software | Pasos | Cinta después |
|---|---|---|---|---|---|
| `λ` | sí | Accept | acepta | 4 | `(en blanco)` |
| `0` | sí | Accept | acepta | 10 | `00` |
| `1` | sí | Accept | acepta | 10 | `11` |
| `01` | sí | Accept | acepta | 20 | `0110` |
| `110` | sí | Accept | acepta | 34 | `110011` |
| `1011` | sí | Accept | acepta | 52 | `10111101` |

![Multiple Run (Transducer) de L7-398](../../evidencias/practica8/jflap/L7-398/multiple.png)

**Descripciones instantáneas de la cadena aceptada `01`** (20 pasos):

`q0 01 ⊢ 0 q0 1 ⊢ 01 q0 B ⊢ 0 q1 1 ⊢ 0Y q3 B ⊢ 0 q4 Y1 ⊢ q1 0Y1 ⊢ X q2 Y1 ⊢ XY q2 1 ⊢ XY1 q2 B ⊢ XY q4 10 ⊢ X q4 Y10 ⊢ q1 XY10 ⊢ q1 BXY10 ⊢ q5 XY10 ⊢ 0 q5 Y10 ⊢ 01 q5 10 ⊢ 0 q6 110 ⊢ q6 0110 ⊢ q6 B0110 ⊢ qf 0110`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 01 en L7-398](../../evidencias/practica8/jflap/L7-398/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-398/paso-si.tsv)

</details>

Esta máquina acepta todas las cadenas sobre Σ (calcula una función total), así que no hay cadena rechazada que recorrer.

**¿Se detiene con toda entrada?** Sí. Cada vuelta marca un símbolo más de w y hay |w| vueltas; después solo quedan dos recorridos.

## L7-399 · Ejercicio 399

> Diseñe una Máquina de Turing que convierta un número en notación unaria a notación binaria.

**Qué hace:** Convierte n en unario (1ⁿ) a binario.

El contador se escribe en celdas que al inicio estaban en blanco a la izquierda de la entrada: es un ejemplo de cinta que crece por la izquierda.

**Idea del procedimiento.** A la izquierda de la entrada se lleva un contador binario. Por cada 1 de la entrada, q0 lo tacha con X y q1 y q2 suman 1 al contador (q2 propaga el acarreo); q3 regresa a la zona tachada. Las X separan el contador, que crece hacia la izquierda, de los unos que faltan. Cuando ya no quedan unos, q4 borra las X y q5 deja la cabeza sobre el primer bit. Con la entrada vacía (n = 0) q4 escribe 0.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q4, q3, q2, q5, qf} |
| Alfabeto de entrada Σ | {1} |
| Alfabeto de cinta Γ | {1, 0, X, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 1 | 0 | X | B |
|---|---|---|---|---|
| →q0 | (q1, X, L) | — | (q0, X, R) | (q4, B, L) |
| q1 | (q2, 0, L) | (q3, 1, R) | (q1, X, L) | (q3, 1, R) |
| q4 | (q5, 1, L) | (q5, 0, L) | (q4, B, L) | (q5, 0, L) |
| q3 | (q3, 1, R) | (q3, 0, R) | (q0, X, R) | — |
| q2 | (q2, 0, L) | (q3, 1, R) | — | (q3, 1, R) |
| q5 | (q5, 1, L) | (q5, 0, L) | — | (qf, B, R) |
| *qf | — | — | — | — |

Archivo: [`turing/practica8/L7-399.jff`](../../turing/practica8/L7-399.jff)

![L7-399 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-399/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run (Transducer)* en JFLAP y `ejecutar` en el software):

| Entrada (cinta antes) | ¿Válida? | JFLAP | Software | Pasos | Cinta después |
|---|---|---|---|---|---|
| `λ` | sí | Accept | acepta | 3 | `0` |
| `1` | sí | Accept | acepta | 7 | `1` |
| `11` | sí | Accept | acepta | 16 | `10` |
| `111` | sí | Accept | acepta | 24 | `11` |
| `1111` | sí | Accept | acepta | 39 | `100` |
| `11111` | sí | Accept | acepta | 51 | `101` |
| `11111111` | sí | Accept | acepta | 108 | `1000` |

![Multiple Run (Transducer) de L7-399](../../evidencias/practica8/jflap/L7-399/multiple.png)

**Descripciones instantáneas de la cadena aceptada `11`** (16 pasos):

`q0 11 ⊢ q1 BX1 ⊢ 1 q3 X1 ⊢ 1X q0 1 ⊢ 1 q1 XX ⊢ q1 1XX ⊢ q2 B0XX ⊢ 1 q3 0XX ⊢ 10 q3 XX ⊢ 10X q0 X ⊢ 10XX q0 B ⊢ 10X q4 X ⊢ 10 q4 X ⊢ 1 q4 0 ⊢ q5 10 ⊢ q5 B10 ⊢ qf 10`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 11 en L7-399](../../evidencias/practica8/jflap/L7-399/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-399/paso-si.tsv)

</details>

Esta máquina acepta todas las cadenas sobre Σ (calcula una función total), así que no hay cadena rechazada que recorrer.

**¿Se detiene con toda entrada?** Sí. Cada vuelta tacha un 1 de la entrada; el contador tiene a lo más ⌊log₂ n⌋ + 1 bits, así que cada suma termina.

## L7-400 · Ejercicio 400

> Construya una Máquina de Turing que, dada una cadena w ∈ {a, b}*, calcule wᴿ, es decir, invierta la cadena. a) Describa la idea del funcionamiento. b) Escriba todos los elementos de la tupla y la función de transición. c) Muestre con un ejemplo pequeño el funcionamiento.

**Qué hace:** f(w) = wᴿ, con w ∈ {a,b}*.

**Idea del procedimiento.** Igual que en el 398, la reversa se construye a la derecha tomando los símbolos de w del último al primero, pero aquí el símbolo copiado se tacha con X porque el original ya no se necesita. q1 busca el último símbolo sin tachar; q2 (para a) o q3 (para b) lo llevan al final; q4 regresa. Cuando q1 llega al blanco de la izquierda, q5 borra las X y en la cinta queda solo wᴿ, con la cabeza sobre su primer símbolo.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3, q5, q4, q6, qf} |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de cinta Γ | {a, b, X, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | a | b | X | B |
|---|---|---|---|---|
| →q0 | (q0, a, R) | (q0, b, R) | — | (q1, B, L) |
| q1 | (q2, X, R) | (q3, X, R) | (q1, X, L) | (q5, B, R) |
| q2 | (q2, a, R) | (q2, b, R) | (q2, X, R) | (q4, a, L) |
| q3 | (q3, a, R) | (q3, b, R) | (q3, X, R) | (q4, b, L) |
| q5 | (q6, a, L) | (q6, b, L) | (q5, B, R) | (qf, B, R) |
| q4 | (q4, a, L) | (q4, b, L) | (q1, X, L) | — |
| q6 | — | — | — | (qf, B, R) |
| *qf | — | — | — | — |

Archivo: [`turing/practica8/L7-400.jff`](../../turing/practica8/L7-400.jff)

![L7-400 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-400/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run (Transducer)* en JFLAP y `ejecutar` en el software):

| Entrada (cinta antes) | ¿Válida? | JFLAP | Software | Pasos | Cinta después |
|---|---|---|---|---|---|
| `λ` | sí | Accept | acepta | 3 | `(en blanco)` |
| `a` | sí | Accept | acepta | 9 | `a` |
| `ab` | sí | Accept | acepta | 18 | `ba` |
| `abb` | sí | Accept | acepta | 31 | `bba` |
| `bbaa` | sí | Accept | acepta | 48 | `aabb` |
| `aabab` | sí | Accept | acepta | 69 | `babaa` |

![Multiple Run (Transducer) de L7-400](../../evidencias/practica8/jflap/L7-400/multiple.png)

**Descripciones instantáneas de la cadena aceptada `ab`** (18 pasos):

`q0 ab ⊢ a q0 b ⊢ ab q0 B ⊢ a q1 b ⊢ aX q3 B ⊢ a q4 Xb ⊢ q1 aXb ⊢ X q2 Xb ⊢ XX q2 b ⊢ XXb q2 B ⊢ XX q4 ba ⊢ X q4 Xba ⊢ q1 XXba ⊢ q1 BXXba ⊢ q5 XXba ⊢ q5 Xba ⊢ q5 ba ⊢ q6 Bba ⊢ qf ba`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de ab en L7-400](../../evidencias/practica8/jflap/L7-400/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-400/paso-si.tsv)

</details>

Esta máquina acepta todas las cadenas sobre Σ (calcula una función total), así que no hay cadena rechazada que recorrer.

**¿Se detiene con toda entrada?** Sí. Cada vuelta tacha un símbolo de w y hay |w| vueltas.

## L7-401 · Ejercicio 401

> Diseñe una Máquina de Turing que calcule el residuo de la división de n por 3, para cualquier número natural n ≥ 1, escrito en el sistema de numeración unario (n se representa como una secuencia de n unos).

**Qué hace:** f(1ⁿ) = n mod 3, con n ≥ 1 en unario; el residuo queda como un dígito.

El enunciado pide n ≥ 1: con la cadena vacía q0 no tiene transición y la máquina rechaza.

**Idea del procedimiento.** El residuo se lleva en el estado: después de leer k unos la máquina está en q1, q2 o q3 según k mod 3 sea 1, 2 o 0. Cada 1 leído se borra. Al llegar al blanco se escribe el dígito del residuo y q4 deja la cabeza sobre él.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q4, q3, qf} |
| Alfabeto de entrada Σ | {1} |
| Alfabeto de cinta Γ | {1, 0, 2, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 1 | 0 | 2 | B |
|---|---|---|---|---|
| →q0 | (q1, B, R) | — | — | — |
| q1 | (q2, B, R) | — | — | (q4, 1, L) |
| q2 | (q3, B, R) | — | — | (q4, 2, L) |
| q4 | — | — | — | (qf, B, R) |
| q3 | (q1, B, R) | — | — | (q4, 0, L) |
| *qf | — | — | — | — |

Archivo: [`turing/practica8/L7-401.jff`](../../turing/practica8/L7-401.jff)

![L7-401 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-401/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run (Transducer)* en JFLAP y `ejecutar` en el software):

| Entrada (cinta antes) | ¿Válida? | JFLAP | Software | Pasos | Cinta después |
|---|---|---|---|---|---|
| `1` | sí | Accept | acepta | 3 | `1` |
| `11` | sí | Accept | acepta | 4 | `2` |
| `111` | sí | Accept | acepta | 5 | `0` |
| `1111` | sí | Accept | acepta | 6 | `1` |
| `11111` | sí | Accept | acepta | 7 | `2` |
| `111111` | sí | Accept | acepta | 8 | `0` |
| `1111111` | sí | Accept | acepta | 9 | `1` |
| `λ` | no | Reject | rechaza | 0 | — |

![Multiple Run (Transducer) de L7-401](../../evidencias/practica8/jflap/L7-401/multiple.png)

**Descripciones instantáneas de la cadena aceptada `1111`** (6 pasos):

`q0 1111 ⊢ q1 111 ⊢ q2 11 ⊢ q3 1 ⊢ q1 B ⊢ q4 B1 ⊢ qf 1`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 1111 en L7-401](../../evidencias/practica8/jflap/L7-401/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-401/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `λ`** (0 pasos):

`q0 B`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de λ en L7-401](../../evidencias/practica8/jflap/L7-401/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-401/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí. La cabeza solo avanza a la derecha hasta el primer blanco y da dos pasos más.

## L7-402 · Ejercicio 402

> Diseñe una Máquina de Turing que genere cadenas con un número par positivo de a's sobre el alfabeto Σ = {a}, es decir, el lenguaje L = {a²ⁱ | i ≥ 1}.

**Qué hace:** Genera L = {a²ⁱ : i ≥ 1}: escribe aa#aaaa#aaaaaa#….

**Idea del procedimiento.** La máquina empieza con la cinta en blanco y escribe las cadenas una tras otra, cada una terminada con #. Cada cadena es la anterior más aa. q0 recorre lo que ya se copió de la cadena nueva y, con q1 y q2, le agrega aa y el #. Después se copia esa cadena a la derecha: q3 busca, de derecha a izquierda, una a sin marcar y la marca con A; q4 va al final y escribe una a; q5 regresa. Cuando todas están marcadas, q6 les quita la marca y se vuelve a q0. No hay estado de aceptación y δ siempre está definida donde se necesita: la máquina nunca se detiene.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3, q4, q6, q5} |
| Alfabeto de entrada Σ | {a} |
| Alfabeto de cinta Γ | {a, #, A, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | ∅ |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | a | # | A | B |
|---|---|---|---|---|
| →q0 | (q0, a, R) | — | — | (q1, a, R) |
| q1 | — | — | — | (q2, a, R) |
| q2 | — | — | — | (q3, #, L) |
| q3 | (q4, A, R) | (q6, #, R) | (q3, A, L) | (q6, B, R) |
| q4 | (q4, a, R) | (q4, #, R) | (q4, A, R) | (q5, a, L) |
| q6 | — | (q0, #, R) | (q6, a, R) | — |
| q5 | (q5, a, L) | (q3, #, L) | — | — |

Archivo: [`turing/practica8/L7-402.jff`](../../turing/practica8/L7-402.jff)

![L7-402 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-402/diagrama.png)

**Cinta después de 363 pasos** (la máquina empieza con la cinta en blanco y no se detiene; en JFLAP se pulsó *Step* ese número de veces):

| | Estado | Cinta |
|---|---|---|
| JFLAP | q3 | `aa#aaaa#aaaaaa#aaaaaaaa#aaaaaaaaaa#` |
| Software (resultado: inconcluso) | q3 | `aa#aaaa#aaaaaa#aaaaaaaa#aaaaaaaaaa#` |

Cadenas generadas hasta ese momento, en orden: `aa`, `aaaa`, `aaaaaa`, `aaaaaaaa`, `aaaaaaaaaa`.

**Descripciones instantáneas** de los primeros pasos (de 363):

`q0 B ⊢ a q1 B ⊢ aa q2 B ⊢ a q3 a# ⊢ aA q4 # ⊢ aA# q4 B ⊢ aA q5 #a ⊢ a q3 A#a ⊢ q3 aA#a ⊢ A q4 A#a ⊢ AA q4 #a ⊢ AA# q4 a ⊢ AA#a q4 B ⊢ AA# q5 aa ⊢ AA q5 #aa ⊢ A q3 A#aa ⊢ q3 AA#aa ⊢ q3 BAA#aa ⊢ q6 AA#aa ⊢ a q6 A#aa ⊢ aa q6 #aa ⊢ aa# q0 aa ⊢ aa#a q0 a ⊢ aa#aa q0 B ⊢ aa#aaa q1 B ⊢ aa#aaaa q2 B ⊢ …`

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>: los primeros pasos y los últimos de 363)</summary>

![Step en L7-402](../../evidencias/practica8/jflap/L7-402/paso-gen.png)

Configuración de cada paso, leída de la ventana: [`paso-gen.tsv`](../../evidencias/practica8/jflap/L7-402/paso-gen.tsv)

</details>

**¿Se detiene con toda entrada?** **No se detiene con ninguna entrada**: no tiene estado de aceptación y después de cada cadena empieza a escribir la siguiente. No reconoce un lenguaje (F = ∅): es una máquina que *enumera* L = {a²ⁱ : i ≥ 1}, y un lenguaje que una máquina de Turing puede enumerar es recursivamente enumerable. (Este L en particular es además recursivo, incluso regular; lo que no se detiene es el enumerador, no un reconocedor de L.)

## L7-403 · Ejercicio 403

> Diseñe una Máquina de Turing que genere todas las cadenas de ceros y unos en orden lexicográfico. Las cadenas deben ordenarse por longitud, y las cadenas de la misma longitud deben ordenarse lexicográficamente (considerando 0 < 1).

**Qué hace:** Genera {0,1}* en orden canónico: escribe #0#1#00#01#10#11#….

**Idea del procedimiento.** Cada cadena termina con #; el primer # termina a λ. La cadena siguiente se obtiene copiando la última y sumándole 1 como si fuera un número binario. q0 cierra la cadena con # y q1 regresa a su inicio. q2 a q5 la copian a la derecha, símbolo por símbolo (la marca X o Y indica cuál se está copiando y q5 la quita al regresar). q6 va al final de la copia y q7 le suma 1: cambia los 1 finales por 0 y el primer 0 por 1. Si todos eran 1 (o la cadena era λ), q7 llega al # y q8 agrega un 0 al final: se pasa a la primera cadena de la longitud siguiente. La máquina no tiene estado de aceptación y nunca se detiene.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3, q4, q6, q5, q7, q8} |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de cinta Γ | {0, 1, #, X, Y, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | ∅ |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 0 | 1 | # | X | Y | B |
|---|---|---|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | — | — | — | (q1, #, L) |
| q1 | (q1, 0, L) | (q1, 1, L) | (q2, #, R) | — | — | (q2, B, R) |
| q2 | (q3, X, R) | (q4, Y, R) | (q6, #, R) | — | — | — |
| q3 | (q3, 0, R) | (q3, 1, R) | (q3, #, R) | — | — | (q5, 0, L) |
| q4 | (q4, 0, R) | (q4, 1, R) | (q4, #, R) | — | — | (q5, 1, L) |
| q6 | (q6, 0, R) | (q6, 1, R) | — | — | — | (q7, B, L) |
| q5 | (q5, 0, L) | (q5, 1, L) | (q5, #, L) | (q2, 0, R) | (q2, 1, R) | — |
| q7 | (q0, 1, R) | (q7, 0, L) | (q8, #, R) | — | — | — |
| q8 | (q8, 0, R) | — | — | — | — | (q0, 0, R) |

Archivo: [`turing/practica8/L7-403.jff`](../../turing/practica8/L7-403.jff)

![L7-403 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-403/diagrama.png)

**Cinta después de 133 pasos** (la máquina empieza con la cinta en blanco y no se detiene; en JFLAP se pulsó *Step* ese número de veces):

| | Estado | Cinta |
|---|---|---|
| JFLAP | q1 | `#0#1#00#01#10#11#000#` |
| Software (resultado: inconcluso) | q1 | `#0#1#00#01#10#11#000#` |

Cadenas generadas hasta ese momento, en orden: `λ`, `0`, `1`, `00`, `01`, `10`, `11`, `000`.

**Descripciones instantáneas** de los primeros pasos (de 133):

`q0 B ⊢ q1 B# ⊢ q2 # ⊢ # q6 B ⊢ q7 # ⊢ # q8 B ⊢ #0 q0 B ⊢ # q1 0# ⊢ q1 #0# ⊢ # q2 0# ⊢ #X q3 # ⊢ #X# q3 B ⊢ #X q5 #0 ⊢ # q5 X#0 ⊢ #0 q2 #0 ⊢ #0# q6 0 ⊢ #0#0 q6 B ⊢ #0# q7 0 ⊢ #0#1 q0 B ⊢ #0# q1 1# ⊢ #0 q1 #1# ⊢ #0# q2 1# ⊢ #0#Y q4 # ⊢ #0#Y# q4 B ⊢ #0#Y q5 #1 ⊢ #0# q5 Y#1 ⊢ …`

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>: los primeros pasos y los últimos de 133)</summary>

![Step en L7-403](../../evidencias/practica8/jflap/L7-403/paso-gen.png)

Configuración de cada paso, leída de la ventana: [`paso-gen.tsv`](../../evidencias/practica8/jflap/L7-403/paso-gen.tsv)

</details>

**¿Se detiene con toda entrada?** **No se detiene con ninguna entrada**, por la misma razón que la del 402: enumera {0, 1}*, que tiene infinitas cadenas. El orden canónico (por longitud y, dentro de cada longitud, lexicográfico) garantiza que toda cadena aparece en la cinta después de un número finito de pasos.

## L7-404 · Ejercicio 404

> Analice el comportamiento de la Máquina de Turing descrita por las siguientes quíntuplas: (q0, 0, q0, 0, R), (q0, 1, q1, 0, R), (q0, B, q2, B, R), (q1, 0, q1, 0, R), (q1, 1, q0, 1, R), (q1, B, q2, B, R). ¿Qué realiza esta máquina cuando recibe una cadena binaria como entrada?

**Qué hace:** Máquina dada: cambia por 0 los unos primero, tercero, quinto, ….

Las quíntuplas no dicen cuál es F. De q2 no sale ninguna transición, así que la máquina siempre termina ahí; se toma F = {q2} y entonces acepta toda cadena binaria.

**Idea del procedimiento.** La máquina ya está dada por sus quíntuplas (estado, símbolo, estado, símbolo, movimiento). Recorre la entrada una sola vez, de izquierda a derecha, y el estado recuerda la paridad de los unos leídos: en q0 se ha leído un número par y en q1 uno impar. Un 0 nunca cambia. Un 1 leído en q0 (el primero, el tercero, …) se sustituye por 0; un 1 leído en q1 (el segundo, el cuarto, …) se deja. Al llegar al blanco pasa a q2 y se detiene. Así, de una cadena con k unos queda otra de la misma longitud con ⌊k/2⌋ unos: se conserva uno de cada dos, empezando por el segundo.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2} |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de cinta Γ | {0, 1, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {q2} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 0 | 1 | B |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q1, 0, R) | (q2, B, R) |
| q1 | (q1, 0, R) | (q0, 1, R) | (q2, B, R) |
| *q2 | — | — | — |

Archivo: [`turing/practica8/L7-404.jff`](../../turing/practica8/L7-404.jff)

![L7-404 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-404/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run (Transducer)* en JFLAP y `ejecutar` en el software):

| Entrada (cinta antes) | ¿Válida? | JFLAP | Software | Pasos | Cinta después |
|---|---|---|---|---|---|
| `λ` | sí | Accept | acepta | 1 | `(en blanco)` |
| `1` | sí | Accept | acepta | 2 | `0` |
| `11` | sí | Accept | acepta | 3 | `01` |
| `111` | sí | Accept | acepta | 4 | `010` |
| `0110` | sí | Accept | acepta | 5 | `0010` |
| `1111` | sí | Accept | acepta | 5 | `0101` |
| `10101` | sí | Accept | acepta | 6 | `00100` |

![Multiple Run (Transducer) de L7-404](../../evidencias/practica8/jflap/L7-404/multiple.png)

**Descripciones instantáneas de la cadena aceptada `0110`** (5 pasos):

`q0 0110 ⊢ 0 q0 110 ⊢ 00 q1 10 ⊢ 001 q0 0 ⊢ 0010 q0 B ⊢ 0010B q2 B`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 0110 en L7-404](../../evidencias/practica8/jflap/L7-404/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-404/paso-si.tsv)

</details>

Esta máquina acepta todas las cadenas sobre Σ (calcula una función total), así que no hay cadena rechazada que recorrer.

**¿Se detiene con toda entrada?** Sí. En cada paso la cabeza avanza a la derecha y se detiene al llegar al primer blanco: da exactamente |w| + 1 pasos. Con F = {q2} acepta todas las cadenas binarias: el lenguaje que reconoce es {0, 1}*, que es recursivo (y regular).

## L7-405 · Ejercicio 405

> Diseñe una Máquina de Turing que sume dos enteros representados en notación unaria.

**Qué hace:** f(1ᵐ+1ⁿ) = 1ᵐ⁺ⁿ: suma en unario.

**Idea del procedimiento.** Los sumandos se escriben en unario separados por +. Basta unir los dos bloques: q0 avanza sobre el primer sumando y cambia el + por 1; q1 avanza hasta el final; q2 borra el último 1 (el que se agregó de más) y q3 regresa al inicio. Si falta el + o hay más de uno, δ no está definida y la máquina rechaza.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3, qf} |
| Alfabeto de entrada Σ | {1, +} |
| Alfabeto de cinta Γ | {1, +, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | 1 | + | B |
|---|---|---|---|
| →q0 | (q0, 1, R) | (q1, 1, R) | — |
| q1 | (q1, 1, R) | — | (q2, B, L) |
| q2 | (q3, B, L) | — | — |
| q3 | (q3, 1, L) | — | (qf, B, R) |
| *qf | — | — | — |

Archivo: [`turing/practica8/L7-405.jff`](../../turing/practica8/L7-405.jff)

![L7-405 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-405/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run (Transducer)* en JFLAP y `ejecutar` en el software):

| Entrada (cinta antes) | ¿Válida? | JFLAP | Software | Pasos | Cinta después |
|---|---|---|---|---|---|
| `+` | sí | Accept | acepta | 4 | `(en blanco)` |
| `1+` | sí | Accept | acepta | 6 | `1` |
| `+1` | sí | Accept | acepta | 6 | `1` |
| `1+1` | sí | Accept | acepta | 8 | `11` |
| `11+111` | sí | Accept | acepta | 14 | `11111` |
| `111+1` | sí | Accept | acepta | 12 | `1111` |
| `λ` | no | Reject | rechaza | 0 | — |
| `11` | no | Reject | rechaza | 2 | — |
| `1+1+1` | no | Reject | rechaza | 3 | — |

![Multiple Run (Transducer) de L7-405](../../evidencias/practica8/jflap/L7-405/multiple.png)

**Descripciones instantáneas de la cadena aceptada `1+1`** (8 pasos):

`q0 1+1 ⊢ 1 q0 +1 ⊢ 11 q1 1 ⊢ 111 q1 B ⊢ 11 q2 1 ⊢ 1 q3 1 ⊢ q3 11 ⊢ q3 B11 ⊢ qf 11`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 1+1 en L7-405](../../evidencias/practica8/jflap/L7-405/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-405/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `11`** (2 pasos):

`q0 11 ⊢ 1 q0 1 ⊢ 11 q0 B`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 11 en L7-405](../../evidencias/practica8/jflap/L7-405/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-405/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí. Recorre la entrada una vez a la derecha y otra a la izquierda.

## L7-406 · Ejercicio 406

> Diseñe una Máquina de Turing que permita comprobar si una cadena está conformada por paréntesis balanceados. Por ejemplo, ()((())) es una cadena válida, pero (() o ())() no lo son. a) Escriba una breve explicación de cómo funciona. b) Escriba la tupla correspondiente.

**Qué hace:** L = cadenas de paréntesis balanceados.

**Idea del procedimiento.** q0 busca hacia la derecha el primer «)» y lo marca con X; q1 busca hacia la izquierda el «(» más cercano sin marcar, que es su pareja, lo marca y se vuelve a q0. Si q1 llega al blanco, ese «)» no tiene pareja y la máquina se detiene sin aceptar. Cuando q0 llega al blanco de la derecha ya no hay «)»: q2 recorre la cinta hacia la izquierda y acepta solo si todo son X; si encuentra un «(» sin pareja se detiene sin aceptar.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, qf} |
| Alfabeto de entrada Σ | {(, )} |
| Alfabeto de cinta Γ | {(, ), X, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |

**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que δ no está definida y la máquina se detiene):

| δ | ( | ) | X | B |
|---|---|---|---|---|
| →q0 | (q0, (, R) | (q1, X, L) | (q0, X, R) | (q2, B, L) |
| q1 | (q0, X, R) | — | (q1, X, L) | — |
| q2 | — | — | (q2, X, L) | (qf, B, R) |
| *qf | — | — | — | — |

Archivo: [`turing/practica8/L7-406.jff`](../../turing/practica8/L7-406.jff)

![L7-406 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-406/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `ejecutar` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software | Pasos |
|---|---|---|---|---|
| `λ` | sí | Accept | acepta | 2 |
| `()` | sí | Accept | acepta | 8 |
| `()()` | sí | Accept | acepta | 14 |
| `(())` | sí | Accept | acepta | 18 |
| `()((()))` | sí | Accept | acepta | 38 |
| `(()())` | sí | Accept | acepta | 28 |
| `(` | no | Reject | rechaza | 2 |
| `)` | no | Reject | rechaza | 1 |
| `(()` | no | Reject | rechaza | 8 |
| `())()` | no | Reject | rechaza | 7 |
| `)(` | no | Reject | rechaza | 1 |
| `(()))(` | no | Reject | rechaza | 17 |

![Multiple Run de L7-406](../../evidencias/practica8/jflap/L7-406/multiple.png)

**Descripciones instantáneas de la cadena aceptada `()`** (8 pasos):

`q0 () ⊢ ( q0 ) ⊢ q1 (X ⊢ X q0 X ⊢ XX q0 B ⊢ X q2 X ⊢ q2 XX ⊢ q2 BXX ⊢ qf XX`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de () en L7-406](../../evidencias/practica8/jflap/L7-406/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-406/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `())()`** (7 pasos):

`q0 ())() ⊢ ( q0 ))() ⊢ q1 (X)() ⊢ X q0 X)() ⊢ XX q0 )() ⊢ X q1 XX() ⊢ q1 XXX() ⊢ q1 BXXX()`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de ())() en L7-406](../../evidencias/practica8/jflap/L7-406/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-406/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí. Cada vuelta marca un «)» y un «(», y hay a lo más n/2 vueltas. El lenguaje es **recursivo**.

## L7-407 · Ejercicio 407

> Diseñe una Máquina de Turing Multicinta que permita multiplicar dos números naturales representados en notación unaria. Ilustre su funcionamiento con un ejemplo de entrada válida y otro de entrada mal formada, que la máquina debe rechazar.

**Qué hace:** f(1ᵐ*1ⁿ) = 1ᵐⁿ: multiplicación en unario, con tres cintas.

**Idea del procedimiento.** La cinta 1 tiene la entrada 1ᵐ*1ⁿ, la cinta 2 guarda una copia del primer factor y en la cinta 3 se escribe el producto. q0 copia 1ᵐ a la cinta 2 y, al leer *, deja la cabeza 2 sobre el último 1. Después, por cada 1 del segundo factor se recorre completa la cinta 2 escribiendo un 1 en la cinta 3 por cada 1 recorrido: q1 la recorre hacia la izquierda y q2 hacia la derecha, alternando para no tener que regresar. Cuando una pasada termina (la cabeza 2 llega al blanco) se avanza al siguiente 1 de la cinta 1. Al acabarse la entrada, en la cinta 3 hay m·n unos. Una entrada sin * (q0 llega al blanco) o con un segundo * (q1 o q2 leen *) no tiene transición: la máquina se detiene sin aceptar.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, qf} |
| Alfabeto de entrada Σ | {1, *} |
| Alfabeto de cinta Γ | {1, *, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |
| Cintas | 3 (la entrada va en la cinta 1) |

**Función de transición δ** (δ: Q × Γ^3 → Q × Γ^3 × {L, R, S}^3; una fila por cada combinación definida, las demás detienen la máquina):

| Estado | Lee (cinta 1, cinta 2, cinta 3) | Pasa a | Escribe | Mueve |
|---|---|---|---|---|
| q0 | 1, B, B | q0 | 1, 1, B | R, R, S |
| q0 | *, B, B | q1 | *, B, B | R, L, S |
| q1 | 1, 1, B | q1 | 1, 1, 1 | S, L, R |
| q1 | 1, B, B | q2 | 1, B, B | R, R, S |
| q2 | 1, 1, B | q2 | 1, 1, 1 | S, R, R |
| q2 | 1, B, B | q1 | 1, B, B | R, L, S |
| q1 | B, 1, B | qf | B, 1, B | S, S, S |
| q1 | B, B, B | qf | B, B, B | S, S, S |
| q2 | B, 1, B | qf | B, 1, B | S, S, S |
| q2 | B, B, B | qf | B, B, B | S, S, S |

Archivo: [`turing/practica8/L7-407.jff`](../../turing/practica8/L7-407.jff)

![L7-407 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-407/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run (Transducer)* en JFLAP y `ejecutar` en el software):

| Entrada (cinta antes) | ¿Válida? | JFLAP | Software | Pasos | Cinta después (cinta 3) |
|---|---|---|---|---|---|
| `11*111` | sí | acepta | acepta | 13 | `111111` |
| `1*1` | sí | acepta | acepta | 5 | `1` |
| `*` | sí | acepta | acepta | 2 | `(en blanco)` |
| `111*` | sí | acepta | acepta | 5 | `(en blanco)` |
| `*11` | sí | acepta | acepta | 4 | `(en blanco)` |
| `11*11` | sí | acepta | acepta | 10 | `1111` |
| `111*11` | sí | acepta | acepta | 13 | `111111` |
| `λ` | no | rechaza | rechaza | 0 | — |
| `11` | no | rechaza | rechaza | 2 | — |
| `1*1*1` | no | rechaza | rechaza | 4 | — |
| `11**1` | no | rechaza | rechaza | 3 | — |

En esta máquina la columna JFLAP es el resultado de recorrer cada cadena con *Step* hasta que se detiene (`corridas.tsv`). La tabla de *Multiple Run* de JFLAP 7.1 no es confiable con varias cintas; véase la [nota sobre las máquinas multicinta](#nota-sobre-las-máquinas-multicinta-en-jflap-71).

![Multiple Run (Transducer) de L7-407](../../evidencias/practica8/jflap/L7-407/multiple.png)

**Descripciones instantáneas de la cadena aceptada `11*11`** (10 pasos; una descripción por cinta, separadas por « ; »):

`q0 11*11 ; q0 B ; q0 B ⊢ 1 q0 1*11 ; 1 q0 B ; q0 B ⊢ 11 q0 *11 ; 11 q0 B ; q0 B ⊢ 11* q1 11 ; 1 q1 1 ; q1 B ⊢ 11* q1 11 ; q1 11 ; 1 q1 B ⊢ 11* q1 11 ; q1 B11 ; 11 q1 B ⊢ 11*1 q2 1 ; q2 11 ; 11 q2 B ⊢ 11*1 q2 1 ; 1 q2 1 ; 111 q2 B ⊢ 11*1 q2 1 ; 11 q2 B ; 1111 q2 B ⊢ 11*11 q1 B ; 1 q1 1 ; 1111 q1 B ⊢ 11*11 qf B ; 1 qf 1 ; 1111 qf B`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 11*11 en L7-407](../../evidencias/practica8/jflap/L7-407/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-407/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `1*1*1`** (4 pasos; una descripción por cinta, separadas por « ; »):

`q0 1*1*1 ; q0 B ; q0 B ⊢ 1 q0 *1*1 ; 1 q0 B ; q0 B ⊢ 1* q1 1*1 ; q1 1 ; q1 B ⊢ 1* q1 1*1 ; q1 B1 ; 1 q1 B ⊢ 1*1 q2 *1 ; q2 1 ; 1 q2 B`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de 1*1*1 en L7-407](../../evidencias/practica8/jflap/L7-407/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-407/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí. Por cada 1 del segundo factor se recorre una vez la cinta 2, que es finita; la cabeza 1 nunca retrocede. Da a lo más (m + 1)(n + 1) + m + 2 pasos.

## L7-408 · Ejercicio 408

> Diseñe una Máquina de Turing Multicinta que acepte el lenguaje {aⁱbaⁱ | i ≥ 0}. Describa su funcionamiento y represente el diseño mediante un diagrama de estados. Ilustre su funcionamiento con un ejemplo de una cadena que sea aceptada y otra que sea rechazada.

**Qué hace:** L = {aⁱbaⁱ : i ≥ 0}, con dos cintas.

**Idea del procedimiento.** q0 copia las a que están antes de la b a la cinta 2. Al leer la b, la cabeza 2 retrocede a la última a copiada. q1 avanza en la cinta 1 y retrocede en la cinta 2, una a por cada a: si las dos cabezas llegan al blanco al mismo tiempo, había la misma cantidad de a a cada lado de la b y se acepta. Si alguna se acaba antes, aparece otra b o falta la b, δ no está definida y la máquina se detiene sin aceptar.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, qf} |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de cinta Γ | {a, b, B} |
| Estado inicial q0 | q0 |
| Blanco B | B (en JFLAP, □) |
| Estados de aceptación F | {qf} |
| Cintas | 2 (la entrada va en la cinta 1) |

**Función de transición δ** (δ: Q × Γ^2 → Q × Γ^2 × {L, R, S}^2; una fila por cada combinación definida, las demás detienen la máquina):

| Estado | Lee (cinta 1, cinta 2) | Pasa a | Escribe | Mueve |
|---|---|---|---|---|
| q0 | a, B | q0 | a, a | R, R |
| q0 | b, B | q1 | b, B | R, L |
| q1 | a, a | q1 | a, a | R, L |
| q1 | B, B | qf | B, B | S, S |

Archivo: [`turing/practica8/L7-408.jff`](../../turing/practica8/L7-408.jff)

![L7-408 en el editor de JFLAP](../../evidencias/practica8/jflap/L7-408/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `ejecutar` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software | Pasos |
|---|---|---|---|---|
| `b` | sí | acepta | acepta | 2 |
| `aba` | sí | acepta | acepta | 4 |
| `aabaa` | sí | acepta | acepta | 6 |
| `aaabaaa` | sí | acepta | acepta | 8 |
| `aaaabaaaa` | sí | acepta | acepta | 10 |
| `λ` | no | rechaza | rechaza | 0 |
| `a` | no | rechaza | rechaza | 1 |
| `ab` | no | rechaza | rechaza | 2 |
| `ba` | no | rechaza | rechaza | 1 |
| `aab` | no | rechaza | rechaza | 3 |
| `abaa` | no | rechaza | rechaza | 3 |
| `abab` | no | rechaza | rechaza | 3 |
| `bb` | no | rechaza | rechaza | 1 |

En esta máquina la columna JFLAP es el resultado de recorrer cada cadena con *Step* hasta que se detiene (`corridas.tsv`). La tabla de *Multiple Run* de JFLAP 7.1 no es confiable con varias cintas; véase la [nota sobre las máquinas multicinta](#nota-sobre-las-máquinas-multicinta-en-jflap-71).

![Multiple Run de L7-408](../../evidencias/practica8/jflap/L7-408/multiple.png)

**Descripciones instantáneas de la cadena aceptada `aabaa`** (6 pasos; una descripción por cinta, separadas por « ; »):

`q0 aabaa ; q0 B ⊢ a q0 abaa ; a q0 B ⊢ aa q0 baa ; aa q0 B ⊢ aab q1 aa ; a q1 a ⊢ aaba q1 a ; q1 aa ⊢ aabaa q1 B ; q1 Baa ⊢ aabaa qf B ; qf Baa`

La máquina se detiene en un estado de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de aabaa en L7-408](../../evidencias/practica8/jflap/L7-408/paso-si.png)

Configuración de cada paso, leída de la ventana: [`paso-si.tsv`](../../evidencias/practica8/jflap/L7-408/paso-si.tsv)

</details>

**Descripciones instantáneas de la cadena rechazada `abab`** (3 pasos; una descripción por cinta, separadas por « ; »):

`q0 abab ; q0 B ⊢ a q0 bab ; a q0 B ⊢ ab q1 ab ; q1 a ⊢ aba q1 b ; q1 Ba`

En la última descripción δ no está definida: la máquina se detiene en un estado que no es de aceptación.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>

![Step de abab en L7-408](../../evidencias/practica8/jflap/L7-408/paso-no.png)

Configuración de cada paso, leída de la ventana: [`paso-no.tsv`](../../evidencias/practica8/jflap/L7-408/paso-no.tsv)

</details>

**¿Se detiene con toda entrada?** Sí. En cada paso la cabeza 1 avanza a la derecha (salvo en el último) y la entrada es finita: da a lo más |w| + 1 pasos. El lenguaje es **recursivo**.

## Conclusiones

* Las dieciséis máquinas quedaron capturadas en JFLAP y probadas con 133 cadenas. En todas, el resultado, el
  número de pasos y la cinta final de JFLAP son los mismos que calcula el software, y las descripciones
  instantáneas coinciden paso por paso. `tests/test_practica8.py` repite esa comparación en cada ejecución de las
  pruebas y, además, compara cada máquina con la definición de su lenguaje o de su función en todas las cadenas
  hasta cierta longitud.
* Las máquinas que reconocen lenguajes (393, 394, 395, 406 y 408) y las que calculan funciones se detienen con
  toda entrada: sus lenguajes son recursivos, no solo recursivamente enumerables. La 395 reconoce aⁿbⁿcⁿ, que no
  es independiente del contexto: es el primer lenguaje de estas prácticas que un autómata de pila no puede
  reconocer y una máquina de Turing sí.
* Las máquinas 402 y 403 no se detienen nunca: son enumeradores. Por eso un simulador de máquinas de Turing no
  puede limitarse a «ejecutar hasta que termine»; necesita un límite de pasos y un tercer resultado, inconcluso,
  distinto de rechazar. No hay forma general de saber de antemano si una máquina se detendrá (el problema de la
  detención es indecidible).
* Casi todos los diseños usan las mismas tres técnicas de HMU §8.3: marcar símbolos ya procesados (X, Y, Z),
  guardar información en el estado (el acarreo de la 397, el residuo de la 401, el símbolo que se transporta en
  la 398 y la 400) y usar varias pistas o cintas (407 y 408). Con dos cintas, aⁱbaⁱ se reconoce en |w| + 1
  pasos; con una sola harían falta del orden de |w|² por los recorridos de ida y vuelta.
* JFLAP 7.1 simula mal las máquinas de varias cintas en *Multiple Run*; conviene verificar esas máquinas con
  *Step*.

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley.

Rodger, S. H., y Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones and
Bartlett.

Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
