# Práctica 8 · Ejercicio 2. Máquinas de Turing en el software interactivo

[← Volver al índice](../../README.md)

El software de las prácticas anteriores se amplió con la pestaña **12. Máquina de Turing**. Permite definir una
máquina de Turing de una cinta, importarla de un `.jff` de JFLAP, dibujarla en el lienzo de la Práctica 5,
simularla paso a paso hacia adelante y hacia atrás, ejecutarla de corrido con un límite de pasos, procesar
varias cadenas a la vez y generar un reporte.

| Parte | Archivo |
|---|---|
| La máquina, su validación, la ejecución, las descripciones instantáneas, el reporte y el formato `.jff` (sin interfaz) | [`src/turing.py`](../../src/turing.py) |
| Posiciones de los estados y geometría de las flechas (Práctica 5) | [`src/visualizacion.py`](../../src/visualizacion.py) |
| Pestaña 12: solo conecta controles con lo anterior | [`src/app.py`](../../src/app.py) |
| Pruebas | [`tests/test_practica8.py`](../../tests/test_practica8.py) |
| Capturas de este documento | [`evidencias/practica8/app/`](../../evidencias/practica8/app/) |

La lógica está separada de la interfaz: `turing.py` no importa Flet y todo lo que hace se prueba con `pytest`
sin abrir una ventana. `app.py` no decide nada; pinta lo que el núcleo calcula. No se usa ninguna biblioteca que
simule o dibuje autómatas: el diagrama se traza con las primitivas del `Canvas` de Flet (círculos, líneas,
curvas y texto) a partir de las coordenadas que calcula `visualizacion.py`.

## Convenciones

* M = (Q, Σ, Γ, δ, q0, B, F), como en Hopcroft, Motwani y Ullman (2007, cap. 8). **Cada símbolo es un solo
  carácter**, porque ocupa una celda de la cinta.
* La máquina es **determinista** y sus movimientos son `L` y `R`.
* La cabeza **comienza sobre el primer símbolo de la entrada**. Con la cadena vacía comienza sobre un blanco.
* La máquina **se detiene** al entrar en un estado de aceptación o cuando δ no está definida para el estado y
  el símbolo actuales. **Acepta** si se detiene en un estado de F y **rechaza** si se detiene en otro.
* Si llega al límite de pasos sin detenerse, el resultado es **inconcluso**.
* Una **descripción instantánea** es X₁ ⋯ Xᵢ₋₁ q Xᵢ ⋯ Xₙ, con el estado escrito justo antes del símbolo leído.

## 2.1 Definición de la máquina

Al abrir la pestaña aparece cargada la máquina del ejercicio 393. Cada componente de la séptupla tiene su campo:
los estados, el alfabeto de entrada Σ, el alfabeto de cinta Γ, el blanco, el estado inicial y los estados de
aceptación. Las transiciones se escriben una por línea en el formato del enunciado,

```
estado_actual, símbolo_cinta > estado_siguiente, símbolo_escribir, dirección_movimiento
q0, a > q1, X, R
```

(también se aceptan `->` y `→` como separador, y `□` como sinónimo del blanco declarado). Si Q se deja vacío se
toman los estados que aparecen en las transiciones, y si Γ se deja vacío se toma Σ más el blanco y los símbolos
de las transiciones. *Aplicar definición* construye la máquina, la dibuja y muestra, al final de la pestaña, la
séptupla y δ como tabla con una fila por estado y una columna por símbolo de cinta.

![Pestaña 12 al abrir, con la máquina del 393](../../evidencias/practica8/app/definicion-393.png)

### Verificaciones

`MaquinaDeTuring.errores` revisa la definición y `desde_definicion` la rechaza con un mensaje que nombra la
transición o el símbolo culpable. Se comprueba que:

| Verificación | Mensaje |
|---|---|
| Los símbolos que las transiciones leen y escriben pertenecen a Γ | «La transición δ(q0, 0) = (q1, X, R) escribe 'X', que no pertenece al alfabeto de cinta Γ.» |
| El blanco no pertenece a Σ | «El blanco 'B' no puede pertenecer al alfabeto de entrada Σ.» |
| No hay dos transiciones para el mismo estado y el mismo símbolo | «Hay dos transiciones para el estado q0 y el símbolo 0: … La máquina debe ser determinista.» |
| El blanco pertenece a Γ y Σ ⊆ Γ | «El blanco 'B' debe pertenecer al alfabeto de cinta Γ.» |
| La dirección es L o R | «… tiene la dirección 'S'; debe ser L o R.» |
| Los estados de las transiciones, el inicial y los de aceptación pertenecen a Q | «El estado inicial 'p' no pertenece a Q.» |
| Cada símbolo es un solo carácter | «Cada símbolo debe ser un solo carácter y se encontró 'ab'.» |
| Cada renglón tiene la forma pedida | «Línea 3: se esperaba «estado, símbolo > estado, símbolo, dirección» …» |

