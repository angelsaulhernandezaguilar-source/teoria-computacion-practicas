"""Práctica 8, puntaje adicional: escribe docs/practica8/03-maquina-universal.md y turing/universal/.

Codifica las máquinas de una cinta del catálogo, ejecuta cada pareja ⟨M, w⟩ en la máquina universal U
(src/universal.py) y compara el recorrido con la simulación directa. Deja en turing/universal/:

* U.jff                la máquina universal, de cuatro cintas, en el formato de JFLAP;
* <máquina>.txt        el código ⟨M⟩ de cada máquina del catálogo.

    python herramientas/practica8_universal.py
"""

from practica8_catalogo import CASOS, DE_UNA_CINTA, GENERADOR, RAIZ
from turing import escribir_jff_multicinta
from universal import FASES_U, codificar, comparar, construir_universal, decodificar, reglas_universal

DESTINO = RAIZ / "docs" / "practica8" / "03-maquina-universal.md"
CARPETA = RAIZ / "turing" / "universal"
LIMITE_M, LIMITE_U = 400, 400_000


def tabla_md(filas, codigo=()):
    lineas = ["| " + " | ".join(filas[0]) + " |", "|" + "---|" * len(filas[0])]
    lineas += ["| " + " | ".join(f"`{c}`" if k in codigo and c not in ("—", "") else c.replace("|", "\\|")
                                 for k, c in enumerate(f)) + " |" for f in filas[1:]]
    return "\n".join(lineas)


def posiciones_de_u(u):
    """Los estados de U en una cuadrícula, una fila por fase (la letra con la que empieza el nombre)."""
    filas, pos = {}, {}
    for q in u.estados:
        fase = q[0] if q[0] in FASES_U else "·"
        filas.setdefault(fase, []).append(q)
    for f, estados in enumerate(filas.values()):
        for c, q in enumerate(estados):
            pos[q] = (90.0 + 150.0 * c, 80.0 + 110.0 * f)
    return pos


def ejemplo(caso, w):
    """La codificación completa de una máquina y el recorrido de una cadena en U."""
    m = caso.maquina()
    c = comparar(m, w, LIMITE_M, LIMITE_U)
    cod, u = c.codificacion, c.universal
    s = [f"### Ejemplo: la máquina {caso.nombre} con w = `{w}`", "",
         f"{caso.nombre} es la máquina del ejercicio {caso.ejercicio} ({caso.descripcion}).", "",
         "**Numeración de los estados y de los símbolos:**", "",
         tabla_md(cod.tabla_estados(), codigo=(2,)), "", tabla_md(cod.tabla_simbolos(), codigo=(2,)), "",
         "**Código de cada transición:**", "", tabla_md(cod.tabla_transiciones(), codigo=(2,)), "",
         f"**⟨M⟩** (los códigos anteriores separados por `11`; {len(cod.codigo)} bits):", "",
         "```", cod.codigo, "```", "",
         f"**⟨w⟩** = `{cod.codificar_cadena(w)}` (cada símbolo Xⱼ de `{w}` como 0ʲ, separados por 1), y "
         f"**⟨M, w⟩** = ⟨M⟩ `111` ⟨w⟩, de {len(cod.pareja(w))} bits.", "",
         f"**Ejecución.** U {u.resultado} después de {u.pasos_u} pasos propios, en los que simuló {u.pasos_m} "
         f"pasos de M. La simulación directa de M {c.directa.resultado} en {c.directa.pasos} pasos, con la cinta "
         f"`{c.directa.cinta}`. Cada renglón es el inicio de un ciclo de U: las cintas 2, 3 y 4 en ese momento y "
         f"la descripción instantánea de M que se lee en ellas.", ""]
    filas = [["Paso de M", "Pasos de U", "Cinta 2 (izquierda)", "Cinta 3 (estado)", "Cinta 4 (celda leída y derecha)",
              "Decodificado", "M directa", "¿Igual?"]]
    for k, e in enumerate(u.ciclos):
        filas.append([str(k), str(e.paso_u), e.cintas[1] or "—", e.cintas[2], e.cintas[3] or "—",
                      c.descripciones_universal[k], c.descripciones_directas[k],
                      "sí" if c.descripciones_universal[k] == c.descripciones_directas[k] else "no"])
    s += [tabla_md(filas, codigo=(2, 3, 4, 5, 6)), ""]
    return s


