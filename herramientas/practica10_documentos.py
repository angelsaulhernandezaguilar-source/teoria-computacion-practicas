"""Práctica 10: escribe los documentos de docs/practica10/.

Las tuplas, las tablas de transición, las corridas y los modelos se calculan con el software
(practica10_catalogo.py, src/turing.py, src/problemas.py y src/compilador.py). Las capturas de
JFLAP 7.1 las genera herramientas/practica10_jflap.py en evidencias/practica10/jflap/; si falta
alguna, el documento lo señala.

    python herramientas/practica10_documentos.py
"""

from compilador import (ER_IDENTIFICADOR, ER_IDENTIFICADOR_PRACTICA, GRAMATICA_EXPRESIONES, analizador_lexico,
                        automata_identificador, compilar_frente, es_identificador)
from practica10_catalogo import PROBLEMAS, RAIZ
from problemas import (ACCIONES_JARRONES, NOMBRE_VIAJE, Mochila, automata_hobbits, automata_jarrones,
                       certificado_mochila, codificar_hobbits, codificar_jarrones, codificar_mochila,
                       criterio_jarrones, decidir_mochila, mejor_valor, mermaid, resolver_hobbits,
                       resolver_jarrones)
from turing import ACEPTA, INCONCLUSO, Simulacion

DOCS = RAIZ / "docs" / "practica10"
JFLAP = RAIZ / "evidencias" / "practica10" / "jflap"
EVID = "../../evidencias/practica10/jflap"
VOLVER = "[← Volver al índice](../../README.md)"


def tabla_md(filas, codigo=()):
    lineas = ["| " + " | ".join(filas[0]) + " |", "|" + "---|" * len(filas[0])]
    for f in filas[1:]:
        celdas = [f"`{c}`" if k in codigo and c not in ("—", "") else str(c).replace("|", "\\|")
                  for k, c in enumerate(f)]
        lineas.append("| " + " | ".join(celdas) + " |")
    return "\n".join(lineas)


def captura(ruta, pie):
    """La imagen de evidencias/practica10/jflap/<ruta>.png si ya se generó; si no, el aviso de que falta."""
    if (JFLAP / f"{ruta}.png").exists():
        return f"![{pie}]({EVID}/{ruta}.png)\n\n*{pie}.*"
    return f"> **Captura pendiente** (`evidencias/practica10/jflap/{ruta}.png`): {pie}."


def observacion(nombre, w):
    """Lo que hizo JFLAP con la variante, leído de paso-ciclo.tsv y corridas.tsv."""
    pasos, corridas_jflap = JFLAP / nombre / "paso-ciclo.tsv", JFLAP / nombre / "corridas.tsv"
    if not pasos.exists() or not corridas_jflap.exists():
        return (f"> **Observación pendiente** (`evidencias/practica10/jflap/{nombre}/corridas.tsv`): lo que "
                f"muestra JFLAP al simular esta cadena.")
    ultimo = pasos.read_text(encoding="utf-8").splitlines()[-1].split("\t")
    filas = [r.split("\t") for r in corridas_jflap.read_text(encoding="utf-8").splitlines()[1:]]
    assert ultimo[-1] == "activa" and all(f[1] == "Running" for f in filas), nombre
    lista = ", ".join(f"`{f[0]}`" for f in filas)
    return (f"Con *Input > Step*, JFLAP avanza una configuración cada vez que se pulsa *Step*. Después de "
            f"{ultimo[0]} pulsaciones con `{w}`, la configuración seguía activa en {ultimo[1]}: JFLAP no la marcó "
            f"como aceptada ni como detenida, y la cabeza estaba cada vez más lejos de la entrada "
            f"([`paso-ciclo.tsv`]({EVID}/{nombre}/paso-ciclo.tsv)). Con el simulador de JFLAP, las corridas de "
            f"{lista} se cortaron a los {filas[0][2]} pasos y las {len(filas)} seguían en ejecución, en "
            f"{filas[0][3]} ([`corridas.tsv`]({EVID}/{nombre}/corridas.tsv)). JFLAP no dice que la máquina no se "
            f"detiene: solo sigue produciendo configuraciones mientras se le pida.")


def cadena(w):
    return f"`{w}`" if w else "λ"


def mermaid_mt(m):
    ident = {q: f"s{k}" for k, q in enumerate(m.estados)}
    lineas = ["flowchart LR", "    inicio(( )) --> " + ident[m.inicial]]
    for q in m.estados:
        lineas.append(f'    {ident[q]}((("{q}")))' if q in m.aceptacion else f'    {ident[q]}(("{q}"))')
    grupos = {}
    for t in m.transiciones:
        grupos.setdefault((t.origen, t.destino), []).append(f"{t.lee} / {t.escribe}, {t.mueve}")
    for (q, p), etiquetas in grupos.items():
        lineas.append(f'    {ident[q]} -- "{"<br/>".join(etiquetas)}" --> {ident[p]}')
    return "```mermaid\n" + "\n".join(lineas) + "\n```"


def tupla(m):
    def conj(xs):
        return "{" + ", ".join(xs) + "}"
    return "\n".join([
        f"* Q = {conj(m.estados)}",
        f"* Σ = {conj(m.alfabeto)}",
        f"* Γ = {conj(m.alfabeto_cinta)}",
        f"* q0 = {m.inicial}",
        f"* B = {m.blanco} (el blanco: está en Γ y no en Σ)",
        f"* F = {conj(sorted(m.aceptacion))}",
        f"* δ: la tabla siguiente ({len(m.transiciones)} transiciones). Una celda (p, Y, D) significa "
        f"δ(q, X) = (p, Y, D): pasar al estado p, escribir Y y mover la cabeza a la izquierda (L) o a la derecha "
        f"(R). Una celda «—» significa que δ no está definida: la máquina se detiene.",
    ])


def tabla_delta(m):
    filas = m.tabla_delta()
    filas[0] = ["δ"] + [f"`{x}`" for x in filas[0][1:]]
    return tabla_md([[c.replace("*", "\\*") for c in f] for f in filas])


def traza(m, w, limite=10000):
    s = Simulacion(m, w, limite)
    return " ⊢ ".join(f"`{d}`" for d in s.descripciones())


def corridas(p, m, cadenas, limite=1000):
    filas = [["Cadena", "¿Pertenece a L?", "Resultado", "Pasos", "Estado final", "Cinta final"]]
    for w in cadenas:
        r = m.ejecutar(w, limite)
        resultado = f"no se detiene (se cortó a los {limite} pasos)" if r.resultado == INCONCLUSO else r.resultado
        filas.append([cadena(w), "sí" if p.pertenece(w) else "no", resultado, str(r.pasos), r.config.estado,
                      f"`{r.cinta}`" if r.cinta else "(en blanco)"])
    return tabla_md(filas)


# ----------------------------------------------------------------------
# Textos propios de cada problema del Ejercicio 1
# ----------------------------------------------------------------------

ESTADOS = {
    "anbncn": [
        ["q0", "Inicio de cada vuelta. La cabeza está sobre el primer símbolo sin marcar de la zona de las a.",
         "Con `a` la marca (X) y sale a buscar una b; con `Y` ya no quedan a y pasa a la comprobación final; con "
         "`B` la entrada es λ y acepta."],
        ["q1", "Busca hacia la derecha la primera b sin marcar.", "Salta las `a` y las `Y`; marca la `b` con Y."],
        ["q2", "Busca hacia la derecha la primera c sin marcar.", "Salta las `b` y las `Z`; marca la `c` con Z y "
         "da la vuelta."],
        ["q3", "Regresa hacia la izquierda hasta la última X.", "Al leer `X` avanza una celda y vuelve a q0."],
        ["q4", "Comprobación final: recorre las Y.", "Solo admite `Y` y, al terminar, una `Z`."],
        ["q5", "Comprobación final: recorre las Z.", "Solo admite `Z`; con `B` acepta."],
        ["qf", "Aceptación.", "No tiene transiciones: la máquina se detiene."],
    ],
    "parentesis": [
        ["q0", "Busca hacia la derecha el primer «)» sin marcar.", "Salta los `(` y las `X`; marca el `)` con X y "
         "sale a buscar su pareja. Con `B` ya no hay «)» y pasa a la comprobación final."],
        ["q1", "Busca hacia la izquierda el «(» sin marcar más cercano, que es la pareja del «)» recién marcado.",
         "Salta las `X`; marca el `(` con X y vuelve a q0."],
        ["q2", "Comprobación final: recorre la cinta hacia la izquierda.", "Solo admite `X`; con `B` acepta."],
        ["qf", "Aceptación.", "No tiene transiciones: la máquina se detiene."],
    ],
}

RECHAZO = {
    "anbncn": (
        "No hay estado de rechazo: la máquina **rechaza cuando se detiene en un estado que no es qf**, es decir, "
        "cuando δ no está definida para el estado y el símbolo actuales. Cada celda «—» de la tabla es un motivo "
        "de rechazo concreto:\n\n"
        "* δ(q0, b), δ(q0, c): la cadena empieza con b o c, o después de las a marcadas viene algo que no es a.\n"
        "* δ(q1, B), δ(q1, c): se marcó una a y no hay una b que le corresponda (faltan b).\n"
        "* δ(q2, B), δ(q2, a): se marcaron una a y una b y no hay una c que les corresponda (faltan c, o hay una a "
        "después de las b).\n"
        "* δ(q4, b) y δ(q5, a), δ(q5, b), δ(q5, c): ya no quedan a, pero sobran b o c, o el orden no es "
        "a…b…c…"),
    "parentesis": (
        "No hay estado de rechazo: la máquina **rechaza cuando se detiene en un estado que no es qf**. Hay dos "
        "motivos, uno por cada celda «—» alcanzable:\n\n"
        "* δ(q1, B): q1 llegó al blanco de la izquierda sin encontrar un «(» libre. El «)» recién marcado no "
        "tiene pareja (se cierra un paréntesis que no se abrió).\n"
        "* δ(q2, `(`): en la comprobación final queda un «(» sin marcar (se abrió un paréntesis que no se cerró).\n\n"
        "Las otras celdas vacías (δ(q1, `)`) y δ(q2, `)`)) no se alcanzan nunca: a la izquierda de la cabeza de q1 "
        "y de q2 ya no quedan «)» sin marcar."),
}

