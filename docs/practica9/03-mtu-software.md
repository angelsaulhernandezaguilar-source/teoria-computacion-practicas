# Práctica 9 · Ejercicio 3. Máquina de Turing universal en el software interactivo

[← Volver al índice](../../README.md)

El software se amplió con la pestaña **13. Máquina universal**. En ella se codifica una máquina de Turing como
una cadena, se decodifica una cadena para ver qué máquina describe, y se ejecuta la pareja ⟨M, w⟩ en una
**máquina de Turing universal U**, ciclo por ciclo, comparando lo que U hace con la simulación directa de la
Práctica 8.

| Parte | Archivo |
|---|---|
| Codificación, decodificación, la máquina U y la comparación (sin interfaz) | [`src/universal.py`](../../src/universal.py) |
| Máquina de una cinta (simulación directa) y máquina multicinta que ejecuta a U | [`src/turing.py`](../../src/turing.py) |
| Pestaña 13: solo conecta controles con lo anterior | [`src/app.py`](../../src/app.py) |
| U en formato de JFLAP | [`turing/universal/U.jff`](../../turing/universal/U.jff) |
| Pruebas | [`tests/test_practica9.py`](../../tests/test_practica9.py) y la sección de la máquina universal de [`tests/test_practica8.py`](../../tests/test_practica8.py) |
| Capturas de este documento | [`evidencias/practica9/app/`](../../evidencias/practica9/app/) |

La lógica está separada de la interfaz: `universal.py` no importa Flet y se prueba con `pytest` sin abrir una
ventana. Se reutilizan el simulador de la Práctica 8 (para la simulación directa y para ejecutar a U, que es una
máquina multicinta) y sus controles de tabla.

## Los tres conceptos, en el software

| Concepto | Dónde está |
|---|---|
| **Máquina de Turing (MT)**: una máquina concreta para un problema concreto | La que se define o se carga en la pestaña 12; por ejemplo, la del ejercicio 404 |
| **Codificación ⟨M, w⟩**: la máquina y su entrada escritas como una cadena | El cuadro *Codificación ⟨M, w⟩* de la pestaña 13. Es texto: se puede copiar, guardar, pegar y modificar |
| **Máquina de Turing universal (MTU)**: una sola máquina que ejecuta cualquier codificación | U: una máquina multicinta con una tabla fija (`construir_universal`). La pestaña la ejecuta con el contenido del cuadro en su cinta 1 |