CABECERA = """# Práctica 8 · Puntaje adicional. Máquina de Turing universal

[← Volver al índice](../../README.md)

El software se amplió con una **máquina de Turing universal** U: una sola máquina, con una tabla de transiciones
fija, que recibe en su cinta la codificación ⟨M, w⟩ de otra máquina de Turing M y de una entrada w, y se comporta
como M con w. Acepta si M acepta, rechaza si M rechaza y no se detiene si M no se detiene.

| Parte | Archivo |
|---|---|
| Codificación, decodificación y la máquina U (sin interfaz) | [`src/universal.py`](../../src/universal.py) |
| Máquina multicinta que ejecuta a U | [`src/turing.py`](../../src/turing.py) (`MaquinaMulticinta`) |
| Sección «Máquina de Turing universal» de la pestaña 12 | [`src/app.py`](../../src/app.py) |
| U en formato de JFLAP y el código ⟨M⟩ de cada máquina de la Lista 7 | [`turing/universal/`](../../turing/universal/) |
| Pruebas | [`tests/test_practica8.py`](../../tests/test_practica8.py) (sección «Codificación y máquina universal») |
| Este documento | lo escribe `herramientas/practica8_universal.py` |

## Qué hace universal a U

U no está construida para ningún problema. Sus estados y sus transiciones son siempre los mismos; lo único que
cambia de una ejecución a otra es el contenido de su cinta de entrada. La máquina que se quiere ejecutar no está
«dentro» de U: es un **dato**, igual que w. Por eso no basta con que un programa sepa simular máquinas de Turing
(eso lo hace el simulador de la pestaña 12, que recibe la máquina como un objeto de Python): aquí la máquina
simulada llega como una cadena de ceros y unos y quien la interpreta es otra máquina de Turing.

## Codificación ⟨M, w⟩

Se usa la codificación binaria de Hopcroft, Motwani y Ullman (2007, §9.1.2):

1. **Estados**: q₁, q₂, …, qᵣ. q₁ es el estado inicial y q₂ el único estado de aceptación.
2. **Símbolos de cinta**: X₁, X₂, …, Xₛ. X₁ es 0, X₂ es 1 y X₃ es el blanco B; los demás símbolos reciben los
   números siguientes.
3. **Direcciones**: D₁ = L y D₂ = R.
4. **Una transición** δ(qᵢ, Xⱼ) = (qₖ, Xₗ, Dₘ) se escribe `0ⁱ 1 0ʲ 1 0ᵏ 1 0ˡ 1 0ᵐ`. Como i, j, k, l y m son al
   menos 1, dentro del código de una transición nunca hay dos unos seguidos.
5. **La máquina**: ⟨M⟩ = C₁ `11` C₂ `11` ⋯ `11` Cₙ, los códigos de sus transiciones separados por `11`.
6. **La pareja**: ⟨M, w⟩ = ⟨M⟩ `111` ⟨w⟩. El primer `111` de la cadena marca dónde termina la máquina.

Dos ajustes respecto del libro, necesarios porque las máquinas de la Lista 7 no son todas binarias:

* **La entrada.** HMU escribe w tal cual porque supone Σ = {0, 1}. Aquí Σ puede tener otros símbolos (`a`, `(`,
  `+`, …), así que w se codifica con los mismos números: ⟨w⟩ = `0^{j₁} 1 0^{j₂} 1 ⋯ 1 0^{jₙ}`, donde el símbolo
  k-ésimo de w es X_{jₖ}. La cadena vacía se codifica como la cadena vacía.
* **Varios estados de aceptación.** Todos reciben el número 2. La máquina se detiene en cuanto entra en
  cualquiera de ellos, así que fundirlos no cambia el lenguaje ni la cinta final. Si el estado inicial es de
  aceptación la codificación no se puede aplicar (q₁ y q₂ deben ser distintos) y el software lo indica.

Si en Γ no están 0 o 1, los números 1 y 2 se dan a los primeros símbolos que no sean el blanco; B siempre es X₃.
Los nombres originales de los estados y de los símbolos no forman parte del código: `decodificar` devuelve una
máquina equivalente con estados q1, q2, … y símbolos 0, 1, B, a, b, …

"""

