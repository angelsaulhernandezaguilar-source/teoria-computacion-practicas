"""Práctica 10: detención de máquinas que deciden, modelado de problemas y compiladores.

Se comprueba, sin abrir la interfaz:

* Ejercicio 1: cada decididor responde bien y se detiene con todas las cadenas hasta cierta
  longitud, dentro de la cota que usa el argumento de detención; cada variante reconoce el
  mismo lenguaje pero no se detiene con las cadenas señaladas;
* Ejercicio 2: los decididores de la mochila, los jarrones y los hobbits y ogros coinciden con
  una segunda forma de calcular la respuesta, y los autómatas aceptan justo las soluciones;
* Ejercicio 3: el AFD de los identificadores coincide con la expresión regular de Python, y la
  gramática de expresiones deriva las cadenas correctas.
"""

import re
from itertools import product

import pytest

from compilador import (ER_IDENTIFICADOR_PRACTICA, ErrorLexico, a_terminales, analizador_lexico,
                        automata_identificador, compilar_frente, derivacion_izquierda, es_identificador,
                        gramatica_expresiones)
from gramaticas import genera
from practica10_catalogo import CARPETA, PROBLEMAS
from problemas import (VIAJES, Mochila, automata_hobbits, automata_jarrones, certificado_mochila, codificar_hobbits,
                       codificar_jarrones, codificar_mochila, criterio_jarrones, decidir_hobbits, decidir_jarrones,
                       decidir_mochila, decidir_mochila_exhaustivo, decodificar_mochila, es_solucion_hobbits,
                       mejor_valor, mermaid, resolver_hobbits, resolver_jarrones, verificar_mochila)
from turing import ACEPTA, INCONCLUSO, RECHAZA, cargar

LONGITUD = {"anbncn": 7, "parentesis": 10}      # 3⁷ y 2¹⁰ cadenas en el nivel más largo


def palabras(alfabeto, n):
    for k in range(n + 1):
        for letras in product(alfabeto, repeat=k):
            yield "".join(letras)


# ----------------------------------------------------------------------
# Ejercicio 1: decidir
# ----------------------------------------------------------------------

@pytest.mark.parametrize("p", PROBLEMAS, ids=lambda p: p.clave)
def test_la_tupla_cumple_la_definicion(p):
    m = p.decididor()
    assert m.blanco in m.alfabeto_cinta and m.blanco not in m.alfabeto
    assert set(m.alfabeto) < set(m.alfabeto_cinta)
    assert all(t.origen not in m.aceptacion for t in m.transiciones)    # al aceptar, la máquina se detiene
    assert {t.mueve for t in m.transiciones} <= {"L", "R"}


@pytest.mark.parametrize("p", PROBLEMAS, ids=lambda p: p.clave)
def test_el_decididor_responde_bien_y_se_detiene_dentro_de_la_cota(p):
    m = p.decididor()
    for w in palabras(m.alfabeto, LONGITUD[p.clave]):
        r = m.ejecutar(w, p.cota(len(w)) + 1)
        assert r.resultado == (ACEPTA if p.pertenece(w) else RECHAZA), w
        assert r.pasos <= p.cota(len(w)), w


@pytest.mark.parametrize("p", PROBLEMAS, ids=lambda p: p.clave)
def test_los_casos_del_documento(p):
    m = p.decididor()
    assert len(p.aceptadas) >= 5 and len(p.rechazadas) >= 5
    assert "" in p.aceptadas                                           # el caso límite n = 0
    assert all(m.ejecutar(w).resultado == ACEPTA for w in p.aceptadas)
    assert all(m.ejecutar(w).resultado == RECHAZA for w in p.rechazadas)
    assert p.paso_si in p.aceptadas and p.paso_no in p.rechazadas


@pytest.mark.parametrize("p", PROBLEMAS, ids=lambda p: p.clave)
def test_cada_vuelta_marca_un_simbolo(p):
    """El argumento de detención: el número de símbolos de Σ que quedan en la cinta nunca crece, y baja
    cada vez que la máquina vuelve a q0 después de haber salido de él."""
    m = p.decididor()
    for w in p.aceptadas + p.rechazadas:
        anterior, fuera = len(w), False
        for _, c in m.recorrer(w):
            quedan = sum(c.contenido().count(a) for a in m.alfabeto)
            assert quedan <= anterior
            if c.estado != "q0":
                fuera = True
            elif fuera:
                assert quedan < en_q0
                fuera = False
            if c.estado == "q0":
                en_q0 = quedan
            anterior = quedan