U no es el simulador de la pestaña 12. El simulador es un programa de Python que recibe la máquina como un
objeto; U es una **máquina de Turing** —4 cintas, 49 estados, 3 195 transiciones, alfabeto {0, 1, B}— que recibe
la máquina como una cadena de ceros y unos. Su tabla nunca cambia; el archivo `U.jff` la contiene completa y
JFLAP la ejecuta con los mismos resultados ([Ejercicio 2, sección 6](02-mtu-jflap.md#6-la-máquina-universal-propia-dentro-de-jflap)).

## Codificación

La pestaña ofrece dos esquemas (lista *Esquema de codificación*):

**Binario de Hopcroft, Motwani y Ullman (2007, §9.1.2)**, que es el que lee U.

* Estados q₁, q₂, …: q₁ es el inicial y q₂ el de aceptación. Símbolos X₁ = 0, X₂ = 1, X₃ = B y los demás a
  continuación. Direcciones D₁ = L y D₂ = R.
* δ(qᵢ, Xⱼ) = (qₖ, Xₗ, Dₘ) se escribe `0ⁱ 1 0ʲ 1 0ᵏ 1 0ˡ 1 0ᵐ`.
* ⟨M⟩ son los códigos de las transiciones separados por `11`, y ⟨M, w⟩ = ⟨M⟩ `111` ⟨w⟩, con cada símbolo Xⱼ de
  w escrito como 0ʲ y separado del siguiente por un `1`.

La descripción completa, con sus dos ajustes respecto del libro (entradas que no son binarias y varios estados
de aceptación), está en el [documento de la Práctica 8](../practica8/03-maquina-universal.md#codificación-m-w).

**Unario con `D` y `F`**, que es el de la máquina universal de una cinta que se usó en JFLAP; está definido en
el [Ejercicio 2](02-mtu-jflap.md#3-esquema-de-codificación). Sirve para generar desde el software las entradas
que se pegan en JFLAP.

Las dos codificaciones describen la misma máquina. La diferencia que importa es dónde queda el conjunto F: en
el esquema binario está implícito (q₂ es el único estado de aceptación) y en el unario se escribe después de
`F`.

## 3.1 Codificar y decodificar

Al entrar en la pestaña se elige el esquema y se escribe la cadena w. *Codificar la máquina de la pestaña 12*
escribe ⟨M, w⟩ en el cuadro y muestra cómo se obtuvo: el número de cada estado y de cada símbolo y el código de
cada transición.

![Codificación de la máquina del 404 con w = 0110](../../evidencias/practica9/app/404-codificacion.png)

*Decodificar* hace el camino inverso con lo que haya en el cuadro: muestra la séptupla y la tabla δ de la
máquina que la cadena describe, y la entrada w. Los nombres originales no forman parte del código, así que los
estados son q1, q2, … y los símbolos se nombran por su número (0, 1, B y después a, b, …). *Usar la máquina
decodificada en la pestaña 12* la carga en el simulador directo, donde se puede dibujar y recorrer paso a paso.

![La máquina que describe la codificación](../../evidencias/practica9/app/404-decodificacion.png)

La misma máquina en el esquema unario (blanco = `1`, estado inicial = `1`, `F111` al final):

![Esquema unario de la máquina del 404](../../evidencias/practica9/app/404-unaria.png)

Una cadena que no es una codificación se rechaza con el motivo (aquí, un símbolo que no es 0 ni 1). También se
indica si falta el `111`, si una transición no tiene sus cinco campos o si hay dos transiciones para el mismo
estado y símbolo.

![Codificación inválida](../../evidencias/practica9/app/codificacion-invalida.png)

## 3.2 Ejecutar en U

*Ejecutar en U* pone el contenido del cuadro en la cinta 1 de U y la ejecuta hasta que se detiene o hasta el
*Límite de pasos de U*. Se informa:

* el resultado de U (**acepta**, **rechaza** o **inconcluso**), cuántos pasos propios dio y cuántos pasos de M
  simuló con ellos;
* el resultado de la simulación directa de M con w, y si los dos recorridos coinciden;
* un visor de **ciclos**. Cada ciclo de U simula un paso de M, y con *Ciclo siguiente*, *Ciclo anterior*,
  *Primer ciclo* y *Último ciclo* se recorre la ejecución hacia adelante y hacia atrás. En cada ciclo se ven las
  cintas 2, 3 y 4 de U (la izquierda de la cabeza de M, su estado y la celda leída con lo que sigue), la cinta
  de M reconstruida a partir de ellas con la cabeza resaltada, la descripción instantánea según U junto a la de
  la simulación directa, y **qué código de la cinta 1 aplicará U** y a qué transición de M corresponde.

U al empezar: copió ⟨w⟩ a su cinta 4 y escribió `0` (q₁) en la cinta 3.

![Ciclo 0](../../evidencias/practica9/app/404-ciclo-0.png)

Dos ciclos después: M está en q1 (que en el código es q₃, `000`), con `00` a la izquierda de la cabeza y `10` a
la derecha. U aplicará el código número 5.

![Ciclo 2](../../evidencias/practica9/app/404-ciclo-2.png)

*Ciclo anterior*:

![Retroceso al ciclo 1](../../evidencias/practica9/app/404-ciclo-retroceso.png)

Último ciclo: la cinta 3 contiene `00`, que es q₂, y U pasa a su estado `acepta`.

![Último ciclo: U acepta](../../evidencias/practica9/app/404-ciclo-final.png)

**M rechaza.** La máquina de los paréntesis balanceados (406) con `(()`: en el último ciclo ningún código de la
cinta 1 empieza con el estado y el símbolo actuales, U llega al `111` y pasa a su estado `rechaza`.

![U rechaza cuando M rechaza](../../evidencias/practica9/app/406-rechaza.png)

**M no se detiene.** La máquina del 402 genera cadenas sin parar. U tampoco se detiene: con un límite de 60 000
pasos alcanzó a simular 120 pasos de M y el resultado es **inconcluso**, igual que el de la simulación directa
con su propio límite. Los 120 pasos simulados coinciden con los primeros 120 de la simulación directa.

![U no se detiene si M no se detiene](../../evidencias/practica9/app/402-inconcluso.png)

### U solo necesita la cadena

El cuadro de la codificación es editable: se puede **pegar una cadena que no salió de la pestaña 12**. Aquí se
pegó ⟨M, 0011⟩ para la máquina de 0ⁿ1ⁿ del ejemplo 8.2 de Hopcroft, Motwani y Ullman, que no está cargada en
ninguna parte del programa. *Decodificar* muestra la máquina que describe (X e Y aparecen como a y b, porque los
nombres no viajan en el código):

![Decodificación de una cadena pegada](../../evidencias/practica9/app/pegada-decodificacion.png)

y *Ejecutar en U* la ejecuta: acepta después de simular los 13 pasos de M.

![Ejecución de una cadena pegada](../../evidencias/practica9/app/pegada-ejecucion.png)

Esto es lo que distingue a U de un simulador: la máquina ejecutada no existe en el programa más que como el
texto de ese cuadro. (Para llenar la columna «M directa» el software decodifica la cadena; U no usa esa
decodificación.)

Si se elige el esquema unario, la cadena se decodifica y se vuelve a codificar en binario antes de ejecutarla,
porque U lee el esquema binario; la pestaña lo indica.

## 3.3 Reporte

En *Reporte* se escriben varias cadenas y cada una se ejecuta dos veces: directamente en la máquina de la
pestaña 12 y en U con su codificación. Para cada cadena se informa el resultado y los pasos de M, la cinta
final, el resultado de U, los pasos de M que simuló, los pasos propios de U, la longitud de ⟨M, w⟩ y si los dos
recorridos coinciden. *Guardar reporte (.md)* lo exporta con ⟨M⟩ y la definición de la máquina.

La máquina del 393 con las doce cadenas de la Práctica 8:

![Reporte de la máquina universal](../../evidencias/practica9/app/393-reporte.png)

## Cómo trabaja U

El diseño de U —qué guarda en cada cinta, qué hace en cada ciclo, sus 49 estados agrupados por fase y sus 79
reglas— está en el [documento de la Práctica 8](../practica8/03-maquina-universal.md#diseño-de-u), donde se
presentó como puntaje adicional. En resumen:

| Cinta | Contenido |
|---|---|
| 1 | ⟨M, w⟩. Solo se lee |
| 2 | Las celdas de M a la izquierda de su cabeza, cada una como 0ʲ1 |
| 3 | El estado de M, como 0ⁱ |
| 4 | La celda que M lee y las de su derecha, cada una como 0ʲ1, en orden inverso |

En cada ciclo U (1) acepta si la cinta 3 es `00`; (2) busca en la cinta 1 el código cuyo estado coincide con la
cinta 3 y cuyo símbolo coincide con el último bloque de la cinta 4; (3) si llega al `111` sin encontrarlo,
rechaza; (4) si lo encuentra, copia el estado nuevo a la cinta 3, sustituye el bloque de la celda leída y, según
la dirección, pasa un bloque de la cinta 4 a la 2 o de la 2 a la 4. Lo nuevo de esta práctica es la pestaña 13:
ejecutar una cadena pegada, recorrer los ciclos de U, la decodificación, el esquema unario y el reporte.

## Pruebas automatizadas

[`tests/test_practica9.py`](../../tests/test_practica9.py) tiene 179 pruebas, que se ejecutan con `pytest` en la
integración continua con Python 3.11, 3.12 y 3.13:

| Grupo | Qué comprueba |
|---|---|
| Esquema unario | El ejemplo del enunciado de la máquina universal de una cinta, símbolo por símbolo; la numeración; la ida y vuelta de siete máquinas con todas sus cadenas; entradas mal formadas |
| La MTU de una cinta en JFLAP | Que cada una de las 60 entradas guardadas es la que escribe el software y que la salida de JFLAP (`A` o `R`) coincide con la simulación directa; que con una máquina que no se detiene la MTU seguía corriendo; los recorridos con *Step* |
| La MTU de cuatro cintas de rcopstein | Que JFLAP 7.1 no la abre, y lo que responde con el formato corregido |
| La máquina universal propia | Que `U.jff` es la tabla que construye el software; que dentro de JFLAP da el mismo número de pasos en 31 ejecuciones; y los 733 pasos de una de ellas, uno por uno: estado, cuatro cintas y cuatro cabezas |
| Software | La ejecución de una codificación pegada; la transición que se aplica en cada ciclo; el reporte, con una máquina que no se detiene |
| Ejercicio 1 | La codificación del AFD; que la máquina de HaiTrieuNg respondió bien las doce cadenas y la de Kolesnikov no; el decididor del ejercicio 461 con las 127 cadenas de longitud 0 a 6, con una δ parcial y con entradas que no son un AFD |

Las pruebas de `tests/test_practica8.py` siguen comprobando que U reproduce, configuración por configuración,
las catorce máquinas de una cinta de la Lista 7.

```
$ python -m pytest tests/test_practica9.py -q
179 passed in 2.05s

$ python -m pytest -q
4294 passed in 37.90s
```

La ejecución en la integración continua está en [`evidencias/practica9/ci/`](../../evidencias/practica9/ci/).

## Uso desde Python

```python
from turing import cargar
from universal import (codificar, codificar_unaria, comparar, comparar_pareja, decodificar,
                       ejecutar_universal, reporte_universal, tabla_reporte_universal)

m = cargar("turing/practica8/L7-404.jff")
cod = codificar(m)
pareja = cod.pareja("0110")                    # ⟨M, w⟩ en binario
r = ejecutar_universal(pareja)                 # U solo recibe la cadena
print(r.resultado, r.pasos_m, r.pasos_u)       # acepta 5 733
for ciclo in r.ciclos:                         # lo que U tiene guardado de M en cada ciclo
    print(ciclo.paso_u, ciclo.cintas[1:], ciclo.descripcion(cod))

c = comparar_pareja(pareja)                    # la misma cadena, comparada con la simulación directa
print(c.coinciden, c.descripciones_universal)
print(decodificar(cod.codigo).resumen())       # la máquina que describe ⟨M⟩
print(codificar_unaria(m).pareja("0110"))      # la entrada para la máquina universal de JFLAP
print(tabla_reporte_universal(reporte_universal(m, ["", "1", "0110"])))
```

## Conclusiones

* Lo que hace universal a una máquina es que **la máquina simulada es un dato**. En la pestaña 13 eso se ve
  directamente: el programa no cambia entre una ejecución y otra, y se puede ejecutar una máquina que solo
  existe como texto pegado en un cuadro.
* U es una máquina de Turing de verdad, no un atajo: su tabla está en un archivo `.jff`, JFLAP la ejecuta y da,
  paso por paso, lo mismo que el software.
* La codificación es parte del diseño de la universal. Las dos que se usaron describen las mismas máquinas, pero
  cada universal solo entiende la suya; por eso el software traduce entre ambas.
* U hereda el comportamiento de M completo: acepta, rechaza o no se detiene. El límite de pasos y el resultado
  «inconcluso» de la Práctica 8 siguen siendo necesarios, ahora por partida doble: uno para M y otro para U.
* El costo de la universalidad es tiempo: cada paso de M le cuesta a U un recorrido de ⟨M⟩. Con cuatro cintas
  son cientos de pasos por paso; con una sola cinta, miles.

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley.

Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
