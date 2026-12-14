"""Capturas de la interfaz para docs/practica8/ (pestaña 12: máquinas de Turing).

Requiere la aplicación en modo web y Playwright (no forma parte de requirements.txt):

    FLET_FORCE_WEB_SERVER=true FLET_SERVER_PORT=8551 python src/app.py
    pip install playwright && python -m playwright install chromium
    python herramientas/capturas_p8.py [http://127.0.0.1:8551/]

Hace los mismos clics que un usuario y guarda las imágenes en evidencias/practica8/app/.
"""

import pathlib
import sys
import time

from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "evidencias" / "practica8" / "app"
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8551/"
CADENA = "Cadena w (vacía = λ)"


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        pg = navegador.new_page(viewport={"width": 1500, "height": 1250})
        pg.goto(URL)
        time.sleep(8)
        pg.locator("flt-semantics-placeholder").dispatch_event("click")
        time.sleep(2)

        def pausa(s=1.2):
            time.sleep(s)

        def boton(nombre, veces=1):
            for _ in range(veces):
                pg.get_by_role("button", name=nombre, exact=True).first.click()
                pausa(0.9)

        def escribir(etiqueta, valor, borrar=40):
            campo = pg.get_by_role("textbox", name=etiqueta, exact=True)
            campo.scroll_into_view_if_needed()
            campo.click()
            pg.keyboard.press("End")
            for _ in range(borrar):  # vacía el campo (Ctrl+A no selecciona en Flutter web)
                pg.keyboard.press("Backspace")
            pg.keyboard.type(valor, delay=15)
            pausa(0.8)

        def rueda(dy):
            pg.mouse.move(750, 700)
            pg.mouse.wheel(0, dy)
            pausa(0.8)

        def cargar(ruta):
            rueda(-9000)
            campo = pg.get_by_role("textbox", name="Máquinas de Turing del repositorio (una cinta)")
            campo.scroll_into_view_if_needed()
            campo.click()
            campo.fill(ruta)
            pausa()
            pg.get_by_text(ruta, exact=True).last.click()
            pausa()
            boton("Cargar")
            pausa(1.5)

        def foto(nombre):
            pg.screenshot(path=str(SALIDA / f"{nombre}.png"))
            print("captura", nombre)

        def a_la_vista(texto):
            pg.get_by_text(texto, exact=True).first.scroll_into_view_if_needed()
            pausa(0.6)

        def simular(cadena, nombre, pasos=(), limite=None):
            """Escribe la cadena y fotografía los pasos pedidos y el final, con la simulación a la vista."""
            escribir(CADENA, cadena)
            if limite:
                escribir("Límite de pasos", limite, borrar=10)
            boton("Paso siguiente")
            a_la_vista("Simulación gráfica")
            hechos = 0
            for k in pasos:
                boton("Paso siguiente", k - hechos)
                hechos = k
                foto(f"{nombre}-paso-{k}")
            boton("Ejecutar de corrido")
            foto(f"{nombre}-final")

        pg.get_by_role("tab", name="12. Máquina de Turing").click()
        pausa(2)

        # 2.1 Definición: la máquina del 393, que es la que aparece al abrir, y tres errores de validación.
        foto("definicion-393")
        escribir("Alfabeto de entrada Σ", "0, 1, B")
        boton("Aplicar definición")
        foto("error-blanco-en-sigma")
        escribir("Alfabeto de entrada Σ", "0, 1")
        escribir("Alfabeto de cinta Γ (vacío = se deduce)", "0, 1, B")
        boton("Aplicar definición")
        foto("error-simbolo-fuera-de-gamma")
        escribir("Alfabeto de cinta Γ (vacío = se deduce)", "0, 1, X, B")
        boton("Aplicar definición")

        # 2.2 Simulación gráfica: avance, retroceso y ejecución de corrido.
        escribir(CADENA, "0011")
        boton("Paso siguiente")
        a_la_vista("Simulación gráfica")
        foto("393-0011-paso-0")
        boton("Paso siguiente")
        foto("393-0011-paso-1")
        boton("Paso siguiente", 4)
        foto("393-0011-paso-5")
        boton("Paso anterior")
        foto("393-0011-retroceso")
        boton("Ejecutar de corrido")
        foto("393-0011-final")
        rueda(700)
        foto("393-0011-descripciones")
        simular("011", "393-011")

        # La cinta crece hacia la izquierda (399) y una máquina que no se detiene (402): inconcluso.
        cargar("practica8/L7-399.jff")
        foto("importar-399")
        simular("111", "399-111", pasos=(2, 8))
        cargar("practica8/L7-402.jff")
        simular("", "402-inconcluso", limite="363")
        escribir("Límite de pasos", "10000", borrar=10)

        # 2.3 Reporte de varias cadenas.
        cargar("practica8/L7-395.jff")
        escribir("Cadenas del reporte (separadas por comas o renglones; λ = vacía)",
                 "λ, abc, aabbcc, aaabbbccc, a, ab, abcc, aabbc, acb, abcabc")
        boton("Generar reporte")
        pausa(2)
        a_la_vista("Reporte de varias cadenas")
        foto("395-reporte")
        cargar("practica8/L7-403.jff")
        escribir("Límite de pasos", "500", borrar=10)
        escribir("Cadenas del reporte (separadas por comas o renglones; λ = vacía)", "λ")
        boton("Generar reporte")
        pausa(2)
        a_la_vista("Reporte de varias cadenas")
        foto("403-reporte-inconcluso")
        escribir("Límite de pasos", "10000", borrar=10)

        # Puntaje adicional: la máquina universal con la máquina del 404 y con la del 406.
        cargar("practica8/L7-404.jff")
        escribir("Cadena w para ⟨M, w⟩ (vacía = λ)", "0110")
        boton("Codificar y ejecutar en U")
        pausa(3)
        a_la_vista("Máquina de Turing universal")
        foto("404-universal-codificacion")
        rueda(820)
        foto("404-universal-comparacion")
        cargar("practica8/L7-406.jff")
        escribir("Cadena w para ⟨M, w⟩ (vacía = λ)", "(()")
        boton("Codificar y ejecutar en U")
        pausa(3)
        a_la_vista("Máquina de Turing universal")
        rueda(900)
        foto("406-universal-rechaza")
        navegador.close()


if __name__ == "__main__":
    main()
