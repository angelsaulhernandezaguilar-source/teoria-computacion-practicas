"""
Práctica 8: máquinas de Turing (núcleo, sin Flet).

Una máquina de Turing es M = (Q, Σ, Γ, δ, q0, B, F), con la notación de
Hopcroft, Motwani y Ullman (2007, cap. 8). Este módulo define la máquina, la
valida, la lee y la escribe en el formato .jff de JFLAP, la ejecuta con un
límite de pasos y prepara los cuadros de la simulación paso a paso. La
interfaz (app.py) solo pinta lo que aquí se calcula.

Convenciones:

* Cada símbolo de cinta es un solo carácter. El blanco B pertenece a Γ pero no
  a Σ. Una transición es δ(q, X) = (p, Y, D) con D = L o R y se escribe
  ``q, X > p, Y, D``.
* La máquina es determinista: a lo más una transición por pareja (estado,
  símbolo).
* La cabeza comienza sobre el primer símbolo de la entrada. La cinta es
  infinita hacia ambos lados: se guarda solo el tramo visitado y crece con
  blancos cuando la cabeza sale de él.
* La máquina se detiene al entrar en un estado de aceptación (se supone, como
  en HMU §8.2.5 y como hace JFLAP, que de un estado de aceptación no se sigue)
  o cuando δ no está definida para la pareja actual. Acepta si se detiene en
  un estado de F y rechaza si se detiene en otro. Si llega al límite de pasos
  sin detenerse, el resultado es **inconcluso**: no se sabe si se detendría.
* Una descripción instantánea es X1 … Xi-1 q Xi … Xn: la cinta desde el primer
  símbolo no blanco (o la cabeza, si está más a la izquierda) hasta el último
  (o la cabeza), con el estado escrito justo antes de la celda leída.

También se incluye la máquina multicinta (para los ejercicios 407 y 408 y para
la máquina universal de universal.py), que admite el movimiento S.
"""

from __future__ import annotations

import json
import pathlib
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass

from automata import Automata, AutomataInvalido

IZQUIERDA, DERECHA, QUIETA = "L", "R", "S"
MOVIMIENTOS = {IZQUIERDA: "a la izquierda", DERECHA: "a la derecha", QUIETA: "sin moverse"}
BLANCO = "B"
BLANCO_JFLAP = "□"
ACEPTA, RECHAZA, INCONCLUSO = "acepta", "rechaza", "inconcluso"
LIMITE = 10000  # pasos que se ejecutan como máximo si no se indica otro límite


class MaquinaInvalida(AutomataInvalido):
    """La séptupla no está bien formada."""


class FormatoDeTuringInvalido(ValueError):
    """El archivo no es una máquina de Turing de JFLAP (o no es del tipo que se pide)."""


@dataclass(frozen=True)
class Transicion:
    origen: str
    lee: str
    destino: str
    escribe: str
    mueve: str

    @property
    def etiqueta(self) -> str:
        """«lee / escribe, movimiento», como se rotula la flecha."""
        return f"{self.lee} / {self.escribe}, {self.mueve}"

    @property
    def operacion(self) -> str:
        """Qué hace con la cinta, en palabras."""
        escribe = f"deja {self.lee}" if self.lee == self.escribe else f"escribe {self.escribe} sobre {self.lee}"
        return f"{escribe} y mueve la cabeza {MOVIMIENTOS.get(self.mueve, self.mueve)}"

    def __str__(self) -> str:
        return f"δ({self.origen}, {self.lee}) = ({self.destino}, {self.escribe}, {self.mueve})"


@dataclass(frozen=True)
class Configuracion:
    """Estado, tramo visitado de la cinta y posición de la cabeza dentro de él.

    ``origen`` es el índice, dentro de ``cinta``, de la celda donde empezó la
    entrada: crece cada vez que la cinta se amplía por la izquierda, así que
    ``cabeza - origen`` es la posición absoluta de la cabeza.
    """

    estado: str
    cinta: str
    cabeza: int
    origen: int = 0

    @property
    def simbolo(self) -> str:
        return self.cinta[self.cabeza]

    @property
    def posicion(self) -> int:
        return self.cabeza - self.origen

    def contenido(self, blanco: str = BLANCO) -> str:
        """La cinta sin los blancos de los extremos ("" si todo es blanco)."""
        return self.cinta.strip(blanco)

    def descripcion(self, blanco: str = BLANCO) -> str:
        """La descripción instantánea X1 … Xi-1 q Xi … Xn."""
        izquierda = self.cinta[: self.cabeza].lstrip(blanco)
        derecha = self.cinta[self.cabeza:].rstrip(blanco) or blanco
        return f"{izquierda} {self.estado} {derecha}".strip()


@dataclass(frozen=True)
class Resultado:
    """Cómo terminó una ejecución."""

    cadena: str
    resultado: str          # ACEPTA, RECHAZA o INCONCLUSO
    pasos: int
    config: Configuracion
    blanco: str = BLANCO

    @property
    def cinta(self) -> str:
        return self.config.contenido(self.blanco)

    @property
    def motivo(self) -> str:
        if self.resultado == ACEPTA:
            return f"se detuvo en {self.config.estado}, que es estado de aceptación"
        if self.resultado == RECHAZA:
            return (f"se detuvo en {self.config.estado}, que no es de aceptación: δ({self.config.estado}, "
                    f"{self.config.simbolo}) no está definida")
        return f"no se detuvo en {self.pasos} pasos"