DISENO = """## Diseño de U

U sigue la construcción de HMU §9.2.3: una máquina multicinta que guarda en cintas separadas la descripción de
M, la cinta de M y el estado de M. Es una `MaquinaMulticinta` de **cuatro cintas** con alfabeto {{0, 1, B}},
{estados} estados y {transiciones} transiciones (la tabla completa: toda combinación de símbolos leídos tiene
su renglón).

| Cinta | Contenido |
|---|---|
| 1 | ⟨M, w⟩. Solo se lee |
| 2 | Las celdas de M que están **a la izquierda** de su cabeza, cada una como 0ʲ1, en orden |
| 3 | El estado de M, como 0ⁱ |
| 4 | La celda que M **está leyendo** y las que están a su derecha, cada una como 0ʲ1, en orden inverso: la celda leída es el último bloque |

Las cintas 2 y 4 funcionan como dos pilas cuyos topes son las celdas vecinas a la cabeza de M. Es la diferencia
con el libro, que guarda toda la cinta de M en una sola cinta y usa la cuarta como auxiliar para recorrer el
contenido cuando el código de una celda cambia de longitud. Con dos pilas, cambiar un símbolo o mover la cabeza
de M es quitar el último bloque de una cinta y agregar un bloque al final de otra, y nunca hay que desplazar el
resto. Una pila vacía representa blancos: si M visita una celda nueva, U crea el bloque `0001` (X₃ = B). Así la
cinta simulada crece hacia ambos lados.

**Preparación.** U va al final de la cinta 1 y copia ⟨w⟩ a la cinta 4 de derecha a izquierda, hasta encontrar el
`111`; el primer símbolo de w queda al final de la cinta 4. Después regresa al inicio de ⟨M⟩ y escribe `0` (q₁)
en la cinta 3.

**Un ciclo de U simula un paso de M:**

1. **¿M ya aceptó?** Si la cinta 3 contiene exactamente `00` (q₂), U pasa a su estado `acepta` y se detiene.
2. **Celda leída.** Si la cinta 4 está vacía, la cabeza de M está sobre un blanco nuevo: se escribe `0001`.
3. **Buscar la transición.** Para cada código de la cinta 1, U compara 0ⁱ con la cinta 3 y 0ʲ con el último
   bloque de la cinta 4. Si alguna de las dos comparaciones falla, devuelve las cabezas 3 y 4 a su lugar y avanza
   en la cinta 1 hasta pasar el siguiente `11`.
4. **Sin transición.** Si en lugar de otro código encuentra `111`, M no tiene movimiento: M se detiene sin
   aceptar y U pasa a su estado `rechaza`, del que no sale ninguna transición.
5. **Aplicar la transición.** U borra el bloque de la celda leída; borra la cinta 3 y copia en ella 0ᵏ; agrega
   0ˡ1 al final de la cinta 4 (la celda con el símbolo nuevo) y lee 0ᵐ:
   * si es `00` (R), ese bloque pasa de la cinta 4 a la cinta 2: la celda escrita queda a la izquierda y la
     celda leída es la siguiente de la cinta 4;
   * si es `0` (L), el último bloque de la cinta 2 pasa a la cinta 4: la celda de la izquierda es ahora la
     leída (si la cinta 2 está vacía, se agrega `0001`).
6. **Otro ciclo.** La cabeza 1 regresa al inicio de ⟨M⟩.

Si M no se detiene, U repite ciclos para siempre. Cada paso de M cuesta a U un recorrido de ⟨M⟩, es decir, un
número de pasos proporcional a la longitud del código.

### Estados de U

El nombre de cada estado empieza con la letra de su fase:

{fases}

### Reglas de U

Cada regla resume varias transiciones: una cinta que no se menciona se lee con cualquier símbolo, no se
modifica y su cabeza no se mueve (S). `construir_universal` las desarrolla en la tabla completa, que es la que
se ejecuta y la que contiene [`turing/universal/U.jff`](../../turing/universal/U.jff).

<details><summary>Las {reglas} reglas</summary>

{tabla}

</details>

"""

CIERRE = """## Uso en el software

En la pestaña **12. Máquina de Turing**, sección *Máquina de Turing universal*:

1. Defina o cargue la máquina M (arriba, en la misma pestaña).
2. Escriba la cadena w y, si hace falta, cambie el *Límite de pasos de U*.
3. Pulse *Codificar y ejecutar en U*. Se muestran la numeración de estados y símbolos, el código de cada
   transición, ⟨M⟩, ⟨w⟩, el resultado de U con el número de pasos propios y de pasos de M simulados, las cintas
   2, 3 y 4 de U al terminar, y una tabla que empareja cada descripción instantánea de la simulación directa con
   la que se reconstruye de las cintas de U.
4. *Guardar ⟨M, w⟩ (.txt)* exporta la cadena binaria.

![Codificación de la máquina 404](../../evidencias/practica8/app/404-universal-codificacion.png)

![U y la simulación directa, paso a paso](../../evidencias/practica8/app/404-universal-comparacion.png)

Una cadena que M rechaza: U llega a `111` sin encontrar transición y rechaza también.

![U rechaza cuando M rechaza](../../evidencias/practica8/app/406-universal-rechaza.png)

Desde Python:

```python
from turing import cargar
from universal import codificar, comparar, decodificar, ejecutar_universal

m = cargar("turing/practica8/L7-406.jff")        # paréntesis balanceados
cod = codificar(m)
pareja = cod.pareja("(())")                      # ⟨M, w⟩: una cadena de ceros y unos
r = ejecutar_universal(pareja)                   # U no recibe nada más que esa cadena
print(r.resultado, r.pasos_m, r.pasos_u)         # acepta 18 3968
print(r.final.descripcion(cod))                  # la última descripción instantánea de M
print(decodificar(cod.codigo).resumen())         # la máquina que describe ⟨M⟩
print(comparar(m, "(()").coinciden)              # True: U y M rechazan con el mismo recorrido
```

## Limitaciones

* U simula máquinas de **una cinta, deterministas y con movimientos L y R**, que es lo que la codificación de
  HMU describe. Una máquina multicinta o con movimiento S se convierte antes a una de una cinta.
* El límite de pasos se aplica a U, no a M: como cada paso de M cuesta muchos pasos de U, una ejecución larga
  de M puede quedar **inconclusa** con el límite predeterminado (2 000 000). Es el mismo tercer resultado del
  simulador directo, y por la misma razón: no se puede saber de antemano si M se detendrá.
* U no comprueba que su entrada sea una codificación bien formada (esa comprobación la hace `separar_pareja`
  antes de ejecutarla).

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson/Addison-Wesley. (§9.1.2, Codes for Turing machines; §9.2.3, The universal
language.)

Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning. (§4.2.)

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
"""