DETENCION = {
    "anbncn": """Sea n = |w|. Se define la **medida** μ = número de letras a, b y c que quedan sin marcar en la cinta.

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
contenido de w, solo de su longitud: es una función de n, como pide el argumento.""",
    "parentesis": """Sea n = |w|. Se define la **medida** μ = número de paréntesis («(» y «)») que quedan sin marcar en la cinta.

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
la longitud de la entrada.""",
}

CORRECTO = {
    "anbncn": (
        "Falta ver que, al detenerse, responde bien. Después de k vueltas, la cinta tiene la forma "
        "XᵏaⁱYᵏbʲZᵏ⋯: en cada vuelta se marcan la primera a, la primera b y la primera c libres, en ese orden. "
        "La máquina solo llega a q4 cuando no quedan a, y q4 y q5 solo dejan pasar una cinta de la forma "
        "XᵏYᵏZᵏ con k ≥ 1; eso ocurre exactamente cuando w = aᵏbᵏcᵏ. El caso k = 0 lo acepta δ(q0, B). Cualquier "
        "otra cadena se queda sin transición antes de llegar a qf."),
    "parentesis": (
        "Falta ver que, al detenerse, responde bien. q0 siempre marca el «)» libre más a la izquierda, y q1 lo "
        "empareja con el «(» libre más cercano a su izquierda, que es la pareja que le corresponde en una cadena "
        "balanceada. Si algún «)» no encuentra pareja, hay un prefijo con más «)» que «(» y la máquina rechaza "
        "en q1. Si todos los «)» encuentran pareja, w es balanceada exactamente cuando no sobra ningún «(», que "
        "es lo que comprueba q2."),
}

VARIANTE = {
    "anbncn": (
        "δ(q1, B) = (q1, B, R)",
        "En el decididor, q1 se detiene (y rechaza) si llega al blanco sin encontrar una b. La variante «sigue "
        "buscando»: al leer un blanco avanza a la derecha y se queda en q1. Es un descuido verosímil: quien diseña "
        "q1 piensa «avanza hasta encontrar la b» y olvida que la b puede no existir.",
        "Una vez que q1 lee el primer blanco a la derecha de la entrada, todo lo que hay a la derecha de la "
        "cabeza es blanco. La única transición aplicable es δ(q1, B) = (q1, B, R), que deja a la máquina otra vez "
        "en q1 leyendo un blanco. Por inducción, en todos los pasos siguientes la máquina está en q1 leyendo B: "
        "nunca se detiene. Esto pasa con toda cadena en la que alguna a marcada se queda sin b: `a`, `aa`, "
        "`aaa`, `aabc`…"),
    "parentesis": (
        "δ(q1, B) = (q1, B, L)",
        "En el decididor, q1 se detiene (y rechaza) si llega al blanco de la izquierda sin encontrar un «(» "
        "libre. La variante sigue buscando hacia la izquierda sin fin.",
        "Cuando q1 lee el blanco que está a la izquierda de la entrada, todo lo que hay a la izquierda de la "
        "cabeza es blanco. La única transición aplicable es δ(q1, B) = (q1, B, L), que deja a la máquina en q1 "
        "leyendo otro blanco. Por inducción, la máquina nunca se detiene. Esto pasa con toda cadena en la que "
        "algún «)» no tiene pareja: `)`, `())`, `)(`, `())()`…"),
}


def seccion_problema(k, p):
    d, v = p.decididor(), p.variante()
    extra, porque, invariante = VARIANTE[p.clave]
    si, no, ciclo = p.paso_si, p.paso_no, p.ciclo[0]
    r_si, r_no = d.ejecutar(si), d.ejecutar(no)
    todas = p.aceptadas + p.rechazadas
    peor = max(d.ejecutar(w).pasos for w in todas)
    lineas = [
        f"## 1.{k}. Problema {k}: {p.lenguaje}", "",
        f"**Problema de decisión.** {p.pregunta} El lenguaje asociado es {p.lenguaje}. Sale del ejercicio "
        f"{p.origen[3:]} de la Lista 7; la máquina es la que se construyó en la Práctica 8 "
        f"([`turing/practica8/{p.origen}.jff`](../../turing/practica8/{p.origen}.jff)), ejecutada ahora en JFLAP 7.1.",
        "",
        f"### 1.{k}.1. La máquina", "",
        "M = (Q, Σ, Γ, δ, q0, B, F), con:", "", tupla(d), "", tabla_delta(d), "",
        "(→ señala el estado inicial y \\* los de aceptación.) La misma definición está, como texto, en "
        f"[`turing/practica10/{d.nombre}.txt`](../../turing/practica10/{d.nombre}.txt), y en el formato de JFLAP "
        f"en [`{d.nombre}.jff`](../../turing/practica10/{d.nombre}.jff).", "",
        "Diagrama de estados (cada flecha: símbolo leído / símbolo escrito, movimiento):", "", mermaid_mt(d), "",
        captura(f"{d.nombre}/diagrama", f"La máquina en el editor de JFLAP 7.1 ({p.lenguaje})"),
        "",
        f"### 1.{k}.2. Estados, transiciones, aceptación y rechazo", "",
        tabla_md([["Estado", "Qué significa estar en él", "Qué hace"]] + ESTADOS[p.clave]), "",
        "**Aceptación.** La máquina acepta cuando entra en qf. De qf no sale ninguna transición, así que al "
        "aceptar se detiene.", "",
        "**Rechazo.** " + RECHAZO[p.clave], "",
        f"### 1.{k}.3. Simulaciones", "",
        f"Se simularon {len(p.aceptadas)} cadenas que la máquina acepta y {len(p.rechazadas)} que rechaza. "
        f"Casos límite: {p.limites}", "",
        corridas(p, d, todas), "",
        f"Con las {len(todas)} cadenas la máquina se detuvo; la corrida más larga fue de {peor} pasos.", "",
        captura(f"{d.nombre}/multiple", f"JFLAP, Input > Multiple Run: las {len(todas)} cadenas, con Accept o Reject"),
        "",
        f"Lo que respondió JFLAP con cada cadena (resultado, pasos, estado y cinta finales) está en "
        f"[`corridas.tsv`]({EVID}/{d.nombre}/corridas.tsv) y coincide con la tabla.", "",
        f"**Corrida aceptada: {cadena(si)}** ({r_si.pasos} pasos; termina en {r_si.config.estado}). "
        "Descripciones instantáneas (el estado se escribe antes del símbolo que lee la cabeza):", "",
        traza(d, si), "",
        captura(f"{d.nombre}/paso-si", f"JFLAP, Input > Step: la corrida de {si} termina en qf y es aceptada"), "",
        f"**Corrida rechazada: {cadena(no)}** ({r_no.pasos} pasos; se detiene en {r_no.config.estado} leyendo "
        f"`{r_no.config.simbolo}`, donde δ no está definida).", "",
        traza(d, no), "",
        captura(f"{d.nombre}/paso-no",
                f"JFLAP, Input > Step: la corrida de {no} se detiene en {r_no.config.estado} y es rechazada"), "",
        f"### 1.{k}.4. Por qué la máquina se detiene con toda entrada", "",
        f"Las {len(todas)} simulaciones solo muestran {len(todas)} casos; Σ* es infinito. La detención se "
        "justifica con un argumento que vale para cualquier w.", "", DETENCION[p.clave], "",
        "**Comprobación (no sustituye al argumento).** `tests/test_practica10.py` ejecuta la máquina con todas las "
        f"cadenas de Σ* de longitud ≤ {LONGITUD[p.clave]} ({total_cadenas(d, LONGITUD[p.clave])} cadenas): con "
        "todas se detiene dentro de la cota, y responde lo que dice la definición del lenguaje. Otra prueba "
        "comprueba el punto 2: μ es menor cada vez que la máquina vuelve a q0.", "",
        tabla_cota(p, d), "",
        f"### 1.{k}.5. Por qué el problema es decidible", "",
        CORRECTO[p.clave], "",
        f"Entonces M acepta exactamente las cadenas de {p.lenguaje.split(' = ')[0]} y **se detiene con toda "
        "entrada**: acepta las que pertenecen y rechaza las que no. Una máquina así es un *decididor* y el "
        "lenguaje que reconoce es *decidible* (Sipser, 2013, definición 3.6); Hopcroft, Motwani y Ullman (2007, "
        "§9.2.1) lo llaman *recursivo*. El problema de decisión es decidible porque existe este algoritmo, que "
        "siempre termina con la respuesta correcta.", "",
        f"### 1.{k}.6. Una variante que reconoce el mismo lenguaje pero no lo decide", "",
        f"La variante es la misma máquina con **una transición más**: **{extra}**. {porque}", "",
        f"Definición completa: [`turing/practica10/{v.nombre}.txt`](../../turing/practica10/{v.nombre}.txt) "
        f"(y `.jff`). Q, Σ, Γ, q0, B y F no cambian; en la tabla solo cambia la celda de q1 y B:", "",
        tabla_delta(v), "",
        "**Reconoce el mismo lenguaje.** La transición nueva solo se usa en una configuración en la que el "
        "decididor ya se había detenido para rechazar. Hasta ese momento las dos máquinas hacen exactamente lo "
        "mismo; así, toda cadena que el decididor acepta la acepta también la variante, con los mismos pasos. Y "
        "la transición nueva no lleva a la aceptación: se queda en q1 para siempre.", "",
        "**No se detiene.** " + invariante, "",
        corridas(p, v, p.ciclo + [p.paso_si, p.paso_no]), "",
        f"Primeros pasos con {cadena(ciclo)}:", "",
        traza(v, ciclo, 6) + " ⊢ …", "",
        f"En el software, la corrida se cortó a los 100, a los 1 000 y a los 10 000 pasos, y en los tres casos la "
        "máquina seguía en q1 con la cabeza cada vez más lejos. Ningún número de pasos simulados permite "
        "distinguir, mirando solo la simulación, entre «no se detiene» y «todavía no se ha detenido»: por eso hace "
        "falta el argumento de arriba.", "",
        captura(f"{v.nombre}/paso-ciclo",
                f"JFLAP, Input > Step: los primeros pasos de la variante con la cadena {ciclo}, que no pertenece "
                f"al lenguaje"), "",
        "**Lo que muestra la herramienta.**", "", observacion(v.nombre, ciclo), "",
    ]
    return "\n".join(lineas)


