r"""Práctica 10: ejecuta en JFLAP 7.1 las máquinas del Ejercicio 1 y los autómatas finitos de los Ejercicios 2 y 3.

Máquinas de Turing (herramientas/JflapTuring.java, la herramienta de las Prácticas 8 y 9, sobre turing/practica10/):

* De cada decididor fotografía el diagrama, prueba todas las cadenas con Input > Multiple Run y recorre con
  Input > Step la cadena aceptada y la rechazada del catálogo.
* De cada variante fotografía el diagrama y pulsa Step PASOS_CICLO veces con la primera cadena con la que no
  se detiene; además ejecuta todas esas cadenas hasta LIMITE_CICLO pasos (corridas.tsv). No se abre Multiple
  Run porque esas corridas no terminan.

Autómatas finitos (herramientas/JflapPasos.java y JflapLote.java, las herramientas de la Práctica 2): escribe
automatas/practica10/identificador.jff y hobbits.jff, recorre con Input > Step with Closure las cadenas que indica
el diccionario AFD y anota en resultado.tsv lo que responde el simulador de JFLAP con las cadenas de prueba.

Las capturas y los archivos .tsv quedan en evidencias/practica10/jflap/<nombre>/.

    set JFLAP_JAR=C:\ruta\JFLAP7.1.jar
    python herramientas/practica10_jflap.py
"""

import os
import pathlib
import subprocess
import sys
import tempfile

from practica10_catalogo import CARPETA, PROBLEMAS, RAIZ, main as escribir_jff
from practica8_jflap import ejecutar, visible

from compilador import automata_identificador
from formatos import guardar
from problemas import automata_hobbits, resolver_hobbits

EVIDENCIAS = RAIZ / "evidencias" / "practica10" / "jflap"
LIMITE = 100000
LIMITE_CICLO = 1000
PASOS_CICLO = 12


def renglon(nombre, modo, cadenas, recorridos, limite):
    return "\t".join([str(CARPETA / f"{nombre}.jff"), modo, ",".join(visible(w) for w in cadenas),
                      ",".join(recorridos), str(EVIDENCIAS / nombre), str(limite)])


def renglones():
    for p in PROBLEMAS:
        m = p.decididor()
        recorridos = [f"{clave}={visible(w)}:{m.ejecutar(w, LIMITE).pasos}"
                      for clave, w in (("si", p.paso_si), ("no", p.paso_no))]
        yield renglon(m.nombre, "lenguaje", p.aceptadas + p.rechazadas, recorridos, LIMITE)
        v = p.variante()
        yield renglon(v.nombre, "ninguno", p.ciclo, [f"ciclo={visible(p.ciclo[0])}:{PASOS_CICLO}"], LIMITE_CICLO)


AUTOMATAS = RAIZ / "automatas" / "practica10"
SOLUCION_HOBBITS = "".join(resolver_hobbits()[0])
# nombre -> (autómata, cadenas que se recorren con Step: clave -> cadena, cadenas que se prueban)
AFD = {
    "identificador": (automata_identificador, {"si": "ld_", "no": "dl"},
                      ["l", "_", "ld_", "_dl", "lll", "", "d", "dl", "d_"]),
    "hobbits": (automata_hobbits, {"si": SOLUCION_HOBBITS},
                [SOLUCION_HOBBITS, SOLUCION_HOBBITS[:-1], "", "H", "Oo", "mm"]),
}


def automatas_finitos():
    """Escribe los .jff, captura los recorridos con Step with Closure y guarda los veredictos de JFLAP."""
    jar = os.environ.get("JFLAP_JAR")
    if not jar or not pathlib.Path(jar).is_file():
        sys.exit("Defina JFLAP_JAR con la ruta de JFLAP7.1.jar")
    AUTOMATAS.mkdir(parents=True, exist_ok=True)
    pasos, casos = [], []
    for nombre, (construir, recorridos, cadenas) in AFD.items():
        jff = guardar(construir(), AUTOMATAS / f"{nombre}.jff")
        (EVIDENCIAS / nombre).mkdir(parents=True, exist_ok=True)
        pasos += [f"{jff}\t{w}\t{EVIDENCIAS / nombre / f'paso-{clave}.png'}" for clave, w in recorridos.items()]
        casos += [f"{jff}\t{w}" for w in cadenas]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        clases = tmp / "clases"
        clases.mkdir()
        subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "-cp", jar, "-d", str(clases)]
                       + [str(RAIZ / "herramientas" / f) for f in ("JflapPasos.java", "JflapLote.java")], check=True)
        base = ["java", "-Duser.language=en", "-Dfile.encoding=UTF-8", "-cp", os.pathsep.join([str(clases), jar])]
        (tmp / "pasos.tsv").write_text("\n".join(pasos) + "\n", encoding="utf-8")
        (tmp / "casos.tsv").write_text("\n".join(casos) + "\n", encoding="utf-8")
        subprocess.run(base + ["JflapPasos", str(tmp / "pasos.tsv")], check=True)
        subprocess.run(base + ["JflapLote", str(tmp / "casos.tsv"), str(tmp / "res.tsv")], check=True)
        veredictos = [r.split("\t") for r in (tmp / "res.tsv").read_text(encoding="utf-8").splitlines()]
    for nombre, (construir, _, cadenas) in AFD.items():
        aut = construir()
        lineas = ["cadena\tJFLAP\tsoftware"]
        for jff, w, v in veredictos:
            if pathlib.Path(jff).stem == nombre:
                lineas.append(f"{visible(w)}\t{'Accept' if v == 'true' else 'Reject'}\t"
                              f"{'acepta' if aut.acepta(w) else 'rechaza'}")
        (EVIDENCIAS / nombre / "resultado.tsv").write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
        print(f"--- {nombre}")
        print("\n".join(lineas))


def main():
    escribir_jff()
    automatas_finitos()
    ejecutar(list(renglones()))
    for p in PROBLEMAS:
        for nombre in (p.clave, p.clave + "-reconocedor"):
            print(f"--- {nombre}")
            print((EVIDENCIAS / nombre / "corridas.tsv").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
