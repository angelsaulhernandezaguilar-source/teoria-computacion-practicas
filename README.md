# Teoría de la Computación — Prácticas 2 a 10: simulador de autómatas finitos, expresiones regulares, autómatas de pila, gramáticas y máquinas de Turing con interfaz gráfica

**Nombre completo:** Ángel Saúl Hernández Aguilar  
**Boleta:** 2025630123  
**Grupo:** 4CM4  
**Carrera:** Ingeniería en Sistemas Computacionales (plan 2020)  
**Unidad de aprendizaje:** Teoría de la Computación — Escuela Superior de Cómputo, IPN  
**Profesor:** M. en C. Gabriel Hurtado Avilés  
**Fecha de entrega de la Práctica 2:** martes 6 de octubre de 2026, según el enunciado; la confirmación entregada quedó marcada con la etiqueta `practica2` (la última de `main` antes de la Práctica 3)

**Repositorio:** https://github.com/angelsaulhernandezaguilar-source/teoria-computacion-practicas

## Práctica 10: detención de máquinas de Turing en problemas decidibles, modelado de problemas y compiladores

La entrega es la confirmación que señala la etiqueta **`practica10`**; las Prácticas 2 a 9 quedaron fijas en
las etiquetas `practica2` a `practica9`. Las máquinas de Turing se ejecutan en **JFLAP 7.1**
(*Input > Multiple Run* e *Input > Step*); para que se puedan reconstruir sin JFLAP, cada una está también
como tupla y tabla en Markdown y como texto, y se ejecuta con el simulador de este repositorio.

### Índice de documentos y evidencias

| Documento | Contenido |
|---|---|
| [Introducción](docs/practica10/00-introduccion.md) | Problemas decidibles e indecidibles y su relación con las máquinas de Turing: reconocer y decidir, la jerarquía de lenguajes, por qué A_MT no es decidible |
| [Ejercicio 1](docs/practica10/01-detencion.md) | Dos problemas decidibles (aⁿbⁿcⁿ y paréntesis balanceados, ejercicios 395 y 406 de la Lista 7): tupla M = (Q, Σ, Γ, δ, q0, B, F), tabla de transiciones, estados, aceptación y rechazo, 13 simulaciones de cada máquina con los casos límite, el argumento de detención con su cota, por qué el problema es decidible, y una variante que reconoce el mismo lenguaje pero no se detiene |
| [Ejercicio 2](docs/practica10/02-modelado.md) | La mochila, los jarrones y los hobbits y los ogros: cada uno como lenguaje, modelado con máquinas de Turing, gráficas, autómatas finitos y el anillo ℤ, con diagramas y pseudocódigo; decidible frente a eficiente |
| [Ejercicio 3](docs/practica10/03-compiladores.md) | Las fases de un compilador y el modelo teórico de cada una; el AFD de los identificadores, la gramática de las expresiones aritméticas con una derivación, y una propiedad que ningún compilador puede decidir |
| [Conclusiones](docs/practica10/04-conclusiones.md) | Retos, aprendizajes, aplicaciones y referencias en formato APA |
| [Bibliografía](docs/bibliografia.md) | Referencias de todas las prácticas |

| Carpeta | Contenido |
|---|---|
| `turing/practica10/` | Las cuatro máquinas del Ejercicio 1 (dos decididores y dos variantes) como texto (`.txt`) y en formato de JFLAP (`.jff`) |
| `automatas/practica10/` | Los autómatas finitos de los identificadores (Ejercicio 3) y de los hobbits y los ogros (Ejercicio 2) en formato de JFLAP |
| `evidencias/practica10/jflap/` | Las capturas de JFLAP 7.1 (diagrama, *Multiple Run* y *Step*), lo que respondió JFLAP con cada cadena (`.tsv`) y `LEEME.md`, que dice qué hay en cada carpeta |
| `evidencias/practica10/ci/` | La integración continua de la entrega (Python 3.11, 3.12 y 3.13) |
| `src/problemas.py` | Ejercicio 2: codificación y decididores de la mochila, los jarrones y los hobbits y los ogros; gráficas de estados, autómatas y diagramas |
| `src/compilador.py` | Ejercicio 3: AFD de los identificadores, analizador léxico, gramática de expresiones y derivación por la izquierda |
| `tests/test_practica10.py` | 66 pruebas: los decididores se detienen dentro de la cota con todas las cadenas hasta longitud 7 y 10, las variantes reconocen el mismo lenguaje y no se detienen, y los modelos de los Ejercicios 2 y 3 coinciden con una segunda forma de calcular la respuesta |
| `herramientas/` | `practica10_catalogo.py` (las máquinas y sus casos), `practica10_jflap.py` (ejecuta las máquinas y los autómatas en JFLAP y guarda las capturas) y `practica10_documentos.py` (escribe los documentos e incluye las capturas) |

### Uso

1. **En JFLAP 7.1:** abra `turing/practica10/anbncn.jff` (o las otras tres) y elija *Standard Turing Machine*.
   El estado inicial es `q0` y el de aceptación `qf`; el blanco se dibuja □. Pruebe las cadenas de las tablas
   del [Ejercicio 1](docs/practica10/01-detencion.md) con *Input > Multiple Run* o recorra una con
   *Input > Step*.
2. **En el software del repositorio:** `python src/app.py`, pestaña **12. Máquina de Turing**; en la lista
   *Máquinas de Turing del repositorio* elija `practica10/anbncn.jff` (o las otras tres).
3. **Desde Python**, sin interfaz (con `PYTHONPATH=src`):

   ```python
   from turing import cargar
   from problemas import decidir_mochila, resolver_jarrones, resolver_hobbits
   from compilador import compilar_frente, es_identificador
   m = cargar("turing/practica10/anbncn.jff")
   print(m.ejecutar("aabbcc").resultado, m.ejecutar("aabbc").resultado)     # acepta rechaza
   v = cargar("turing/practica10/anbncn-reconocedor.jff")
   print(v.ejecutar("a", 1000).resultado)                                   # inconcluso: no se detiene
   print(decidir_mochila("1100,100;10,10;1,1;1,10;100,1010#1111#1111"))     # True
   print("".join(resolver_jarrones(4, 3, 2)[0]))                            # B<B<
   print("".join(resolver_hobbits(3, 2)[0]))                                # OoOoHmHoOhm (11 viajes)
   print(es_identificador("_tmp1"), compilar_frente("precio + iva * 2")[1][-1][0])   # True i+i*i
   ```

### Ejecución de las pruebas

`pytest -q` ejecuta todas las pruebas del repositorio (4360); solo las de esta práctica:
`pytest -q tests/test_practica10.py`. Los documentos se regeneran con `python herramientas/practica10_documentos.py`
y los archivos de las máquinas con `python herramientas/practica10_catalogo.py` (con `PYTHONPATH=src`).

