# Evidencias de JFLAP 7.1 (Práctica 10)

Las genera `herramientas/practica10_jflap.py` (con `PYTHONPATH=src` y `JFLAP_JAR` definida): abre cada archivo en la ventana de JFLAP, ejecuta las cadenas y guarda las capturas y lo que JFLAP respondió. Cada `paso-*.png` tiene al lado un `.tsv` con la configuración de cada paso (solo en las máquinas de Turing).

| Carpeta | Archivo de JFLAP | Contenido |
|---|---|---|
| `anbncn/` | `turing/practica10/anbncn.jff` | `diagrama.png`; `multiple.png` y `resultado.tsv` (Multiple Run con las 13 cadenas); `corridas.tsv` (resultado, pasos, estado y cinta finales de cada cadena); `paso-si` (`aabbcc`, aceptada) y `paso-no` (`aabbc`, rechazada) con Step |
| `anbncn-reconocedor/` | `turing/practica10/anbncn-reconocedor.jff` | `diagrama.png`; `paso-ciclo` (los primeros pasos con `a`, con Step); `corridas.tsv` (las corridas de `a`, `aa`, `aaa`, cortadas porque no terminan) |
| `parentesis/` | `turing/practica10/parentesis.jff` | `diagrama.png`; `multiple.png` y `resultado.tsv` (Multiple Run con las 13 cadenas); `corridas.tsv` (resultado, pasos, estado y cinta finales de cada cadena); `paso-si` (`(())`, aceptada) y `paso-no` (`(()`, rechazada) con Step |
| `parentesis-reconocedor/` | `turing/practica10/parentesis-reconocedor.jff` | `diagrama.png`; `paso-ciclo` (los primeros pasos con `)`, con Step); `corridas.tsv` (las corridas de `)`, `())`, `)(`, cortadas porque no terminan) |
| `identificador/` | `automatas/practica10/identificador.jff` | `paso-si` (`ld_`, aceptada) y `paso-no` (`dl`, rechazada) con Step with Closure; `resultado.tsv` (lo que responden JFLAP y el software con nueve cadenas) |
| `hobbits/` | `automatas/practica10/hobbits.jff` | `paso-si` (la solución de 11 viajes) con Step with Closure; `resultado.tsv` |
