"""Práctica 10, Ejercicio 2: problemas clásicos modelados como lenguajes (sin Flet).

Cada problema se plantea como un problema de decisión: una instancia se codifica como
una cadena y el lenguaje lo forman las cadenas cuya respuesta es «sí».

* Mochila (versión de decisión con cota): ``codificar_mochila``, ``decidir_mochila``
  (programación dinámica), ``decidir_mochila_exhaustivo`` (todos los subconjuntos) y
  ``verificar_mochila`` (comprueba un certificado en tiempo polinomial).
* Jarrones: la gráfica de estados (x, y), la búsqueda en anchura, el autómata finito de
  las secuencias de acciones y el criterio aritmético (c es múltiplo de mcd(a, b)).
* Hobbits y ogros: la gráfica de estados, la búsqueda en anchura y el autómata finito
  cuyas palabras son las secuencias de viajes que resuelven el problema.

Las tres funciones ``decidir_*`` terminan con toda cadena: las mal formadas se rechazan.
"""

from collections import deque
from dataclasses import dataclass
from itertools import combinations
from math import gcd

from automata import Automata

# ======================================================================
# Mochila
# ======================================================================


@dataclass(frozen=True)
class Mochila:
    """Objetos (peso, valor), capacidad W y cota K: ¿hay un subconjunto con peso ≤ W y valor ≥ K?"""

    objetos: tuple
    capacidad: int
    cota: int


def codificar_mochila(m: Mochila) -> str:
    """⟨I⟩ = p1,v1;p2,v2;…;pn,vn#W#K con los números en binario. Sin objetos: «#W#K»."""
    objetos = ";".join(f"{p:b},{v:b}" for p, v in m.objetos)
    return f"{objetos}#{m.capacidad:b}#{m.cota:b}"


def _binario(texto: str) -> int | None:
    """El número que representa ``texto``, o None si no es un binario sin ceros a la izquierda."""
    if not texto or set(texto) - {"0", "1"} or (len(texto) > 1 and texto[0] == "0"):
        return None
    return int(texto, 2)


def decodificar_mochila(cadena: str) -> Mochila | None:
    """La instancia que codifica la cadena, o None si está mal formada."""
    partes = cadena.split("#")
    if len(partes) != 3:
        return None
    capacidad, cota = _binario(partes[1]), _binario(partes[2])
    if capacidad is None or cota is None:
        return None
    objetos = []
    for trozo in (partes[0].split(";") if partes[0] else []):
        campos = trozo.split(",")
        if len(campos) != 2:
            return None
        p, v = _binario(campos[0]), _binario(campos[1])
        if p is None or v is None:
            return None
        objetos.append((p, v))
    return Mochila(tuple(objetos), capacidad, cota)


def mejor_valor(m: Mochila) -> int:
    """El mayor valor que cabe en la mochila: programación dinámica, O(n · W) operaciones."""
    mejor = [0] * (m.capacidad + 1)
    for p, v in m.objetos:
        for c in range(m.capacidad, p - 1, -1):
            mejor[c] = max(mejor[c], mejor[c - p] + v)
    return mejor[m.capacidad]


def decidir_mochila(cadena: str) -> bool:
    """¿La cadena pertenece a L_MOCHILA? Siempre termina."""
    m = decodificar_mochila(cadena)
    return m is not None and mejor_valor(m) >= m.cota


def verificar_mochila(m: Mochila, certificado) -> bool:
    """¿``certificado`` (índices de objetos, sin repetir) es una solución? Tiempo polinomial."""
    indices = list(certificado)
    if len(set(indices)) != len(indices) or any(not 0 <= i < len(m.objetos) for i in indices):
        return False
    return (sum(m.objetos[i][0] for i in indices) <= m.capacidad
            and sum(m.objetos[i][1] for i in indices) >= m.cota)


def certificado_mochila(m: Mochila):
    """Un subconjunto que resuelve la instancia, o None: prueba los 2ⁿ subconjuntos."""
    n = len(m.objetos)
    for k in range(n + 1):
        for indices in combinations(range(n), k):
            if verificar_mochila(m, indices):
                return indices
    return None


def decidir_mochila_exhaustivo(cadena: str) -> bool:
    m = decodificar_mochila(cadena)
    return m is not None and certificado_mochila(m) is not None


# ======================================================================
# Búsqueda en anchura sobre una gráfica de estados
# ======================================================================

