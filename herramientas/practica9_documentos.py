"""Práctica 9: escribe docs/practica9/01-analisis.md y docs/practica9/02-mtu-jflap.md.

Las tablas se arman con el catálogo (practica9_catalogo.py), lo que dejó JFLAP en
evidencias/practica9/jflap/ (practica9_jflap.py) y lo que calcula el software (src/universal.py).

    python herramientas/practica9_documentos.py
"""

import csv

from practica8_catalogo import CASOS
from practica9_catalogo import AFD, CADENAS_AFD, RAIZ, SIMULADAS, cadenas, maquina
from practica9_repos import REPOS, url
from universal import codificar, codificar_afd, codificar_unaria, decidir_afd, ejecutar_universal

DOCS = RAIZ / "docs" / "practica9"
JFLAP = RAIZ / "evidencias" / "practica9" / "jflap"
EVID = "../../evidencias/practica9/jflap"
PROPIA = ["L7-404", "L7-406", "L7-393"]
EN_ESPANOL = {"Accept": "acepta", "Reject": "rechaza", "Running": "sigue corriendo"}


def tsv(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def tabla_md(filas, codigo=()):
    lineas = ["| " + " | ".join(filas[0]) + " |", "|" + "---|" * len(filas[0])]
    lineas += ["| " + " | ".join(f"`{c}`" if k in codigo and c not in ("—", "") else str(c).replace("|", "\\|")
                                 for k, c in enumerate(f)) + " |" for f in filas[1:]]
    return "\n".join(lineas)


def corto(texto, n=34):
    return texto if len(texto) <= n else f"{texto[:n]}… ({len(texto)} símbolos)"


def commit(clave):
    return REPOS[clave][1][:7]


# ----------------------------------------------------------------------
# Ejercicio 1
# ----------------------------------------------------------------------

def tabla_afd():
    filas = [["Cadena x", "¿Termina en ab?", "⟨M, x⟩", "HaiTrieuNg (salida)", "Kolesnikov, *Multiple Run*",
              "Kolesnikov, paso a paso", "Decididor del software"]]
    hai = tsv(JFLAP / "afd-haitrieu" / "resultado.tsv")
    kol = tsv(JFLAP / "afd-kolesnikov" / "resultado.tsv")
    kol_pasos = tsv(JFLAP / "afd-kolesnikov" / "corridas.tsv")
    for w, h, k, kp in zip(CADENAS_AFD, hai, kol, kol_pasos):
        d = decidir_afd(codificar_afd(AFD, w))
        paso = (f"salida {kp['salida']}" if kp["JFLAP"] == "Accept" else f"se detiene en {kp['estado']} sin salida")
        filas.append([w or "λ", "sí" if AFD.acepta(w) else "no", corto(codificar_afd(AFD, w), 26), h["salida1"],
                      f"{k['JFLAP']}, sin salida" if not k["salida1"] else k["salida1"], paso,
                      f"se detiene en {d.pasos} pasos; {'acepta' if d.acepta else 'rechaza'}"])
    return tabla_md(filas, codigo=(0, 2))


ANALISIS = """# Práctica 9 · Ejercicio 1. Análisis de implementaciones existentes

[← Volver al índice](../../README.md)

Se revisan dos repositorios que usan una máquina de Turing para simular autómatas finitos deterministas (AFD),
se responde si pueden considerarse máquinas universales y se resuelve el ejercicio 461 de la Lista 8.

| Repositorio | Confirmación revisada | Archivo principal |
|---|---|---|
| [dankolesnikov/DFAtoTuringMachine]({u_kol}) | `{c_kol}` (12 de diciembre de 2017) | `FinalRelease.jff` |
| [HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA]({u_hai}) | `{c_hai}` (4 de marzo de 2021) | `block_machine_new.jff` |

Los archivos de esos repositorios no se copian aquí: `python herramientas/practica9_repos.py` los descarga en
`externos/`, en la confirmación indicada. Las dos máquinas se abrieron y se probaron en JFLAP 7.1; las
evidencias están en [`evidencias/practica9/jflap/afd-kolesnikov/`]({evid}/afd-kolesnikov/) y
[`afd-haitrieu/`]({evid}/afd-haitrieu/).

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

**Ejemplo propio.** El AFD con el que se probaron las dos máquinas reconoce las cadenas sobre {{a, b}} que
terminan en `ab`: Q = {{p0, p1, p2}}, q₀ = p0, F = {{p2}} y

| δ | a | b |
|---|---|---|
| →p0 | p1 | p0 |
| p1 | p1 | p2 |
| *p2 | p1 | p0 |

Con p0 = `1`, p1 = `11`, p2 = `111`, a = `1` y b = `11`, sus seis transiciones son `D101011` `D101101`
`D1101011` `D110110111` `D11101011` `D11101101`, sus estados de aceptación `F111` y la cadena `ab` es `1011`:

```
{ejemplo}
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

{tabla_afd}

![HaiTrieuNg con las doce cadenas]({evid}/afd-haitrieu/multiple.png)

![Kolesnikov con las doce cadenas]({evid}/afd-kolesnikov/multiple.png)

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
| Duración de la simulación | Exactamente \\|x\\| pasos del AFD: siempre termina | Los pasos que dé M: puede no terminar |
| Lenguaje que decide o reconoce | A_AFD = {{⟨M, x⟩ : M es un AFD que acepta x}}, que es **recursivo** | L_u = {{⟨M, w⟩ : M es una MT que acepta w}}, que es recursivamente enumerable pero **no recursivo** |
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

> Demuestre que el siguiente lenguaje es recursivo: L₁ = {{⟨M, x⟩ \\| M es un DFA y M se detiene en x}}.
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
vecino: responder «sí» solo si `actual` ∈ F decide A_AFD = {{⟨M, x⟩ : M es un AFD que acepta x}}, que también es
recursivo (Sipser, 2012, teorema 4.1).

El contraste con las máquinas de Turing es el punto de la práctica: el lenguaje análogo
{{⟨M, x⟩ : M es una máquina de Turing y M se detiene con x}} **no** es recursivo (es el problema de la
detención). El algoritmo D no se puede copiar porque su paso 2 dejaría de tener una cota: una máquina de Turing
puede retroceder, escribir y volver a leer, y no hay ningún número, calculable a partir de |x|, que limite sus
pasos.

**En el software.** `decidir_afd` ([`src/universal.py`](../../src/universal.py)) es el algoritmo D para el
formato de la sección 1. Devuelve si la cadena pertenece a L₁, cuántos pasos dio M, |x| y, además, si M acepta.
`tests/test_practica9.py` lo ejecuta con las 127 cadenas sobre {{a, b}} de longitud 0 a 6 y comprueba que
siempre responde, que el número de pasos es |x|, que con una δ parcial es menor y que una cadena mal formada o
un autómata no determinista quedan fuera de L₁.

```python
from universal import codificar_afd, decidir_afd
from practica9_catalogo import AFD            # las cadenas sobre {{a, b}} que terminan en ab

d = decidir_afd(codificar_afd(AFD, "abab"))
print(d.pertenece, d.pasos, d.longitud, d.acepta)     # True 4 4 True
print(decidir_afd("D10101101011F11").motivo)          # una máquina de Turing no tiene la forma de un AFD
```

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley.

Kolesnikov, D. (2017). *DFAtoTuringMachine* [Software]. GitHub. Recuperado el 14 de diciembre de 2026, de
{u_kol}

Nguyen, H. T. (2021). *Turing-Machine-TM-that-simulates-DFA* [Software]. GitHub. Recuperado el 14 de diciembre
de 2026, de {u_hai}

Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
"""


# ----------------------------------------------------------------------
# Ejercicio 2
# ----------------------------------------------------------------------

def seccion_maquina(nombre):
    """Las pruebas de una máquina de la Lista 7 en la máquina universal de una cinta."""
    caso, m = CASOS[nombre], maquina(nombre)
    cod = codificar_unaria(m)
    carpeta = JFLAP / "lyhng" / nombre
    multiple, corridas = tsv(carpeta / "resultado.tsv"), tsv(carpeta / "corridas.tsv")
    filas = [["Cadena w", "Entrada de la MTU", "M directa", "Pasos de M", "Salida de la MTU", "Pasos de la MTU",
              "¿Coinciden?"]]
    for w, t, c in zip(cadenas(nombre), multiple, corridas):
        r = m.ejecutar(w)
        igual = {"A": "acepta", "R": "rechaza"}.get(t["salida1"]) == r.resultado
        filas.append([w or "λ", corto(cod.pareja(w), 30), r.resultado, str(r.pasos), t["salida1"], c["pasos"],
                      "sí" if igual else "NO"])
    s = [f"### {nombre} · {caso.descripcion}", "",
         f"Es la máquina del [ejercicio {caso.ejercicio}](../practica8/01-maquinas-de-turing-jflap.md"
         f"#{nombre.lower()}--ejercicio-{caso.ejercicio}) de la Práctica 8: {len(m.estados)} estados, "
         f"{len(m.alfabeto_cinta)} símbolos de cinta y {len(cod.transiciones)} transiciones. ⟨M⟩ tiene "
         f"{len(cod.codigo)} símbolos; las entradas completas están en "
         f"[`turing/practica9/{nombre}-unaria.txt`](../../turing/practica9/{nombre}-unaria.txt).", "",
         "Estados: " + ", ".join(f"{f[0]} = `{f[1]}`" for f in cod.tabla_estados()[1:]) + ". Símbolos: "
         + ", ".join(f"{f[0]} = `{f[1]}`" for f in cod.tabla_simbolos()[1:]) + ".", "",
         tabla_md(filas, codigo=(0, 1)), "",
         f"![Multiple Run (Transducer) de la MTU con {nombre}]({EVID}/lyhng/{nombre}/multiple.png)", ""]
    return "\n".join(s)


def tabla_propia():
    filas = [["Máquina", "Cadena w", "M directa", "Pasos de M", "U en JFLAP", "Pasos de U en JFLAP",
              "Pasos de U en el software", "¿Coinciden?"]]
    for nombre in PROPIA:
        m = maquina(nombre)
        cod = codificar(m)
        for w, c in zip(cadenas(nombre), tsv(JFLAP / "propia" / nombre / "corridas.tsv")):
            r, u = m.ejecutar(w), ejecutar_universal(cod.pareja(w))
            igual = EN_ESPANOL[c["JFLAP"]] == r.resultado == u.resultado and int(c["pasos"]) == u.pasos_u
            filas.append([nombre, w or "λ", r.resultado, str(r.pasos), EN_ESPANOL[c["JFLAP"]], c["pasos"],
                          str(u.pasos_u), "sí" if igual else "NO"])
    return tabla_md(filas, codigo=(1,))


def tabla_costos():
    """La misma máquina y la misma cadena en las dos máquinas universales."""
    filas = [["Máquina", "Cadena w", "Pasos de M", "MTU de una cinta (lyhng)", "U de cuatro cintas (propia)",
              "Razón"]]
    for nombre in PROPIA:
        m = maquina(nombre)
        una = {f["cadena"]: int(f["pasos"]) for f in tsv(JFLAP / "lyhng" / nombre / "corridas.tsv")}
        cod_u, cod = codificar_unaria(m), codificar(m)
        for w in cadenas(nombre)[:6:2] + cadenas(nombre)[-1:]:
            a, b = una[cod_u.pareja(w)], ejecutar_universal(cod.pareja(w)).pasos_u
            filas.append([nombre, w or "λ", str(m.ejecutar(w).pasos), str(a), str(b), f"{a / b:.1f}"])
    return tabla_md(filas, codigo=(1,))


def tabla_rcopstein():
    filas = [["Caso", "Cadena de M", "Entrada", "Lo esperado", "JFLAP", "Pasos"]]
    for f, c in zip(tsv(JFLAP / "rcopstein-con-estados" / "casos.tsv"),
                    tsv(JFLAP / "rcopstein-con-estados" / "corridas.tsv")):
        esperado = f["directa"] or "—"
        filas.append([f["maquina"], f["cadena"], corto(f["entrada"], 30), esperado,
                      "se detiene en su estado final" if c["JFLAP"] == "Accept" else
                      f"se detiene en {c['estado']}, que no es final", c["pasos"]])
    return tabla_md(filas, codigo=(1, 2))


def ejemplo_404():
    cod = codificar_unaria(maquina("L7-404"))
    return "\n".join([
        tabla_md(cod.tabla_estados(), codigo=(1,)), "", tabla_md(cod.tabla_simbolos(), codigo=(1,)), "",
        tabla_md(cod.tabla_transiciones(), codigo=(1,)), "",
        f"Estados de aceptación: `{cod.finales}`. Cadena w = `0110`: `{cod.codificar_cadena('0110')}`. "
        f"La entrada de la MTU, de {len(cod.pareja('0110'))} símbolos:", "", "```", cod.pareja("0110"), "```"])


MTU = """# Práctica 9 · Ejercicio 2. Máquina de Turing universal en JFLAP

[← Volver al índice](../../README.md)

Se probaron en JFLAP 7.1 las dos máquinas universales de los repositorios que indica la práctica, se eligió la
que funciona, se documentó su esquema de codificación y se usó para ejecutar seis máquinas de Turing de la
Lista 7, codificadas aquí, con las mismas cadenas de la Práctica 8. Además se ejecutó en JFLAP la máquina
universal propia (la del software).

| Repositorio | Confirmación probada | Archivo |
|---|---|---|
| [lyhng/universal-tm]({u_ly}) | `{c_ly}` (12 de mayo de 2018) | `src/main.jff` |
| [rcopstein/universal-turing-machine]({u_rc}) | `{c_rc}` (18 de marzo de 2017) | `Universal Turing Machine.jff` |

Los archivos de esos repositorios no se copian aquí: `python herramientas/practica9_repos.py` los descarga en
`externos/`. **Las máquinas universales son de sus autores; las codificaciones de las máquinas y de sus
entradas, y todas las pruebas, son propias**: las escribe `codificar_unaria`
([`src/universal.py`](../../src/universal.py)) a partir de las máquinas de la Práctica 8, las ejecuta
`herramientas/practica9_jflap.py` en la ventana de JFLAP y este documento lo arma
`herramientas/practica9_documentos.py` con lo que JFLAP respondió
([`evidencias/practica9/jflap/`]({evid}/)).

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
Este es el error que da JFLAP 7.1 al leerlo ([`rcopstein/error.txt`]({evid}/rcopstein/error.txt)):

```
{error}
```

Para saber si el problema era solo de formato se hizo una copia que cambia `<block>` por `<state>` y nada más
(`rcopstein_con_estados` en `herramientas/practica9_repos.py`: los mismos 35 estados, las mismas 89
transiciones). Esa copia sí abre. Como es una máquina de cuatro cintas, se recorrió con el simulador de *Step*
(la tabla de *Multiple Run* de JFLAP 7.1 no es confiable con varias cintas; véase la
[Práctica 8](../practica8/01-maquinas-de-turing-jflap.md#nota-sobre-las-máquinas-multicinta-en-jflap-71)). Se
le dieron los cuatro ejemplos de su informe y tres pruebas propias con la máquina de un solo estado
δ(Q1, 0) = (Q1, 0, R):

{tabla_rcopstein}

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
{total} entradas propias de la sección 5 y respondió bien **todas**.

![La máquina universal de una cinta en el editor de JFLAP]({evid}/lyhng/L7-404/diagrama.png)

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

* El alfabeto de la MTU es {{`0`, `1`, `D`, `F`}} más los símbolos con que marca la cinta. El `0` nunca es un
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

{ejemplo_404}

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
la Práctica 8: {total} entradas, {aceptadas} que M acepta y {rechazadas} que rechaza, con la cadena vacía en
todas. «M directa» es el resultado de la máquina original (el mismo que dio JFLAP en la Práctica 8); «Salida de
la MTU» es la columna *Output* de *Input > Multiple Run (Transducer)*; «Pasos de la MTU» son los que dio hasta
detenerse.

{resumen}

En las {total} entradas la MTU deja `A` exactamente cuando M acepta y `R` exactamente cuando M rechaza.
`tests/test_practica9.py` comprueba, en cada ejecución de las pruebas, que cada entrada guardada es la que
escribe el software y que la salida de JFLAP coincide con la simulación directa.

{secciones}

### Paso a paso

Con *Input > Step*, la entrada más corta que se acepta (la 404 con λ: {pasos_si} pasos de la MTU para un solo
paso de M) y la más corta que se rechaza (la 401 con λ: {pasos_no} pasos; M no tiene transición desde el
inicio). Se muestran las primeras y las últimas vistas; la configuración de cada paso está en los `.tsv`.

<details><summary>404 con λ: la MTU termina en <code>accept</code> y deja A</summary>

![Step de la MTU con la 404 y λ]({evid}/lyhng/L7-404/paso-si.png)

[`paso-si.tsv`]({evid}/lyhng/L7-404/paso-si.tsv)

</details>

<details><summary>401 con λ: la MTU termina en <code>reject</code> y deja R</summary>

![Step de la MTU con la 401 y λ]({evid}/lyhng/L7-401/paso-no.png)

[`paso-no.tsv`]({evid}/lyhng/L7-401/paso-no.tsv)

</details>

### Una máquina que no se detiene

La máquina `ciclo` ([`turing/practica9/ciclo.jff`](../../turing/practica9/ciclo.jff)) avanza a la derecha para
siempre: δ(q0, a) = (q0, a, R) y δ(q0, B) = (q0, B, R). Su entrada para la MTU, con w = `aa`, es
`{ciclo}`. Después de {pasos_ciclo} pasos la MTU seguía trabajando, sin `A` ni `R` en la cinta: se comporta como
M, que tampoco se detiene. (No se usó *Multiple Run* porque JFLAP no regresa de esa tabla mientras la máquina
no se detenga.)

## 6. La máquina universal propia, dentro de JFLAP

La máquina universal del software ([Práctica 8, puntaje adicional](../practica8/03-maquina-universal.md)) es
una máquina de Turing de cuatro cintas con la codificación binaria de Hopcroft, Motwani y Ullman, y está
exportada en [`turing/universal/U.jff`](../../turing/universal/U.jff). No usa bloques ni comodines, así que
JFLAP 7.1 la abre como una máquina estándar. Se ejecutó con tres de las máquinas anteriores, recorriéndola con
el simulador de *Step* hasta que se detiene:

{tabla_propia}

JFLAP y el software dan **el mismo número de pasos** en todas, y terminan en el mismo estado (`acepta` o
`rechaza`). Para una de ellas (la 404 con `0110`, {pasos_u} pasos) se guardó la configuración de cada paso que
mostró JFLAP —el estado, las cuatro cintas y las cuatro cabezas— y `tests/test_practica9.py` la compara, paso
por paso, con la del software.

<details><summary>U con ⟨404, 0110⟩ en JFLAP: primeras y últimas vistas de <i>Step</i></summary>

![Step de U en JFLAP]({evid}/propia/L7-404/paso-si.png)

[`paso-si.tsv`]({evid}/propia/L7-404/paso-si.tsv)

</details>

### Una cinta contra cuatro

La misma máquina y la misma cadena en las dos máquinas universales:

{tabla_costos}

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
* Con la máquina elegida y las codificaciones propias, las {total} pruebas coinciden con la simulación directa.
  La universal no «sabe» reconocer aⁿbⁿcⁿ ni paréntesis balanceados: solo cambia la cadena de entrada.
* La universal hereda todo de M, también no detenerse. No puede avisar que M no terminará, porque entonces
  decidiría el problema de la detención.
* Simular cuesta: entre miles y más de un millón de pasos para máquinas que dan decenas. El costo depende de
  cuántas cintas tenga la universal y de la longitud de ⟨M⟩, no de lo que M calcule.

## Referencias

Copstein, R., y Melo, V. (2016). *Universal Turing machine* [Software e informe]. GitHub. Recuperado el 14 de
diciembre de 2026, de {u_rc}

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley.

lyhng. (2018). *universal-tm: Implementation of a universal Turing machine using JFLAP* [Software]. GitHub.
Recuperado el 14 de diciembre de 2026, de {u_ly}

Rodger, S. H., y Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones and
Bartlett.

Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
"""


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    texto = ANALISIS.format(u_kol=url("kolesnikov"), u_hai=url("haitrieu"), c_kol=commit("kolesnikov"),
                            c_hai=commit("haitrieu"), evid=EVID, ejemplo=codificar_afd(AFD, "ab"),
                            tabla_afd=tabla_afd())
    (DOCS / "01-analisis.md").write_text(texto, encoding="utf-8", newline="\n")
    print("escrito docs/practica9/01-analisis.md")

    resumen = [["Máquina", "Qué hace", "Símbolos de ⟨M⟩", "Cadenas", "M acepta", "M rechaza", "MTU = M directa"]]
    total = aceptadas = 0
    for nombre in SIMULADAS:
        m, caso = maquina(nombre), CASOS[nombre]
        resultados = [m.ejecutar(w).resultado for w in cadenas(nombre)]
        salidas = [f["salida1"] for f in tsv(JFLAP / "lyhng" / nombre / "resultado.tsv")]
        iguales = all({"A": "acepta", "R": "rechaza"}.get(s) == r for s, r in zip(salidas, resultados))
        total += len(resultados)
        aceptadas += resultados.count("acepta")
        resumen.append([f"[{nombre}](#{nombre.lower()}--{'-'.join(caso.descripcion.lower().split())})",
                        caso.descripcion, str(len(codificar_unaria(m).codigo)), str(len(resultados)),
                        str(resultados.count("acepta")), str(resultados.count("rechaza")),
                        "sí" if iguales else "NO"])
    for fila in resumen[1:]:
        fila[0] = fila[0].split("]")[0].lstrip("[")      # sin enlace: los títulos tienen símbolos
    error = (JFLAP / "rcopstein" / "error.txt").read_text(encoding="utf-8").strip().replace("\t", "    ")
    ciclo = tsv(JFLAP / "lyhng" / "ciclo" / "corridas.tsv")[0]
    texto = MTU.format(
        u_ly=url("lyhng"), u_rc=url("rcopstein"), c_ly=commit("lyhng"), c_rc=commit("rcopstein"), evid=EVID,
        error=error, tabla_rcopstein=tabla_rcopstein(), total=total, aceptadas=aceptadas,
        rechazadas=total - aceptadas, ejemplo_404=ejemplo_404(), resumen=tabla_md(resumen),
        secciones="\n".join(seccion_maquina(n) for n in SIMULADAS),
        pasos_si=len(tsv(JFLAP / "lyhng" / "L7-404" / "paso-si.tsv")) - 1,
        pasos_no=len(tsv(JFLAP / "lyhng" / "L7-401" / "paso-no.tsv")) - 1,
        ciclo=ciclo["cadena"], pasos_ciclo=ciclo["pasos"], tabla_propia=tabla_propia(),
        pasos_u=len(tsv(JFLAP / "propia" / "L7-404" / "paso-si.tsv")) - 1, tabla_costos=tabla_costos())
    (DOCS / "02-mtu-jflap.md").write_text(texto, encoding="utf-8", newline="\n")
    print("escrito docs/practica9/02-mtu-jflap.md:", total, "entradas,", aceptadas, "aceptadas")


if __name__ == "__main__":
    main()
