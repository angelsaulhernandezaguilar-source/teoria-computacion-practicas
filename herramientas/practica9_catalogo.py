"""Práctica 9: los casos con los que se prueban las máquinas que simulan a otras.

* AFD y CADENAS_AFD: el autómata finito y las cadenas con que se prueban las dos máquinas de Turing
  que simulan autómatas finitos (Ejercicio 1).
* SIMULADAS: las máquinas de Turing de la Lista 7 que se codifican y se ejecutan en las máquinas
  universales (Ejercicios 2 y 3), cada una con las mismas cadenas de la Práctica 8.
* CICLO: una máquina que no se detiene, para comprobar que la universal tampoco lo hace.
* EJEMPLOS_RCOPSTEIN: las cuatro entradas del informe de la máquina de rcopstein, con lo que el
  informe dice que debe pasar.

    python herramientas/practica9_catalogo.py      # escribe turing/practica9/
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from automata import Automata  # noqa: E402
from practica8_catalogo import CASOS  # noqa: E402
from turing import desde_definicion, guardar  # noqa: E402
from universal import codificar, codificar_afd, codificar_unaria  # noqa: E402

CARPETA = RAIZ / "turing" / "practica9"

# L = {w ∈ {a, b}* : w termina en ab}
AFD = Automata("ab", ["p0", "p1", "p2"], "p0", ["p2"], [
    ("p0", "a", "p1"), ("p0", "b", "p0"),
    ("p1", "a", "p1"), ("p1", "b", "p2"),
    ("p2", "a", "p1"), ("p2", "b", "p0"),
], "termina-en-ab")
CADENAS_AFD = ["ab", "aab", "bab", "abab", "aaab", "bbab", "", "a", "b", "ba", "abb", "aba"]

SIMULADAS = ["L7-393", "L7-395", "L7-401", "L7-404", "L7-405", "L7-406"]


def maquina(nombre):
    return ciclo() if nombre == "ciclo" else CASOS[nombre].maquina()


def cadenas(nombre) -> list:
    return ["aa"] if nombre == "ciclo" else CASOS[nombre].cadenas


def ciclo():
    """Avanza a la derecha para siempre: no se detiene con ninguna entrada."""
    return desde_definicion("q0, qf", "a", "a, B", "B", "q0", "qf", "q0, a > q0, a, R\nq0, B > q0, B, R", "ciclo")


# (entrada de la máquina universal, cadena de M, lo que el informe dice que ocurre)
EJEMPLOS_RCOPSTEIN = [
    ("01010101001101001001010011101010100", "0001", "se detiene en el estado final"),
    ("010101010011010010010100111010010100", "0101", "se detiene en el estado final"),
    ("01010100100110010101001001100100100100010011101010100", "0001", "se detiene en el estado final"),
    ("010101001001100101010010011001001001000100111010010100", "0101", "la ejecución se interrumpe"),
]
# Una máquina de un solo estado con δ(Q1, 0) = (Q1, 0, R), para ver cuándo acepta esa máquina universal:
# con 00 (M se queda sin transición sobre un blanco), con 01 (sobre un 1) y con la cadena vacía.
PRUEBAS_RCOPSTEIN = [
    ("0101010100" + "111" + "010", "00"),
    ("0101010100" + "111" + "0100", "01"),
    ("0101010100" + "111", ""),
]


def main():
    CARPETA.mkdir(parents=True, exist_ok=True)
    guardar(ciclo(), CARPETA / "ciclo.jff")
    for nombre in SIMULADAS + ["ciclo"]:
        m = maquina(nombre)
        unaria = codificar_unaria(m)
        lineas = [f"# {nombre}: entrada de la máquina universal de una cinta (esquema unario) para cada cadena",
                  f"# ⟨M⟩ = {unaria.codigo}"]
        lineas += [f"{w or 'λ'}\t{unaria.pareja(w)}" for w in cadenas(nombre)]
        (CARPETA / f"{nombre}-unaria.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
        binaria = codificar(m)
        lineas = [f"# {nombre}: ⟨M, w⟩ con la codificación binaria de HMU para cada cadena",
                  f"# ⟨M⟩ = {binaria.codigo}"]
        lineas += [f"{w or 'λ'}\t{binaria.pareja(w)}" for w in cadenas(nombre)]
        (CARPETA / f"{nombre}-binaria.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
        print(nombre, len(unaria.codigo), "símbolos en unario;", len(binaria.codigo), "bits en binario")
    lineas = ["# termina-en-ab: ⟨M, x⟩ del autómata finito para cada cadena"]
    lineas += [f"{w or 'λ'}\t{codificar_afd(AFD, w)}" for w in CADENAS_AFD]
    (CARPETA / "afd-termina-en-ab.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
