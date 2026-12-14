"""
Simulador de autómatas finitos con interfaz gráfica (Flet).

Este archivo solo conecta controles con el núcleo:

* automata.py  — la quíntupla, la simulación y las conversiones;
* formatos.py  — la lectura y escritura de .jff, .json y .xml;
* lenguajes.py — las operaciones de la Práctica 1;
* algoritmos.py — los algoritmos de la Práctica 3 con su registro paso a paso;
* expresiones.py — el analizador de expresiones regulares y las dos direcciones
  del teorema de Kleene (Práctica 4);
* validadores.py — los validadores de formatos reales (Práctica 4);
* visualizacion.py — las posiciones, la geometría de las flechas y los cuadros de
  la simulación gráfica (Práctica 5). Aquí solo se pinta lo que ese módulo calcula.
* pila.py — los autómatas de pila: definición, archivos .jff, exploración de las
  configuraciones y cuadros de la simulación (Práctica 6).
* equivalencia.py — la conversión de una gramática independiente del contexto en
  autómata de pila y la inversa, el analizador de la gramática y el reporte que
  compara los dos modelos (Práctica 7).
* turing.py — las máquinas de Turing: definición, validación, archivos .jff, ejecución
  con límite de pasos, descripciones instantáneas y reporte (Práctica 8).
* universal.py — la codificación ⟨M, w⟩ y la máquina de Turing universal (Prácticas 8 y 9).

Ninguna regla del autómata vive aquí; por eso el núcleo se prueba con pytest
sin abrir la interfaz.
"""

from __future__ import annotations

import math
import os
import pathlib

import flet as ft
import flet.canvas as cv

from automata import (
    LAMBDA,
    Automata,
    AutomataInvalido,
    desde_tabla,
    mostrar_cadena,
    mostrar_conjunto,
)
from algoritmos import (
    clausura_lambda,
    clausuras,
    construir_subconjuntos,
    eliminar_lambda,
    equivalentes_por_minimizacion,
    informe_lote,
    minimizar_afd,
    simular_directo,
    validar_lote,
)
from expresiones import (
    ErrorDeSintaxis,
    a_python,
    analizar,
    comparar_expresiones,
    de_expresion_a_minimo,
    eliminar_estados,
    escribir_expresion_jff,
    problemas_de_determinismo,
    transiciones_faltantes,
)
from formatos import FormatoInvalido, a_texto, desde_texto, posiciones, resumen_quintupla
from validadores import VALIDADORES
from equivalencia import (
    ACEPTA,
    COINCIDEN,
    DISCREPANCIA,
    INCONCLUSO,
    INICIO as INICIO_GIC,
    LECTURA as LECTURA_GIC,
    PRODUCCION as PRODUCCION_GIC,
    RECHAZA,
    SALIDA as SALIDA_GIC,
    SIN_COMPARAR,
    GramaticaInvalida,
    analizar,
    color_de,
    comparar as comparar_modelos,
    escribir_gramatica,
    gramatica_a_pila,
    leer_cadenas,
    leer_gramatica,
    nombre_variable,
    pila_a_gramatica,
    produccion_general,
    texto_produccion,
)
from gramaticas import leer_jff as leer_gramatica_jff
from pila import (
    CRITERIOS,
    ESTADO_FINAL,
    LIMITE as LIMITE_PILA,
    FormatoDePilaInvalido,
    SimulacionDePila,
    desde_definicion,
    ejemplo_anexo1,
    escribir_jff as escribir_pila_jff,
    escribir_transiciones,
    leer_jff as leer_pila_jff,
    mostrar_pila,
)
from turing import (
    ACEPTA as MT_ACEPTA,
    INCONCLUSO as MT_INCONCLUSO,
    LIMITE as LIMITE_MT,
    FormatoDeTuringInvalido,
    Simulacion as SimulacionMT,
    desde_definicion as mt_desde_definicion,
    escribir_jff as escribir_mt_jff,
    escribir_transiciones as escribir_transiciones_mt,
    leer_jff as leer_mt_jff,
    reporte as reporte_mt,
    reporte_markdown as reporte_mt_markdown,
    tabla_reporte as tabla_reporte_mt,
)
from universal import (
    LIMITE_U,
    CodificacionInvalida,
    codificar as codificar_mt,
    codificar_unaria,
    comparar as comparar_con_universal,
    comparar_pareja,
    construir_universal,
    decodificar as decodificar_mt,
    decodificar_cadena,
    decodificar_unaria,
    reporte_universal,
    reporte_universal_markdown,
    separar_pareja,
    tabla_reporte_universal,
    transiciones_aplicadas,
)
from visualizacion import (
    ALTO_RENGLON,
    CONVERSIONES,
    RADIO,
    RADIO_LAZO,
    SimulacionGrafica,
    calcular_posiciones,
    construir_escena,
    construir_escena_rotulada,
    convertir as convertir_para_dibujo,
    estado_en,
    mover_estado,
    posiciones_rotuladas,
)
from lenguajes import (
    cerradura_kleene,
    cerradura_positiva,
    parsear_alfabeto,
    prefijos,
    subcadenas,
    sufijos,
)

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CARPETA_EJEMPLOS = RAIZ / "automatas"
CARPETA_PILA = RAIZ / "pila"
CARPETA_GRAMATICAS = RAIZ / "gramaticas"
CARPETA_TURING = RAIZ / "turing"

# Modos de simulación de un autómata no determinista (ver docs/03-simulador.md).
TODOS_LOS_CAMINOS = "caminos"
CONVERTIR_A_AFD = "afd"


def mostrar(cadenas):
    return ", ".join(c if c else "λ" for c in cadenas) or "∅"


def ejemplos_disponibles() -> list[str]:
    if not CARPETA_EJEMPLOS.is_dir():
        return []
    return sorted(str(p.relative_to(CARPETA_EJEMPLOS)).replace(os.sep, "/")
                  for p in CARPETA_EJEMPLOS.rglob("*.jff"))


# ----------------------------------------------------------------------
# Dibujo del diagrama de transiciones
# ----------------------------------------------------------------------

def figuras(escena) -> list:
    """Convierte una Escena (visualizacion.py) en figuras del lienzo. No decide nada: solo pinta."""
    lapiz = ft.Paint(color=ft.Colors.BLUE_GREY_700, stroke_width=1.6, style=ft.PaintingStyle.STROKE)
    resaltado = ft.Paint(color=ft.Colors.DEEP_ORANGE_700, stroke_width=3.2, style=ft.PaintingStyle.STROKE)
    borde_activo = ft.Paint(color=ft.Colors.DEEP_ORANGE_700, stroke_width=3, style=ft.PaintingStyle.STROKE)
    lista = []

    def texto(x, y, valor, color=ft.Colors.BLACK, tam=12, negrita=False):
        return cv.Text(x, y, valor, style=ft.TextStyle(size=tam, color=color,
                                                        weight=ft.FontWeight.BOLD if negrita else None),
                       alignment=ft.Alignment.CENTER)

    def punta(x, y, ang, color):
        """Triángulo relleno con el vértice en (x, y) y apuntando en la dirección ``ang``."""
        relleno = ft.Paint(color=color, style=ft.PaintingStyle.FILL)
        return cv.Path([cv.Path.MoveTo(x, y),
                        cv.Path.LineTo(x - 11 * math.cos(ang - 0.38), y - 11 * math.sin(ang - 0.38)),
                        cv.Path.LineTo(x - 11 * math.cos(ang + 0.38), y - 11 * math.sin(ang + 0.38)),
                        cv.Path.Close()], paint=relleno)

    # Primero las flechas sin resaltar y después las resaltadas, para que estas queden encima.
    for arco in sorted(escena.arcos, key=lambda a: a.resaltado):
        pintura = resaltado if arco.resaltado else lapiz
        color = ft.Colors.DEEP_ORANGE_700 if arco.resaltado else ft.Colors.BLUE_GREY_700
        if arco.tipo == "lazo":
            lista.append(cv.Circle(arco.control[0], arco.control[1], RADIO_LAZO, pintura))
        elif arco.tipo == "curva":
            lista.append(cv.Path([cv.Path.MoveTo(*arco.inicio),
                                  cv.Path.QuadraticTo(arco.control[0], arco.control[1], *arco.fin)], paint=pintura))
        else:
            lista.append(cv.Line(arco.inicio[0], arco.inicio[1], arco.fin[0], arco.fin[1], pintura))
        lista.append(punta(arco.punta[0], arco.punta[1], arco.angulo, color))
        if arco.renglones:
            # Etiqueta de un autómata de pila: un renglón por transición; solo se resalta el usado.
            arriba = arco.etiqueta_en[1] - (len(arco.renglones) - 1) * ALTO_RENGLON / 2
            for k, (renglon, usado) in enumerate(arco.renglones):
                lista.append(texto(arco.etiqueta_en[0], arriba + k * ALTO_RENGLON - 2, renglon,
                                   color=ft.Colors.DEEP_ORANGE_900 if usado else ft.Colors.BLUE_900,
                                   negrita=usado))
            continue
        lista.append(texto(arco.etiqueta_en[0], arco.etiqueta_en[1] - 2, arco.etiqueta,
                           color=ft.Colors.DEEP_ORANGE_900 if arco.resaltado else ft.Colors.BLACK,
                           negrita=arco.resaltado))

    for n in escena.nodos:
        relleno = ft.Colors.AMBER_300 if n.activo else ft.Colors.WHITE
        lista.append(cv.Circle(n.x, n.y, RADIO, ft.Paint(color=relleno, style=ft.PaintingStyle.FILL)))
        lista.append(cv.Circle(n.x, n.y, RADIO, borde_activo if n.activo else lapiz))
        if n.aceptacion:
            lista.append(cv.Circle(n.x, n.y, RADIO - 4.5, lapiz))
        if n.inicial:
            lista.append(cv.Line(n.x - RADIO - 30, n.y, n.x - RADIO, n.y, lapiz))
            lista.append(punta(n.x - RADIO, n.y, 0.0, ft.Colors.BLUE_GREY_700))
        lista.append(texto(n.x, n.y - 2, n.rotulo, tam=11 if len(n.rotulo) <= 5 else 9, negrita=True))
    return lista


# Posiciones que el usuario dejó al arrastrar, por autómata: así no se pierden al cambiar de paso o de pestaña.
_posiciones_guardadas: dict = {}


class Lienzo:
    """Un autómata dibujado en un Canvas, con estados que se reubican arrastrándolos."""

    def __init__(self, aut: Automata, activos=frozenset(), usadas=(), ancho_minimo=0, alto_minimo=0,
                 rotulado=False):
        self.aut = aut
        self.activos, self.usadas = frozenset(activos), list(usadas)
        # Con ``rotulado`` (autómatas de pila) cada transición ocupa un renglón de la etiqueta.
        self.escena = construir_escena_rotulada if rotulado else construir_escena
        self.posiciones = posiciones_rotuladas if rotulado else calcular_posiciones
        self.clave = (rotulado, aut.nombre, tuple(aut.estados), aut.inicial, aut.num_transiciones())
        self.pos = dict(_posiciones_guardadas.get(self.clave) or self.posiciones(aut))
        self.arrastrado = None
        self.ancho, self.alto = ancho_minimo, alto_minimo
        self.canvas = cv.Canvas([])
        self.caja = ft.Container(self.canvas, bgcolor=ft.Colors.GREY_50,
                                 border=ft.Border.all(1, ft.Colors.GREY_300))
        self.control = ft.GestureDetector(content=self.caja, drag_interval=25, mouse_cursor=ft.MouseCursor.MOVE,
                                          on_pan_start=self._tomar, on_pan_update=self._arrastrar,
                                          on_pan_end=self._soltar)
        self.pintar()

    def pintar(self, actualizar=False):
        escena = self.escena(self.aut, self.pos, self.activos, self.usadas)
        self.pos = dict(escena.posiciones)
        _posiciones_guardadas[self.clave] = dict(self.pos)
        # Mientras se arrastra el lienzo no se encoge, para que el dibujo no salte.
        self.ancho, self.alto = max(self.ancho, escena.ancho), max(self.alto, escena.alto)
        self.canvas.shapes = figuras(escena)
        self.canvas.width = self.caja.width = self.ancho
        self.canvas.height = self.caja.height = self.alto
        if actualizar:
            self.control.update()

    def resaltar(self, activos=frozenset(), usadas=(), actualizar=False):
        self.activos, self.usadas = frozenset(activos), list(usadas)
        self.pintar(actualizar)

    def reacomodar(self):
        """Vuelve a las posiciones calculadas."""
        self.pos = self.posiciones(self.aut)
        self.ancho = self.alto = 0
        self.pintar(True)

    def _tomar(self, e):
        self.arrastrado = estado_en(self.pos, e.local_position.x, e.local_position.y, RADIO + 4)

    def _arrastrar(self, e):
        if self.arrastrado is None:
            return
        self.pos = mover_estado(self.pos, self.arrastrado, e.local_position.x, e.local_position.y)
        self.pintar(True)

    def _soltar(self, e):
        self.arrastrado = None


def diagrama(aut: Automata, activos=frozenset(), recientes=()) -> ft.Control:
    """Diagrama de transiciones arrastrable: ``activos`` se colorean y ``recientes`` son las
    transiciones (origen, símbolo, destino) que se acaban de tomar."""
    return Lienzo(aut, activos, recientes).control


def tabla_control(aut: Automata) -> ft.DataTable:
    return tabla_de_filas(aut.tabla())


def tabla_de_filas(filas, resaltar=None) -> ft.DataTable:
    """DataTable a partir de [encabezado, renglón, ...]; ``resaltar`` es el índice de un renglón."""
    return ft.DataTable(
        columns=[ft.DataColumn(ft.Text(c, weight=ft.FontWeight.BOLD)) for c in filas[0]],
        rows=[ft.DataRow([ft.DataCell(ft.Text(c, selectable=True)) for c in f],
                         color=ft.Colors.AMBER_50 if k == resaltar else None) for k, f in enumerate(filas[1:])],
        border=ft.Border.all(1, ft.Colors.GREY_400),
        horizontal_lines=ft.BorderSide(0.5, ft.Colors.GREY_300),
    )


# ----------------------------------------------------------------------
# Aplicación
# ----------------------------------------------------------------------