## Práctica 9: una máquina de Turing que emula a otra y máquina de Turing universal

La entrega es la confirmación que señala la etiqueta **`practica9`**; las Prácticas 2 a 8 quedaron fijas en
las etiquetas `practica2` a `practica8`. El software es el de las prácticas anteriores, ampliado en este mismo
repositorio: reutiliza el simulador de la Práctica 8 y el lienzo de la Práctica 5.

### Índice de documentos y evidencias

| Documento | Contenido |
|---|---|
| [Ejercicio 1](docs/practica9/01-analisis.md) | Análisis de las dos máquinas de Turing que simulan autómatas finitos (cómo representan el AFD y su entrada, cómo los procesan y qué respondieron en JFLAP 7.1), qué hace universal a una máquina, por qué esas dos no lo son, y el ejercicio 461 de la Lista 8: el lenguaje de los AFD que se detienen es recursivo |
| [Ejercicio 2](docs/practica9/02-mtu-jflap.md) | Las dos máquinas universales de JFLAP probadas en JFLAP 7.1 y la elección de la que funciona; el esquema de codificación; seis máquinas de la Lista 7 codificadas y ejecutadas con 60 entradas (aceptadas, rechazadas y la cadena vacía) y una máquina que no se detiene; la máquina universal propia dentro de JFLAP; conclusiones y referencias |
| [Ejercicio 3](docs/practica9/03-mtu-software.md) | La pestaña nueva del software: codificar y decodificar una máquina, ejecutar ⟨M, w⟩ en la máquina universal ciclo por ciclo, compararla con la simulación directa, ejecutar una codificación pegada y el reporte, con capturas y pruebas |
| [Diseño de la máquina universal](docs/practica8/03-maquina-universal.md) | La codificación binaria y la construcción de U (cuatro cintas, sus estados y sus reglas), presentada en la Práctica 8 |
| [Bibliografía](docs/bibliografia.md) | Referencias en formato APA 7 |

| Carpeta | Contenido |
|---|---|
| `turing/practica9/` | Las entradas codificadas de cada máquina (`*-unaria.txt` para la máquina universal de JFLAP y `*-binaria.txt` para la propia), las del autómata finito del Ejercicio 1 y `ciclo.jff` |
| `turing/universal/U.jff` | La máquina universal propia, de cuatro cintas, en formato de JFLAP |
| `src/universal.py` | Las dos codificaciones y sus decodificaciones, la máquina universal U, la comparación con la simulación directa, el reporte, la codificación de autómatas finitos y el decididor del ejercicio 461 (sin Flet) |
| `src/app.py` | La pestaña **13. Máquina universal** |
| `tests/test_practica9.py` | 179 pruebas: codificaciones, coincidencia de las máquinas universales de JFLAP con la simulación directa, la máquina universal propia paso por paso, el reporte y el decididor de AFD |
| `evidencias/practica9/jflap/` | Lo que respondió JFLAP 7.1: `afd-*` (Ejercicio 1), `lyhng/` (la máquina universal elegida, una carpeta por máquina simulada), `rcopstein*` (la que no abre) y `propia/` (U dentro de JFLAP) |
| `evidencias/practica9/app/` | Capturas del software en funcionamiento |
| `evidencias/practica9/ci/` | La integración continua de la entrega (Python 3.11, 3.12 y 3.13) |
| `herramientas/` | `practica9_repos.py` (descarga los repositorios analizados en `externos/`, que no se redistribuyen), `practica9_catalogo.py` (casos y codificaciones), `practica9_jflap.py` (ejecución en JFLAP con `JflapTuring.java`), `practica9_documentos.py` (documentos de los Ejercicios 1 y 2), `capturas_p9.py` (capturas del software) |

Las listas de ejercicios correspondientes se entregan por separado; aquí está resuelto el ejercicio 461 de la
Lista 8, que la práctica señala.

### Uso de las funciones nuevas