LONGITUD = {"anbncn": 7, "parentesis": 10}


def palabras(alfabeto, n):
    from itertools import product
    for k in range(n + 1):
        for letras in product(alfabeto, repeat=k):
            yield "".join(letras)


def total_cadenas(m, n):
    return f"{sum(len(m.alfabeto) ** k for k in range(n + 1)):,}".replace(",", " ")


def tabla_cota(p, m):
    filas = [["Longitud n", "Cadenas", "Máximo de pasos observado", "Cota del argumento"]]
    peor = {}
    for w in palabras(m.alfabeto, LONGITUD[p.clave]):
        peor[len(w)] = max(peor.get(len(w), 0), m.ejecutar(w).pasos)
    for n in sorted(peor):
        filas.append([str(n), str(len(m.alfabeto) ** n), str(peor[n]), str(p.cota(n))])
    return tabla_md(filas)


def ejercicio1():
    partes = [
        "# Práctica 10 · Ejercicio 1. Detención de máquinas de Turing en problemas decidibles", "", VOLVER, "",
        "Se eligieron dos problemas decidibles definidos por una propiedad matemática, tomados de la Lista 7: "
        "el ejercicio 395 (aⁿbⁿcⁿ, una igualdad entre tres cantidades) y el ejercicio 406 (paréntesis "
        "balanceados, una propiedad de todos los prefijos de la cadena). Ninguno de los dos lenguajes es regular, "
        "y el primero tampoco es independiente del contexto, así que hace falta una máquina de Turing para "
        "decidirlo.", "",
        "## Convenciones", "",
        "* **Notación.** M = (Q, Σ, Γ, δ, q0, B, F), como en Hopcroft, Motwani y Ullman (2007, §8.2.2). El blanco "
        "B pertenece a Γ y no a Σ. La cabeza comienza sobre el primer símbolo de la entrada y la cinta es "
        "infinita en los dos sentidos.",
        "* **Detención.** La máquina se detiene cuando δ no está definida para el estado y el símbolo actuales. "
        "**Acepta** si se detiene en un estado de F y **rechaza** si se detiene en otro estado. De los estados de "
        "F no sale ninguna transición. Sipser (2013, §3.1) usa dos estados de parada, q_acepta y q_rechaza; las "
        "dos convenciones son equivalentes: basta dirigir cada transición no definida a un estado q_rechaza.",
        "* **Tres resultados posibles.** Con una entrada, una máquina de Turing puede *aceptar*, *rechazar* o *no "
        "detenerse*. Reconocer un lenguaje solo exige aceptar sus cadenas; decidirlo exige, además, detenerse con "
        "todas las demás.",
        "* **Herramientas.** Las máquinas se ejecutaron en JFLAP 7.1 (*Input > Multiple Run* para todas las "
        "cadenas e *Input > Step* para las corridas paso a paso). En JFLAP el blanco se dibuja □; en este "
        "documento se escribe B. Las tablas de pasos y las descripciones instantáneas de este documento las "
        "calcula el simulador del repositorio (`src/turing.py`, Práctica 8) con la misma definición; así "
        "cualquier persona puede reconstruir y volver a ejecutar las máquinas sin JFLAP. Las capturas y lo que "
        "respondió JFLAP están en [`evidencias/practica10/jflap/`](../../evidencias/practica10/jflap/).",
        "",
    ]
    for k, p in enumerate(PROBLEMAS, 1):
        partes.append(seccion_problema(k, p))
    partes += [
        "## 1.3. Reconocer y decidir", "",
        "| | Con w ∈ L | Con w ∉ L |", "|---|---|---|",
        "| M **reconoce** L | se detiene y acepta | rechaza **o no se detiene** |",
        "| M **decide** L | se detiene y acepta | se detiene y rechaza |", "",
        "* El lenguaje de una máquina es el conjunto de cadenas que **acepta**. Las cuatro máquinas de este "
        "ejercicio tienen, por parejas, el mismo lenguaje: el decididor y su variante aceptan exactamente las "
        "mismas cadenas.",
        "* La diferencia está en las cadenas que **no** pertenecen. El decididor siempre contesta «no». La "
        "variante a veces contesta «no» y a veces no contesta: quien la usa no puede saber, después de esperar "
        "cualquier cantidad de pasos, si la respuesta va a ser «sí» o si nunca va a llegar.",
        "* Un lenguaje es **reconocible** (recursivamente enumerable) si alguna máquina lo reconoce, y "
        "**decidible** (recursivo) si alguna máquina lo decide. Todo lenguaje decidible es reconocible. L₁ y L₂ "
        "son decidibles **aunque** existan máquinas que los reconocen sin decidirlos: basta con que exista *un* "
        "decididor. La variante muestra que «no detenerse» puede ser un defecto de la máquina y no del problema.",
        "* Lo contrario no siempre tiene arreglo. El lenguaje A_MT = {⟨M, w⟩ : M acepta w} es reconocible (lo "
        "reconoce la máquina universal de la Práctica 9) pero no es decidible (Sipser, 2013, teorema 4.11): "
        "ninguna máquina que lo reconozca puede detenerse con todas las entradas. Ahí «no detenerse» es "
        "inevitable.",
        "* Una simulación, en JFLAP o en cualquier otra herramienta, puede **confirmar** una aceptación o un "
        "rechazo (basta ver que la máquina se detiene), pero **no puede confirmar** que una máquina no se "
        "detiene: solo muestra que no se ha detenido todavía. La detención con toda entrada se demuestra con un "
        "argumento, como la medida μ de las secciones 1.1.4 y 1.2.4; la no detención, con un invariante, como el "
        "de las secciones 1.1.6 y 1.2.6.", "",
        "## Referencias", "",
        "Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and "
        "computation* (3.ª ed.). Pearson Addison-Wesley.", "",
        "Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.", "",
        "La lista completa está en la [bibliografía](../bibliografia.md).", "",
    ]
    return "\n".join(partes)


# ----------------------------------------------------------------------
# Ejercicio 2
# ----------------------------------------------------------------------

EJEMPLO_MOCHILA = Mochila(((12, 4), (2, 2), (1, 1), (1, 2), (4, 10)), 15, 15)


def bloque(texto, lenguaje="text"):
    return f"```{lenguaje}\n{texto}\n```"