# ----------------------------------------------------------------------
# Ejercicio 1: reconocer sin decidir
# ----------------------------------------------------------------------

@pytest.mark.parametrize("p", PROBLEMAS, ids=lambda p: p.clave)
def test_la_variante_agrega_una_sola_transicion(p):
    d, v = p.decididor(), p.variante()
    assert v.transiciones[:-1] == d.transiciones and len(v.transiciones) == len(d.transiciones) + 1
    extra = v.transiciones[-1]
    assert (extra.origen, extra.lee) not in d.delta                     # donde el decididor se detenía
    assert v.estados == d.estados and v.aceptacion == d.aceptacion


@pytest.mark.parametrize("p", PROBLEMAS, ids=lambda p: p.clave)
def test_la_variante_reconoce_el_mismo_lenguaje(p):
    v = p.variante()
    ciclos = 0
    for w in palabras(v.alfabeto, LONGITUD[p.clave] - 1):
        r = v.ejecutar(w, p.cota(len(w)) + 50)
        assert (r.resultado == ACEPTA) == p.pertenece(w), w             # acepta exactamente las de L
        ciclos += r.resultado == INCONCLUSO
    assert ciclos > 0


@pytest.mark.parametrize("p", PROBLEMAS, ids=lambda p: p.clave)
def test_la_variante_no_se_detiene_con_las_cadenas_senaladas(p):
    d, v = p.decididor(), p.variante()
    extra = v.transiciones[-1]
    for w in p.ciclo:
        assert not p.pertenece(w) and d.ejecutar(w).resultado == RECHAZA
        for limite in (100, 1000, 10000):
            r = v.ejecutar(w, limite)
            assert r.resultado == INCONCLUSO and r.pasos == limite
        # Desde que entra en el ciclo, la máquina repite la transición nueva y la cabeza se aleja sin fin.
        cola = list(v.recorrer(w, 300))[-200:]
        assert all(t == extra for t, _ in cola)
        posiciones = [c.posicion for _, c in cola]
        avance = 1 if extra.mueve == "R" else -1
        assert all(b - a == avance for a, b in zip(posiciones, posiciones[1:]))


def test_los_archivos_de_las_maquinas_estan_al_dia():
    for p in PROBLEMAS:
        for m in (p.decididor(), p.variante()):
            assert cargar(CARPETA / f"{m.nombre}.jff") == m
            assert (CARPETA / f"{m.nombre}.txt").read_text(encoding="utf-8") == m.resumen() + "\n"


# ----------------------------------------------------------------------
# Ejercicio 2: mochila
# ----------------------------------------------------------------------

EJEMPLO = Mochila(((12, 4), (2, 2), (1, 1), (1, 2), (4, 10)), 15, 15)


def test_mochila_ejemplo():
    assert codificar_mochila(EJEMPLO) == "1100,100;10,10;1,1;1,10;100,1010#1111#1111"
    assert decodificar_mochila(codificar_mochila(EJEMPLO)) == EJEMPLO
    assert mejor_valor(EJEMPLO) == 15 and decidir_mochila(codificar_mochila(EJEMPLO))
    assert certificado_mochila(EJEMPLO) == (1, 2, 3, 4)
    assert not decidir_mochila(codificar_mochila(Mochila(EJEMPLO.objetos, 15, 16)))


def test_mochila_la_programacion_dinamica_coincide_con_la_busqueda_exhaustiva():
    total = 0
    for pesos in product(range(0, 4), repeat=3):
        for valores in product(range(0, 3), repeat=3):
            for capacidad in range(0, 6):
                m = Mochila(tuple(zip(pesos, valores)), capacidad, 0)
                mejor = mejor_valor(m)
                for cota in (mejor, mejor + 1):
                    cadena = codificar_mochila(Mochila(m.objetos, capacidad, cota))
                    assert decidir_mochila(cadena) == decidir_mochila_exhaustivo(cadena) == (cota <= mejor)
                    total += 1
    assert total == 4 ** 3 * 3 ** 3 * 6 * 2