El blanco dentro de Σ:

![El blanco no puede estar en Σ](../../evidencias/practica8/app/error-blanco-en-sigma.png)

Un símbolo que las transiciones usan y no está en Γ (se quitó X de Γ):

![Símbolo fuera de Γ](../../evidencias/practica8/app/error-simbolo-fuera-de-gamma.png)

### Importar de JFLAP

*Abrir .jff de JFLAP* lee un archivo del disco y la lista *Máquinas de Turing del repositorio* ofrece las
catorce máquinas de una cinta del Ejercicio 1 (`turing/practica8/L7-393.jff` a `L7-406.jff`). *Guardar .jff*
escribe la máquina actual, con las posiciones del dibujo, para abrirla en JFLAP.

![La máquina del 399 importada de su .jff](../../evidencias/practica8/app/importar-399.png)

JFLAP no guarda Σ ni Γ, y su blanco es el elemento vacío (`<read/>`). `leer_jff` lo resuelve así:

* Si el archivo lo escribió este software, Σ, Γ y el blanco vienen en un comentario XML que JFLAP ignora, y la
  máquina se recupera idéntica.
* Si lo escribió JFLAP, el blanco es `B` (o `□` si la máquina ya usa `B` como símbolo), Γ son los símbolos de
  las transiciones más el blanco y Σ es Γ sin el blanco. Se pueden corregir en el formulario.
