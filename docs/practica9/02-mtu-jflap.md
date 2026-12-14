# Práctica 9 · Ejercicio 2. Máquina de Turing universal en JFLAP

[← Volver al índice](../../README.md)

Se probaron en JFLAP 7.1 las dos máquinas universales de los repositorios que indica la práctica, se eligió la
que funciona, se documentó su esquema de codificación y se usó para ejecutar seis máquinas de Turing de la
Lista 7, codificadas aquí, con las mismas cadenas de la Práctica 8. Además se ejecutó en JFLAP la máquina
universal propia (la del software).

| Repositorio | Confirmación probada | Archivo |
|---|---|---|
| [lyhng/universal-tm](https://github.com/lyhng/universal-tm) | `1ddbfb7` (12 de mayo de 2018) | `src/main.jff` |
| [rcopstein/universal-turing-machine](https://github.com/rcopstein/universal-turing-machine) | `6103b3a` (18 de marzo de 2017) | `Universal Turing Machine.jff` |

Los archivos de esos repositorios no se copian aquí: `python herramientas/practica9_repos.py` los descarga en
`externos/`. **Las máquinas universales son de sus autores; las codificaciones de las máquinas y de sus
entradas, y todas las pruebas, son propias**: las escribe `codificar_unaria`
([`src/universal.py`](../../src/universal.py)) a partir de las máquinas de la Práctica 8, las ejecuta
`herramientas/practica9_jflap.py` en la ventana de JFLAP y este documento lo arma
`herramientas/practica9_documentos.py` con lo que JFLAP respondió
([`evidencias/practica9/jflap/`](../../evidencias/practica9/jflap/)).

## 1. Las dos candidatas

| | lyhng/universal-tm | rcopstein/universal-turing-machine |
|---|---|---|
| Cintas | 1 | 4 |
| Tamaño | 10 nodos en el nivel superior (8 bloques y los estados `accept` y `reject`); 140 estados y 306 transiciones en total | 35 estados y 89 transiciones |
| Recursos de JFLAP | Bloques, movimiento `S`, comodines `~` y `!` | Movimiento `S` y comodín `~` |
| Encabezado del archivo | «Created with JFLAP 6.4» | «Created with JFLAP 6.4» |
| Codificación | Unaria con unos; `0` separa los campos, `D` empieza cada transición y `F` la lista de estados de aceptación. La entrada va primero | Binaria, basada en Hopcroft: ceros para los números, `1` separa los campos, `11` las transiciones y `111` la entrada, que va al final |
| ¿Se pueden describir los estados de aceptación de M? | **Sí**, después de `F` | **No**: no forman parte del código |
| ¿M puede leer y escribir el blanco? | **Sí**: el blanco es el símbolo `1` | **No**: no hay código para el blanco |
| Respuesta | Deja `A` o `R` en la cinta y se detiene en un estado final. Se lee con *Multiple Run (Transducer)* | Se detiene en su estado final, o se detiene en otro («la ejecución se interrumpe») |

## 2. Prueba de ambas en JFLAP 7.1

### rcopstein/universal-turing-machine: no abre

*File > Open* falla. El archivo declara cada estado como un bloque (`<block>`) con una máquina interna vacía, y
JFLAP 7.1 no admite bloques en una máquina de varias cintas: solo los construye en las máquinas de una cinta.
Este es el error que da JFLAP 7.1 al leerlo ([`rcopstein/error.txt`](../../evidencias/practica9/jflap/rcopstein/error.txt)):

```
JFLAP 7.1 no pudo abrir Universal Turing Machine.jff:
java.lang.ClassCastException: class automata.turing.TuringMachine cannot be cast to class automata.turing.TuringMachineBuildingBlocks (automata.turing.TuringMachine and automata.turing.TuringMachineBuildingBlocks are in unnamed module of loader 'app')
    at automata.turing.TuringMachine.createInnerTM(TuringMachine.java:256)
    at file.xml.AutomatonTransducer.createState(AutomatonTransducer.java:187)
    at file.xml.AutomatonTransducer.addBlocks(AutomatonTransducer.java:243)
    at file.xml.AutomatonTransducer.readBlocks(AutomatonTransducer.java:490)
    at file.xml.AutomatonTransducer.readAutomaton(AutomatonTransducer.java:418)
    at file.xml.AutomatonTransducer.fromDOM(AutomatonTransducer.java:409)
    at file.XMLCodec.decode(XMLCodec.java:71)
    at JflapTuring.uno(JflapTuring.java:308)
```

Para saber si el problema era solo de formato se hizo una copia que cambia `<block>` por `<state>` y nada más
(`rcopstein_con_estados` en `herramientas/practica9_repos.py`: los mismos 35 estados, las mismas 89
transiciones). Esa copia sí abre. Como es una máquina de cuatro cintas, se recorrió con el simulador de *Step*
(la tabla de *Multiple Run* de JFLAP 7.1 no es confiable con varias cintas; véase la
[Práctica 8](../practica8/01-maquinas-de-turing-jflap.md#nota-sobre-las-máquinas-multicinta-en-jflap-71)). Se
le dieron los cuatro ejemplos de su informe y tres pruebas propias con la máquina de un solo estado
δ(Q1, 0) = (Q1, 0, R):

| Caso | Cadena de M | Entrada | Lo esperado | JFLAP | Pasos |
|---|---|---|---|---|---|
| ejemplo del informe | `0001` | `010101010011010010010100111010… (35 símbolos)` | se detiene en el estado final | se detiene en su estado final | 384 |
| ejemplo del informe | `0101` | `010101010011010010010100111010… (36 símbolos)` | se detiene en el estado final | se detiene en su estado final | 446 |
| ejemplo del informe | `0001` | `010101001001100101010010011001… (53 símbolos)` | se detiene en el estado final | se detiene en su estado final | 525 |
| ejemplo del informe | `0101` | `010101001001100101010010011001… (54 símbolos)` | la ejecución se interrumpe | se detiene en C6, que no es final | 419 |
| δ(Q1, 0) = (Q1, 0, R) | `00` | `0101010100111010` | — | se detiene en su estado final | 126 |
| δ(Q1, 0) = (Q1, 0, R) | `01` | `01010101001110100` | — | se detiene en C6, que no es final | 115 |
| δ(Q1, 0) = (Q1, 0, R) | `λ` | `0101010100111` | — | se detiene en C6, que no es final | 45 |

Con el formato corregido reproduce los cuatro ejemplos de su informe. Pero las pruebas propias muestran cuándo
«acepta»: **cuando M se queda sin transición con la cabeza sobre un blanco** (con `00` la máquina de un estado
recorre los dos ceros y se detiene en el blanco: acepta; con `01` se detiene sobre el 1: rechaza). No hay
estados de aceptación en el código, y como tampoco hay código para el blanco, M no puede tener una transición
como δ(q, B) = (p, B, L). Con la cadena vacía, además, se detiene sin llegar a su estado final.

Las catorce máquinas de una cinta de la Práctica 8 tienen transiciones que leen el blanco (así saben dónde
termina la entrada) y las que reconocen un lenguaje o calculan una función aceptan por estado. **Ninguna se
puede escribir en esa codificación**, así que esta máquina, aun corregida, no sirve para ejecutarlas.

### lyhng/universal-tm: abre y funciona

Abre sin cambios (JFLAP pregunta el tipo de máquina: *Turing Machine with Building Blocks*). Se le dieron las
60 entradas propias de la sección 5 y respondió bien **todas**.

![La máquina universal de una cinta en el editor de JFLAP](../../evidencias/practica9/jflap/lyhng/L7-404/diagrama.png)

Los archivos de prueba del repositorio documentan errores de versiones anteriores con casos límite. Por eso
entre las entradas propias hay, a propósito, la cadena vacía con todas las máquinas, una máquina que no tiene
transición desde su configuración inicial (la 401 con λ) y cadenas con símbolos para los que M no tiene
transición: todas respondieron bien.

### Elección

**Se usa lyhng/universal-tm**: funciona en JFLAP 7.1 tal como se distribuye, su codificación incluye los
estados de aceptación y el blanco (así que puede describir cualquier máquina de Turing de una cinta con
movimientos L y R) y distingue aceptar de rechazar.

## 3. Esquema de codificación

Se define antes de probar. Sea M = (Q, Σ, Γ, δ, q₀, B, F) una máquina de Turing determinista de una cinta con
movimientos L y R.

| Elemento | Código |
|---|---|
| **Estados** | Se numeran 1, 2, 3, … y el estado número i se escribe con i unos. **El estado inicial es el 1** (`1`); los demás, en el orden en que aparecen en Q |
| **Símbolos de cinta** | Se numeran 1, 2, 3, … y el símbolo número j se escribe con j unos. **El blanco es el 1** (`1`); los demás, en el orden de Γ. Σ no se codifica aparte: sus símbolos ya están en Γ |
| **Direcciones** | L = `1`, R = `11` |
| **Una transición** δ(qᵢ, Xⱼ) = (qₖ, Xₗ, D) | `D` seguida de los cinco códigos separados por `0`: `D` qᵢ `0` Xⱼ `0` qₖ `0` Xₗ `0` D |
| **Estados de aceptación** | `F` seguida de sus códigos separados por `0`. Si F = ∅ queda la `F` sola |
| **La cadena w** | Los códigos de sus símbolos separados por `0`. Si w = λ no se escribe nada |
| **La entrada de la MTU** | ⟨w⟩ ⟨δ⟩ ⟨F⟩: la cadena, todas las transiciones y los estados de aceptación, sin nada entre ellos |

Observaciones:

* El alfabeto de la MTU es {`0`, `1`, `D`, `F`} más los símbolos con que marca la cinta. El `0` nunca es un
  código: solo separa. El mismo grupo de unos significa cosas distintas según el campo (`11` es el segundo
  estado, el segundo símbolo o R).
* El orden de las transiciones no importa. Se escriben en el orden de la definición de M.
* La cabeza de M empieza sobre el primer símbolo de w, y la de la MTU sobre el primer símbolo de su entrada.
* **Detención.** La MTU simula a M hasta que M no tiene transición para el estado y el símbolo actuales.
  Entonces compara el estado con la lista de `F`: si está, escribe `A`; si no, `R`. Es el mismo criterio de la
  Práctica 8 siempre que de un estado de aceptación no salgan transiciones; por eso `codificar_unaria` omite
  las que salgan de un estado de F (en las máquinas de la Lista 7 no hay ninguna).
* Si M no se detiene, la MTU tampoco.

La decodificación (`decodificar_unaria`) hace el camino inverso y devuelve una máquina con estados q1, q2, … en
la que q1 es el inicial; sirve para comprobar que la cadena describe la máquina que se quería.

### Ejemplo: la máquina del ejercicio 404 con w = 0110

| Estado de M | Código |
|---|---|
| q0 (inicial) | `1` |
| q1 | `11` |
| q2 (aceptación) | `111` |

| Símbolo de M | Código |
|---|---|
| B (blanco) | `1` |
| 0 | `11` |
| 1 | `111` |

| Transición de M | Código |
|---|---|
| δ(q0, 0) = (q0, 0, R) | `D101101011011` |
| δ(q0, 1) = (q1, 0, R) | `D10111011011011` |
| δ(q0, B) = (q2, B, R) | `D101011101011` |
| δ(q1, 0) = (q1, 0, R) | `D11011011011011` |
| δ(q1, 1) = (q0, 1, R) | `D110111010111011` |
| δ(q1, B) = (q2, B, R) | `D1101011101011` |

Estados de aceptación: `F111`. Cadena w = `0110`: `1101110111011`. La entrada de la MTU, de 103 símbolos:

```
1101110111011D101101011011D10111011011011D101011101011D11011011011011D110111010111011D1101011101011F111
```

## 4. Cómo procesa la MTU esa entrada

La máquina tiene una sola cinta, así que guarda todo sobre la propia entrada, con marcas. Sus ocho bloques
forman un ciclo (las frases entre comillas son las notas que sus autores dejaron en el archivo):

| Bloque | Qué hace |
|---|---|
| `init` | «Marca el primer estado y la cabeza»: señala que el estado actual es el 1 y pone la marca de la cabeza de M sobre el primer símbolo de w. Si no hay transiciones pasa directo a `final` |
| `find_state` | «Busca las transiciones del estado actual»: recorre los segmentos `D` comparando su primer campo con el estado actual, unario contra unario |
| `find_input` | «Encuentra la transición correcta comparando la entrada con la condición»: compara el segundo campo con el símbolo que está bajo la cabeza de M. Si ningún segmento coincide llega a `F` y pasa a `final` |
| `write_state` | «Actualiza el estado» con el tercer campo |
| `write_tape` | «Escribe en la cinta de la máquina simulada (recorre la entrada si hace falta)»: sustituye el símbolo bajo la cabeza por el cuarto campo. Como los códigos son unarios y de longitud distinta, tiene que desplazar el resto de la cinta |
| `move_head` | «Mueve la cabeza» según el quinto campo |
| `reset` | Quita las marcas de la búsqueda y regresa a `find_state` |
| `final` | «Se detiene si no hay transición. Compara el estado actual con los finales»: escribe `A` y va a `accept`, o escribe `R` y va a `reject` |

`accept` y `reject` son los dos estados finales de la MTU: en JFLAP siempre termina en *Accept*, y la respuesta
es la letra que deja en la cinta, que se lee en la columna *Output* de *Multiple Run (Transducer)*.

Es el mismo ciclo de la máquina universal de Hopcroft, Motwani y Ullman (2007, §9.2.3) y de la máquina propia
de la Práctica 8 (buscar la transición, cambiar el estado, escribir, mover), pero con una sola cinta: por eso
cada paso de M le cuesta miles de pasos, casi todos en recorrer la cinta de un extremo a otro.

## 5. Pruebas

Se codificaron seis máquinas de la Lista 7 y cada una se ejecutó con **todas** las cadenas con que se probó en
la Práctica 8: 60 entradas, 37 que M acepta y 23 que rechaza, con la cadena vacía en
todas. «M directa» es el resultado de la máquina original (el mismo que dio JFLAP en la Práctica 8); «Salida de
la MTU» es la columna *Output* de *Input > Multiple Run (Transducer)*; «Pasos de la MTU» son los que dio hasta
detenerse.

| Máquina | Qué hace | Símbolos de ⟨M⟩ | Cadenas | M acepta | M rechaza | MTU = M directa |
|---|---|---|---|---|---|---|
| L7-393 | L = {w ∈ {0,1}* : w tiene la misma cantidad de 0 que de 1} | 265 | 12 | 6 | 6 | sí |
| L7-395 | L = {aⁿbⁿcⁿ : n ≥ 0} | 445 | 12 | 5 | 7 | sí |
| L7-401 | f(1ⁿ) = n mod 3, con n ≥ 1 en unario; el residuo queda como un dígito | 141 | 8 | 7 | 1 | sí |
| L7-404 | Máquina dada: cambia por 0 los unos primero, tercero, quinto, … | 90 | 7 | 7 | 0 | sí |
| L7-405 | f(1ᵐ+1ⁿ) = 1ᵐ⁺ⁿ: suma en unario | 114 | 9 | 6 | 3 | sí |
| L7-406 | L = cadenas de paréntesis balanceados | 133 | 12 | 6 | 6 | sí |

En las 60 entradas la MTU deja `A` exactamente cuando M acepta y `R` exactamente cuando M rechaza.
`tests/test_practica9.py` comprueba, en cada ejecución de las pruebas, que cada entrada guardada es la que
escribe el software y que la salida de JFLAP coincide con la simulación directa.

### L7-393 · L = {w ∈ {0,1}* : w tiene la misma cantidad de 0 que de 1}

Es la máquina del [ejercicio 393](../practica8/01-maquinas-de-turing-jflap.md#l7-393--ejercicio-393) de la Práctica 8: 5 estados, 4 símbolos de cinta y 14 transiciones. ⟨M⟩ tiene 265 símbolos; las entradas completas están en [`turing/practica9/L7-393-unaria.txt`](../../turing/practica9/L7-393-unaria.txt).

Estados: q0 (inicial) = `1`, q1 = `11`, q2 = `111`, qf (aceptación) = `1111`, q3 = `11111`. Símbolos: B (blanco) = `1`, 0 = `11`, 1 = `111`, X = `1111`.

| Cadena w | Entrada de la MTU | M directa | Pasos de M | Salida de la MTU | Pasos de la MTU | ¿Coinciden? |
|---|---|---|---|---|---|---|
| `λ` | `D1011110101111011D101101101111… (265 símbolos)` | acepta | 1 | A | 8970 | sí |
| `01` | `110111D1011110101111011D101101… (271 símbolos)` | acepta | 7 | A | 50577 | sí |
| `10` | `111011D1011110101111011D101101… (271 símbolos)` | acepta | 7 | A | 51701 | sí |
| `0011` | `1101101110111D1011110101111011… (278 símbolos)` | acepta | 19 | A | 142302 | sí |
| `0110` | `1101110111011D1011110101111011… (278 símbolos)` | acepta | 17 | A | 127768 | sí |
| `100110` | `11101101101110111011D101111010… (285 símbolos)` | acepta | 31 | A | 241699 | sí |
| `0` | `11D1011110101111011D1011011011… (267 símbolos)` | rechaza | 1 | R | 8837 | sí |
| `1` | `111D1011110101111011D101101101… (268 símbolos)` | rechaza | 1 | R | 10512 | sí |
| `00` | `11011D1011110101111011D1011011… (270 símbolos)` | rechaza | 2 | R | 14590 | sí |
| `011` | `1101110111D1011110101111011D10… (275 símbolos)` | rechaza | 7 | R | 52765 | sí |
| `0010` | `110110111011D1011110101111011D… (277 símbolos)` | rechaza | 10 | R | 72857 | sí |
| `11010` | `11101110110111011D101111010111… (282 símbolos)` | rechaza | 21 | R | 171466 | sí |

![Multiple Run (Transducer) de la MTU con L7-393](../../evidencias/practica9/jflap/lyhng/L7-393/multiple.png)

### L7-395 · L = {aⁿbⁿcⁿ : n ≥ 0}

Es la máquina del [ejercicio 395](../practica8/01-maquinas-de-turing-jflap.md#l7-395--ejercicio-395) de la Práctica 8: 7 estados, 7 símbolos de cinta y 18 transiciones. ⟨M⟩ tiene 445 símbolos; las entradas completas están en [`turing/practica9/L7-395-unaria.txt`](../../turing/practica9/L7-395-unaria.txt).

Estados: q0 (inicial) = `1`, q1 = `11`, q4 = `111`, qf (aceptación) = `1111`, q2 = `11111`, q3 = `111111`, q5 = `1111111`. Símbolos: B (blanco) = `1`, a = `11`, b = `111`, c = `1111`, X = `11111`, Y = `111111`, Z = `1111111`.

| Cadena w | Entrada de la MTU | M directa | Pasos de M | Salida de la MTU | Pasos de la MTU | ¿Coinciden? |
|---|---|---|---|---|---|---|
| `λ` | `D1011011011111011D101111110111… (445 símbolos)` | acepta | 1 | A | 15023 | sí |
| `abc` | `11011101111D1011011011111011D1… (456 símbolos)` | acepta | 8 | A | 133506 | sí |
| `aabbcc` | `11011011101110111101111D101101… (468 símbolos)` | acepta | 23 | A | 399725 | sí |
| `aaabbbccc` | `110110110111011101110111101111… (480 símbolos)` | acepta | 46 | A | 817260 | sí |
| `aaaabbbbcccc` | `110110110110111011101110111011… (492 símbolos)` | acepta | 77 | A | 1393777 | sí |
| `a` | `11D1011011011111011D1011111101… (447 símbolos)` | rechaza | 1 | R | 14438 | sí |
| `ab` | `110111D1011011011111011D101111… (451 símbolos)` | rechaza | 2 | R | 30863 | sí |
| `abcc` | `1101110111101111D1011011011111… (461 símbolos)` | rechaza | 7 | R | 128911 | sí |
| `aabbc` | `110110111011101111D10110110111… (463 símbolos)` | rechaza | 13 | R | 205736 | sí |
| `acb` | `11011110111D1011011011111011D1… (456 símbolos)` | rechaza | 1 | R | 17421 | sí |
| `abcabc` | `11011101111011011101111D101101… (468 símbolos)` | rechaza | 7 | R | 129190 | sí |
| `cba` | `11110111011D1011011011111011D1… (456 símbolos)` | rechaza | 0 | R | 7863 | sí |

![Multiple Run (Transducer) de la MTU con L7-395](../../evidencias/practica9/jflap/lyhng/L7-395/multiple.png)

### L7-401 · f(1ⁿ) = n mod 3, con n ≥ 1 en unario; el residuo queda como un dígito

Es la máquina del [ejercicio 401](../practica8/01-maquinas-de-turing-jflap.md#l7-401--ejercicio-401) de la Práctica 8: 6 estados, 4 símbolos de cinta y 8 transiciones. ⟨M⟩ tiene 141 símbolos; las entradas completas están en [`turing/practica9/L7-401-unaria.txt`](../../turing/practica9/L7-401-unaria.txt).

Estados: q0 (inicial) = `1`, q1 = `11`, q2 = `111`, q4 = `1111`, q3 = `11111`, qf (aceptación) = `111111`. Símbolos: B (blanco) = `1`, 1 = `11`, 0 = `111`, 2 = `1111`.

| Cadena w | Entrada de la MTU | M directa | Pasos de M | Salida de la MTU | Pasos de la MTU | ¿Coinciden? |
|---|---|---|---|---|---|---|
| `1` | `11D101101101011D11011011101011… (143 símbolos)` | acepta | 3 | A | 12133 | sí |
| `11` | `11011D101101101011D11011011101… (146 símbolos)` | acepta | 4 | A | 16137 | sí |
| `111` | `11011011D101101101011D11011011… (149 símbolos)` | acepta | 5 | A | 20507 | sí |
| `1111` | `11011011011D101101101011D11011… (152 símbolos)` | acepta | 6 | A | 23535 | sí |
| `11111` | `11011011011011D101101101011D11… (155 símbolos)` | acepta | 7 | A | 27829 | sí |
| `111111` | `11011011011011011D101101101011… (158 símbolos)` | acepta | 8 | A | 32415 | sí |
| `1111111` | `11011011011011011011D101101101… (161 símbolos)` | acepta | 9 | A | 35659 | sí |
| `λ` | `D101101101011D11011011101011D1… (141 símbolos)` | rechaza | 0 | R | 1647 | sí |

![Multiple Run (Transducer) de la MTU con L7-401](../../evidencias/practica9/jflap/lyhng/L7-401/multiple.png)

### L7-404 · Máquina dada: cambia por 0 los unos primero, tercero, quinto, …

Es la máquina del [ejercicio 404](../practica8/01-maquinas-de-turing-jflap.md#l7-404--ejercicio-404) de la Práctica 8: 3 estados, 3 símbolos de cinta y 6 transiciones. ⟨M⟩ tiene 90 símbolos; las entradas completas están en [`turing/practica9/L7-404-unaria.txt`](../../turing/practica9/L7-404-unaria.txt).

Estados: q0 (inicial) = `1`, q1 = `11`, q2 (aceptación) = `111`. Símbolos: B (blanco) = `1`, 0 = `11`, 1 = `111`.

| Cadena w | Entrada de la MTU | M directa | Pasos de M | Salida de la MTU | Pasos de la MTU | ¿Coinciden? |
|---|---|---|---|---|---|---|
| `λ` | `D101101011011D10111011011011D1… (90 símbolos)` | acepta | 1 | A | 2827 | sí |
| `1` | `111D101101011011D1011101101101… (93 símbolos)` | acepta | 2 | A | 4990 | sí |
| `11` | `1110111D101101011011D101110110… (97 símbolos)` | acepta | 3 | A | 7412 | sí |
| `111` | `11101110111D101101011011D10111… (101 símbolos)` | acepta | 4 | A | 9807 | sí |
| `0110` | `1101110111011D101101011011D101… (103 símbolos)` | acepta | 5 | A | 11092 | sí |
| `1111` | `111011101110111D101101011011D1… (105 símbolos)` | acepta | 5 | A | 12435 | sí |
| `10101` | `11101101110110111D101101011011… (107 símbolos)` | acepta | 6 | A | 14147 | sí |

![Multiple Run (Transducer) de la MTU con L7-404](../../evidencias/practica9/jflap/lyhng/L7-404/multiple.png)

### L7-405 · f(1ᵐ+1ⁿ) = 1ᵐ⁺ⁿ: suma en unario

Es la máquina del [ejercicio 405](../practica8/01-maquinas-de-turing-jflap.md#l7-405--ejercicio-405) de la Práctica 8: 5 estados, 3 símbolos de cinta y 7 transiciones. ⟨M⟩ tiene 114 símbolos; las entradas completas están en [`turing/practica9/L7-405-unaria.txt`](../../turing/practica9/L7-405-unaria.txt).

Estados: q0 (inicial) = `1`, q1 = `11`, q2 = `111`, q3 = `1111`, qf (aceptación) = `11111`. Símbolos: B (blanco) = `1`, 1 = `11`, + = `111`.

| Cadena w | Entrada de la MTU | M directa | Pasos de M | Salida de la MTU | Pasos de la MTU | ¿Coinciden? |
|---|---|---|---|---|---|---|
| `+` | `111D101101011011D1011101101101… (117 símbolos)` | acepta | 4 | A | 12601 | sí |
| `1+` | `110111D101101011011D1011101101… (120 símbolos)` | acepta | 6 | A | 18141 | sí |
| `+1` | `111011D101101011011D1011101101… (120 símbolos)` | acepta | 6 | A | 18656 | sí |
| `1+1` | `110111011D101101011011D1011101… (123 símbolos)` | acepta | 8 | A | 24350 | sí |
| `11+111` | `110110111011011011D10110101101… (132 símbolos)` | acepta | 14 | A | 43384 | sí |
| `111+1` | `110110110111011D101101011011D1… (129 símbolos)` | acepta | 12 | A | 36196 | sí |
| `λ` | `D101101011011D10111011011011D1… (114 símbolos)` | rechaza | 0 | R | 1348 | sí |
| `11` | `11011D101101011011D10111011011… (119 símbolos)` | rechaza | 2 | R | 5370 | sí |
| `1+1+1` | `1101110110111011D101101011011D… (130 símbolos)` | rechaza | 3 | R | 9748 | sí |

![Multiple Run (Transducer) de la MTU con L7-405](../../evidencias/practica9/jflap/lyhng/L7-405/multiple.png)

### L7-406 · L = cadenas de paréntesis balanceados

Es la máquina del [ejercicio 406](../practica8/01-maquinas-de-turing-jflap.md#l7-406--ejercicio-406) de la Práctica 8: 4 estados, 4 símbolos de cinta y 8 transiciones. ⟨M⟩ tiene 133 símbolos; las entradas completas están en [`turing/practica9/L7-406-unaria.txt`](../../turing/practica9/L7-406-unaria.txt).

Estados: q0 (inicial) = `1`, q1 = `11`, q2 = `111`, qf (aceptación) = `1111`. Símbolos: B (blanco) = `1`, ( = `11`, ) = `111`, X = `1111`.

| Cadena w | Entrada de la MTU | M directa | Pasos de M | Salida de la MTU | Pasos de la MTU | ¿Coinciden? |
|---|---|---|---|---|---|---|
| `λ` | `D101101011011D1011110101111011… (133 símbolos)` | acepta | 2 | A | 7274 | sí |
| `()` | `110111D101101011011D1011110101… (139 símbolos)` | acepta | 8 | A | 28779 | sí |
| `()()` | `1101110110111D101101011011D101… (146 símbolos)` | acepta | 14 | A | 51854 | sí |
| `(())` | `1101101110111D101101011011D101… (146 símbolos)` | acepta | 18 | A | 66584 | sí |
| `()((()))` | `110111011011011011101110111D10… (160 símbolos)` | acepta | 38 | A | 148902 | sí |
| `(()())` | `11011011101101110111D101101011… (153 símbolos)` | acepta | 28 | A | 107209 | sí |
| `(` | `11D101101011011D10111101011110… (135 símbolos)` | rechaza | 2 | R | 7194 | sí |
| `)` | `111D101101011011D1011110101111… (136 símbolos)` | rechaza | 1 | R | 5043 | sí |
| `(()` | `110110111D101101011011D1011110… (142 símbolos)` | rechaza | 8 | R | 28741 | sí |
| `())()` | `11011101110110111D101101011011… (150 símbolos)` | rechaza | 7 | R | 27129 | sí |
| `)(` | `111011D101101011011D1011110101… (139 símbolos)` | rechaza | 1 | R | 5160 | sí |
| `(()))(` | `11011011101110111011D101101011… (153 símbolos)` | rechaza | 17 | R | 64580 | sí |

![Multiple Run (Transducer) de la MTU con L7-406](../../evidencias/practica9/jflap/lyhng/L7-406/multiple.png)


### Paso a paso

Con *Input > Step*, la entrada más corta que se acepta (la 404 con λ: 2827 pasos de la MTU para un solo
paso de M) y la más corta que se rechaza (la 401 con λ: 1647 pasos; M no tiene transición desde el
inicio). Se muestran las primeras y las últimas vistas; la configuración de cada paso está en los `.tsv`.

<details><summary>404 con λ: la MTU termina en <code>accept</code> y deja A</summary>

![Step de la MTU con la 404 y λ](../../evidencias/practica9/jflap/lyhng/L7-404/paso-si.png)

[`paso-si.tsv`](../../evidencias/practica9/jflap/lyhng/L7-404/paso-si.tsv)

</details>

<details><summary>401 con λ: la MTU termina en <code>reject</code> y deja R</summary>

![Step de la MTU con la 401 y λ](../../evidencias/practica9/jflap/lyhng/L7-401/paso-no.png)

[`paso-no.tsv`](../../evidencias/practica9/jflap/lyhng/L7-401/paso-no.tsv)

</details>

### Una máquina que no se detiene

La máquina `ciclo` ([`turing/practica9/ciclo.jff`](../../turing/practica9/ciclo.jff)) avanza a la derecha para
siempre: δ(q0, a) = (q0, a, R) y δ(q0, B) = (q0, B, R). Su entrada para la MTU, con w = `aa`, es
`11011D101101011011D1010101011F11`. Después de 200000 pasos la MTU seguía trabajando, sin `A` ni `R` en la cinta: se comporta como
M, que tampoco se detiene. (No se usó *Multiple Run* porque JFLAP no regresa de esa tabla mientras la máquina
no se detenga.)

## 6. La máquina universal propia, dentro de JFLAP

La máquina universal del software ([Práctica 8, puntaje adicional](../practica8/03-maquina-universal.md)) es
una máquina de Turing de cuatro cintas con la codificación binaria de Hopcroft, Motwani y Ullman, y está
exportada en [`turing/universal/U.jff`](../../turing/universal/U.jff). No usa bloques ni comodines, así que
JFLAP 7.1 la abre como una máquina estándar. Se ejecutó con tres de las máquinas anteriores, recorriéndola con
el simulador de *Step* hasta que se detiene:

| Máquina | Cadena w | M directa | Pasos de M | U en JFLAP | Pasos de U en JFLAP | Pasos de U en el software | ¿Coinciden? |
|---|---|---|---|---|---|---|---|
| L7-404 | `λ` | acepta | 1 | acepta | 337 | 337 | sí |
| L7-404 | `1` | acepta | 2 | acepta | 558 | 558 | sí |
| L7-404 | `11` | acepta | 3 | acepta | 643 | 643 | sí |
| L7-404 | `111` | acepta | 4 | acepta | 865 | 865 | sí |
| L7-404 | `0110` | acepta | 5 | acepta | 733 | 733 | sí |
| L7-404 | `1111` | acepta | 5 | acepta | 950 | 950 | sí |
| L7-404 | `10101` | acepta | 6 | acepta | 1077 | 1077 | sí |
| L7-406 | `λ` | acepta | 2 | acepta | 877 | 877 | sí |
| L7-406 | `()` | acepta | 8 | acepta | 2093 | 2093 | sí |
| L7-406 | `()()` | acepta | 14 | acepta | 3310 | 3310 | sí |
| L7-406 | `(())` | acepta | 18 | acepta | 3968 | 3968 | sí |
| L7-406 | `()((()))` | acepta | 38 | acepta | 7718 | 7718 | sí |
| L7-406 | `(()())` | acepta | 28 | acepta | 5843 | 5843 | sí |
| L7-406 | `(` | rechaza | 2 | rechaza | 759 | 759 | sí |
| L7-406 | `)` | rechaza | 1 | rechaza | 664 | 664 | sí |
| L7-406 | `(()` | rechaza | 8 | rechaza | 1976 | 1976 | sí |
| L7-406 | `())()` | rechaza | 7 | rechaza | 1695 | 1695 | sí |
| L7-406 | `)(` | rechaza | 1 | rechaza | 668 | 668 | sí |
| L7-406 | `(()))(` | rechaza | 17 | rechaza | 3368 | 3368 | sí |
| L7-393 | `λ` | acepta | 1 | acepta | 774 | 774 | sí |
| L7-393 | `01` | acepta | 7 | acepta | 2734 | 2734 | sí |
| L7-393 | `10` | acepta | 7 | acepta | 2941 | 2941 | sí |
| L7-393 | `0011` | acepta | 19 | acepta | 7135 | 7135 | sí |
| L7-393 | `0110` | acepta | 17 | acepta | 6358 | 6358 | sí |
| L7-393 | `100110` | acepta | 31 | acepta | 11438 | 11438 | sí |
| L7-393 | `0` | rechaza | 1 | rechaza | 1078 | 1078 | sí |
| L7-393 | `1` | rechaza | 1 | rechaza | 1143 | 1143 | sí |
| L7-393 | `00` | rechaza | 2 | rechaza | 1305 | 1305 | sí |
| L7-393 | `011` | rechaza | 7 | rechaza | 3104 | 3104 | sí |
| L7-393 | `0010` | rechaza | 10 | rechaza | 4250 | 4250 | sí |
| L7-393 | `11010` | rechaza | 21 | rechaza | 9649 | 9649 | sí |

JFLAP y el software dan **el mismo número de pasos** en todas, y terminan en el mismo estado (`acepta` o
`rechaza`). Para una de ellas (la 404 con `0110`, 733 pasos) se guardó la configuración de cada paso que
mostró JFLAP —el estado, las cuatro cintas y las cuatro cabezas— y `tests/test_practica9.py` la compara, paso
por paso, con la del software.

<details><summary>U con ⟨404, 0110⟩ en JFLAP: primeras y últimas vistas de <i>Step</i></summary>

![Step de U en JFLAP](../../evidencias/practica9/jflap/propia/L7-404/paso-si.png)

[`paso-si.tsv`](../../evidencias/practica9/jflap/propia/L7-404/paso-si.tsv)

</details>

### Una cinta contra cuatro

La misma máquina y la misma cadena en las dos máquinas universales:

| Máquina | Cadena w | Pasos de M | MTU de una cinta (lyhng) | U de cuatro cintas (propia) | Razón |
|---|---|---|---|---|---|
| L7-404 | `λ` | 1 | 2827 | 337 | 8.4 |
| L7-404 | `11` | 3 | 7412 | 643 | 11.5 |
| L7-404 | `0110` | 5 | 11092 | 733 | 15.1 |
| L7-404 | `10101` | 6 | 14147 | 1077 | 13.1 |
| L7-406 | `λ` | 2 | 7274 | 877 | 8.3 |
| L7-406 | `()()` | 14 | 51854 | 3310 | 15.7 |
| L7-406 | `()((()))` | 38 | 148902 | 7718 | 19.3 |
| L7-406 | `(()))(` | 17 | 64580 | 3368 | 19.2 |
| L7-393 | `λ` | 1 | 8970 | 774 | 11.6 |
| L7-393 | `10` | 7 | 51701 | 2941 | 17.6 |
| L7-393 | `0110` | 17 | 127768 | 6358 | 20.1 |
| L7-393 | `11010` | 21 | 171466 | 9649 | 17.8 |

Las dos hacen lo mismo en cada ciclo, pero con una sola cinta casi todo el trabajo es ir y volver entre la
descripción de M, su estado y su cinta, y recorrer la cinta cuando un código cambia de longitud. Con cuatro
cintas cada cosa tiene su cabeza y no hay que desplazar nada. Es el resultado de HMU §8.4.2 visto con números:
una cinta puede simular a varias, pero paga con un número de pasos del orden del cuadrado.

## 7. Conclusiones

* De las dos máquinas universales de los repositorios, en JFLAP 7.1 **solo funciona la de lyhng**. La de
  rcopstein no abre porque su archivo usa bloques en una máquina de varias cintas; corregido el
  formato funciona con sus ejemplos, pero su codificación no tiene estados de aceptación ni blanco y no puede
  describir las máquinas de la Práctica 8.
* Una codificación no es un detalle: decide qué máquinas se pueden simular. Sin un código para el blanco, M no
  puede saber dónde termina su entrada; sin los estados de aceptación en el código, la universal tiene que
  inventar un criterio de aceptación que no es el de M.
* Con la máquina elegida y las codificaciones propias, las 60 pruebas coinciden con la simulación directa.
  La universal no «sabe» reconocer aⁿbⁿcⁿ ni paréntesis balanceados: solo cambia la cadena de entrada.
* La universal hereda todo de M, también no detenerse. No puede avisar que M no terminará, porque entonces
  decidiría el problema de la detención.
* Simular cuesta: entre miles y más de un millón de pasos para máquinas que dan decenas. El costo depende de
  cuántas cintas tenga la universal y de la longitud de ⟨M⟩, no de lo que M calcule.

## Referencias

Copstein, R., y Melo, V. (2016). *Universal Turing machine* [Software e informe]. GitHub. Recuperado el 14 de
diciembre de 2026, de https://github.com/rcopstein/universal-turing-machine

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley.

lyhng. (2018). *universal-tm: Implementation of a universal Turing machine using JFLAP* [Software]. GitHub.
Recuperado el 14 de diciembre de 2026, de https://github.com/lyhng/universal-tm

Rodger, S. H., y Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones and
Bartlett.

Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