def test_mochila_el_certificado_se_verifica():
    assert verificar_mochila(EJEMPLO, (1, 2, 3, 4))
    assert not verificar_mochila(EJEMPLO, (0, 4))           # pesa 16 > 15
    assert not verificar_mochila(EJEMPLO, (4,))             # vale 10 < 15
    assert not verificar_mochila(EJEMPLO, (4, 4))           # repite un objeto
    assert not verificar_mochila(EJEMPLO, (7,))             # no existe


@pytest.mark.parametrize("cadena", ["", "#", "1#1", "1,1#1#1#1", "1#1#", "01,1#1#1", "1,1;#1#1", "1,1,1#1#1",
                                    "2,1#1#1", "a#1#1", "1;1#1#1"])
def test_mochila_las_cadenas_mal_formadas_se_rechazan(cadena):
    assert decodificar_mochila(cadena) is None
    assert not decidir_mochila(cadena) and not decidir_mochila_exhaustivo(cadena)


def test_mochila_sin_objetos():
    assert decidir_mochila("#0#0") and decidir_mochila("#101#0") and not decidir_mochila("#101#1")


# ----------------------------------------------------------------------
# Ejercicio 2: jarrones
# ----------------------------------------------------------------------

def test_jarrones_ejemplo():
    acciones, estados = resolver_jarrones(4, 3, 2)
    assert "".join(acciones) == "B<B<" and estados == [(0, 0), (0, 3), (3, 0), (3, 3), (4, 2)]
    assert len(resolver_jarrones(5, 3, 4)[0]) == 6
    assert resolver_jarrones(6, 4, 3) is None               # mcd(6, 4) = 2 no divide a 3


def test_jarrones_la_busqueda_coincide_con_el_criterio_del_maximo_comun_divisor():
    for a in range(1, 10):
        for b in range(1, 10):
            for c in range(0, 11):
                cadena = codificar_jarrones(a, b, c)
                assert decidir_jarrones(cadena) == criterio_jarrones(a, b, c), (a, b, c)


@pytest.mark.parametrize("cadena", ["", "#", "1#1", "#1#1", "1##1", "1#1#1#1", "1#2#1", "11#1#a"])
def test_jarrones_las_cadenas_mal_formadas_se_rechazan(cadena):
    assert not decidir_jarrones(cadena)


def test_jarrones_el_automata_acepta_las_secuencias_que_miden_c():
    aut = automata_jarrones(4, 3, 2)
    assert aut.es_determinista and aut.es_completo and len(aut.estados) == 14
    assert aut.acepta("B<B<") and not aut.acepta("B<B") and not aut.acepta("")
    mas_corta = next(iter(aut.cadenas_aceptadas(4, 1)))
    assert len(mas_corta) == 4                              # ninguna secuencia de menos de 4 acciones mide 2
    for w in palabras(aut.alfabeto, 5):                     # 6⁵ secuencias contra una simulación directa
        x, y = 0, 0
        for s in w:
            t1, t2 = min(x, 3 - y), min(y, 4 - x)
            x, y = {"A": (4, y), "B": (x, 3), "a": (0, y), "b": (x, 0), ">": (x - t1, y + t1),
                    "<": (x + t2, y - t2)}[s]
        assert aut.acepta(w) == (2 in (x, y)), w


# ----------------------------------------------------------------------
# Ejercicio 2: hobbits y ogros
# ----------------------------------------------------------------------

def test_hobbits_la_solucion_mas_corta_tiene_once_viajes():
    acciones, estados = resolver_hobbits(3, 2)
    assert len(acciones) == 11 and estados[0] == (3, 3, "I") and estados[-1] == (0, 0, "D")
    assert es_solucion_hobbits("".join(acciones))
    assert all((h == 0 or h >= o) and (3 - h == 0 or 3 - h >= 3 - o) for h, o, _ in estados)


def test_hobbits_el_automata_acepta_exactamente_las_soluciones():
    aut = automata_hobbits(3)
    assert aut.es_determinista and len(aut.estados) == 16 and aut.aceptacion == {"00D"}
    assert not any(aut.acepta(w) for w in palabras(aut.alfabeto, 6))
    for w in palabras(aut.alfabeto, 7):                     # 5⁷ secuencias
        assert aut.acepta(w) == es_solucion_hobbits(w), w
    # Las soluciones de 11 viajes, siguiendo solo las transiciones que existen: son cuatro.
    nivel = {"": aut.inicial}
    for _ in range(11):
        assert not any(q in aut.aceptacion for q in nivel.values())    # ninguna solución más corta
        nivel = {w + a: p for w, q in nivel.items() for a in aut.alfabeto for p in aut.destinos(q, a)}
    soluciones = [w for w, q in nivel.items() if q in aut.aceptacion]
    assert len(soluciones) == 4 and all(es_solucion_hobbits(w) for w in soluciones)