class MaquinaDeTuring:
    def __init__(self, estados, alfabeto, alfabeto_cinta, blanco, inicial, aceptacion=(), transiciones=(),
                 nombre=""):
        self.nombre = nombre
        self.estados = list(dict.fromkeys(estados))
        self.alfabeto = list(dict.fromkeys(alfabeto))
        self.alfabeto_cinta = list(dict.fromkeys(alfabeto_cinta))
        self.blanco = blanco
        self.inicial = inicial
        self.aceptacion = set(aceptacion)
        self.transiciones: list[Transicion] = [t if isinstance(t, Transicion) else Transicion(*t)
                                               for t in transiciones]
        self.delta: dict[tuple[str, str], Transicion] = {}
        for t in self.transiciones:
            self.delta.setdefault((t.origen, t.lee), t)

    # ------------------------------------------------------------------
    # Validación
    # ------------------------------------------------------------------

    def errores(self) -> list[str]:
        e = []
        gamma = set(self.alfabeto_cinta)
        if not self.estados:
            e.append("Q está vacío.")
        if self.inicial not in self.estados:
            e.append(f"El estado inicial {self.inicial!r} no pertenece a Q.")
        for q in sorted(self.aceptacion - set(self.estados)):
            e.append(f"El estado de aceptación {q!r} no pertenece a Q.")
        for x in self.alfabeto + self.alfabeto_cinta + [self.blanco]:
            if len(x) != 1:
                e.append(f"Cada símbolo debe ser un solo carácter y se encontró {x!r}.")
        if self.blanco not in gamma:
            e.append(f"El blanco {self.blanco!r} debe pertenecer al alfabeto de cinta Γ.")
        if self.blanco in self.alfabeto:
            e.append(f"El blanco {self.blanco!r} no puede pertenecer al alfabeto de entrada Σ.")
        for a in self.alfabeto:
            if a not in gamma:
                e.append(f"El símbolo de entrada {a!r} no pertenece al alfabeto de cinta Γ (Σ ⊆ Γ).")
        vistas = {}
        for t in self.transiciones:
            for q in (t.origen, t.destino):
                if q not in self.estados:
                    e.append(f"La transición {t} usa el estado {q!r}, que no pertenece a Q.")
            for x, que in ((t.lee, "lee"), (t.escribe, "escribe")):
                if x not in gamma:
                    e.append(f"La transición {t} {que} {x!r}, que no pertenece al alfabeto de cinta Γ.")
            if t.mueve not in (IZQUIERDA, DERECHA):
                e.append(f"La transición {t} tiene la dirección {t.mueve!r}; debe ser L o R.")
            clave = (t.origen, t.lee)
            if clave in vistas and vistas[clave] != t:
                e.append(f"Hay dos transiciones para el estado {t.origen} y el símbolo {t.lee}: "
                         f"{vistas[clave]} y {t}. La máquina debe ser determinista.")
            vistas.setdefault(clave, t)
        return list(dict.fromkeys(e))

    def validar(self) -> "MaquinaDeTuring":
        errores = self.errores()
        if errores:
            raise MaquinaInvalida(" ".join(errores))
        return self

    def __eq__(self, otro):
        if not isinstance(otro, MaquinaDeTuring):
            return NotImplemented
        return (self.estados == otro.estados and set(self.alfabeto) == set(otro.alfabeto)
                and set(self.alfabeto_cinta) == set(otro.alfabeto_cinta) and self.blanco == otro.blanco
                and self.inicial == otro.inicial and self.aceptacion == otro.aceptacion
                and set(self.transiciones) == set(otro.transiciones))

    __hash__ = None

    def __repr__(self):
        return f"MaquinaDeTuring({self.nombre!r}, {len(self.estados)} estados, {len(self.transiciones)} transiciones)"

    # ------------------------------------------------------------------
    # Ejecución
    # ------------------------------------------------------------------

    def configuracion_inicial(self, cadena: str) -> Configuracion:
        return Configuracion(self.inicial, cadena or self.blanco, 0, 0)

    def transicion_de(self, c: Configuracion) -> Transicion | None:
        """La transición que se aplica a ``c``; None si la máquina está detenida en ``c``."""
        if c.estado in self.aceptacion:
            return None
        return self.delta.get((c.estado, c.simbolo))

    def aplicar(self, c: Configuracion, t: Transicion) -> Configuracion:
        cinta = c.cinta[: c.cabeza] + t.escribe + c.cinta[c.cabeza + 1:]
        cabeza, origen = c.cabeza, c.origen
        if t.mueve == DERECHA:
            cabeza += 1
            if cabeza == len(cinta):
                cinta += self.blanco
        elif t.mueve == IZQUIERDA:
            if cabeza == 0:
                cinta = self.blanco + cinta
                origen += 1
            else:
                cabeza -= 1
        return Configuracion(t.destino, cinta, cabeza, origen)

    def recorrer(self, cadena: str, limite: int = LIMITE):
        """Genera (transición, configuración) desde la inicial; la primera transición es None.

        Termina cuando la máquina se detiene o después de ``limite`` pasos.
        """
        c = self.configuracion_inicial(cadena)
        yield None, c
        for _ in range(max(0, limite)):
            t = self.transicion_de(c)
            if t is None:
                return
            c = self.aplicar(c, t)
            yield t, c

    def clasificar(self, c: Configuracion) -> str:
        """ACEPTA o RECHAZA si la máquina está detenida en ``c``; INCONCLUSO si todavía puede moverse."""
        if c.estado in self.aceptacion:
            return ACEPTA
        return INCONCLUSO if self.transicion_de(c) is not None else RECHAZA

    def ejecutar(self, cadena: str, limite: int = LIMITE) -> Resultado:
        pasos, c = -1, None
        for _, c in self.recorrer(cadena, limite):
            pasos += 1
        return Resultado(cadena, self.clasificar(c), pasos, c, self.blanco)

    def acepta(self, cadena: str, limite: int = LIMITE) -> bool:
        return self.ejecutar(cadena, limite).resultado == ACEPTA

    # ------------------------------------------------------------------
    # Para la interfaz y los documentos
    # ------------------------------------------------------------------

    def esqueleto(self) -> Automata:
        """El diagrama visto como autómata finito cuyo «símbolo» es la etiqueta de cada transición.

        Sirve para reutilizar el lienzo de la Práctica 5 (como en los autómatas de pila).
        """
        etiquetas = list(dict.fromkeys(t.etiqueta for t in self.transiciones))
        return Automata(etiquetas, self.estados, self.inicial, self.aceptacion,
                        [(t.origen, t.etiqueta, t.destino) for t in self.transiciones], self.nombre)

    def tabla_delta(self) -> list[list[str]]:
        """δ como tabla: una fila por estado y una columna por símbolo de cinta."""
        filas = [["δ"] + list(self.alfabeto_cinta)]
        for q in self.estados:
            marca = ("→" if q == self.inicial else "") + ("*" if q in self.aceptacion else "")
            fila = [marca + q]
            for x in self.alfabeto_cinta:
                t = self.delta.get((q, x))
                fila.append(f"({t.destino}, {t.escribe}, {t.mueve})" if t else "—")
            filas.append(fila)
        return filas

    def resumen(self) -> str:
        """La séptupla, para comprobar una definición o una importación."""
        return "\n".join([
            "M = (Q, Σ, Γ, δ, q0, B, F)",
            "Q = {" + ", ".join(self.estados) + "}",
            "Σ = {" + ", ".join(self.alfabeto) + "}",
            "Γ = {" + ", ".join(self.alfabeto_cinta) + "}",
            f"q0 = {self.inicial}",
            f"B = {self.blanco}",
            "F = {" + ", ".join(q for q in self.estados if q in self.aceptacion) + "}",
            "δ:",
            *("  " + str(t) for t in self.transiciones),
        ])