def main(page: ft.Page):
    page.title = ("Prácticas 2 a 9 — Simulador de autómatas finitos, expresiones regulares, autómatas de pila, "
                  "gramáticas y máquinas de Turing")
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO

    estado = {"aut": None, "pasos": [], "i": 0, "cadena": "", "simulado": None}
    selector = ft.FilePicker()
    page.services.append(selector)

    def avisar(mensaje, error=False):
        page.show_dialog(ft.SnackBar(ft.Text(mensaje), bgcolor=ft.Colors.RED_700 if error else None))

    # ------------------------------------------------------------------
    # Pestaña 1: definición del autómata
    # ------------------------------------------------------------------
    campo_sigma = ft.TextField(label="Alfabeto Σ (separado por comas)", value="a, b", width=320)
    campo_q = ft.TextField(label="Estados Q (separados por comas)", value="q0, q1", width=320)
    con_lambda = ft.Checkbox(label="Columna λ (AFND-λ)", value=True)
    lista_inicial = ft.Dropdown(label="Estado inicial q0", width=200)
    fila_finales = ft.Row(wrap=True)
    contenedor_tabla = ft.Column()
    celdas: dict[tuple[str, str], ft.TextField] = {}
    mensajes = ft.Text(color=ft.Colors.RED_700, selectable=True)

    def preparar_tabla(e=None, aut: Automata | None = None):
        """Rehace la tabla interactiva para el Σ y la Q escritos (o para ``aut``)."""
        if aut is not None:
            campo_sigma.value = ", ".join(aut.alfabeto)
            campo_q.value = ", ".join(aut.estados)
            con_lambda.value = aut.tiene_lambda
        sigma = [s.strip() for s in (campo_sigma.value or "").split(",") if s.strip()]
        estados = [s.strip() for s in (campo_q.value or "").split(",") if s.strip()]
        anteriores = {k: c.value for k, c in celdas.items()}
        columnas = sigma + ([LAMBDA] if con_lambda.value else [])
        lista_inicial.options = [ft.DropdownOption(q) for q in estados]
        if aut is not None:
            lista_inicial.value = aut.inicial
        elif lista_inicial.value not in estados:
            lista_inicial.value = estados[0] if estados else None
        marcados = {c.label for c in fila_finales.controls if c.value}
        if aut is not None:
            marcados = set(aut.aceptacion)
        fila_finales.controls = [ft.Checkbox(label=q, value=q in marcados) for q in estados]
        celdas.clear()
        renglones = []
        for q in estados:
            fila = [ft.DataCell(ft.Text(q, weight=ft.FontWeight.BOLD))]
            for a in columnas:
                if aut is not None:
                    valor = ", ".join(sorted(aut.destinos(q, a)))
                else:
                    valor = anteriores.get((q, a), "")
                celdas[q, a] = ft.TextField(value=valor, dense=True, width=110, hint_text="∅")
                fila.append(ft.DataCell(celdas[q, a]))
            renglones.append(ft.DataRow(fila))
        contenedor_tabla.controls = [ft.Row([ft.DataTable(
            columns=[ft.DataColumn(ft.Text("δ"))] + [ft.DataColumn(ft.Text(a or "λ")) for a in columnas],
            rows=renglones, border=ft.Border.all(1, ft.Colors.GREY_400))], scroll=ft.ScrollMode.AUTO)]
        page.update()

    def aplicar(e=None):
        try:
            aut = desde_tabla(campo_sigma.value, campo_q.value, lista_inicial.value or "",
                              {c.label for c in fila_finales.controls if c.value},
                              {k: c.value for k, c in celdas.items()},
                              nombre=(estado["aut"].nombre if estado["aut"] else "manual"))
        except AutomataInvalido as err:
            mensajes.value = str(err)
            page.update()
            return
        mensajes.value = ""
        fijar(aut, "Autómata definido manualmente.")

    def fijar(aut: Automata, aviso=None):
        estado["aut"] = aut
        estado["pasos"], estado["i"], estado["simulado"] = [], 0, None
        al_cambiar_automata()
        refrescar_vista()
        refrescar_simulacion()
        if aviso:
            avisar(aviso)
        page.update()

    # Importación y exportación
    lista_ejemplos = ft.Dropdown(label="Autómatas del repositorio", width=420, enable_filter=True,
                                 editable=True, options=[ft.DropdownOption(n) for n in ejemplos_disponibles()])

    def cargar_texto(texto, nombre_archivo):
        try:
            aut = desde_texto(texto, nombre_archivo)
        except (FormatoInvalido, AutomataInvalido, KeyError, TypeError) as err:
            avisar(f"No se pudo leer {nombre_archivo}: {err}", error=True)
            return
        preparar_tabla(aut=aut)
        fijar(aut, f"Cargado {nombre_archivo}: {aut.tipo} con {len(aut.estados)} estados.")
        pestanas.selected_index = 1
        page.update()

    def cargar_ejemplo(e):
        if lista_ejemplos.value:
            ruta = CARPETA_EJEMPLOS / lista_ejemplos.value
            cargar_texto(ruta.read_text(encoding="utf-8"), ruta.name)

    async def abrir_archivo(e):
        archivos = await selector.pick_files(allowed_extensions=["jff", "json", "xml"], with_data=True)
        if not archivos:
            return
        f = archivos[0]
        if f.bytes is not None:
            texto = bytes(f.bytes).decode("utf-8")
        elif f.path:
            texto = pathlib.Path(f.path).read_text(encoding="utf-8")
        else:
            avisar("El archivo no trajo contenido.", error=True)
            return
        cargar_texto(texto, f.name)

    async def guardar_archivo(nombre, datos: bytes):
        ruta = await selector.save_file(file_name=nombre, src_bytes=datos)
        # En escritorio save_file devuelve la ruta elegida; en web el navegador ya descargó.
        if ruta and not os.path.exists(ruta):
            pathlib.Path(ruta).write_bytes(datos)
        avisar(f"Guardado como {ruta or nombre}.")

    def exportador(ext):
        async def exportar(e):
            aut = estado["aut"]
            if aut is None:
                avisar("Primero defina o cargue un autómata.", error=True)
                return
            nombre = (aut.nombre or "automata") + ext
            await guardar_archivo(nombre, a_texto(aut, nombre).encode("utf-8"))
        return exportar

    pestana_definir = ft.Column([
        ft.Text("Definición del autómata M = (Q, Σ, δ, q0, F)", size=20, weight=ft.FontWeight.BOLD),
        ft.Row([campo_sigma, campo_q, con_lambda], wrap=True),
        ft.Row([ft.Button("Generar o actualizar la tabla", icon=ft.Icons.TABLE_CHART, on_click=preparar_tabla),
                lista_inicial]),
        ft.Text("Estados de aceptación F:"), fila_finales,
        ft.Text("Función de transición: escriba en cada celda los destinos separados por comas "
                "(vacío = ∅). La columna λ es la de las transiciones λ.", italic=True),
        contenedor_tabla,
        ft.Row([ft.FilledButton("Aplicar definición", icon=ft.Icons.CHECK, on_click=aplicar)]),
        mensajes,
        ft.Divider(),
        ft.Text("Importar y exportar", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([ft.Button("Abrir .jff / .json / .xml", icon=ft.Icons.UPLOAD_FILE, on_click=abrir_archivo),
                lista_ejemplos, ft.Button("Cargar", on_click=cargar_ejemplo)], wrap=True),
        ft.Row([ft.Button("Guardar .jff", icon=ft.Icons.SAVE, on_click=exportador(".jff")),
                ft.Button("Guardar .json", icon=ft.Icons.SAVE, on_click=exportador(".json")),
                ft.Button("Guardar .xml", icon=ft.Icons.SAVE, on_click=exportador(".xml"))], wrap=True),
    ], spacing=10)

    # ------------------------------------------------------------------
    # Pestaña 2: representación visual y conversiones
    # ------------------------------------------------------------------
    vista = ft.Column(spacing=10)

    def convertir(como):
        def accion(e):
            aut = estado["aut"]
            if aut is None:
                return
            try:
                if como == "lambda":
                    nuevo = aut.sin_lambda(nombre=f"{aut.nombre}_sin_lambda")
                elif como == "afd":
                    nuevo = aut.subconjuntos(nombre=f"{aut.nombre}_afd")
                elif como == "min":
                    nuevo = aut.minimizar(nombre=f"{aut.nombre}_min")
                else:
                    nuevo = aut.numerar(nombre=aut.nombre)
            except AutomataInvalido as err:
                avisar(str(err), error=True)
                return
            preparar_tabla(aut=nuevo)
            fijar(nuevo, f"Resultado: {nuevo.tipo} con {len(nuevo.estados)} estados "
                         f"(antes {len(aut.estados)}). Lenguaje {'igual' if nuevo.equivalente(aut) else 'DISTINTO'}.")
        return accion

    def refrescar_vista(activos=frozenset(), recientes=()):
        aut = estado["aut"]
        if aut is None:
            vista.controls = [ft.Text("Defina o cargue un autómata en la primera pestaña.")]
            return
        vista.controls = [
            ft.Text(f"{aut.nombre or 'Autómata'} — {aut.tipo}", size=20, weight=ft.FontWeight.BOLD),
            ft.Row([ft.Button("Quitar λ (AFND-λ → AFND)", on_click=convertir("lambda")),
                    ft.Button("Subconjuntos (→ AFD)", on_click=convertir("afd")),
                    ft.Button("Minimizar (Hopcroft)", on_click=convertir("min")),
                    ft.Button("Renombrar q0, q1, …", on_click=convertir("numerar"))], wrap=True),
            ft.Row([diagrama(aut, activos, recientes)], scroll=ft.ScrollMode.AUTO),
            ft.Row([tabla_control(aut)], scroll=ft.ScrollMode.AUTO),
            ft.Text(resumen_quintupla(aut), selectable=True, font_family="monospace", size=12),
        ]
        if aut.tiene_lambda:
            vista.controls.append(ft.Text(
                "λ-clausuras: " + "; ".join(f"Cl({q}) = {mostrar_conjunto(aut.clausura(q))}" for q in aut.estados),
                selectable=True))

    # ------------------------------------------------------------------
    # Pestaña 3: simulación paso a paso
    # ------------------------------------------------------------------
    campo_cadena = ft.TextField(label="Cadena w (vacía = λ)", width=320)
    modo = ft.RadioGroup(value=TODOS_LOS_CAMINOS, content=ft.Row([
        ft.Radio(value=TODOS_LOS_CAMINOS, label="Simulación directa (conjuntos de estados con cerradura λ)"),
        ft.Radio(value=CONVERTIR_A_AFD, label="Convertir a AFD y simular el AFD"),
    ]))
    veredicto = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    paso_actual = ft.Text(selectable=True, size=14)
    lista_traza = ft.Column(spacing=2)
    lista_caminos = ft.Column(spacing=2)
    diagrama_sim = ft.Row(scroll=ft.ScrollMode.AUTO)

    def automata_a_simular():
        aut = estado["aut"]
        if modo.value == CONVERTIR_A_AFD and not aut.es_determinista:
            return aut.subconjuntos(nombre=f"{aut.nombre}_afd")
        return aut

    def iniciar(e=None):
        aut = estado["aut"]
        if aut is None:
            avisar("Primero defina o cargue un autómata.", error=True)
            return None
        simulado = automata_a_simular()
        w = campo_cadena.value or ""
        fuera = [s for s in simulado.simbolos(w) if s not in simulado.alfabeto]
        if fuera:
            avisar(f"Símbolos fuera de Σ: {', '.join(sorted(set(fuera)))}. La cadena se rechazará.", error=True)
        estado.update(simulado=simulado, cadena=w, pasos=simulado.traza(w), i=0)
        lista_caminos.controls = []
        return simulado

    def validar(e):
        simulado = iniciar()
        if simulado is None:
            return
        estado["i"] = len(estado["pasos"]) - 1
        refrescar_simulacion(mostrar_caminos=True)
        page.update()

    def mover(delta):
        def accion(e):
            if not estado["pasos"] or estado["cadena"] != (campo_cadena.value or ""):
                if iniciar() is None:
                    return
                if delta > 0:
                    estado["i"] = 0
                    refrescar_simulacion()
                    page.update()
                    return
            estado["i"] = max(0, min(len(estado["pasos"]) - 1, estado["i"] + delta))
            refrescar_simulacion(mostrar_caminos=estado["i"] == len(estado["pasos"]) - 1)
            page.update()
        return accion

    def refrescar_simulacion(mostrar_caminos=False):
        simulado, pasos, i = estado["simulado"], estado["pasos"], estado["i"]
        if simulado is None or not pasos:
            veredicto.value = paso_actual.value = ""
            lista_traza.controls, lista_caminos.controls, diagrama_sim.controls = [], [], []
            return
        p = pasos[i]
        total = len(pasos) - 1
        simbolos = simulado.simbolos(estado["cadena"])
        leido, resto = simbolos[:i], simbolos[i:]
        texto = (f"Paso {i} de {total}. Leído: {mostrar_cadena(leido)} · Por leer: {mostrar_cadena(resto)}\n"
                 f"Estado(s) actual(es): {mostrar_conjunto(p.despues)}")
        if i > 0:
            texto += "\nTransición tomada: " + ("; ".join(f"δ({q}, {a}) ∋ {r}" for q, a, r in p.tomadas)
                                                 or f"ninguna: no hay δ(·, {p.simbolo}) desde {mostrar_conjunto(p.antes)}")
        if p.por_lambda:
            texto += "\nTransiciones λ seguidas: " + "; ".join(f"{q} -λ→ {r}" for q, _, r in p.por_lambda)
        if not simulado.es_determinista:
            directo = simular_directo(simulado, simbolos).pasos[i]
            texto += (f"\nActivos antes de la cerradura λ: {mostrar_conjunto(directo.antes)} · "
                      f"después de la cerradura λ: {mostrar_conjunto(directo.despues)}")
        paso_actual.value = texto
        if i == total:
            acepta = bool(p.despues & simulado.aceptacion)
            veredicto.value = f"«{mostrar_cadena(estado['cadena'])}» {'ACEPTADA' if acepta else 'RECHAZADA'}"
            veredicto.color = ft.Colors.GREEN_800 if acepta else ft.Colors.RED_800
        else:
            veredicto.value, veredicto.color = "Simulación en curso…", ft.Colors.BLUE_GREY_700
        lista_traza.controls = [ft.Text(
            f"{k}. " + (f"lee {x.simbolo}: " if k else "inicio: ") + f"{mostrar_conjunto(x.antes)} → "
            f"{mostrar_conjunto(x.despues)}", selectable=True,
            weight=ft.FontWeight.BOLD if k == i else None) for k, x in enumerate(pasos[: i + 1])]
        diagrama_sim.controls = [diagrama(simulado, p.despues, p.tomadas + p.por_lambda)]
        if mostrar_caminos and not simulado.es_determinista:
            caminos, truncado = simulado.caminos(estado["cadena"], limite=40)
            lista_caminos.controls = [ft.Text("Árbol de cómputo (todos los caminos):", weight=ft.FontWeight.BOLD)] + [
                ft.Text(("✔ " if c.acepta else ("✘ muere: " if c.leidos < len(simbolos) else "✘ ")) +
                        c.texto(simulado.inicial), selectable=True,
                        color=ft.Colors.GREEN_800 if c.acepta else ft.Colors.GREY_700) for c in caminos]
            if truncado:
                lista_caminos.controls.append(ft.Text("(se muestran solo los primeros 40 caminos)", italic=True))

    # Validación de varias cadenas (Práctica 3, apartado 2.5)
    salida_lote = ft.Column(spacing=2)
    lote = {"informe": "", "origen": ""}

    def mostrar_lote(texto, origen):
        aut = estado["aut"]
        if aut is None:
            avisar("Primero defina o cargue un autómata.", error=True)
            return
        resultados = validar_lote(aut, texto)
        lote.update(informe=informe_lote(aut, resultados, origen), origen=origen)
        aceptadas = sum(r.acepta for r in resultados)
        salida_lote.controls = [
            ft.Text(f"{origen}: {len(resultados)} cadenas, {aceptadas} aceptadas y "
                    f"{len(resultados) - aceptadas} rechazadas.", weight=ft.FontWeight.BOLD),
            ft.Row([tabla_de_filas(
                [["#", "Cadena", "Resultado"]] +
                [[str(r.linea), mostrar_cadena(r.cadena),
                  ("ACEPTADA" if r.acepta else "RECHAZADA") +
                  (f" (fuera de Σ: {', '.join(r.simbolos_fuera)})" if r.simbolos_fuera else "")]
                 for r in resultados])], scroll=ft.ScrollMode.AUTO),
        ]
        page.update()

    async def abrir_lote(e):
        archivos = await selector.pick_files(allowed_extensions=["txt"], with_data=True)
        if not archivos:
            return
        f = archivos[0]
        datos = bytes(f.bytes) if f.bytes is not None else pathlib.Path(f.path).read_bytes()
        mostrar_lote(datos.decode("utf-8-sig"), f.name)

    def lote_ejemplo(e):
        ruta = CARPETA_EJEMPLOS / "practica3" / "cadenas-ejemplo.txt"
        mostrar_lote(ruta.read_text(encoding="utf-8"), ruta.name)

    async def guardar_informe(e):
        if not lote["informe"]:
            avisar("Primero valide un archivo de cadenas.", error=True)
            return
        nombre = pathlib.Path(lote["origen"] or "cadenas").stem + "-informe.txt"
        datos = lote["informe"].encode("utf-8")
        ruta = await selector.save_file(file_name=nombre, src_bytes=datos)
        if ruta and not os.path.exists(ruta):
            pathlib.Path(ruta).write_bytes(datos)
        avisar(f"Informe guardado como {ruta or nombre}.")

    pestana_simular = ft.Column([
        ft.Text("Simulación y validación de cadenas", size=20, weight=ft.FontWeight.BOLD),
        ft.Row([campo_cadena, ft.FilledButton("Validar", icon=ft.Icons.PLAY_ARROW, on_click=validar)]),
        ft.Text("Para un autómata no determinista:"), modo,
        ft.Row([ft.Button("Reiniciar", icon=ft.Icons.RESTART_ALT, on_click=mover(-10 ** 6)),
                ft.Button("Paso anterior", icon=ft.Icons.NAVIGATE_BEFORE, on_click=mover(-1)),
                ft.Button("Siguiente paso", icon=ft.Icons.NAVIGATE_NEXT, on_click=mover(1)),
                ft.Button("Hasta el final", icon=ft.Icons.SKIP_NEXT, on_click=mover(10 ** 6))], wrap=True),
        veredicto, paso_actual, diagrama_sim,
        ft.Text("Traza del recorrido:", weight=ft.FontWeight.BOLD), lista_traza, lista_caminos,
        ft.Divider(),
        ft.Text("Validación de varias cadenas", size=18, weight=ft.FontWeight.BOLD),
        ft.Text("Archivo de texto con una cadena por línea (línea vacía o λ = cadena vacía; # = comentario).",
                italic=True),
        ft.Row([ft.Button("Cargar archivo de cadenas (.txt)", icon=ft.Icons.UPLOAD_FILE, on_click=abrir_lote),
                ft.Button("Usar cadenas-ejemplo.txt", on_click=lote_ejemplo),
                ft.Button("Guardar informe", icon=ft.Icons.SAVE, on_click=guardar_informe)], wrap=True),
        salida_lote,
    ], spacing=10)

    # ------------------------------------------------------------------
    # Pestaña 5: algoritmos de la Práctica 3 paso a paso
    # ------------------------------------------------------------------
    algoritmo = ft.Dropdown(label="Algoritmo", width=330, value="clausura", options=[
        ft.DropdownOption(key="clausura", text="2.1 Cerradura λ"),
        ft.DropdownOption(key="lambda", text="2.2 Eliminación de transiciones λ"),
        ft.DropdownOption(key="subconjuntos", text="2.3 Construcción de subconjuntos"),
        ft.DropdownOption(key="minimizar", text="2.4 Minimización de AFD"),
        ft.DropdownOption(key="equivalencia", text="2.4 Equivalencia de dos autómatas"),
    ])
    estado_cl = ft.Dropdown(label="Estado para Cl(q)", width=200)
    segundo = ft.Dropdown(label="Segundo autómata (equivalencia)", width=420, enable_filter=True, editable=True,
                          options=[ft.DropdownOption(n) for n in ejemplos_disponibles()])
    titulo_paso = ft.Text(size=16, weight=ft.FontWeight.BOLD)
    texto_paso = ft.Column(spacing=2)
    tabla_paso = ft.Row(scroll=ft.ScrollMode.AUTO)
    diagrama_paso = ft.Row(scroll=ft.ScrollMode.AUTO, wrap=True)
    pap = {"pasos": [], "i": 0, "resultado": None}

    def paso(texto, tabla=None, resaltar=None, aut=None, activos=frozenset(), recientes=()):
        return {"texto": texto, "tabla": tabla, "resaltar": resaltar, "aut": aut,
                "activos": activos, "recientes": recientes}

    def pasos_clausura(aut):
        q = estado_cl.value if estado_cl.value in aut.estados else aut.inicial
        c = clausura_lambda(aut, q)
        todas = clausuras(aut)
        tabla = [["q", "Cl(q)"]] + [[r, mostrar_conjunto(x.resultado)] for r, x in todas.items()]
        lista = [paso(t, None, None, aut, conj, [(o, LAMBDA, d) for o, d in c.arcos if d in conj])
                 for t, conj in zip(c.pasos, c.conjuntos)]
        lista.append(paso(f"Cl({q}) = {mostrar_conjunto(c.resultado)}. Cerraduras de todos los estados:",
                          tabla, aut.estados.index(q), aut, c.resultado, [(o, LAMBDA, d) for o, d in c.arcos]))
        return lista, None

    def pasos_lambda(aut):
        r = eliminar_lambda(aut)
        nuevo = r.automata
        cab = ["q", "Cl(q)"] + [f"δ'(q, {a})" for a in aut.alfabeto] + ["¿F'?"]
        filas = [[f.estado, mostrar_conjunto(f.clausura)] + [mostrar_conjunto(f.destinos[a]) for a in aut.alfabeto]
                 + ["sí" if f.aceptacion else ""] for f in r.filas]
        lista = [paso("Se calculan las cerraduras: " + "; ".join(
            f"Cl({f.estado}) = {mostrar_conjunto(f.clausura)}" for f in r.filas) + ".", None, None, aut)]
        for k, linea in enumerate(r.describir()):
            f = r.filas[k]
            agregadas = [t for t in r.agregadas if t[0] == f.estado]
            linea += (" Se añaden: " + ", ".join(f"{q} -{a}→ {p}" for q, a, p in agregadas) + "."
                      if agregadas else " No se añaden transiciones.")
            if f.estado in r.nuevas_aceptacion:
                linea += f" {f.estado} pasa a ser de aceptación: Cl({f.estado}) contiene un estado de F."
            lista.append(paso(linea, [cab] + filas[: k + 1], k, aut, f.clausura))
        lista.append(paso(
            f"Resultado: AFN sin λ con {len(nuevo.estados)} estados. Se quitaron {len(r.quitadas)} transiciones λ "
            f"y se añadieron {len(r.agregadas)} transiciones. Nuevos estados de aceptación: "
            f"{', '.join(r.nuevas_aceptacion) or 'ninguno'}.", [cab] + filas, None, nuevo,
            frozenset(r.nuevas_aceptacion), r.agregadas))
        return lista, nuevo

    def pasos_subconjuntos(aut):
        r = construir_subconjuntos(aut)
        afd = r.automata
        cab = ["Estado del AFD"] + list(aut.alfabeto) + ["¿Aceptación?"]
        filas = []
        lista = [paso(f"Estado inicial del AFD: {r.nombres[r.filas[0].conjunto]}"
                      + (" (la cerradura λ de q0)." if aut.tiene_lambda else "."), None, None, aut,
                      r.filas[0].conjunto)]
        for k, (f, linea) in enumerate(zip(r.filas, r.describir())):
            filas.append([("→" if k == 0 else "") + r.nombres[f.conjunto]] +
                         [r.nombres.get(f.destinos[a], "∅") for a in aut.alfabeto] +
                         [f"sí: S ∩ F = {mostrar_conjunto(f.razon)}" if f.aceptacion else "no: S ∩ F = ∅"])
            lista.append(paso(linea, [cab] + [list(x) for x in filas], k, aut, f.conjunto))
        lista.append(paso(f"No quedan subconjuntos por procesar: el AFD tiene {len(afd.estados)} estados "
                          f"alcanzables (de 2^{len(aut.estados)} = {2 ** len(aut.estados)} posibles).",
                          [cab] + filas, None, afd))
        return lista, afd

    def pasos_minimizar(aut):
        r = minimizar_afd(aut)
        base, minimo = r.base, r.automata
        lineas = r.describir()
        lista = [paso("\n".join(lineas[: 2 if r.sumidero else 1]), None, None, base)]
        desplaz = 2 if r.sumidero else 1
        for k, ronda in enumerate(r.rondas):
            cab = ["Bloque", "Estados", "¿Aceptación?"]
            filas = [[f"B{j}", ", ".join(q for q in base.estados if q in b),
                      "sí" if b & base.aceptacion else "no"] for j, b in enumerate(ronda.bloques)]
            lista.append(paso(lineas[desplaz + k], [cab] + filas, None, base))
        lista.append(paso(lineas[-1] + f" AFD mínimo: {len(minimo.estados)} estados (el AFD tenía "
                          f"{len(aut.estados)}).", None, None, minimo))
        return lista, minimo

    def pasos_equivalencia(aut):
        if not segundo.value:
            raise AutomataInvalido("Elija el segundo autómata en la lista.")
        ruta = CARPETA_EJEMPLOS / segundo.value
        otro = desde_texto(ruta.read_text(encoding="utf-8"), ruta.name)
        r = equivalentes_por_minimizacion(aut, otro)
        lista = [paso(f"Se lleva cada autómata a su AFD mínimo. Primero: {aut.nombre} → "
                      f"{len(r.minimo1.automata.estados)} estados.", None, None, r.minimo1.automata),
                 paso(f"Segundo: {otro.nombre} → {len(r.minimo2.automata.estados)} estados.", None, None,
                      r.minimo2.automata),
                 paso(("EQUIVALENTES. " if r.equivalentes else "NO EQUIVALENTES. ") + r.motivo, None, None,
                      r.minimo1.automata)]
        return lista, None

    GENERADORES = {"clausura": pasos_clausura, "lambda": pasos_lambda, "subconjuntos": pasos_subconjuntos,
                   "minimizar": pasos_minimizar, "equivalencia": pasos_equivalencia}

    def calcular(e=None):
        aut = estado["aut"]
        if aut is None:
            avisar("Primero defina o cargue un autómata.", error=True)
            return
        try:
            pap["pasos"], pap["resultado"] = GENERADORES[algoritmo.value](aut)
        except (AutomataInvalido, FormatoInvalido, OSError) as err:
            avisar(str(err), error=True)
            return
        pap["i"] = 0
        mostrar_paso()

    def mover_paso(delta):
        def accion(e):
            if not pap["pasos"]:
                calcular()
                return
            pap["i"] = max(0, min(len(pap["pasos"]) - 1, pap["i"] + delta))
            mostrar_paso()
        return accion

    def usar_resultado(e):
        if pap["resultado"] is None:
            avisar("Este algoritmo no produce un autómata nuevo (o aún no se ha calculado).", error=True)
            return
        preparar_tabla(aut=pap["resultado"])
        fijar(pap["resultado"], f"Ahora se trabaja con {pap['resultado'].nombre}.")

    def mostrar_paso():
        pasos, i = pap["pasos"], pap["i"]
        p = pasos[i]
        titulo_paso.value = f"Paso {i + 1} de {len(pasos)}"
        texto_paso.controls = [ft.Text(x["texto"], selectable=True, weight=ft.FontWeight.BOLD if k == i else None,
                                       color=None if k == i else ft.Colors.GREY_700)
                               for k, x in enumerate(pasos[: i + 1])]
        tabla_paso.controls = [tabla_de_filas(p["tabla"], p["resaltar"])] if p["tabla"] else []
        diagrama_paso.controls = [diagrama(p["aut"], p["activos"], p["recientes"])] if p["aut"] else []
        page.update()

    def al_cambiar_automata():
        aut = estado["aut"]
        estado_cl.options = [ft.DropdownOption(q) for q in aut.estados] if aut else []
        if aut and estado_cl.value not in aut.estados:
            estado_cl.value = aut.inicial
        pap["pasos"], pap["resultado"] = [], None
        titulo_paso.value = ""
        texto_paso.controls, tabla_paso.controls, diagrama_paso.controls = [], [], []
        if origen_g.value == "actual":
            dibujar_g(actualizar=False)

    pestana_algoritmos = ft.Column([
        ft.Text("Algoritmos de la Práctica 3, paso a paso", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Se aplican al autómata actual (definido o importado de un .jff en la pestaña 1).", italic=True),
        ft.Row([algoritmo, estado_cl, segundo], wrap=True),
        ft.Row([ft.FilledButton("Calcular", icon=ft.Icons.PLAY_ARROW, on_click=calcular),
                ft.Button("Paso anterior", icon=ft.Icons.NAVIGATE_BEFORE, on_click=mover_paso(-1)),
                ft.Button("Siguiente paso", icon=ft.Icons.NAVIGATE_NEXT, on_click=mover_paso(1)),
                ft.Button("Hasta el final", icon=ft.Icons.SKIP_NEXT, on_click=mover_paso(10 ** 6)),
                ft.Button("Usar el resultado", icon=ft.Icons.CHECK, on_click=usar_resultado)], wrap=True),
        titulo_paso, texto_paso, tabla_paso, diagrama_paso,
    ], spacing=10)

    # ------------------------------------------------------------------
    # Pestaña 4: operaciones de la Práctica 1
    # ------------------------------------------------------------------
    entrada_w = ft.TextField(label="Cadena", width=260)
    salida_w = ft.Text(selectable=True)
    entrada_sigma = ft.TextField(label="Alfabeto (comas)", width=200, value="a, b")
    entrada_n = ft.TextField(label="Longitud máxima", width=150, value="3")
    salida_l = ft.Text(selectable=True)

    def desde_automata(e):
        if estado["aut"] is not None:
            entrada_sigma.value = ", ".join(estado["aut"].alfabeto)
            page.update()

    def operar_cadena(e):
        w = entrada_w.value or ""
        salida_w.value = (f"Prefijos: {mostrar(prefijos(w))}\n\nSufijos: {mostrar(sufijos(w))}\n\n"
                          f"Subcadenas: {mostrar(subcadenas(w))}")
        page.update()

    def operar_lenguaje(e):
        try:
            sigma = parsear_alfabeto(entrada_sigma.value or "")
            n = int(entrada_n.value)
            kleene, positiva = cerradura_kleene(sigma, n), cerradura_positiva(sigma, n)
            texto = f"Σ* hasta longitud {n} ({len(kleene)}): {mostrar(kleene)}\n\nΣ⁺ ({len(positiva)}): {mostrar(positiva)}"
            aut = estado["aut"]
            if aut is not None and set(sigma) == set(aut.alfabeto):
                aceptadas = [w for w in kleene if aut.acepta(w)]
                texto += f"\n\nDe Σ* hasta longitud {n}, L(M) contiene ({len(aceptadas)}): {mostrar(aceptadas)}"
            salida_l.value = texto
        except ValueError as err:
            salida_l.value = f"Error: {err}"
        page.update()

    pestana_lenguajes = ft.Column([
        ft.Text("Operaciones sobre cadenas y lenguajes (Práctica 1)", size=20, weight=ft.FontWeight.BOLD),
        ft.Row([entrada_w, ft.Button("Prefijos, sufijos y subcadenas", on_click=operar_cadena)], wrap=True),
        salida_w, ft.Divider(),
        ft.Row([entrada_sigma, entrada_n, ft.Button("Usar Σ del autómata", on_click=desde_automata),
                ft.Button("Cerraduras de Kleene y positiva", on_click=operar_lenguaje)], wrap=True),
        salida_l,
    ], spacing=10)

    # ------------------------------------------------------------------
    # Visor de pasos reutilizable (Práctica 4): texto acumulado, tabla y diagrama
    # ------------------------------------------------------------------
    class Visor:
        def __init__(self, titulo_fila=""):
            self.titulo = ft.Text(size=16, weight=ft.FontWeight.BOLD)
            self.texto = ft.Column(spacing=2)
            self.tabla = ft.Row(scroll=ft.ScrollMode.AUTO)
            self.diagrama = ft.Row(scroll=ft.ScrollMode.AUTO, wrap=True)
            self.pasos, self.i = [], 0
            self.botones = ft.Row([
                ft.Button("Paso anterior", icon=ft.Icons.NAVIGATE_BEFORE, on_click=self.mover(-1)),
                ft.Button("Siguiente paso", icon=ft.Icons.NAVIGATE_NEXT, on_click=self.mover(1)),
                ft.Button("Hasta el final", icon=ft.Icons.SKIP_NEXT, on_click=self.mover(10 ** 6)),
                ft.Button("Reiniciar", icon=ft.Icons.RESTART_ALT, on_click=self.mover(-10 ** 6)),
            ], wrap=True)
            self.controles = [self.botones, self.titulo, self.texto, self.tabla, self.diagrama]

        def cargar(self, pasos, al_final=False):
            self.pasos, self.i = pasos, (len(pasos) - 1 if al_final else 0)
            self.mostrar()

        def limpiar(self):
            self.pasos, self.i = [], 0
            self.titulo.value = ""
            self.texto.controls, self.tabla.controls, self.diagrama.controls = [], [], []

        def mover(self, delta):
            def accion(e):
                if not self.pasos:
                    return
                self.i = max(0, min(len(self.pasos) - 1, self.i + delta))
                self.mostrar()
                page.update()
            return accion

        def mostrar(self):
            if not self.pasos:
                self.limpiar()
                return
            p = self.pasos[self.i]
            self.titulo.value = f"Paso {self.i + 1} de {len(self.pasos)}"
            self.texto.controls = [ft.Text(x["texto"], selectable=True,
                                           weight=ft.FontWeight.BOLD if k == self.i else None,
                                           color=None if k == self.i else ft.Colors.GREY_700)
                                   for k, x in enumerate(self.pasos[: self.i + 1])]
            self.tabla.controls = [tabla_de_filas(p["tabla"], p["resaltar"])] if p["tabla"] else []
            self.diagrama.controls = [diagrama(p["aut"], p["activos"], p["recientes"])] if p["aut"] else []

    def leer_clases(texto: str) -> dict:
        """«D = 0123456789; L = abc» → {"D": "0123456789", "L": "abc"}."""
        clases = {}
        for parte in (texto or "").replace("\n", ";").split(";"):
            if "=" not in parte:
                continue
            nombre, miembros = parte.split("=", 1)
            nombre = nombre.strip()
            if nombre:
                clases[nombre] = miembros.strip().replace("␣", " ")
        return clases

    def tabla_etiquetas(paso_elim):
        """Tabla R(p, r) del autómata generalizado."""
        q = paso_elim.estados
        filas = [["R(p, r)"] + q]
        for p in q:
            filas.append([p] + [str(paso_elim.etiquetas.get((p, r), "∅")) for r in q])
        return filas

    # ------------------------------------------------------------------
    # Pestaña 6: de expresión regular a autómata (Práctica 4, Ejercicio 2)
    # ------------------------------------------------------------------
    campo_er = ft.TextField(label="Expresión regular (notación del curso)", value="(a+b)*abb", width=520)
    campo_clases = ft.TextField(label="Clases de símbolos (opcional): D = 0123456789; L = abc", width=520)
    campo_sigma_er = ft.TextField(label="Σ (opcional, separado por comas)", width=260)
    error_er = ft.Text(color=ft.Colors.RED_700, selectable=True, font_family="monospace")
    resumen_er = ft.Text(selectable=True)
    visor_er = Visor()
    etapa_er = ft.Dropdown(label="Autómata", width=220, value="min", options=[
        ft.DropdownOption(key="afn-lambda", text="AFN-λ (parte I de Kleene)"),
        ft.DropdownOption(key="afn", text="AFN sin λ (2.2)"),
        ft.DropdownOption(key="afd", text="AFD por subconjuntos (2.3)"),
        ft.DropdownOption(key="min", text="AFD mínimo (2.4)"),
    ])
    vista_etapa = ft.Column(spacing=6)
    campo_w_er = ft.TextField(label="Cadena a validar (vacía = λ)", width=320)
    campo_lote_er = ft.TextField(label="Varias cadenas, una por línea", multiline=True, min_lines=3, max_lines=8,
                                 width=320)
    salida_w_er = ft.Column(spacing=2)
    er = {"cadena": None}

    def automatas_de_la_cadena():
        c = er["cadena"]
        return {"afn-lambda": c.afn_lambda, "afn": c.cadena.sin_lambda.automata,
                "afd": c.cadena.subconjuntos.automata, "min": c.minimo}

    def construir_er(e=None):
        texto = campo_er.value or ""
        try:
            clases = leer_clases(campo_clases.value)
            sigma = [s.strip() for s in (campo_sigma_er.value or "").split(",") if s.strip()] or None
            c = de_expresion_a_minimo(texto, clases, sigma)
        except ErrorDeSintaxis as err:
            error_er.value = f"Expresión mal formada. {err}\n{err.senalar()}"
            resumen_er.value = ""
            er["cadena"] = None
            visor_er.limpiar()
            vista_etapa.controls, salida_w_er.controls = [], []
            page.update()
            return
        except (AutomataInvalido, ValueError) as err:
            error_er.value = str(err)
            page.update()
            return
        error_er.value = ""
        er["cadena"] = c
        t = c.tamanos()
        resumen_er.value = (f"Árbol: {c.expresion}   ·   Patrón de re: {a_python(c.expresion)}\n"
                            f"Σ = {{{', '.join(c.afn_lambda.alfabeto)}}}   ·   Estados: AFN-λ {t['AFN-λ']} → "
                            f"AFN {t['AFN']} → AFD {t['AFD']} → AFD mínimo {t['AFD mínimo']}")
        pasos = []
        for p in c.construccion.pasos:
            pasos.append(paso(f"Paso {p.numero}: N({p.expresion}), {p.regla}: {p.descripcion}", None, None,
                              p.automata, frozenset({p.inicial, p.final}), p.nuevas))
        pasos.append(paso(f"AFN-λ completo: {len(c.afn_lambda.estados)} estados, inicial {c.afn_lambda.inicial}, "
                          f"final {', '.join(c.afn_lambda.aceptacion)}.", None, None, c.afn_lambda))
        visor_er.cargar(pasos)
        mostrar_etapa()
        salida_w_er.controls = []
        page.update()

    def mostrar_etapa(e=None):
        if er["cadena"] is None:
            vista_etapa.controls = []
            return
        m = automatas_de_la_cadena()[etapa_er.value]
        vista_etapa.controls = [
            ft.Text(f"{etapa_er.value}: {m.tipo} con {len(m.estados)} estados y {m.num_transiciones()} "
                    f"transiciones", weight=ft.FontWeight.BOLD),
            ft.Row([diagrama(m)], scroll=ft.ScrollMode.AUTO),
            ft.Row([tabla_control(m)], scroll=ft.ScrollMode.AUTO),
        ]
        page.update()

    etapa_er.on_select = mostrar_etapa

    async def guardar_etapa(e):
        if er["cadena"] is None:
            avisar("Primero construya una expresión.", error=True)
            return
        m = automatas_de_la_cadena()[etapa_er.value]
        nombre = f"{er['cadena'].afn_lambda.nombre}-{etapa_er.value}.jff"
        await guardar_archivo(nombre, a_texto(m, nombre).encode("utf-8"))

    async def guardar_er(e):
        if er["cadena"] is None:
            avisar("Primero construya una expresión.", error=True)
            return
        await guardar_archivo(f"{er['cadena'].afn_lambda.nombre}-ER.jff",
                              escribir_expresion_jff(er["cadena"].expresion).encode("utf-8"))

    def usar_etapa(e):
        if er["cadena"] is None:
            avisar("Primero construya una expresión.", error=True)
            return
        m = automatas_de_la_cadena()[etapa_er.value].copia(f"{er['cadena'].afn_lambda.nombre}-{etapa_er.value}")
        preparar_tabla(aut=m)
        fijar(m, f"Ahora se trabaja con {m.nombre} en las demás pestañas.")

    def validar_er(e):
        if er["cadena"] is None:
            avisar("Primero construya una expresión.", error=True)
            return
        c = er["cadena"]
        m = c.minimo
        w = campo_w_er.value or ""
        tz = m.traza(w)
        recorrido = " → ".join(next(iter(p.despues)) if p.despues else "∅" for p in tz)
        acepta = m.acepta(w)
        salida_w_er.controls = [ft.Text(
            f"«{mostrar_cadena(w)}» {'ACEPTADA' if acepta else 'RECHAZADA'} por el AFD mínimo de {c.expresion}. "
            f"Recorrido: {recorrido}. re.fullmatch: {'coincide' if bool(a_python_fullmatch(c, w)) == acepta else 'DISCREPA'}.",
            weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_800 if acepta else ft.Colors.RED_800, selectable=True)]
        lote = [l.strip() for l in (campo_lote_er.value or "").splitlines() if not l.strip().startswith("#")]
        if any(campo_lote_er.value or ""):
            filas = [["#", "Cadena", "AFD mínimo", "re.fullmatch"]]
            for k, linea in enumerate(lote, 1):
                x = "" if linea == "λ" else linea
                filas.append([str(k), mostrar_cadena(x), "ACEPTADA" if m.acepta(x) else "RECHAZADA",
                              "acepta" if a_python_fullmatch(c, x) else "rechaza"])
            salida_w_er.controls.append(ft.Row([tabla_de_filas(filas)], scroll=ft.ScrollMode.AUTO))
        page.update()

    def a_python_fullmatch(c, w):
        import re as _re
        return _re.fullmatch(a_python(c.expresion), w) is not None

    pestana_er = ft.Column([
        ft.Text("De expresión regular a autómata (teorema de Kleene, parte I)", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Notación: + unión, yuxtaposición concatenación, * cerradura, λ (o ! o ε) palabra vacía, ∅ lenguaje "
                "vacío, paréntesis; ␣ es un espacio literal y \\+ \\* \\( \\) \\\\ son esos caracteres como símbolos.",
                italic=True),
        ft.Row([campo_er, campo_clases], wrap=True),
        ft.Row([campo_sigma_er, ft.FilledButton("Analizar y construir", icon=ft.Icons.PLAY_ARROW,
                                                on_click=construir_er)], wrap=True),
        error_er, resumen_er,
        ft.Text("Construcción paso a paso (cada autómata parcial N(r); en naranja las transiciones nuevas):",
                weight=ft.FontWeight.BOLD),
        *visor_er.controles,
        ft.Divider(),
        ft.Text("Autómatas obtenidos con los algoritmos de la Práctica 3", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([etapa_er, ft.Button("Guardar este autómata .jff", icon=ft.Icons.SAVE, on_click=guardar_etapa),
                ft.Button("Guardar la expresión .jff", icon=ft.Icons.SAVE, on_click=guardar_er),
                ft.Button("Usar en las demás pestañas", icon=ft.Icons.CHECK, on_click=usar_etapa)], wrap=True),
        vista_etapa,
        ft.Divider(),
        ft.Text("Validar cadenas contra la expresión (con el AFD mínimo)", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([campo_w_er, campo_lote_er, ft.FilledButton("Validar", icon=ft.Icons.PLAY_ARROW, on_click=validar_er)],
               wrap=True, vertical_alignment=ft.CrossAxisAlignment.START),
        salida_w_er,
    ], spacing=10)

    # ------------------------------------------------------------------
    # Pestaña 7: de autómata a expresión regular (Práctica 4, Ejercicio 3)
    # ------------------------------------------------------------------
    campo_orden = ft.TextField(label="Orden de eliminación (opcional, separado por comas)", width=420)
    diagnostico = ft.Text(selectable=True)
    visor_afd = Visor()
    expresion_final = ft.Text(size=16, weight=ft.FontWeight.BOLD, selectable=True)
    campo_otra = ft.TextField(label="Expresión con la que comparar (p. ej. la de JFLAP)", width=420)
    salida_comparacion = ft.Text(selectable=True)
    elim = {"resultado": None}

    def calcular_elim(e=None):
        aut = estado["aut"]
        if aut is None:
            avisar("Primero cargue un autómata en la pestaña 1.", error=True)
            return
        problemas = problemas_de_determinismo(aut)
        if problemas:
            diagnostico.value = (f"{aut.nombre}: NO es determinista; no se puede aplicar el método hasta corregirlo "
                                 "(o conviértalo con la pestaña 5).\n" + "\n".join(problemas))
            diagnostico.color = ft.Colors.RED_800
            visor_afd.limpiar()
            expresion_final.value = salida_comparacion.value = ""
            elim["resultado"] = None
            page.update()
            return
        faltan = transiciones_faltantes(aut)
        diagnostico.value = (f"{aut.nombre}: es determinista (sin transiciones λ y a lo sumo un destino por "
                             f"estado y símbolo)." + (f" δ es parcial en {len(faltan)} pares, que se tratan como ∅ "
                                                      "(sumidero implícito)." if faltan else " δ es total."))
        diagnostico.color = ft.Colors.GREEN_800
        orden = [s.strip() for s in (campo_orden.value or "").split(",") if s.strip()] or None
        try:
            r = eliminar_estados(aut, orden)
        except AutomataInvalido as err:
            avisar(str(err), error=True)
            return
        elim["resultado"] = r
        pasos = []
        for p in r.pasos:
            g = p.generalizado()
            texto = p.titulo + ("." if not p.detalles else ":\n   " + "\n   ".join(p.detalles))
            pasos.append(paso(texto, tabla_etiquetas(p), None, g, frozenset({p.eliminado} if p.eliminado else ())))
        visor_afd.cargar(pasos)
        expresion_final.value = f"Expresión regular de {aut.nombre}: {r.expresion}"
        salida_comparacion.value = ""
        page.update()

    def comparar(e):
        r = elim["resultado"]
        if r is None:
            avisar("Primero calcule la expresión.", error=True)
            return
        otra = campo_otra.value or ""
        try:
            c = comparar_expresiones(str(r.expresion), otra)
        except ErrorDeSintaxis as err:
            salida_comparacion.value = f"La expresión a comparar está mal formada. {err}\n{err.senalar()}"
            page.update()
            return
        t1, t2 = c.primera.tamanos(), c.segunda.tamanos()
        salida_comparacion.value = (
            f"{'EQUIVALENTES' if c.equivalentes else 'NO EQUIVALENTES'}. {c.resultado.motivo}\n"
            f"Obtenida: {r.expresion} → AFN-λ {t1['AFN-λ']} → AFD {t1['AFD']} → mínimo {t1['AFD mínimo']} estados.\n"
            f"Comparada: {c.segunda.expresion} → AFN-λ {t2['AFN-λ']} → AFD {t2['AFD']} → mínimo {t2['AFD mínimo']} estados.")
        page.update()

    async def guardar_er_obtenida(e):
        r = elim["resultado"]
        if r is None:
            avisar("Primero calcule la expresión.", error=True)
            return
        await guardar_archivo(f"{r.automata.nombre}-ER.jff", escribir_expresion_jff(r.expresion).encode("utf-8"))

    pestana_afd_er = ft.Column([
        ft.Text("De autómata a expresión regular (teorema de Kleene, parte II)", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Se aplica al autómata actual (importado de un .jff en la pestaña 1). Primero se verifica que sea "
                "determinista; después se eliminan los estados uno por uno y se muestra el autómata generalizado "
                "tras cada eliminación.", italic=True),
        ft.Row([campo_orden, ft.FilledButton("Verificar y calcular", icon=ft.Icons.PLAY_ARROW, on_click=calcular_elim),
                ft.Button("Guardar la expresión .jff", icon=ft.Icons.SAVE, on_click=guardar_er_obtenida)], wrap=True),
        diagnostico,
        *visor_afd.controles,
        expresion_final,
        ft.Divider(),
        ft.Text("Comparar con otra expresión (AFD mínimos isomorfos, Práctica 3 § 2.4)", size=18,
                weight=ft.FontWeight.BOLD),
        ft.Row([campo_otra, ft.FilledButton("Comparar", icon=ft.Icons.COMPARE_ARROWS, on_click=comparar)], wrap=True),
        salida_comparacion,
    ], spacing=10)

    # ------------------------------------------------------------------
    # Pestaña 8: validadores (Práctica 4, Ejercicio 4)
    # ------------------------------------------------------------------
    lista_validadores = ft.Dropdown(label="Validador", width=360, value="correo",
                                    options=[ft.DropdownOption(key=k, text=v.nombre) for k, v in VALIDADORES.items()])
    ficha = ft.Column(spacing=4)
    campo_texto_val = ft.TextField(label="Texto a validar", width=420, value="juan.perez@escom.ipn.mx")
    salida_val = ft.Text(size=16, weight=ft.FontWeight.BOLD, selectable=True)
    vista_val = ft.Column(spacing=6)

    def mostrar_validador(e=None, actualizar=True):
        v = VALIDADORES[lista_validadores.value]
        t = v.cadena().tamanos()
        ficha.controls = [
            ft.Text(v.nombre, size=18, weight=ft.FontWeight.BOLD),
            ft.Text("Clases: " + "; ".join(v.clases_texto()), selectable=True),
            ft.Text("Expresión (notación del curso): " + v.expresion, selectable=True, font_family="monospace"),
            ft.Text("Patrón de re: " + v.patron, selectable=True, font_family="monospace"),
            ft.Text(f"Acepta: {v.descripcion}", selectable=True),
            ft.Text(f"Norma consultada: {v.fuente}", selectable=True),
            ft.Text(f"|Σ| = {len(v.alfabeto())}. AFN-λ: {t['AFN-λ']} estados → AFN: {t['AFN']} → AFD: {t['AFD']} "
                    f"estados antes de minimizar → AFD mínimo: {t['AFD mínimo']} estados.", weight=ft.FontWeight.BOLD),
            *[ft.Text(f"• {x}", selectable=True) for x in v.fuera],
        ]
        campo_texto_val.value = v.validas[0]
        salida_val.value = ""
        vista_val.controls = []
        if actualizar:
            page.update()

    lista_validadores.on_select = mostrar_validador

    def validar_texto(e):
        v = VALIDADORES[lista_validadores.value]
        w = campo_texto_val.value or ""
        con_aut, con_re = v.valida_con_automata(w), v.valida_con_re(w)
        salida_val.value = (f"«{w}»: {'VÁLIDO' if con_aut else 'INVÁLIDO'} según el AFD mínimo; re.fullmatch "
                            f"{'acepta' if con_re else 'rechaza'} → {'coinciden' if con_aut == con_re else 'DISCREPAN'}.")
        salida_val.color = ft.Colors.GREEN_800 if con_aut else ft.Colors.RED_800
        page.update()

    def ver_afd_val(e):
        v = VALIDADORES[lista_validadores.value]
        m = v.cadena().minimo
        vista_val.controls = [ft.Row([diagrama(m)], scroll=ft.ScrollMode.AUTO),
                              ft.Row([tabla_control(m)], scroll=ft.ScrollMode.AUTO)]
        page.update()

    async def guardar_afd_val(e):
        v = VALIDADORES[lista_validadores.value]
        m = v.cadena().minimo
        await guardar_archivo(f"{v.clave}-min.jff", a_texto(m, "x.jff").encode("utf-8"))

    def usar_afd_val(e):
        v = VALIDADORES[lista_validadores.value]
        m = v.cadena().minimo.copia(f"{v.clave}-min")
        preparar_tabla(aut=m)
        fijar(m, f"Ahora se trabaja con el AFD mínimo de «{v.nombre}».")

    pestana_validadores = ft.Column([
        ft.Text("Validadores de formatos reales (Ejercicio 4)", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Cada validador es una expresión en la notación del curso; su AFD se obtiene con la pestaña 6 y "
                "su patrón con la traducción al módulo re. Ambos deben coincidir en toda cadena.", italic=True),
        ft.Row([lista_validadores, ft.Button("Ver el AFD mínimo", icon=ft.Icons.ACCOUNT_TREE, on_click=ver_afd_val),
                ft.Button("Guardar el AFD mínimo .jff", icon=ft.Icons.SAVE, on_click=guardar_afd_val),
                ft.Button("Usar en las demás pestañas", icon=ft.Icons.CHECK, on_click=usar_afd_val)], wrap=True),
        ficha,
        ft.Row([campo_texto_val, ft.FilledButton("Validar", icon=ft.Icons.PLAY_ARROW, on_click=validar_texto)], wrap=True),
        salida_val, vista_val,
    ], spacing=10)
    mostrar_validador(actualizar=False)

    # ------------------------------------------------------------------
    # Pestaña 9: dibujo y simulación gráfica (Práctica 5, Ejercicio 3)
    # ------------------------------------------------------------------
    origen_g = ft.Dropdown(label="Autómata original", width=360, value="actual", options=[
        ft.DropdownOption(key="actual", text="Autómata actual (pestaña 1)"),
        ft.DropdownOption(key="er", text="AFN-λ de la expresión (pestaña 6)"),
    ])
    conversion_g = ft.Dropdown(label="Conversión que se dibuja al lado", width=440, value="afd", options=[
        ft.DropdownOption(key="ninguna", text="Ninguna: solo el original")] + [
        ft.DropdownOption(key=k, text=t) for k, t in CONVERSIONES.items()])
    campo_cadena_g = ft.TextField(label="Cadena w (vacía = λ)", width=320)
    cinta_g = ft.Row(spacing=3, wrap=True)
    lectura_g = ft.Text(selectable=True, size=14)
    veredicto_g = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    panel_original = ft.Column(spacing=6)
    panel_convertido = ft.Column(spacing=6)
    graf = {"lienzos": [], "sims": [], "textos": [], "cadena": None, "i": 0}

    def original_para_dibujar():
        if origen_g.value == "er":
            if er["cadena"] is None:
                raise AutomataInvalido("Primero construya una expresión en la pestaña 6.")
            return er["cadena"].afn_lambda
        if estado["aut"] is None:
            raise AutomataInvalido("Primero defina o cargue un autómata en la pestaña 1.")
        return estado["aut"]

    def dibujar_g(e=None, actualizar=True):
        """Dibuja el original y, al lado, el autómata obtenido por la conversión elegida."""
        try:
            original = original_para_dibujar()
            pares = [("Original", original, "")]
            if conversion_g.value != "ninguna":
                convertido, nota = convertir_para_dibujo(original, conversion_g.value)
                pares.append((CONVERSIONES[conversion_g.value], convertido, nota))
        except AutomataInvalido as err:
            if actualizar:
                avisar(str(err), error=True)
            return
        graf.update(lienzos=[], sims=[], textos=[], cadena=None, i=0)
        for panel, (titulo, aut, nota) in zip((panel_original, panel_convertido), pares):
            lienzo = Lienzo(aut, ancho_minimo=420, alto_minimo=260)
            ancho_texto = max(lienzo.ancho, 420)
            explicacion = ft.Text(selectable=True, width=ancho_texto)
            graf["lienzos"].append(lienzo)
            graf["textos"].append(explicacion)
            panel.controls = [
                ft.Text(f"{titulo}: {aut.nombre or 'autómata'} — {aut.tipo}, {len(aut.estados)} estados y "
                        f"{aut.num_transiciones()} transiciones", weight=ft.FontWeight.BOLD, width=ancho_texto),
                *([ft.Text(nota, italic=True, selectable=True, width=ancho_texto)] if nota else []),
                ft.Row([lienzo.control], scroll=ft.ScrollMode.AUTO),
                explicacion,
            ]
        if len(pares) == 1:
            panel_convertido.controls = []
        cinta_g.controls, lectura_g.value, veredicto_g.value = [], "", ""
        if actualizar:
            page.update()

    def reacomodar_g(e):
        for lienzo in graf["lienzos"]:
            lienzo.reacomodar()

    def preparar_simulacion_g():
        """Crea las simulaciones si la cadena cambió. Devuelve False si no hay nada dibujado."""
        if not graf["lienzos"]:
            dibujar_g()
            if not graf["lienzos"]:
                return False
        w = campo_cadena_g.value or ""
        if graf["cadena"] != w or not graf["sims"]:
            graf["sims"] = [SimulacionGrafica(l.aut, w) for l in graf["lienzos"]]
            graf["cadena"], graf["i"] = w, 0
            fuera = graf["sims"][0].fuera
            if fuera:
                avisar(f"Símbolos fuera de Σ: {', '.join(fuera)}. La cadena se rechazará.", error=True)
        return True

    def mover_g(delta):
        def accion(e):
            nueva = graf["cadena"] != (campo_cadena_g.value or "") or not graf["sims"]
            if not preparar_simulacion_g():
                return
            if not nueva or delta > 1:
                graf["i"] = max(0, min(graf["sims"][0].total, graf["i"] + delta))
            mostrar_cuadro_g()
        return accion

    def mostrar_cuadro_g():
        i = graf["i"]
        for sim, lienzo, explicacion in zip(graf["sims"], graf["lienzos"], graf["textos"]):
            sim.i = i
            c = sim.actual
            lienzo.resaltar(c.activos, c.resaltadas)
            explicacion.value = (f"Estado(s) actual(es): {mostrar_conjunto(c.activos)}\n" + sim.explicar()
                                 + (f"\nResultado en este autómata: {sim.veredicto()}." if sim.terminada else ""))
        sim = graf["sims"][0]
        c = sim.actual

        def casilla(simbolo, k):
            leida, recien = k < i, k == i - 1
            return ft.Container(
                ft.Text(simbolo, size=16, weight=ft.FontWeight.BOLD if leida else None,
                        color=ft.Colors.BLACK if leida else ft.Colors.GREY_600),
                width=34, height=34, alignment=ft.Alignment.CENTER,
                bgcolor=ft.Colors.AMBER_300 if recien else (ft.Colors.GREEN_100 if leida else ft.Colors.WHITE),
                border=ft.Border.all(2 if recien else 1,
                                     ft.Colors.DEEP_ORANGE_700 if recien else ft.Colors.GREY_400))

        cinta_g.controls = ([casilla(a, k) for k, a in enumerate(sim.simbolos)]
                            or [ft.Text("λ (cadena vacía)", size=16, italic=True)])
        lectura_g.value = (f"Paso {i} de {sim.total}.  Leído: {mostrar_cadena(c.leido)}   ·   "
                           f"Por leer: {mostrar_cadena(c.por_leer)}")
        if sim.terminada:
            veredicto_g.value = f"«{mostrar_cadena(sim.cadena)}» {sim.veredicto()}"
            veredicto_g.color = ft.Colors.GREEN_800 if sim.acepta else ft.Colors.RED_800
            if len({s.acepta for s in graf["sims"]}) > 1:
                veredicto_g.value += " (¡los dos autómatas no coinciden!)"
        else:
            veredicto_g.value, veredicto_g.color = "Simulación en curso…", ft.Colors.BLUE_GREY_700
        page.update()

    origen_g.on_select = dibujar_g
    conversion_g.on_select = dibujar_g

    pestana_grafica = ft.Column([
        ft.Text("Dibujo del autómata y simulación gráfica (Práctica 5)", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Arrastre un estado para reubicarlo; las flechas y las etiquetas lo siguen. El amarillo marca los "
                "estados activos y el naranja las transiciones que se acaban de usar.", italic=True),
        ft.Row([origen_g, conversion_g,
                ft.FilledButton("Dibujar", icon=ft.Icons.ACCOUNT_TREE, on_click=dibujar_g),
                ft.Button("Reacomodar estados", icon=ft.Icons.AUTO_FIX_HIGH, on_click=reacomodar_g)], wrap=True),
        ft.Row([campo_cadena_g,
                ft.Button("Reiniciar", icon=ft.Icons.RESTART_ALT, on_click=mover_g(-10 ** 6)),
                ft.Button("Símbolo anterior", icon=ft.Icons.NAVIGATE_BEFORE, on_click=mover_g(-1)),
                ft.FilledButton("Símbolo siguiente", icon=ft.Icons.NAVIGATE_NEXT, on_click=mover_g(1)),
                ft.Button("Hasta el final", icon=ft.Icons.SKIP_NEXT, on_click=mover_g(10 ** 6))], wrap=True),
        cinta_g, lectura_g, veredicto_g,
        ft.Row([panel_original, panel_convertido], wrap=True, spacing=24,
               vertical_alignment=ft.CrossAxisAlignment.START),
    ], spacing=10)

    # ------------------------------------------------------------------
    # Pestaña 10: autómatas de pila (Práctica 6, Ejercicio 2)
    # ------------------------------------------------------------------
    def pilas_disponibles() -> list[str]:
        if not CARPETA_PILA.is_dir():
            return []
        return sorted(str(r.relative_to(CARPETA_PILA)).replace(os.sep, "/") for r in CARPETA_PILA.rglob("*.jff"))

    lista_pilas = ft.Dropdown(label="Autómatas de pila del repositorio", width=360, enable_filter=True,
                              editable=True, options=[ft.DropdownOption(n) for n in pilas_disponibles()])
    campo_q_p = ft.TextField(label="Estados Q (vacío = los de las transiciones)", width=330)
    campo_q0_p = ft.TextField(label="Estado inicial", width=150)
    campo_f_p = ft.TextField(label="Estados finales F", width=200)
    campo_z_p = ft.TextField(label="Símbolo inicial de la pila", width=200)
    criterio_p = ft.Dropdown(label="Criterio de aceptación", width=230, value=ESTADO_FINAL,
                             options=[ft.DropdownOption(key=k, text="Por " + t) for k, t in CRITERIOS.items()])
    campo_delta_p = ft.TextField(label="Transiciones, una por línea: origen, lee, saca -> destino, mete   (λ = vacío)",
                                 multiline=True, min_lines=5, max_lines=14, width=560,
                                 text_style=ft.TextStyle(font_family="monospace"))
    error_p = ft.Text(color=ft.Colors.RED_700, selectable=True)
    resumen_p = ft.Text(selectable=True, font_family="monospace", size=12)
    dibujo_p = ft.Row(scroll=ft.ScrollMode.AUTO)
    campo_cadena_p = ft.TextField(label="Cadena w (vacía = λ)", width=280)
    recorrido_p = ft.Dropdown(label="Recorrido que se sigue", width=560)
    cinta_p = ft.Row(spacing=3, wrap=True)
    pila_p = ft.Column(spacing=2, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    lectura_p = ft.Text(selectable=True, size=14)
    explicacion_p = ft.Text(selectable=True, width=900)
    veredicto_p = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    configs_p = ft.Column(spacing=4)
    traza_p = ft.Column(spacing=4)
    ap = {"pda": None, "lienzo": None, "sim": None, "cadena": None}

    def limpiar_simulacion_p():
        ap["sim"], ap["cadena"] = None, None
        recorrido_p.options, recorrido_p.value = [], None
        cinta_p.controls, pila_p.controls, configs_p.controls, traza_p.controls = [], [], [], []
        lectura_p.value = explicacion_p.value = veredicto_p.value = ""

    def fijar_pila(pda, aviso=None, llenar=True):
        """Deja ``pda`` como autómata de pila actual: llena el formulario, lo dibuja y borra la simulación."""
        ap["pda"] = pda
        if llenar:
            campo_q_p.value = ", ".join(pda.estados)
            campo_q0_p.value = pda.inicial
            campo_f_p.value = ", ".join(q for q in pda.estados if q in pda.aceptacion)
            campo_z_p.value = pda.simbolo_inicial
            criterio_p.value = pda.criterio
            campo_delta_p.value = escribir_transiciones(pda)
        error_p.value = ""
        resumen_p.value = pda.resumen()
        ap["lienzo"] = Lienzo(pda.esqueleto(), ancho_minimo=520, alto_minimo=260, rotulado=True)
        dibujo_p.controls = [ap["lienzo"].control]
        limpiar_simulacion_p()
        if aviso:
            avisar(aviso)

    def aplicar_pila(e=None):
        try:
            pda = desde_definicion(campo_q_p.value, campo_q0_p.value, campo_f_p.value, campo_delta_p.value,
                                   campo_z_p.value, criterio_p.value,
                                   ap["pda"].nombre if ap["pda"] else "automata-de-pila")
        except AutomataInvalido as err:
            error_p.value = str(err)
            page.update()
            return
        fijar_pila(pda, f"Autómata de pila definido: {len(pda.estados)} estados y {len(pda.transiciones)} "
                        f"transiciones.", llenar=False)
        page.update()

    def cargar_pila_texto(texto, nombre_archivo):
        try:
            pda = leer_pila_jff(texto, pathlib.Path(nombre_archivo).stem)
        except (FormatoDePilaInvalido, AutomataInvalido) as err:
            avisar(f"No se pudo leer {nombre_archivo}: {err}", error=True)
            return
        fijar_pila(pda, f"Cargado {nombre_archivo}: {pda.tipo}.")
        page.update()

    def cargar_pila_ejemplo(e):
        if lista_pilas.value:
            ruta = CARPETA_PILA / lista_pilas.value
            cargar_pila_texto(ruta.read_text(encoding="utf-8"), ruta.name)

    async def abrir_pila(e):
        archivos = await selector.pick_files(allowed_extensions=["jff"], with_data=True)
        if not archivos:
            return
        f = archivos[0]
        datos = bytes(f.bytes) if f.bytes is not None else pathlib.Path(f.path).read_bytes()
        cargar_pila_texto(datos.decode("utf-8"), f.name)

    async def guardar_pila(e):
        if ap["pda"] is None:
            avisar("Primero defina o cargue un autómata de pila.", error=True)
            return
        texto = escribir_pila_jff(ap["pda"], ap["lienzo"].pos if ap["lienzo"] else None)
        await guardar_archivo((ap["pda"].nombre or "automata-de-pila") + ".jff", texto.encode("utf-8"))

    def cargar_anexo(e):
        fijar_pila(ejemplo_anexo1(), "Cargado el autómata del Anexo 1.")
        page.update()

    def reacomodar_p(e):
        if ap["lienzo"]:
            ap["lienzo"].reacomodar()

    def preparar_simulacion_p():
        """Explora la cadena si cambió. Devuelve False si no hay autómata."""
        if ap["pda"] is None:
            avisar("Primero defina o cargue un autómata de pila.", error=True)
            return False
        w = campo_cadena_p.value or ""
        if ap["sim"] is None or ap["cadena"] != w:
            sim = SimulacionDePila(ap["pda"], w)
            ap["sim"], ap["cadena"] = sim, w
            recorrido_p.options = [ft.DropdownOption(key=str(k), text=sim.describir_final(k))
                                   for k in range(len(sim.finales))]
            recorrido_p.value = str(sim.elegido)
            if sim.fuera:
                avisar(f"Símbolos fuera de Σ: {', '.join(sim.fuera)}. La cadena se rechazará.", error=True)
        return True

    def mover_p(delta):
        def accion(e):
            nueva = ap["sim"] is None or ap["cadena"] != (campo_cadena_p.value or "")
            if not preparar_simulacion_p():
                return
            sim = ap["sim"]
            if not nueva or delta > 1:
                sim.i = max(0, min(sim.total, sim.i + delta))
            mostrar_cuadro_p()
        return accion

    def cambiar_recorrido_p(e):
        if ap["sim"] is not None and recorrido_p.value is not None:
            ap["sim"].seguir(int(recorrido_p.value))
            mostrar_cuadro_p()

    def mostrar_cuadro_p():
        sim = ap["sim"]
        c = sim.actual
        cfg = c.config
        ap["lienzo"].resaltar(c.activos, c.usadas)
        leidos = len(c.leido)

        def casilla(simbolo, k):
            leida = k < leidos
            return ft.Container(
                ft.Text(simbolo, size=16, weight=None if leida else ft.FontWeight.BOLD,
                        color=ft.Colors.GREY_600 if leida else ft.Colors.BLACK),
                width=34, height=34, alignment=ft.Alignment.CENTER,
                bgcolor=ft.Colors.GREEN_100 if leida else (ft.Colors.AMBER_300 if k == leidos else ft.Colors.WHITE),
                border=ft.Border.all(2 if k == leidos else 1,
                                     ft.Colors.DEEP_ORANGE_700 if k == leidos else ft.Colors.GREY_400))

        cinta_p.controls = ([casilla(a, k) for k, a in enumerate(sim.cadena)]
                            or [ft.Text("λ (cadena vacía)", size=16, italic=True)])

        def celda(simbolo, k):
            return ft.Container(
                ft.Text(simbolo, size=18, weight=ft.FontWeight.BOLD), width=70, height=34,
                alignment=ft.Alignment.CENTER,
                bgcolor=ft.Colors.AMBER_300 if k == 0 else ft.Colors.BLUE_50,
                border=ft.Border.all(2 if k == 0 else 1,
                                     ft.Colors.DEEP_ORANGE_700 if k == 0 else ft.Colors.BLUE_GREY_400))

        pila_p.controls = ([ft.Text("Pila", weight=ft.FontWeight.BOLD), ft.Text("tope ↓", size=12, italic=True)]
                           + ([celda(x, k) for k, x in enumerate(cfg.pila)]
                              or [ft.Container(ft.Text("vacía", italic=True), width=70, height=34,
                                               alignment=ft.Alignment.CENTER,
                                               border=ft.Border.all(1, ft.Colors.GREY_400))])
                           + [ft.Text("fondo", size=12, italic=True)])
        lectura_p.value = (f"Transición {sim.i} de {sim.total}.   Estado: {cfg.estado}   ·   Entrada pendiente: "
                           f"{mostrar_cadena(cfg.pendiente)}   ·   Tope: {cfg.tope or 'λ'}   ·   "
                           f"Pila (tope a la izquierda): {mostrar_pila(cfg.pila)}")
        explicacion_p.value = sim.explicar()
        if sim.terminada:
            veredicto_p.value = f"«{mostrar_cadena(sim.cadena)}» {sim.veredicto()}"
            veredicto_p.color = (ft.Colors.GREEN_800 if sim.acepta else
                                 ft.Colors.ORANGE_800 if sim.indeciso else ft.Colors.RED_800)
        else:
            veredicto_p.value, veredicto_p.color = "Simulación en curso…", ft.Colors.BLUE_GREY_700
        filas = [["", "Estado", "Entrada pendiente", "Pila"],
                 ["recorrido mostrado", cfg.estado, mostrar_cadena(cfg.pendiente), mostrar_pila(cfg.pila)]]
        filas += [["otra posible", x.estado, mostrar_cadena(x.pendiente), mostrar_pila(x.pila)] for x in c.otras[:30]]
        configs_p.controls = [
            ft.Text(f"Configuraciones después de {sim.i} transiciones ({len(c.otras) + 1}; la exploración completa "
                    f"tiene {sim.exploracion.total}):", weight=ft.FontWeight.BOLD),
            ft.Row([tabla_de_filas(filas, 0)], scroll=ft.ScrollMode.AUTO)]
        if len(c.otras) > 30:
            configs_p.controls.append(ft.Text(f"(se muestran 30 de las otras {len(c.otras)})", italic=True))
        traza_p.controls = [ft.Text("Recorrido hasta este paso:", weight=ft.FontWeight.BOLD),
                            ft.Row([tabla_de_filas(sim.tabla()[: sim.i + 2], sim.i)], scroll=ft.ScrollMode.AUTO)]
        page.update()

    recorrido_p.on_select = cambiar_recorrido_p

    pestana_pila = ft.Column([
        ft.Text("Autómatas de pila (Práctica 6)", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("P = (Q, Σ, Γ, δ, q0, Z0, F). En «origen, lee, saca -> destino, mete» el primer símbolo de «mete» "
                "queda en el tope; λ indica que no se lee, no se saca o no se mete nada. Σ y Γ se deducen de las "
                "transiciones.", italic=True),
        ft.Row([lista_pilas, ft.Button("Cargar", on_click=cargar_pila_ejemplo),
                ft.Button("Abrir .jff de JFLAP", icon=ft.Icons.UPLOAD_FILE, on_click=abrir_pila),
                ft.Button("Guardar .jff", icon=ft.Icons.SAVE, on_click=guardar_pila),
                ft.Button("Ejemplo del Anexo 1", on_click=cargar_anexo)], wrap=True),
        ft.Row([campo_q_p, campo_q0_p, campo_f_p, campo_z_p, criterio_p], wrap=True),
        campo_delta_p,
        ft.Row([ft.FilledButton("Aplicar definición", icon=ft.Icons.CHECK, on_click=aplicar_pila),
                ft.Button("Reacomodar estados", icon=ft.Icons.AUTO_FIX_HIGH, on_click=reacomodar_p)], wrap=True),
        error_p,
        ft.Divider(),
        ft.Text("Simulación gráfica", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([campo_cadena_p,
                ft.Button("Reiniciar", icon=ft.Icons.RESTART_ALT, on_click=mover_p(-10 ** 6)),
                ft.Button("Transición anterior", icon=ft.Icons.NAVIGATE_BEFORE, on_click=mover_p(-1)),
                ft.FilledButton("Transición siguiente", icon=ft.Icons.NAVIGATE_NEXT, on_click=mover_p(1)),
                ft.Button("Hasta el final", icon=ft.Icons.SKIP_NEXT, on_click=mover_p(10 ** 6))], wrap=True),
        recorrido_p,
        cinta_p, lectura_p, veredicto_p, explicacion_p,
        ft.Row([dibujo_p, pila_p], spacing=24, vertical_alignment=ft.CrossAxisAlignment.START,
               scroll=ft.ScrollMode.AUTO),
        configs_p, traza_p,
        ft.Divider(),
        ft.Text("Definición aplicada", weight=ft.FontWeight.BOLD), resumen_p,
    ], spacing=10)
    fijar_pila(ejemplo_anexo1())

    # ------------------------------------------------------------------
    # Pestaña 11: gramática ↔ autómata de pila (Práctica 7, Ejercicio 2)
    # ------------------------------------------------------------------
    def gramaticas_disponibles() -> list[str]:
        if not CARPETA_GRAMATICAS.is_dir():
            return []
        return sorted(str(r.relative_to(CARPETA_GRAMATICAS)).replace(os.sep, "/")
                      for r in CARPETA_GRAMATICAS.rglob("*.jff"))

    lista_gram = ft.Dropdown(label="Gramáticas del repositorio", width=360, enable_filter=True, editable=True,
                             options=[ft.DropdownOption(n) for n in gramaticas_disponibles()])
    campo_gram = ft.TextField(label="Gramática: una variable por renglón, «A -> α | β»   (λ = vacío; la primera es "
                                    "la inicial)", multiline=True, min_lines=4, max_lines=12, width=560,
                              value="S -> aSb | λ", text_style=ft.TextStyle(font_family="monospace"))
    error_e = ft.Text(color=ft.Colors.RED_700, selectable=True)
    conversion_e = ft.Column(spacing=6)
    dibujo_e = ft.Row(scroll=ft.ScrollMode.AUTO)
    campo_cadena_e = ft.TextField(label="Cadena w (vacía = λ)", width=280)
    resultado_e = ft.Column(spacing=6)
    campo_cadenas_e = ft.TextField(label="Cadenas del reporte, separadas por comas o renglones (λ = vacía)",
                                   multiline=True, min_lines=2, max_lines=6, width=560,
                                   value="λ, ab, aabb, abab, aabbab")
    campo_limite_e = ft.TextField(label="Límite de configuraciones", width=220, value=str(LIMITE_PILA))
    reporte_e = ft.Column(spacing=6)
    inversa_e = ft.Column(spacing=6)
    contra_e = ft.Dropdown(label="Autómata con el que se compara la gramática", width=460, value="propio", options=[
        ft.DropdownOption(key="propio", text="El que se construye a partir de la gramática"),
        ft.DropdownOption(key="pila10", text="El autómata de pila de la pestaña 10")])
    # ``pda`` es el autómata construido a partir de la gramática (None si la gramática cambió después).
    eq = {"gramatica": None, "pda": None, "reporte": None, "lienzo": None, "comparado": None}

    def ficha_color(numero):
        """El número de una transición, con su color: el mismo en la tabla y en la explicación."""
        return ft.Container(ft.Text(str(numero), color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD, size=12),
                            bgcolor=color_de(numero), width=26, height=26, border_radius=13,
                            alignment=ft.Alignment.CENTER)

    def renglon_color(numero, *textos):
        return ft.Row([ficha_color(numero)] + [ft.Text(t, selectable=True, color=color_de(numero) if k < 2 else None,
                                                 weight=ft.FontWeight.BOLD if k < 2 else None,
                                                 font_family="monospace" if k < 2 else None,
                                                 width=(230, 290, 520)[k])
                                         for k, t in enumerate(textos)],
                      vertical_alignment=ft.CrossAxisAlignment.START)

    def leer_gramatica_e():
        """La gramática escrita, o None (con el error a la vista) si no es válida."""
        try:
            g = leer_gramatica(campo_gram.value)
        except GramaticaInvalida as err:
            error_e.value = str(err)
            page.update()
            return None
        error_e.value = ""
        eq["gramatica"] = g
        return g

    def convertir_gramatica(e=None, actualizar=True):
        g = leer_gramatica_e()
        if g is None:
            return
        try:
            c = gramatica_a_pila(g, "gic-a-adp")
        except (GramaticaInvalida, AutomataInvalido) as err:
            error_e.value = str(err)
            page.update()
            return
        eq["pda"] = c.automata
        contra_e.value = "propio"
        titulos = {INICIO_GIC: "1. Transición inicial", PRODUCCION_GIC: "2. Una transición λ por cada producción",
                   LECTURA_GIC: "3. Transiciones de lectura: una por cada terminal", SALIDA_GIC: "4. Salida"}
        controles = [ft.Text(f"Autómata de pila equivalente: {c.automata.tipo}, {len(c.automata.estados)} estados y "
                             f"{len(c.automata.transiciones)} transiciones.", weight=ft.FontWeight.BOLD)]
        controles += [ft.Text(a, color=ft.Colors.ORANGE_900) for a in c.avisos]
        for tipo, titulo in titulos.items():
            controles.append(ft.Text(titulo, weight=ft.FontWeight.BOLD))
            controles += [renglon_color(p.numero, p.origen, str(p.transicion), p.explicacion) for p in c.de_tipo(tipo)]
        controles.append(ft.Text("Criterio de aceptación", weight=ft.FontWeight.BOLD))
        controles.append(ft.Text(c.criterio, selectable=True, width=1060))
        conversion_e.controls = controles
        eq["lienzo"] = Lienzo(c.automata.esqueleto(), ancho_minimo=520, alto_minimo=260, rotulado=True)
        dibujo_e.controls = [eq["lienzo"].control]
        resultado_e.controls, reporte_e.controls, eq["reporte"] = [], [], None
        if actualizar:
            avisar("Gramática convertida. El autómata se puede simular paso a paso en la pestaña 10.")
            page.update()

    def cargar_gramatica_ejemplo(e):
        if not lista_gram.value:
            return
        try:
            g = leer_gramatica_jff(CARPETA_GRAMATICAS / lista_gram.value)
        except (ValueError, IndexError) as err:
            avisar(f"No se pudo leer {lista_gram.value}: {err}", error=True)
            return
        campo_gram.value = escribir_gramatica(g)
        convertir_gramatica()

    def modelos_e():
        """(gramática, autómata) que se comparan; convierte la gramática si todavía no hay autómata."""
        g = leer_gramatica_e()
        if g is None:
            return None
        if contra_e.value == "pila10":
            if ap["pda"] is None:
                avisar("Primero defina o cargue un autómata de pila en la pestaña 10.", error=True)
                return None
            return g, ap["pda"]
        if eq["pda"] is None:
            convertir_gramatica(actualizar=False)
            if eq["pda"] is None:
                return None
        return g, eq["pda"]

    def limite_e() -> int:
        try:
            return max(10, int(campo_limite_e.value))
        except (TypeError, ValueError):
            campo_limite_e.value = str(LIMITE_PILA)
            return LIMITE_PILA

    COLOR_RESULTADO = {ACEPTA: ft.Colors.GREEN_800, RECHAZA: ft.Colors.RED_800, INCONCLUSO: ft.Colors.ORANGE_800}

    def procesar_cadena(e=None):
        modelos = modelos_e()
        if modelos is None:
            return
        g, pda = modelos
        w = "" if (campo_cadena_e.value or "").strip() in ("λ", "ε") else (campo_cadena_e.value or "").strip()
        fila = comparar_modelos({"Gramática": g, "Autómata de pila": pda}, [w], limite_e()).filas[0]
        rg, rp = fila.resultados["Gramática"], fila.resultados["Autómata de pila"]
        analisis = analizar(g, w)
        controles = [
            ft.Text(f"Gramática (analizador): «{mostrar_cadena(w)}» {rg.estado.upper()}", size=16,
                    weight=ft.FontWeight.BOLD, color=COLOR_RESULTADO[rg.estado]),
            ft.Text("Derivación por la izquierda: " + analisis.texto() if analisis.acepta else
                    "La gramática no genera la cadena: no hay derivación.", selectable=True, width=1060),
        ]
        if analisis.acepta:
            filas = [["Paso", "Producción aplicada", "Forma sentencial"], ["0", "variable inicial", g.inicial]]
            filas += [[str(k), texto_produccion(p), f or "λ"]
                      for k, (p, f) in enumerate(zip(analisis.producciones, analisis.derivacion[1:]), 1)]
            controles.append(ft.Row([tabla_de_filas(filas)], scroll=ft.ScrollMode.AUTO))
        controles.append(ft.Text(f"Autómata de pila (simulador de la Práctica 6): «{mostrar_cadena(w)}» "
                                 f"{rp.estado.upper()}", size=16, weight=ft.FontWeight.BOLD,
                                 color=COLOR_RESULTADO[rp.estado]))
        sim = SimulacionDePila(pda, w, limite_e())
        controles.append(ft.Text(
            f"Se exploraron {sim.exploracion.total} configuraciones. " +
            ("Recorrido que acepta:" if sim.acepta else
             "La exploración llegó al límite sin encontrar un recorrido que acepte: el resultado es inconcluso. "
             "Recorrido que más entrada consumió:" if sim.indeciso else
             "Ningún recorrido consume toda la entrada y cumple el criterio. Recorrido que más entrada consumió:"),
            selectable=True, width=1060))
        controles.append(ft.Row([tabla_de_filas(sim.tabla())], scroll=ft.ScrollMode.AUTO))
        comparacion = fila.comparacion
        controles.append(ft.Text(
            {COINCIDEN: "Los dos modelos coinciden.",
             DISCREPANCIA: "DISCREPANCIA: los dos modelos dan resultados concluyentes distintos; no son equivalentes.",
             SIN_COMPARAR: "Sin comparar: el resultado del autómata es inconcluso."}[comparacion],
            size=16, weight=ft.FontWeight.BOLD,
            color=ft.Colors.RED_800 if comparacion == DISCREPANCIA else ft.Colors.BLUE_GREY_800))
        resultado_e.controls = controles
        page.update()

    def simular_en_pila(e):
        """Pasa el autómata y la cadena a la pestaña 10, donde se avanza y retrocede por transición."""
        modelos = modelos_e()
        if modelos is None:
            return
        fijar_pila(modelos[1], "Autómata de la pestaña 11 listo para simular.")
        campo_cadena_p.value = campo_cadena_e.value or ""
        pestanas.selected_index = 9
        page.update()

    def generar_reporte(e=None):
        modelos = modelos_e()
        if modelos is None:
            return
        g, pda = modelos
        cadenas = leer_cadenas(campo_cadenas_e.value)
        if not cadenas:
            avisar("Escriba al menos una cadena para el reporte.", error=True)
            return
        r = comparar_modelos({"Gramática": g, "Autómata de pila": pda}, cadenas, limite_e())
        eq["reporte"], eq["comparado"] = r, pda
        tabla = r.tabla()
        colores = {ACEPTA: ft.Colors.GREEN_800, RECHAZA: ft.Colors.RED_800, INCONCLUSO: ft.Colors.ORANGE_800,
                   DISCREPANCIA: ft.Colors.RED_800}
        datos = ft.DataTable(
            columns=[ft.DataColumn(ft.Text(c, weight=ft.FontWeight.BOLD)) for c in tabla[0]],
            rows=[ft.DataRow([ft.DataCell(ft.Text(c, selectable=True, color=colores.get(c),
                                                  weight=ft.FontWeight.BOLD if c in colores else None))
                              for c in f]) for f in tabla[1:]],
            border=ft.Border.all(1, ft.Colors.GREY_400), horizontal_lines=ft.BorderSide(0.5, ft.Colors.GREY_300))
        reporte_e.controls = [
            ft.Row([datos], scroll=ft.ScrollMode.AUTO),
            ft.Text(r.conclusion(), selectable=True, width=1060, weight=ft.FontWeight.BOLD,
                    color=ft.Colors.RED_800 if r.refutada else ft.Colors.BLUE_GREY_900),
        ]
        page.update()

    async def guardar_reporte(e):
        if eq["reporte"] is None:
            generar_reporte()
        if eq["reporte"] is None:
            return
        texto = eq["reporte"].a_markdown("Reporte de equivalencia entre la gramática y el autómata de pila")
        texto += "\n## Gramática\n\n```\n" + escribir_gramatica(eq["gramatica"]) + "\n```\n"
        texto += "\n## Autómata de pila\n\n```\n" + eq["comparado"].resumen() + "\n```\n"
        await guardar_archivo("reporte-equivalencia.md", texto.encode("utf-8"))

    def convertir_pila_e(e):
        """Conversión inversa: el autómata de la pestaña 10 se convierte en gramática."""
        pda = ap["pda"]
        if pda is None:
            avisar("Primero defina o cargue un autómata de pila en la pestaña 10.", error=True)
            return
        try:
            c = pila_a_gramatica(pda)
        except AutomataInvalido as err:
            avisar(str(err), error=True)
            return
        controles = [ft.Text(f"Autómata de partida: {pda.nombre or 'autómata de pila'} — {pda.tipo}.",
                             weight=ft.FontWeight.BOLD),
                     ft.Text("Criterio de aceptación y normalización", weight=ft.FontWeight.BOLD)]
        controles += [ft.Text("• " + n, selectable=True, width=1060) for n in c.notas]
        controles.append(ft.Text("Producciones iniciales: " + "   ".join(produccion_general(p) for p in c.iniciales),
                                 selectable=True, width=1060, font_family="monospace"))
        controles.append(ft.Text(f"Producciones que aporta cada transición ({len(c.completas)} en total con las "
                                 f"iniciales; a la derecha, cuántas se eliminan por usar variables inútiles)", weight=ft.FontWeight.BOLD))
        for a in c.aportes[:60]:
            vivas = "   ".join(produccion_general(p) for p in a.utiles) or "(ninguna útil)"
            muertas = len(a.producciones) - len(a.utiles)
            controles.append(ft.Row([
                ficha_color(a.numero),
                ft.Text(str(a.transicion), color=color_de(a.numero), weight=ft.FontWeight.BOLD,
                        font_family="monospace", width=300, selectable=True),
                ft.Text(vivas, color=color_de(a.numero), font_family="monospace", width=520, selectable=True),
                ft.Text(f"+ {muertas} eliminadas" if muertas else "", color=ft.Colors.GREY_600, width=140),
            ], vertical_alignment=ft.CrossAxisAlignment.START))
        if len(c.aportes) > 60:
            controles.append(ft.Text(f"(se muestran 60 de {len(c.aportes)} transiciones)", italic=True))
        if c.inutiles:
            controles.append(ft.Text(f"Variables inútiles eliminadas ({len(c.inutiles)}): "
                                     + ", ".join(nombre_variable(v) for v in c.inutiles[:40])
                                     + (" …" if len(c.inutiles) > 40 else ""), selectable=True, width=1060))
        if c.sustituciones:
            controles.append(ft.Text("Sustituciones: " + "; ".join(c.sustituciones) + ".", selectable=True,
                                     width=1060))
        nombres = ", ".join(f"{letra} = {nombre_variable(v)}" for v, letra in c.nombres.items() if letra != "S")
        if nombres:
            controles.append(ft.Text("Variables renombradas: " + nombres, selectable=True, width=1060))
        controles.append(ft.Text("Gramática equivalente" + (" (el lenguaje es vacío: S no genera ninguna cadena)"
                                                             if c.vacio else ""), weight=ft.FontWeight.BOLD))
        controles.append(ft.Text(str(c.gramatica), selectable=True, font_family="monospace", size=15))
        inversa_e.controls = controles
        campo_gram.value = escribir_gramatica(c.gramatica)
        error_e.value = ""
        eq.update(gramatica=c.gramatica, pda=None, reporte=None)
        contra_e.value = "pila10"
        conversion_e.controls = [ft.Text(
            f"La gramática de arriba se obtuvo del autómata «{pda.nombre or 'de la pestaña 10'}». La cadena y el "
            f"reporte la comparan con ese autómata (el de la pestaña 10). Pulse «Convertir a autómata de pila» para "
            f"compararla con el autómata que se construye a partir de ella.", italic=True, width=1060)]
        dibujo_e.controls, resultado_e.controls, reporte_e.controls = [], [], []
        avisar("Autómata convertido en gramática.")
        page.update()

    def al_editar_gramatica(e):
        eq["pda"], eq["reporte"] = None, None   # la gramática cambió: su autómata se reconstruye al comparar

    def al_cambiar_comparacion(e):
        eq["reporte"] = None
        resultado_e.controls, reporte_e.controls = [], []
        page.update()

    contra_e.on_select = al_cambiar_comparacion

    campo_gram.on_change = al_editar_gramatica

    pestana_equivalencia = ft.Column([
        ft.Text("Gramática independiente del contexto ↔ autómata de pila (Práctica 7)", size=20,
                weight=ft.FontWeight.BOLD),
        ft.Text("Las mayúsculas son variables y cualquier otro carácter es un terminal. Cada lado izquierdo debe ser "
                "una sola variable. El número y el color de cada transición son los mismos en todas las tablas.",
                italic=True),
        ft.Row([lista_gram, ft.Button("Cargar", on_click=cargar_gramatica_ejemplo)], wrap=True),
        campo_gram,
        ft.Row([ft.FilledButton("Convertir a autómata de pila", icon=ft.Icons.SYNC_ALT, on_click=convertir_gramatica)],
               wrap=True),
        error_e, conversion_e, dibujo_e,
        ft.Divider(),
        ft.Text("La misma cadena en los dos modelos", size=18, weight=ft.FontWeight.BOLD),
        contra_e,
        ft.Row([campo_cadena_e,
                ft.FilledButton("Procesar la cadena", icon=ft.Icons.PLAY_ARROW, on_click=procesar_cadena),
                ft.Button("Simular paso a paso en la pestaña 10", icon=ft.Icons.OPEN_IN_NEW,
                          on_click=simular_en_pila)], wrap=True),
        resultado_e,
        ft.Divider(),
        ft.Text("Reporte de equivalencia", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([campo_cadenas_e, campo_limite_e], wrap=True),
        ft.Row([ft.FilledButton("Generar reporte", icon=ft.Icons.FACT_CHECK, on_click=generar_reporte),
                ft.Button("Guardar reporte (.md)", icon=ft.Icons.SAVE, on_click=guardar_reporte)], wrap=True),
        reporte_e,
        ft.Divider(),
        ft.Text("Conversión inversa: autómata de pila → gramática", size=18, weight=ft.FontWeight.BOLD),
        ft.Text("Toma el autómata de pila definido o cargado en la pestaña 10 y construye la gramática por "
                "tripletas [p X q].", italic=True),
        ft.Row([ft.FilledButton("Convertir el autómata de la pestaña 10 en gramática", icon=ft.Icons.SYNC_ALT,
                                on_click=convertir_pila_e)], wrap=True),
        inversa_e,
    ], spacing=10)
    convertir_gramatica(actualizar=False)


    # ------------------------------------------------------------------
    # Pestaña 12: máquinas de Turing (Práctica 8, Ejercicio 2)
    # ------------------------------------------------------------------
    def maquinas_disponibles() -> list[str]:
        if not CARPETA_TURING.is_dir():
            return []
        return sorted(str(r.relative_to(CARPETA_TURING)).replace(os.sep, "/")
                      for r in CARPETA_TURING.rglob("*.jff") if "<tapes>" not in r.read_text(encoding="utf-8"))

    lista_mt = ft.Dropdown(label="Máquinas de Turing del repositorio (una cinta)", width=360, enable_filter=True,
                           editable=True, options=[ft.DropdownOption(n) for n in maquinas_disponibles()])
    campo_q_t = ft.TextField(label="Estados Q (vacío = los de las transiciones)", width=330)
    campo_sigma_t = ft.TextField(label="Alfabeto de entrada Σ", width=200)
    campo_gamma_t = ft.TextField(label="Alfabeto de cinta Γ (vacío = se deduce)", width=280)
    campo_b_t = ft.TextField(label="Blanco B", width=110)
    campo_q0_t = ft.TextField(label="Estado inicial", width=150)
    campo_f_t = ft.TextField(label="Estados de aceptación F", width=220)
    campo_delta_t = ft.TextField(
        label="Transiciones, una por línea: estado, símbolo > estado, símbolo, dirección   (L o R)",
        multiline=True, min_lines=6, max_lines=14, width=620, text_style=ft.TextStyle(font_family="monospace"))
    error_t = ft.Text(color=ft.Colors.RED_700, selectable=True)
    resumen_t = ft.Text(selectable=True, font_family="monospace", size=12)
    delta_t = ft.Row(scroll=ft.ScrollMode.AUTO)
    dibujo_t = ft.Row(scroll=ft.ScrollMode.AUTO)
    campo_cadena_t = ft.TextField(label="Cadena w (vacía = λ)", width=280)
    campo_limite_t = ft.TextField(label="Límite de pasos", width=150, value=str(LIMITE_MT))
    cinta_t = ft.Row(spacing=2, wrap=True)
    lectura_t = ft.Text(selectable=True, size=14)
    explicacion_t = ft.Text(selectable=True, width=900)
    veredicto_t = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    descripciones_t = ft.Column(spacing=4)
    traza_t = ft.Column(spacing=4)
    campo_cadenas_t = ft.TextField(label="Cadenas del reporte (separadas por comas o renglones; λ = vacía)",
                                   multiline=True, min_lines=2, max_lines=6, width=620)
    reporte_t = ft.Column(spacing=6)
    campo_cadena_u = ft.TextField(label="Cadena w para ⟨M, w⟩ (vacía = λ)", width=280)
    campo_limite_u = ft.TextField(label="Límite de pasos de U", width=180, value="2000000")
    universal_t = ft.Column(spacing=6)
    tm = {"mt": None, "lienzo": None, "sim": None, "clave": None, "reporte": None}

    def limite_t(campo=None, omision=LIMITE_MT) -> int:
        campo = campo or campo_limite_t
        try:
            return max(1, int((campo.value or "").strip()))
        except ValueError:
            campo.value = str(omision)
            return omision

    def limpiar_simulacion_t():
        tm["sim"], tm["clave"], tm["reporte"] = None, None, None
        cinta_t.controls, descripciones_t.controls, traza_t.controls = [], [], []
        reporte_t.controls, universal_t.controls = [], []
        lectura_t.value = explicacion_t.value = veredicto_t.value = ""

    def fijar_mt(mt, aviso=None, llenar=True):
        """Deja ``mt`` como máquina actual: llena el formulario, la dibuja y borra la simulación."""
        tm["mt"] = mt
        if llenar:
            campo_q_t.value = ", ".join(mt.estados)
            campo_sigma_t.value = ", ".join(mt.alfabeto)
            campo_gamma_t.value = ", ".join(mt.alfabeto_cinta)
            campo_b_t.value = mt.blanco
            campo_q0_t.value = mt.inicial
            campo_f_t.value = ", ".join(q for q in mt.estados if q in mt.aceptacion)
            campo_delta_t.value = escribir_transiciones_mt(mt)
        error_t.value = ""
        resumen_t.value = mt.resumen()
        delta_t.controls = [tabla_de_filas(mt.tabla_delta())]
        tm["lienzo"] = Lienzo(mt.esqueleto(), ancho_minimo=520, alto_minimo=260, rotulado=True)
        dibujo_t.controls = [tm["lienzo"].control]
        limpiar_simulacion_t()
        if aviso:
            avisar(aviso)

    def aplicar_mt(e=None):
        try:
            mt = mt_desde_definicion(campo_q_t.value, campo_sigma_t.value, campo_gamma_t.value, campo_b_t.value,
                                     campo_q0_t.value, campo_f_t.value, campo_delta_t.value,
                                     tm["mt"].nombre if tm["mt"] else "maquina-de-turing")
        except AutomataInvalido as err:
            error_t.value = str(err)
            page.update()
            return
        fijar_mt(mt, f"Máquina de Turing definida: {len(mt.estados)} estados y {len(mt.transiciones)} "
                     f"transiciones.", llenar=False)
        page.update()

    def cargar_mt_texto(texto, nombre_archivo):
        try:
            mt = leer_mt_jff(texto, pathlib.Path(nombre_archivo).stem)
        except (FormatoDeTuringInvalido, AutomataInvalido) as err:
            avisar(f"No se pudo leer {nombre_archivo}: {err}", error=True)
            return
        fijar_mt(mt, f"Cargada {nombre_archivo}: {len(mt.estados)} estados y {len(mt.transiciones)} transiciones.")
        page.update()

    def cargar_mt_ejemplo(e):
        if lista_mt.value:
            ruta = CARPETA_TURING / lista_mt.value
            cargar_mt_texto(ruta.read_text(encoding="utf-8"), ruta.name)

    async def abrir_mt(e):
        archivos = await selector.pick_files(allowed_extensions=["jff"], with_data=True)
        if not archivos:
            return
        f = archivos[0]
        datos = bytes(f.bytes) if f.bytes is not None else pathlib.Path(f.path).read_bytes()
        cargar_mt_texto(datos.decode("utf-8"), f.name)

    async def guardar_mt(e):
        if tm["mt"] is None:
            avisar("Primero defina o cargue una máquina de Turing.", error=True)
            return
        texto = escribir_mt_jff(tm["mt"], tm["lienzo"].pos if tm["lienzo"] else None)
        await guardar_archivo((tm["mt"].nombre or "maquina-de-turing") + ".jff", texto.encode("utf-8"))

    def reacomodar_t(e):
        if tm["lienzo"]:
            tm["lienzo"].reacomodar()

    def preparar_simulacion_t():
        """Ejecuta la cadena si cambió ella o el límite. Devuelve False si no hay máquina."""
        if tm["mt"] is None:
            avisar("Primero defina o cargue una máquina de Turing.", error=True)
            return False
        clave = (campo_cadena_t.value or "", limite_t())
        if tm["sim"] is None or tm["clave"] != clave:
            sim = SimulacionMT(tm["mt"], *clave)
            tm["sim"], tm["clave"] = sim, clave
            if sim.fuera:
                avisar(f"Símbolos fuera de Σ: {', '.join(sim.fuera)}.", error=True)
        return True

    def mover_t(delta):
        def accion(e):
            nueva = tm["sim"] is None or tm["clave"] != (campo_cadena_t.value or "", limite_t())
            if not preparar_simulacion_t():
                return
            sim = tm["sim"]
            if not nueva or delta > 1:
                sim.i = max(0, min(sim.total, sim.i + delta))
            mostrar_cuadro_t()
        return accion

    def mostrar_cuadro_t():
        sim = tm["sim"]
        mt = sim.maquina
        c = sim.actual
        cfg = c.config
        tm["lienzo"].resaltar(c.activos, c.usadas)
        escrita = None  # celda que se acaba de escribir
        if c.transicion is not None:
            anterior = sim.cuadros[sim.i - 1].config
            escrita = anterior.cabeza + (cfg.origen - anterior.origen)

        def casilla(simbolo, k):
            cabeza = k == cfg.cabeza
            return ft.Column([
                ft.Text("▼" if cabeza else " ", size=14, color=ft.Colors.DEEP_ORANGE_700),
                ft.Container(
                    ft.Text(simbolo, size=17, weight=ft.FontWeight.BOLD if cabeza else None,
                            color=ft.Colors.GREY_500 if simbolo == mt.blanco and not cabeza else ft.Colors.BLACK),
                    width=34, height=34, alignment=ft.Alignment.CENTER,
                    bgcolor=(ft.Colors.AMBER_300 if cabeza else ft.Colors.GREEN_100 if k == escrita
                             else ft.Colors.WHITE),
                    border=ft.Border.all(2 if cabeza else 1,
                                         ft.Colors.DEEP_ORANGE_700 if cabeza else ft.Colors.GREY_400)),
                ft.Text(str(k - cfg.origen), size=9, color=ft.Colors.GREY_600),
            ], spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

        # Un blanco a cada lado recuerda que la cinta sigue; las celdas se numeran desde el inicio de la entrada.
        visibles = mt.blanco + cfg.cinta + mt.blanco
        cinta_t.controls = [casilla(x, k - 1) for k, x in enumerate(visibles)]
        if c.transicion is None:
            operacion = "configuración inicial"
        else:
            t = c.transicion
            operacion = f"leyó {t.lee}, escribió {t.escribe} y movió la cabeza {t.mueve}"
        lectura_t.value = (f"Paso {sim.i} de {sim.total}.   Estado: {cfg.estado}   ·   Cabeza en la celda "
                           f"{cfg.posicion}, sobre {cfg.simbolo}   ·   Operación: {operacion}   ·   Celdas "
                           f"visitadas: {len(cfg.cinta)}")
        explicacion_t.value = sim.explicar()
        if sim.terminada:
            veredicto_t.value = (f"«{mostrar_cadena(sim.cadena)}» {sim.veredicto()} en {sim.total} pasos. Cinta: "
                                 f"{sim.final.cinta or '(en blanco)'}")
            veredicto_t.color = (ft.Colors.GREEN_800 if sim.acepta else
                                 ft.Colors.ORANGE_800 if sim.inconcluso else ft.Colors.RED_800)
        else:
            veredicto_t.value, veredicto_t.color = "Simulación en curso…", ft.Colors.BLUE_GREY_700
        desde = max(0, sim.i - 39)
        ids = sim.descripciones(sim.i)[desde:]
        descripciones_t.controls = [
            ft.Text("Descripciones instantáneas hasta este paso" + (f" (las últimas {len(ids)})" if desde else "")
                    + ":", weight=ft.FontWeight.BOLD),
            ft.Text(("… ⊢ " if desde else "") + " ⊢ ".join(ids), selectable=True, font_family="monospace")]
        filas = sim.tabla()
        traza_t.controls = [ft.Text("Recorrido hasta este paso:", weight=ft.FontWeight.BOLD),
                            ft.Row([tabla_de_filas([filas[0]] + filas[desde + 1: sim.i + 2], sim.i - desde)],
                                   scroll=ft.ScrollMode.AUTO)]
        page.update()

    def generar_reporte_t(e=None):
        if tm["mt"] is None:
            avisar("Primero defina o cargue una máquina de Turing.", error=True)
            return
        cadenas = leer_cadenas(campo_cadenas_t.value)
        if not cadenas:
            avisar("Escriba al menos una cadena (λ para la vacía).", error=True)
            return
        limite = limite_t()
        resultados = reporte_mt(tm["mt"], cadenas, limite)
        tm["reporte"] = reporte_mt_markdown(tm["mt"], resultados, limite)
        cuenta = {k: sum(r.resultado == k for r in resultados) for k in ("acepta", "rechaza", "inconcluso")}
        reporte_t.controls = [
            ft.Text(f"{len(resultados)} cadenas con límite de {limite} pasos: {cuenta['acepta']} aceptadas, "
                    f"{cuenta['rechaza']} rechazadas y {cuenta['inconcluso']} inconclusas.",
                    weight=ft.FontWeight.BOLD),
            ft.Row([tabla_de_filas(tabla_reporte_mt(resultados))], scroll=ft.ScrollMode.AUTO)]
        page.update()

    async def guardar_reporte_t(e):
        if not tm["reporte"]:
            avisar("Primero genere el reporte.", error=True)
            return
        await guardar_archivo(f"reporte-{tm['mt'].nombre or 'maquina-de-turing'}.md", tm["reporte"].encode("utf-8"))

    def ejecutar_universal_t(e=None):
        if tm["mt"] is None:
            avisar("Primero defina o cargue una máquina de Turing.", error=True)
            return
        w = campo_cadena_u.value or ""
        try:
            cmp = comparar_con_universal(tm["mt"], w, limite_t(), limite_t(campo_limite_u, 2000000))
        except CodificacionInvalida as err:
            universal_t.controls = [ft.Text(str(err), color=ft.Colors.RED_700)]
            page.update()
            return
        cod, u = cmp.codificacion, cmp.universal
        tm["pareja"] = cod.pareja(w)
        color = {MT_ACEPTA: ft.Colors.GREEN_800, MT_INCONCLUSO: ft.Colors.ORANGE_800}.get(u.resultado,
                                                                                         ft.Colors.RED_800)
        final = u.final
        universal_t.controls = [
            ft.Text("Numeración de estados y símbolos", weight=ft.FontWeight.BOLD),
            ft.Row([tabla_de_filas(cod.tabla_estados()), tabla_de_filas(cod.tabla_simbolos())], wrap=True,
                   spacing=24, vertical_alignment=ft.CrossAxisAlignment.START),
            ft.Text("Código de cada transición: 0ⁱ 1 0ʲ 1 0ᵏ 1 0ˡ 1 0ᵐ", weight=ft.FontWeight.BOLD),
            ft.Row([tabla_de_filas(cod.tabla_transiciones())], scroll=ft.ScrollMode.AUTO),
            ft.Text(f"⟨M⟩ ({len(cod.codigo)} bits):", weight=ft.FontWeight.BOLD),
            ft.Text(cod.codigo, selectable=True, font_family="monospace", size=12, width=900),
            ft.Text(f"⟨w⟩ = {cod.codificar_cadena(w) or 'λ'}        ⟨M, w⟩ = ⟨M⟩ 111 ⟨w⟩ "
                    f"({len(tm['pareja'])} bits)", selectable=True, font_family="monospace", size=12),
            ft.Text(f"U {u.resultado.upper()} ⟨M, w⟩ después de {u.pasos_u} pasos propios, con los que simuló "
                    f"{u.pasos_m} pasos de M. La simulación directa: {cmp.directa.resultado} en "
                    f"{cmp.directa.pasos} pasos. " + ("Los dos recorridos coinciden."
                                                      if cmp.coinciden else "LOS RECORRIDOS NO COINCIDEN."),
                    size=16, weight=ft.FontWeight.BOLD, color=color if cmp.coinciden else ft.Colors.RED_800),
            ft.Text("Cintas de U al terminar (2: izquierda de la cabeza de M; 3: estado; 4: celda leída y "
                    "derecha, en orden inverso):", weight=ft.FontWeight.BOLD),
            ft.Text(f"cinta 2: {final.cintas[1] or '(en blanco)'}\ncinta 3: {final.cintas[2] or '(en blanco)'}\n"
                    f"cinta 4: {final.cintas[3] or '(en blanco)'}", selectable=True, font_family="monospace",
                    size=12),
            ft.Text("Descripciones instantáneas de M: directas y reconstruidas de las cintas de U"
                    + (" (primeros 200 pasos)" if len(cmp.descripciones_directas) > 200 else "") + ":",
                    weight=ft.FontWeight.BOLD),
            ft.Row([tabla_de_filas(cmp.tabla())], scroll=ft.ScrollMode.AUTO)]
        page.update()

    async def guardar_pareja_t(e):
        if not tm.get("pareja"):
            avisar("Primero ejecute la máquina universal.", error=True)
            return
        await guardar_archivo(f"{tm['mt'].nombre or 'maquina'}-codificacion.txt", tm["pareja"].encode("utf-8"))

    pestana_turing = ft.Column([
        ft.Text("Máquinas de Turing (Práctica 8)", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("M = (Q, Σ, Γ, δ, q0, B, F). Cada símbolo es un solo carácter; el blanco pertenece a Γ pero no a Σ. "
                "La máquina es determinista y se detiene al entrar en un estado de aceptación o cuando δ no está "
                "definida. El blanco de JFLAP (□) se puede escribir tal cual.", italic=True),
        ft.Row([lista_mt, ft.Button("Cargar", on_click=cargar_mt_ejemplo),
                ft.Button("Abrir .jff de JFLAP", icon=ft.Icons.UPLOAD_FILE, on_click=abrir_mt),
                ft.Button("Guardar .jff", icon=ft.Icons.SAVE, on_click=guardar_mt)], wrap=True),
        ft.Row([campo_q_t, campo_sigma_t, campo_gamma_t, campo_b_t, campo_q0_t, campo_f_t], wrap=True),
        campo_delta_t,
        ft.Row([ft.FilledButton("Aplicar definición", icon=ft.Icons.CHECK, on_click=aplicar_mt),
                ft.Button("Reacomodar estados", icon=ft.Icons.AUTO_FIX_HIGH, on_click=reacomodar_t)], wrap=True),
        error_t,
        ft.Divider(),
        ft.Text("Simulación gráfica", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([campo_cadena_t, campo_limite_t,
                ft.Button("Reiniciar", icon=ft.Icons.RESTART_ALT, on_click=mover_t(-10 ** 9)),
                ft.Button("Paso anterior", icon=ft.Icons.NAVIGATE_BEFORE, on_click=mover_t(-1)),
                ft.FilledButton("Paso siguiente", icon=ft.Icons.NAVIGATE_NEXT, on_click=mover_t(1)),
                ft.Button("Ejecutar de corrido", icon=ft.Icons.SKIP_NEXT, on_click=mover_t(10 ** 9))], wrap=True),
        cinta_t, lectura_t, veredicto_t, explicacion_t,
        dibujo_t,
        descripciones_t, traza_t,
        ft.Divider(),
        ft.Text("Reporte de varias cadenas", size=18, weight=ft.FontWeight.BOLD),
        ft.Text("Usa el límite de pasos de arriba. Una cadena es inconclusa si la máquina no se detuvo dentro del "
                "límite.", italic=True),
        campo_cadenas_t,
        ft.Row([ft.FilledButton("Generar reporte", icon=ft.Icons.FACT_CHECK, on_click=generar_reporte_t),
                ft.Button("Guardar reporte (.md)", icon=ft.Icons.SAVE, on_click=guardar_reporte_t)], wrap=True),
        reporte_t,
        ft.Divider(),
        ft.Text("Máquina de Turing universal", size=18, weight=ft.FontWeight.BOLD),
        ft.Text("Codifica la máquina de arriba y la cadena como ⟨M, w⟩ (Hopcroft, Motwani y Ullman, §9.1.2) y "
                "ejecuta esa cadena en la máquina universal U, que es una máquina de Turing de cuatro cintas con "
                "una tabla fija. El resultado se compara, paso a paso, con la simulación directa.", italic=True),
        ft.Row([campo_cadena_u, campo_limite_u,
                ft.FilledButton("Codificar y ejecutar en U", icon=ft.Icons.MEMORY, on_click=ejecutar_universal_t),
                ft.Button("Guardar ⟨M, w⟩ (.txt)", icon=ft.Icons.SAVE, on_click=guardar_pareja_t)], wrap=True),
        universal_t,
        ft.Divider(),
        ft.Text("Definición aplicada", weight=ft.FontWeight.BOLD), resumen_t,
        ft.Text("Función de transición δ (una fila por estado y una columna por símbolo de cinta)",
                weight=ft.FontWeight.BOLD), delta_t,
    ], spacing=10)
    if maquinas_disponibles():
        _primera = CARPETA_TURING / maquinas_disponibles()[0]
        fijar_mt(leer_mt_jff(_primera.read_text(encoding="utf-8"), _primera.stem))


    # ------------------------------------------------------------------
    # Pestaña 13: máquina de Turing universal (Práctica 9, Ejercicio 3)
    # ------------------------------------------------------------------
    BINARIA, UNARIA = "binaria", "unaria"
    esquema_u = ft.Dropdown(label="Esquema de codificación", width=520, value=BINARIA, options=[
        ft.DropdownOption(key=BINARIA, text="Binario de HMU: 0ⁱ10ʲ10ᵏ10ˡ10ᵐ, 11 y 111 (el que lee U)"),
        ft.DropdownOption(key=UNARIA, text="Unario con D y F: ⟨w⟩D…D…F… (el de la máquina universal de JFLAP)")])
    campo_w_u2 = ft.TextField(label="Cadena w (vacía = λ)", width=260)
    campo_pareja_u = ft.TextField(label="Codificación ⟨M, w⟩ (se puede pegar una)", multiline=True, min_lines=3,
                                  max_lines=8, width=900, text_style=ft.TextStyle(font_family="monospace", size=12))
    campo_lim_m_u = ft.TextField(label="Límite de pasos de M (directa)", width=230, value="2000")
    campo_lim_u_u = ft.TextField(label="Límite de pasos de U", width=190, value=str(LIMITE_U))
    error_u = ft.Text(color=ft.Colors.RED_700, selectable=True)
    codificacion_u = ft.Column(spacing=6)
    resultado_u2 = ft.Column(spacing=6)
    ciclo_u = ft.Column(spacing=6)
    campo_cadenas_u = ft.TextField(label="Cadenas del reporte (separadas por comas o renglones; λ = vacía)",
                                   multiline=True, min_lines=2, max_lines=6, width=620)
    reporte_u = ft.Column(spacing=6)
    ux = {"cmp": None, "aplicadas": [], "i": 0, "decodificada": None, "reporte": None}
    u_fija = construir_universal()

    def limites_u():
        return limite_t(campo_lim_m_u, 2000), limite_t(campo_lim_u_u, LIMITE_U)

    def fallo_u(err):
        error_u.value = str(err)
        page.update()

    def tablas_de_codificacion(cod, w, binaria):
        pareja = cod.pareja(w)
        return [
            ft.Text("Numeración de estados y símbolos", weight=ft.FontWeight.BOLD),
            ft.Row([tabla_de_filas(cod.tabla_estados()), tabla_de_filas(cod.tabla_simbolos())], wrap=True,
                   spacing=24, vertical_alignment=ft.CrossAxisAlignment.START),
            ft.Text("Código de cada transición: " + ("0ⁱ 1 0ʲ 1 0ᵏ 1 0ˡ 1 0ᵐ, con D₁ = L y D₂ = R" if binaria else
                                                     "D qᵢ 0 Xⱼ 0 qₖ 0 Xₗ 0 Dₘ, con L = 1 y R = 11"),
                    weight=ft.FontWeight.BOLD),
            ft.Row([tabla_de_filas(cod.tabla_transiciones())], scroll=ft.ScrollMode.AUTO),
            ft.Text(f"⟨M⟩ tiene {len(cod.codigo)} símbolos; ⟨w⟩ = {cod.codificar_cadena(w) or 'λ'}; ⟨M, w⟩ tiene "
                    f"{len(pareja)} símbolos y quedó escrita en el cuadro de arriba.", selectable=True)]

    def codificar_u(e=None):
        if tm["mt"] is None:
            avisar("Primero defina o cargue una máquina en la pestaña 12.", error=True)
            return
        w = campo_w_u2.value or ""
        binaria = esquema_u.value == BINARIA
        try:
            cod = codificar_mt(tm["mt"]) if binaria else codificar_unaria(tm["mt"])
            campo_pareja_u.value = cod.pareja(w)
        except CodificacionInvalida as err:
            return fallo_u(err)
        error_u.value = ""
        codificacion_u.controls = ([ft.Text(f"Máquina de la pestaña 12: {tm['mt'].nombre or 'sin nombre'}",
                                            weight=ft.FontWeight.BOLD)] + tablas_de_codificacion(cod, w, binaria))
        resultado_u2.controls, ciclo_u.controls = [], []
        ux["cmp"] = None
        page.update()

    def leer_pareja_u():
        """(máquina, cadena, ⟨M, w⟩ en binario o None) a partir del cuadro de texto, según el esquema."""
        texto = campo_pareja_u.value or ""
        if esquema_u.value == BINARIA:
            codigo, w = separar_pareja(texto)
            return decodificar_mt(codigo), decodificar_cadena(w), codigo + "111" + w
        mt, w = decodificar_unaria(texto)
        return mt, w, None

    def decodificar_u(e=None):
        try:
            mt, w, _ = leer_pareja_u()
        except CodificacionInvalida as err:
            return fallo_u(err)
        error_u.value = ""
        ux["decodificada"] = mt
        codificacion_u.controls = [
            ft.Text(f"Máquina que describe la codificación ({len(mt.estados)} estados, {len(mt.transiciones)} "
                    f"transiciones) y entrada w = {mostrar_cadena(w)}. Los nombres originales no forman parte del "
                    "código: los estados son q1, q2, … y los símbolos se nombran por su número.",
                    weight=ft.FontWeight.BOLD),
            ft.Text(mt.resumen(), selectable=True, font_family="monospace", size=12),
            ft.Row([tabla_de_filas(mt.tabla_delta())], scroll=ft.ScrollMode.AUTO)]
        page.update()

    def usar_decodificada_u(e):
        if ux["decodificada"] is None:
            avisar("Primero pulse Decodificar.", error=True)
            return
        fijar_mt(ux["decodificada"], "La máquina decodificada quedó cargada en la pestaña 12.")
        page.update()

    def ejecutar_u(e=None):
        limite_m, limite_u = limites_u()
        try:
            mt, w, pareja = leer_pareja_u()
            # U lee la codificación binaria. Si se dio la unaria, la máquina se vuelve a codificar en binario.
            cmp = (comparar_pareja(pareja, limite_m, limite_u) if pareja is not None
                   else comparar_con_universal(mt, w, limite_m, limite_u))
        except CodificacionInvalida as err:
            return fallo_u(err)
        error_u.value = ""
        ux["cmp"], ux["aplicadas"], ux["i"] = cmp, transiciones_aplicadas(cmp), 0
        u = cmp.universal
        color = {MT_ACEPTA: ft.Colors.GREEN_800, MT_INCONCLUSO: ft.Colors.ORANGE_800}.get(u.resultado,
                                                                                         ft.Colors.RED_800)
        resultado_u2.controls = [
            ft.Text(f"U {u.resultado.upper()} ⟨M, w⟩: dio {u.pasos_u} pasos y quedó en su estado «{u.estado_u}»; "
                    f"en ellos simuló {u.pasos_m} pasos de M.", size=17, weight=ft.FontWeight.BOLD, color=color),
            ft.Text(f"Simulación directa de M: {cmp.directa.resultado} en {cmp.directa.pasos} pasos, cinta final "
                    f"{cmp.directa.cinta or '(en blanco)'}. "
                    + ("U y la simulación directa coinciden en el resultado y en cada descripción instantánea."
                       if cmp.coinciden else "U Y LA SIMULACIÓN DIRECTA NO COINCIDEN."),
                    weight=ft.FontWeight.BOLD, color=ft.Colors.BLACK if cmp.coinciden else ft.Colors.RED_800),
            ft.Text(f"U es siempre la misma máquina: {u_fija.cintas} cintas, {len(u_fija.estados)} estados y "
                    f"{len(u_fija.transiciones)} transiciones sobre el alfabeto {{0, 1, B}}. Lo único que recibió es "
                    f"la cadena de {len(u.pareja)} bits de su cinta 1."
                    + ("" if pareja is not None else " (Se dio el esquema unario: la máquina se decodificó y se "
                                                     "volvió a codificar en binario, que es lo que U lee.)"),
                    italic=True)]
        mostrar_ciclo_u()

    def mover_u(delta):
        def accion(e):
            if ux["cmp"] is None:
                avisar("Primero pulse Ejecutar en U.", error=True)
                return
            ux["i"] = max(0, min(len(ux["cmp"].universal.ciclos) - 1, ux["i"] + delta))
            mostrar_ciclo_u()
        return accion

    def mostrar_ciclo_u():
        cmp = ux["cmp"]
        u, cod, i = cmp.universal, cmp.codificacion, ux["i"]
        if not u.ciclos:
            ciclo_u.controls = [ft.Text("U no alcanzó a terminar la preparación con ese límite de pasos.")]
            page.update()
            return
        e = u.ciclos[i]
        cfg = e.configuracion(cod)
        blanco = cod.maquina.blanco

        def casilla(simbolo, k):
            cabeza = k == cfg.cabeza
            return ft.Container(
                ft.Text(simbolo, size=17, weight=ft.FontWeight.BOLD if cabeza else None), width=34, height=34,
                alignment=ft.Alignment.CENTER, bgcolor=ft.Colors.AMBER_300 if cabeza else ft.Colors.WHITE,
                border=ft.Border.all(2 if cabeza else 1,
                                     ft.Colors.DEEP_ORANGE_700 if cabeza else ft.Colors.GREY_400))

        aplicada = ux["aplicadas"][i]
        ultimo = i == len(u.ciclos) - 1
        if e.estado == 2:
            sigue = "La cinta 3 contiene 00 (q₂, el estado de aceptación): U pasa a «acepta» y se detiene."
        elif aplicada is None:
            sigue = ("Ningún código de la cinta 1 empieza con este estado y este símbolo: U llega al 111, M no "
                     "tiene transición y U pasa a «rechaza».")
        else:
            numero, codigo = aplicada
            t = cod.transiciones[numero - 1][0]
            sigue = (f"U recorre la cinta 1 hasta el código n.º {numero}, {codigo}, que es {t}: escribe el estado "
                     f"nuevo en la cinta 3, cambia la celda leída y mueve la cabeza de M.")
            if ultimo and u.resultado == MT_INCONCLUSO:
                sigue += " (Se alcanzó el límite de pasos de U antes de terminar este ciclo.)"
        directa = cmp.descripciones_directas[i] if i < len(cmp.descripciones_directas) else "—"
        propia = cmp.descripciones_universal[i]
        ciclo_u.controls = [
            ft.Text(f"Ciclo {i} de {len(u.ciclos) - 1} (paso {i} de M; U lleva {e.paso_u} pasos)", size=16,
                    weight=ft.FontWeight.BOLD),
            ft.Text(f"cinta 1 (⟨M, w⟩, no cambia): {len(u.pareja)} bits\n"
                    f"cinta 2 (izquierda de la cabeza de M): {e.cintas[1] or '(en blanco)'}\n"
                    f"cinta 3 (estado de M):                 {e.cintas[2] or '(en blanco)'}   = q{e.estado}"
                    f" = {cfg.estado}\n"
                    f"cinta 4 (celda leída y derecha):       {e.cintas[3] or '(en blanco)'}",
                    selectable=True, font_family="monospace", size=13),
            ft.Text("La cinta de M que U tiene guardada (decodificada de las cintas 2 y 4):"),
            ft.Row([casilla(x, k) for k, x in enumerate(cfg.cinta)], spacing=2, wrap=True),
            ft.Text(f"Descripción instantánea según U: {propia}      Simulación directa: {directa}      "
                    + ("Iguales." if propia == directa else "DISTINTAS."), selectable=True,
                    font_family="monospace", size=13),
            ft.Text(sigue, width=900),
            ft.Text("Todos los ciclos" + (" (primeros 200)" if len(u.ciclos) > 200 else "") + ":",
                    weight=ft.FontWeight.BOLD),
            ft.Row([tabla_de_filas(cmp.tabla(), i if i < 200 else None)], scroll=ft.ScrollMode.AUTO)]
        page.update()

    def generar_reporte_u(e=None):
        if tm["mt"] is None:
            avisar("Primero defina o cargue una máquina en la pestaña 12.", error=True)
            return
        cadenas = leer_cadenas(campo_cadenas_u.value)
        if not cadenas:
            avisar("Escriba al menos una cadena (λ para la vacía).", error=True)
            return
        limite_m, limite_u = limites_u()
        try:
            comparaciones = reporte_universal(tm["mt"], cadenas, limite_m, limite_u)
        except CodificacionInvalida as err:
            return fallo_u(err)
        error_u.value = ""
        ux["reporte"] = reporte_universal_markdown(tm["mt"], comparaciones, limite_m, limite_u)
        iguales = sum(c.coinciden for c in comparaciones)
        reporte_u.controls = [
            ft.Text(f"{tm['mt'].nombre or 'Máquina de la pestaña 12'}: U y la simulación directa coinciden en "
                    f"{iguales} de {len(comparaciones)} cadenas.", weight=ft.FontWeight.BOLD,
                    color=ft.Colors.GREEN_800 if iguales == len(comparaciones) else ft.Colors.RED_800),
            ft.Row([tabla_de_filas(tabla_reporte_universal(comparaciones))], scroll=ft.ScrollMode.AUTO)]
        page.update()

    async def guardar_reporte_u(e):
        if not ux["reporte"]:
            avisar("Primero genere el reporte.", error=True)
            return
        await guardar_archivo(f"reporte-universal-{tm['mt'].nombre or 'maquina'}.md", ux["reporte"].encode("utf-8"))

    async def guardar_codificacion_u(e):
        if not (campo_pareja_u.value or "").strip():
            avisar("No hay ninguna codificación que guardar.", error=True)
            return
        await guardar_archivo("codificacion.txt", campo_pareja_u.value.strip().encode("utf-8"))

    pestana_universal = ft.Column([
        ft.Text("Máquina de Turing universal (Práctica 9)", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("U es una sola máquina de Turing, con una tabla de transiciones fija, que recibe la descripción de "
                "otra máquina M y una entrada w como una cadena ⟨M, w⟩ y se comporta como M con w: acepta si M "
                "acepta, rechaza si M rechaza y no se detiene si M no se detiene.", italic=True),
        ft.Row([esquema_u, campo_w_u2], wrap=True),
        ft.Row([ft.FilledButton("Codificar la máquina de la pestaña 12", icon=ft.Icons.DATA_ARRAY,
                                on_click=codificar_u),
                ft.Button("Decodificar", icon=ft.Icons.TRANSLATE, on_click=decodificar_u),
                ft.Button("Usar la máquina decodificada en la pestaña 12", icon=ft.Icons.OPEN_IN_NEW,
                          on_click=usar_decodificada_u),
                ft.Button("Guardar la codificación (.txt)", icon=ft.Icons.SAVE, on_click=guardar_codificacion_u)],
               wrap=True),
        campo_pareja_u,
        error_u, codificacion_u,
        ft.Divider(),
        ft.Text("Ejecución en U", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([campo_lim_m_u, campo_lim_u_u,
                ft.FilledButton("Ejecutar en U", icon=ft.Icons.MEMORY, on_click=ejecutar_u),
                ft.Button("Primer ciclo", icon=ft.Icons.RESTART_ALT, on_click=mover_u(-10 ** 9)),
                ft.Button("Ciclo anterior", icon=ft.Icons.NAVIGATE_BEFORE, on_click=mover_u(-1)),
                ft.Button("Ciclo siguiente", icon=ft.Icons.NAVIGATE_NEXT, on_click=mover_u(1)),
                ft.Button("Último ciclo", icon=ft.Icons.SKIP_NEXT, on_click=mover_u(10 ** 9))], wrap=True),
        resultado_u2, ciclo_u,
        ft.Divider(),
        ft.Text("Reporte: la máquina de la pestaña 12 en U y directamente", size=18, weight=ft.FontWeight.BOLD),
        campo_cadenas_u,
        ft.Row([ft.FilledButton("Generar reporte", icon=ft.Icons.FACT_CHECK, on_click=generar_reporte_u),
                ft.Button("Guardar reporte (.md)", icon=ft.Icons.SAVE, on_click=guardar_reporte_u)], wrap=True),
        reporte_u,
    ], spacing=10)

    pestanas = ft.Tabs(
        length=13,
        selected_index=0,
        content=ft.Column([
            ft.TabBar(tabs=[ft.Tab(label="1. Definir"), ft.Tab(label="2. Autómata"),
                            ft.Tab(label="3. Simular"), ft.Tab(label="4. Lenguajes"),
                            ft.Tab(label="5. Paso a paso"), ft.Tab(label="6. ER → autómata"),
                            ft.Tab(label="7. Autómata → ER"), ft.Tab(label="8. Validadores"),
                            ft.Tab(label="9. Dibujo y simulación"), ft.Tab(label="10. Autómata de pila"),
                            ft.Tab(label="11. GIC ↔ autómata de pila"),
                            ft.Tab(label="12. Máquina de Turing"),
                            ft.Tab(label="13. Máquina universal")]),
            ft.TabBarView(controls=[
                ft.Container(ft.Column([pestana_definir], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([vista], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_simular], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_lenguajes], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_algoritmos], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_er], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_afd_er], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_validadores], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_grafica], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_pila], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_equivalencia], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_turing], scroll=ft.ScrollMode.AUTO), padding=10),
                ft.Container(ft.Column([pestana_universal], scroll=ft.ScrollMode.AUTO), padding=10),
            ], expand=True),
        ], expand=True),
        expand=True,
    )
    page.scroll = None
    page.add(pestanas)

    # Autómata inicial: el AFND-λ del Anexo 3.
    inicial = Automata("ab", ["q0", "q1"], "q0", ["q1"], [("q0", "a", "q1"), ("q0", "b", "q0"), ("q0", "", "q1")],
                       nombre="anexo3")
    preparar_tabla(aut=inicial)
    fijar(inicial)


if __name__ == "__main__":
    ft.run(main)
