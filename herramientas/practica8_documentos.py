"""Práctica 8, Ejercicio 1: escribe docs/practica8/01-maquinas-de-turing-jflap.md.

El documento se arma con el catálogo (practica8_catalogo.py), los resultados que dejó JFLAP en
evidencias/practica8/jflap/ (practica8_jflap.py) y los recorridos que calcula el software
(src/turing.py), para que las tablas no se copien a mano.

    python herramientas/practica8_documentos.py
"""

import csv

from practica8_catalogo import FUNCION, GENERADOR, LENGUAJE, MAQUINAS, RAIZ
from turing import ACEPTA, Simulacion

DESTINO = RAIZ / "docs" / "practica8" / "01-maquinas-de-turing-jflap.md"
EVID = "../../evidencias/practica8/jflap"
JFLAP = RAIZ / "evidencias" / "practica8" / "jflap"
EN_ESPANOL = {"Accept": "acepta", "Reject": "rechaza", "Running": "inconcluso"}

ENUNCIADOS = {
    "393": "Diseñe una Máquina de Turing que detecte los números binarios con la misma cantidad de 0's que de 1's.",
    "394": "Diseñe una Máquina de Turing que detecte los números binarios con n 0's y n + 1 1's, para algún número "
           "natural n.",
    "395": "Diseñe una Máquina de Turing que detecte las palabras de la forma aⁿbⁿcⁿ para algún número natural n.",
    "396": "Diseñe una Máquina de Turing que tome como entrada la representación binaria de un número natural n y "
           "deje en la cinta n + 100. Recuerde que el número 100 en notación binaria es equivalente al 4 en "
           "notación decimal.",
    "397": "Diseñe una Máquina de Turing que a un número binario le sume 11 (equivalente a 3 en decimal).",
    "398": "Diseñe una Máquina de Turing que reciba una cadena binaria w y, al terminar el procedimiento, devuelva "
           "ww′, donde w′ es la palabra w escrita al revés.",
    "399": "Diseñe una Máquina de Turing que convierta un número en notación unaria a notación binaria.",
    "400": "Construya una Máquina de Turing que, dada una cadena w ∈ {a, b}*, calcule wᴿ, es decir, invierta la "
           "cadena. a) Describa la idea del funcionamiento. b) Escriba todos los elementos de la tupla y la función "
           "de transición. c) Muestre con un ejemplo pequeño el funcionamiento.",
    "401": "Diseñe una Máquina de Turing que calcule el residuo de la división de n por 3, para cualquier número "
           "natural n ≥ 1, escrito en el sistema de numeración unario (n se representa como una secuencia de n "
           "unos).",
    "402": "Diseñe una Máquina de Turing que genere cadenas con un número par positivo de a's sobre el alfabeto "
           "Σ = {a}, es decir, el lenguaje L = {a²ⁱ | i ≥ 1}.",
    "403": "Diseñe una Máquina de Turing que genere todas las cadenas de ceros y unos en orden lexicográfico. Las "
           "cadenas deben ordenarse por longitud, y las cadenas de la misma longitud deben ordenarse "
           "lexicográficamente (considerando 0 < 1).",
    "404": "Analice el comportamiento de la Máquina de Turing descrita por las siguientes quíntuplas: "
           "(q0, 0, q0, 0, R), (q0, 1, q1, 0, R), (q0, B, q2, B, R), (q1, 0, q1, 0, R), (q1, 1, q0, 1, R), "
           "(q1, B, q2, B, R). ¿Qué realiza esta máquina cuando recibe una cadena binaria como entrada?",
    "405": "Diseñe una Máquina de Turing que sume dos enteros representados en notación unaria.",
    "406": "Diseñe una Máquina de Turing que permita comprobar si una cadena está conformada por paréntesis "
           "balanceados. Por ejemplo, ()((())) es una cadena válida, pero (() o ())() no lo son. a) Escriba una "
           "breve explicación de cómo funciona. b) Escriba la tupla correspondiente.",
    "407": "Diseñe una Máquina de Turing Multicinta que permita multiplicar dos números naturales representados en "
           "notación unaria. Ilustre su funcionamiento con un ejemplo de entrada válida y otro de entrada mal "
           "formada, que la máquina debe rechazar.",
    "408": "Diseñe una Máquina de Turing Multicinta que acepte el lenguaje {aⁱbaⁱ | i ≥ 0}. Describa su "
           "funcionamiento y represente el diseño mediante un diagrama de estados. Ilustre su funcionamiento con "
           "un ejemplo de una cadena que sea aceptada y otra que sea rechazada.",
}