# ----------------------------------------------------------------------
# Simulación paso a paso
# ----------------------------------------------------------------------

@dataclass(frozen=True)
class Cuadro:
    """Lo que se ve en un paso: la transición que se acaba de aplicar y la configuración que queda."""

    indice: int
    transicion: Transicion | None
    config: Configuracion

    @property
    def usadas(self) -> list:
        t = self.transicion
        return [(t.origen, t.etiqueta, t.destino)] if t else []

    @property
    def activos(self) -> frozenset:
        return frozenset({self.config.estado})


class Simulacion:
    """Cuadros de la ejecución de ``cadena`` en ``mt``, con un cursor para avanzar y retroceder.

    Se calculan a lo más ``limite`` pasos. Si la máquina no se detuvo en
    ellos, ``resultado`` es INCONCLUSO.
    """

    def __init__(self, mt: MaquinaDeTuring, cadena: str = "", limite: int = LIMITE):
        self.maquina = mt
        self.cadena = cadena
        self.limite = limite
        self.fuera = sorted({a for a in cadena if a not in mt.alfabeto})
        self.cuadros = [Cuadro(k, t, c) for k, (t, c) in enumerate(mt.recorrer(cadena, limite))]
        self.resultado = mt.clasificar(self.cuadros[-1].config)
        self.i = 0

    # --- cursor ---------------------------------------------------------

    @property
    def actual(self) -> Cuadro:
        return self.cuadros[self.i]

    @property
    def total(self) -> int:
        """Número de pasos calculados (el último cuadro tiene este índice)."""
        return len(self.cuadros) - 1

    @property
    def terminada(self) -> bool:
        return self.i == self.total

    def avanzar(self) -> Cuadro:
        self.i = min(self.total, self.i + 1)
        return self.actual

    def retroceder(self) -> Cuadro:
        self.i = max(0, self.i - 1)
        return self.actual

    def reiniciar(self) -> Cuadro:
        self.i = 0
        return self.actual

    def ir_al_final(self) -> Cuadro:
        self.i = self.total
        return self.actual

    # --- resultados -----------------------------------------------------

    @property
    def acepta(self) -> bool:
        return self.resultado == ACEPTA

    @property
    def inconcluso(self) -> bool:
        return self.resultado == INCONCLUSO

    @property
    def final(self) -> Resultado:
        return Resultado(self.cadena, self.resultado, self.total, self.cuadros[-1].config, self.maquina.blanco)

    def veredicto(self) -> str:
        if not self.terminada:
            return "Simulación en curso"
        return {ACEPTA: "ACEPTADA", RECHAZA: "RECHAZADA", INCONCLUSO: "INCONCLUSO"}[self.resultado]

    def descripciones(self, hasta: int | None = None) -> list[str]:
        """Las descripciones instantáneas del recorrido, de la inicial a la del cuadro ``hasta``."""
        cuadros = self.cuadros if hasta is None else self.cuadros[: hasta + 1]
        return [c.config.descripcion(self.maquina.blanco) for c in cuadros]

    def explicar(self) -> str:
        """Una línea que describe el cuadro actual."""
        c, mt = self.actual, self.maquina
        if c.transicion is None:
            texto = (f"Configuración inicial: estado {mt.inicial} y la cabeza sobre el primer símbolo "
                     f"({c.config.simbolo})")
        else:
            texto = f"{c.transicion}: {c.transicion.operacion}"
        if self.terminada:
            texto += ". " + self._cierre()
        return texto + "."

    def _cierre(self) -> str:
        cfg = self.cuadros[-1].config
        if self.resultado == ACEPTA:
            return f"La máquina se detiene en {cfg.estado}, que es estado de aceptación: acepta"
        if self.resultado == RECHAZA:
            return (f"δ({cfg.estado}, {cfg.simbolo}) no está definida: la máquina se detiene en {cfg.estado}, "
                    f"que no es de aceptación, y rechaza")
        return (f"Se alcanzó el límite de {self.limite} pasos sin que la máquina se detuviera: el resultado es "
                f"inconcluso (no es un rechazo)")

    def tabla(self) -> list[list[str]]:
        """El recorrido como tabla: paso, descripción instantánea y operación."""
        filas = [["Paso", "Estado", "Descripción instantánea", "Lee", "Escribe", "Mueve"]]
        for c in self.cuadros:
            t = c.transicion
            filas.append([str(c.indice), c.config.estado, c.config.descripcion(self.maquina.blanco)]
                         + (["—", "—", "—"] if t is None else [t.lee, t.escribe, t.mueve]))
        return filas