def ejercicio2():
    m = EJEMPLO_MOCHILA
    cert = certificado_mochila(m)
    filas_m = [["Capacidad W", "Cota K", "Cadena ⟨I⟩", "Mayor valor posible", "¿⟨I⟩ ∈ L_MOCHILA?"]]
    for w_, k_ in [(15, 15), (15, 16), (3, 5), (3, 6), (0, 0), (0, 1), (20, 19), (20, 20)]:
        inst = Mochila(m.objetos, w_, k_)
        filas_m.append([str(w_), str(k_), f"`{codificar_mochila(inst)}`", str(mejor_valor(inst)),
                        "sí" if decidir_mochila(codificar_mochila(inst)) else "no"])

    acciones_j, estados_j = resolver_jarrones(4, 3, 2)
    aut_j = automata_jarrones(4, 3, 2)
    pasos_j = [["Paso", "Acción", "Símbolo", "Jarrón A (4 L)", "Jarrón B (3 L)"], ["0", "—", "—", "0", "0"]]
    for i, (a, e) in enumerate(zip(acciones_j, estados_j[1:]), 1):
        pasos_j.append([str(i), ACCIONES_JARRONES[a], f"`{a}`", str(e[0]), str(e[1])])
    filas_j = [["a", "b", "c", "Cadena", "mcd(a, b)", "Criterio", "Búsqueda en la gráfica"]]
    for a, b, c in [(4, 3, 2), (5, 3, 4), (6, 4, 2), (6, 4, 3), (6, 4, 5), (9, 6, 3), (4, 3, 5), (2, 2, 1)]:
        r = resolver_jarrones(a, b, c)
        from math import gcd
        filas_j.append([str(a), str(b), str(c), f"`{codificar_jarrones(a, b, c)}`", str(gcd(a, b)),
                        "sí" if criterio_jarrones(a, b, c) else "no",
                        f"sí, en {len(r[0])} acciones (`{''.join(r[0])}`)" if r else "no hay camino"])
    tabla_aut_j = aut_j.tabla()
    tabla_aut_j = [[c.replace("*", "\\*") for c in f] for f in tabla_aut_j]
    tabla_aut_j[0] = ["Estado (A,B)"] + [f"`{x}`" for x in tabla_aut_j[0][1:]]

    acciones_h, estados_h = resolver_hobbits(3, 2)
    aut_h = automata_hobbits(3)
    pasos_h = [["Viaje", "Símbolo", "Quién cruza", "Sentido", "Orilla izquierda (H, O)", "Orilla derecha (H, O)",
                "Estado"], ["0", "—", "—", "—", "3, 3", "0, 0", "`33I`"]]
    for i, (a, e) in enumerate(zip(acciones_h, estados_h[1:]), 1):
        pasos_h.append([str(i), f"`{a}`", NOMBRE_VIAJE[a], "→" if e[2] == "D" else "←", f"{e[0]}, {e[1]}",
                        f"{3 - e[0]}, {3 - e[1]}", f"`{e[0]}{e[1]}{e[2]}`"])
    filas_h = [["n (hobbits = ogros)", "Capacidad k", "Cadena", "¿Tiene solución?", "Viajes mínimos"]]
    for n, k in [(1, 2), (2, 2), (3, 2), (4, 2), (4, 3), (5, 3), (6, 3), (6, 4), (3, 1)]:
        r = resolver_hobbits(n, k)
        filas_h.append([str(n), str(k), f"`{codificar_hobbits(n, k)}`", "sí" if r else "no",
                        str(len(r[0])) if r else "—"])

    partes = [
        "# Práctica 10 · Ejercicio 2. Modelado de problemas computacionales", "", VOLVER, "",
        "Se modelan tres problemas de la lista: **la mochila**, **los jarrones** y **los hobbits y los ogros**. "
        "Los tres se plantean primero como lenguajes y después se modelan con conceptos del curso: máquinas de "
        "Turing (deterministas y no deterministas), gráficas, autómatas finitos y el anillo de los enteros. Se "
        "eligieron porque dan tres respuestas distintas a la pregunta «¿decidible es lo mismo que eficiente?».", "",
        "Todo lo que aparece en las tablas lo calcula [`src/problemas.py`](../../src/problemas.py) y lo comprueba "
        "`tests/test_practica10.py`.", "",
        "| Problema | Lenguaje | Modelo | ¿Decidible? | ¿Eficiente? |", "|---|---|---|---|---|",
        "| Mochila | L_MOCHILA: instancias con un subconjunto de peso ≤ W y valor ≥ K | Máquina de Turing no "
        "determinista (adivinar y verificar) y máquina determinista (programación dinámica) | Sí | No se conoce "
        "algoritmo polinomial: es NP-completo |",
        "| Jarrones | L_JARRONES: ternas (a, b, c) en las que se puede medir c | Gráfica de estados, autómata "
        "finito y el ideal aℤ + bℤ del anillo ℤ | Sí | Sí: basta el algoritmo de Euclides |",
        "| Hobbits y ogros | L_SOL: secuencias de viajes que resuelven el problema; L_HOBBITS: instancias con "
        "solución | Gráfica de estados y autómata finito | Sí | Sí: el número de estados es polinomial |", "",

        "## 2.1. El problema de la mochila", "",
        "### Como problema de decisión", "",
        "Hay n objetos; el objeto i pesa pᵢ y vale vᵢ. La versión de optimización pregunta por el mayor valor que "
        "cabe en una mochila de capacidad W. Un lenguaje necesita una pregunta de sí o no, así que se usa la "
        "**versión de decisión con cota**:", "",
        "> Dados (p₁, v₁), …, (pₙ, vₙ), una capacidad W y una cota K, ¿existe un conjunto S ⊆ {1, …, n} con "
        "Σ_{i∈S} pᵢ ≤ W y Σ_{i∈S} vᵢ ≥ K?", "",
        "* **Instancia:** la lista de objetos y los números W y K (enteros no negativos).",
        "* **Codificación:** ⟨I⟩ = `p1,v1;p2,v2;…;pn,vn#W#K` sobre el alfabeto Σ = {0, 1, `,`, `;`, `#`}, con "
        "cada número en binario sin ceros a la izquierda.",
        "* **Lenguaje:** L_MOCHILA = {⟨I⟩ : I tiene un subconjunto de peso ≤ W y valor ≥ K}. Las cadenas mal "
        "formadas no pertenecen.", "",
        "Las dos versiones se resuelven una con la otra: el valor óptimo es el mayor K con ⟨I⟩ ∈ L_MOCHILA, y se "
        "encuentra con una búsqueda binaria sobre K (un número polinomial de preguntas).", "",
        "**Ejemplo.** Cinco objetos (peso, valor): " + ", ".join(f"({p}, {v})" for p, v in m.objetos)
        + f"; W = {m.capacidad}, K = {m.cota}.", "",
        bloque(codificar_mochila(m)), "",
        f"Pertenece al lenguaje: los objetos {', '.join(str(i + 1) for i in cert)} pesan "
        f"{sum(m.objetos[i][0] for i in cert)} ≤ {m.capacidad} y valen {sum(m.objetos[i][1] for i in cert)} ≥ "
        f"{m.cota}. Con los mismos objetos:", "", tabla_md(filas_m), "",
        "### Modelo: máquinas de Turing", "",
        "El concepto que representa este problema es la **máquina de Turing**, en dos versiones. Un autómata "
        "finito o de pila no basta: hay que comparar sumas de números de tamaño arbitrario, y eso requiere una "
        "memoria que no esté acotada ni restringida a una pila.", "",
        "**a) Máquina no determinista (adivinar y verificar).** Una máquina de dos cintas:", "",
        bloque("""N = «Con la entrada ⟨I⟩:
  1. Si ⟨I⟩ está mal formada, RECHAZAR.
  2. Recorrer los objetos; ante cada uno, elegir de forma no determinista si entra en S.
     Si entra, sumar su peso en la cinta 2 (acumulador P) y su valor (acumulador V).
  3. Si P ≤ W y V ≥ K, ACEPTAR; si no, RECHAZAR.»"""), "",
        "Cada rama hace una pasada por la entrada y sumas en binario: tiempo polinomial. N acepta ⟨I⟩ si y solo "
        "si **alguna** rama acepta, es decir, si existe S. Por eso L_MOCHILA ∈ **NP**. Dicho de otro modo, S es "
        "un *certificado* que se verifica en tiempo polinomial; `verificar_mochila` es ese verificador.", "",
        "**b) Máquina determinista (decididor).**", "",
        bloque("""D = «Con la entrada ⟨I⟩:
  1. Si ⟨I⟩ está mal formada, RECHAZAR.
  2. mejor[0..W] ← 0                      # mejor[c] = mayor valor con peso ≤ c
  3. Para cada objeto (p, v):
        para c ← W, W−1, …, p:
            mejor[c] ← máx(mejor[c], mejor[c − p] + v)
  4. Si mejor[W] ≥ K, ACEPTAR; si no, RECHAZAR.»"""), "",
        "Es `decidir_mochila`. El modelo de máquina de Turing es adecuado porque la pregunta de fondo —cuántos "
        "pasos necesita la mejor máquina posible— es justamente la que define las clases P y NP.", "",
        "### Decidible, pero no se sabe si eficiente", "",
        "**Es decidible.** D siempre se detiene: el paso 3 son dos ciclos anidados con n y a lo más W + 1 "
        "repeticiones. También se detiene la búsqueda exhaustiva (`decidir_mochila_exhaustivo`), que prueba los "
        "2ⁿ subconjuntos: un número finito de casos, cada uno con una verificación finita. Las pruebas comparan "
        "los dos decididores en 20 736 instancias y coinciden en todas.", "",
        "**No se conoce un algoritmo eficiente.** La búsqueda exhaustiva tarda Θ(2ⁿ). La programación dinámica "
        "tarda O(n · W), que parece polinomial pero no lo es respecto a la longitud de la entrada: W se escribe "
        "con log₂ W bits, así que W es exponencial en el tamaño de su representación (el algoritmo es "
        "*pseudopolinomial*). El problema es **NP-completo** (Garey y Johnson, 1979, problema MP9): SUBSET-SUM, "
        "que Sipser (2013, teorema 7.56) demuestra NP-completo, es el caso particular en el que pᵢ = vᵢ y "
        "W = K = t. Si existiera un algoritmo polinomial para la mochila, existiría para todo NP y P = NP. "
        "Decidible quiere decir que hay un algoritmo que siempre termina; eficiente, que termina en tiempo "
        "polinomial. La mochila es lo primero y no se sabe si es lo segundo.", "",

        "## 2.2. El problema de los jarrones", "",
        "### Como problema de decisión", "",
        "Hay dos jarrones sin marcas, de a y b litros, y agua sin límite. Se puede llenar un jarrón, vaciarlo o "
        "verter uno en el otro hasta que el primero se vacíe o el segundo se llene. ¿Se pueden dejar exactamente "
        "c litros en alguno de los dos?", "",
        "* **Instancia:** tres enteros a ≥ 1, b ≥ 1, c ≥ 0.",
        "* **Codificación:** ⟨a, b, c⟩ = 1ᵃ#1ᵇ#1ᶜ sobre Σ = {1, #}. La instancia clásica (4, 3, 2) es "
        f"`{codificar_jarrones(4, 3, 2)}`.",
        "* **Lenguaje:** L_JARRONES = {1ᵃ#1ᵇ#1ᶜ : desde los jarrones vacíos se llega a un estado con c litros en "
        "alguno}.", "",
        "### Modelo 1: una gráfica dirigida", "",
        "Un **estado** es un par (x, y): los litros de cada jarrón, con 0 ≤ x ≤ a y 0 ≤ y ≤ b. Los vértices son "
        "los estados y hay una arista (x, y) → (x′, y′) por cada acción que lleva de uno a otro. Resolver el "
        "problema es **encontrar un camino** del vértice (0, 0) a un vértice que contenga c. La gráfica representa "
        "bien el problema porque en él no importa cómo se llegó a un estado, solo qué estado es: toda la "
        "información está en el par (x, y).", "",
        f"Con a = 4, b = 3 y c = 2, la búsqueda en anchura encuentra el camino más corto, de {len(acciones_j)} "
        "acciones:", "", tabla_md(pasos_j), "",
        "### Modelo 2: un autómata finito", "",
        "Si cada acción es un símbolo, la gráfica es un **autómata finito determinista**: Q = estados alcanzables, "
        "Σ = {" + ", ".join(f"`{s}`" for s in ACCIONES_JARRONES) + "} ("
        + "; ".join(f"`{s}` = {d}" for s, d in ACCIONES_JARRONES.items())
        + "), q0 = (0, 0), F = estados con c litros en algún jarrón, y δ((x, y), acción) = estado que resulta. "
        "El lenguaje del autómata es el conjunto de **secuencias de acciones que resuelven el problema**; por "
        f"ejemplo, `{''.join(acciones_j)}`. La instancia tiene solución si y solo si ese lenguaje no es vacío, y "
        "el vacío de un lenguaje regular es decidible (Hopcroft et al., 2007, §4.3.2).", "",
        f"Para (4, 3, 2) el autómata tiene {len(aut_j.estados)} estados (de los 20 pares posibles, 6 no se "
        "alcanzan: siempre hay un jarrón lleno o vacío) y es completo:", "", tabla_md(tabla_aut_j), "",
        "Diagrama (se omiten las acciones que dejan el estado igual):", "",
        "```mermaid\n" + mermaid(aut_j, {"A": "llenar A", "B": "llenar B", "a": "vaciar A", "b": "vaciar B",
                                       ">": "A→B", "<": "B→A"}, sin_lazos=True) + "\n```", "",
        "### Modelo 3: el anillo de los enteros", "",
        "Toda cantidad que aparece en un jarrón es una combinación entera de a y b, es decir, un elemento del "
        "**ideal** aℤ + bℤ del anillo ℤ. Como ℤ es un dominio de ideales principales, aℤ + bℤ = dℤ con "
        "d = mcd(a, b) (identidad de Bézout). De ahí sale un criterio que no necesita recorrer la gráfica:", "",
        "> c se puede medir si y solo si c ≤ máx(a, b) y mcd(a, b) divide a c.", "",
        "La condición es necesaria por lo anterior, y es suficiente porque llenar un jarrón y verterlo en el otro "
        "repetidamente produce los múltiplos de a módulo b, que recorren todos los múltiplos de d. Las pruebas "
        "comparan el criterio con la búsqueda en la gráfica para todos los a, b ≤ 9 y c ≤ 10 (891 instancias): "
        "coinciden siempre.", "", tabla_md(filas_j), "",
        "### Decidible y eficiente", "",
        "**Es decidible.** La gráfica tiene a lo más (a + 1)(b + 1) vértices y la búsqueda en anchura visita cada "
        "uno una sola vez: siempre termina (`decidir_jarrones`).", "",
        "**Y es eficiente, pero no por la búsqueda.** Con la entrada en unario, (a + 1)(b + 1) es polinomial en "
        "la longitud de la cadena. Si a y b se escribieran en binario, la gráfica tendría un número de vértices "
        "exponencial en el número de bits y la búsqueda dejaría de ser eficiente. El criterio aritmético sí lo "
        "es en los dos casos: el algoritmo de Euclides calcula mcd(a, b) con un número de divisiones proporcional "
        "al número de bits. El mismo problema puede tener un decididor lento y otro rápido: la eficiencia es una "
        "propiedad del problema (del mejor algoritmo), no de un algoritmo particular.", "",

        "## 2.3. El problema de los hobbits y los ogros", "",
        "### Como problema de decisión", "",
        "Tres hobbits y tres ogros están en la orilla izquierda de un río, con una barca en la que caben dos. La "
        "barca no cruza sola. Si en alguna orilla hay más ogros que hobbits (y hay algún hobbit), los ogros se los "
        "comen. ¿Cómo pasan todos a la otra orilla?", "",
        "Se plantean dos lenguajes:", "",
        "* **L_SOL** (¿esta secuencia de viajes resuelve el problema?). Σ = {"
        + ", ".join(f"`{s}`" for s in NOMBRE_VIAJE) + "}: " + "; ".join(f"`{s}` = cruza {d}"
                                                                         for s, d in NOMBRE_VIAJE.items())
        + ". El sentido no hace falta escribirlo: los viajes alternan, empezando de izquierda a derecha. L_SOL es "
        "el conjunto de palabras que representan una secuencia de viajes válida que termina con todos a la "
        "derecha.",
        "* **L_HOBBITS** (¿esta instancia tiene solución?). La instancia general tiene n hobbits, n ogros y una "
        "barca para k; se codifica como 1ⁿ#1ᵏ. L_HOBBITS = {1ⁿ#1ᵏ : el problema con n y k tiene solución}. La "
        f"instancia clásica es `{codificar_hobbits(3, 2)}`.", "",
        "### Modelo: gráfica de estados y autómata finito", "",
        "Un **estado** es (h, o, lado): los hobbits y los ogros que hay en la orilla izquierda y dónde está la "
        "barca (I o D). Los de la orilla derecha son 3 − h y 3 − o. Un estado es **seguro** si en cada orilla no "
        "hay hobbits o hay al menos tantos hobbits como ogros. De los 32 estados posibles, 16 son seguros y "
        "alcanzables desde el inicial.", "",
        "El modelo es un **autómata finito determinista** M = (Q, Σ, δ, q0, F):", "",
        "* Q = los 16 estados seguros alcanzables, escritos `hoL` (por ejemplo, `31D`: tres hobbits y un ogro a la "
        "izquierda, barca a la derecha);",
        "* Σ = {" + ", ".join(f"`{s}`" for s in NOMBRE_VIAJE) + "};",
        "* q0 = `33I`, F = {`00D`};",
        "* δ(q, viaje) = el estado que resulta, **si es seguro**. Si el viaje es imposible o deja a alguien en "
        "peligro, δ no está definida y la palabra se rechaza (es un AFD parcial; se completa con un estado "
        "sumidero).", "",
        "Entonces **L(M) = L_SOL**: el lenguaje de las soluciones es regular. El autómata finito representa bien "
        "el problema porque el número de configuraciones es finito y el futuro depende solo de la configuración "
        "actual, no de la historia: es exactamente la definición de estado. Vista sin etiquetas, la misma "
        "estructura es una gráfica, y como cada viaje se puede deshacer con el mismo viaje en sentido contrario, "
        "la gráfica es **no dirigida**.", "",
        "```mermaid\n" + mermaid(aut_h) + "\n```", "",
        "El autómata, con sus 16 estados y 5 símbolos, está en formato de JFLAP en "
        "[`automatas/practica10/hobbits.jff`](../../automatas/practica10/hobbits.jff).", "",
        f"La búsqueda en anchura encuentra la solución más corta, de **{len(acciones_h)} viajes**: la palabra "
        f"`{''.join(acciones_h)}`.", "", tabla_md(pasos_h), "",
        captura("hobbits/paso-si", f"JFLAP, Input > Step with Closure: el autómata recorre la solución "
                                   f"{''.join(acciones_h)} y termina en el estado de aceptación 00D"), "",
        "Las pruebas comprueban que el autómata acepta exactamente las soluciones (lo comparan, con las 97 656 "
        "palabras de longitud ≤ 7, contra una función que aplica las reglas directamente), que no hay soluciones "
        "de menos de 11 viajes y que hay exactamente cuatro de 11.", "",
        "### Decidible y eficiente", "",
        "**L_SOL es decidible** porque es regular: el AFD lee la palabra una vez, un paso por símbolo, y se "
        "detiene al terminarla. Es el caso más simple de decididor: tiempo lineal y memoria constante.", "",
        "**L_HOBBITS es decidible**: para cada n y k la gráfica tiene a lo más 2(n + 1)² estados, y la búsqueda "
        "en anchura visita cada uno una vez (`decidir_hobbits`). También es eficiente: el número de estados es "
        "polinomial en n, a diferencia de la mochila, donde el espacio de búsqueda (los subconjuntos) es "
        "exponencial.", "", tabla_md(filas_h), "",
        "Con barca para dos, cuatro parejas ya no pueden cruzar; con barca para tres pueden hasta cinco. (Cuando "
        "caben tres o más se pide, además, que en la barca no haya más ogros que hobbits.)", "",
        "## 2.4. Comparación", "",
        "Los tres problemas son decidibles, y los tres decididores hacen en el fondo lo mismo: buscar en un "
        "espacio finito. La diferencia está en el tamaño de ese espacio respecto a la entrada:", "",
        "| Problema | Espacio de búsqueda | Tamaño | Atajo conocido |", "|---|---|---|---|",
        "| Hobbits y ogros | Estados (h, o, lado) | 2(n + 1)²: polinomial | No hace falta |",
        "| Jarrones | Estados (x, y) | (a + 1)(b + 1): exponencial si a y b van en binario | Sí: mcd(a, b), por "
        "la estructura de anillo de ℤ |",
        "| Mochila | Subconjuntos de objetos | 2ⁿ: exponencial | No se conoce; si lo hubiera, P = NP |", "",
        "Ninguno es indecidible, porque en los tres el espacio es finito y se puede recorrer completo. La "
        "indecidibilidad aparece cuando no hay cota para la búsqueda, como en el problema de la detención: no "
        "hay un número de pasos después del cual se pueda afirmar que una máquina ya no se detendrá "
        "([Ejercicio 1, sección 1.3](01-detencion.md#13-reconocer-y-decidir)).", "",
        "## Referencias", "",
        "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* "
        "(4.ª ed.). MIT Press.", "",
        "Garey, M. R., & Johnson, D. S. (1979). *Computers and intractability: A guide to the theory of "
        "NP-completeness*. W. H. Freeman.", "",
        "Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and "
        "computation* (3.ª ed.). Pearson Addison-Wesley.", "",
        "Russell, S., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4.ª ed.). Pearson.", "",
        "Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.", "",
    ]
    return "\n".join(partes)


