r"""Práctica 9: ejecuta en JFLAP 7.1 las máquinas que simulan a otras y guarda las evidencias.

Usa herramientas/JflapTuring.java, la misma herramienta de la Práctica 8, sobre los archivos que
descarga herramientas/practica9_repos.py y sobre la máquina universal propia (turing/universal/U.jff).
Para cada grupo deja en evidencias/practica9/jflap/<grupo>/ lo que mostró JFLAP y, en casos.tsv, qué
máquina y qué cadena corresponden a cada renglón y qué resultado da la simulación directa.

    set JFLAP_JAR=C:\ruta\JFLAP7.1.jar
    python herramientas/practica9_repos.py
    python herramientas/practica9_jflap.py
"""

import os
import pathlib
import subprocess
import sys
import tempfile

from practica9_catalogo import (AFD, CADENAS_AFD, EJEMPLOS_RCOPSTEIN, PRUEBAS_RCOPSTEIN, RAIZ, SIMULADAS, cadenas,
                                main as escribir_codigos, maquina)
from practica9_repos import rcopstein_con_estados, ruta
from universal import codificar, codificar_afd, codificar_unaria

EVIDENCIAS = RAIZ / "evidencias" / "practica9" / "jflap"
LIMITE = 50_000_000
LIMITE_CICLO = 200_000
PROPIA = ["L7-404", "L7-406", "L7-393"]      # máquinas que se ejecutan en U.jff dentro de JFLAP


def visible(w):
    return w or "λ"


def renglon(jff, modo, entradas, recorridos, carpeta, limite=LIMITE):
    return "\t".join([str(jff), modo, ",".join(entradas), ",".join(recorridos), str(carpeta), str(limite)])


def casos(carpeta, filas):
    """casos.tsv: máquina, cadena, resultado y pasos de la simulación directa, y la entrada codificada."""
    carpeta.mkdir(parents=True, exist_ok=True)
    lineas = ["maquina\tcadena\tdirecta\tpasos\tentrada"] + ["\t".join(str(c) for c in f) for f in filas]
    (carpeta / "casos.tsv").write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")


def directa(nombre, w, limite=100000):
    r = maquina(nombre).ejecutar(w, limite)
    return r.resultado, r.pasos


def grupos():
    """(tipo de máquina para el diálogo de JFLAP, renglones) y, de paso, escribe los casos.tsv."""
    con_bloques, estandar = [], []
    # Ejercicio 1: las dos máquinas que simulan autómatas finitos.
    entradas = [codificar_afd(AFD, w) for w in CADENAS_AFD]
    for clave in ("kolesnikov", "haitrieu"):
        carpeta = EVIDENCIAS / f"afd-{clave}"
        casos(carpeta, [(AFD.nombre, visible(w), "acepta" if AFD.acepta(w) else "rechaza", len(w), e)
                        for w, e in zip(CADENAS_AFD, entradas)])
        con_bloques.append(renglon(ruta(clave), "funcion", entradas, [], carpeta))
    # Ejercicio 2: la máquina universal de una cinta (lyhng) con cada máquina de la Lista 7.
    for nombre in SIMULADAS:
        cod = codificar_unaria(maquina(nombre))
        entradas = [cod.pareja(w) for w in cadenas(nombre)]
        carpeta = EVIDENCIAS / "lyhng" / nombre
        casos(carpeta, [(nombre, visible(w), *directa(nombre, w), e) for w, e in zip(cadenas(nombre), entradas)])
        # Con Step, la entrada más corta de la 404 (aceptada) y de la 401 (rechazada).
        recorridos = {"L7-404": [f"si={entradas[0]}:2827"], "L7-401": [f"no={entradas[-1]}:1647"]}.get(nombre, [])
        con_bloques.append(renglon(ruta("lyhng"), "funcion", entradas, recorridos, carpeta))
    entrada = codificar_unaria(maquina("ciclo")).pareja("aa")
    carpeta = EVIDENCIAS / "lyhng" / "ciclo"
    casos(carpeta, [("ciclo", "aa", *directa("ciclo", "aa", 1000), entrada)])
    con_bloques.append(renglon(ruta("lyhng"), "ninguno", [entrada], [], carpeta, LIMITE_CICLO))
    # La de cuatro cintas (rcopstein): tal como se distribuye y con <state> en lugar de <block>.
    estandar.append(renglon(ruta("rcopstein"), "abrir", [], [], EVIDENCIAS / "rcopstein"))
    carpeta = EVIDENCIAS / "rcopstein-con-estados"
    filas = [("ejemplo del informe", w, dice, "", e) for e, w, dice in EJEMPLOS_RCOPSTEIN]
    filas += [("δ(Q1, 0) = (Q1, 0, R)", visible(w), "", "", e) for e, w in PRUEBAS_RCOPSTEIN]
    casos(carpeta, filas)
    estandar.append(renglon(rcopstein_con_estados(), "ninguno", [f[4] for f in filas], [], carpeta, 1_000_000))
    # La máquina universal propia (cuatro cintas, codificación de HMU) dentro de JFLAP.
    u = RAIZ / "turing" / "universal" / "U.jff"
    for nombre in PROPIA:
        cod = codificar(maquina(nombre))
        entradas = [cod.pareja(w) for w in cadenas(nombre)]
        carpeta = EVIDENCIAS / "propia" / nombre
        casos(carpeta, [(nombre, visible(w), *directa(nombre, w), e) for w, e in zip(cadenas(nombre), entradas)])
        recorridos = [f"si={entradas[4]}:733"] if nombre == "L7-404" else []     # 0110 en la 404
        estandar.append(renglon(u, "ninguno", entradas, recorridos, carpeta))
    return [(1, con_bloques), (0, estandar)]


def main():
    jar = os.environ.get("JFLAP_JAR")
    if not jar or not pathlib.Path(jar).is_file():
        sys.exit("Defina JFLAP_JAR con la ruta de JFLAP7.1.jar")
    if not ruta("lyhng").is_file():
        sys.exit("Faltan los repositorios: ejecute antes python herramientas/practica9_repos.py")
    escribir_codigos()
    with tempfile.TemporaryDirectory() as tmp:
        clases = pathlib.Path(tmp) / "clases"
        clases.mkdir()
        subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "-cp", jar, "-d", str(clases),
                        str(RAIZ / "herramientas" / "JflapTuring.java")], check=True)
        for tipo, renglones in grupos():
            lista = pathlib.Path(tmp) / f"lista{tipo}.tsv"
            lista.write_text("\n".join(renglones) + "\n", encoding="utf-8")
            r = subprocess.run(["java", f"-Dtipo={tipo}", "-Dsalida=true", "-Despera=300", "-Duser.language=en",
                                "-Dfile.encoding=UTF-8", "-cp", os.pathsep.join([str(clases), jar]), "JflapTuring",
                                str(lista)], stdout=subprocess.PIPE, text=True, encoding="utf-8")
            print("\n".join(linea for linea in r.stdout.splitlines() if linea.startswith(("ok", "error"))))
            if r.returncode:
                sys.exit(r.stdout[-3000:])


if __name__ == "__main__":
    main()
