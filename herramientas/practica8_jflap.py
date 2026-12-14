r"""Práctica 8, Ejercicio 1: ejecuta herramientas/JflapTuring.java sobre turing/practica8/.

Para cada máquina de practica8_catalogo.py abre la ventana real de JFLAP 7.1, fotografía el
diagrama, prueba todas las cadenas con Input > Multiple Run (o Multiple Run (Transducer) si la
máquina calcula una función) y recorre con Input > Step una cadena aceptada y una rechazada.
Las máquinas que generan cadenas no se detienen: se recorren con Step el número de pasos que
indica el catálogo. Las capturas y los archivos .tsv quedan en evidencias/practica8/jflap/<nombre>/.

Requiere Java y JFLAP 7.1:

    set JFLAP_JAR=C:\ruta\JFLAP7.1.jar
    python herramientas/practica8_jflap.py [nombre ...]
"""

import os
import pathlib
import subprocess
import sys
import tempfile

from practica8_catalogo import CARPETA, CASOS, FUNCION, GENERADOR, LENGUAJE, MAQUINAS, RAIZ, main as escribir_jff

EVIDENCIAS = RAIZ / "evidencias" / "practica8" / "jflap"
LIMITE = 100000
MODOS = {LENGUAJE: "lenguaje", FUNCION: "funcion", GENERADOR: "ninguno"}


def visible(cadena):
    return cadena or "λ"


def renglon(caso, carpeta=CARPETA, evidencias=EVIDENCIAS):
    mt = caso.maquina()
    if caso.tipo == GENERADOR:
        recorridos, limite = [f"gen=λ:{caso.pasos}"], caso.pasos
    else:
        recorridos = [f"{clave}={visible(w)}:{mt.ejecutar(w, LIMITE).pasos}"
                      for clave, w in (("si", caso.paso_si), ("no", caso.paso_no)) if w is not None]
        limite = LIMITE
    return "\t".join([str(carpeta / f"{caso.nombre}.jff"), MODOS[caso.tipo],
                      ",".join(visible(w) for w in caso.cadenas), ",".join(recorridos),
                      str(evidencias / caso.nombre), str(limite)])


def ejecutar(renglones):
    jar = os.environ.get("JFLAP_JAR")
    if not jar or not pathlib.Path(jar).is_file():
        sys.exit("Defina JFLAP_JAR con la ruta de JFLAP7.1.jar")
    with tempfile.TemporaryDirectory() as tmp:
        clases = pathlib.Path(tmp) / "clases"
        clases.mkdir()
        subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "-cp", jar, "-d", str(clases),
                        str(RAIZ / "herramientas" / "JflapTuring.java")], check=True)
        lista = pathlib.Path(tmp) / "lista.tsv"
        lista.write_text("\n".join(renglones) + "\n", encoding="utf-8")
        r = subprocess.run(["java", "-Duser.language=en", "-Dfile.encoding=UTF-8", "-cp",
                            os.pathsep.join([str(clases), jar]), "JflapTuring", str(lista)],
                           stdout=subprocess.PIPE, text=True, encoding="utf-8")
        if r.returncode:
            sys.exit(r.stdout)


def main():
    escribir_jff()
    elegidos = [CASOS[n] for n in sys.argv[1:]] or MAQUINAS
    ejecutar([renglon(c) for c in elegidos])
    for caso in elegidos:
        print(f"--- {caso.nombre}")
        print((EVIDENCIAS / caso.nombre / "corridas.tsv").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
