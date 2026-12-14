"""Práctica 8, Ejercicio 1: las máquinas de Turing de la Lista 7 (ejercicios 393 a 408).

Cada entrada de MAQUINAS define una máquina con la notación de Hopcroft, Motwani y
Ullman: M = (Q, Σ, Γ, δ, q0, B, F). Las transiciones se escriben como en el software,
«estado, símbolo > estado, símbolo, dirección»; en las multicinta (407 y 408) los
símbolos y los movimientos de cada cinta se separan con «|».

``tipo`` indica qué hace la máquina y, con ello, qué se prueba:

* LENGUAJE: ``dentro`` y ``fuera`` son las cadenas que se prueban en JFLAP y en el
  software, y ``pertenece`` decide la pertenencia con la definición del lenguaje.
* FUNCION: ``dentro`` son entradas válidas y ``fuera`` entradas mal formadas, que la
  máquina debe rechazar; ``esperado`` calcula la cinta que debe quedar.
* GENERADOR: la máquina empieza con la cinta en blanco y no se detiene; ``pasos``
  son los que se ejecutan para ver las primeras cadenas y ``esperado`` da las n
  primeras.

``paso_si`` y ``paso_no`` son las cadenas que se recorren paso a paso.

    python herramientas/practica8_catalogo.py      # escribe turing/practica8/*.jff
"""

import pathlib
import sys
from dataclasses import dataclass, field

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from turing import (  # noqa: E402
    BLANCO,
    MaquinaDeTuring,
    MaquinaMulticinta,
    TransicionMulticinta,
    guardar,
    leer_transiciones,
)
from visualizacion import posiciones_rotuladas  # noqa: E402

CARPETA = RAIZ / "turing" / "practica8"
LENGUAJE, FUNCION, GENERADOR = "lenguaje", "función", "generador"


@dataclass
class Caso:
    nombre: str
    ejercicio: str
    tipo: str
    descripcion: str
    alfabeto: str
    alfabeto_cinta: str
    finales: list
    transiciones: str
    dentro: list
    fuera: list
    paso_si: str
    paso_no: str | None
    idea: str
    cintas: int = 1
    pasos: int = 0                      # solo GENERADOR
    se_detiene: bool = True
    pertenece: object = None            # LENGUAJE: cadena -> bool
    esperado: object = None             # FUNCION: cadena -> cinta; GENERADOR: n -> primeras n cadenas
    salida: int = 0                     # cinta (índice) donde queda el resultado
    notas: list = field(default_factory=list)

    def maquina(self):
        if self.cintas > 1:
            trans = leer_multicinta(self.transiciones)
            return MaquinaMulticinta(_estados(trans), self.cintas, list(self.alfabeto), list(self.alfabeto_cinta),
                                     BLANCO, trans[0].origen, self.finales, trans, self.nombre).validar()
        trans = leer_transiciones(self.transiciones)
        return MaquinaDeTuring(_estados(trans), list(self.alfabeto), list(self.alfabeto_cinta), BLANCO,
                               trans[0].origen, self.finales, trans, self.nombre).validar()

    @property
    def cadenas(self) -> list:
        return self.dentro + self.fuera


def _estados(trans):
    vistos = []
    for t in trans:
        for q in (t.origen, t.destino):
            if q not in vistos:
                vistos.append(q)
    return vistos


def leer_multicinta(texto: str) -> list[TransicionMulticinta]:
    """«q0, 1|B|B > q0, 1|1|B, R|R|S»: un símbolo leído, uno escrito y un movimiento por cinta."""
    lista = []
    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea:
            continue
        izquierda, derecha = linea.split(">")
        origen, lee = [p.strip() for p in izquierda.split(",")]
        destino, escribe, mueve = [p.strip() for p in derecha.split(",")]
        lista.append(TransicionMulticinta(origen, tuple(lee.split("|")), destino, tuple(escribe.split("|")),
                                          tuple(mueve.split("|"))))
    return lista


def _binario(n: int) -> str:
    return bin(n)[2:]


def _producto(w: str):
    a, b = w.split("*")
    return "1" * (len(a) * len(b))


def _alternos(w: str) -> str:
    """Lo que hace la máquina del 404: cambia por 0 los unos que ocupan lugar impar entre los unos."""
    salida, impar = [], True
    for a in w:
        if a == "1":
            salida.append("0" if impar else "1")
            impar = not impar
        else:
            salida.append(a)
    return "".join(salida)