# ----------------------------------------------------------------------
# Ejercicio 3
# ----------------------------------------------------------------------

def ejercicio3():
    aut = automata_identificador()
    tabla_aut = [[c.replace("*", "\\*") for c in f] for f in aut.tabla()]
    tabla_aut[0] = ["Estado", "`l` (letra)", "`d` (dígito)", "`_`"]
    fuente = "total = precio + iva * 2"
    expresion = "precio + iva * 2"
    fichas, derivacion = compilar_frente(expresion)
    filas_fichas = [["Lexema", "Componente léxico", "Terminal de la gramática"]]
    for tipo, lexema in fichas:
        filas_fichas.append([f"`{lexema}`", tipo, "`i`" if tipo in ("ID", "NUM") else f"`{lexema}`"])
    filas_der = [["Paso", "Forma sentencial", "Producción aplicada"]]
    for k, (forma, regla) in enumerate(derivacion):
        filas_der.append([str(k), f"`{forma}`", regla or "(símbolo inicial)"])
    filas_id = [["Cadena", "Clases", "Recorrido en el AFD", "¿Identificador?"]]
    for w in ["x", "total", "_tmp1", "iva_2026", "__", "2x", "a-b", "x y", ""]:
        from compilador import clase
        clases = [clase(c) for c in w]
        if None in clases:
            recorrido, cl = "un carácter no está en el alfabeto: se rechaza", "—"
        else:
            cl = "".join(clases)
            q, camino_ = aut.inicial, [aut.inicial]
            for c in cl:
                q = next(iter(aut.destinos(q, c)))
                camino_.append(q)
            recorrido = " → ".join(camino_)
        filas_id.append([cadena(w), f"`{cl}`" if cl not in ("—", "") else (cl or "λ"), recorrido,
                         "sí" if es_identificador(w) else "no"])
    assert analizador_lexico(expresion) == fichas

    partes = [
        "# Práctica 10 · Ejercicio 3. La Teoría de la Computación y los compiladores", "", VOLVER, "",
        "Un compilador traduce un programa escrito en un lenguaje fuente a un programa equivalente en un lenguaje "
        "objeto. Lo hace por fases (Aho et al., 2007, §1.2), y casi cada fase es la aplicación directa de un "
        "modelo de este curso. Los ejemplos de este documento los calcula "
        "[`src/compilador.py`](../../src/compilador.py), que reutiliza el software de las prácticas anteriores "
        "(expresiones regulares de la Práctica 4 y gramáticas de la Práctica 5).", "",
        "## 3.1. Las fases de un compilador", "",
        f"Se sigue una sola instrucción, `{fuente}`, por las seis fases. Todas consultan la **tabla de símbolos** "
        "(los nombres declarados, con su tipo y su ubicación) y el **manejador de errores**.", "",
        "| Fase | Entrada → salida | Qué hace | Con el ejemplo |", "|---|---|---|---|",
        "| 1. Análisis léxico | Caracteres → componentes léxicos (*tokens*) | Agrupa los caracteres en lexemas, "
        "descarta espacios y comentarios y clasifica cada lexema | `id(total)` `=` `id(precio)` `+` `id(iva)` `*` "
        "`num(2)` |",
        "| 2. Análisis sintáctico | Componentes léxicos → árbol sintáctico | Comprueba que la secuencia de "
        "componentes se pueda derivar con la gramática del lenguaje y construye el árbol | `=`(total, "
        "`+`(precio, `*`(iva, 2))): el producto queda debajo de la suma |",
        "| 3. Análisis semántico | Árbol → árbol anotado | Comprueba lo que la gramática no puede expresar: que "
        "los nombres estén declarados, que los tipos sean compatibles; inserta conversiones | Si `iva` es "
        "flotante, 2 se convierte: `*`(iva, enteroAFlotante(2)) |",
        "| 4. Generación de código intermedio | Árbol anotado → código de tres direcciones | Traduce a una "
        "representación sencilla, independiente de la máquina | `t1 = enteroAFlotante(2)`; `t2 = iva * t1`; "
        "`t3 = precio + t2`; `total = t3` |",
        "| 5. Optimización | Código intermedio → código intermedio mejor | Transforma el código para que sea más "
        "rápido o más corto **sin cambiar lo que calcula** | `t2 = iva * 2.0`; `total = precio + t2` (la "
        "conversión se hace al compilar y se elimina una copia) |",
        "| 6. Generación de código | Código intermedio → código objeto | Elige instrucciones de la máquina y "
        "asigna registros | `LDF R2, iva`; `MULF R2, R2, #2.0`; `LDF R1, precio`; `ADDF R1, R1, R2`; "
        "`STF total, R1` |", "",
        "Las fases 1 a 3 forman el *análisis* (dependen del lenguaje fuente) y las fases 4 a 6 la *síntesis* "
        "(dependen de la máquina objeto).", "",
        "## 3.2. El modelo teórico de cada fase", "",
        "| Fase | Modelo que la sustenta | Clase de lenguaje | Qué garantiza la teoría |", "|---|---|---|---|",
        "| Análisis léxico | Expresiones regulares y autómatas finitos | Regulares (tipo 3) | Toda expresión "
        "regular tiene un AFD equivalente (teorema de Kleene), que se puede minimizar; reconoce en tiempo lineal "
        "con memoria constante |",
        "| Análisis sintáctico | Gramáticas independientes del contexto y autómatas de pila | Independientes del "
        "contexto (tipo 2) | Gramática y autómata de pila son equivalentes; para las gramáticas LL y LR el "
        "autómata es determinista y analiza en tiempo lineal |",
        "| Análisis semántico | Gramáticas con atributos, tabla de símbolos, sistemas de tipos | Propiedades "
        "dependientes del contexto | Lo que se comprueba es decidible porque el lenguaje se diseña para que lo "
        "sea; las propiedades del *comportamiento* no lo son (teorema de Rice) |",
        "| Código intermedio | Traducción dirigida por la sintaxis (un transductor sobre el árbol) | — | Es una "
        "función calculable y total: un recorrido del árbol |",
        "| Optimización | Gráficas de flujo de control, análisis de flujo de datos | — | Límite: ninguna "
        "optimización puede ser completa, porque equivalencia, alcanzabilidad y terminación de programas son "
        "indecidibles; se usan aproximaciones seguras |",
        "| Generación de código | Gráficas (coloreo para asignar registros), reescritura de árboles | — | Es "
        "decidible, pero la versión óptima es NP-completa: se usan heurísticas |",
        "| El compilador completo | Máquina de Turing | Funciones calculables | El compilador debe ser un "
        "*decididor*: detenerse con todo programa fuente, correcto o no |", "",
        "### Análisis léxico: expresiones regulares y autómatas finitos", "",
        "Los componentes léxicos de un lenguaje de programación (identificadores, números, palabras reservadas, "
        "operadores) se describen con **expresiones regulares**. Un generador de analizadores léxicos como Lex "
        "aplica el teorema de Kleene tal como se hizo en las Prácticas 3 y 4: expresión regular → AFN-λ "
        "(construcción de Thompson) → AFD (subconjuntos) → AFD mínimo (Hopcroft et al., 2007, §3.3; Aho et al., "
        "2007, §3.7). El analizador que resulta es una tabla de transiciones y un ciclo: lee cada carácter una "
        "sola vez. Para decidir dónde termina un lexema se usa la regla del lexema más largo: el autómata avanza "
        "mientras tenga transición y se queda con el último estado de aceptación por el que pasó.", "",
        "Un autómata finito no puede contar sin límite, y por eso el analizador léxico no comprueba, por ejemplo, "
        "que los paréntesis estén balanceados: ese lenguaje no es regular (es el L₂ del Ejercicio 1).", "",
        "### Análisis sintáctico: gramáticas y autómatas de pila", "",
        "La estructura anidada de los programas (expresiones dentro de expresiones, bloques dentro de bloques) se "
        "describe con una **gramática independiente del contexto**; la notación BNF de los manuales es eso. El "
        "analizador sintáctico es un **autómata de pila**: la pila guarda lo que falta por reconocer (análisis "
        "descendente, LL) o lo ya reconocido (análisis ascendente, LR). La equivalencia entre gramáticas y "
        "autómatas de pila de la Práctica 7 (Hopcroft et al., 2007, §6.3) es la que garantiza que para toda "
        "gramática existe un analizador (los generadores como YACC lo construyen; Hopcroft et al., 2007, §5.3). En la "
        "práctica se exige además que el autómata sea **determinista**, "
        "para analizar en tiempo lineal; por eso las gramáticas de los lenguajes se escriben sin ambigüedad y, "
        "para el análisis descendente, sin recursión por la izquierda. Un árbol de derivación (Hopcroft et al., "
        "2007, §5.2) es el árbol sintáctico que el compilador construye.", "",
        "### Análisis semántico: lo que la gramática no alcanza", "",
        "«Toda variable se declara antes de usarse» no es una propiedad independiente del contexto: se parece al "
        "lenguaje {wcw}, que no lo es. En vez de usar gramáticas dependientes del contexto, el compilador recorre "
        "el árbol con una **tabla de símbolos** y calcula atributos (tipos). Esas comprobaciones son decidibles "
        "porque el lenguaje se diseña con reglas sintácticas sobre el texto del programa, que se verifican "
        "recorriendo el árbol.", "",
        "Lo que no se puede comprobar es el **comportamiento**. El teorema de Rice (Rice, 1953; Hopcroft et al., "
        "2007, §9.3.3) dice que toda propiedad no trivial del lenguaje que reconoce una máquina de Turing es "
        "indecidible; para programas: ninguna propiedad no trivial de la función que calcula un programa se puede "
        "decidir examinando su texto. Por eso un compilador rechaza `x = \"a\" * 2.5` por una regla de tipos, pero "
        "no puede saber en general si un índice se saldrá de un arreglo: lo primero es una propiedad del texto y "
        "lo segundo, de la ejecución.", "",
        "### Optimización y generación de código: indecidibilidad e intratabilidad", "",
        "Optimizar es sustituir un programa por otro *equivalente* y mejor. La equivalencia de programas es "
        "indecidible, así que no existe el optimizador perfecto: si existiera, compilaría todo programa que no "
        "se detiene (y no produce salida) al mismo ciclo vacío mínimo, y eso decidiría el problema de la "
        "detención. Los compiladores usan **aproximaciones conservadoras**: un análisis de flujo de datos sobre "
        "la gráfica de flujo de control que puede decir «no sé» pero nunca afirma algo falso. Si no puede "
        "demostrar que una transformación conserva el significado, no la aplica.", "",
        "En la generación de código el límite es otro. Asignar variables a k registros equivale a colorear una "
        "gráfica con k colores, que es NP-completo (Garey y Johnson, 1979): decidible, pero sin algoritmo "
        "eficiente conocido, como la mochila del Ejercicio 2. Ahí se usan heurísticas.", "",
        "## 3.3. Ejemplos concretos", "",
        "### a) Una expresión regular para los identificadores y su autómata", "",
        "En C, Java o Python (limitados a ASCII), un identificador empieza con una letra o un guion bajo y sigue "
        "con letras, dígitos o guiones bajos:", "",
        bloque(ER_IDENTIFICADOR_PRACTICA), "",
        "Con la notación del curso, agrupando los caracteres en tres clases (`l` = cualquier letra, `d` = "
        "cualquier dígito):", "",
        bloque(ER_IDENTIFICADOR), "",
        "El AFD mínimo que la reconoce, obtenido con el software (`de_expresion_a_minimo`, Práctica 4) y "
        "abierto en JFLAP, es M = ({inicio, ident, error}, {l, d, _}, δ, inicio, {ident}):", "",
        tabla_md(tabla_aut), "",
        "```mermaid\n" + mermaid(aut, {"l": "l", "d": "d", "_": "_"}) + "\n```", "",
        "* `inicio`: todavía no se ha leído nada. Un dígito lleva a `error`, porque un identificador no puede "
        "empezar con dígito (así se distingue de un número).",
        "* `ident`: lo leído es un identificador; cualquier letra, dígito o guion bajo lo prolonga.",
        "* `error`: estado sumidero.", "",
        "El autómata está en formato de JFLAP en "
        "[`automatas/practica10/identificador.jff`](../../automatas/practica10/identificador.jff).", "",
        captura("identificador/paso-si", "JFLAP, Input > Step with Closure: el AFD acepta ld_ (por ejemplo, x1_)"), "",
        captura("identificador/paso-no", "JFLAP, Input > Step with Closure: el AFD rechaza dl (por ejemplo, 1x)"), "",
        tabla_md(filas_id), "",
        "Las pruebas comparan este AFD con la expresión regular de Python (`re.fullmatch`) en las 19 608 cadenas "
        "de longitud ≤ 5 sobre siete caracteres representativos: coinciden en todas.", "",
        f"El analizador léxico (`analizador_lexico`) usa este autómata y otro para los números. Con "
        f"`{expresion}`:", "", tabla_md(filas_fichas), "",
        "### b) Una gramática para las expresiones aritméticas y una derivación", "",
        "G = ({E, T, F}, {+, \\*, (, ), i}, P, E), donde `i` es el componente léxico «identificador o número» y P "
        "es:", "",
        bloque("\n".join(str(compilar_gramatica()).splitlines())), "",
        "E es una *expresión* (suma de términos), T un *término* (producto de factores) y F un *factor*. Los tres "
        "niveles hacen que la gramática no sea ambigua y que el producto tenga precedencia sobre la suma; la "
        "recursión por la izquierda (E → E+T) hace que las operaciones se asocien por la izquierda.", "",
        f"El analizador léxico convierte `{expresion}` en `{derivacion[-1][0]}`. Su **derivación por la "
        "izquierda** (en cada paso se sustituye la variable que está más a la izquierda):", "",
        tabla_md(filas_der), "",
        "E ⇒ " + " ⇒ ".join(f for f, _ in derivacion[1:]), "",
        "El árbol de derivación correspondiente:", "",
        bloque("""            E
          / | \\
         E  +  T
         |   / | \\
         T  T  *  F
         |  |     |
         F  F     i   (2)
         |  |
         i  i
   (precio) (iva)"""), "",
        "El producto `iva * 2` queda en un subárbol propio (T → T\\*F) debajo de la suma: el árbol ya contiene el "
        "orden de evaluación, sin que nadie lo haya programado aparte. En cambio, `precio + * iva` pasa el "
        "análisis léxico (todos sus lexemas son válidos) y falla en el sintáctico: `i+*i` no se puede derivar de "
        "E. Las pruebas comprueban la derivación paso por paso y que, para todas las cadenas de longitud ≤ 5 "
        "sobre {i, +, \\*, (, )}, existe una derivación exactamente cuando la cadena pertenece a L(G).", "",
        "### c) Una propiedad que ningún compilador puede decidir", "",
        "**«El programa P se detiene con toda entrada.»** Es una propiedad no trivial del comportamiento (hay "
        "programas que la cumplen y programas que no), así que por el teorema de Rice es indecidible. Tampoco es "
        "decidible la versión con una sola entrada, que es el problema de la detención (Turing, 1937; Sipser, "
        "2013, teorema 4.11).", "",
        "Consecuencia práctica: ningún compilador puede avisar siempre de un ciclo infinito, ni saber siempre si "
        "una instrucción es alcanzable. En", "",
        bloque("""while (n != 1)
    n = (n % 2 == 0) ? n / 2 : 3 * n + 1;
imprimir("fin");        // ¿es alcanzable para todo n ≥ 1?""", "c"), "",
        "decidir si la última línea es código muerto para toda n ≥ 1 equivale a resolver la conjetura de Collatz, "
        "que sigue abierta. Un compilador puede detectar casos particulares (`while (true) {}` sin salida), "
        "porque esos se reconocen en el texto; no puede detectarlos todos. Es la misma distinción del Ejercicio "
        "1: la variante que no se detiene con `a` se detecta con un argumento hecho a la medida de esa máquina, "
        "no con un procedimiento general. Otras propiedades indecidibles por la misma razón: que dos programas "
        "sean equivalentes, que una variable llegue a usarse sin valor en alguna ejecución, que un apuntador "
        "llegue a ser nulo.", "",
        "## 3.4. Discusión: lo que la teoría aporta al diseño de compiladores", "",
        "1. **Da los modelos.** La jerarquía de Chomsky reparte el trabajo: lo regular va al analizador léxico, lo "
        "independiente del contexto al sintáctico y lo demás al semántico. La separación no es arbitraria: cada "
        "nivel usa la máquina más débil que basta, y por eso la más rápida y la más fácil de analizar.",
        "2. **Convierte especificaciones en programas.** Como las equivalencias son constructivas (expresión "
        "regular ↔ AFD, gramática ↔ autómata de pila), existen los generadores de analizadores: se escribe la "
        "expresión o la gramática y la herramienta construye el autómata. El diseñador especifica *qué* es un "
        "identificador o una expresión, no *cómo* reconocerlo.",
        "3. **Da garantías.** El AFD mínimo es único, así que el analizador léxico generado es el más pequeño "
        "posible. Se puede decidir si una gramática es LL(1) o LR(1) antes de construir el analizador. El "
        "análisis de un programa de n componentes toma tiempo O(n).",
        "4. **Marca los límites.** La indecidibilidad dice qué no vale la pena intentar: un verificador general "
        "de terminación, un optimizador perfecto, un detector exacto de código muerto. Gracias a eso el diseño "
        "se dirige a aproximaciones seguras y a restricciones del lenguaje (sistemas de tipos decidibles). Y la "
        "NP-completitud dice dónde conformarse con heurísticas, como en la asignación de registros.",
        "5. **Justifica que compilar tenga sentido.** La tesis de Church-Turing y la máquina universal de la "
        "Práctica 9 explican por qué un programa puede ser dato de otro programa y por qué todos los lenguajes "
        "de propósito general calculan las mismas funciones: traducir de uno a otro siempre es posible. Un "
        "compilador es una función calculable y total entre dos lenguajes Turing-completos.", "",
        "## Referencias", "",
        "Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2007). *Compilers: Principles, techniques, and "
        "tools* (2.ª ed.). Pearson Addison-Wesley.", "",
        "Garey, M. R., & Johnson, D. S. (1979). *Computers and intractability: A guide to the theory of "
        "NP-completeness*. W. H. Freeman.", "",
        "Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and "
        "computation* (3.ª ed.). Pearson Addison-Wesley.", "",
        "Rice, H. G. (1953). Classes of recursively enumerable sets and their decision problems. *Transactions of "
        "the American Mathematical Society, 74*(2), 358–366. https://doi.org/10.1090/S0002-9947-1953-0053041-6",
        "",
        "Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.", "",
        "Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. "
        "*Proceedings of the London Mathematical Society, s2-42*(1), 230–265. "
        "https://doi.org/10.1112/plms/s2-42.1.230", "",
    ]
    return "\n".join(partes)