def explorar(inicial, sucesores):
    """Recorre en anchura la gráfica implícita. Devuelve (padres, aristas).

    ``sucesores(e)`` da pares (acción, estado). ``padres[e]`` es (estado anterior, acción)
    en un camino más corto desde ``inicial`` (None para el inicial); ``aristas`` es la lista
    de (origen, acción, destino) de la parte alcanzable. Termina si los estados alcanzables
    son finitos, porque cada uno entra en la cola una sola vez.
    """
    padres, aristas, cola = {inicial: None}, [], deque([inicial])
    while cola:
        e = cola.popleft()
        for accion, s in sucesores(e):
            aristas.append((e, accion, s))
            if s not in padres:
                padres[s] = (e, accion)
                cola.append(s)
    return padres, aristas


def camino(padres, meta):
    """Las acciones y los estados del camino más corto hasta ``meta``."""
    acciones, estados = [], [meta]
    while padres[estados[-1]] is not None:
        anterior, accion = padres[estados[-1]]
        acciones.append(accion)
        estados.append(anterior)
    return acciones[::-1], estados[::-1]


# ======================================================================
# Jarrones
# ======================================================================

# Las seis acciones; cada una es un símbolo del alfabeto del autómata.
ACCIONES_JARRONES = {
    "A": "llenar el jarrón A",
    "B": "llenar el jarrón B",
    "a": "vaciar el jarrón A",
    "b": "vaciar el jarrón B",
    ">": "verter de A en B",
    "<": "verter de B en A",
}


def sucesores_jarrones(a: int, b: int):
    def sucesores(estado):
        x, y = estado
        t1, t2 = min(x, b - y), min(y, a - x)
        return [("A", (a, y)), ("B", (x, b)), ("a", (0, y)), ("b", (x, 0)),
                (">", (x - t1, y + t1)), ("<", (x + t2, y - t2))]
    return sucesores


def resolver_jarrones(a: int, b: int, c: int):
    """La secuencia más corta de acciones que deja c litros en algún jarrón, o None.

    Devuelve (acciones, estados). La gráfica tiene a lo más (a + 1)(b + 1) estados.
    """
    padres, _ = explorar((0, 0), sucesores_jarrones(a, b))
    metas = [e for e in padres if c in e]       # el recorrido en anchura los descubre por distancia
    return camino(padres, metas[0]) if metas else None


def criterio_jarrones(a: int, b: int, c: int) -> bool:
    """El criterio aritmético: c se puede medir si y solo si c ≤ máx(a, b) y mcd(a, b) divide a c."""
    return c == 0 or (c <= max(a, b) and c % gcd(a, b) == 0)


def codificar_jarrones(a: int, b: int, c: int) -> str:
    """⟨a, b, c⟩ = 1ᵃ#1ᵇ#1ᶜ (unario)."""
    return "#".join("1" * n for n in (a, b, c))


def decodificar_jarrones(cadena: str):
    partes = cadena.split("#")
    if len(partes) != 3 or any(set(p) - {"1"} for p in partes) or not partes[0] or not partes[1]:
        return None
    return tuple(len(p) for p in partes)


def decidir_jarrones(cadena: str) -> bool:
    """¿La cadena pertenece a L_JARRONES? Recorre la gráfica de estados; siempre termina."""
    instancia = decodificar_jarrones(cadena)
    return instancia is not None and resolver_jarrones(*instancia) is not None


def automata_jarrones(a: int, b: int, c: int) -> Automata:
    """AFD cuyas palabras son las secuencias de acciones que terminan con c litros en un jarrón."""
    padres, aristas = explorar((0, 0), sucesores_jarrones(a, b))
    nombre = {e: f"{e[0]},{e[1]}" for e in padres}
    return Automata(list(ACCIONES_JARRONES), [nombre[e] for e in padres], nombre[(0, 0)],
                    {nombre[e] for e in padres if c in e},
                    [(nombre[e], x, nombre[s]) for e, x, s in aristas], f"jarrones-{a}-{b}-{c}").validar()


# ======================================================================
# Hobbits y ogros
# ======================================================================

# Quiénes viajan en la barca (con capacidad 2): cada viaje es un símbolo del alfabeto.
VIAJES = {
    "h": (1, 0),    # un hobbit
    "H": (2, 0),    # dos hobbits
    "o": (0, 1),    # un ogro
    "O": (0, 2),    # dos ogros
    "m": (1, 1),    # un hobbit y un ogro
}
NOMBRE_VIAJE = {"h": "un hobbit", "H": "dos hobbits", "o": "un ogro", "O": "dos ogros", "m": "un hobbit y un ogro"}


def seguro(h: int, o: int, n: int) -> bool:
    """Con h hobbits y o ogros en la orilla izquierda (de n y n), ¿nadie es devorado en ninguna orilla?"""
    return (0 <= h <= n and 0 <= o <= n and (h == 0 or h >= o) and (n - h == 0 or n - h >= n - o))


