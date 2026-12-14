"""Práctica 8, apartado 2.4: máquinas de Turing (src/turing.py) y máquina universal (src/universal.py).

Se comprueba, sin abrir la interfaz:

* la validación de la definición: símbolos fuera de Γ, blanco dentro de Σ, dos transiciones para la
  misma pareja (estado, símbolo), direcciones y estados desconocidos;
* cada máquina de la Lista 7 contra la definición de su lenguaje o de su función, con todas las
  cadenas cortas, y con las mismas cadenas que se probaron en JFLAP;
* que el software coincide con JFLAP: en el resultado de cada cadena (Multiple Run), en el número de
  pasos y la cinta final, y en la configuración de cada paso (Step), leídos de evidencias/practica8/jflap/;
* la ampliación de la cinta por ambos lados;
* una máquina que nunca se detiene: el resultado es inconcluso, no rechazo;
* la simulación paso a paso (avanzar y retroceder), las descripciones instantáneas y el reporte;
* la importación de .jff (incluido el movimiento S) y las máquinas multicinta;
* la codificación ⟨M, w⟩ y la máquina universal, que debe reproducir cada configuración de M.
"""

import csv
import pathlib
from itertools import product

import pytest

from practica8_catalogo import CASOS, DE_UNA_CINTA, FUNCION, GENERADOR, LENGUAJE, MAQUINAS
from turing import (
    ACEPTA,
    INCONCLUSO,
    RECHAZA,
    Configuracion,
    FormatoDeTuringInvalido,
    MaquinaInvalida,
    Simulacion,
    Transicion,
    TransicionMulticinta,
    cargar,
    cargar_multicinta,
    desde_definicion,
    escribir_jff,
    escribir_jff_multicinta,
    escribir_transiciones,
    leer_jff,
    leer_jff_multicinta,
    leer_transiciones,
    reporte,
    reporte_markdown,
    sin_estacionarios,
    tabla_reporte,
)
from universal import (
    ACEPTACION_U,
    CodificacionInvalida,
    codificar,
    comparar,
    construir_universal,
    decodificar,
    decodificar_cadena,
    ejecutar_universal,
    separar_pareja,
)
from visualizacion import construir_escena_rotulada

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "turing" / "practica8"
JFLAP = RAIZ / "evidencias" / "practica8" / "jflap"
NOMBRES = [c.nombre for c in MAQUINAS]
UNA_CINTA = [c.nombre for c in DE_UNA_CINTA]
DE_JFLAP = {"Accept": ACEPTA, "Reject": RECHAZA, "Running": INCONCLUSO}
# Entradas válidas de las máquinas que calculan una función (las demás deben rechazarse).
VALIDA = {
    "L7-396": lambda w: w != "", "L7-397": lambda w: w != "", "L7-401": lambda w: w != "",
    "L7-405": lambda w: w.count("+") == 1, "L7-407": lambda w: w.count("*") == 1,
}


def palabras(alfabeto, n):
    for k in range(n + 1):
        for letras in product(alfabeto, repeat=k):
            yield "".join(letras)


