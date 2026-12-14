"""Capturas de la interfaz para docs/practica9/ (pestaña 13: máquina de Turing universal).

Requiere la aplicación en modo web y Playwright (no forma parte de requirements.txt):

    FLET_FORCE_WEB_SERVER=true FLET_SERVER_PORT=8551 python src/app.py
    pip install playwright && python -m playwright install chromium
    python herramientas/capturas_p9.py [http://127.0.0.1:8551/]

Hace los mismos clics que un usuario y guarda las imágenes en evidencias/practica9/app/.
"""

import pathlib
import sys
import time

from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "evidencias" / "practica9" / "app"
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8551/"
CADENA = "Cadena w (vacía = λ)"
PAREJA = "Codificación ⟨M, w⟩ (se puede pegar una)"
# ⟨M, w⟩ del ejemplo 8.2 de Hopcroft, Motwani y Ullman (0ⁿ1ⁿ) con w = 0011. Esta máquina no está en la
# pestaña 12: la codificación se pega tal cual.
LIBRO = ("010100010000100" "11" "0100000100000100000100" "11" "00010100010100" "11" "0001000001000100000100" "11"
         "0001001000010000010" "11" "000010100001010" "11" "00001000001000010000010" "11" "0000100001010000100"
         "11" "00000100000100000100000100" "11" "0000010001001000100" "111" "0101001" "00")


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

        def escribir(etiqueta, valor, borrar=40, rapido=False):
            campo = pg.get_by_role("textbox", name=etiqueta, exact=True)
            campo.scroll_into_view_if_needed()
            campo.click()
            if rapido:  # sustituye todo el contenido de una vez (para el cuadro de varios renglones)
                campo.fill(valor)
                pausa(0.8)
                return
            pg.keyboard.press("End")
            for _ in range(borrar):  # vacía el campo (Ctrl+A no selecciona en Flutter web)
                pg.keyboard.press("Backspace")
            pg.keyboard.type(valor, delay=15)
            pausa(0.8)

        def rueda(dy):
            pg.mouse.move(750, 700)
            pg.mouse.wheel(0, dy)
            pausa(0.8)

        def pestana(nombre):
            pg.get_by_role("tab", name=nombre).click()
            pausa(2)

        def cargar(ruta):
            pestana("12. Máquina de Turing")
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
            pestana("13. Máquina universal")
            rueda(-9000)

        def foto(nombre):
            pg.screenshot(path=str(SALIDA / f"{nombre}.png"))
            print("captura", nombre)

        def a_la_vista(texto):
            pg.get_by_text(texto, exact=True).first.scroll_into_view_if_needed()
            pausa(0.6)

        def esquema(tecla):
            """Abre la lista de esquemas (con la pestaña al inicio) y pasa a la opción de abajo o de arriba."""
            rueda(-9000)
            pg.mouse.click(285, 197)
            pausa()
            pg.keyboard.press(tecla)
            pg.keyboard.press("Enter")
            pausa()

        def ciclo_a_la_vista():
            a_la_vista("Ejecución en U")
            rueda(330)

        # 3.1 Codificación de la máquina del 404 con w = 0110 y decodificación.
        cargar("practica8/L7-404.jff")
        foto("inicio")
        escribir(CADENA, "0110")
        boton("Codificar la máquina de la pestaña 12")
        pausa(1.5)
        foto("404-codificacion")
        boton("Decodificar")
        pausa(1.5)
        foto("404-decodificacion")

        # 3.2 Ejecución en U, ciclo por ciclo.
        boton("Ejecutar en U")
        pausa(3)
        ciclo_a_la_vista()
        foto("404-ciclo-0")
        boton("Ciclo siguiente", 2)
        foto("404-ciclo-2")
        boton("Ciclo anterior")
        foto("404-ciclo-retroceso")
        boton("Último ciclo")
        foto("404-ciclo-final")

        # Una cadena que M rechaza (406 con «(()») y una máquina que no se detiene (402): U tampoco.
        cargar("practica8/L7-406.jff")
        escribir(CADENA, "(()")
        boton("Codificar la máquina de la pestaña 12")
        boton("Ejecutar en U")
        pausa(3)
        ciclo_a_la_vista()
        boton("Último ciclo")
        foto("406-rechaza")
        cargar("practica8/L7-402.jff")
        escribir(CADENA, "")
        boton("Codificar la máquina de la pestaña 12")
        escribir("Límite de pasos de M (directa)", "200", borrar=10)
        escribir("Límite de pasos de U", "60000", borrar=10)
        boton("Ejecutar en U")
        pausa(4)
        ciclo_a_la_vista()
        boton("Último ciclo")
        foto("402-inconcluso")
        escribir("Límite de pasos de M (directa)", "2000", borrar=10)
        escribir("Límite de pasos de U", "2000000", borrar=10)

        # Una codificación pegada: la máquina 0ⁿ1ⁿ del libro, que no está en la pestaña 12.
        rueda(-9000)
        escribir(PAREJA, LIBRO, borrar=900, rapido=True)
        boton("Decodificar")
        pausa(1.5)
        foto("pegada-decodificacion")
        boton("Ejecutar en U")
        pausa(3)
        ciclo_a_la_vista()
        boton("Último ciclo")
        foto("pegada-ejecucion")
        rueda(-9000)
        escribir(PAREJA, "0101012", borrar=900, rapido=True)
        boton("Decodificar")
        foto("codificacion-invalida")

        # El esquema unario, el de la máquina universal que se usa en JFLAP.
        cargar("practica8/L7-404.jff")
        esquema("ArrowDown")
        escribir(CADENA, "0110")
        boton("Codificar la máquina de la pestaña 12")
        pausa(1.5)
        foto("404-unaria")
        esquema("ArrowUp")

        # 3.3 Reporte de varias cadenas con la máquina del 393.
        cargar("practica8/L7-393.jff")
        escribir("Cadenas del reporte (separadas por comas o renglones; λ = vacía)",
                 "λ, 01, 10, 0011, 0110, 100110, 0, 1, 00, 011, 0010, 11010")
        boton("Generar reporte")
        pausa(6)
        a_la_vista("Reporte: la máquina de la pestaña 12 en U y directamente")
        foto("393-reporte")
        navegador.close()


if __name__ == "__main__":
    main()