# ----------------------------------------------------------------------
# Varias cadenas a la vez
# ----------------------------------------------------------------------

def reporte(mt: MaquinaDeTuring, cadenas, limite: int = LIMITE) -> list[Resultado]:
    """El resultado de cada cadena, en el orden dado."""
    return [mt.ejecutar(w, limite) for w in cadenas]


def tabla_reporte(resultados) -> list[list[str]]:
    filas = [["Cadena", "Resultado", "Pasos", "Cinta final", "Estado final"]]
    for r in resultados:
        filas.append([r.cadena or "λ", r.resultado, str(r.pasos), r.cinta or "(en blanco)", r.config.estado])
    return filas


def reporte_markdown(mt: MaquinaDeTuring, resultados, limite: int = LIMITE) -> str:
    filas = tabla_reporte(resultados)
    lineas = [f"# Reporte de la máquina de Turing {mt.nombre}".rstrip(), "",
              f"Límite de pasos: {limite}. Una cadena es **inconclusa** si la máquina no se detuvo dentro del "
              f"límite; no equivale a un rechazo.", "",
              "| " + " | ".join(filas[0]) + " |", "|" + " --- |" * len(filas[0])]
    lineas += ["| " + " | ".join(c.replace("|", "\\|") for c in f) + " |" for f in filas[1:]]
    cuenta = {k: sum(r.resultado == k for r in resultados) for k in (ACEPTA, RECHAZA, INCONCLUSO)}
    lineas += ["", f"Aceptadas: {cuenta[ACEPTA]}. Rechazadas: {cuenta[RECHAZA]}. Inconclusas: {cuenta[INCONCLUSO]}.",
               "", "```", mt.resumen(), "```", ""]
    return "\n".join(lineas)


# ----------------------------------------------------------------------
# Definición escrita por el usuario
# ----------------------------------------------------------------------

def _lista(texto: str) -> list[str]:
    texto = (texto or "").strip()
    if texto.startswith("{") and texto.endswith("}"):
        texto = texto[1:-1]
    return [p.strip() for p in texto.split(",") if p.strip()]


def leer_transiciones(texto: str) -> list[Transicion]:
    """Transiciones escritas una por línea: «q0, a > q1, X, R» (también se admite -> o →)."""
    lista = []
    for n, linea in enumerate((texto or "").splitlines(), 1):
        linea = linea.strip()
        if not linea:
            continue
        partes = re.split(r"->|→|>", linea, maxsplit=1)
        try:
            origen, lee = [p.strip() for p in partes[0].split(",")]
            destino, escribe, mueve = [p.strip() for p in partes[1].split(",")]
        except (ValueError, IndexError):
            raise MaquinaInvalida(f"Línea {n}: se esperaba «estado, símbolo > estado, símbolo, dirección» y se "
                                  f"encontró «{linea}».") from None
        if not (origen and lee and destino and escribe and mueve):
            raise MaquinaInvalida(f"Línea {n}: falta algún dato en «{linea}».")
        lista.append(Transicion(origen, lee, destino, escribe, mueve.upper()))
    return lista


def escribir_transiciones(mt: MaquinaDeTuring) -> str:
    """Lo inverso de ``leer_transiciones``."""
    return "\n".join(f"{t.origen}, {t.lee} > {t.destino}, {t.escribe}, {t.mueve}" for t in mt.transiciones)


def desde_definicion(estados: str, alfabeto: str, alfabeto_cinta: str, blanco: str, inicial: str, aceptacion: str,
                     transiciones: str, nombre: str = "") -> MaquinaDeTuring:
    """Construye y valida la máquina con lo que el usuario escribió en la interfaz.

    Si Q se deja vacío se toman los estados de las transiciones; si Γ se deja
    vacío, se toma Σ más el blanco y los símbolos de las transiciones. El
    blanco de JFLAP (□) se entiende como el blanco declarado.
    """
    blanco = (blanco or "").strip() or BLANCO
    trans = [Transicion(t.origen, blanco if t.lee == BLANCO_JFLAP else t.lee, t.destino,
                        blanco if t.escribe == BLANCO_JFLAP else t.escribe, t.mueve)
             for t in leer_transiciones(transiciones)]
    q = _lista(estados) or list(dict.fromkeys(e for t in trans for e in (t.origen, t.destino)))
    sigma = _lista(alfabeto)
    gamma = _lista(alfabeto_cinta) or list(dict.fromkeys(sigma + [x for t in trans for x in (t.lee, t.escribe)]
                                                         + [blanco]))
    return MaquinaDeTuring(q, sigma, gamma, blanco, (inicial or "").strip() or (q[0] if q else ""),
                           _lista(aceptacion), trans, nombre).validar()