def tsv(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def cadena(texto):
    return "" if texto == "λ" else texto


def cinta_final(caso, r):
    return r.cintas[caso.salida] if caso.cintas > 1 else r.cinta


def anbn():
    """L = {0ⁿ1ⁿ : n ≥ 1}, la máquina del ejemplo 8.2 de Hopcroft, Motwani y Ullman."""
    return desde_definicion("q0, q1, q2, q3, q4", "0, 1", "0, 1, X, Y, B", "B", "q0", "q4", """
        q0, 0 > q1, X, R
        q0, Y > q3, Y, R
        q1, 0 > q1, 0, R
        q1, Y > q1, Y, R
        q1, 1 > q2, Y, L
        q2, 0 > q2, 0, L
        q2, Y > q2, Y, L
        q2, X > q0, X, R
        q3, Y > q3, Y, R
        q3, B > q4, B, R""", "hmu-8.2")


def ciclo():
    return desde_definicion("q0, qf", "a", "", "B", "q0", "qf", "q0, a > q0, a, R\nq0, B > q0, B, R", "ciclo")


# ----------------------------------------------------------------------
# Definición y validación
# ----------------------------------------------------------------------

def test_formato_de_las_transiciones():
    assert leer_transiciones("q0, a > q1, X, R") == [Transicion("q0", "a", "q1", "X", "R")]
    assert leer_transiciones("q0, a -> q1, X, l\n\n q1 , # → q0 , ( , R ") == [
        Transicion("q0", "a", "q1", "X", "L"), Transicion("q1", "#", "q0", "(", "R")]
    m = anbn()
    assert leer_transiciones(escribir_transiciones(m)) == m.transiciones


@pytest.mark.parametrize("linea", ["q0, a, q1, X, R", "q0 > q1, X, R", "q0, a > q1, X", "q0, a > q1, , R"])
def test_transicion_mal_escrita(linea):
    with pytest.raises(MaquinaInvalida, match="Línea 1"):
        leer_transiciones(linea)


def test_la_septupla_del_ejemplo():
    m = anbn()
    assert m.estados == ["q0", "q1", "q2", "q3", "q4"] and m.inicial == "q0" and m.aceptacion == {"q4"}
    assert m.alfabeto == ["0", "1"] and m.alfabeto_cinta == ["0", "1", "X", "Y", "B"] and m.blanco == "B"
    assert [w for w in palabras("01", 6) if m.acepta(w)] == ["01", "0011", "000111"]


def test_simbolo_fuera_del_alfabeto_de_cinta():
    with pytest.raises(MaquinaInvalida, match="no pertenece al alfabeto de cinta"):
        desde_definicion("", "0", "0, B", "B", "q0", "", "q0, 0 > q0, X, R")
    with pytest.raises(MaquinaInvalida, match="lee 'Z'"):
        desde_definicion("", "0", "0, B", "B", "q0", "", "q0, Z > q0, 0, R")


def test_el_blanco_no_pertenece_al_alfabeto_de_entrada():
    with pytest.raises(MaquinaInvalida, match="no puede pertenecer al alfabeto de entrada"):
        desde_definicion("", "0, B", "0, B", "B", "q0", "", "q0, 0 > q0, 0, R")


def test_el_blanco_pertenece_al_alfabeto_de_cinta_y_sigma_esta_en_gamma():
    with pytest.raises(MaquinaInvalida, match="debe pertenecer al alfabeto de cinta"):
        desde_definicion("", "0", "0", "B", "q0", "", "q0, 0 > q0, 0, R")
    with pytest.raises(MaquinaInvalida, match="Σ ⊆ Γ"):
        desde_definicion("", "0, 1", "0, B", "B", "q0", "", "q0, 0 > q0, 0, R")


def test_dos_transiciones_para_el_mismo_estado_y_simbolo():
    with pytest.raises(MaquinaInvalida, match="Hay dos transiciones para el estado q0 y el símbolo 0"):
        desde_definicion("", "0", "", "B", "q0", "", "q0, 0 > q0, 0, R\nq0, 0 > q1, 0, L")
    # La misma transición escrita dos veces no es un conflicto.
    assert desde_definicion("", "0", "", "B", "q0", "", "q0, 0 > q0, 0, R\nq0, 0 > q0, 0, R")


def test_direccion_estado_y_simbolos_de_un_caracter():
    with pytest.raises(MaquinaInvalida, match="debe ser L o R"):
        desde_definicion("", "0", "", "B", "q0", "", "q0, 0 > q0, 0, S")
    with pytest.raises(MaquinaInvalida, match="no pertenece a Q"):
        desde_definicion("q0", "0", "", "B", "q0", "", "q0, 0 > q1, 0, R")
    with pytest.raises(MaquinaInvalida, match="estado inicial"):
        desde_definicion("q0", "0", "", "B", "p", "", "q0, 0 > q0, 0, R")
    with pytest.raises(MaquinaInvalida, match="estado de aceptación"):
        desde_definicion("q0", "0", "", "B", "q0", "qf", "q0, 0 > q0, 0, R")
    with pytest.raises(MaquinaInvalida, match="un solo carácter"):
        desde_definicion("", "ab", "ab, B", "B", "q0", "", "q0, B > q0, B, R")


def test_gamma_se_deduce_y_el_blanco_de_jflap_se_entiende():
    m = desde_definicion("", "a", "", "", "q0", "qf", "q0, a > q0, X, R\nq0, □ > qf, □, L")
    assert m.blanco == "B" and set(m.alfabeto_cinta) == {"a", "X", "B"}
    assert m.delta[("q0", "B")] == Transicion("q0", "B", "qf", "B", "L")
    otro = desde_definicion("", "a", "", "_", "q0", "qf", "q0, a > q0, a, R\nq0, _ > qf, _, R")
    assert otro.blanco == "_" and otro.ejecutar("aa").config.descripcion("_") == "aa_ qf _"


# ----------------------------------------------------------------------
# Un movimiento, la cinta y las descripciones instantáneas
# ----------------------------------------------------------------------

def test_la_cabeza_empieza_en_el_primer_simbolo():
    m = anbn()
    c = m.configuracion_inicial("0011")
    assert (c.estado, c.cinta, c.cabeza, c.simbolo) == ("q0", "0011", 0, "0")
    assert c.descripcion() == "q0 0011"
    assert m.configuracion_inicial("").descripcion() == "q0 B"


def test_descripciones_instantaneas_del_ejemplo():
    """El recorrido de 0011 en la máquina de HMU (ejemplo 8.2)."""
    sim = Simulacion(anbn(), "0011")
    assert sim.descripciones() == [
        "q0 0011", "X q1 011", "X0 q1 11", "X q2 0Y1", "q2 X0Y1", "X q0 0Y1", "XX q1 Y1", "XXY q1 1",
        "XX q2 YY", "X q2 XYY", "XX q0 YY", "XXY q3 Y", "XXYY q3 B", "XXYYB q4 B"]
    assert sim.resultado == ACEPTA and sim.total == 13


def test_la_descripcion_incluye_los_blancos_hasta_la_cabeza():
    assert Configuracion("q", "BBab", 0).descripcion() == "q BBab"
    assert Configuracion("q", "abBB", 3).descripcion() == "abB q B"
    assert Configuracion("q", "BabB", 2).descripcion() == "a q b"
    assert Configuracion("q", "BabB", 2).contenido() == "ab"


def test_la_cinta_crece_por_la_derecha():
    m = desde_definicion("", "a", "", "B", "q0", "", "q0, a > q0, a, R\nq0, B > q1, a, R\nq1, B > q2, a, R")
    r = m.ejecutar("a")
    assert r.config.cinta == "aaaB" and r.config.cabeza == 3 and r.config.origen == 0 and r.cinta == "aaa"


def test_la_cinta_crece_por_la_izquierda():
    m = desde_definicion("", "a", "", "B", "q0", "", "q0, a > q1, a, L\nq1, B > q2, X, L\nq2, B > q3, Y, L")
    r = m.ejecutar("a")
    assert r.config.cinta == "BYXa" and r.config.cabeza == 0
    assert r.config.origen == 3 and r.config.posicion == -3     # la entrada empezaba tres celdas a la derecha
    assert r.config.descripcion() == "q3 BYXa" and r.cinta == "YXa"


def test_la_cinta_crece_por_ambos_lados_solo_al_visitar():
    """Va y viene alejándose cada vez más: escribe a la derecha y a la izquierda de la entrada."""
    m = desde_definicion("", "a", "", "B", "d", "", """
        d, a > d, a, R
        d, B > i, 1, L
        i, a > i, a, L
        i, 1 > i, 1, L
        i, 0 > i, 0, L
        i, B > d, 0, R
        d, 0 > d, 0, R
        d, 1 > d, 1, R""")
    recorrido = [c for _, c in m.recorrer("a", 40)]
    tramos = [len(c.cinta) for c in recorrido]
    assert tramos == sorted(tramos) and tramos[0] == 1 and tramos[-1] > 6
    # El tramo solo aumenta una celda cuando la cabeza sale de él.
    assert all(b - a in (0, 1) for a, b in zip(tramos, tramos[1:]))
    final = m.ejecutar("a", 40)
    assert final.resultado == INCONCLUSO and set(final.cinta) == {"0", "1", "a"}
    assert final.config.origen >= 3                                   # creció por la izquierda
    assert len(final.config.cinta) - final.config.origen - 1 >= 3     # y por la derecha
    assert final.config.cinta[final.config.origen] == "a"             # la entrada sigue en la celda 0
    # La 399 escribe su contador a la izquierda de la entrada.
    r = CASOS["L7-399"].maquina().ejecutar("11111")
    assert r.cinta == "101" and r.config.posicion < 0


def test_se_detiene_al_entrar_en_un_estado_de_aceptacion():
    m = desde_definicion("", "a", "", "B", "q0", "qf", "q0, a > qf, a, R\nqf, a > q0, a, R")
    r = m.ejecutar("aaa")
    assert r.resultado == ACEPTA and r.pasos == 1 and "aceptación" in r.motivo


def test_rechaza_si_se_detiene_en_un_estado_que_no_es_de_aceptacion():
    r = anbn().ejecutar("001")
    assert r.resultado == RECHAZA and r.config.estado == "q1" and "no está definida" in r.motivo


# ----------------------------------------------------------------------
# Una máquina que nunca se detiene
# ----------------------------------------------------------------------

@pytest.mark.parametrize("limite", [1, 10, 250])
def test_sin_detenerse_el_resultado_es_inconcluso(limite):
    r = ciclo().ejecutar("aa", limite)
    assert r.resultado == INCONCLUSO and r.pasos == limite
    assert r.resultado != RECHAZA and not ciclo().acepta("aa", limite)
    assert f"no se detuvo en {limite} pasos" in r.motivo


def test_el_limite_no_cambia_el_resultado_de_una_maquina_que_se_detiene():
    m = anbn()
    assert m.ejecutar("0011", 13).resultado == ACEPTA
    assert m.ejecutar("0011", 12).resultado == INCONCLUSO   # con menos pasos aún no se sabe
    assert m.ejecutar("0011", 0).pasos == 0


def test_simulacion_inconclusa():
    sim = Simulacion(ciclo(), "a", 7)
    sim.ir_al_final()
    assert sim.inconcluso and sim.veredicto() == "INCONCLUSO" and sim.total == 7
    assert "inconcluso (no es un rechazo)" in sim.explicar()


@pytest.mark.parametrize("nombre", ["L7-402", "L7-403"])
def test_los_generadores_no_se_detienen_y_escriben_las_cadenas_en_orden(nombre):
    caso = CASOS[nombre]
    r = caso.maquina().ejecutar("", 3000)
    assert r.resultado == INCONCLUSO and r.pasos == 3000
    generadas = r.cinta.split("#")[:-1]
    if nombre == "L7-403":
        assert generadas[0] == "" and len(generadas) > 20
    limpias = [g for g in generadas if not set(g) & set("AXY")][:-1]
    assert len(limpias) >= 5 and limpias == caso.esperado(len(limpias))


# ----------------------------------------------------------------------
# Las máquinas de la Lista 7
# ----------------------------------------------------------------------

@pytest.mark.parametrize("nombre", NOMBRES)
def test_el_archivo_jff_es_la_maquina_del_catalogo(nombre):
    caso = CASOS[nombre]
    if caso.cintas == 1:
        assert cargar(CARPETA / f"{nombre}.jff") == caso.maquina()
    else:
        leida, m = cargar_multicinta(CARPETA / f"{nombre}.jff"), caso.maquina()
        assert leida.cintas == m.cintas and leida.estados == m.estados
        assert set(leida.transiciones) == set(m.transiciones) and leida.aceptacion == m.aceptacion


@pytest.mark.parametrize("nombre", [c.nombre for c in MAQUINAS if c.tipo == LENGUAJE])
def test_reconoce_exactamente_su_lenguaje(nombre):
    caso = CASOS[nombre]
    m = caso.maquina()
    for w in palabras(caso.alfabeto, 9 if len(caso.alfabeto) == 2 else 7):
        r = m.ejecutar(w, 5000)
        assert r.resultado != INCONCLUSO, w
        assert (r.resultado == ACEPTA) == bool(caso.pertenece(w)), w


@pytest.mark.parametrize("nombre", [c.nombre for c in MAQUINAS if c.tipo == FUNCION])
def test_calcula_su_funcion(nombre):
    caso = CASOS[nombre]
    m = caso.maquina()
    valida = VALIDA.get(nombre, lambda w: True)
    for w in palabras(caso.alfabeto, 8):
        r = m.ejecutar(w, 20000)
        if not valida(w):
            assert r.resultado == RECHAZA, w
            continue
        assert r.resultado == ACEPTA, w
        esperado = caso.esperado(w)
        if nombre in ("L7-396", "L7-397"):   # los ceros a la izquierda de la entrada se conservan
            assert int(r.cinta, 2) == int(esperado, 2) and len(r.cinta) >= len(w), w
        else:
            assert cinta_final(caso, r) == esperado, w
        if caso.cintas == 1 and nombre != "L7-404" and r.cinta:
            # La cabeza queda sobre el primer símbolo del resultado.
            assert r.config.cinta[r.config.cabeza:].rstrip("B") == r.cinta, w


@pytest.mark.parametrize("nombre", [c.nombre for c in MAQUINAS if c.tipo != GENERADOR])
def test_cadenas_del_catalogo(nombre):
    caso = CASOS[nombre]
    m = caso.maquina()
    assert len(caso.dentro) >= 5
    if caso.tipo == LENGUAJE:
        assert len(caso.fuera) >= 5 and "" in caso.cadenas
    for w in caso.dentro:
        r = m.ejecutar(w)
        assert r.resultado == ACEPTA, w
        if caso.tipo == FUNCION:
            assert cinta_final(caso, r) == caso.esperado(w), w
    for w in caso.fuera:
        assert m.ejecutar(w).resultado == RECHAZA, w
    assert m.ejecutar(caso.paso_si).resultado == ACEPTA
    assert caso.paso_no is None or m.ejecutar(caso.paso_no).resultado == RECHAZA


@pytest.mark.parametrize("nombre", [c.nombre for c in MAQUINAS if c.se_detiene and c.cintas == 1])
def test_se_detiene_con_toda_entrada(nombre):
    """Con cualquier cadena sobre Γ sin el blanco (no solo sobre Σ) la máquina se detiene."""
    caso = CASOS[nombre]
    m = caso.maquina()
    simbolos = [x for x in caso.alfabeto_cinta if x != "B"]
    for w in palabras(simbolos, 5 if len(simbolos) <= 4 else 4):
        assert m.ejecutar(w, 5000).resultado != INCONCLUSO, w


def test_las_quintuplas_del_404_son_las_del_enunciado():
    m = CASOS["L7-404"].maquina()
    quintuplas = {(t.origen, t.lee, t.destino, t.escribe, t.mueve) for t in m.transiciones}
    assert quintuplas == {("q0", "0", "q0", "0", "R"), ("q0", "1", "q1", "0", "R"), ("q0", "B", "q2", "B", "R"),
                          ("q1", "0", "q1", "0", "R"), ("q1", "1", "q0", "1", "R"), ("q1", "B", "q2", "B", "R")}
    assert m.ejecutar("1111").cinta == "0101" and m.ejecutar("111").cinta.count("1") == 1


# ----------------------------------------------------------------------
# Coincidencia con JFLAP
# ----------------------------------------------------------------------

@pytest.mark.parametrize("nombre", [c.nombre for c in DE_UNA_CINTA if c.tipo != GENERADOR])
def test_multiple_run_de_jflap_coincide(nombre):
    """La columna Result de Input > Multiple Run, con las mismas cadenas del catálogo."""
    caso = CASOS[nombre]
    m = caso.maquina()
    filas = tsv(JFLAP / nombre / "resultado.tsv")
    assert [cadena(f["cadena"]) for f in filas] == caso.cadenas
    for f in filas:
        w = cadena(f["cadena"])
        r = m.ejecutar(w)
        assert DE_JFLAP[f["JFLAP"]] == r.resultado, w
        if caso.tipo == FUNCION and nombre != "L7-404" and r.resultado == ACEPTA:
            # Multiple Run (Transducer): la salida es lo que hay de la cabeza al primer blanco.
            assert f["salida1"] == r.cinta, w


@pytest.mark.parametrize("nombre", NOMBRES)
def test_las_corridas_de_jflap_coinciden(nombre):
    """Resultado, número de pasos, estado y cinta final con el simulador de JFLAP."""
    caso = CASOS[nombre]
    m = caso.maquina()
    filas = tsv(JFLAP / nombre / "corridas.tsv")
    assert [cadena(f["cadena"]) for f in filas] == caso.cadenas
    for f in filas:
        w = cadena(f["cadena"])
        r = m.ejecutar(w, caso.pasos if caso.tipo == GENERADOR else 100000)
        cintas = r.cintas if caso.cintas > 1 else [r.cinta]
        assert DE_JFLAP[f["JFLAP"]] == r.resultado, w
        assert int(f["pasos"]) == r.pasos and f["estado"] == r.config.estado, w
        assert [f[f"cinta{k + 1}"].replace("□", "B") for k in range(caso.cintas)] == cintas, w


def _descripciones_de_jflap(ruta, cintas):
    lista = []
    for f in tsv(ruta):
        partes = []
        for k in range(1, cintas + 1):
            cinta, cabeza = f[f"cinta{k}"].replace("□", "B"), int(f[f"cabeza{k}"])
            partes.append(f"{cinta[:cabeza].lstrip('B')} {f['estado']} {cinta[cabeza:].rstrip('B') or 'B'}".strip())
        lista.append(" ; ".join(partes))
    return lista


@pytest.mark.parametrize("nombre", NOMBRES)
def test_las_descripciones_instantaneas_de_step_coinciden(nombre):
    """Cada configuración que muestra Input > Step es la que calcula el software en ese paso."""
    caso = CASOS[nombre]
    m = caso.maquina()
    recorridos = ([("gen", "", caso.pasos)] if caso.tipo == GENERADOR else
                  [(clave, w, 100000) for clave, w in (("si", caso.paso_si), ("no", caso.paso_no)) if w is not None])
    for clave, w, limite in recorridos:
        de_jflap = _descripciones_de_jflap(JFLAP / nombre / f"paso-{clave}.tsv", caso.cintas)
        if caso.cintas == 1:
            propias = Simulacion(m, w, limite).descripciones()
        else:
            propias = [c.descripcion() for _, _, c in m.recorrer(w, limite)]
        assert de_jflap == propias, (clave, w)
        assert (JFLAP / nombre / f"paso-{clave}.png").is_file() and (JFLAP / nombre / "diagrama.png").is_file()


def test_defecto_de_multiple_run_con_varias_cintas():
    """JFLAP 7.1 acepta abab en Multiple Run con la máquina de dos cintas; Step y el software la rechazan."""
    multiple = {cadena(f["cadena"]): f["JFLAP"] for f in tsv(JFLAP / "L7-408" / "resultado.tsv")}
    paso = {cadena(f["cadena"]): f["JFLAP"] for f in tsv(JFLAP / "L7-408" / "corridas.tsv")}
    m = CASOS["L7-408"].maquina()
    assert multiple["abab"] == "Accept" and paso["abab"] == "Reject" and m.ejecutar("abab").resultado == RECHAZA
    assert all(multiple[w] == paso[w] for w in multiple if w != "abab")


# ----------------------------------------------------------------------
# Simulación paso a paso, dibujo y reporte
# ----------------------------------------------------------------------

def test_avanzar_y_retroceder():
    sim = Simulacion(CASOS["L7-393"].maquina(), "10")
    assert sim.actual.indice == 0 and sim.actual.transicion is None and not sim.terminada
    assert sim.veredicto() == "Simulación en curso"
    uno = sim.avanzar()
    assert uno.transicion == Transicion("q0", "1", "q2", "X", "R") and uno.config.descripcion() == "X q2 0"
    sim.avanzar()
    assert sim.retroceder() == uno and sim.i == 1
    sim.reiniciar()
    assert sim.retroceder().indice == 0          # no retrocede antes del inicio
    sim.ir_al_final()
    assert sim.terminada and sim.avanzar().indice == sim.total == 7 and sim.veredicto() == "ACEPTADA"
    assert sim.final.cinta == "XX" and sim.descripciones(1) == ["q0 10", "X q2 0"]


def test_cada_paso_dice_el_estado_la_operacion_y_lo_que_se_resalta():
    sim = Simulacion(CASOS["L7-393"].maquina(), "011")
    assert "Configuración inicial" in sim.explicar()
    c = sim.avanzar()
    assert c.activos == frozenset({"q1"}) and c.usadas == [("q0", "0 / X, R", "q1")]
    assert sim.explicar() == "δ(q0, 0) = (q1, X, R): escribe X sobre 0 y mueve la cabeza a la derecha."
    sim.ir_al_final()
    assert sim.veredicto() == "RECHAZADA" and "no está definida" in sim.explicar()
    filas = sim.tabla()
    assert filas[0] == ["Paso", "Estado", "Descripción instantánea", "Lee", "Escribe", "Mueve"]
    assert filas[1] == ["0", "q0", "q0 011", "—", "—", "—"] and filas[2] == ["1", "q1", "X q1 11", "0", "X", "R"]


def test_simbolos_fuera_del_alfabeto_de_entrada():
    sim = Simulacion(CASOS["L7-393"].maquina(), "0a1")
    assert sim.fuera == ["a"] and sim.resultado == RECHAZA


@pytest.mark.parametrize("nombre", UNA_CINTA)
def test_el_dibujo_rotula_lee_escribe_y_mueve(nombre):
    m = CASOS[nombre].maquina()
    esqueleto = m.esqueleto()
    assert esqueleto.estados == m.estados and esqueleto.inicial == m.inicial
    t = m.transiciones[0]
    assert t.etiqueta == f"{t.lee} / {t.escribe}, {t.mueve}"
    escena = construir_escena_rotulada(esqueleto, usadas=[(t.origen, t.etiqueta, t.destino)])
    assert len(escena.nodos) == len(m.estados)
    rotulos = [s for a in escena.arcos for s in a.simbolos]
    assert sorted(rotulos) == sorted(x.etiqueta for x in m.transiciones)
    marcados = [s for a in escena.arcos for s, usada in a.renglones if usada]
    assert marcados == [t.etiqueta]


def test_tabla_de_transiciones_una_fila_por_estado_y_una_columna_por_simbolo():
    m = anbn()
    tabla = m.tabla_delta()
    assert tabla[0] == ["δ", "0", "1", "X", "Y", "B"] and len(tabla) == 1 + len(m.estados)
    assert tabla[1] == ["→q0", "(q1, X, R)", "—", "—", "(q3, Y, R)", "—"]
    assert tabla[5] == ["*q4", "—", "—", "—", "—", "—"]
    assert "δ(q0, 0) = (q1, X, R)" in m.resumen() and "B = B" in m.resumen()


def test_reporte_de_varias_cadenas():
    m = desde_definicion("", "a, b", "", "B", "q0", "qf", """
        q0, a > q0, a, R
        q0, B > qf, B, L
        q0, b > q1, b, R
        q1, b > q1, b, R
        q1, B > q1, B, R""", "reporte")
    resultados = reporte(m, ["", "aa", "ab", "ba"], limite=50)
    assert [r.resultado for r in resultados] == [ACEPTA, ACEPTA, INCONCLUSO, RECHAZA]
    assert [r.pasos for r in resultados] == [1, 3, 50, 1]
    tabla = tabla_reporte(resultados + reporte(anbn(), ["001"]))
    assert tabla[0] == ["Cadena", "Resultado", "Pasos", "Cinta final", "Estado final"]
    assert tabla[1] == ["λ", "acepta", "1", "(en blanco)", "qf"] and tabla[2][:4] == ["aa", "acepta", "3", "aa"]
    assert tabla[3][:3] == ["ab", "inconcluso", "50"] and tabla[4][:3] == ["ba", "rechaza", "1"]
    assert tabla[5][:4] == ["001", "rechaza", "7", "XXY"]
    texto = reporte_markdown(m, resultados, 50)
    assert "Límite de pasos: 50" in texto and "| ab | inconcluso | 50 |" in texto
    assert "Aceptadas: 2. Rechazadas: 1. Inconclusas: 1." in texto


# ----------------------------------------------------------------------
# Archivos .jff
# ----------------------------------------------------------------------

@pytest.mark.parametrize("nombre", UNA_CINTA)
def test_ida_y_vuelta_por_jff(nombre):
    m = CASOS[nombre].maquina()
    texto = escribir_jff(m)
    assert "<type>turing</type>" in texto and "<read/>" in texto      # el blanco de JFLAP es el elemento vacío
    assert leer_jff(texto) == m


def test_jff_guardado_por_jflap_sin_los_datos_del_software():
    """Un archivo como los que escribe JFLAP: sin Σ ni Γ, con el blanco vacío y con <block> en vez de <state>."""
    texto = """<?xml version="1.0" encoding="UTF-8" standalone="no"?><!--Created with JFLAP 7.1.--><structure>
        <type>turing</type><automaton>
        <block id="0" name="q0"><tag>Machine0</tag><x>50.0</x><y>50.0</y><initial/></block>
        <block id="1" name="q1"><tag>Machine1</tag><x>150.0</x><y>50.0</y><final/></block>
        <transition><from>0</from><to>0</to><read>a</read><write>b</write><move>R</move></transition>
        <transition><from>0</from><to>1</to><read/><write/><move>L</move></transition>
        </automaton></structure>"""
    m = leer_jff(texto, "de-jflap")
    assert m.blanco == "B" and m.alfabeto_cinta == ["a", "b", "B"] and m.alfabeto == ["a", "b"]
    assert m.inicial == "q0" and m.aceptacion == {"q1"}
    r = m.ejecutar("aa")
    assert r.resultado == ACEPTA and r.cinta == "bb"


def test_el_movimiento_s_se_importa_con_un_paso_a_la_derecha_y_otro_a_la_izquierda():
    texto = """<structure><type>turing</type><automaton>
        <state id="0" name="q0"><initial/></state><state id="1" name="q1"><final/></state>
        <transition><from>0</from><to>0</to><read>a</read><write>a</write><move>R</move></transition>
        <transition><from>0</from><to>1</to><read>b</read><write>X</write><move>S</move></transition>
        </automaton></structure>"""
    m = leer_jff(texto)
    assert m.estados == ["q0", "q1", "q1'"] and all(t.mueve in "LR" for t in m.transiciones)
    sim = Simulacion(m, "aab")
    assert sim.resultado == ACEPTA and sim.descripciones()[-3:] == ["aa q0 b", "aaX q1' B", "aa q1 X"]
    estados, trans = sin_estacionarios(["p", "q"], ["0", "B"], [Transicion("p", "0", "q", "1", "S")])
    assert estados == ["p", "q", "q'"]
    assert trans == [Transicion("p", "0", "q'", "1", "R"), Transicion("q'", "0", "q", "0", "L"),
                     Transicion("q'", "B", "q", "B", "L")]


def test_comodines_de_jflap():
    texto = """<structure><type>turing</type><automaton>
        <state id="0" name="q0"><initial/></state><state id="1" name="q1"><final/></state>
        <transition><from>0</from><to>0</to><read>a</read><write>b</write><move>R</move></transition>
        <transition><from>0</from><to>0</to><read>b</read><write>a</write><move>R</move></transition>
        <transition><from>0</from><to>1</to><read>~</read><write>~</write><move>L</move></transition>
        </automaton></structure>"""
    m = leer_jff(texto)
    assert m.delta[("q0", "B")] == Transicion("q0", "B", "q1", "B", "L") and len(m.transiciones) == 3
    assert m.ejecutar("abba").cinta == "baab"


@pytest.mark.parametrize("texto,mensaje", [
    ("<structure><type>pda</type><automaton/></structure>", "tipo 'pda'"),
    ("<structure><type>turing</type><tapes>2</tapes><automaton/></structure>", "2 cintas"),
    ("<structure><type>turing</type><automaton><state id='0' name='q0'/></automaton></structure>", "inicial"),
    ("<automaton/>", "structure"),
    ("esto no es XML", "XML"),
])
def test_archivos_que_no_son_maquinas_de_una_cinta(texto, mensaje):
    with pytest.raises(FormatoDeTuringInvalido, match=mensaje):
        leer_jff(texto)


# ----------------------------------------------------------------------
# Multicinta
# ----------------------------------------------------------------------

def test_multiplicacion_con_tres_cintas():
    m = CASOS["L7-407"].maquina()
    assert m.cintas == 3
    for a in range(5):
        for b in range(5):
            r = m.ejecutar("1" * a + "*" + "1" * b)
            assert r.resultado == ACEPTA and r.cintas == ["1" * a + "*" + "1" * b, "1" * a, "1" * (a * b)]
    for w in ("", "111", "1*1*1", "*1*"):
        assert m.ejecutar(w).resultado == RECHAZA, w


def test_dos_cintas_descripcion_por_cinta():
    m = CASOS["L7-408"].maquina()
    pasos = [c.descripcion() for _, _, c in m.recorrer("aba")]
    assert pasos == ["q0 aba ; q0 B", "a q0 ba ; a q0 B", "ab q1 a ; q1 a", "aba q1 B ; q1 Ba", "aba qf B ; qf Ba"]
    ida = leer_jff_multicinta(escribir_jff_multicinta(m))
    assert ida.cintas == 2 and set(ida.transiciones) == set(m.transiciones)
    assert 'tape="2"' in escribir_jff_multicinta(m) and "<tapes>2</tapes>" in escribir_jff_multicinta(m)


def test_multicinta_que_no_se_detiene_es_inconclusa():
    m = CASOS["L7-408"].maquina()
    m.delta[("q1", ("B", "B"))] = TransicionMulticinta("q1", ("B", "B"), "q1", ("B", "B"), ("R", "S"))
    r = m.ejecutar("aba", 60)
    assert r.resultado == INCONCLUSO and r.pasos == 60


# ----------------------------------------------------------------------
# Codificación y máquina universal (puntaje adicional)
# ----------------------------------------------------------------------

def test_codificacion_del_404():
    cod = codificar(CASOS["L7-404"].maquina())
    assert cod.estados == {"q0": 1, "q2": 2, "q1": 3} and cod.simbolos == {"B": 3, "0": 1, "1": 2}
    # δ(q0, 1) = (q1, 0, R)  →  δ(q1, X2) = (q3, X1, D2)  →  0 1 00 1 000 1 0 1 00
    assert cod.transiciones[1][1] == "0100100010100"
    assert cod.codigo == "11".join(c for _, c in cod.transiciones) and "111" not in cod.codigo
    assert cod.codificar_cadena("0110") == "010010010" and cod.codificar_cadena("") == ""
    assert cod.pareja("01") == cod.codigo + "111" + "0100"
    assert cod.tabla_transiciones()[2] == ["δ(q0, 1) = (q1, 0, R)", "δ(q1, X2) = (q3, X1, D2)", "0100100010100"]


def test_numeracion_con_simbolos_que_no_son_binarios():
    cod = codificar(CASOS["L7-406"].maquina())
    assert cod.simbolos == {"B": 3, "(": 1, ")": 2, "X": 4}
    cod = codificar(CASOS["L7-395"].maquina())
    assert cod.simbolos["B"] == 3 and sorted(cod.simbolos.values()) == [1, 2, 3, 4, 5, 6, 7]
    assert cod.estados["q0"] == 1 and cod.estados["qf"] == 2


@pytest.mark.parametrize("nombre", UNA_CINTA)
def test_decodificar_devuelve_una_maquina_equivalente(nombre):
    caso = CASOS[nombre]
    m = caso.maquina()
    cod = codificar(m)
    d = decodificar(cod.codigo)
    assert len(d.transiciones) == len(m.transiciones) and d.inicial == "q1" and d.aceptacion == {"q2"}
    assert codificar(d).codigo == cod.codigo
    for w in caso.cadenas:
        original, copia = m.ejecutar(w, 400), d.ejecutar(decodificar_cadena(cod.codificar_cadena(w)), 400)
        assert (original.resultado, original.pasos) == (copia.resultado, copia.pasos), w


def test_codigos_mal_formados():
    with pytest.raises(CodificacionInvalida, match="111"):
        separar_pareja("0101010100")
    with pytest.raises(CodificacionInvalida, match="ceros y unos"):
        separar_pareja("01012")
    with pytest.raises(CodificacionInvalida, match="códigos"):
        separar_pareja("0101010111")
    with pytest.raises(CodificacionInvalida, match="bloques"):
        separar_pareja("0101010100" + "111" + "0110")
    with pytest.raises(CodificacionInvalida, match="determinista"):
        decodificar("0101010100" + "11" + "01010010100")
    with pytest.raises(CodificacionInvalida, match="inicial es de aceptación"):
        codificar(desde_definicion("", "a", "", "B", "q0", "q0", "q0, a > q0, a, R"))
    with pytest.raises(CodificacionInvalida, match="no pertenece"):
        codificar(anbn()).codificar_cadena("012")


def test_la_universal_es_una_maquina_de_turing_de_cuatro_cintas():
    u = construir_universal()
    assert u.cintas == 4 and u.alfabeto_cinta == ["0", "1", "B"] and u.aceptacion == {ACEPTACION_U}
    assert not u.errores() and len(u.estados) < 60
    assert construir_universal() is u       # la tabla es fija: se construye una vez


@pytest.mark.parametrize("nombre", UNA_CINTA)
def test_la_universal_reproduce_cada_configuracion(nombre):
    """U con ⟨M, w⟩ acepta, rechaza o no se detiene igual que M con w, y pasa por las mismas configuraciones."""
    caso = CASOS[nombre]
    m = caso.maquina()
    generador = caso.tipo == GENERADOR
    for w in ([""] if generador else [w for w in caso.cadenas if len(w) <= 6]):
        c = comparar(m, w, limite_m=60 if generador else 400, limite_u=40_000 if generador else 400_000)
        assert c.universal.resultado == c.directa.resultado, w
        assert c.coinciden, w
        if c.directa.resultado != INCONCLUSO:
            assert c.universal.pasos_m == c.directa.pasos, w
            assert c.descripciones_universal[-1] == c.descripciones_directas[-1], w
        else:
            assert len(c.descripciones_universal) >= 3, w


def test_la_universal_con_la_maquina_del_libro():
    m = anbn()
    c = comparar(m, "0011")
    assert c.universal.resultado == ACEPTA and c.universal.pasos_m == 13 and c.coinciden
    assert c.descripciones_universal[:3] == ["q0 0011", "X q1 011", "X0 q1 11"]
    assert c.tabla()[1] == ["0", "q0 0011", "q0 0011", str(c.universal.ciclos[0].paso_u), "sí"]
    assert comparar(m, "001").universal.resultado == RECHAZA
    assert comparar(m, "").universal.resultado == RECHAZA
    # Sin los nombres de M, lo que U guarda se lee con los nombres genéricos q1, q2, … y 0, 1, B, a, …
    assert c.universal.final.descripcion() == "aabbB q2 B"


def test_la_universal_no_se_detiene_si_la_maquina_no_se_detiene():
    cod = codificar(ciclo())
    r = ejecutar_universal(cod.pareja("aa"), limite=20_000)
    assert r.resultado == INCONCLUSO and r.pasos_u == 20_000 and r.pasos_m > 10


def test_la_universal_solo_conoce_la_cadena_binaria():
    """Dos máquinas distintas, la misma U: lo único que cambia es la cinta de entrada."""
    pares = codificar(CASOS["L7-406"].maquina())
    iguales = codificar(CASOS["L7-393"].maquina())
    assert ejecutar_universal(pares.pareja("(())")).resultado == ACEPTA
    assert ejecutar_universal(pares.pareja("())")).resultado == RECHAZA
    assert ejecutar_universal(iguales.pareja("0110")).resultado == ACEPTA
    assert ejecutar_universal(iguales.pareja("011")).resultado == RECHAZA
    assert ejecutar_universal("111").resultado == RECHAZA      # una máquina sin transiciones no acepta nada
