"""Práctica 9: una máquina de Turing que simula a otras (src/universal.py).

Se comprueba, sin abrir la interfaz:

* el esquema unario con D y F, que es el de la máquina universal usada en JFLAP: el ejemplo del
  enunciado de esa máquina, la numeración, la ida y vuelta y las entradas mal formadas;
* que las entradas guardadas en evidencias/practica9/jflap/ son las que escribe el software y que lo
  que respondió cada máquina en JFLAP coincide con la simulación directa;
* la máquina universal propia: U.jff es la tabla que construye el software, y dentro de JFLAP da los
  mismos pasos y pasa por las mismas configuraciones;
* la ejecución de una codificación pegada, la transición que se aplica en cada ciclo y el reporte;
* el decididor del ejercicio 461: siempre termina, en a lo más |x| pasos de M.
"""

import csv
import pathlib
from itertools import product

import pytest

from automata import Automata
from practica9_catalogo import (AFD, CADENAS_AFD, CARPETA, EJEMPLOS_RCOPSTEIN, PRUEBAS_RCOPSTEIN, SIMULADAS, cadenas,
                                ciclo, maquina)
from turing import ACEPTA, INCONCLUSO, RECHAZA, cargar, cargar_multicinta, desde_definicion
from universal import (
    ACEPTACION_U,
    RECHAZO_U,
    CodificacionInvalida,
    codificar,
    codificar_afd,
    codificar_unaria,
    comparar,
    comparar_pareja,
    construir_universal,
    decidir_afd,
    decodificar_unaria,
    ejecutar_universal,
    reporte_universal,
    reporte_universal_markdown,
    tabla_reporte_universal,
    transiciones_aplicadas,
)

RAIZ = pathlib.Path(__file__).resolve().parent.parent
JFLAP = RAIZ / "evidencias" / "practica9" / "jflap"
PROPIA = ["L7-404", "L7-406", "L7-393"]
LETRA = {ACEPTA: "A", RECHAZA: "R"}
DE_JFLAP = {"Accept": ACEPTA, "Reject": RECHAZA, "Running": INCONCLUSO}