def viajes(capacidad: int) -> dict:
    """Los viajes posibles con una barca de esa capacidad. Con capacidad 2 son los cinco de VIAJES."""
    if capacidad == 2:
        return dict(VIAJES)
    return {f"{dh}h{do}o": (dh, do) for dh in range(capacidad + 1) for do in range(capacidad + 1)
            if 1 <= dh + do <= capacidad and (dh == 0 or dh >= do)}


def sucesores_hobbits(n: int = 3, capacidad: int = 2):
    """Estados (hobbits a la izquierda, ogros a la izquierda, lado de la barca: 'I' o 'D').

    En la barca tampoco puede haber más ogros que hobbits (cuando hay algún hobbit); con
    capacidad 2 esa condición no elimina ningún viaje.
    """
    opciones = viajes(capacidad)

    def sucesores(estado):
        h, o, lado = estado
        signo = -1 if lado == "I" else 1
        salida = []
        for simbolo, (dh, do) in opciones.items():
            h2, o2 = h + signo * dh, o + signo * do
            if seguro(h2, o2, n):
                salida.append((simbolo, (h2, o2, "D" if lado == "I" else "I")))
        return salida
    return sucesores


def resolver_hobbits(n: int = 3, capacidad: int = 2):
    """La secuencia más corta de viajes que pasa a todos a la orilla derecha, o None."""
    padres, _ = explorar((n, n, "I"), sucesores_hobbits(n, capacidad))
    meta = (0, 0, "D")
    return camino(padres, meta) if meta in padres else None


def automata_hobbits(n: int = 3) -> Automata:
    """AFD (parcial) sobre {h, H, o, O, m}: acepta las secuencias de viajes que resuelven el problema.

    Una transición que falta es un viaje imposible o que deja a alguien en peligro.
    """
    inicial = (n, n, "I")
    padres, aristas = explorar(inicial, sucesores_hobbits(n, 2))
    nombre = {e: f"{e[0]}{e[1]}{e[2]}" for e in padres}
    final = {nombre[(0, 0, "D")]} if (0, 0, "D") in padres else set()
    return Automata(list(VIAJES), [nombre[e] for e in padres], nombre[inicial], final,
                    [(nombre[e], x, nombre[s]) for e, x, s in aristas], f"hobbits-{n}").validar()


def es_solucion_hobbits(palabra: str, n: int = 3) -> bool:
    """Comprueba una secuencia de viajes directamente con las reglas, sin el autómata."""
    h, o, lado = n, n, "I"
    for simbolo in palabra:
        if simbolo not in VIAJES:
            return False
        dh, do = VIAJES[simbolo]
        signo = -1 if lado == "I" else 1
        h, o, lado = h + signo * dh, o + signo * do, "D" if lado == "I" else "I"
        if not seguro(h, o, n):
            return False
    return (h, o, lado) == (0, 0, "D")


def codificar_hobbits(n: int, capacidad: int) -> str:
    """⟨n, k⟩ = 1ⁿ#1ᵏ: n hobbits, n ogros y una barca para k."""
    return "1" * n + "#" + "1" * capacidad


def decidir_hobbits(cadena: str) -> bool:
    """¿La cadena pertenece a L_HOBBITS = {1ⁿ#1ᵏ : n ≥ 1, k ≥ 1 y el problema tiene solución}?"""
    partes = cadena.split("#")
    if len(partes) != 2 or any(set(p) - {"1"} for p in partes) or not partes[0] or not partes[1]:
        return False
    return resolver_hobbits(len(partes[0]), len(partes[1])) is not None


# ======================================================================
# Diagramas (Mermaid, que GitHub dibuja en los documentos)
# ======================================================================

def mermaid(aut: Automata, etiquetas: dict | None = None, direccion: str = "LR", sin_lazos: bool = False) -> str:
    """El diagrama de estados de un autómata en la notación de Mermaid.

    Con ``sin_lazos`` se omiten las transiciones de un estado a sí mismo (acciones sin efecto).
    """
    ident = {q: f"s{k}" for k, q in enumerate(aut.estados)}
    lineas = [f"flowchart {direccion}", "    inicio(( )) --> " + ident[aut.inicial]]
    for q in aut.estados:
        forma = f'((("{q}")))' if q in aut.aceptacion else f'(("{q}"))'
        lineas.append(f"    {ident[q]}{forma}")
    grupos = {}
    for (q, a), destinos in aut.transiciones.items():
        for p in destinos:
            if sin_lazos and p == q:
                continue
            grupos.setdefault((q, p), []).append((etiquetas or {}).get(a, a))
    for (q, p), simbolos in grupos.items():
        lineas.append(f'    {ident[q]} -- "{", ".join(simbolos)}" --> {ident[p]}')
    return "\n".join(lineas)
