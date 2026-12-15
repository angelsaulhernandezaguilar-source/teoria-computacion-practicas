"""Práctica 10, Ejercicio 3: los modelos de la teoría dentro de un compilador (sin Flet).

* Análisis léxico: la expresión regular de los identificadores, el AFD mínimo que la
  reconoce y un analizador léxico pequeño que parte una expresión en componentes.
* Análisis sintáctico: la gramática de las expresiones aritméticas y la derivación por
  la izquierda de una cadena.
"""

import string
from collections import deque
from functools import lru_cache

from automata import Automata
from expresiones import de_expresion_a_minimo
from gramaticas import Gramatica, desde_texto

# ----------------------------------------------------------------------
# Análisis léxico
# ----------------------------------------------------------------------

# Sobre el alfabeto de clases {l, d, _}: l es cualquier letra y d cualquier dígito.
ER_IDENTIFICADOR = "(l+_)(l+d+_)*"
# La misma expresión con la notación de las herramientas (POSIX, Python, lex).
ER_IDENTIFICADOR_PRACTICA = "[A-Za-z_][A-Za-z0-9_]*"

LETRAS = string.ascii_letters
DIGITOS = string.digits


def clase(caracter: str) -> str | None:
    """La clase de un carácter: l (letra), d (dígito), _ o None si no puede ir en un identificador."""
    if caracter and caracter in LETRAS:
        return "l"
    if caracter and caracter in DIGITOS:
        return "d"
    return "_" if caracter == "_" else None


@lru_cache(maxsize=1)
def automata_identificador() -> Automata:
    """AFD mínimo y completo de ER_IDENTIFICADOR, con nombres que dicen qué recuerda cada estado."""
    minimo = de_expresion_a_minimo(ER_IDENTIFICADOR, alfabeto=["l", "d", "_"]).minimo
    nombres = {}
    for q in minimo.estados:
        if q == minimo.inicial:
            nombres[q] = "inicio"
        elif q in minimo.aceptacion:
            nombres[q] = "ident"
        else:
            nombres[q] = "error"
    return minimo.renombrar(nombres, "identificador")


def es_identificador(texto: str) -> bool:
    """Ejecuta el AFD sobre las clases de los caracteres de ``texto``."""
    clases = [clase(c) for c in texto]
    return None not in clases and automata_identificador().acepta("".join(clases))


OPERADORES = {"+": "MAS", "*": "POR", "(": "PAR_IZQ", ")": "PAR_DER"}


class ErrorLexico(ValueError):
    pass


def analizador_lexico(fuente: str) -> list[tuple[str, str]]:
    """Parte ``fuente`` en componentes léxicos (tipo, lexema) con la regla del lexema más largo.

    Tipos: ID (identificador), NUM (uno o más dígitos) y los de OPERADORES. Los espacios se
    descartan. Es la simulación de un autómata finito: un solo recorrido de izquierda a derecha.
    """
    fichas, i = [], 0
    while i < len(fuente):
        c = fuente[i]
        if c.isspace():
            i += 1
        elif c in OPERADORES:
            fichas.append((OPERADORES[c], c))
            i += 1
        elif clase(c) in ("l", "_"):
            j = i
            while j < len(fuente) and clase(fuente[j]) is not None:
                j += 1
            fichas.append(("ID", fuente[i:j]))
            i = j
        elif clase(c) == "d":
            j = i
            while j < len(fuente) and clase(fuente[j]) == "d":
                j += 1
            fichas.append(("NUM", fuente[i:j]))
            i = j
        else:
            raise ErrorLexico(f"Carácter inesperado {c!r} en la posición {i + 1}.")
    return fichas


# ----------------------------------------------------------------------
# Análisis sintáctico
# ----------------------------------------------------------------------

# i representa al componente léxico ID (o NUM): el analizador sintáctico no ve caracteres sino componentes.
GRAMATICA_EXPRESIONES = "E → E+T | T; T → T*F | F; F → (E) | i"


def gramatica_expresiones() -> Gramatica:
    return desde_texto(GRAMATICA_EXPRESIONES)


def a_terminales(fichas) -> str:
    """La cadena de terminales de la gramática que corresponde a una lista de componentes léxicos."""
    return "".join("i" if tipo in ("ID", "NUM") else lexema for tipo, lexema in fichas)


def derivacion_izquierda(g: Gramatica, w: str):
    """Una derivación por la izquierda de w: lista de (forma sentencial, producción aplicada), o None.

    Búsqueda en anchura sobre las formas sentenciales. Requiere una gramática sin
    producciones λ: ninguna forma útil mide más que w, así que la búsqueda termina.
    """
    if any(d == "" for _, d in g.producciones):
        raise ValueError("La gramática no debe tener producciones λ.")
    padres, cola = {g.inicial: None}, deque([g.inicial])
    while cola:
        forma = cola.popleft()
        if forma == w:
            pasos = []
            while forma is not None:
                anterior = padres[forma]
                pasos.append((forma, anterior[1] if anterior else ""))
                forma = anterior[0] if anterior else None
            return pasos[::-1]
        k = next((i for i, s in enumerate(forma) if s.isupper()), None)
        if k is None or forma[:k] != w[:k]:
            continue
        for d in g.de(forma[k]):
            nueva = forma[:k] + d + forma[k + 1:]
            if len(nueva) <= len(w) and nueva not in padres:
                padres[nueva] = (forma, f"{forma[k]} → {d}")
                cola.append(nueva)
    return None


def compilar_frente(fuente: str):
    """Las dos primeras fases juntas: componentes léxicos y derivación (None si hay error sintáctico)."""
    fichas = analizador_lexico(fuente)
    return fichas, derivacion_izquierda(gramatica_expresiones(), a_terminales(fichas))