DETENCION = {
    "L7-393": "Sí. En cada vuelta (q0 → q1 o q2 → q3 → q0) se marcan dos símbolos más y las marcas nunca se quitan; "
              "entre dos marcas la cabeza solo recorre la cinta en un sentido. Con una entrada de longitud n hay a "
              "lo más n/2 vueltas. El lenguaje es **recursivo**.",
    "L7-394": "Sí. q0 y q1 recorren la entrada una vez y lo demás es la máquina del 393, que siempre se detiene. "
              "El lenguaje es **recursivo**.",
    "L7-395": "Sí. Cada vuelta marca una a, una b y una c, y hay a lo más n/3 vueltas; la comprobación final "
              "(q4, q5) recorre la cinta una vez. El lenguaje es **recursivo** (aunque no es independiente del "
              "contexto).",
    "L7-396": "Sí. Hace un recorrido a la derecha y otro a la izquierda; el acarreo termina a más tardar en el "
              "primer blanco.",
    "L7-397": "Sí, por la misma razón que la del 396: un recorrido de ida y otro de regreso.",
    "L7-398": "Sí. Cada vuelta marca un símbolo más de w y hay |w| vueltas; después solo quedan dos recorridos.",
    "L7-399": "Sí. Cada vuelta tacha un 1 de la entrada; el contador tiene a lo más ⌊log₂ n⌋ + 1 bits, así que "
              "cada suma termina.",
    "L7-400": "Sí. Cada vuelta tacha un símbolo de w y hay |w| vueltas.",
    "L7-401": "Sí. La cabeza solo avanza a la derecha hasta el primer blanco y da dos pasos más.",
    "L7-402": "**No se detiene con ninguna entrada**: no tiene estado de aceptación y después de cada cadena "
              "empieza a escribir la siguiente. No reconoce un lenguaje (F = ∅): es una máquina que *enumera* "
              "L = {a²ⁱ : i ≥ 1}, y un lenguaje que una máquina de Turing puede enumerar es recursivamente "
              "enumerable. (Este L en particular es además recursivo, incluso regular; lo que no se detiene es el "
              "enumerador, no un reconocedor de L.)",
    "L7-403": "**No se detiene con ninguna entrada**, por la misma razón que la del 402: enumera {0, 1}*, que tiene "
              "infinitas cadenas. El orden canónico (por longitud y, dentro de cada longitud, lexicográfico) "
              "garantiza que toda cadena aparece en la cinta después de un número finito de pasos.",
    "L7-404": "Sí. En cada paso la cabeza avanza a la derecha y se detiene al llegar al primer blanco: da "
              "exactamente |w| + 1 pasos. Con F = {q2} acepta todas las cadenas binarias: el lenguaje que reconoce "
              "es {0, 1}*, que es recursivo (y regular).",
    "L7-405": "Sí. Recorre la entrada una vez a la derecha y otra a la izquierda.",
    "L7-406": "Sí. Cada vuelta marca un «)» y un «(», y hay a lo más n/2 vueltas. El lenguaje es **recursivo**.",
    "L7-407": "Sí. Por cada 1 del segundo factor se recorre una vez la cinta 2, que es finita; la cabeza 1 nunca "
              "retrocede. Da a lo más (m + 1)(n + 1) + m + 2 pasos.",
    "L7-408": "Sí. En cada paso la cabeza 1 avanza a la derecha (salvo en el último) y la entrada es finita: da a "
              "lo más |w| + 1 pasos. El lenguaje es **recursivo**.",
}


