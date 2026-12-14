"""Práctica 9: descarga en externos/ los cuatro repositorios que analiza la práctica.

Los archivos de esos repositorios no se redistribuyen aquí (externos/ está en .gitignore):
se clonan de su origen, en la confirmación exacta que se probó.

    python herramientas/practica9_repos.py
"""

import pathlib
import re
import subprocess

RAIZ = pathlib.Path(__file__).resolve().parent.parent
EXTERNOS = RAIZ / "externos"

# clave: (repositorio, confirmación probada, máquina principal)
REPOS = {
    "kolesnikov": ("dankolesnikov/DFAtoTuringMachine", "b9489b317ce0f897821ec8ed7979a23308d765be",
                   "FinalRelease.jff"),
    "haitrieu": ("HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA", "603bd0ddbe7fd188c1290cf5d7b18e9872045555",
                 "block_machine_new.jff"),
    "lyhng": ("lyhng/universal-tm", "1ddbfb780541eb80e6a4495e223e36cb0e985773", "src/main.jff"),
    "rcopstein": ("rcopstein/universal-turing-machine", "6103b3a7491a002264da34b404dbf1998778c99c",
                  "Universal Turing Machine.jff"),
}


def ruta(clave: str) -> pathlib.Path:
    """El archivo .jff principal del repositorio ``clave``."""
    return EXTERNOS / clave / REPOS[clave][2]


def url(clave: str) -> str:
    return f"https://github.com/{REPOS[clave][0]}"


def descargar():
    EXTERNOS.mkdir(exist_ok=True)
    for clave, (repo, commit, _) in REPOS.items():
        destino = EXTERNOS / clave
        if not destino.is_dir():
            subprocess.run(["git", "clone", "-q", f"https://github.com/{repo}.git", str(destino)], check=True)
        subprocess.run(["git", "-C", str(destino), "checkout", "-q", commit], check=True)
        print(f"{clave}: {repo} @ {commit[:7]}")


def rcopstein_con_estados() -> pathlib.Path:
    """Copia de la máquina de rcopstein con <state> en lugar de <block>, que JFLAP 7.1 sí puede abrir.

    El archivo original declara sus estados como bloques con una máquina interna vacía, y JFLAP 7.1
    no admite bloques en una máquina de varias cintas. La copia solo cambia
    esa etiqueta: los estados, las transiciones y las posiciones son los mismos.
    """
    texto = ruta("rcopstein").read_text(encoding="utf-8")
    texto = texto.replace("<block ", "<state ").replace("</block>", "</state>")
    texto = re.sub(r"\s*<tag>[^<]*</tag>", "", texto)
    texto = re.sub(r"<(Machine\d+)>.*?</\1>", "", texto, flags=re.S)
    texto = re.sub(r"<Machine\d+/>", "", texto)
    destino = EXTERNOS / "rcopstein-con-estados.jff"
    destino.write_text(texto, encoding="utf-8", newline="\n")
    return destino


if __name__ == "__main__":
    descargar()
    print(rcopstein_con_estados().name)