# ----------------------------------------------------------------------
# Movimiento S (JFLAP) con solo L y R
# ----------------------------------------------------------------------

def sin_estacionarios(estados, alfabeto_cinta, transiciones):
    """Sustituye cada transición con movimiento S por dos que solo usan R y L.

    δ(q, X) = (p, Y, S) se convierte en δ(q, X) = (p', Y, R) y, para todo
    símbolo Z de Γ, δ(p', Z) = (p, Z, L): la cabeza da un paso a la derecha y
    regresa sin modificar nada. Se crea un solo estado p' por cada destino p.
    Devuelve (estados, transiciones).
    """
    estados = list(estados)
    nuevas, puentes = [], {}
    for t in transiciones:
        if t.mueve != QUIETA:
            nuevas.append(t)
            continue
        if t.destino not in puentes:
            nombre = f"{t.destino}'"
            while nombre in estados:
                nombre += "'"
            puentes[t.destino] = nombre
            estados.append(nombre)
        nuevas.append(Transicion(t.origen, t.lee, puentes[t.destino], t.escribe, DERECHA))
    for destino, puente in puentes.items():
        nuevas += [Transicion(puente, z, destino, z, IZQUIERDA) for z in alfabeto_cinta]
    return estados, nuevas


# ----------------------------------------------------------------------
# Formato .jff de JFLAP (<type>turing</type>)
# ----------------------------------------------------------------------

def _raiz_jff(texto: str):
    try:
        constructor = ET.TreeBuilder(insert_comments=True)
        analizador = ET.XMLParser(target=constructor)
        analizador.feed(texto)
        raiz = analizador.close()
    except ET.ParseError as err:
        raise FormatoDeTuringInvalido(f"El archivo no es XML válido: {err}") from err
    if raiz.tag != "structure":
        raise FormatoDeTuringInvalido("Un .jff debe tener <structure> como elemento raíz.")
    tipo = (raiz.findtext("type") or "").strip()
    if tipo != "turing":
        raise FormatoDeTuringInvalido(f"El archivo es de tipo {tipo!r}; aquí se cargan máquinas de Turing "
                                      f"(tipo 'turing').")
    nodo = raiz.find("automaton")
    nodo = raiz if nodo is None else nodo
    cintas = int((raiz.findtext("tapes") or nodo.findtext("tapes") or "1").strip())
    datos = {}
    for c in raiz.iter(ET.Comment):
        m = re.match(r"\s*turing:\s*(\{.*\})\s*$", c.text or "", re.S)
        if m:
            datos = json.loads(m.group(1))
    return nodo, cintas, datos


def _estados_jff(nodo):
    nombres, estados, finales, inicial = {}, [], set(), None
    for e in list(nodo.iter("state")) + list(nodo.iter("block")):
        ident = e.get("id")
        nombre = e.get("name") or f"q{ident}"
        if nombre in estados:
            nombre = f"{nombre}#{ident}"
        nombres[ident] = nombre
        estados.append(nombre)
        if e.find("initial") is not None:
            inicial = nombre
        if e.find("final") is not None:
            finales.add(nombre)
    if inicial is None:
        raise FormatoDeTuringInvalido("El .jff no marca ningún estado como inicial (<initial/>).")
    return nombres, estados, finales, inicial


def _por_cinta(t, etiqueta, cintas):
    """Los valores de <read>, <write> o <move> de una transición, uno por cinta ("" si el elemento está vacío)."""
    valores = [""] * cintas
    for nodo in t.findall(etiqueta):
        valores[int(nodo.get("tape", "1")) - 1] = (nodo.text or "").strip()
    return valores


