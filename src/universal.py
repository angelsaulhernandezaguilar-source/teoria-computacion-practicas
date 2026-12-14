"""
Prácticas 8 y 9: codificación de máquinas de Turing y máquina de Turing universal (sin Flet).

**Codificación** (Hopcroft, Motwani y Ullman, 2007, §9.1.2). Para escribir una
máquina M como una cadena binaria se numeran sus componentes:

* los estados son q1, q2, …, qr; q1 es el inicial y q2 el único de aceptación;
* los símbolos de cinta son X1, X2, …, Xs; X1 es 0, X2 es 1 y X3 es el blanco B;
* las direcciones son D1 = L y D2 = R.

La transición δ(qi, Xj) = (qk, Xl, Dm) se escribe 0ⁱ 1 0ʲ 1 0ᵏ 1 0ˡ 1 0ᵐ. El
código ⟨M⟩ es la lista de los códigos de sus transiciones separados por 11, y
la pareja ⟨M, w⟩ es ⟨M⟩ 111 ⟨w⟩.

HMU solo codifica máquinas cuya entrada es binaria y por eso escribe w tal
cual. Aquí Σ puede ser cualquiera, así que cada símbolo Xj de w se escribe
como 0ʲ y los símbolos se separan con 1: ⟨w⟩ = 0^{j1} 1 0^{j2} 1 … 1 0^{jn}.
Si M tiene varios estados de aceptación todos se numeran como q2: como la
máquina se detiene al entrar en cualquiera de ellos, el lenguaje no cambia.

**Máquina universal** U (HMU §9.2.3). U es una máquina de Turing multicinta
con una tabla de transiciones fija (``construir_universal``): no sabe nada de
M salvo lo que lee en su cinta 1. Usa cuatro cintas con alfabeto {0, 1, B}:

1. ⟨M, w⟩, que solo se lee;
2. la parte de la cinta de M que queda a la izquierda de la cabeza;
3. el estado actual de M, como 0ⁱ;
4. la celda que M está leyendo y lo que queda a su derecha.

Las cintas 2 y 4 guardan cada celda de M como 0ʲ1 y funcionan como dos pilas
cuyos topes son las celdas vecinas a la cabeza de M: la celda leída es el
bloque final de la cinta 4. Así, cambiar el símbolo de una celda (cuyo código
puede tener otra longitud) o mover la cabeza de M es quitar un bloque del
final de una cinta y ponerlo al final de la otra, sin recorrer el resto. HMU
guarda la cinta de M en una sola cinta y usa una cinta auxiliar para
recorrerla cuando hace falta espacio; es la misma idea con otro reparto.

En cada ciclo U comprueba si el estado es q2 (y entonces acepta), busca en la
cinta 1 la transición cuyo 0ⁱ1 0ʲ1 coincide con las cintas 3 y 4, sustituye
el estado por 0ᵏ, escribe 0ˡ y mueve la cabeza de M según 0ᵐ. Si ninguna
transición coincide, M se detiene sin aceptar y U hace lo mismo. Si M no se
detiene, U tampoco.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from itertools import product

from turing import (
    ACEPTA,
    DERECHA,
    INCONCLUSO,
    IZQUIERDA,
    QUIETA,
    RECHAZA,
    Configuracion,
    MaquinaDeTuring,
    MaquinaInvalida,
    MaquinaMulticinta,
    Transicion,
    TransicionMulticinta,
)

LIMITE_U = 2_000_000  # pasos de U que se ejecutan como máximo
B = "B"
SIMBOLOS_EXTRA = "abcdefghijklmnopqrstuvwxyzACDEFGHIJKLMNOPQRSTUVWXYZ#$%&@+*=<>()[]{}"


class CodificacionInvalida(ValueError):
    """La cadena no es el código de una máquina de Turing o de una pareja ⟨M, w⟩."""


# ----------------------------------------------------------------------
# Codificación ⟨M⟩ y ⟨M, w⟩
# ----------------------------------------------------------------------

@dataclass
class Codificacion:
    """La numeración de los estados y los símbolos de una máquina y su código binario."""

    maquina: MaquinaDeTuring
    estados: dict      # nombre del estado -> i
    simbolos: dict     # símbolo -> j
    transiciones: list  # (transición, código); las que salen de un estado de aceptación no se codifican

    @property
    def codigo(self) -> str:
        return "11".join(c for _, c in self.transiciones)

    def codificar_cadena(self, w: str) -> str:
        for a in w:
            if a not in self.simbolos:
                raise CodificacionInvalida(f"El símbolo {a!r} no pertenece al alfabeto de cinta de la máquina.")
        return "1".join("0" * self.simbolos[a] for a in w)

    def pareja(self, w: str) -> str:
        """⟨M, w⟩ = ⟨M⟩ 111 ⟨w⟩."""
        return self.codigo + "111" + self.codificar_cadena(w)

    def estado_de(self, i: int) -> str:
        """Un estado de M con el número i (si varios de aceptación comparten el 2, el primero)."""
        for q in self.maquina.estados:
            if self.estados[q] == i:
                return q
        raise CodificacionInvalida(f"Ningún estado tiene el número {i}.")

    def simbolo_de(self, j: int) -> str:
        for x, k in self.simbolos.items():
            if k == j:
                return x
        raise CodificacionInvalida(f"Ningún símbolo tiene el número {j}.")

    def tabla_estados(self) -> list[list[str]]:
        filas = [["Estado de M", "Número", "Código"]]
        for q in self.maquina.estados:
            papel = " (inicial)" if q == self.maquina.inicial else " (aceptación)" if q in self.maquina.aceptacion else ""
            filas.append([q + papel, f"q{self.estados[q]}", "0" * self.estados[q]])
        return filas

    def tabla_simbolos(self) -> list[list[str]]:
        filas = [["Símbolo de M", "Número", "Código"]]
        for x, j in sorted(self.simbolos.items(), key=lambda p: p[1]):
            filas.append([x + (" (blanco)" if x == self.maquina.blanco else ""), f"X{j}", "0" * j])
        return filas

    def tabla_transiciones(self) -> list[list[str]]:
        filas = [["Transición de M", "Con números", "Código"]]
        for t, c in self.transiciones:
            i, j, k, l, m = (len(p) for p in c.split("1"))
            filas.append([str(t), f"δ(q{i}, X{j}) = (q{k}, X{l}, D{m})", c])
        return filas


def codificar(mt: MaquinaDeTuring) -> Codificacion:
    """Numera los estados y los símbolos de ``mt`` y escribe cada transición en binario."""
    mt.validar()
    if mt.inicial in mt.aceptacion:
        raise CodificacionInvalida("El estado inicial es de aceptación: con esta codificación q1 es el inicial y "
                                   "q2 el de aceptación, así que deben ser distintos.")
    estados = {mt.inicial: 1}
    for q in mt.estados:
        if q in mt.aceptacion:
            estados[q] = 2
    siguiente = 3
    for q in mt.estados:
        if q not in estados:
            estados[q] = siguiente
            siguiente += 1
    simbolos = {mt.blanco: 3}
    if "0" in mt.alfabeto_cinta:
        simbolos["0"] = 1
    if "1" in mt.alfabeto_cinta:
        simbolos["1"] = 2
    libres = [j for j in (1, 2) if j not in simbolos.values()]
    siguiente = 4
    for x in mt.alfabeto_cinta:
        if x not in simbolos:
            if libres:
                simbolos[x] = libres.pop(0)
            else:
                simbolos[x] = siguiente
                siguiente += 1
    direcciones = {IZQUIERDA: 1, DERECHA: 2}
    codigos = []
    for t in mt.transiciones:
        if t.origen in mt.aceptacion:
            continue  # de un estado de aceptación no se sigue
        numeros = (estados[t.origen], simbolos[t.lee], estados[t.destino], simbolos[t.escribe], direcciones[t.mueve])
        codigos.append((t, "1".join("0" * n for n in numeros)))
    return Codificacion(mt, estados, simbolos, codigos)


def separar_pareja(pareja: str) -> tuple[str, str]:
    """(⟨M⟩, ⟨w⟩) a partir de ⟨M, w⟩; comprueba la forma de las dos partes."""
    pareja = re.sub(r"\s+", "", pareja or "")
    if re.search(r"[^01]", pareja):
        raise CodificacionInvalida("Una codificación solo tiene ceros y unos.")
    corte = pareja.find("111")
    if corte < 0:
        raise CodificacionInvalida("Falta el separador 111 entre ⟨M⟩ y ⟨w⟩.")
    codigo, w = pareja[:corte], pareja[corte + 3:]
    if codigo and not re.fullmatch(r"0+10+10+10+10{1,2}(110+10+10+10+10{1,2})*", codigo):
        raise CodificacionInvalida("⟨M⟩ debe ser una lista de códigos 0ⁱ10ʲ10ᵏ10ˡ10ᵐ (m = 1 o 2) separados por 11.")
    if w and not re.fullmatch(r"0+(10+)*", w):
        raise CodificacionInvalida("⟨w⟩ debe ser una lista de bloques de ceros separados por un 1.")
    return codigo, w


def nombre_de_simbolo(j: int) -> str:
    """El símbolo que representa a Xj al decodificar: X1 = 0, X2 = 1, X3 = B y después letras."""
    if j <= 3:
        return "01B"[j - 1]
    if j - 4 >= len(SIMBOLOS_EXTRA):
        raise CodificacionInvalida(f"El código usa {j} símbolos de cinta; se admiten hasta {len(SIMBOLOS_EXTRA) + 3}.")
    return SIMBOLOS_EXTRA[j - 4]


def decodificar(codigo: str, nombre: str = "decodificada") -> MaquinaDeTuring:
    """La máquina que describe ⟨M⟩, con estados q1, q2, … y símbolos 0, 1, B, a, b, …

    Los nombres originales no forman parte del código: la máquina que se
    obtiene es la misma salvo por el nombre de sus estados y símbolos.
    """
    codigo, _ = separar_pareja(re.sub(r"\s+", "", codigo or "") + "111")
    trans, estados, simbolos = [], {1, 2}, {1, 2, 3}
    for c in (codigo.split("11") if codigo else []):
        i, j, k, l, m = (len(p) for p in c.split("1"))
        estados |= {i, k}
        simbolos |= {j, l}
        trans.append(Transicion(f"q{i}", nombre_de_simbolo(j), f"q{k}", nombre_de_simbolo(l),
                                IZQUIERDA if m == 1 else DERECHA))
    gamma = [nombre_de_simbolo(j) for j in range(1, max(simbolos) + 1)]
    mt = MaquinaDeTuring([f"q{i}" for i in range(1, max(estados) + 1)], [x for x in gamma if x != B], gamma, B, "q1",
                         ["q2"], trans, nombre)
    errores = mt.errores()
    if errores:
        raise CodificacionInvalida("El código no describe una máquina determinista: " + " ".join(errores))
    return mt


def decodificar_cadena(w: str) -> str:
    return "".join(nombre_de_simbolo(len(bloque)) for bloque in w.split("1")) if w else ""


# ----------------------------------------------------------------------
# La máquina universal U como máquina de Turing de cuatro cintas
# ----------------------------------------------------------------------

ACEPTACION_U, RECHAZO_U, CICLO_U = "acepta", "rechaza", "a0"
GAMMA_U = ("0", "1", B)

# Cada regla: (estado, {cinta: símbolos leídos}, destino, {cinta: (símbolo escrito o None, movimiento)}).
# Las cintas se numeran 1 a 4. Una cinta que no aparece se lee con cualquier símbolo, no se modifica y no se mueve.
_REGLAS = [
    # Preparación: se copia ⟨w⟩ a la cinta 4 de derecha a izquierda (el primer símbolo de w queda al final,
    # que es el tope) y se escribe q1 = 0 en la cinta 3.
    ("i0", {1: "01"}, "i0", {1: (None, "R")}),
    ("i0", {1: B}, "i1", {1: (None, "L")}),
    ("i1", {1: "1"}, "i4", {}),
    ("i1", {1: "0"}, "w0", {}),
    ("w0", {1: "0"}, "w0", {1: (None, "L"), 4: ("0", "R")}),
    ("w0", {1: "1"}, "w1", {1: (None, "L"), 4: ("1", "R")}),
    ("w1", {1: "0"}, "w0", {1: (None, "L"), 4: ("0", "R")}),
    ("w1", {1: "1"}, "i4", {}),
    ("i4", {1: "01"}, "i4", {1: (None, "L")}),
    ("i4", {1: B}, "a0", {1: (None, "R"), 3: ("0", "S")}),
    # a: ¿el estado de M es q2 (00)? Entonces U acepta.
    ("a0", {3: "0"}, "a1", {3: (None, "R")}),
    ("a1", {3: B}, "b0", {3: (None, "L")}),
    ("a1", {3: "0"}, "a2", {3: (None, "R")}),
    ("a2", {3: B}, ACEPTACION_U, {}),
    ("a2", {3: "0"}, "a3", {3: (None, "L")}),
    ("a3", {3: "0"}, "a3", {3: (None, "L")}),
    ("a3", {3: B}, "b0", {3: (None, "R")}),
    # b: si la cinta 4 está vacía, la cabeza de M está sobre un blanco nuevo: se escribe 0001.
    ("b0", {}, "b1", {4: (None, "L")}),
    ("b1", {4: "1"}, "c0", {4: (None, "R")}),
    ("b1", {4: B}, "b2", {4: (None, "R")}),
    ("b2", {}, "b3", {4: ("0", "R")}),
    ("b3", {}, "b4", {4: ("0", "R")}),
    ("b4", {}, "b5", {4: ("0", "R")}),
    ("b5", {}, "c0", {4: ("1", "R")}),
    # c: se compara 0^i del código con el estado (cinta 3).
    ("c0", {1: "0", 3: "0"}, "c0", {1: (None, "R"), 3: (None, "R")}),
    ("c0", {1: "1", 3: B}, "d0", {1: (None, "R")}),
    ("c0", {1: "0", 3: B}, "t0", {}),
    ("c0", {1: "1", 3: "0"}, "t0", {}),
    # d: se compara 0^j del código con la celda leída (último bloque de la cinta 4, de derecha a izquierda).
    ("d0", {}, "d1", {4: (None, "L")}),
    ("d1", {}, "d2", {4: (None, "L")}),
    ("d2", {1: "0", 4: "0"}, "d2", {1: (None, "R"), 4: (None, "L")}),
    ("d2", {1: "1", 4: "1" + B}, "e0", {}),
    ("d2", {1: "0", 4: "1" + B}, "u0", {}),
    ("d2", {1: "1", 4: "0"}, "u0", {}),
    # u, t, v: la transición no coincide. Se devuelven las cabezas 4 y 3 a su lugar y se avanza en la cinta 1
    # hasta el siguiente código (después de 11). Si lo que sigue es 111, M no tiene transición: U rechaza.
    ("u0", {}, "u1", {4: (None, "R")}),
    ("u1", {4: "01"}, "u1", {4: (None, "R")}),
    ("u1", {4: B}, "t0", {}),
    ("t0", {3: B}, "t1", {3: (None, "L")}),
    ("t0", {3: "0"}, "t1", {}),
    ("t1", {3: "0"}, "t1", {3: (None, "L")}),
    ("t1", {3: B}, "v0", {3: (None, "R")}),
    ("v0", {1: "0"}, "v0", {1: (None, "R")}),
    ("v0", {1: "1"}, "v1", {1: (None, "R")}),
    ("v1", {1: "0"}, "v0", {1: (None, "R")}),
    ("v1", {1: "1"}, "v2", {1: (None, "R")}),
    ("v2", {1: "0"}, "c0", {}),
    ("v2", {1: "1"}, RECHAZO_U, {}),
    # e: la transición coincide. Se borra de la cinta 4 el bloque de la celda leída.
    ("e0", {}, "e1", {4: (None, "R")}),
    ("e1", {4: "0"}, "e1", {4: (None, "R")}),
    ("e1", {4: "1"}, "e2", {4: (B, "L")}),
    ("e2", {4: "0"}, "e2", {4: (B, "L")}),
    ("e2", {4: "1" + B}, "f0", {4: (None, "R")}),
    # f: el estado nuevo. Se borra la cinta 3 y se copia 0^k.
    ("f0", {}, "f1", {1: (None, "R"), 3: (None, "L")}),
    ("f1", {3: "0"}, "f1", {3: (B, "L")}),
    ("f1", {3: B}, "f2", {3: (None, "R")}),
    ("f2", {1: "0"}, "f2", {1: (None, "R"), 3: ("0", "R")}),
    ("f2", {1: "1"}, "f3", {1: (None, "R"), 3: (None, "L")}),
    ("f3", {3: "0"}, "f3", {3: (None, "L")}),
    ("f3", {3: B}, "g0", {3: (None, "R")}),
    # g: el símbolo que M escribe. Se agrega 0^l 1 al final de la cinta 4 y se lee la dirección 0^m.
    ("g0", {1: "0"}, "g0", {1: (None, "R"), 4: ("0", "R")}),
    ("g0", {1: "1"}, "g1", {1: (None, "R"), 4: ("1", "R")}),
    ("g1", {}, "g2", {1: (None, "R")}),
    ("g2", {1: "0"}, "h0", {}),
    ("g2", {1: "1" + B}, "k0", {}),
    # h: M se mueve a la derecha. La celda recién escrita pasa del final de la cinta 4 al final de la cinta 2.
    ("h0", {}, "h1", {4: (None, "L")}),
    ("h1", {}, "h2", {4: (B, "L")}),
    ("h2", {4: "0"}, "h2", {4: (B, "L"), 2: ("0", "R")}),
    ("h2", {4: "1" + B}, "z0", {4: (None, "R"), 2: ("1", "R")}),
    # k: M se mueve a la izquierda. La última celda de la cinta 2 pasa al final de la cinta 4; si la cinta 2 está
    # vacía, a la izquierda hay un blanco nuevo (0001).
    ("k0", {}, "k1", {2: (None, "L")}),
    ("k1", {2: "1"}, "k2", {2: (B, "L")}),
    ("k1", {2: B}, "k3", {2: (None, "R")}),
    ("k2", {2: "0"}, "k2", {2: (B, "L"), 4: ("0", "R")}),
    ("k2", {2: "1" + B}, "z0", {2: (None, "R"), 4: ("1", "R")}),
    ("k3", {}, "k4", {4: ("0", "R")}),
    ("k4", {}, "k5", {4: ("0", "R")}),
    ("k5", {}, "k6", {4: ("0", "R")}),
    ("k6", {}, "z0", {4: ("1", "R")}),
    # z: la cabeza 1 regresa al inicio de ⟨M⟩ y empieza otro ciclo.
    ("z0", {1: "01"}, "z0", {1: (None, "L")}),
    ("z0", {1: B}, CICLO_U, {1: (None, "R")}),
]

FASES_U = {
    "i": "preparación: recorre ⟨M, w⟩", "w": "preparación: copia ⟨w⟩ a la cinta 4",
    "a": "¿el estado de M es q2?", "b": "¿hay celda bajo la cabeza de M?",
    "c": "compara el estado con el código", "d": "compara el símbolo con el código",
    "u": "no coincide: regresa la cabeza 4", "t": "no coincide: regresa la cabeza 3",
    "v": "no coincide: avanza al código siguiente", "e": "coincide: quita la celda leída",
    "f": "escribe el estado nuevo", "g": "escribe el símbolo nuevo y lee la dirección",
    "h": "mueve la cabeza de M a la derecha", "k": "mueve la cabeza de M a la izquierda",
    "z": "regresa al inicio de ⟨M⟩",
}

_universal = None


def construir_universal() -> MaquinaMulticinta:
    """La máquina universal U: cuatro cintas, alfabeto {0, 1, B} y una tabla de transiciones fija."""
    global _universal
    if _universal is not None:
        return _universal
    estados, trans = [], {}
    for origen, lee, destino, hace in _REGLAS:
        for q in (origen, destino):
            if q not in estados:
                estados.append(q)
        for leidos in product(*(lee.get(k, GAMMA_U) for k in (1, 2, 3, 4))):
            escribe = tuple(hace.get(k, (None, QUIETA))[0] or leidos[k - 1] for k in (1, 2, 3, 4))
            mueve = tuple(hace.get(k, (None, QUIETA))[1] for k in (1, 2, 3, 4))
            t = TransicionMulticinta(origen, leidos, destino, escribe, mueve)
            if trans.setdefault((origen, leidos), t) != t:
                raise MaquinaInvalida(f"Reglas de U en conflicto en {origen} con {leidos}.")
    _universal = MaquinaMulticinta(estados, 4, ["0", "1"], list(GAMMA_U), B, "i0", [ACEPTACION_U],
                                   list(trans.values()), "U").validar()
    return _universal


def reglas_universal() -> list[list[str]]:
    """Las reglas de U en forma compacta, para el documento (una cinta sin mención no se toca)."""
    filas = [["Estado", "Lee", "Pasa a", "Hace"]]
    for origen, lee, destino, hace in _REGLAS:
        leido = ", ".join(f"cinta {k}: {' o '.join(lee[k])}" for k in sorted(lee)) or "cualquier cosa"
        partes = []
        for k in sorted(hace):
            escribe, mueve = hace[k]
            partes.append(f"cinta {k}: " + (f"escribe {escribe}, " if escribe else "") + mueve)
        filas.append([origen, leido, destino, "; ".join(partes) or "nada"])
    return filas


@dataclass(frozen=True)
class EstadoSimulado:
    """Lo que U tiene guardado de M al empezar un ciclo: estado, celdas y cabeza, todo en números."""

    paso_u: int       # pasos de U ejecutados hasta este momento
    estado: int       # i de qi
    izquierda: tuple  # números de los símbolos a la izquierda de la cabeza
    derecha: tuple    # la celda leída y las que siguen a la derecha
    cintas: tuple     # contenido de las cuatro cintas de U

    def configuracion(self, cod: Codificacion | None = None) -> Configuracion:
        """La configuración de M, con sus nombres si se da la codificación (si no, q1, q2, … y 0, 1, B, a, …)."""
        simbolo = cod.simbolo_de if cod else nombre_de_simbolo
        blanco = cod.maquina.blanco if cod else B
        derecha = "".join(simbolo(j) for j in self.derecha) or blanco
        izquierda = "".join(simbolo(j) for j in self.izquierda)
        estado = cod.estado_de(self.estado) if cod else f"q{self.estado}"
        return Configuracion(estado, izquierda + derecha, len(izquierda))

    def descripcion(self, cod: Codificacion | None = None) -> str:
        return self.configuracion(cod).descripcion(cod.maquina.blanco if cod else B)


@dataclass
class ResultadoUniversal:
    pareja: str
    resultado: str             # ACEPTA, RECHAZA o INCONCLUSO (de U, que es el de M)
    pasos_u: int               # pasos que dio U
    ciclos: list               # un EstadoSimulado por cada configuración de M
    estado_u: str              # estado en el que quedó U

    @property
    def pasos_m(self) -> int:
        """Pasos de M simulados (transiciones de M que U aplicó)."""
        return len(self.ciclos) - 1

    @property
    def final(self) -> EstadoSimulado:
        return self.ciclos[-1]


def _bloques(cinta: str) -> tuple:
    return tuple(len(b) for b in cinta.strip(B).split("1")[:-1]) if cinta.strip(B) else ()


def ejecutar_universal(pareja: str, limite: int = LIMITE_U) -> ResultadoUniversal:
    """Ejecuta U con ⟨M, w⟩ en su cinta 1 y devuelve lo que U fue guardando de M en cada ciclo."""
    codigo, w = separar_pareja(pareja)
    u = construir_universal()
    ciclos, paso, c = [], 0, None
    for paso, _, c in u.recorrer(codigo + "111" + w, limite, en={CICLO_U}):
        if c.estado == CICLO_U:
            ciclos.append(_simulado(paso, c))
    if c.estado == ACEPTACION_U:
        resultado = ACEPTA
    elif c.estado == RECHAZO_U:
        resultado = RECHAZA
    else:
        leidos = tuple(cinta[cabeza] for cinta, cabeza in zip(c.cintas, c.cabezas))
        resultado = INCONCLUSO if (c.estado, leidos) in u.delta else RECHAZA
    return ResultadoUniversal(codigo + "111" + w, resultado, paso, ciclos, c.estado)


def _simulado(paso: int, c) -> EstadoSimulado:
    cintas = tuple(c.contenido(k, B) for k in range(4))
    return EstadoSimulado(paso, len(cintas[2]), _bloques(cintas[1]), _bloques(cintas[3])[::-1], cintas)


# ----------------------------------------------------------------------
# Comparación con la simulación directa
# ----------------------------------------------------------------------

@dataclass
class Comparacion:
    """La misma cadena ejecutada directamente en M y por U a partir de ⟨M, w⟩."""

    codificacion: Codificacion
    cadena: str
    directa: object            # turing.Resultado
    universal: ResultadoUniversal
    descripciones_directas: list
    descripciones_universal: list

    @property
    def coinciden(self) -> bool:
        """Mismo resultado y mismas descripciones instantáneas (si M no se detuvo, las del tramo común)."""
        a, b = self.descripciones_directas, self.descripciones_universal
        if self.directa.resultado != self.universal.resultado:
            return False
        if self.directa.resultado != INCONCLUSO and len(a) != len(b):
            return False
        return all(x == y for x, y in zip(a, b))

    def tabla(self, maximo: int = 200) -> list[list[str]]:
        filas = [["Paso de M", "M directa", "U (decodificado de sus cintas)", "Pasos de U", "¿Igual?"]]
        n = max(len(self.descripciones_directas), len(self.descripciones_universal))
        for k in range(min(n, maximo)):
            a = self.descripciones_directas[k] if k < len(self.descripciones_directas) else "—"
            b = self.descripciones_universal[k] if k < len(self.descripciones_universal) else "—"
            pasos = str(self.universal.ciclos[k].paso_u) if k < len(self.universal.ciclos) else "—"
            filas.append([str(k), a, b, pasos, "sí" if a == b else "no"])
        return filas


def comparar(mt: MaquinaDeTuring, cadena: str, limite_m: int = 2000, limite_u: int = LIMITE_U,
             pareja: str | None = None) -> Comparacion:
    """Ejecuta ``cadena`` en ``mt`` y ⟨mt, cadena⟩ en U, y empareja las descripciones instantáneas.

    Con ``pareja`` se ejecuta en U esa cadena tal cual (debe ser una codificación de ``mt`` y ``cadena``),
    en lugar de la que escribiría ``codificar``.

    Las de U se obtienen decodificando sus cintas 2, 3 y 4 al inicio de cada
    ciclo y traduciendo los números a los nombres de ``mt``. Como los estados
    de aceptación comparten el número 2, se comparan con ese nombre.
    """
    cod = codificar(mt)
    recorrido = [c for _, c in mt.recorrer(cadena, limite_m)]
    directa = mt.ejecutar(cadena, limite_m)
    universal = ejecutar_universal(pareja if pareja is not None else cod.pareja(cadena), limite_u)
    aceptacion = cod.estado_de(2) if mt.aceptacion else None

    def normal(c: Configuracion) -> str:
        estado = aceptacion if c.estado in mt.aceptacion else c.estado
        return Configuracion(estado, c.cinta, c.cabeza).descripcion(mt.blanco)

    return Comparacion(cod, cadena, directa, universal, [normal(c) for c in recorrido],
                       [e.descripcion(cod) for e in universal.ciclos])


def comparar_pareja(pareja: str, limite_m: int = 2000, limite_u: int = LIMITE_U) -> Comparacion:
    """Lo mismo que ``comparar`` cuando solo se tiene la cadena ⟨M, w⟩.

    U recibe la cadena tal cual. Para la simulación directa se decodifican la
    máquina y la entrada, con los nombres genéricos q1, q2, … y 0, 1, B, a, …
    """
    codigo, w = separar_pareja(pareja)
    return comparar(decodificar(codigo), decodificar_cadena(w), limite_m, limite_u, codigo + "111" + w)


def transiciones_aplicadas(comparacion: Comparacion) -> list:
    """Para cada ciclo de U, el (número, código) de la transición de ⟨M⟩ que aplica; None si M se detiene ahí."""
    cod = comparacion.codificacion
    indice = {(cod.estados[t.origen], cod.simbolos[t.lee]): (k + 1, c) for k, (t, c) in enumerate(cod.transiciones)}
    lista = []
    for e in comparacion.universal.ciclos:
        leido = e.derecha[0] if e.derecha else 3
        lista.append(None if e.estado == 2 else indice.get((e.estado, leido)))
    return lista


def reporte_universal(mt: MaquinaDeTuring, cadenas, limite_m: int = 2000, limite_u: int = LIMITE_U) -> list:
    """Una ``Comparacion`` por cadena: la simulación directa de ``mt`` y la de U con ⟨mt, w⟩."""
    return [comparar(mt, w, limite_m, limite_u) for w in cadenas]


def tabla_reporte_universal(comparaciones) -> list[list[str]]:
    filas = [["Cadena", "M directa", "Pasos de M", "Cinta final de M", "U con ⟨M, w⟩", "Pasos de M simulados",
              "Pasos de U", "Bits de ⟨M, w⟩", "¿Coinciden?"]]
    for c in comparaciones:
        filas.append([c.cadena or "λ", c.directa.resultado, str(c.directa.pasos), c.directa.cinta or "(en blanco)",
                      c.universal.resultado, str(c.universal.pasos_m), str(c.universal.pasos_u),
                      str(len(c.universal.pareja)), "sí" if c.coinciden else "NO"])
    return filas


def reporte_universal_markdown(mt: MaquinaDeTuring, comparaciones, limite_m: int, limite_u: int) -> str:
    filas = tabla_reporte_universal(comparaciones)
    cod = codificar(mt)
    lineas = [f"# Reporte de la máquina universal con {mt.nombre}".rstrip(), "",
              f"Límite de pasos de M en la simulación directa: {limite_m}. Límite de pasos de U: {limite_u}. "
              "Un resultado es **inconcluso** si la máquina no se detuvo dentro de su límite.", "",
              "| " + " | ".join(filas[0]) + " |", "|" + " --- |" * len(filas[0])]
    lineas += ["| " + " | ".join(c.replace("|", "\\|") for c in f) + " |" for f in filas[1:]]
    iguales = sum(c.coinciden for c in comparaciones)
    lineas += ["", f"Coinciden {iguales} de {len(comparaciones)}.", "", f"⟨M⟩ ({len(cod.codigo)} bits):", "", "```",
               cod.codigo, "```", "", "```", mt.resumen(), "```", ""]
    return "\n".join(lineas)


# ----------------------------------------------------------------------
# Esquema unario con separadores (Práctica 9, Ejercicio 2)
# ----------------------------------------------------------------------
#
# Es el esquema de la máquina universal de una cinta que se usa en JFLAP (docs/practica9/02-…): los
# estados, los símbolos y las direcciones se escriben en unario con unos, el 0 separa los campos, cada
# transición empieza con D y la lista de estados de aceptación empieza con F:
#
#     ⟨M, w⟩ = ⟨w⟩ D qᵢ 0 Xⱼ 0 qₖ 0 Xₗ 0 Dₘ … F qf 0 qf′ …
#
# El estado inicial es 1, el blanco es el símbolo 1, L es 1 y R es 11. La entrada va primero, con sus
# símbolos separados por 0. A diferencia del esquema de HMU, el conjunto F forma parte del código.

@dataclass
class CodificacionUnaria:
    maquina: MaquinaDeTuring
    estados: dict       # nombre -> número (el inicial es 1)
    simbolos: dict      # símbolo -> número (el blanco es 1)
    transiciones: list  # (transición, código con la D inicial)

    @property
    def finales(self) -> str:
        m = self.maquina
        return "F" + "0".join("1" * self.estados[q] for q in m.estados if q in m.aceptacion)

    @property
    def codigo(self) -> str:
        """⟨M⟩: las transiciones y los estados de aceptación."""
        return "".join(c for _, c in self.transiciones) + self.finales

    def codificar_cadena(self, w: str) -> str:
        for a in w:
            if a not in self.simbolos:
                raise CodificacionInvalida(f"El símbolo {a!r} no pertenece al alfabeto de cinta de la máquina.")
        return "0".join("1" * self.simbolos[a] for a in w)

    def pareja(self, w: str) -> str:
        """La entrada de la máquina universal: ⟨w⟩ seguida de ⟨M⟩."""
        return self.codificar_cadena(w) + self.codigo

    def tabla_estados(self) -> list[list[str]]:
        m = self.maquina
        filas = [["Estado de M", "Código"]]
        for q in sorted(m.estados, key=self.estados.get):
            papel = " (inicial)" if q == m.inicial else ""
            papel += " (aceptación)" if q in m.aceptacion else ""
            filas.append([q + papel, "1" * self.estados[q]])
        return filas

    def tabla_simbolos(self) -> list[list[str]]:
        filas = [["Símbolo de M", "Código"]]
        for x, j in sorted(self.simbolos.items(), key=lambda p: p[1]):
            filas.append([x + (" (blanco)" if x == self.maquina.blanco else ""), "1" * j])
        return filas

    def tabla_transiciones(self) -> list[list[str]]:
        return [["Transición de M", "Código"]] + [[str(t), c] for t, c in self.transiciones]


def codificar_unaria(mt: MaquinaDeTuring) -> CodificacionUnaria:
    """Codifica ``mt`` con el esquema unario: inicial = 1, blanco = 1, L = 1, R = 11."""
    mt.validar()
    estados = {mt.inicial: 1}
    for q in mt.estados:
        estados.setdefault(q, len(estados) + 1)
    simbolos = {mt.blanco: 1}
    for x in mt.alfabeto_cinta:
        simbolos.setdefault(x, len(simbolos) + 1)
    direcciones = {IZQUIERDA: 1, DERECHA: 2}
    codigos = []
    for t in mt.transiciones:
        if t.origen in mt.aceptacion:
            continue  # de un estado de aceptación no se sigue
        numeros = (estados[t.origen], simbolos[t.lee], estados[t.destino], simbolos[t.escribe], direcciones[t.mueve])
        codigos.append((t, "D" + "0".join("1" * n for n in numeros)))
    return CodificacionUnaria(mt, estados, simbolos, codigos)


def decodificar_unaria(texto: str, nombre: str = "decodificada") -> tuple[MaquinaDeTuring, str]:
    """(máquina, cadena) a partir de ⟨w⟩D…D…F…; los estados son q1, q2, … y los símbolos B, a, b, …

    El símbolo 1 es el blanco y los demás se nombran con las letras de ``SIMBOLOS_EXTRA``.
    """
    texto = re.sub(r"\s+", "", texto or "")
    m = re.fullmatch(r"((?:1+(?:01+)*)?)((?:D1+01+01+01+01{1,2})*)F((?:1+(?:01+)*)?)", texto)
    if m is None:
        raise CodificacionInvalida("Se esperaba ⟨w⟩ seguida de transiciones D…0…0…0…0… y de F con los estados de "
                                   "aceptación, todo en unario con 0 como separador.")
    w, cuerpo, finales = m.groups()

    def simbolo(j):
        return B if j == 1 else SIMBOLOS_EXTRA[j - 2]

    trans, estados, simbolos = [], {1}, {1}
    for c in (cuerpo.split("D")[1:] if cuerpo else []):
        i, j, k, l, d = (len(p) for p in c.split("0"))
        estados |= {i, k}
        simbolos |= {j, l}
        trans.append(Transicion(f"q{i}", simbolo(j), f"q{k}", simbolo(l), IZQUIERDA if d == 1 else DERECHA))
    aceptacion = [len(p) for p in finales.split("0")] if finales else []
    entrada = [len(p) for p in w.split("0")] if w else []
    estados |= set(aceptacion)
    simbolos |= set(entrada)
    gamma = [simbolo(j) for j in range(1, max(simbolos) + 1)]
    mt = MaquinaDeTuring([f"q{i}" for i in range(1, max(estados) + 1)], [x for x in gamma if x != B], gamma, B, "q1",
                         [f"q{i}" for i in aceptacion], trans, nombre)
    errores = mt.errores()
    if errores:
        raise CodificacionInvalida("El código no describe una máquina determinista: " + " ".join(errores))
    return mt, "".join(simbolo(j) for j in entrada)


# ----------------------------------------------------------------------
# Autómatas finitos deterministas como cadenas (Práctica 9, Ejercicio 1)
# ----------------------------------------------------------------------
#
# ⟨M, x⟩ = ⟨x⟩ D qᵢ 0 aⱼ 0 qₖ … F qf 0 qf′ …, con todo en unario: el estado inicial es 1, los símbolos
# de Σ se numeran desde 1 y los de x se separan con 0. Es el formato de las máquinas de Turing que
# simulan autómatas finitos analizadas en docs/practica9/01-…

def codificar_afd(aut, x: str = "") -> str:
    """La pareja ⟨M, x⟩ de un autómata finito determinista (``automata.Automata``) y una cadena."""
    if not aut.es_determinista:
        raise CodificacionInvalida("El autómata no es determinista.")
    estados = {aut.inicial: 1}
    for q in aut.estados:
        estados.setdefault(q, len(estados) + 1)
    simbolos = {a: k for k, a in enumerate(aut.alfabeto, 1)}
    for a in x:
        if a not in simbolos:
            raise CodificacionInvalida(f"El símbolo {a!r} no pertenece al alfabeto del autómata.")
    trans = []
    for q in aut.estados:
        for a in aut.alfabeto:
            for p in aut.destinos(q, a):
                trans.append("D" + "0".join("1" * n for n in (estados[q], simbolos[a], estados[p])))
    finales = "F" + "0".join("1" * estados[q] for q in aut.estados if q in aut.aceptacion)
    return "0".join("1" * simbolos[a] for a in x) + "".join(trans) + finales


@dataclass(frozen=True)
class DecisionAFD:
    """Respuesta del decididor de L = {⟨M, x⟩ : M es un AFD y M se detiene al procesar x}."""

    pertenece: bool      # ¿⟨M, x⟩ ∈ L?
    motivo: str
    pasos: int = 0       # transiciones que dio M (a lo más |x|)
    longitud: int = 0    # |x|
    acepta: bool | None = None   # además: ¿M acepta x? (el lenguaje A_AFD)
    recorrido: tuple = ()        # números de los estados por los que pasó M


def decidir_afd(pareja: str) -> DecisionAFD:
    """Decide si ``pareja`` es ⟨M, x⟩ con M un AFD que se detiene con x. Siempre termina.

    1. Comprueba que la cadena tiene la forma ⟨x⟩D…F… y que las transiciones
       son las de un autómata determinista (a lo más un destino por estado y
       símbolo). Si no, responde que no: la cadena no codifica un AFD.
    2. Simula M sobre x: lee un símbolo por paso y nunca retrocede, así que da
       a lo más |x| pasos (menos, si δ no está definida y M se detiene antes).
    3. En cualquiera de los dos casos M se detuvo: responde que sí.

    El trabajo total está acotado por la longitud de la entrada: el paso 1 la
    recorre una vez y el paso 2 consulta la lista de transiciones |x| veces.
    """
    texto = re.sub(r"\s+", "", pareja or "")
    m = re.fullmatch(r"((?:1+(?:01+)*)?)((?:D1+01+01+)*)F((?:1+(?:01+)*)?)", texto)
    if m is None:
        return DecisionAFD(False, "la cadena no tiene la forma ⟨x⟩ D q0a0q … F q0q …: no es la codificación de un "
                                  "autómata finito y una entrada")
    x, cuerpo, finales = m.groups()
    delta = {}
    for c in (cuerpo.split("D")[1:] if cuerpo else []):
        q, a, p = (len(parte) for parte in c.split("0"))
        if delta.setdefault((q, a), p) != p:
            return DecisionAFD(False, f"hay dos transiciones distintas para el estado {q} y el símbolo {a}: M no es "
                                      f"determinista")
    aceptacion = {len(p) for p in finales.split("0")} if finales else set()
    entrada = [len(p) for p in x.split("0")] if x else []
    estado, recorrido = 1, [1]
    for a in entrada:                      # a lo más |x| vueltas
        if (estado, a) not in delta:
            break                          # δ no está definida: M se detiene antes de terminar la entrada
        estado = delta[(estado, a)]
        recorrido.append(estado)
    pasos = len(recorrido) - 1
    completa = pasos == len(entrada)
    return DecisionAFD(True, f"M es un AFD y se detuvo después de {pasos} pasos (|x| = {len(entrada)})"
                             + ("" if completa else ", al no tener transición"), pasos, len(entrada),
                       completa and estado in aceptacion, tuple(recorrido))