def main():
    u = construir_universal()
    CARPETA.mkdir(parents=True, exist_ok=True)
    (CARPETA / "U.jff").write_text(escribir_jff_multicinta(u, posiciones_de_u(u)), encoding="utf-8", newline="\n")
    filas = [["Máquina", "Estados", "Símbolos", "Transiciones", "Bits de ⟨M⟩", "Cadenas", "Pasos de M (total)",
              "Pasos de U (total)", "U = simulación directa"]]
    for caso in DE_UNA_CINTA:
        m = caso.maquina()
        cod = codificar(m)
        assert codificar(decodificar(cod.codigo)).codigo == cod.codigo
        (CARPETA / f"{caso.nombre}.txt").write_text(cod.codigo + "\n", encoding="utf-8", newline="\n")
        generador = caso.tipo == GENERADOR
        cadenas = [""] if generador else caso.cadenas
        comparaciones = [comparar(m, w, 60 if generador else LIMITE_M, 40_000 if generador else LIMITE_U)
                         for w in cadenas]
        filas.append([f"[{caso.nombre}](01-maquinas-de-turing-jflap.md#{caso.nombre.lower()}--ejercicio-"
                      f"{caso.ejercicio})", str(len(m.estados)), str(len(m.alfabeto_cinta)),
                      str(len(m.transiciones)), str(len(cod.codigo)),
                      str(len(cadenas)) + (" (no se detiene)" if generador else ""),
                      str(sum(c.universal.pasos_m for c in comparaciones)),
                      str(sum(c.universal.pasos_u for c in comparaciones)),
                      "sí" if all(c.coinciden for c in comparaciones) else "NO"])
        print(filas[-1][0][:8], filas[-1][4:])
    fases = "\n".join(f"* `{letra}…`: {texto}." for letra, texto in FASES_U.items())
    fases += "\n* `acepta` y `rechaza`: los dos estados en los que U se detiene; solo `acepta` es de aceptación."
    texto = CABECERA
    texto += "\n".join(ejemplo(CASOS["L7-404"], "0110"))
    texto += DISENO.format(estados=len(u.estados), transiciones=len(u.transiciones), fases=fases,
                           reglas=len(reglas_universal()) - 1, tabla=tabla_md(reglas_universal()))
    texto += "## Demostración con las máquinas de la Lista 7\n\n"
    texto += ("Cada máquina de una cinta del Ejercicio 1 se codificó y se ejecutó en U con las mismas cadenas que "
              "se probaron en JFLAP. «U = simulación directa» significa que, para todas las cadenas, U da el mismo "
              "resultado (acepta, rechaza o inconcluso) y que las descripciones instantáneas reconstruidas de sus "
              "cintas son, una por una, las de la simulación directa. Las máquinas 402 y 403 no se detienen: U "
              "tampoco, y se comparan los pasos que alcanza a simular con el límite dado.\n\n")
    texto += tabla_md(filas) + "\n\n"
    texto += ("Los códigos ⟨M⟩ están en [`turing/universal/`](../../turing/universal/), un archivo por máquina. "
              "`tests/test_practica8.py` repite esta comparación en cada ejecución de las pruebas.\n\n")
    texto += "\n".join(ejemplo(CASOS["L7-406"], "(()"))
    texto += CIERRE
    DESTINO.write_text(texto, encoding="utf-8", newline="\n")
    print("escrito", DESTINO.relative_to(RAIZ))


if __name__ == "__main__":
    main()