def tsv(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def conjunto(elementos):
    return "{" + ", ".join(elementos) + "}" if elementos else "∅"


def celda(texto):
    return texto.replace("|", "\\|")


def tabla_md(filas, codigo=()):
    lineas = ["| " + " | ".join(filas[0]) + " |", "|" + "---|" * len(filas[0])]
    lineas += ["| " + " | ".join(f"`{c}`" if k in codigo and c not in ("—", "") else celda(c)
                                 for k, c in enumerate(f)) + " |" for f in filas[1:]]
    return "\n".join(lineas)


def cadena(texto):
    return "" if texto == "λ" else texto


def descripciones(caso, w, limite):
    """Las descripciones instantáneas de w y el resultado."""
    m = caso.maquina()
    if caso.cintas == 1:
        sim = Simulacion(m, w, limite)
        return sim.descripciones(), sim.resultado
    return [c.descripcion() for _, _, c in m.recorrer(w, limite)], m.ejecutar(w, limite).resultado


def cadena_de_ids(ids, maximo=40):
    if len(ids) <= maximo:
        return " ⊢ ".join(ids)
    return " ⊢ ".join(ids[:maximo - 6]) + f" ⊢ … ({len(ids) - maximo} más) … ⊢ " + " ⊢ ".join(ids[-6:])


def tupla(caso, m):
    s = ["| Componente | Valor |", "|---|---|",
         f"| Estados Q | {conjunto(m.estados)} |",
         f"| Alfabeto de entrada Σ | {conjunto(m.alfabeto)} |",
         f"| Alfabeto de cinta Γ | {conjunto(m.alfabeto_cinta)} |",
         f"| Estado inicial q0 | {m.inicial} |",
         f"| Blanco B | B (en JFLAP, □) |",
         f"| Estados de aceptación F | {conjunto([q for q in m.estados if q in m.aceptacion])} |"]
    if caso.cintas > 1:
        s.append(f"| Cintas | {caso.cintas} (la entrada va en la cinta 1) |")
    return s


def delta(caso, m):
    if caso.cintas == 1:
        return ["**Función de transición δ** (una fila por estado y una columna por símbolo de cinta; — indica que "
                "δ no está definida y la máquina se detiene):", "", tabla_md(m.tabla_delta())]
    filas = [["Estado", "Lee (" + ", ".join(f"cinta {k + 1}" for k in range(caso.cintas)) + ")", "Pasa a",
              "Escribe", "Mueve"]]
    for t in m.transiciones:
        filas.append([t.origen, ", ".join(t.lee), t.destino, ", ".join(t.escribe), ", ".join(t.mueve)])
    return [f"**Función de transición δ** (δ: Q × Γ^{caso.cintas} → Q × Γ^{caso.cintas} × {{L, R, S}}^{caso.cintas}; "
            "una fila por cada combinación definida, las demás detienen la máquina):", "", tabla_md(filas)]


def pruebas(caso, m):
    carpeta = JFLAP / caso.nombre
    corridas = {cadena(f["cadena"]): f for f in tsv(carpeta / "corridas.tsv")}
    if caso.tipo == GENERADOR:
        f = corridas[""]
        r = m.ejecutar("", caso.pasos)
        generadas = [g or "λ" for g in r.cinta.split("#")[:-1]]
        return ["**Cinta después de " + str(caso.pasos) + " pasos** (la máquina empieza con la cinta en blanco y no "
                "se detiene; en JFLAP se pulsó *Step* ese número de veces):", "",
                "| | Estado | Cinta |", "|---|---|---|",
                f"| JFLAP | {f['estado']} | `{f['cinta1'].replace('□', 'B')}` |",
                f"| Software (resultado: {r.resultado}) | {r.config.estado} | `{r.cinta}` |", "",
                f"Cadenas generadas hasta ese momento, en orden: {', '.join(f'`{g}`' for g in generadas)}.", ""]
    multiple = {cadena(f["cadena"]): f for f in tsv(carpeta / "resultado.tsv")}
    funcion = caso.tipo == FUNCION
    menu = "Multiple Run (Transducer)" if funcion else "Multiple Run"
    if funcion:
        filas = [["Entrada (cinta antes)", "¿Válida?", "JFLAP", "Software", "Pasos", "Cinta después"
                  + (f" (cinta {caso.salida + 1})" if caso.cintas > 1 else "")]]
    else:
        filas = [["Cadena", "¿Pertenece?", "JFLAP", "Software", "Pasos"]]
    for w in caso.cadenas:
        r = m.ejecutar(w)
        final = r.cintas[caso.salida] if caso.cintas > 1 else r.cinta
        jflap = EN_ESPANOL[corridas[w]["JFLAP"]]
        if caso.cintas == 1:
            jflap = multiple[w]["JFLAP"]
        fila = [w or "λ", "sí" if w in caso.dentro else "no", jflap, r.resultado, str(r.pasos)]
        if funcion:
            fila.append((final or "(en blanco)") if r.resultado == ACEPTA else "—")
        filas.append(fila)
    s = [f"**Cadenas probadas** (*Input > {menu}* en JFLAP y `ejecutar` en el software):", "",
         tabla_md(filas, codigo=(0, 5)), ""]
    if caso.cintas > 1:
        s += ["En esta máquina la columna JFLAP es el resultado de recorrer cada cadena con *Step* hasta que se "
              "detiene (`corridas.tsv`). La tabla de *Multiple Run* de JFLAP 7.1 no es confiable con varias cintas; "
              "véase la [nota sobre las máquinas multicinta](#nota-sobre-las-máquinas-multicinta-en-jflap-71).", ""]
    s += [f"![{menu} de {caso.nombre}]({EVID}/{caso.nombre}/multiple.png)", ""]
    return s


def recorridos(caso):
    if caso.tipo == GENERADOR:
        ids, _ = descripciones(caso, "", caso.pasos)
        return [f"**Descripciones instantáneas** de los primeros pasos (de {caso.pasos}):", "",
                "`" + " ⊢ ".join(ids[:26]) + " ⊢ …`", "",
                f"<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>: los primeros pasos y los "
                f"últimos de {caso.pasos})</summary>", "",
                f"![Step en {caso.nombre}]({EVID}/{caso.nombre}/paso-gen.png)", "",
                f"Configuración de cada paso, leída de la ventana: [`paso-gen.tsv`]({EVID}/{caso.nombre}/paso-gen.tsv)",
                "", "</details>", ""]
    s = []
    for clave, w, rotulo in (("si", caso.paso_si, "aceptada"), ("no", caso.paso_no, "rechazada")):
        if w is None:
            continue
        ids, resultado = descripciones(caso, w, 100000)
        cierre = ("La máquina se detiene en un estado de aceptación." if resultado == ACEPTA else
                  "En la última descripción δ no está definida: la máquina se detiene en un estado que no es de "
                  "aceptación.")
        s += [f"**Descripciones instantáneas de la cadena {rotulo} `{w or 'λ'}`** ({len(ids) - 1} pasos"
              + ("; una descripción por cinta, separadas por « ; »" if caso.cintas > 1 else "") + "):", "",
              "`" + cadena_de_ids(ids) + "`", "", cierre, "",
              f"<details><summary>Las mismas configuraciones en JFLAP (<i>Step</i>)</summary>", "",
              f"![Step de {w or 'λ'} en {caso.nombre}]({EVID}/{caso.nombre}/paso-{clave}.png)", "",
              f"Configuración de cada paso, leída de la ventana: "
              f"[`paso-{clave}.tsv`]({EVID}/{caso.nombre}/paso-{clave}.tsv)", "", "</details>", ""]
    if caso.paso_no is None:
        s += ["Esta máquina acepta todas las cadenas sobre Σ (calcula una función total), así que no hay cadena "
              "rechazada que recorrer.", ""]
    return s


def seccion(caso):
    m = caso.maquina()
    s = [f"## {caso.nombre} · Ejercicio {caso.ejercicio}", "", f"> {ENUNCIADOS[caso.ejercicio]}", "",
         f"**Qué hace:** {caso.descripcion}.", ""]
    s += [nota + "\n" for nota in caso.notas]
    s += [f"**Idea del procedimiento.** {caso.idea}", ""]
    s += tupla(caso, m) + [""]
    s += delta(caso, m) + [""]
    s += [f"Archivo: [`turing/practica8/{caso.nombre}.jff`](../../turing/practica8/{caso.nombre}.jff)", "",
          f"![{caso.nombre} en el editor de JFLAP]({EVID}/{caso.nombre}/diagrama.png)", ""]
    s += pruebas(caso, m)
    s += recorridos(caso)
    s += [f"**¿Se detiene con toda entrada?** {DETENCION[caso.nombre]}", ""]
    return "\n".join(s)


CABECERA = """# Práctica 8 · Ejercicio 1. Máquinas de Turing en JFLAP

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
"""

CIERRE = """
## Conclusiones

* Las dieciséis máquinas quedaron capturadas en JFLAP y probadas con {total} cadenas. En todas, el resultado, el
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
"""


def main():
    resumen, total = [], 0
    for caso in MAQUINAS:
        m = caso.maquina()
        filas = tsv(JFLAP / caso.nombre / "corridas.tsv")
        total += len(filas)
        limite = caso.pasos if caso.tipo == GENERADOR else 100000
        iguales = all(EN_ESPANOL[f["JFLAP"]] == m.ejecutar(cadena(f["cadena"]), limite).resultado for f in filas)
        ancla = f"{caso.nombre}--ejercicio-{caso.ejercicio}".lower()
        resumen.append(f"| [{caso.nombre}](#{ancla}) | {caso.ejercicio} | {celda(caso.descripcion)} | {caso.cintas} | "
                       f"{len(m.estados)} | {len(m.transiciones)} | {len(filas)} | "
                       f"{'sí' if caso.se_detiene else 'no (genera cadenas)'} | {'sí' if iguales else 'NO'} |")
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(CABECERA + "\n".join(resumen) + "\n\n" + "\n".join(seccion(c) for c in MAQUINAS)
                       + CIERRE.format(total=total), encoding="utf-8", newline="\n")
    print("escrito", DESTINO.relative_to(RAIZ))


if __name__ == "__main__":
    main()