def leer_jff(texto: str, nombre: str = "") -> MaquinaDeTuring:
    """Lee una máquina de Turing de una cinta guardada por JFLAP.

    JFLAP no guarda Σ ni Γ, y su blanco es el elemento vacío. Si el archivo lo
    escribió este módulo, Σ, Γ y el blanco vienen en un comentario XML que
    JFLAP ignora; si no, el blanco es B (o □ si la máquina ya usa B como
    símbolo), Γ son los símbolos de las transiciones más el blanco y Σ es Γ
    sin el blanco. Los movimientos S se sustituyen por un paso a la derecha y
    otro a la izquierda (``sin_estacionarios``). Se admiten los comodines de
    JFLAP: «~» (cualquier símbolo al leer, el mismo símbolo al escribir) y
    «!X» (cualquier símbolo menos X).
    """
    nodo, cintas, datos = _raiz_jff(texto)
    if cintas != 1:
        raise FormatoDeTuringInvalido(f"La máquina tiene {cintas} cintas; en el simulador se importan máquinas de "
                                      f"una cinta.")
    nombres, estados, finales, inicial = _estados_jff(nodo)
    crudas = []
    for t in nodo.iter("transition"):
        origen, destino = t.findtext("from"), t.findtext("to")
        if origen not in nombres or destino not in nombres:
            raise FormatoDeTuringInvalido(f"Transición con un estado inexistente: {origen} → {destino}.")
        crudas.append((nombres[origen], _por_cinta(t, "read", 1)[0], nombres[destino], _por_cinta(t, "write", 1)[0],
                       (_por_cinta(t, "move", 1)[0] or DERECHA).upper()))
    usados = {x.lstrip("!") for _, lee, _, escribe, _ in crudas for x in (lee, escribe)} - {"", "~"}
    blanco = datos.get("blanco") or (BLANCO if BLANCO not in usados else BLANCO_JFLAP)
    gamma = list(datos.get("alfabeto_cinta") or sorted(usados) + [blanco])
    sigma = list(datos["alfabeto"]) if "alfabeto" in datos else [x for x in gamma if x != blanco]

    trans, definidas = [], set()
    for origen, lee, destino, escribe, mueve in crudas:
        if lee == "~":
            continue
        if lee.startswith("!") and len(lee) == 2:
            continue
        definidas.add((origen, lee or blanco))
    for origen, lee, destino, escribe, mueve in crudas:
        if lee == "~":
            leidos = [x for x in gamma if (origen, x) not in definidas]
        elif lee.startswith("!") and len(lee) == 2:
            leidos = [x for x in gamma if x != lee[1] and (origen, x) not in definidas]
        else:
            leidos = [lee or blanco]
        for x in leidos:
            trans.append(Transicion(origen, x, destino, x if escribe == "~" else (escribe or blanco), mueve))
    if any(t.mueve == QUIETA for t in trans):
        estados, trans = sin_estacionarios(estados, gamma, trans)
    return MaquinaDeTuring(estados, sigma, gamma, blanco, inicial, finales, trans, nombre).validar()


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _estados_xml(estados, inicial, aceptacion, posiciones) -> tuple[dict, list[str]]:
    if posiciones is None:
        posiciones = {q: (90.0 + 170.0 * k, 160.0) for k, q in enumerate(estados)}
    ids = {q: str(i) for i, q in enumerate(estados)}
    lineas = []
    for q in estados:
        x, y = posiciones[q]
        lineas.append(f'\t\t<state id="{ids[q]}" name="{_esc(q)}">')
        lineas.append(f"\t\t\t<x>{float(x)}</x>")
        lineas.append(f"\t\t\t<y>{float(y)}</y>")
        if q == inicial:
            lineas.append("\t\t\t<initial/>")
        if q in aceptacion:
            lineas.append("\t\t\t<final/>")
        lineas.append("\t\t</state>")
    return ids, lineas


def escribir_jff(mt: MaquinaDeTuring, posiciones: dict | None = None) -> str:
    """La máquina en el formato de JFLAP 7.1. ``posiciones`` es {estado: (x, y)} para el dibujo."""
    mt.validar()
    datos = json.dumps({"alfabeto": mt.alfabeto, "alfabeto_cinta": mt.alfabeto_cinta, "blanco": mt.blanco},
                       ensure_ascii=False)
    ids, estados = _estados_xml(mt.estados, mt.inicial, mt.aceptacion, posiciones)
    lineas = ['<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
              "<!--Creado con practica2-tc (src/turing.py).-->", "<structure>",
              "\t<!--turing: " + datos.replace("--", "-\\u002d") + "-->", "\t<type>turing</type>", "\t<automaton>"]
    lineas += estados

    def campo(etiqueta, valor):
        return f"<{etiqueta}/>" if valor == mt.blanco else f"<{etiqueta}>{_esc(valor)}</{etiqueta}>"

    for t in mt.transiciones:
        lineas.append(f"\t\t<transition><from>{ids[t.origen]}</from><to>{ids[t.destino]}</to>"
                      f"{campo('read', t.lee)}{campo('write', t.escribe)}<move>{t.mueve}</move></transition>")
    lineas += ["\t</automaton>", "</structure>", ""]
    return "\n".join(lineas)


def cargar(ruta) -> MaquinaDeTuring:
    ruta = pathlib.Path(ruta)
    return leer_jff(ruta.read_text(encoding="utf-8"), ruta.stem)


def guardar(mt, ruta, posiciones: dict | None = None) -> pathlib.Path:
    ruta = pathlib.Path(ruta)
    texto = escribir_jff_multicinta(mt, posiciones) if isinstance(mt, MaquinaMulticinta) else escribir_jff(mt, posiciones)
    ruta.write_text(texto, encoding="utf-8", newline="\n")
    return ruta


# ----------------------------------------------------------------------
# Máquina de Turing multicinta
# ----------------------------------------------------------------------

@dataclass(frozen=True)
class TransicionMulticinta:
    origen: str
    lee: tuple
    destino: str
    escribe: tuple
    mueve: tuple

    @property
    def etiqueta(self) -> str:
        return " | ".join(f"{a} / {b}, {m}" for a, b, m in zip(self.lee, self.escribe, self.mueve))

    def __str__(self) -> str:
        def grupo(valores):
            return "(" + ", ".join(valores) + ")" if len(valores) > 1 else valores[0]
        return (f"δ({self.origen}, {grupo(self.lee)}) = ({self.destino}, {grupo(self.escribe)}, "
                f"{grupo(self.mueve)})")


@dataclass(frozen=True)
class ConfiguracionMulticinta:
    estado: str
    cintas: tuple      # una cadena por cinta: el tramo visitado
    cabezas: tuple     # posición de cada cabeza dentro de su tramo

    def contenido(self, k: int, blanco: str = BLANCO) -> str:
        return self.cintas[k].strip(blanco)

    def descripcion(self, blanco: str = BLANCO) -> str:
        """Una descripción instantánea por cinta, separadas por « ; »."""
        partes = []
        for cinta, cabeza in zip(self.cintas, self.cabezas):
            izquierda = cinta[:cabeza].lstrip(blanco)
            derecha = cinta[cabeza:].rstrip(blanco) or blanco
            partes.append(f"{izquierda} {self.estado} {derecha}".strip())
        return " ; ".join(partes)