def compilar_gramatica():
    from compilador import gramatica_expresiones
    return gramatica_expresiones()


# ----------------------------------------------------------------------
# Introducción y conclusiones
# ----------------------------------------------------------------------

INTRODUCCION = """# Práctica 10 · Introducción. Problemas decidibles e indecidibles y máquinas de Turing

{volver}

## Problemas, lenguajes y máquinas

Un **problema de decisión** es una pregunta con respuesta «sí» o «no» sobre cada elemento de un conjunto de
*instancias*: ¿esta cadena tiene la forma aⁿbⁿcⁿ?, ¿esta mochila admite una carga de valor al menos K?, ¿este
programa se detiene? Si cada instancia se codifica como una cadena sobre un alfabeto Σ, el problema se convierte
en un **lenguaje**: el conjunto L ⊆ Σ* de las cadenas cuya respuesta es «sí». Resolver el problema es decidir la
pertenencia a L.

La **máquina de Turing** es el modelo que precisa qué significa «resolver con un algoritmo» (Turing, 1937). La
tesis de Church-Turing sostiene que todo procedimiento efectivo se puede realizar con una máquina de Turing; por
eso los resultados sobre estas máquinas son resultados sobre lo que cualquier computadora puede hacer. Con una
entrada w, una máquina M tiene tres comportamientos posibles: **acepta**, **rechaza** o **no se detiene**. De ahí
salen dos nociones distintas:

| | Definición | Otros nombres |
|---|---|---|
| M **reconoce** L | M acepta exactamente las cadenas de L; con las demás puede rechazar o no detenerse | L es *reconocible*, *recursivamente enumerable* |
| M **decide** L | M reconoce L y además **se detiene con toda entrada** | L es *decidible*, *recursivo* |

Un problema es **decidible** si su lenguaje lo decide alguna máquina de Turing, es decir, si existe un algoritmo
que siempre termina con la respuesta correcta (Sipser, 2013, §3.1). Es **indecidible** si no existe ninguna.

## La jerarquía

```text
regulares ⊂ independientes del contexto ⊂ decidibles ⊂ reconocibles ⊂ todos los lenguajes
  (AFD)          (autómatas de pila)       (MT que siempre     (MT)
                                             se detiene)
```

Todas las inclusiones son propias. Los lenguajes de las prácticas anteriores están en los tres primeros niveles;
esta práctica se ocupa de la frontera entre el tercero y el cuarto.

* **Decidibles.** Los dos lenguajes del [Ejercicio 1](01-detencion.md) y los tres problemas del
  [Ejercicio 2](02-modelado.md). También es decidible la pertenencia a un lenguaje regular o independiente del
  contexto, y el lenguaje de los AFD que aceptan una cadena (ejercicio 461 de la Lista 8, resuelto en la
  Práctica 9).
* **Reconocibles pero no decidibles.** A_MT = {{⟨M, w⟩ : M acepta w}}. La máquina universal de la Práctica 9 lo
  reconoce: simula a M con w y acepta si M acepta. Pero si M no se detiene, la simulación tampoco.
* **Ni siquiera reconocibles.** El complemento de A_MT. Un lenguaje es decidible exactamente cuando él y su
  complemento son reconocibles (Sipser, 2013, teorema 4.22); como A_MT es reconocible y no decidible, su
  complemento no puede ser reconocible.

Que existan lenguajes no reconocibles se sigue de un conteo: hay tantas máquinas de Turing como cadenas (una
cantidad numerable), y hay tantos lenguajes como subconjuntos de Σ* (una cantidad no numerable). La mayoría de
los lenguajes no tiene máquina.

## Por qué A_MT no es decidible

Supóngase que H decide A_MT. Se construye D: con la entrada ⟨M⟩, ejecuta H con ⟨M, ⟨M⟩⟩ y hace lo contrario:
acepta si H rechaza y rechaza si H acepta. Entonces D acepta ⟨D⟩ si y solo si D no acepta ⟨D⟩: una
contradicción. Luego H no existe (Sipser, 2013, teorema 4.11; Hopcroft et al., 2007, §9.2). Es un argumento de
diagonalización, y de él se deriva que tampoco es decidible el **problema de la detención**: si se pudiera saber
de antemano si M se detiene con w, bastaría simularla solo cuando se detiene para decidir A_MT.

## La detención es la diferencia

La distancia entre reconocer y decidir es exactamente la **garantía de detención**. Por eso el Ejercicio 1 no se
conforma con simular: una simulación que termina demuestra algo sobre una entrada; una que no termina no
demuestra nada, porque no distingue «no se detiene» de «todavía no se detiene». Que una máquina decide un
lenguaje se demuestra con un argumento sobre todas las entradas, por ejemplo una medida que baja en cada vuelta.

Decidible tampoco quiere decir resuelto en la práctica. Dentro de los problemas decidibles, la teoría de la
complejidad separa los que tienen un algoritmo de tiempo polinomial (la clase P) de aquellos para los que solo se
conocen algoritmos exponenciales, como los NP-completos (Sipser, 2013, cap. 7). El Ejercicio 2 muestra los dos
casos.

## Contenido de la práctica

| Documento | Contenido |
|---|---|
| [Ejercicio 1](01-detencion.md) | Dos máquinas que deciden (aⁿbⁿcⁿ y paréntesis balanceados): tupla, tabla, simulaciones, argumento de detención, y una variante de cada una que reconoce el mismo lenguaje sin decidirlo |
| [Ejercicio 2](02-modelado.md) | La mochila, los jarrones y los hobbits y los ogros como lenguajes, modelados con máquinas de Turing, gráficas, autómatas finitos y el anillo ℤ; decidible frente a eficiente |
| [Ejercicio 3](03-compiladores.md) | Las fases de un compilador y el modelo teórico de cada una, con un AFD para identificadores, una gramática de expresiones y una propiedad indecidible |
| [Conclusiones](04-conclusiones.md) | Retos, aprendizajes, aplicaciones y referencias |

## Referencias

Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson Addison-Wesley.

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society, s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
"""