def _balanceada(w: str) -> bool:
    nivel = 0
    for a in w:
        nivel += 1 if a == "(" else -1
        if nivel < 0:
            return False
    return nivel == 0


def _canonico(n: int) -> list[str]:
    """Las primeras n cadenas binarias en orden canónico: λ, 0, 1, 00, 01, …"""
    lista, k = [], 0
    while len(lista) < n:
        lista += [format(i, f"0{k}b") if k else "" for i in range(2 ** k)]
        k += 1
    return lista[:n]


MAQUINAS = [
    Caso("L7-393", "393", LENGUAJE, "L = {w ∈ {0,1}* : w tiene la misma cantidad de 0 que de 1}", "01", "01XB",
         ["qf"], """
            q0, X > q0, X, R
            q0, 0 > q1, X, R
            q0, 1 > q2, X, R
            q0, B > qf, B, R
            q1, 0 > q1, 0, R
            q1, X > q1, X, R
            q1, 1 > q3, X, L
            q2, 1 > q2, 1, R
            q2, X > q2, X, R
            q2, 0 > q3, X, L
            q3, 0 > q3, 0, L
            q3, 1 > q3, 1, L
            q3, X > q3, X, L
            q3, B > q0, B, R""",
         ["", "01", "10", "0011", "0110", "100110"], ["0", "1", "00", "011", "0010", "11010"], "10", "011",
         "Se emparejan los símbolos de dos en dos. En q0 la cabeza avanza sobre las X hasta el primer símbolo sin "
         "marcar y lo marca con X: si era un 0 busca hacia la derecha un 1 (q1) y si era un 1 busca un 0 (q2). Al "
         "encontrar la pareja la marca también y regresa al extremo izquierdo (q3). Si en q0 ya no queda nada sin "
         "marcar (se llega a B), había tantos ceros como unos y se acepta. Si a un símbolo le falta pareja, q1 o q2 "
         "llegan a B, donde δ no está definida, y la máquina se detiene sin aceptar.",
         pertenece=lambda w: w.count("0") == w.count("1")),
    Caso("L7-394", "394", LENGUAJE, "L = {w ∈ {0,1}* : w tiene n ceros y n + 1 unos, n ≥ 0}", "01", "01XB",
         ["qf"], """
            q0, 0 > q0, 0, R
            q0, 1 > q1, X, L
            q1, 0 > q1, 0, L
            q1, B > q2, B, R
            q2, X > q2, X, R
            q2, 0 > q3, X, R
            q2, 1 > q4, X, R
            q2, B > qf, B, R
            q3, 0 > q3, 0, R
            q3, X > q3, X, R
            q3, 1 > q5, X, L
            q4, 1 > q4, 1, R
            q4, X > q4, X, R
            q4, 0 > q5, X, L
            q5, 0 > q5, 0, L
            q5, 1 > q5, 1, L
            q5, X > q5, X, L
            q5, B > q2, B, R""",
         ["1", "011", "101", "110", "01011", "11100"], ["", "0", "01", "11", "0011", "0111", "1101"], "101", "0011",
         "Primero se aparta el 1 que sobra: q0 avanza sobre los ceros hasta el primer 1, lo marca con X y q1 regresa "
         "al inicio. Lo que queda debe tener tantos ceros como unos, y eso se comprueba con la máquina del 393 "
         "(q2 a q5 hacen el papel de q0 a q3). Si la cadena no tiene ningún 1, q0 llega a B y la máquina se detiene "
         "sin aceptar.",
         pertenece=lambda w: w.count("1") == w.count("0") + 1,
         notas=["El enunciado no fija el orden de los símbolos, así que se toma, como en el 393, cualquier cadena "
                "binaria con un 1 más que ceros."]),
    Caso("L7-395", "395", LENGUAJE, "L = {aⁿbⁿcⁿ : n ≥ 0}", "abc", "abcXYZB", ["qf"], """
            q0, a > q1, X, R
            q0, Y > q4, Y, R
            q0, B > qf, B, R
            q1, a > q1, a, R
            q1, Y > q1, Y, R
            q1, b > q2, Y, R
            q2, b > q2, b, R
            q2, Z > q2, Z, R
            q2, c > q3, Z, L
            q3, a > q3, a, L
            q3, b > q3, b, L
            q3, Y > q3, Y, L
            q3, Z > q3, Z, L
            q3, X > q0, X, R
            q4, Y > q4, Y, R
            q4, Z > q5, Z, R
            q5, Z > q5, Z, R
            q5, B > qf, B, R""",
         ["", "abc", "aabbcc", "aaabbbccc", "aaaabbbbcccc"], ["a", "ab", "abcc", "aabbc", "acb", "abcabc", "cba"],
         "abc", "abcc",
         "En cada vuelta se marca una a con X, la primera b con Y y la primera c con Z (q0, q1 y q2), y q3 regresa "
         "hasta la última X. Cuando en q0 ya no quedan a (se lee Y), q4 y q5 comprueban que lo que sigue sean solo "
         "Y y después solo Z hasta el blanco: así no sobran b ni c y el orden es el correcto. Con la cadena vacía "
         "q0 lee B y acepta de inmediato (n = 0).",
         pertenece=lambda w: len(w) % 3 == 0 and w == "a" * (len(w) // 3) + "b" * (len(w) // 3) + "c" * (len(w) // 3),
         notas=["Se toma ℕ = {0, 1, 2, …}, así que λ pertenece al lenguaje."]),
    Caso("L7-396", "396", FUNCION, "f(n) = n + 100₂ (n + 4), con n en binario", "01", "01B", ["qf"], """
            q0, 0 > q0, 0, R
            q0, 1 > q0, 1, R
            q0, B > q1, B, L
            q1, 0 > q2, 0, L
            q1, 1 > q2, 1, L
            q2, 0 > q3, 0, L
            q2, 1 > q3, 1, L
            q2, B > q3, 0, L
            q3, 0 > q4, 1, L
            q3, 1 > q3, 0, L
            q3, B > q4, 1, L
            q4, 0 > q4, 0, L
            q4, 1 > q4, 1, L
            q4, B > qf, B, R""",
         ["0", "1", "11", "100", "111", "1100", "1111"], [""], "1", "",
         "Sumar 100₂ es sumar 1 en el tercer bit contando desde la derecha. q0 lleva la cabeza al final del número; "
         "q1 y q2 pasan sobre los dos bits menos significativos sin cambiarlos (si el número tiene un solo bit, q2 "
         "escribe el 0 que falta). q3 suma 1 con acarreo: un 1 se vuelve 0 y el acarreo sigue a la izquierda; un 0 "
         "o un blanco se vuelve 1 y la suma termina. q4 regresa al primer símbolo del resultado.",
         esperado=lambda w: _binario(int(w, 2) + 4),
         notas=["La cadena vacía no es la representación de ningún número: la máquina se detiene en q1 sin "
                "aceptar."]),
    Caso("L7-397", "397", FUNCION, "f(n) = n + 11₂ (n + 3), con n en binario", "01", "01B", ["qf"], """
            q0, 0 > q0, 0, R
            q0, 1 > q0, 1, R
            q0, B > q1, B, L
            q1, 0 > q2, 1, L
            q1, 1 > q3, 0, L
            q2, 0 > q4, 1, L
            q2, 1 > q5, 0, L
            q2, B > q4, 1, L
            q3, 0 > q5, 0, L
            q3, 1 > q5, 1, L
            q3, B > q5, 0, L
            q4, 0 > q4, 0, L
            q4, 1 > q4, 1, L
            q4, B > qf, B, R
            q5, 0 > q4, 1, L
            q5, 1 > q5, 0, L
            q5, B > q4, 1, L""",
         ["0", "1", "10", "101", "111", "1101"], [""], "1", "",
         "Es la suma binaria con el sumando 11 guardado en los estados. q1 suma el primer 1 al bit menos "
         "significativo: sin acarreo pasa a q2 y con acarreo a q3. q2 y q3 suman el segundo 1 al bit siguiente (q3 "
         "con el acarreo anterior: 1 + 1 + bit). Si aún queda acarreo, q5 lo propaga hacia la izquierda; q4 regresa "
         "al primer símbolo del resultado.",
         esperado=lambda w: _binario(int(w, 2) + 3),
         notas=["La cadena vacía se rechaza, como en el 396."]),
    Caso("L7-398", "398", FUNCION, "f(w) = ww′, con w ∈ {0,1}* y w′ la reversa de w", "01", "01XYB", ["qf"], """
            q0, 0 > q0, 0, R
            q0, 1 > q0, 1, R
            q0, B > q1, B, L
            q1, X > q1, X, L
            q1, Y > q1, Y, L
            q1, 0 > q2, X, R
            q1, 1 > q3, Y, R
            q1, B > q5, B, R
            q2, 0 > q2, 0, R
            q2, 1 > q2, 1, R
            q2, X > q2, X, R
            q2, Y > q2, Y, R
            q2, B > q4, 0, L
            q3, 0 > q3, 0, R
            q3, 1 > q3, 1, R
            q3, X > q3, X, R
            q3, Y > q3, Y, R
            q3, B > q4, 1, L
            q4, 0 > q4, 0, L
            q4, 1 > q4, 1, L
            q4, X > q1, X, L
            q4, Y > q1, Y, L
            q5, X > q5, 0, R
            q5, Y > q5, 1, R
            q5, 0 > q6, 0, L
            q5, 1 > q6, 1, L
            q5, B > q6, B, L
            q6, 0 > q6, 0, L
            q6, 1 > q6, 1, L
            q6, B > qf, B, R""",
         ["", "0", "1", "01", "110", "1011"], [], "01", None,
         "La reversa se escribe a la derecha de w copiando sus símbolos del último al primero. q1 busca hacia la "
         "izquierda el último símbolo de w que no se ha copiado y lo marca (0 con X, 1 con Y); q2 o q3 llevan ese "
         "símbolo hasta el primer blanco de la derecha y lo escriben; q4 regresa sobre las copias hasta las marcas. "
         "Cuando q1 llega al blanco de la izquierda ya se copió todo: q5 devuelve las marcas a 0 y 1 y q6 deja la "
         "cabeza sobre el primer símbolo.",
         esperado=lambda w: w + w[::-1]),
    Caso("L7-399", "399", FUNCION, "Convierte n en unario (1ⁿ) a binario", "1", "10XB", ["qf"], """
            q0, X > q0, X, R
            q0, 1 > q1, X, L
            q0, B > q4, B, L
            q1, X > q1, X, L
            q1, 0 > q3, 1, R
            q1, B > q3, 1, R
            q1, 1 > q2, 0, L
            q2, 1 > q2, 0, L
            q2, 0 > q3, 1, R
            q2, B > q3, 1, R
            q3, 0 > q3, 0, R
            q3, 1 > q3, 1, R
            q3, X > q0, X, R
            q4, X > q4, B, L
            q4, 0 > q5, 0, L
            q4, 1 > q5, 1, L
            q4, B > q5, 0, L
            q5, 0 > q5, 0, L
            q5, 1 > q5, 1, L
            q5, B > qf, B, R""",
         ["", "1", "11", "111", "1111", "11111", "11111111"], [], "11", None,
         "A la izquierda de la entrada se lleva un contador binario. Por cada 1 de la entrada, q0 lo tacha con X y "
         "q1 y q2 suman 1 al contador (q2 propaga el acarreo); q3 regresa a la zona tachada. Las X separan el "
         "contador, que crece hacia la izquierda, de los unos que faltan. Cuando ya no quedan unos, q4 borra las X "
         "y q5 deja la cabeza sobre el primer bit. Con la entrada vacía (n = 0) q4 escribe 0.",
         esperado=lambda w: _binario(len(w)),
         notas=["El contador se escribe en celdas que al inicio estaban en blanco a la izquierda de la entrada: es "
                "un ejemplo de cinta que crece por la izquierda."]),
    Caso("L7-400", "400", FUNCION, "f(w) = wᴿ, con w ∈ {a,b}*", "ab", "abXB", ["qf"], """
            q0, a > q0, a, R
            q0, b > q0, b, R
            q0, B > q1, B, L
            q1, X > q1, X, L
            q1, a > q2, X, R
            q1, b > q3, X, R
            q1, B > q5, B, R
            q2, a > q2, a, R
            q2, b > q2, b, R
            q2, X > q2, X, R
            q2, B > q4, a, L
            q3, a > q3, a, R
            q3, b > q3, b, R
            q3, X > q3, X, R
            q3, B > q4, b, L
            q4, a > q4, a, L
            q4, b > q4, b, L
            q4, X > q1, X, L
            q5, X > q5, B, R
            q5, a > q6, a, L
            q5, b > q6, b, L
            q5, B > qf, B, R
            q6, B > qf, B, R""",
         ["", "a", "ab", "abb", "bbaa", "aabab"], [], "ab", None,
         "Igual que en el 398, la reversa se construye a la derecha tomando los símbolos de w del último al primero, "
         "pero aquí el símbolo copiado se tacha con X porque el original ya no se necesita. q1 busca el último "
         "símbolo sin tachar; q2 (para a) o q3 (para b) lo llevan al final; q4 regresa. Cuando q1 llega al blanco "
         "de la izquierda, q5 borra las X y en la cinta queda solo wᴿ, con la cabeza sobre su primer símbolo.",
         esperado=lambda w: w[::-1]),
    Caso("L7-401", "401", FUNCION, "f(1ⁿ) = n mod 3, con n ≥ 1 en unario; el residuo queda como un dígito", "1",
         "102B", ["qf"], """
            q0, 1 > q1, B, R
            q1, 1 > q2, B, R
            q1, B > q4, 1, L
            q2, 1 > q3, B, R
            q2, B > q4, 2, L
            q3, 1 > q1, B, R
            q3, B > q4, 0, L
            q4, B > qf, B, R""",
         ["1", "11", "111", "1111", "11111", "111111", "1111111"], [""], "1111", "",
         "El residuo se lleva en el estado: después de leer k unos la máquina está en q1, q2 o q3 según k mod 3 sea "
         "1, 2 o 0. Cada 1 leído se borra. Al llegar al blanco se escribe el dígito del residuo y q4 deja la cabeza "
         "sobre él.",
         esperado=lambda w: str(len(w) % 3),
         notas=["El enunciado pide n ≥ 1: con la cadena vacía q0 no tiene transición y la máquina rechaza."]),
    Caso("L7-402", "402", GENERADOR, "Genera L = {a²ⁱ : i ≥ 1}: escribe aa#aaaa#aaaaaa#…", "a", "a#AB", [], """
            q0, a > q0, a, R
            q0, B > q1, a, R
            q1, B > q2, a, R
            q2, B > q3, #, L
            q3, A > q3, A, L
            q3, a > q4, A, R
            q3, # > q6, #, R
            q3, B > q6, B, R
            q4, a > q4, a, R
            q4, A > q4, A, R
            q4, # > q4, #, R
            q4, B > q5, a, L
            q5, a > q5, a, L
            q5, # > q3, #, L
            q6, A > q6, a, R
            q6, # > q0, #, R""",
         [""], [], "", None,
         "La máquina empieza con la cinta en blanco y escribe las cadenas una tras otra, cada una terminada con #. "
         "Cada cadena es la anterior más aa. q0 recorre lo que ya se copió de la cadena nueva y, con q1 y q2, le "
         "agrega aa y el #. Después se copia esa cadena a la derecha: q3 busca, de derecha a izquierda, una a sin "
         "marcar y la marca con A; q4 va al final y escribe una a; q5 regresa. Cuando todas están marcadas, q6 les "
         "quita la marca y se vuelve a q0. No hay estado de aceptación y δ siempre está definida donde se necesita: "
         "la máquina nunca se detiene.",
         pasos=363, se_detiene=False, esperado=lambda n: ["a" * (2 * i) for i in range(1, n + 1)]),
    Caso("L7-403", "403", GENERADOR, "Genera {0,1}* en orden canónico: escribe #0#1#00#01#10#11#…", "01", "01#XYB",
         [], """
            q0, 0 > q0, 0, R
            q0, 1 > q0, 1, R
            q0, B > q1, #, L
            q1, 0 > q1, 0, L
            q1, 1 > q1, 1, L
            q1, # > q2, #, R
            q1, B > q2, B, R
            q2, 0 > q3, X, R
            q2, 1 > q4, Y, R
            q2, # > q6, #, R
            q3, 0 > q3, 0, R
            q3, 1 > q3, 1, R
            q3, # > q3, #, R
            q3, B > q5, 0, L
            q4, 0 > q4, 0, R
            q4, 1 > q4, 1, R
            q4, # > q4, #, R
            q4, B > q5, 1, L
            q5, 0 > q5, 0, L
            q5, 1 > q5, 1, L
            q5, # > q5, #, L
            q5, X > q2, 0, R
            q5, Y > q2, 1, R
            q6, 0 > q6, 0, R
            q6, 1 > q6, 1, R
            q6, B > q7, B, L
            q7, 1 > q7, 0, L
            q7, 0 > q0, 1, R
            q7, # > q8, #, R
            q8, 0 > q8, 0, R
            q8, B > q0, 0, R""",
         [""], [], "", None,
         "Cada cadena termina con #; el primer # termina a λ. La cadena siguiente se obtiene copiando la última y "
         "sumándole 1 como si fuera un número binario. q0 cierra la cadena con # y q1 regresa a su inicio. q2 a q5 "
         "la copian a la derecha, símbolo por símbolo (la marca X o Y indica cuál se está copiando y q5 la quita al "
         "regresar). q6 va al final de la copia y q7 le suma 1: cambia los 1 finales por 0 y el primer 0 por 1. Si "
         "todos eran 1 (o la cadena era λ), q7 llega al # y q8 agrega un 0 al final: se pasa a la primera cadena de "
         "la longitud siguiente. La máquina no tiene estado de aceptación y nunca se detiene.",
         pasos=133, se_detiene=False, esperado=_canonico),
    Caso("L7-404", "404", FUNCION, "Máquina dada: cambia por 0 los unos primero, tercero, quinto, …", "01", "01B",
         ["q2"], """
            q0, 0 > q0, 0, R
            q0, 1 > q1, 0, R
            q0, B > q2, B, R
            q1, 0 > q1, 0, R
            q1, 1 > q0, 1, R
            q1, B > q2, B, R""",
         ["", "1", "11", "111", "0110", "1111", "10101"], [], "0110", None,
         "La máquina ya está dada por sus quíntuplas (estado, símbolo, estado, símbolo, movimiento). Recorre la "
         "entrada una sola vez, de izquierda a derecha, y el estado recuerda la paridad de los unos leídos: en q0 "
         "se ha leído un número par y en q1 uno impar. Un 0 nunca cambia. Un 1 leído en q0 (el primero, el "
         "tercero, …) se sustituye por 0; un 1 leído en q1 (el segundo, el cuarto, …) se deja. Al llegar al blanco "
         "pasa a q2 y se detiene. Así, de una cadena con k unos queda otra de la misma longitud con ⌊k/2⌋ unos: "
         "se conserva uno de cada dos, empezando por el segundo.",
         esperado=_alternos,
         notas=["Las quíntuplas no dicen cuál es F. De q2 no sale ninguna transición, así que la máquina siempre "
                "termina ahí; se toma F = {q2} y entonces acepta toda cadena binaria."]),
    Caso("L7-405", "405", FUNCION, "f(1ᵐ+1ⁿ) = 1ᵐ⁺ⁿ: suma en unario", "1+", "1+B", ["qf"], """
            q0, 1 > q0, 1, R
            q0, + > q1, 1, R
            q1, 1 > q1, 1, R
            q1, B > q2, B, L
            q2, 1 > q3, B, L
            q3, 1 > q3, 1, L
            q3, B > qf, B, R""",
         ["+", "1+", "+1", "1+1", "11+111", "111+1"], ["", "11", "1+1+1"], "1+1", "11",
         "Los sumandos se escriben en unario separados por +. Basta unir los dos bloques: q0 avanza sobre el primer "
         "sumando y cambia el + por 1; q1 avanza hasta el final; q2 borra el último 1 (el que se agregó de más) y "
         "q3 regresa al inicio. Si falta el + o hay más de uno, δ no está definida y la máquina rechaza.",
         esperado=lambda w: w.replace("+", "")),
    Caso("L7-406", "406", LENGUAJE, "L = cadenas de paréntesis balanceados", "()", "()XB", ["qf"], """
            q0, ( > q0, (, R
            q0, X > q0, X, R
            q0, ) > q1, X, L
            q0, B > q2, B, L
            q1, X > q1, X, L
            q1, ( > q0, X, R
            q2, X > q2, X, L
            q2, B > qf, B, R""",
         ["", "()", "()()", "(())", "()((()))", "(()())"], ["(", ")", "(()", "())()", ")(", "(()))("], "()", "())()",
         "q0 busca hacia la derecha el primer «)» y lo marca con X; q1 busca hacia la izquierda el «(» más cercano "
         "sin marcar, que es su pareja, lo marca y se vuelve a q0. Si q1 llega al blanco, ese «)» no tiene pareja y "
         "la máquina se detiene sin aceptar. Cuando q0 llega al blanco de la derecha ya no hay «)»: q2 recorre la "
         "cinta hacia la izquierda y acepta solo si todo son X; si encuentra un «(» sin pareja se detiene sin "
         "aceptar.",
         pertenece=_balanceada),
    Caso("L7-407", "407", FUNCION, "f(1ᵐ*1ⁿ) = 1ᵐⁿ: multiplicación en unario, con tres cintas", "1*", "1*B", ["qf"],
         """
            q0, 1|B|B > q0, 1|1|B, R|R|S
            q0, *|B|B > q1, *|B|B, R|L|S
            q1, 1|1|B > q1, 1|1|1, S|L|R
            q1, 1|B|B > q2, 1|B|B, R|R|S
            q2, 1|1|B > q2, 1|1|1, S|R|R
            q2, 1|B|B > q1, 1|B|B, R|L|S
            q1, B|1|B > qf, B|1|B, S|S|S
            q1, B|B|B > qf, B|B|B, S|S|S
            q2, B|1|B > qf, B|1|B, S|S|S
            q2, B|B|B > qf, B|B|B, S|S|S""",
         ["11*111", "1*1", "*", "111*", "*11", "11*11", "111*11"], ["", "11", "1*1*1", "11**1"], "11*11", "1*1*1",
         "La cinta 1 tiene la entrada 1ᵐ*1ⁿ, la cinta 2 guarda una copia del primer factor y en la cinta 3 se "
         "escribe el producto. q0 copia 1ᵐ a la cinta 2 y, al leer *, deja la cabeza 2 sobre el último 1. Después, "
         "por cada 1 del segundo factor se recorre completa la cinta 2 escribiendo un 1 en la cinta 3 por cada 1 "
         "recorrido: q1 la recorre hacia la izquierda y q2 hacia la derecha, alternando para no tener que regresar. "
         "Cuando una pasada termina (la cabeza 2 llega al blanco) se avanza al siguiente 1 de la cinta 1. Al "
         "acabarse la entrada, en la cinta 3 hay m·n unos. Una entrada sin * (q0 llega al blanco) o con un segundo "
         "* (q1 o q2 leen *) no tiene transición: la máquina se detiene sin aceptar.",
         cintas=3, salida=2, esperado=_producto),
    Caso("L7-408", "408", LENGUAJE, "L = {aⁱbaⁱ : i ≥ 0}, con dos cintas", "ab", "abB", ["qf"], """
            q0, a|B > q0, a|a, R|R
            q0, b|B > q1, b|B, R|L
            q1, a|a > q1, a|a, R|L
            q1, B|B > qf, B|B, S|S""",
         ["b", "aba", "aabaa", "aaabaaa", "aaaabaaaa"], ["", "a", "ab", "ba", "aab", "abaa", "abab", "bb"],
         "aabaa", "abab",
         "q0 copia las a que están antes de la b a la cinta 2. Al leer la b, la cabeza 2 retrocede a la última a "
         "copiada. q1 avanza en la cinta 1 y retrocede en la cinta 2, una a por cada a: si las dos cabezas llegan "
         "al blanco al mismo tiempo, había la misma cantidad de a a cada lado de la b y se acepta. Si alguna se "
         "acaba antes, aparece otra b o falta la b, δ no está definida y la máquina se detiene sin aceptar.",
         cintas=2,
         pertenece=lambda w: w.count("b") == 1 and w.index("b") * 2 + 1 == len(w)),
]
CASOS = {c.nombre: c for c in MAQUINAS}
DE_UNA_CINTA = [c for c in MAQUINAS if c.cintas == 1]


def main():
    CARPETA.mkdir(parents=True, exist_ok=True)
    for caso in MAQUINAS:
        mt = caso.maquina()
        guardar(mt, CARPETA / f"{caso.nombre}.jff", posiciones_rotuladas(mt.esqueleto()))
        print(f"{caso.nombre}: {len(mt.estados)} estados, {len(mt.transiciones)} transiciones, "
              f"{caso.cintas} cinta(s), {caso.tipo}")


if __name__ == "__main__":
    main()