@dataclass(frozen=True)
class ResultadoMulticinta:
    cadena: str
    resultado: str
    pasos: int
    config: ConfiguracionMulticinta
    blanco: str = BLANCO

    @property
    def cintas(self) -> list[str]:
        return [self.config.contenido(k, self.blanco) for k in range(len(self.config.cintas))]


class MaquinaMulticinta:
    """Máquina de Turing determinista de k cintas (HMU §8.4.1).

    La entrada se escribe en la cinta 1 y las demás empiezan en blanco. En
    cada paso se leen las k cabezas y, según el estado y los k símbolos, se
    escribe en cada cinta y cada cabeza se mueve a la izquierda (L), a la
    derecha (R) o se queda (S). Se detiene y acepta con el mismo criterio que
    la máquina de una cinta.
    """

    def __init__(self, estados, cintas: int, alfabeto, alfabeto_cinta, blanco, inicial, aceptacion=(),
                 transiciones=(), nombre=""):
        self.nombre = nombre
        self.estados = list(dict.fromkeys(estados))
        self.cintas = cintas
        self.alfabeto = list(dict.fromkeys(alfabeto))
        self.alfabeto_cinta = list(dict.fromkeys(alfabeto_cinta))
        self.blanco = blanco
        self.inicial = inicial
        self.aceptacion = set(aceptacion)
        self.transiciones = [t if isinstance(t, TransicionMulticinta)
                             else TransicionMulticinta(t[0], tuple(t[1]), t[2], tuple(t[3]), tuple(t[4]))
                             for t in transiciones]
        self.delta = {}
        for t in self.transiciones:
            self.delta.setdefault((t.origen, t.lee), t)

    def errores(self) -> list[str]:
        e = []
        gamma = set(self.alfabeto_cinta)
        if self.cintas < 1:
            e.append("El número de cintas debe ser al menos 1.")
        if self.inicial not in self.estados:
            e.append(f"El estado inicial {self.inicial!r} no pertenece a Q.")
        for q in sorted(self.aceptacion - set(self.estados)):
            e.append(f"El estado de aceptación {q!r} no pertenece a Q.")
        if self.blanco not in gamma:
            e.append(f"El blanco {self.blanco!r} debe pertenecer al alfabeto de cinta Γ.")
        if self.blanco in self.alfabeto:
            e.append(f"El blanco {self.blanco!r} no puede pertenecer al alfabeto de entrada Σ.")
        for a in self.alfabeto:
            if a not in gamma:
                e.append(f"El símbolo de entrada {a!r} no pertenece al alfabeto de cinta Γ (Σ ⊆ Γ).")
        vistas = {}
        for t in self.transiciones:
            for q in (t.origen, t.destino):
                if q not in self.estados:
                    e.append(f"La transición {t} usa el estado {q!r}, que no pertenece a Q.")
            if not (len(t.lee) == len(t.escribe) == len(t.mueve) == self.cintas):
                e.append(f"La transición {t} no tiene un símbolo leído, uno escrito y un movimiento por cinta.")
                continue
            for x in t.lee + t.escribe:
                if x not in gamma:
                    e.append(f"La transición {t} usa {x!r}, que no pertenece al alfabeto de cinta Γ.")
            for m in t.mueve:
                if m not in MOVIMIENTOS:
                    e.append(f"La transición {t} tiene el movimiento {m!r}; debe ser L, R o S.")
            clave = (t.origen, t.lee)
            if clave in vistas and vistas[clave] != t:
                e.append(f"Hay dos transiciones para el estado {t.origen} y los símbolos {t.lee}.")
            vistas.setdefault(clave, t)
        return list(dict.fromkeys(e))

    def validar(self) -> "MaquinaMulticinta":
        errores = self.errores()
        if errores:
            raise MaquinaInvalida(" ".join(errores[:8]))
        return self

    def __repr__(self):
        return (f"MaquinaMulticinta({self.nombre!r}, {self.cintas} cintas, {len(self.estados)} estados, "
                f"{len(self.transiciones)} transiciones)")

    def recorrer(self, cadena: str, limite: int = LIMITE, cada: int = 1, en=None):
        """Genera (paso, transición, configuración) desde la configuración inicial.

        Con ``cada`` > 1 solo se entrega uno de cada tantos pasos; con ``en`` (un
        conjunto de estados) solo los pasos que llegan a uno de esos estados.
        La última configuración se entrega siempre.
        """
        b = self.blanco
        cintas = [list(cadena) or [b]] + [[b] for _ in range(self.cintas - 1)]
        cabezas = [0] * self.cintas
        estado, delta, final = self.inicial, self.delta, self.aceptacion
        rango = range(self.cintas)

        def foto():
            return ConfiguracionMulticinta(estado, tuple("".join(c) for c in cintas), tuple(cabezas))

        yield 0, None, foto()
        paso, entregado = 0, True
        while paso < limite and estado not in final:
            t = delta.get((estado, tuple(cintas[k][cabezas[k]] for k in rango)))
            if t is None:
                break
            for k in rango:
                cinta = cintas[k]
                cinta[cabezas[k]] = t.escribe[k]
                m = t.mueve[k]
                if m == DERECHA:
                    cabezas[k] += 1
                    if cabezas[k] == len(cinta):
                        cinta.append(b)
                elif m == IZQUIERDA:
                    if cabezas[k] == 0:
                        cinta.insert(0, b)
                    else:
                        cabezas[k] -= 1
            estado = t.destino
            paso += 1
            entregado = (estado in en) if en is not None else (cada == 1 or paso % cada == 0)
            if entregado:
                yield paso, t, foto()
        if paso and not entregado:
            yield paso, None, foto()

    def ejecutar(self, cadena: str, limite: int = LIMITE) -> ResultadoMulticinta:
        pasos, c = 0, None
        for pasos, _, c in self.recorrer(cadena, limite, cada=max(limite, 1) + 1):
            pass
        if c.estado in self.aceptacion:
            resultado = ACEPTA
        else:
            leidos = tuple(cinta[cabeza] for cinta, cabeza in zip(c.cintas, c.cabezas))
            resultado = INCONCLUSO if (c.estado, leidos) in self.delta else RECHAZA
        return ResultadoMulticinta(cadena, resultado, pasos, c, self.blanco)

    def acepta(self, cadena: str, limite: int = LIMITE) -> bool:
        return self.ejecutar(cadena, limite).resultado == ACEPTA

    def esqueleto(self) -> Automata:
        etiquetas = list(dict.fromkeys(t.etiqueta for t in self.transiciones))
        return Automata(etiquetas, self.estados, self.inicial, self.aceptacion,
                        [(t.origen, t.etiqueta, t.destino) for t in self.transiciones], self.nombre)

    def resumen(self) -> str:
        return "\n".join([
            f"M = (Q, Σ, Γ, δ, q0, B, F), con {self.cintas} cintas",
            "Q = {" + ", ".join(self.estados) + "}",
            "Σ = {" + ", ".join(self.alfabeto) + "}",
            "Γ = {" + ", ".join(self.alfabeto_cinta) + "}",
            f"q0 = {self.inicial}",
            f"B = {self.blanco}",
            "F = {" + ", ".join(q for q in self.estados if q in self.aceptacion) + "}",
            "δ:",
            *("  " + str(t) for t in self.transiciones),
        ])