CONCLUSIONES = """# Práctica 10 · Conclusiones y referencias

{volver}

## Retos

* **Demostrar la detención en lugar de observarla.** Lo más difícil del Ejercicio 1 no fue construir las
  máquinas, que venían de la Práctica 8, sino justificar que se detienen con *toda* entrada. Hubo que encontrar
  una cantidad que bajara en cada vuelta (los símbolos sin marcar) y acotar por separado la duración de cada
  vuelta. La cota que salió del argumento, 2(n + 1)², resultó holgada frente a lo medido, pero es la que se puede
  demostrar.
* **Construir una máquina que no se detiene a propósito.** La variante debía reconocer exactamente el mismo
  lenguaje. La solución fue agregar la transición nueva solo donde el decididor ya había decidido rechazar: así
  no puede cambiar ninguna aceptación. Después hubo que demostrar la no detención con un invariante, porque
  ninguna simulación la muestra.
* **Pasar de un acertijo a un lenguaje.** En el Ejercicio 2, lo que costó fue fijar qué es la instancia y cómo se
  codifica. Los hobbits y los ogros admiten dos lenguajes distintos (las soluciones y las instancias con
  solución), y la elección de la codificación (unario o binario) cambia la respuesta sobre la eficiencia en los
  jarrones.
* **Una corrida que no termina, en un simulador.** En JFLAP, *Multiple Run* sirve para las cadenas con las que
  la máquina se detiene; con las variantes hubo que usar *Step* y cortar la corrida a un número fijo de pasos.
  Para que el reporte se pueda revisar sin JFLAP, cada máquina se dejó también como tupla y tabla en Markdown y
  como archivo de texto, y se ejecutó con el simulador del repositorio.

## Aprendizajes

* **Reconocer no es decidir.** Dos máquinas pueden aceptar exactamente las mismas cadenas y diferir en lo que
  hacen con las demás. La decidibilidad es una propiedad del lenguaje (existe *algún* decididor), no de una
  máquina concreta.
* **Una simulación es evidencia, no demostración.** Sirve para encontrar errores y para confirmar casos, pero
  Σ* es infinito. La detención se demuestra con una medida; la no detención, con un invariante.
* **Decidible no es eficiente.** Los tres problemas del Ejercicio 2 son decidibles por la misma razón (un espacio
  de búsqueda finito), pero solo en dos el espacio es pequeño o hay un atajo. La mochila es decidible y, hasta
  donde se sabe, intratable.
* **El mismo problema admite varios modelos.** Los jarrones son una gráfica, un autómata finito y un ideal de ℤ.
  Cada modelo contesta una pregunta distinta: la gráfica da el camino más corto, el autómata describe todas las
  soluciones y el anillo da el criterio sin buscar.
* **El curso completo cabe en un compilador.** Las expresiones regulares, las gramáticas y la indecidibilidad no
  son temas separados: son las tres primeras fases de un compilador y el límite de la cuarta.

## Aplicaciones

* **Verificación de programas.** Los argumentos de terminación con una medida decreciente son los que usan los
  verificadores formales; el teorema de Rice explica por qué esos verificadores piden ayuda al programador o
  contestan «no sé».
* **Planificación e inteligencia artificial.** Los jarrones y los hobbits y los ogros son los ejemplos clásicos de
  búsqueda en un espacio de estados (Russell y Norvig, 2021, cap. 3); el mismo modelo sirve para rutas,
  planificación de tareas y verificación de protocolos.
* **Optimización.** La mochila modela la asignación de recursos con presupuesto (carga, inversión, selección de
  proyectos). Saber que es NP-completa orienta hacia la programación dinámica cuando los números son pequeños y
  hacia aproximaciones cuando no.
* **Herramientas de lenguajes.** Los analizadores léxicos y sintácticos, los validadores de formatos y los
  resaltadores de sintaxis son autómatas finitos y de pila generados a partir de expresiones y gramáticas.

## Referencias

Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2007). *Compilers: Principles, techniques, and tools* (2.ª
ed.). Pearson Addison-Wesley. ISBN 978-0-321-48681-3.

Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4.ª ed.). MIT
Press. ISBN 978-0-262-04630-5.

Garey, M. R., & Johnson, D. S. (1979). *Computers and intractability: A guide to the theory of NP-completeness*.
W. H. Freeman. ISBN 978-0-7167-1045-5.

Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson Addison-Wesley. ISBN 978-0-321-45536-9.

Rice, H. G. (1953). Classes of recursively enumerable sets and their decision problems. *Transactions of the
American Mathematical Society, 74*(2), 358–366. https://doi.org/10.1090/S0002-9947-1953-0053041-6

Rodger, S. H. (s.f.). *JFLAP* (versión 7.1) [Software]. Duke University. https://www.jflap.org/

Russell, S., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4.ª ed.). Pearson. ISBN
978-0-13-461099-3.

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning. ISBN
978-1-133-18779-0. (El enunciado cita la edición con pie de imprenta 2012; es la misma tercera edición.)

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society, s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230

La bibliografía de todas las prácticas está en [docs/bibliografia.md](../bibliografia.md).
"""