def tsv(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def cadena(texto):
    return "" if texto == "λ" else texto


def palabras(alfabeto, n):
    for k in range(n + 1):
        for letras in product(alfabeto, repeat=k):
            yield "".join(letras)


def del_enunciado():
    """La máquina de ejemplo del enunciado de la máquina universal de una cinta (w = ab)."""
    return desde_definicion("q5, q2", "a, b", "B, a, b", "B", "q5", "q2", """
        q5, a > q5, b, R
        q5, b > q5, b, L
        q5, B > q2, B, R""", "ejemplo")


# ----------------------------------------------------------------------
# Esquema unario con D y F
# ----------------------------------------------------------------------

def test_el_ejemplo_del_enunciado_de_la_maquina_universal():
    cod = codificar_unaria(del_enunciado())
    assert cod.estados == {"q5": 1, "q2": 2} and cod.simbolos == {"B": 1, "a": 2, "b": 3}
    assert [c for _, c in cod.transiciones] == ["D1011010111011", "D1011101011101", "D10101101011"]
    assert cod.finales == "F11" and cod.codificar_cadena("ab") == "110111"
    assert cod.pareja("ab") == "110111D1011010111011D1011101011101D10101101011F11"
    assert cod.pareja("") == "D1011010111011D1011101011101D10101101011F11"      # w = λ: empieza con D


def test_numeracion_unaria():
    cod = codificar_unaria(maquina("L7-404"))
    assert cod.estados == {"q0": 1, "q1": 2, "q2": 3} and cod.simbolos == {"B": 1, "0": 2, "1": 3}
    assert cod.finales == "F111" and cod.codigo.endswith("F111") and cod.codigo.count("D") == 6
    assert cod.tabla_estados()[1] == ["q0 (inicial)", "1"] and cod.tabla_estados()[3] == ["q2 (aceptación)", "111"]
    assert cod.tabla_simbolos()[1] == ["B (blanco)", "1"]
    assert cod.tabla_transiciones()[2] == ["δ(q0, 1) = (q1, 0, R)", "D10111011011011"]
    sin_finales = codificar_unaria(maquina("L7-402"))
    assert sin_finales.finales == "F" and sin_finales.pareja("").endswith("F")
    with pytest.raises(CodificacionInvalida, match="no pertenece"):
        cod.codificar_cadena("0a")


@pytest.mark.parametrize("nombre", SIMULADAS + ["ciclo"])
def test_ida_y_vuelta_por_el_esquema_unario(nombre):
    m = maquina(nombre)
    cod = codificar_unaria(m)
    for w in cadenas(nombre):
        d, w2 = decodificar_unaria(cod.pareja(w))
        assert len(w2) == len(w) and len(d.transiciones) == len(cod.transiciones)
        assert d.inicial == "q1" and d.blanco == "B"
        assert codificar_unaria(d).pareja(w2) == cod.pareja(w)
        original, copia = m.ejecutar(w, 300), d.ejecutar(w2, 300)
        assert (original.resultado, original.pasos) == (copia.resultado, copia.pasos), w


@pytest.mark.parametrize("texto", ["", "110111", "D101101011F1", "1D1011010111011", "0D1011010111011D10101101011F11",
                                   "D10110101110111F1", "11D1011010111011F1x"])
def test_entradas_unarias_mal_formadas(texto):
    with pytest.raises(CodificacionInvalida):
        decodificar_unaria(texto)


def test_dos_transiciones_para_la_misma_pareja_no_son_una_maquina():
    with pytest.raises(CodificacionInvalida, match="determinista"):
        decodificar_unaria("D1011010111011D101101101011F1")


@pytest.mark.parametrize("nombre", SIMULADAS + ["ciclo"])
def test_los_archivos_de_codigos_son_los_que_escribe_el_software(nombre):
    m = maquina(nombre)
    for sufijo, cod in (("unaria", codificar_unaria(m)), ("binaria", codificar(m))):
        lineas = (CARPETA / f"{nombre}-{sufijo}.txt").read_text(encoding="utf-8").splitlines()
        assert lineas[1] == f"# ⟨M⟩ = {cod.codigo}"
        assert [l.split("\t") for l in lineas[2:]] == [[w or "λ", cod.pareja(w)] for w in cadenas(nombre)]


# ----------------------------------------------------------------------
# La máquina universal de una cinta en JFLAP (Ejercicio 2)
# ----------------------------------------------------------------------

@pytest.mark.parametrize("nombre", SIMULADAS)
def test_la_universal_de_jflap_responde_como_la_simulacion_directa(nombre):
    """Cada entrada es la que escribe el software, y JFLAP dejó A si M acepta y R si M rechaza."""
    m = maquina(nombre)
    cod = codificar_unaria(m)
    carpeta = JFLAP / "lyhng" / nombre
    filas, multiple, corridas = tsv(carpeta / "casos.tsv"), tsv(carpeta / "resultado.tsv"), tsv(carpeta / "corridas.tsv")
    assert [cadena(f["cadena"]) for f in filas] == cadenas(nombre) and len(filas) >= 5
    for f, tabla, corrida in zip(filas, multiple, corridas):
        w = cadena(f["cadena"])
        directa = m.ejecutar(w)
        assert f["entrada"] == cod.pareja(w) == tabla["cadena"] == corrida["cadena"], w
        assert (f["directa"], int(f["pasos"])) == (directa.resultado, directa.pasos), w
        # La universal siempre termina en un estado final; lo que distingue es la letra que deja en la cinta.
        assert tabla["JFLAP"] == corrida["JFLAP"] == "Accept", w
        assert tabla["salida1"] == corrida["salida"] == LETRA[directa.resultado], w
        assert int(corrida["pasos"]) > directa.pasos
    assert (carpeta / "multiple.png").is_file() and (carpeta / "diagrama.png").is_file()


def test_hay_cadenas_aceptadas_y_rechazadas_en_las_pruebas_de_jflap():
    letras = [f["salida"] for n in SIMULADAS for f in tsv(JFLAP / "lyhng" / n / "corridas.tsv")]
    assert letras.count("A") >= 20 and letras.count("R") >= 20 and set(letras) == {"A", "R"}


def test_si_la_maquina_no_se_detiene_la_universal_de_jflap_tampoco():
    carpeta = JFLAP / "lyhng" / "ciclo"
    caso, corrida = tsv(carpeta / "casos.tsv")[0], tsv(carpeta / "corridas.tsv")[0]
    assert caso["entrada"] == codificar_unaria(ciclo()).pareja("aa") and caso["directa"] == INCONCLUSO
    assert ciclo().ejecutar("aa", 5000).resultado == INCONCLUSO
    assert corrida["JFLAP"] == "Running" and int(corrida["pasos"]) == 200_000 and corrida["salida"] not in ("A", "R")


def test_step_de_la_universal_de_jflap():
    """Los recorridos con Step terminan como las corridas: A con la 404 y λ, R con la 401 y λ."""
    for nombre, clave, letra in (("L7-404", "si", "A"), ("L7-401", "no", "R")):
        pasos = tsv(JFLAP / "lyhng" / nombre / f"paso-{clave}.tsv")
        corridas = tsv(JFLAP / "lyhng" / nombre / "corridas.tsv")
        corrida = corridas[0] if clave == "si" else corridas[-1]
        assert len(pasos) == int(corrida["pasos"]) + 1 and corrida["salida"] == letra
        assert pasos[-1]["situacion"] == "acepta" and letra in pasos[-1]["cinta1"]
        assert (JFLAP / "lyhng" / nombre / f"paso-{clave}.png").is_file()


def test_la_maquina_de_cuatro_cintas_no_abre_en_jflap_7_1():
    error = (JFLAP / "rcopstein" / "error.txt").read_text(encoding="utf-8")
    assert "no pudo abrir" in error and "ClassCastException" in error and "TuringMachineBuildingBlocks" in error
    assert not (JFLAP / "rcopstein" / "corridas.tsv").exists()


def test_la_maquina_de_cuatro_cintas_con_estados_en_lugar_de_bloques():
    """Con el formato corregido reproduce su informe, pero acepta solo si M se queda sin transición sobre un blanco."""
    carpeta = JFLAP / "rcopstein-con-estados"
    filas, corridas = tsv(carpeta / "casos.tsv"), tsv(carpeta / "corridas.tsv")
    assert [f["entrada"] for f in filas] == [e for e, _, _ in EJEMPLOS_RCOPSTEIN] + [e for e, _ in PRUEBAS_RCOPSTEIN]
    assert [c["JFLAP"] for c in corridas] == ["Accept", "Accept", "Accept", "Reject", "Accept", "Reject", "Reject"]
    for f, c in zip(filas[:4], corridas[:4]):
        assert (c["JFLAP"] == "Accept") == (f["directa"] == "se detiene en el estado final")


# ----------------------------------------------------------------------
# La máquina universal propia: en el software y dentro de JFLAP
# ----------------------------------------------------------------------

def test_el_archivo_de_la_universal_es_la_tabla_que_construye_el_software():
    u, leida = construir_universal(), cargar_multicinta(RAIZ / "turing" / "universal" / "U.jff")
    assert leida.cintas == 4 and leida.estados == u.estados and leida.inicial == u.inicial == "i0"
    assert leida.aceptacion == {ACEPTACION_U} and set(leida.transiciones) == set(u.transiciones)
    assert RECHAZO_U in u.estados and not any(t.origen in (ACEPTACION_U, RECHAZO_U) for t in u.transiciones)


@pytest.mark.parametrize("nombre", PROPIA)
def test_la_universal_propia_en_jflap_da_los_mismos_pasos(nombre):
    m = maquina(nombre)
    cod = codificar(m)
    carpeta = JFLAP / "propia" / nombre
    filas, corridas = tsv(carpeta / "casos.tsv"), tsv(carpeta / "corridas.tsv")
    assert [cadena(f["cadena"]) for f in filas] == cadenas(nombre)
    for f, c in zip(filas, corridas):
        w = cadena(f["cadena"])
        directa, r = m.ejecutar(w), ejecutar_universal(cod.pareja(w))
        assert f["entrada"] == cod.pareja(w) == c["cadena"], w
        assert DE_JFLAP[c["JFLAP"]] == r.resultado == directa.resultado == f["directa"], w
        assert int(c["pasos"]) == r.pasos_u and r.pasos_m == directa.pasos, w
        assert c["estado"] == r.estado_u == (ACEPTACION_U if directa.resultado == ACEPTA else RECHAZO_U), w
        # Las cintas 2, 3 y 4 al terminar son las que deja el software.
        if r.resultado == ACEPTA:
            assert [c["cinta2"], c["cinta3"], c["cinta4"]] == list(r.final.cintas[1:]), w


def test_cada_paso_de_la_universal_propia_en_jflap():
    """Los 733 pasos de U con ⟨404, 0110⟩ en Input > Step: estado, cintas y cabezas, uno por uno."""
    pareja = codificar(maquina("L7-404")).pareja("0110")
    pasos = tsv(JFLAP / "propia" / "L7-404" / "paso-si.tsv")
    propios = list(construir_universal().recorrer(pareja, 5000))
    assert len(pasos) == len(propios) == 734
    for f, (k, _, c) in zip(pasos, propios):
        assert int(f["paso"]) == k and f["estado"] == c.estado
        for n in range(4):
            cinta, cabeza = f[f"cinta{n + 1}"].replace("□", "B"), int(f[f"cabeza{n + 1}"])
            assert cinta.strip("B") == c.contenido(n), (k, n)
            assert cinta[cabeza] == c.cintas[n][c.cabezas[n]], (k, n)
    assert pasos[-1]["estado"] == ACEPTACION_U and pasos[-1]["situacion"] == "acepta"


def test_una_codificacion_pegada_se_ejecuta_tal_cual():
    """U no necesita el objeto de Python: basta la cadena. La máquina y w se decodifican solo para comparar."""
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
        q3, B > q4, B, R""")
    pareja = codificar(m).pareja("0011")
    c = comparar_pareja(pareja)
    assert c.universal.pareja == pareja and c.universal.resultado == ACEPTA and c.coinciden
    assert c.cadena == "0011" and c.codificacion.maquina.estados == ["q1", "q2", "q3", "q4", "q5"]
    assert c.descripciones_universal[:2] == ["q1 0011", "a q3 011"] and c.universal.pasos_m == 13
    assert comparar_pareja(codificar(m).pareja("001")).universal.resultado == RECHAZA
    with pytest.raises(CodificacionInvalida):
        comparar_pareja("0101012")
    assert comparar(m, "0011", pareja=pareja).coinciden


def test_la_transicion_que_se_aplica_en_cada_ciclo():
    c = comparar(maquina("L7-404"), "0110")
    aplicadas = transiciones_aplicadas(c)
    assert [a and a[0] for a in aplicadas] == [1, 2, 5, 1, 3, None]
    assert aplicadas[1] == (2, "0100100010100") and len(aplicadas) == len(c.universal.ciclos)
    rechazo = comparar(maquina("L7-406"), "(()")
    assert transiciones_aplicadas(rechazo)[-1] is None and rechazo.universal.estado_u == RECHAZO_U


def test_reporte_de_la_universal():
    m = maquina("L7-393")
    comparaciones = reporte_universal(m, ["", "01", "011", "0011"])
    tabla = tabla_reporte_universal(comparaciones)
    assert tabla[0][:2] == ["Cadena", "M directa"] and tabla[0][-1] == "¿Coinciden?"
    assert [f[1] for f in tabla[1:]] == [f[4] for f in tabla[1:]] == ["acepta", "acepta", "rechaza", "acepta"]
    assert [f[2] for f in tabla[1:]] == [f[5] for f in tabla[1:]] == ["1", "7", "7", "19"]
    assert all(f[-1] == "sí" for f in tabla[1:]) and tabla[1][0] == "λ" and tabla[1][3] == "(en blanco)"
    texto = reporte_universal_markdown(m, comparaciones, 2000, 2_000_000)
    assert "Coinciden 4 de 4." in texto and "| 0011 | acepta | 19 | XXXX | acepta | 19 |" in texto
    corto = reporte_universal(ciclo(), ["a"], limite_m=30, limite_u=3000)
    assert tabla_reporte_universal(corto)[1][1] == tabla_reporte_universal(corto)[1][4] == "inconcluso"
    assert corto[0].coinciden


# ----------------------------------------------------------------------
# Ejercicio 1: máquinas que simulan autómatas finitos y el ejercicio 461
# ----------------------------------------------------------------------

def test_codificacion_del_automata_finito():
    assert codificar_afd(AFD, "ab") == "1011" + "D101011D101101" + "D1101011D110110111" + "D11101011D11101101" + "F111"
    assert codificar_afd(AFD, "").startswith("D") and codificar_afd(AFD, "b") == "11" + codificar_afd(AFD, "")
    with pytest.raises(CodificacionInvalida, match="no pertenece"):
        codificar_afd(AFD, "abc")
    afnd = Automata("a", ["s", "t"], "s", ["t"], [("s", "a", "s"), ("s", "a", "t")])
    with pytest.raises(CodificacionInvalida, match="determinista"):
        codificar_afd(afnd, "a")


def test_la_maquina_de_haitrieu_decide_bien_las_doce_cadenas():
    carpeta = JFLAP / "afd-haitrieu"
    filas, multiple, corridas = tsv(carpeta / "casos.tsv"), tsv(carpeta / "resultado.tsv"), tsv(carpeta / "corridas.tsv")
    assert [cadena(f["cadena"]) for f in filas] == CADENAS_AFD
    for f, tabla, corrida in zip(filas, multiple, corridas):
        w = cadena(f["cadena"])
        assert f["entrada"] == codificar_afd(AFD, w) == tabla["cadena"]
        assert f["directa"] == ("acepta" if AFD.acepta(w) else "rechaza")
        assert tabla["salida1"] == corrida["salida"] == ("A" if AFD.acepta(w) else "R"), w
    assert sum(AFD.acepta(w) for w in CADENAS_AFD) == 6


def test_la_maquina_de_kolesnikov_falla_en_jflap_7_1():
    """Se deja constancia: con las mismas entradas, Multiple Run no produce ninguna salida correcta."""
    multiple = tsv(JFLAP / "afd-kolesnikov" / "resultado.tsv")
    assert [f["cadena"] for f in multiple] == [codificar_afd(AFD, w) for w in CADENAS_AFD]
    assert all(f["JFLAP"] == "Reject" and f["salida1"] == "" for f in multiple)
    corridas = tsv(JFLAP / "afd-kolesnikov" / "corridas.tsv")
    correctas = sum(c["JFLAP"] == "Accept" and c["salida"] == ("A" if AFD.acepta(w) else "R")
                    for c, w in zip(corridas, CADENAS_AFD))
    assert correctas < len(CADENAS_AFD)


@pytest.mark.parametrize("w", list(palabras("ab", 6)))
def test_el_decididor_de_afd_siempre_responde_y_en_a_lo_mas_x_pasos(w):
    d = decidir_afd(codificar_afd(AFD, w))
    assert d.pertenece and d.pasos == d.longitud == len(w)          # un AFD completo lee toda la entrada
    assert d.acepta == AFD.acepta(w) and len(d.recorrido) == len(w) + 1 and d.recorrido[0] == 1


def test_el_decididor_con_una_funcion_de_transicion_parcial():
    """Si δ no está definida, M se detiene antes: también se detuvo, y dio menos de |x| pasos."""
    parcial = Automata("ab", ["s", "t"], "s", ["t"], [("s", "a", "t")])
    d = decidir_afd(codificar_afd(parcial, "abba"))
    assert d.pertenece and d.pasos == 1 < d.longitud == 4 and d.acepta is False and "al no tener transición" in d.motivo
    assert decidir_afd(codificar_afd(parcial, "a")).acepta is True
    vacio = decidir_afd("F")                      # un AFD sin transiciones ni estados finales, con x = λ
    assert vacio.pertenece and vacio.pasos == 0 and vacio.acepta is False


@pytest.mark.parametrize("texto,motivo", [
    ("", "no tiene la forma"),
    ("hola", "no tiene la forma"),
    ("1011D101011", "no tiene la forma"),                      # falta F
    ("D10101101011F11", "no tiene la forma"),                  # es una máquina de Turing, no un AFD
    ("1D101011D1010111F1", "no es\ndeterminista".replace("\n", " ")),
])
def test_lo_que_no_es_un_afd_no_pertenece(texto, motivo):
    d = decidir_afd(texto)
    assert not d.pertenece and motivo in d.motivo and d.pasos == 0
