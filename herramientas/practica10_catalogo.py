"""Práctica 10, Ejercicio 1: máquinas que deciden un lenguaje y variantes que solo lo reconocen.

Los dos problemas salen de la Lista 7 (ejercicios 395 y 406). De cada uno hay:

* el **decididor**: la máquina de la Práctica 8, que se detiene con toda entrada;
* la **variante**: la misma máquina con una transición más, que reconoce el mismo lenguaje
  pero no se detiene con algunas cadenas que no pertenecen a él.

    python herramientas/practica10_catalogo.py      # escribe turing/practica10/*.jff y *.txt
"""

import pathlib
import sys
from dataclasses import dataclass

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from practica8_catalogo import CASOS as CASOS_P8  # noqa: E402
from turing import BLANCO, MaquinaDeTuring, Transicion, guardar  # noqa: E402
from visualizacion import posiciones_rotuladas  # noqa: E402

CARPETA = RAIZ / "turing" / "practica10"


@dataclass
class Problema:
    clave: str              # nombre de los archivos
    origen: str             # la máquina de la Práctica 8 de la que sale
    lenguaje: str
    pregunta: str           # el problema de decisión, en palabras
    aceptadas: list
    rechazadas: list
    limites: str            # por qué esas cadenas son los casos límite
    paso_si: str            # corrida aceptada que se captura
    paso_no: str            # corrida rechazada que se captura
    extra: tuple            # la transición que agrega la variante
    ciclo: list             # cadenas con las que la variante no se detiene
    cota: object            # n -> máximo de pasos del decididor con entradas de longitud n

    def decididor(self) -> MaquinaDeTuring:
        m = CASOS_P8[self.origen].maquina()
        return MaquinaDeTuring(sorted(m.estados), m.alfabeto, m.alfabeto_cinta, BLANCO, m.inicial, m.aceptacion,
                               m.transiciones, self.clave).validar()

    def variante(self) -> MaquinaDeTuring:
        m = self.decididor()
        return MaquinaDeTuring(m.estados, m.alfabeto, m.alfabeto_cinta, BLANCO, m.inicial, m.aceptacion,
                               m.transiciones + [Transicion(*self.extra)], self.clave + "-reconocedor").validar()

    def pertenece(self, w: str) -> bool:
        return CASOS_P8[self.origen].pertenece(w)


PROBLEMAS = [
    Problema(
        "anbncn", "L7-395", "L₁ = {aⁿbⁿcⁿ : n ≥ 0}",
        "Dada w ∈ {a, b, c}*, ¿w está formada por n letras a, luego n letras b y luego n letras c?",
        ["", "abc", "aabbcc", "aaabbbccc", "aaaabbbbcccc"],
        ["a", "c", "ab", "abcc", "aabbc", "acb", "abcabc", "cba"],
        "λ es el caso n = 0 y `abc` el menor caso con n > 0; `a` y `c` son las cadenas más cortas fuera del "
        "lenguaje; `ab`, `abcc` y `aabbc` fallan por una sola letra (falta o sobra); `acb`, `abcabc` y `cba` "
        "tienen las cantidades correctas en un orden incorrecto.",
        "aabbcc", "aabbc",
        ("q1", "B", "q1", "B", "R"), ["a", "aa", "aaa"],
        lambda n: 2 * (n + 1) ** 2),
    Problema(
        "parentesis", "L7-406", "L₂ = {w ∈ {(, )}* : los paréntesis de w están balanceados}",
        "Dada w ∈ {(, )}*, ¿todo prefijo de w tiene al menos tantos «(» como «)» y en total hay los mismos?",
        ["", "()", "()()", "(())", "(()())", "()((()))"],
        ["(", ")", "(()", "())", ")(", "())()", "(()))("],
        "λ es la cadena balanceada más corta y `()` la siguiente; `(` y `)` son las más cortas fuera del "
        "lenguaje; `(()` y `())` fallan por un solo paréntesis; `)(` tiene las mismas cantidades en un orden "
        "incorrecto; `())()` y `(()))(` cierran un paréntesis que no se abrió, a la mitad de la cadena.",
        "(())", "(()",
        ("q1", "B", "q1", "B", "L"), [")", "())", ")("],
        lambda n: 2 * (n + 2) ** 2),
]
POR_CLAVE = {p.clave: p for p in PROBLEMAS}


def definicion(m: MaquinaDeTuring) -> str:
    """La máquina como texto, para capturarla en AUTECH o en cualquier simulador."""
    return m.resumen() + "\n"


def main():
    CARPETA.mkdir(parents=True, exist_ok=True)
    for p in PROBLEMAS:
        for m in (p.decididor(), p.variante()):
            guardar(m, CARPETA / f"{m.nombre}.jff", posiciones_rotuladas(m.esqueleto()))
            (CARPETA / f"{m.nombre}.txt").write_text(definicion(m), encoding="utf-8", newline="\n")
            print("escrito", m.nombre)


if __name__ == "__main__":
    main()