def guia():
    """evidencias/practica10/jflap/LEEME.md: qué hay en cada carpeta."""
    filas = [["Carpeta", "Archivo de JFLAP", "Contenido"]]
    for p in PROBLEMAS:
        d, v = p.decididor().nombre, p.variante().nombre
        filas += [
            [f"`{d}/`", f"`turing/practica10/{d}.jff`",
             f"`diagrama.png`; `multiple.png` y `resultado.tsv` (Multiple Run con las "
             f"{len(p.aceptadas + p.rechazadas)} cadenas); `corridas.tsv` (resultado, pasos, estado y cinta finales "
             f"de cada cadena); `paso-si` (`{p.paso_si}`, aceptada) y `paso-no` (`{p.paso_no}`, rechazada) con Step"],
            [f"`{v}/`", f"`turing/practica10/{v}.jff`",
             f"`diagrama.png`; `paso-ciclo` (los primeros pasos con `{p.ciclo[0]}`, con Step); `corridas.tsv` (las "
             f"corridas de {', '.join(f'`{w}`' for w in p.ciclo)}, cortadas porque no terminan)"],
        ]
    filas += [
        ["`identificador/`", "`automatas/practica10/identificador.jff`",
         "`paso-si` (`ld_`, aceptada) y `paso-no` (`dl`, rechazada) con Step with Closure; `resultado.tsv` (lo que "
         "responden JFLAP y el software con nueve cadenas)"],
        ["`hobbits/`", "`automatas/practica10/hobbits.jff`",
         "`paso-si` (la solución de 11 viajes) con Step with Closure; `resultado.tsv`"],
    ]
    return "\n".join([
        "# Evidencias de JFLAP 7.1 (Práctica 10)", "",
        "Las genera `herramientas/practica10_jflap.py` (con `PYTHONPATH=src` y `JFLAP_JAR` definida): abre cada "
        "archivo en la ventana de JFLAP, ejecuta las cadenas y guarda las capturas y lo que JFLAP respondió. Cada "
        "`paso-*.png` tiene al lado un `.tsv` con la configuración de cada paso (solo en las máquinas de Turing).",
        "", tabla_md(filas), "",
    ])


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    JFLAP.mkdir(parents=True, exist_ok=True)
    salidas = {
        DOCS / "00-introduccion.md": INTRODUCCION.format(volver=VOLVER),
        DOCS / "01-detencion.md": ejercicio1(),
        DOCS / "02-modelado.md": ejercicio2(),
        DOCS / "03-compiladores.md": ejercicio3(),
        DOCS / "04-conclusiones.md": CONCLUSIONES.format(volver=VOLVER),
        JFLAP / "LEEME.md": guia(),
    }
    for ruta, texto in salidas.items():
        ruta.write_text(texto.rstrip() + "\n", encoding="utf-8", newline="\n")
        print("escrito", ruta.relative_to(RAIZ))
    pendientes = sorted({linea.split("`")[1] for texto in salidas.values() for linea in texto.splitlines()
                         if linea.startswith("> **Captura pendiente**") or linea.startswith("> **Observación pend")})
    if pendientes:
        print(f"Faltan {len(pendientes)} evidencias de JFLAP:")
        for nombre in pendientes:
            print("  ", nombre)


if __name__ == "__main__":
    main()