1. Abra el simulador (`python src/app.py`, ver [Cómo se ejecuta](#cómo-se-ejecuta)). Defina o cargue una
   máquina de Turing en la pestaña **12. Máquina de Turing** y vaya a la pestaña **13. Máquina universal**.
2. **Codificar**: elija el *Esquema de codificación* (el binario de Hopcroft, Motwani y Ullman, que es el que
   lee la máquina universal del software, o el unario con `D` y `F`, que es el de la máquina universal de
   JFLAP), escriba la cadena w y pulse *Codificar la máquina de la pestaña 12*. La cadena ⟨M, w⟩ queda en el
   cuadro, con las tablas de cómo se numeró cada estado, cada símbolo y cada transición.
3. **Decodificar**: muestra la máquina que describe la cadena del cuadro. El cuadro es editable: se puede pegar
   una codificación escrita en otra parte. *Usar la máquina decodificada en la pestaña 12* la carga en el
   simulador directo.
4. **Ejecutar en U**: ejecuta la cadena del cuadro en la máquina universal. Se informa si U acepta, rechaza o
   queda inconclusa (límite de pasos de U), cuántos pasos de M simuló y si coincide con la simulación directa.
   Con *Ciclo siguiente* y *Ciclo anterior* se recorre la ejecución: cada ciclo muestra las cintas de U, la
   cinta de M reconstruida y la transición que U va a aplicar.
5. **Reporte**: escriba varias cadenas y pulse *Generar reporte* para comparar, cadena por cadena, la máquina
   de la pestaña 12 con U. *Guardar reporte (.md)* lo exporta.
6. Para usar la máquina universal de JFLAP: elija el esquema unario, codifique, copie la cadena (o use
   *Guardar la codificación (.txt)*) y péguela en *Input > Multiple Run (Transducer)* de JFLAP con
   `externos/lyhng/src/main.jff` abierto. La salida es `A` o `R`.
7. Desde Python, sin interfaz (con `PYTHONPATH=src`):

   ```python
   from turing import cargar
   from universal import codificar, codificar_unaria, comparar_pareja, decidir_afd, ejecutar_universal
   m = cargar("turing/practica8/L7-406.jff")              # paréntesis balanceados
   pareja = codificar(m).pareja("(())")                   # ⟨M, w⟩: solo ceros y unos
   r = ejecutar_universal(pareja)
   print(r.resultado, r.pasos_m, r.pasos_u)               # acepta 18 3968
   print(comparar_pareja(pareja).coinciden)               # True: igual que la simulación directa
   print(codificar_unaria(m).pareja("(())"))              # la entrada para la máquina universal de JFLAP
   print(decidir_afd("1011D101011D101101D1101011D110110111D11101011D11101101F111"))
   ```

### Ejecución de las pruebas

`pytest -q` ejecuta todas las pruebas del repositorio (4294); solo las de esta práctica:
`pytest -q tests/test_practica9.py`. Con Docker: `docker compose run --rm py312 pytest -q` desde `entorno/`
(también `py311` y `py313`). La integración continua las ejecuta con las tres versiones en cada *Pull Request*.
Las pruebas no necesitan JFLAP ni los repositorios de terceros: comparan contra lo que JFLAP respondió, que
está guardado en `evidencias/practica9/jflap/`.

Regenerar las evidencias de JFLAP (requiere Java, JFLAP 7.1 y conexión para clonar): `set JFLAP_JAR=C:\ruta\JFLAP7.1.jar`,
`python herramientas/practica9_repos.py`, `python herramientas/practica9_jflap.py` y
`python herramientas/practica9_documentos.py` (con `PYTHONPATH=src`). Las capturas del software se regeneran con
`herramientas/capturas_p9.py`.

## Práctica 8: máquinas de Turing en JFLAP y su simulación en el software

La entrega es la confirmación que señala la etiqueta **`practica8`**; las Prácticas 2 a 7 quedaron fijas en
las etiquetas `practica2` a `practica7`. El software es el de las prácticas anteriores, ampliado en este mismo
repositorio: el dibujo reutiliza el lienzo de la Práctica 5.

### Índice de documentos y evidencias

| Documento | Contenido |
|---|---|
| [Ejercicio 1](docs/practica8/01-maquinas-de-turing-jflap.md) | Las dieciséis máquinas de Turing de la Lista 7 (393 a 406, de una cinta, y 407 y 408, multicinta) en JFLAP: idea del procedimiento, tupla completa, δ como tabla (una fila por estado y una columna por símbolo de cinta), cadenas que pertenecen y que no o la cinta antes y después (*Multiple Run*), descripciones instantáneas de una cadena aceptada y una rechazada (*Step*), si se detiene con toda entrada, el movimiento S, conclusiones y referencias |
| [Ejercicio 2](docs/practica8/02-simulador-de-turing.md) | La pestaña nueva del software: definición y validación de la máquina, importación de `.jff`, simulación paso a paso con la cinta, el diagrama y las descripciones instantáneas, el límite de pasos (inconcluso), el reporte de varias cadenas y las pruebas, con capturas |
| [Puntaje adicional](docs/practica8/03-maquina-universal.md) | La máquina de Turing universal: la codificación ⟨M, w⟩, el diseño de U como máquina de cuatro cintas, sus reglas, y la demostración con las máquinas de la Lista 7 |
| [Bibliografía](docs/bibliografia.md) | Referencias en formato APA 7 |

| Carpeta | Contenido |
|---|---|
| `turing/practica8/` | Las dieciséis máquinas en `.jff` de JFLAP 7.1 (`L7-393.jff` … `L7-408.jff`) |
| `turing/universal/` | La máquina universal `U.jff` (cuatro cintas) y el código ⟨M⟩ de cada máquina de una cinta |
| `src/turing.py` | La máquina de Turing: validación, ejecución con límite de pasos, descripciones instantáneas, simulación con avance y retroceso, reporte, formato `.jff` y máquina multicinta (sin Flet) |
| `src/universal.py` | Codificación y decodificación de máquinas y la máquina universal U (sin Flet) |
| `src/app.py` | La pestaña **12. Máquina de Turing** |
| `tests/test_practica8.py` | 208 pruebas: validación, cinta por ambos lados, inconcluso, las máquinas de la Lista 7 contra su definición, comparación con JFLAP, `.jff`, multicinta y máquina universal |
| `evidencias/practica8/jflap/` | Por máquina: el diagrama, *Multiple Run*, *Step* de una cadena aceptada y una rechazada, y los `.tsv` con lo que JFLAP mostró |
| `evidencias/practica8/app/` | Capturas del software en funcionamiento |
| `evidencias/practica8/ci/` | La integración continua de la entrega (Python 3.11, 3.12 y 3.13) |
| `herramientas/` | `practica8_catalogo.py` (define las máquinas y escribe los `.jff`), `JflapTuring.java` y `practica8_jflap.py` (pruebas en JFLAP), `practica8_documentos.py` (documento del Ejercicio 1), `practica8_universal.py` (documento y archivos de la máquina universal), `capturas_p8.py` (capturas del software) |

Las listas de ejercicios correspondientes se entregan por separado, como pide el enunciado; aquí están
resueltos, con JFLAP, los ejercicios de la Lista 7 que la práctica señala (393 a 408).

### Uso de las funciones nuevas

1. Abra el simulador (`python src/app.py`, ver [Cómo se ejecuta](#cómo-se-ejecuta)) y vaya a la pestaña
   **12. Máquina de Turing**.
2. **Definir**: llene Q, Σ, Γ, el blanco, el estado inicial y F, y escriba las transiciones una por línea,
   `estado, símbolo > estado, símbolo, dirección` (por ejemplo `q0, a > q1, X, R`; la dirección es `L` o `R`).
   Pulse *Aplicar definición*. Si un símbolo no está en Γ, el blanco está en Σ o hay dos transiciones para el
   mismo estado y símbolo, se indica cuál es el problema.
3. **Importar**: elija una máquina de la lista *Máquinas de Turing del repositorio* y pulse *Cargar*, o use
   *Abrir .jff de JFLAP*. *Guardar .jff* la exporta para JFLAP.
4. **Simular**: escriba la cadena y use *Paso siguiente*, *Paso anterior*, *Reiniciar* y *Ejecutar de corrido*.
   En cada paso se ven la cinta con la cabeza, el estado, el símbolo leído, el escrito y el movimiento, el
   diagrama con el estado y la transición resaltados, y las descripciones instantáneas del recorrido.
5. **Límite de pasos**: cámbielo en el campo de ese nombre. Si la máquina no se detiene dentro del límite el
   resultado es **inconcluso** (no rechazo).
6. **Reporte**: escriba varias cadenas separadas por comas o renglones (λ es la vacía) y pulse *Generar
   reporte*: resultado, número de pasos y cinta final de cada una. *Guardar reporte (.md)* lo exporta.
7. **Máquina universal** (puntaje adicional): escriba una cadena en *Cadena w para ⟨M, w⟩* y pulse *Codificar y
   ejecutar en U*. Se muestran la codificación de la máquina, el resultado de U y la comparación, paso a paso,
   con la simulación directa.
8. Desde Python, sin interfaz (con `PYTHONPATH=src`):

   ```python
   from turing import Simulacion, cargar, reporte, tabla_reporte
   from universal import codificar, ejecutar_universal
   m = cargar("turing/practica8/L7-395.jff")              # aⁿbⁿcⁿ
   print(m.resumen(), m.ejecutar("aabbcc", limite=10000).resultado)
   print(" ⊢ ".join(Simulacion(m, "abc").descripciones()))
   print(tabla_reporte(reporte(m, ["", "abc", "abcc"])))
   print(ejecutar_universal(codificar(m).pareja("abc")).resultado)
   ```

### Ejecución de las pruebas

`pytest -q` ejecuta todas las pruebas del repositorio; solo las de esta práctica:
`pytest -q tests/test_practica8.py`. Con Docker: `docker compose run --rm py312 pytest -q` desde `entorno/`
(también `py311` y `py313`). La integración continua las ejecuta con las tres versiones en cada *Pull Request*.

Regenerar el Ejercicio 1 (requiere Java y JFLAP 7.1): `set JFLAP_JAR=C:\ruta\JFLAP7.1.jar`,
`python herramientas/practica8_jflap.py`, `python herramientas/practica8_documentos.py` y
`python herramientas/practica8_universal.py` (con `PYTHONPATH=src`). Las capturas del software se regeneran con
`herramientas/capturas_p8.py`.

## Práctica 7: equivalencia entre gramáticas independientes del contexto y autómatas de pila

La entrega es la confirmación que señala la etiqueta **`practica7`**; las Prácticas 2 a 6 quedaron fijas en
las etiquetas `practica2` a `practica6`. El software es el de las prácticas anteriores, ampliado en este mismo
repositorio: reutiliza el lienzo de la Práctica 5 y el simulador de autómatas de pila de la Práctica 6.

### Índice de documentos y evidencias

| Documento | Contenido |
|---|---|
| [Ejercicio 1](docs/practica7/01-conversiones-jflap.md) | Las dos conversiones paso a paso, con las transiciones numeradas y coloreadas: de autómata de pila a gramática (ejemplo de clase, reactivos 368 y 369 de la Lista 6 y un autómata propio para el puntaje adicional) y de gramática a autómata de pila (ejemplo de clase y reactivos 377 a 380). Justificación de que el lenguaje se conserva, comprobación con el menú *Convert* de JFLAP, pruebas de equivalencia con las mismas cadenas, una derivación y el recorrido de una cadena aceptada, conclusiones y referencias |
| [Ejercicio 2](docs/practica7/02-software.md) | La pestaña nueva del software: introducir la gramática, convertirla en autómata de pila con la correspondencia producción–transición, procesar la misma cadena con el analizador y con el simulador de pila, el reporte (acepta, rechaza, inconcluso), las pruebas y la conversión inversa del puntaje adicional, con capturas |
| [Bibliografía](docs/bibliografia.md) | Referencias en formato APA 7 |

| Carpeta | Contenido |
|---|---|
| `pila/practica7/` | Autómatas de pila en `.jff`: los de partida (`clase`, `L6-368`, `L6-369`, `propio`), los obtenidos de cada gramática (`*-ADP`), los normalizados para JFLAP (`*-JFLAP`) y, en `jflap/`, los que exporta JFLAP |
| `gramaticas/practica7/` | Gramáticas en `.jff`: las de partida (`L6-377` … `L6-380`), las obtenidas de cada autómata (`*-GIC`) y, en `jflap/`, las que exporta JFLAP |
| `src/equivalencia.py` | Lectura de la gramática, analizador con derivación, conversión de gramática a autómata de pila, conversión inversa por tripletas y reporte de comparación (sin Flet) |
| `src/pila.py`, `src/app.py` | La conversión de estado final a pila vacía y la pestaña **11. GIC ↔ autómata de pila** |
| `tests/test_practica7.py` | 103 pruebas: conversión, analizador, aceptación, rechazo, `λ`, inconcluso, discrepancia y comparación con JFLAP |
| `evidencias/practica7/jflap/` | Por caso: las capturas del menú *Convert* de JFLAP (`conversion/`) y las pruebas del modelo de partida, del resultado y de lo que exporta JFLAP (*Multiple Run*, *Step by State* y analizador por fuerza bruta) |
| `evidencias/practica7/app/` | Capturas del software en funcionamiento |
| `evidencias/practica7/ci/` | La integración continua de la entrega (Python 3.11, 3.12 y 3.13) |
| `docs/practica7/img/` | Los diagramas con las transiciones numeradas y coloreadas |
| `herramientas/` | `practica7_catalogo.py` (define los casos y escribe los `.jff`), `JflapEquivalencia.java` y `practica7_jflap.py` (conversiones y pruebas en JFLAP), `practica7_documentos.py` (documento y diagramas del Ejercicio 1), `capturas_p7.py` (capturas del software) |

Las listas de ejercicios correspondientes se entregan por separado, como pide el enunciado; aquí están
resueltos, con JFLAP, los reactivos de la Lista 6 que la práctica señala (368, 369 y 377 a 380).

### Uso de las funciones nuevas

1. Abra el simulador (`python src/app.py`, ver [Cómo se ejecuta](#cómo-se-ejecuta)) y vaya a la pestaña
   **11. GIC ↔ autómata de pila**.
2. **Gramática**: escríbala una variable por renglón, `A -> α | β`, con `λ` para el lado derecho vacío. Las
   mayúsculas son variables, lo demás son terminales y la primera variable es la inicial. Cada lado izquierdo
   debe ser una sola variable. También puede cargar una de la lista *Gramáticas del repositorio*.
3. **Convertir a autómata de pila**: muestra la transición inicial, una transición λ por cada producción, las
   transiciones de lectura y la salida, cada una con su número y su color, el criterio de aceptación y el
   dibujo del autómata.
4. **La misma cadena en los dos modelos**: escriba la cadena y pulse *Procesar la cadena*. Verá el resultado
   del analizador de la gramática con una derivación, y el del simulador de pila con su recorrido. *Simular
   paso a paso en la pestaña 10* lleva el autómata y la cadena al simulador de la Práctica 6, donde *Transición
   siguiente* y *Transición anterior* muestran el estado, la entrada pendiente, el tope y la pila.
5. **Reporte**: escriba varias cadenas separadas por comas o renglones y pulse *Generar reporte*. Cada modelo
   da **acepta**, **rechaza** o **inconcluso** (si la exploración llega al *Límite de configuraciones*), y cada
   cadena queda como «coinciden», «DISCREPANCIA» o «sin comparar». *Guardar reporte (.md)* lo exporta.
   Con *Autómata con el que se compara la gramática* se puede comparar contra el autómata de la pestaña 10.
6. **Conversión inversa** (puntaje adicional): defina o cargue un autómata de pila en la pestaña 10 y pulse
   *Convertir el autómata de la pestaña 10 en gramática*. Se muestran las producciones que aporta cada
   transición, cómo se trató el criterio de aceptación y la gramática simplificada.
7. Desde Python, sin interfaz (con `PYTHONPATH=src`):

   ```python
   from equivalencia import analizar, comparar, gramatica_a_pila, leer_gramatica, pila_a_gramatica
   from pila import cargar
   g = leer_gramatica("S -> aSb | λ")
   c = gramatica_a_pila(g)
   print(c.automata.resumen(), analizar(g, "aabb").texto())
   r = comparar({"Gramática": g, "Autómata de pila": c.automata}, ["", "ab", "aabb", "abab"])
   print(r.tabla(), r.conclusion())
   print(pila_a_gramatica(cargar("pila/practica7/L6-368.jff")).gramatica)
   ```

### Ejecución de las pruebas

`pytest -q` ejecuta todas las pruebas del repositorio; solo las de esta práctica:
`pytest -q tests/test_practica7.py`. Con Docker: `docker compose run --rm py312 pytest -q` desde `entorno/`
(también `py311` y `py313`). La integración continua las ejecuta con las tres versiones en cada *Pull Request*.

Regenerar el Ejercicio 1 (requiere Java y JFLAP 7.1): `set JFLAP_JAR=C:\ruta\JFLAP7.1.jar`,
`python herramientas/practica7_jflap.py` y `python herramientas/practica7_documentos.py` (con
`PYTHONPATH=src`). Las capturas del software se regeneran con `herramientas/capturas_p7.py`.

## Práctica 6: autómatas de pila en JFLAP y su simulación en el software

La entrega es la confirmación que señala la etiqueta **`practica6`**; las Prácticas 2 a 5 quedaron fijas en
las etiquetas `practica2`, `practica3`, `practica4` y `practica5`. El software es el de las prácticas
anteriores, ampliado en este mismo repositorio; el dibujo reutiliza el lienzo de la Práctica 5.

### Índice de documentos y evidencias

| Documento | Contenido |
|---|---|
| [Ejercicio 1](docs/practica6/01-automatas-de-pila-jflap.md) | Los autómatas de pila de la Lista 5 (345 a 351 y 355 a 361, con las palabras de 352 a 354) en JFLAP: componentes, transiciones, diseño, cadenas que pertenecen y que no (*Multiple Run*) y el paso a paso de una cadena aceptada y una rechazada (*Step by State*), con capturas |
| [Ejercicio 2](docs/practica6/02-simulador-de-pila.md) | El simulador de autómatas de pila: definición y dibujo, simulación gráfica (estado, transición, entrada pendiente, tope y pila), transiciones λ, no determinismo, criterios de aceptación, pruebas y comparación con JFLAP, con capturas |
| [Bibliografía](docs/bibliografia.md) | Referencias en formato APA 7 |

| Carpeta | Contenido |
|---|---|
| `pila/practica6/` | Los 17 autómatas de pila en `.jff` de JFLAP 7.1 (`L5-345.jff` … `L5-361c.jff`) |
| `src/pila.py` | El autómata de pila, su `.jff`, la exploración de configuraciones y la simulación paso a paso (sin Flet) |
| `src/visualizacion.py`, `src/app.py` | El dibujo con etiquetas de varios renglones y la pestaña **10. Autómata de pila** |
| `tests/test_practica6.py` | 144 pruebas: operaciones de pila, transiciones λ, aceptación y rechazo, y comparación con JFLAP |
| `evidencias/practica6/jflap/` | Por autómata: el diagrama, *Multiple Run* (`multiple.png`, `resultado.tsv`) y *Step by State* (`paso-*.png`, `paso-*.tsv`) |
| `evidencias/practica6/app/` | Capturas del simulador en funcionamiento |
| `evidencias/practica6/ci/` | La integración continua de la entrega (Python 3.11, 3.12 y 3.13) |
| `herramientas/` | `practica6_catalogo.py` (define los autómatas y escribe los `.jff`), `JflapPila.java` y `practica6_jflap.py` (capturas de JFLAP), `practica6_documentos.py` (documento del Ejercicio 1), `capturas_p6.py` (capturas del simulador) |

### Uso de las funciones nuevas

1. Abra el simulador (`python src/app.py`, ver [Cómo se ejecuta](#cómo-se-ejecuta)) y vaya a la pestaña
   **10. Autómata de pila**. Aparece el autómata del Anexo 1 del enunciado.
2. **Definir**: escriba los estados (o déjelos vacíos para tomarlos de las transiciones), el estado inicial,
   los estados finales, el símbolo inicial de la pila y el criterio de aceptación (por estado final o por pila
   vacía). Las transiciones van una por línea: `origen, lee, saca -> destino, mete`, con `λ` para lo vacío; el
   primer símbolo de `mete` queda en el tope. Pulse *Aplicar definición*.
   O bien cargue uno de la lista *Autómatas de pila del repositorio*, o abra un `.jff` de JFLAP. *Guardar .jff*
   exporta el autómata actual.
3. **Dibujo**: cada flecha lleva un renglón `lee, saca / mete` por transición. Los estados se arrastran con
   el ratón; *Reacomodar estados* vuelve a las posiciones calculadas.
4. **Simular**: escriba la cadena y use *Transición siguiente* y *Transición anterior* (o *Reiniciar* y
   *Hasta el final*). En cada paso se resaltan el estado y la transición, y se muestran la entrada pendiente,
   el tope y la pila completa. Si hay varias transiciones aplicables, la tabla lista todas las configuraciones
   del paso y *Recorrido que se sigue* permite elegir otro recorrido. Al terminar aparece ACEPTADA o RECHAZADA.
5. Desde Python, sin interfaz (con `PYTHONPATH=src`):

   ```python
   from pila import SimulacionDePila, cargar
   p = cargar("pila/practica6/L5-346.jff")
   print(p.resumen(), p.acepta("aabbcc"), p.acepta("aaabbc"))
   s = SimulacionDePila(p, "aabbcc")
   for fila in s.tabla():                 # paso, estado, entrada pendiente, pila y operación
       print(fila)
   print(s.acepta, len(s.finales))        # veredicto y número de recorridos distintos
   ```

### Ejecución de las pruebas

`pytest -q` ejecuta todas las pruebas del repositorio; solo las de esta práctica:
`pytest -q tests/test_practica6.py`. Con Docker: `docker compose run --rm py312 pytest -q` desde `entorno/`
(también `py311` y `py313`). La integración continua las ejecuta con las tres versiones en cada *Pull Request*.

Regenerar el Ejercicio 1 (requiere Java y JFLAP 7.1): `set JFLAP_JAR=C:\ruta\JFLAP7.1.jar`,
`python herramientas/practica6_jflap.py` y `python herramientas/practica6_documentos.py` (con
`PYTHONPATH=src`). Las capturas del simulador se regeneran con `herramientas/capturas_p6.py`.

## Práctica 5: formas normales con JFLAP y visualización de autómatas en el software

**Fecha de entrega:** martes 17 de noviembre de 2026. La entrega es la confirmación que señala la etiqueta
**`practica5`**; las Prácticas 2, 3 y 4 quedaron fijas en las etiquetas `practica2`, `practica3` y
`practica4`. El software es el de las prácticas anteriores, ampliado en este mismo repositorio.

### Índice de documentos

| Documento | Contenido |
|---|---|
| [Ejercicio 1](docs/practica5/01-chomsky-jflap.md) | Forma Normal de Chomsky con JFLAP: tipo de la gramática, cada etapa de *Transform Grammar* (producciones λ, unitarias, símbolos inútiles y Chomsky) calculada a mano y con su captura, equivalencia con *Multiple Brute Force Parse*, árbol con *CYK Parse* y qué ocurre con λ |
| [Ejercicio 2](docs/practica5/02-greibach-bnf.md) | Forma Normal de Greibach a mano (método y cada paso), comprobación en JFLAP, una gramática en Forma de Backus-Naur y la comparación de las tres formas |
| [Ejercicio 3](docs/practica5/03-visualizacion.md) | Dibujo de autómatas sobre el lienzo de Flet: posición inicial de los estados, ciclos, transiciones en ambos sentidos, arrastre, el dibujo aplicado a las conversiones de las Prácticas 3 y 4, simulación gráfica y pruebas |
| [Bibliografía](docs/bibliografia.md) | Referencias en formato APA 7 (ampliada) |

| Carpeta | Contenido |
|---|---|
| `gramaticas/practica5/` | Las gramáticas en `.jff`: la original (`nombre.jff`), la que exporta JFLAP en Forma Normal de Chomsky (`nombre-FNC.jff`) y la Forma Normal de Greibach hecha a mano (`nombre-FNG.jff`) |
| `src/visualizacion.py` | El cálculo del dibujo y de la simulación gráfica (sin Flet) |
| `src/gramaticas.py` | Comprobación de las gramáticas sin JFLAP: forma normal y cadenas generadas hasta una longitud |
| `tests/test_practica5.py`, `tests/test_practica5_gramaticas.py` | Las pruebas del apartado 3.3 y las de equivalencia de las gramáticas |
| `evidencias/practica5/` | Capturas de JFLAP (`jflap/`, una carpeta por gramática con su `resultado.tsv`), del simulador (`app/`) y de la integración continua (`ci/`) |
| `herramientas/` | `JflapGramatica.java` y `practica5_gramaticas.py` (Ejercicios 1 y 2 en JFLAP), `capturas_p5.py` (capturas del simulador) |

### Uso de las funciones nuevas

1. Cargue un autómata en la pestaña **1. Definir** (*Abrir .jff* o la lista *Autómatas del repositorio*), o
   construya una expresión en la pestaña **6. ER → autómata**.
2. Pestaña **9. Dibujo y simulación**. En *Autómata original* elija el autómata actual o el AFN-λ de la
   expresión; en *Conversión que se dibuja al lado*, el resultado que quiere ver junto al original:
   eliminación de λ, subconjuntos, minimización (Práctica 3) o autómata → ER → AFN-λ (Práctica 4).
3. **Arrastre cualquier estado** con el ratón para reubicarlo: las flechas y las etiquetas lo siguen.
   *Reacomodar estados* regresa a las posiciones calculadas. Los diagramas de las demás pestañas también se
   pueden arrastrar.
4. Escriba la cadena y use *Símbolo siguiente* y *Símbolo anterior* (o *Reiniciar* y *Hasta el final*). En
   cada paso se resaltan en amarillo los estados activos y en naranja las transiciones usadas, en el
   original y en el convertido; la cinta muestra la parte leída y, al terminar, aparece ACEPTADA o RECHAZADA.
5. Desde Python, sin interfaz (con `PYTHONPATH=src`):

   ```python
   from formatos import cargar
   from visualizacion import SimulacionGrafica, calcular_posiciones, construir_escena, convertir
   m = cargar("automatas/practica3/casos-de-prueba/L3-199.jff")
   print(calcular_posiciones(m))                      # {estado: (x, y)}
   g = SimulacionGrafica(m, "1011")
   print(g.estados_resaltados(), g.acepta)            # activos en cada paso y veredicto
   afd, nota = convertir(m, "afd")                    # "sin-lambda", "afd", "minimo" o "er"
   print(len(construir_escena(afd).arcos), nota)
   ```

Regenerar los Ejercicios 1 y 2 (requiere Java y JFLAP 7.1): `set JFLAP_JAR=C:\ruta\JFLAP7.1.jar` y
`python herramientas/practica5_gramaticas.py`. Las gramáticas se abren en JFLAP con *File > Open*.

## Práctica 4: expresiones regulares y las dos direcciones del teorema de Kleene

**Fecha de entrega:** viernes 6 de noviembre de 2026. La entrega es la confirmación que señala la etiqueta
**`practica4`**; las Prácticas 2 y 3 quedaron fijas en las etiquetas `practica2` y `practica3`. El software es
el de las Prácticas 2 y 3, ampliado en este mismo repositorio, y reutiliza sin cambios la eliminación de λ, la
construcción de subconjuntos, la minimización y la prueba de equivalencia de la Práctica 3.

### Índice de documentos

| Documento | Contenido |
|---|---|
| [Ejercicio 1](docs/practica4/01-investigacion.md) | Investigación: lenguajes y expresiones regulares, jerarquía de Chomsky, teorema de Kleene con sus referencias, leyes algebraicas de la Práctica 3, expresiones de la teoría contra las de los lenguajes de programación (con la demostración de que `(a*)b\1` no es regular) y cinco aplicaciones con una expresión cada una |
| [Ejercicio 2](docs/practica4/02-er-a-automata.md) | Analizador de la notación del curso con errores posicionados, construcción del AFN-λ paso a paso, cadena hasta el AFD mínimo, exportación a `.jff` y validación de cadenas; casos 241-253, 272, 273 y 278 |
| [Ejercicio 3](docs/practica4/03-automata-a-er.md) | Verificación de determinismo, eliminación de estados con el autómata generalizado de cada paso, y comparación con JFLAP y con Arden por AFD mínimos; casos 254-258, 276, 277 y los cinco AFD de la Práctica 3 |
| [Ejercicio 4](docs/practica4/04-validadores.md) | Validadores de correo, teléfono nacional, fecha y URL: expresión del curso y patrón de `re`, estados antes y después de minimizar, lo que queda fuera de cada expresión, y las pruebas de congruencia con 600 cadenas por validador |
| [Bibliografía](docs/bibliografia.md) | Referencias en formato APA 7 (ampliada) |

| Carpeta | Contenido |
|---|---|
| `src/expresiones.py` | Analizador, construcción de Kleene (parte I), eliminación de estados (parte II), comparación de expresiones y traducción a `re` |
| `src/validadores.py` | Los cuatro validadores y el generador de cadenas de prueba |
| `tests/test_practica4.py` | 93 pruebas: los casos de prueba del enunciado y la congruencia de cada validador con `re.fullmatch` |
| `automatas/practica4/casos-de-prueba/er/` | Para cada expresión de prueba: la expresión en `.jff` y los cuatro autómatas generados (AFN-λ, AFN, AFD, mínimo) |
| `automatas/practica4/casos-de-prueba/afd/` | Para cada AFD de prueba: el AFD, la expresión obtenida (`*-ER.jff`) y su AFD mínimo |
| `automatas/practica4/validadores/` | El AFN-λ, el AFD mínimo, la expresión y el patrón de `re` de cada validador |
| `automatas/practica4/lista4/` | Los AFN-λ hechos en JFLAP para la Lista 4 (272 a-e, 278), con los que se contrasta el software |
| `automatas/practica4/resultados.md` | Tablas generadas con `herramientas/practica4_generar.py` |
| `evidencias/practica4/` | Capturas del simulador (`app/`) y de la integración continua (`ci/`) |
| `herramientas/` | `practica4_generar.py` (archivos y tablas) y `capturas_p4.py` (capturas con Playwright) |

### Notación aceptada por el analizador

| Se escribe | Significa |
|---|---|
| `+` | unión |
| yuxtaposición | concatenación |
| `*` | cerradura de Kleene |
| `λ` (también `ε` o `!`, como JFLAP) | palabra vacía |
| `∅` (también `Ø`) | lenguaje vacío |
| `( )` | agrupación; la cerradura liga más que la concatenación y esta más que la unión |
| espacios | se ignoran; `␣` es un espacio como símbolo |
| `\+` `\*` `\(` `\)` `\\` | esos caracteres como símbolos del alfabeto |
| cualquier otro carácter (`.`, `@`, `/`, `-`, `:`, `?`, `#`, …) | un símbolo del alfabeto |
| una letra declarada como clase (`D = 0123456789`) | abreviatura de la unión de sus símbolos |

Una expresión mal formada se rechaza con la posición del error: `(ab` → «Posición 4: falta el paréntesis de
cierre del «(» de la posición 1.»

### Uso de las funciones nuevas

1. Pestaña **6. ER → autómata**: escriba la expresión (y, si quiere, clases como `D = 0123456789; L = abc` y
   un Σ explícito) y pulse *Analizar y construir*. Recorra la construcción con *Siguiente paso* (cada autómata
   parcial N(r), con las transiciones nuevas en naranja). Abajo elija qué autómata ver (AFN-λ, AFN sin λ, AFD,
   AFD mínimo), guárdelo en `.jff`, guarde la expresión en `.jff` de JFLAP o páselo a las demás pestañas con
   *Usar en las demás pestañas*. Al final, valide una cadena o una lista (una por línea) contra el AFD mínimo.
2. Pestaña **7. Autómata → ER**: cargue un `.jff` en la pestaña 1 y pulse *Verificar y calcular*. Si no es
   determinista se listan el estado y el símbolo que lo impiden; si lo es, se recorre la eliminación de estados
   paso a paso (tabla R(p, r) y diagrama del autómata generalizado) y se muestra la expresión. *Orden de
   eliminación* permite cambiar el orden. En *Comparar*, escriba la expresión de JFLAP (u otra): las dos se
   convierten a AFD mínimos y se comparan por isomorfismo.
3. Pestaña **8. Validadores**: elija el validador, escriba el texto y pulse *Validar*: se muestra el veredicto
   del AFD mínimo y el de `re.fullmatch`. *Ver el AFD mínimo* lo dibuja; *Guardar* lo exporta.
4. Desde Python, sin interfaz (con `PYTHONPATH=src`):

   ```python
   from expresiones import de_expresion_a_minimo, eliminar_estados, comparar_expresiones, a_python
   c = de_expresion_a_minimo("(a+b)*abb")        # c.afn_lambda, c.cadena.subconjuntos.automata, c.minimo
   print(c.tamanos(), c.acepta("babb"), a_python(c.expresion))
   r = eliminar_estados(c.minimo)                 # r.expresion, r.pasos (un autómata generalizado por paso)
   print(r.expresion, comparar_expresiones(str(r.expresion), "(a+b)*abb").equivalentes)
   ```

Regenerar los archivos de `automatas/practica4/` y sus tablas: `python herramientas/practica4_generar.py`.

## Práctica 3: de AFD a expresiones regulares con JFLAP, y de AFN-λ a AFD mínimo en el software

**Fecha de entrega:** miércoles 4 de noviembre de 2026. La entrega es la confirmación que señala la etiqueta
**`practica3`**; la Práctica 2 quedó fija en la etiqueta `practica2`. El software interactivo es el de la
Práctica 2, ampliado en este mismo repositorio, como pide el enunciado.

| Documento | Contenido |
|---|---|
| [Ejercicio 1](docs/practica3/01-afd-a-er-jflap.md) | Cinco AFD convertidos con *Convert FA to RE* (cada estado eliminado, con capturas), verificación con *Convert to NFA* y *Compare Equivalence*, simplificación con leyes algebraicas, y los tres métodos a mano para dos AFD |
| [Ejercicio 2](docs/practica3/02-software.md) | Cerradura λ, simulación directa, eliminación de λ, subconjuntos, minimización, equivalencia y validación por lotes, con capturas; pruebas automatizadas y la justificación de la longitud de comparación |
| [Ejercicio 3](docs/practica3/03-algoritmos.md) | Para cada algoritmo: problema, resultado teórico con su referencia, pseudocódigo y sus funciones, ejemplo a mano contra el software y número de pasos |

| Carpeta | Contenido |
|---|---|
| `automatas/practica3/afd-a-er/` | Los cinco AFD (`.jff`) y sus expresiones de JFLAP (`*-ER.jff`) |
| `automatas/practica3/casos-de-prueba/` | Los `.jff` de la Lista 3 usados en las pruebas: 151-157, 192-194, 196-200 y 260-263 |
| `src/algoritmos.py` | Los algoritmos nuevos, con su registro paso a paso (núcleo, sin Flet) |
| `tests/test_practica3.py` | Pruebas del apartado 2.6 |
| `evidencias/practica3/` | Capturas de JFLAP (`jflap/`, una por paso), del simulador (`app/`), un informe de validación y la integración continua (`ci/`) |
| `herramientas/` | `JflapER.java` y `practica3_er.py` (Ejercicio 1 en JFLAP), `capturas_p3.py` (capturas del simulador) |

### Uso de las funciones nuevas

1. Cargue un autómata en la pestaña **1. Definir** (*Abrir .jff* o la lista *Autómatas del repositorio*; los
   casos de prueba están en `practica3/casos-de-prueba/`).
2. Pestaña **5. Paso a paso**: elija el algoritmo (*2.1 Cerradura λ*, *2.2 Eliminación de transiciones λ*,
   *2.3 Construcción de subconjuntos*, *2.4 Minimización de AFD* o *2.4 Equivalencia de dos autómatas*), pulse
   *Calcular* y avance con *Siguiente paso* / *Paso anterior* / *Hasta el final*. Para la cerradura elija el
   estado en *Estado para Cl(q)*; para la equivalencia, el segundo autómata en su lista. *Usar el resultado*
   reemplaza el autómata actual por el obtenido (para encadenar AFN-λ → AFN → AFD → mínimo o guardarlo).
3. Pestaña **3. Simular**: la *Simulación directa* muestra en cada paso los activos antes y después de la
   cerradura λ. En *Validación de varias cadenas*, *Cargar archivo de cadenas (.txt)* lee una cadena por línea
   (línea vacía o `λ` = cadena vacía, `#` = comentario) y *Guardar informe* escribe el resultado de cada una.
4. Desde Python, sin interfaz (con `PYTHONPATH=src`, como en las pruebas):

   ```python
   from formatos import cargar
   from algoritmos import de_afn_lambda_a_minimo, validar_lote, informe_lote
   c = de_afn_lambda_a_minimo(cargar("automatas/practica3/casos-de-prueba/L3-199.jff"))
   print("\n".join(c.sin_lambda.describir() + c.subconjuntos.describir() + c.minimo.describir()))
   ```

Regenerar el Ejercicio 1 (requiere Java y JFLAP 7.1): `set JFLAP_JAR=C:\ruta\JFLAP7.1.jar` y
`python herramientas/practica3_er.py`.

## Práctica 2

## Índice

| Documento | Contenido |
|---|---|
| [Ejercicio 1](docs/01-entorno.md) | Entorno reutilizado, flujo de ramas con *Pull Requests* e integración continua |
| [Ejercicio 2](docs/02-jflap.md) | Los problemas 94-263 clasificados en AFD, AFND y AFND-λ; λ-clausuras; conversiones y análisis comparativo |
| [Ejercicio 3](docs/03-simulador.md) | Simulador con interfaz gráfica: definición, importación, simulación paso a paso, exportación y pruebas |
| [Ejercicio 4](docs/04-investigacion.md) | Investigación, el artículo de Rabin y Scott (1959) y dos artículos nuevos |
| [Ejercicio 5](docs/05-del-articulo-al-automata.md) | El diagrama de estados de TCP modelado como AFD |
| [Propuesta](docs/propuesta.md) | Propuesta de artículo (apartado 5.3, opcional) |
| [Bibliografía](docs/bibliografia.md) | Referencias en formato APA 7 |

| Carpeta | Contenido |
|---|---|
| `automatas/lista2-afd/` | Sección **AFD**: todos los AFD de las Listas 2 y 3, en `.jff`, `.json` y `.xml` |
| `automatas/lista3-afnd/` | Sección **AFND** estándar |
| `automatas/lista3-afnd-lambda/` | Sección **AFND-λ** |
| `automatas/conversiones/` | AFND sin λ y AFD obtenidos con JFLAP; familia Lₙ |
| `automatas/aplicacion/` | El autómata de TCP del Ejercicio 5 |
| `src/` | `automata.py` y `formatos.py` (núcleo), `lenguajes.py` (Práctica 1) y `app.py` (interfaz) |
| `tests/` | Pruebas con pytest |
| `herramientas/` | Catálogo de ejercicios, generación de archivos y documentos, y herramientas Java que usan JFLAP |
| `evidencias/` | Capturas de Git, de la integración continua, de JFLAP y del simulador |

## Procedencia: Práctica 1

El entorno (`entorno/Dockerfile`, `entorno/compose.yml`, `requirements.txt`, `pytest.ini`), el módulo
`src/lenguajes.py` y sus pruebas `tests/test_lenguajes.py` proceden **sin cambios de código** de la Práctica 1:
[angelsaulhernandezaguilar-source/Teoria-computcion-4CM4](https://github.com/angelsaulhernandezaguilar-source/Teoria-computcion-4CM4).
También proceden de ella los 101 archivos `.jff` de los problemas con asterisco, copiados con
`herramientas/importar_p1.py`, y su catálogo (`herramientas/practica1.py`). El detalle está en el
[Ejercicio 1](docs/01-entorno.md).

## Cómo se ejecuta

Con Docker Desktop encendido, desde la carpeta `entorno/`:

```bash
docker compose build
docker compose run --rm py311 pytest -q
docker compose run --rm py312 pytest -q
docker compose run --rm py313 pytest -q
docker compose up py312      # simulador en http://localhost:8550
docker compose down
```

Sin Docker, con un entorno virtual:

```bash
py -3.12 -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
pytest -q
python src/app.py                # abre el simulador en una ventana
```

### Uso del simulador

1. **Definir** (pestaña 1): escriba Σ y Q separados por comas, pulse *Generar o actualizar la tabla*, elija q₀,
   marque F y llene las celdas de δ con los destinos separados por comas (la columna λ es para las
   transiciones λ). *Aplicar definición* valida la quíntupla. O bien abra un `.jff`, `.json` o `.xml`, o elija
   uno de la lista de autómatas del repositorio.
2. **Autómata** (pestaña 2): diagrama, tabla de transiciones, quíntupla y λ-clausuras; botones para quitar λ,
   convertir a AFD y minimizar.
3. **Simular** (pestaña 3): escriba la cadena (vacía = λ) y pulse *Validar*, o avance con *Siguiente paso*.
4. **Lenguajes** (pestaña 4): las operaciones de la Práctica 1.
5. *Guardar .jff / .json / .xml* (pestaña 1) exporta el autómata actual.

### Regenerar los autómatas y los documentos del Ejercicio 2

Requiere Java y JFLAP 7.1:

```bash
set JFLAP_JAR=C:\ruta\JFLAP7.1.jar          # bash: export JFLAP_JAR=/ruta/JFLAP7.1.jar
python herramientas/generar.py todo
python herramientas/aplicacion.py
```

## Convención para λ

En los tres formatos de archivo, **λ es la cadena vacía como símbolo leído**: `<read/>` en `.jff`,
`"lee": ""` en `.json` y `lee=""` en `.xml`. Es la convención de JFLAP y la del Anexo 3; por eso el alfabeto
nunca puede contener la cadena vacía. JFLAP no guarda el alfabeto en el `.jff`; este proyecto lo escribe en un
comentario `<!--alfabeto: [...]-->` que JFLAP ignora, y si falta lo deduce de las transiciones. Más detalles en
el [Ejercicio 3](docs/03-simulador.md#32-importación).

## Licencia y autoría

Trabajo académico individual para la Unidad de Aprendizaje de Teoría de la Computación, ESCOM–IPN, periodo 2027-1.