def leer_jff_multicinta(texto: str, nombre: str = "") -> MaquinaMulticinta:
    """Lee una máquina de Turing de JFLAP con cualquier número de cintas (sin comodines)."""
    nodo, cintas, datos = _raiz_jff(texto)
    nombres, estados, finales, inicial = _estados_jff(nodo)
    crudas = []
    for t in nodo.iter("transition"):
        origen, destino = t.findtext("from"), t.findtext("to")
        if origen not in nombres or destino not in nombres:
            raise FormatoDeTuringInvalido(f"Transición con un estado inexistente: {origen} → {destino}.")
        crudas.append((nombres[origen], _por_cinta(t, "read", cintas), nombres[destino],
                       _por_cinta(t, "write", cintas), [m.upper() or QUIETA for m in _por_cinta(t, "move", cintas)]))
    usados = {x for _, lee, _, escribe, _ in crudas for x in lee + escribe} - {""}
    blanco = datos.get("blanco") or (BLANCO if BLANCO not in usados else BLANCO_JFLAP)
    gamma = list(datos.get("alfabeto_cinta") or sorted(usados) + [blanco])
    sigma = list(datos["alfabeto"]) if "alfabeto" in datos else [x for x in gamma if x != blanco]
    trans = [TransicionMulticinta(o, tuple(x or blanco for x in lee), d, tuple(x or blanco for x in escribe),
                                  tuple(mueve)) for o, lee, d, escribe, mueve in crudas]
    return MaquinaMulticinta(estados, cintas, sigma, gamma, blanco, inicial, finales, trans, nombre).validar()


def escribir_jff_multicinta(mt: MaquinaMulticinta, posiciones: dict | None = None) -> str:
    mt.validar()
    datos = json.dumps({"alfabeto": mt.alfabeto, "alfabeto_cinta": mt.alfabeto_cinta, "blanco": mt.blanco},
                       ensure_ascii=False)
    ids, estados = _estados_xml(mt.estados, mt.inicial, mt.aceptacion, posiciones)
    lineas = ['<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
              "<!--Creado con practica2-tc (src/turing.py).-->", "<structure>",
              "\t<!--turing: " + datos.replace("--", "-\\u002d") + "-->", "\t<type>turing</type>",
              f"\t<tapes>{mt.cintas}</tapes>", "\t<automaton>"]
    lineas += estados

    def campo(etiqueta, k, valor):
        if valor == mt.blanco:
            return f'<{etiqueta} tape="{k}"/>'
        return f'<{etiqueta} tape="{k}">{_esc(valor)}</{etiqueta}>'

    for t in mt.transiciones:
        partes = "".join(campo("read", k + 1, t.lee[k]) + campo("write", k + 1, t.escribe[k])
                         + f'<move tape="{k + 1}">{t.mueve[k]}</move>' for k in range(mt.cintas))
        lineas.append(f"\t\t<transition><from>{ids[t.origen]}</from><to>{ids[t.destino]}</to>{partes}</transition>")
    lineas += ["\t</automaton>", "</structure>", ""]
    return "\n".join(lineas)


def cargar_multicinta(ruta) -> MaquinaMulticinta:
    ruta = pathlib.Path(ruta)
    return leer_jff_multicinta(ruta.read_text(encoding="utf-8"), ruta.stem)