@pytest.mark.parametrize("n, k, viajes", [(1, 2, 1), (2, 2, 5), (3, 2, 11), (4, 2, None), (4, 3, 9), (5, 3, 11),
                                          (6, 3, None), (6, 4, 9), (3, 1, None)])
def test_hobbits_instancias_con_y_sin_solucion(n, k, viajes):
    r = resolver_hobbits(n, k)
    assert (len(r[0]) if r else None) == viajes
    assert decidir_hobbits(codificar_hobbits(n, k)) == (viajes is not None)


@pytest.mark.parametrize("cadena", ["", "#", "111", "#11", "111#", "111#11#1", "1a1#11"])
def test_hobbits_las_cadenas_mal_formadas_se_rechazan(cadena):
    assert not decidir_hobbits(cadena)


def test_mermaid_dibuja_todos_los_estados_y_transiciones():
    aut = automata_hobbits(3)
    texto = mermaid(aut)
    assert texto.startswith("flowchart LR") and texto.count("-->") == 1 + sum(
        len({p for (o, _), ds in aut.transiciones.items() if o == q for p in ds}) for q in aut.estados)
    assert '((("00D")))' in texto and set(VIAJES) == set(aut.alfabeto)


# ----------------------------------------------------------------------
# Ejercicio 3: compiladores
# ----------------------------------------------------------------------

def test_el_automata_de_identificadores_es_el_minimo():
    aut = automata_identificador()
    assert aut.es_determinista and aut.es_completo
    assert aut.estados == ["inicio", "ident", "error"] and aut.aceptacion == {"ident"}
    assert aut.acepta("l") and aut.acepta("_dl_") and not aut.acepta("") and not aut.acepta("dl")


def test_el_automata_coincide_con_la_expresion_regular_de_python():
    patron = re.compile(ER_IDENTIFICADOR_PRACTICA)
    for w in palabras("aZ_09 -", 5):
        assert es_identificador(w) == bool(patron.fullmatch(w)), w


def test_analizador_lexico():
    assert analizador_lexico("precio + iva * 2") == [("ID", "precio"), ("MAS", "+"), ("ID", "iva"), ("POR", "*"),
                                                     ("NUM", "2")]
    assert analizador_lexico("x1*(_y+42)") == [("ID", "x1"), ("POR", "*"), ("PAR_IZQ", "("), ("ID", "_y"),
                                                ("MAS", "+"), ("NUM", "42"), ("PAR_DER", ")")]
    assert a_terminales(analizador_lexico("x1*(_y+42)")) == "i*(i+i)"
    assert analizador_lexico("12ab") == [("NUM", "12"), ("ID", "ab")]     # lexema más largo, sin contexto
    with pytest.raises(ErrorLexico):
        analizador_lexico("a $ b")


def test_derivacion_de_una_expresion():
    g = gramatica_expresiones()
    pasos = derivacion_izquierda(g, "i+i*i")
    assert [f for f, _ in pasos] == ["E", "E+T", "T+T", "F+T", "i+T", "i+T*F", "i+F*F", "i+i*F", "i+i*i"]
    assert pasos[1][1] == "E → E+T" and pasos[5][1] == "T → T*F"         # el producto queda bajo la suma
    for (forma, _), (siguiente, regla) in zip(pasos, pasos[1:]):          # cada paso aplica la regla anotada
        variable, derecha = regla.split(" → ")
        k = next(i for i, s in enumerate(forma) if s.isupper())
        assert forma[k] == variable and siguiente == forma[:k] + derecha + forma[k + 1:]


def test_la_derivacion_coincide_con_la_pertenencia():
    g = gramatica_expresiones()
    for w in palabras("i+*()", 5):
        assert (derivacion_izquierda(g, w) is not None) == genera(g, w), w


def test_las_dos_primeras_fases():
    fichas, derivacion = compilar_frente("(a + b) * c")
    assert a_terminales(fichas) == "(i+i)*i" and derivacion[-1][0] == "(i+i)*i"
    assert compilar_frente("a + * b")[1] is None            # léxicamente correcta, sintácticamente no