* Un movimiento **S** se sustituye por un paso a la derecha y otro a la izquierda con un estado intermedio
  (`sin_estacionarios`), como se explica en el [Ejercicio 1](01-maquinas-de-turing-jflap.md#el-movimiento-s).
* Se entienden los comodines de JFLAP `~` (cualquier símbolo; al escribir, el mismo que se leyó) y `!X`
  (cualquiera menos X), que se desarrollan en transiciones explícitas.
* Un archivo con más de una cinta se rechaza con un mensaje: la pestaña simula máquinas de una cinta. (El
  núcleo sí tiene una máquina multicinta, `MaquinaMulticinta`, con la que se prueban los ejercicios 407 y 408 y
  se ejecuta la máquina universal.)

## 2.2 Simulación gráfica

Se escribe la cadena en *Cadena w* y se usan los cuatro botones: *Paso siguiente*, *Paso anterior*, *Reiniciar*
y *Ejecutar de corrido*. `Simulacion` calcula los pasos (hasta el límite) y la interfaz solo mueve un cursor
sobre ellos, por eso retroceder es inmediato y siempre exacto.

En cada paso se muestran:

* **La cinta**, con una casilla por celda visitada y un blanco más a cada lado. La casilla de la cabeza está
  resaltada y tiene una flecha encima; en verde, la celda que se acaba de escribir. Debajo de cada casilla está
  su posición respecto del inicio de la entrada (0 es la celda donde empezó la cabeza; las negativas son las
  que la máquina abrió a la izquierda).
* **El estado actual**, la posición de la cabeza, el símbolo que lee y **la operación realizada**: el símbolo
  leído, el símbolo escrito y el movimiento.
* **El diagrama**, con el estado actual y la transición recién usada resaltados. Cada flecha se rotula
  `lee / escribe, movimiento`; si entre dos estados hay varias transiciones, cada una ocupa un renglón y solo se
  resalta la usada. Los estados se pueden arrastrar.
* **La sucesión de descripciones instantáneas** desde la inicial hasta el paso actual, y la misma información
  como tabla.

Configuración inicial de `0011` en la máquina del 393 (la cabeza sobre el primer símbolo):

![Paso 0](../../evidencias/practica8/app/393-0011-paso-0.png)

Primer paso: δ(q0, 0) = (q1, X, R). La celda 0 quedó escrita con X y la cabeza pasó a la celda 1.

![Paso 1](../../evidencias/practica8/app/393-0011-paso-1.png)

En el paso 5 la cabeza salió por la izquierda de la entrada: la cinta creció con la celda −1.

![Paso 5: la cinta crece a la izquierda](../../evidencias/practica8/app/393-0011-paso-5.png)

*Paso anterior* regresa al paso 4:

![Retroceso al paso 4](../../evidencias/practica8/app/393-0011-retroceso.png)

*Ejecutar de corrido* lleva al final: la máquina se detiene en qf y la cadena queda aceptada en 19 pasos. Debajo
del diagrama están las 20 descripciones instantáneas del recorrido.

![Final de 0011: aceptada](../../evidencias/practica8/app/393-0011-final.png)

![Descripciones instantáneas y recorrido](../../evidencias/practica8/app/393-0011-descripciones.png)

Una cadena rechazada, `011`: a un 1 le falta pareja, q2 llega al blanco y δ(q2, B) no está definida.

![Final de 011: rechazada](../../evidencias/practica8/app/393-011-final.png)

### La cinta crece hacia ambos lados

La cinta se guarda como el tramo visitado (`Configuracion.cinta`) y solo crece, con un blanco, cuando la cabeza
sale de él por la derecha o por la izquierda; `Configuracion.origen` recuerda dónde quedó la celda 0. La máquina
del 399 (unario a binario) escribe su contador en celdas que estaban en blanco a la izquierda de la entrada:

![399 con 111, paso 2](../../evidencias/practica8/app/399-111-paso-2.png)

![399 con 111, paso 8](../../evidencias/practica8/app/399-111-paso-8.png)

![399 con 111, final: 11 en las celdas −2 y −1](../../evidencias/practica8/app/399-111-final.png)

### Límite de pasos: inconcluso no es rechazo

Una máquina de Turing puede no detenerse, y no hay un procedimiento general para saberlo de antemano. Por eso
la simulación tiene un *Límite de pasos* que se puede cambiar (10 000 al abrir). Si la máquina llega al límite
sin haberse detenido, el resultado es **INCONCLUSO**, en naranja, y la explicación dice que no es un rechazo:
con un límite mayor la misma cadena podría resultar aceptada, rechazada o seguir inconclusa.

La máquina del 402 genera aa, aaaa, aaaaaa, … y no se detiene nunca. Con el límite en 363 pasos:

![402: inconcluso después de 363 pasos](../../evidencias/practica8/app/402-inconcluso-final.png)

## 2.3 Verificación y reporte

En *Reporte de varias cadenas* se escriben las cadenas separadas por comas o por renglones (λ es la vacía) y
*Generar reporte* ejecuta cada una con el límite de pasos vigente. Para cada cadena se informa el **resultado**
(acepta, rechaza o inconcluso), el **número de pasos**, el **contenido final de la cinta** y el estado en que
quedó la máquina. *Guardar reporte (.md)* lo exporta como tabla de Markdown junto con la definición de la
máquina y el límite usado.

La máquina del 395 (aⁿbⁿcⁿ) con diez cadenas:

![Reporte de la máquina del 395](../../evidencias/practica8/app/395-reporte.png)

La máquina del 403, que no se detiene, con un límite de 500 pasos: el reporte la marca como inconclusa y muestra
lo que alcanzó a escribir.

![Reporte inconcluso de la máquina del 403](../../evidencias/practica8/app/403-reporte-inconcluso.png)

## 2.4 Pruebas automatizadas

[`tests/test_practica8.py`](../../tests/test_practica8.py) tiene 208 pruebas. Se ejecutan con `pytest` y, en
la integración continua, con Python 3.11, 3.12 y 3.13.

| Grupo | Qué comprueba |
|---|---|
| Definición y validación | El formato de las transiciones; los errores de la tabla de arriba, uno por uno; la deducción de Γ y el blanco `□` |
| Un movimiento y la cinta | La cabeza empieza en el primer símbolo; las descripciones instantáneas del ejemplo 8.2 de HMU, una por una; **la cinta crece por la derecha, por la izquierda y por ambos lados**, solo una celda cada vez que la cabeza sale del tramo visitado |
| Máquina que no se detiene | Con límites de 1, 10 y 250 pasos el resultado es **inconcluso** y no rechazo; el límite no cambia el resultado de una máquina que sí se detiene; los generadores 402 y 403 escriben las cadenas en el orden correcto |
| Máquinas de la Lista 7 | Cada `.jff` es la máquina del catálogo; cada reconocedor contra la definición de su lenguaje en **todas** las cadenas hasta longitud 9 (o 7 con tres símbolos); cada función contra su resultado en todas las entradas hasta longitud 8, incluida la posición final de la cabeza; cada máquina se detiene con toda cadena sobre Γ |
| Coincidencia con JFLAP | Las mismas cadenas que se probaron en JFLAP: el resultado de *Multiple Run*, la salida de *Multiple Run (Transducer)*, el número de pasos, el estado y la cinta final, y **cada configuración de *Step***, leídos de `evidencias/practica8/jflap/` |
| Simulación, dibujo y reporte | Avanzar, retroceder y reiniciar; el estado y la transición que se resaltan; los rótulos `lee / escribe, movimiento` del dibujo; la tabla de δ; el reporte con acepta, rechaza e inconcluso |
| Archivos `.jff` | Ida y vuelta de las catorce máquinas; un archivo como los que guarda JFLAP; el movimiento S; los comodines; archivos que no son máquinas de una cinta |
| Multicinta | La multiplicación (407) para todos los factores de 0 a 4 y la 408 paso a paso |
| Máquina universal | La codificación, la decodificación y que U reproduce cada configuración de las catorce máquinas (véase el [puntaje adicional](03-maquina-universal.md)) |

Resultado de la ejecución local (toda la batería del repositorio, con las prácticas anteriores):

```
$ python -m pytest -q
........................................................................ [  1%]
…
4115 passed in 45.47s
```

y solo las de esta práctica:

```
$ python -m pytest tests/test_practica8.py -q
208 passed in 2.41s
```

La ejecución en la integración continua está en [`evidencias/practica8/ci/`](../../evidencias/practica8/ci/).

## Uso desde Python

```python
from turing import INCONCLUSO, Simulacion, cargar, desde_definicion, reporte, tabla_reporte

m = desde_definicion("q0, q1, q2, q3, q4", "0, 1", "0, 1, X, Y, B", "B", "q0", "q4", """
    q0, 0 > q1, X, R
    q0, Y > q3, Y, R
    q1, 0 > q1, 0, R
    q1, Y > q1, Y, R
    q1, 1 > q2, Y, L
    q2, 0 > q2, 0, L
    q2, Y > q2, Y, L
    q2, X > q0, X, R
    q3, Y > q3, Y, R
    q3, B > q4, B, R""")                       # 0ⁿ1ⁿ, el ejemplo 8.2 de HMU
r = m.ejecutar("0011", limite=1000)
print(r.resultado, r.pasos, r.cinta)            # acepta 13 XXYY

sim = Simulacion(m, "0011")
print(" ⊢ ".join(sim.descripciones()))          # q0 0011 ⊢ X q1 011 ⊢ X0 q1 11 ⊢ …
sim.avanzar(); sim.avanzar(); sim.retroceder()
print(sim.actual.config.descripcion(), "|", sim.explicar())

generador = cargar("turing/practica8/L7-403.jff")
r = generador.ejecutar("", limite=133)
print(r.resultado == INCONCLUSO, r.cinta)       # True #0#1#00#01#10#11#000#
for fila in tabla_reporte(reporte(m, ["", "01", "001", "0011"])):
    print(fila)
```

## Conclusiones

* El simulador reproduce a JFLAP: en las dieciséis máquinas y las 133 cadenas probadas coinciden el resultado,
  el número de pasos, la cinta final y cada descripción instantánea. La comparación está automatizada, de modo
  que un cambio que rompa la coincidencia hace fallar la integración continua.
* Separar la máquina de la interfaz permitió reutilizar el lienzo de la Práctica 5 sin tocarlo: la máquina se
  presenta al dibujo como un autómata cuyo «símbolo» es la etiqueta `lee / escribe, movimiento`, igual que se
  hizo con los autómatas de pila.
* Guardar el recorrido completo (y no solo la configuración actual) hace que retroceder sea trivial. El costo es
  memoria proporcional al número de pasos, y el límite de pasos lo acota.
* El límite de pasos no es un detalle de implementación: es la consecuencia práctica de que el problema de la
  detención es indecidible. El software no puede distinguir una máquina que tarda mucho de una que no termina,
  y lo dice: inconcluso.
* La validación de la definición evita errores que en JFLAP pasan inadvertidos, porque JFLAP no pide Σ ni Γ:
  un símbolo mal escrito en una transición se convierte, sin aviso, en un símbolo nuevo.

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley.

Rodger, S. H., y Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones and
Bartlett.

Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
