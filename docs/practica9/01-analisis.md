# Práctica 9 · Ejercicio 1. Análisis de implementaciones existentes

[← Volver al índice](../../README.md)

Se revisan dos repositorios que usan una máquina de Turing para simular autómatas finitos deterministas (AFD),
se responde si pueden considerarse máquinas universales y se resuelve el ejercicio 461 de la Lista 8.

| Repositorio | Confirmación revisada | Archivo principal |
|---|---|---|
| [dankolesnikov/DFAtoTuringMachine](https://github.com/dankolesnikov/DFAtoTuringMachine) | `b9489b3` (12 de diciembre de 2017) | `FinalRelease.jff` |
| [HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA](https://github.com/HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA) | `603bd0d` (4 de marzo de 2021) | `block_machine_new.jff` |

Los archivos de esos repositorios no se copian aquí: `python herramientas/practica9_repos.py` los descarga en
`externos/`, en la confirmación indicada. Las dos máquinas se abrieron y se probaron en JFLAP 7.1; las
evidencias están en [`evidencias/practica9/jflap/afd-kolesnikov/`](../../evidencias/practica9/jflap/afd-kolesnikov/) y
[`afd-haitrieu/`](../../evidencias/practica9/jflap/afd-haitrieu/).

## 1. Cómo representan el AFD y su entrada

Las dos resuelven el mismo problema con el mismo formato (el de un proyecto de curso que ambos repositorios
citan). El AFD M = (Q, Σ, δ, q₀, F) y la cadena x se escriben en una sola cadena, y todo se numera **en unario**:

| Elemento | Representación |
|---|---|
| Estados | El primero es `1`, el segundo `11`, el tercero `111`, … El **estado inicial siempre es `1`** |
| Símbolos de Σ | El primero es `1`, el segundo `11`, … (en HaiTrieuNg: a = `1`, b = `11`, c = `111`, …) |
| Una transición δ(qᵢ, a) = qₖ | `D` seguida de tres números separados por `0`: `D` qᵢ `0` a `0` qₖ. Por ejemplo, `D11010111` es δ(q₂, a) = q₃ |
| Estados de aceptación | `F` seguida de sus números separados por `0`. Si no hay ninguno queda la `F` sola |
| La cadena x | Sus símbolos, con los mismos números, separados por `0`. Si x = λ no se escribe nada |
| La entrada completa | ⟨x⟩ ⟨δ⟩ ⟨F⟩: primero la cadena, luego todas las transiciones y al final los estados de aceptación |

Q y Σ no se escriben: basta usar sus números en δ, en x y en F. El mismo número significa cosas distintas según
el lugar que ocupa (`11` puede ser el segundo estado o el segundo símbolo). No se guarda ningún símbolo que se
escriba ni ninguna dirección de movimiento, porque un AFD no escribe y siempre avanza.

**Ejemplo propio.** El AFD con el que se probaron las dos máquinas reconoce las cadenas sobre {a, b} que
terminan en `ab`: Q = {p0, p1, p2}, q₀ = p0, F = {p2} y

| δ | a | b |
|---|---|---|
| →p0 | p1 | p0 |
| p1 | p1 | p2 |
| *p2 | p1 | p0 |

Con p0 = `1`, p1 = `11`, p2 = `111`, a = `1` y b = `11`, sus seis transiciones son `D101011` `D101101`
`D1101011` `D110110111` `D11101011` `D11101101`, sus estados de aceptación `F111` y la cadena `ab` es `1011`:

```
1011D101011D101101D1101011D110110111D11101011D11101101F111
```

(`codificar_afd` en [`src/universal.py`](../../src/universal.py) escribe estas cadenas; están todas en
[`turing/practica9/afd-termina-en-ab.txt`](../../turing/practica9/afd-termina-en-ab.txt).)

## 2. Cómo procesa la máquina esa entrada

Las dos son máquinas de Turing **de una cinta**, armadas con bloques de JFLAP, y hacen lo mismo que haría una
persona con esa cadena y un lápiz: recordar en qué estado va el AFD, tomar el siguiente símbolo de x, buscar la
transición que corresponde, y al final mirar si el estado está en F. Como la máquina no puede «recordar» un
número arbitrario en su control finito, todo se hace **marcando símbolos en la cinta** y comparando números
unarios uno a uno, con recorridos de ida y vuelta.

| | dankolesnikov/DFAtoTuringMachine | HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA |
|---|---|---|
| Estructura | 48 nodos en el nivel superior (18 son bloques con nombre, `block1` … `block13c`); 150 estados y 485 transiciones en total | 3 nodos en el nivel superior: el bloque `input` (41 estados, 229 transiciones), el bloque `output_new` (17 estados, 49 transiciones) y el estado final |
| Símbolos auxiliares | `x`, `y`, `z`, `X`, `Z`, `a`, `b`, `d` para marcar unos ya comparados y segmentos `D` ya visitados | `x`, `y`, `z`, `u`, `v`, `k`, `m`, `n`, `N`, `T`, `C` |
| Recursos de JFLAP | Movimiento `S`, comodines `~` y `!` | Movimiento `S` y comodín `~` |
| Ciclo principal (según las notas de sus autores en el archivo) | El bloque 1 toma un símbolo de x y lo compara con el símbolo del segmento `D` candidato; los bloques 4 y 8 comparan dos números unarios (cuentan marcas `z` contra `x`, y `a` contra `y`); el bloque 13 busca el segmento `D` cuyo estado coincide con el actual; los bloques 3, 10 y 11 borran las marcas y vuelven a empezar cuando un segmento no coincide | El bloque `input` se encarga de la simulación: por cada símbolo de x localiza, entre los segmentos `D`, el que tiene el estado actual y ese símbolo, y toma su tercer campo como nuevo estado actual. Cuando x se acaba pasa el control al bloque `output_new` |
| Final | El bloque 12 detecta que x se acabó y el bloque 6 compara el estado actual con cada número que sigue a `F` | El bloque `output_new` compara el estado actual con cada número que sigue a `F` |
| Respuesta | Escribe `A` (acepta) o `R` (rechaza) y se detiene en su estado final. Se usa como transductor (*Multiple Run (Transducer)*) | Lo mismo: `A` o `R` |

En las dos, el control de la máquina es fijo y la «memoria» del AFD simulado (su estado actual y cuánto de x
falta por leer) vive en la cinta, como marcas sobre la propia descripción.

### Prueba en JFLAP 7.1

Se codificó el AFD del ejemplo con doce cadenas (seis que terminan en `ab` y seis que no, entre ellas λ) y se
ejecutaron las dos máquinas con *Input > Multiple Run (Transducer)*. La última columna es la respuesta del
decididor del software (`decidir_afd`, que se describe en el ejercicio 461).

| Cadena x | ¿Termina en ab? | ⟨M, x⟩ | HaiTrieuNg (salida) | Kolesnikov, *Multiple Run* | Kolesnikov, paso a paso | Decididor del software |
|---|---|---|---|---|---|---|
| `ab` | sí | `1011D101011D101101D1101011… (58 símbolos)` | A | Reject, sin salida | se detiene en q3 sin salida | se detiene en 2 pasos; acepta |
| `aab` | sí | `101011D101011D101101D11010… (60 símbolos)` | A | Reject, sin salida | salida A | se detiene en 3 pasos; acepta |
| `bab` | sí | `1101011D101011D101101D1101… (61 símbolos)` | A | Reject, sin salida | salida R | se detiene en 3 pasos; acepta |
| `abab` | sí | `101101011D101011D101101D11… (63 símbolos)` | A | Reject, sin salida | se detiene en q3 sin salida | se detiene en 4 pasos; acepta |
| `aaab` | sí | `10101011D101011D101101D110… (62 símbolos)` | A | Reject, sin salida | se detiene en q24 sin salida | se detiene en 4 pasos; acepta |
| `bbab` | sí | `1101101011D101011D101101D1… (64 símbolos)` | A | Reject, sin salida | salida R | se detiene en 4 pasos; acepta |
| `λ` | no | `D101011D101101D1101011D110… (54 símbolos)` | R | Reject, sin salida | se detiene en q6 sin salida | se detiene en 0 pasos; rechaza |
| `a` | no | `1D101011D101101D1101011D11… (55 símbolos)` | R | Reject, sin salida | salida R | se detiene en 1 pasos; rechaza |
| `b` | no | `11D101011D101101D1101011D1… (56 símbolos)` | R | Reject, sin salida | salida R | se detiene en 1 pasos; rechaza |
| `ba` | no | `1101D101011D101101D1101011… (58 símbolos)` | R | Reject, sin salida | salida R | se detiene en 2 pasos; rechaza |
| `abb` | no | `1011011D101011D101101D1101… (61 símbolos)` | R | Reject, sin salida | se detiene en q3 sin salida | se detiene en 3 pasos; rechaza |
| `aba` | no | `101101D101011D101101D11010… (60 símbolos)` | R | Reject, sin salida | se detiene en q3 sin salida | se detiene en 3 pasos; rechaza |

![HaiTrieuNg con las doce cadenas](../../evidencias/practica9/jflap/afd-haitrieu/multiple.png)

![Kolesnikov con las doce cadenas](../../evidencias/practica9/jflap/afd-kolesnikov/multiple.png)

* **HaiTrieuNg** responde bien las doce: `A` para las seis cadenas que terminan en `ab` y `R` para las demás,
  incluida λ.
* **Kolesnikov**, en JFLAP 7.1, no produce ninguna salida correcta en *Multiple Run*: todas las filas quedan en
  *Reject* y sin salida, es decir, la máquina se atora en un estado que no es final. Recorrida paso a paso
  termina con `A` o `R` solo en algunas cadenas, y no siempre con la letra correcta. El README advierte dos
  veces que «hay errores en esta máquina», y el repositorio incluye su propio `JFLAP.jar` (que no se ejecutó);
  lo que aquí se afirma es solo que **en JFLAP 7.1 no funciona correctamente**. `tests/test_practica9.py` deja
  constancia de los dos resultados.

## 3. ¿Qué hace que una máquina sea universal?

**Que la máquina que simula sea un dato y no una parte de su construcción, y que ese dato pueda ser la
descripción de cualquier máquina de Turing.** Una máquina de Turing universal U:

1. **Recibe la descripción de otra máquina como entrada.** Su cinta contiene ⟨M, w⟩: una cadena que describe a M
   (sus estados, sus símbolos y toda su función de transición) y la entrada w.
2. **Tiene una tabla de transiciones fija**, que no depende de M. Lo que está «fijo en sus transiciones» no es
   el comportamiento de ninguna M, sino el procedimiento para *interpretar* descripciones: buscar la transición
   que corresponde al estado y al símbolo actuales, y aplicarla.
3. **Se comporta como M con w para toda M y toda w**: acepta si M acepta, rechaza si M rechaza y **no se detiene
   si M no se detiene**.

Una máquina cuyo comportamiento está fijo en sus transiciones (por ejemplo, la que reconoce aⁿbⁿcⁿ) resuelve un
problema; U resuelve el problema de *ejecutar* cualquier otra. Es la diferencia entre una calculadora que solo
suma y una computadora que ejecuta el programa que se le cargue: en U el programa y los datos están en la misma
cinta (Turing, 1937; Hopcroft et al., 2007, §9.2.3).

## 4. ¿Pueden considerarse máquinas de Turing universales?

**No.**

Las dos máquinas sí cumplen la primera condición: reciben la descripción de otra máquina como entrada y su
tabla no depende del autómata simulado. En ese sentido son *intérpretes*, y son «universales para los AFD»:
una sola máquina simula a cualquier autómata finito determinista. Pero no cumplen la que da el nombre, porque
**solo admiten AFD como dato**:

| | Máquina que simula AFD | Máquina de Turing universal |
|---|---|---|
| Qué puede describir su entrada | Solo un AFD: transiciones (estado, símbolo) → estado | Cualquier máquina de Turing: transiciones (estado, símbolo) → (estado, símbolo escrito, dirección) |
| Memoria de la máquina simulada | Ninguna aparte del estado: no hay campo para escribir ni para moverse a la izquierda | Una cinta ilimitada que la máquina simulada lee, escribe y recorre en ambos sentidos |
| Duración de la simulación | Exactamente \|x\| pasos del AFD: siempre termina | Los pasos que dé M: puede no terminar |
| Lenguaje que decide o reconoce | A_AFD = {⟨M, x⟩ : M es un AFD que acepta x}, que es **recursivo** | L_u = {⟨M, w⟩ : M es una MT que acepta w}, que es recursivamente enumerable pero **no recursivo** |
| Lenguajes de las máquinas que puede simular | Los regulares | Todos los recursivamente enumerables |

El argumento decisivo es el de la tercera y la cuarta filas. Estas máquinas **siempre se detienen** y siempre
responden `A` o `R`. Una máquina universal no puede tener esa propiedad: si U se detuviera siempre, decidiría
L_u, y L_u no es recursivo (Hopcroft et al., 2007, teorema 9.6). Dicho de otro modo, ninguna de las dos puede
simular, por ejemplo, la máquina que reconoce aⁿbⁿcⁿ ni la que genera todas las cadenas binarias sin detenerse
(ejercicios 395 y 403 de la Práctica 8): no hay forma de escribirlas en su formato de entrada, porque ese
formato no tiene dónde decir qué se escribe ni hacia dónde se mueve la cabeza.

La comparación sí es útil en el otro sentido: la máquina universal que se usa en el
[Ejercicio 2](02-mtu-jflap.md) viene del mismo curso, un semestre después, y su formato es este mismo con dos
campos más por transición (el símbolo que se escribe y la dirección). Con esos dos campos la máquina simulada
ya puede usar la cinta como memoria, y la simuladora deja de ser un decididor para convertirse en una máquina
universal.

## 5. Ejercicio 461 de la Lista 8

> Demuestre que el siguiente lenguaje es recursivo: L₁ = {⟨M, x⟩ \| M es un DFA y M se detiene en x}.
> Justifique por qué este lenguaje puede ser decidido por una Máquina de Turing.

**Qué hay que demostrar.** Un lenguaje es recursivo si existe una máquina de Turing que lo reconoce y que se
detiene con toda entrada (Hopcroft et al., 2007, §9.2.1). Hay que dar un algoritmo que, con cualquier cadena s,
termine y responda «sí» cuando s ∈ L₁ y «no» cuando s ∉ L₁.

**Cuántos pasos da un AFD.** Sea M = (Q, Σ, δ, q₀, F) un AFD y x = a₁a₂⋯aₙ. En cada paso M lee **un** símbolo
de la entrada y cambia de estado: no tiene transiciones λ, no puede retroceder y no puede escribir. Después de
k pasos ha leído exactamente los primeros k símbolos. Por lo tanto **M da a lo más n = |x| pasos**: exactamente n
si δ es total, y menos si δ no está definida para alguna pareja (en cuyo caso se detiene antes). En cualquiera
de los dos casos M se detiene. No existe ninguna entrada con la que un AFD no se detenga.

**Algoritmo D.** Con la entrada s:

1. Comprobar que s tiene la forma ⟨M, x⟩ con M un AFD: que es una lista de transiciones bien escritas, que no hay
   dos transiciones distintas para el mismo estado y el mismo símbolo (determinismo) y que x está formada por
   símbolos de Σ. Si no, responder **no**.
2. Simular M sobre x: poner `actual` = q₀ y, para i = 1, …, n, buscar δ(`actual`, aᵢ); si no está definida,
   terminar la simulación; si lo está, hacer `actual` = δ(`actual`, aᵢ).
3. La simulación terminó, así que M se detuvo con x: responder **sí**.

**Por qué D siempre termina.** El paso 1 recorre s una vez (comparar cada transición con las anteriores toma a
lo más |s|² comparaciones). El paso 2 es un ciclo con **a lo más n vueltas**, porque en cada vuelta se consume
un símbolo de x y x es finita; cada vuelta busca en una lista finita de transiciones. El paso 3 es inmediato. D
hace, entonces, un número de operaciones acotado por un polinomio en |s|, y nunca entra en un ciclo que dependa
de M.

**Por qué D es correcto.** Si s ∉ L₁ es porque s no codifica a un AFD con una entrada, y D responde «no» en el
paso 1. Si s = ⟨M, x⟩ con M un AFD, por el argumento de arriba M se detiene con x, así que s ∈ L₁, y D responde
«sí» en el paso 3. D decide L₁.

**Por qué lo puede hacer una máquina de Turing.** D solo necesita recordar en qué estado va M y por qué símbolo
de x va, y comparar números; todo eso se puede anotar en la cinta. No es una afirmación abstracta: las dos
máquinas analizadas arriba son justamente máquinas de Turing que ejecutan el paso 2 sobre este formato de
entrada, y la de HaiTrieuNg lo hizo correctamente con las doce cadenas probadas. Con una máquina de tres cintas
es aún más directo: ⟨M, x⟩ en la primera, el estado actual en la segunda y la posición en x en la tercera.

**Conclusión.** L₁ es recursivo. De hecho L₁ es simplemente el conjunto de las codificaciones bien formadas de
una pareja (AFD, cadena): la condición «M se detiene con x» se cumple siempre. El paso 2 no hace falta para
responder, pero muestra de dónde sale la cota de |x| pasos, y con una línea más resuelve el problema
vecino: responder «sí» solo si `actual` ∈ F decide A_AFD = {⟨M, x⟩ : M es un AFD que acepta x}, que también es
recursivo (Sipser, 2012, teorema 4.1).

El contraste con las máquinas de Turing es el punto de la práctica: el lenguaje análogo
{⟨M, x⟩ : M es una máquina de Turing y M se detiene con x} **no** es recursivo (es el problema de la
detención). El algoritmo D no se puede copiar porque su paso 2 dejaría de tener una cota: una máquina de Turing
puede retroceder, escribir y volver a leer, y no hay ningún número, calculable a partir de |x|, que limite sus
pasos.

**En el software.** `decidir_afd` ([`src/universal.py`](../../src/universal.py)) es el algoritmo D para el
formato de la sección 1. Devuelve si la cadena pertenece a L₁, cuántos pasos dio M, |x| y, además, si M acepta.
`tests/test_practica9.py` lo ejecuta con las 127 cadenas sobre {a, b} de longitud 0 a 6 y comprueba que
siempre responde, que el número de pasos es |x|, que con una δ parcial es menor y que una cadena mal formada o
un autómata no determinista quedan fuera de L₁.

```python
from universal import codificar_afd, decidir_afd
from practica9_catalogo import AFD            # las cadenas sobre {a, b} que terminan en ab

d = decidir_afd(codificar_afd(AFD, "abab"))
print(d.pertenece, d.pasos, d.longitud, d.acepta)     # True 4 4 True
print(decidir_afd("D10101101011F11").motivo)          # una máquina de Turing no tiene la forma de un AFD
```

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley.

Kolesnikov, D. (2017). *DFAtoTuringMachine* [Software]. GitHub. Recuperado el 14 de diciembre de 2026, de
https://github.com/dankolesnikov/DFAtoTuringMachine

Nguyen, H. T. (2021). *Turing-Machine-TM-that-simulates-DFA* [Software]. GitHub. Recuperado el 14 de diciembre
de 2026, de https://github.com/HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA

Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
