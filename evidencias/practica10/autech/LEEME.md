# Capturas de AUTECH (Práctica 10)

AUTECH es una aplicación para Android; las capturas se toman en el teléfono y se copian a esta carpeta con los nombres de la tabla (se aceptan `.png`, `.jpg`, `.jpeg` y `.webp`). Después se ejecuta `python herramientas/practica10_documentos.py` (con `PYTHONPATH=src`) para que los documentos las incluyan.

Simulador: *Herramientas > Máquina de Turing*. Blanco: `B`. Estado inicial: `q0`. Estado de aceptación: `qf`.

| Archivo | Máquina (definición en `turing/practica10/`) | Qué hacer en AUTECH | Pestaña |
|---|---|---|---|
| `anbncn-definicion.png` | `anbncn.txt` | Capturar la máquina | Definición |
| `anbncn-acepta-simulacion.png` | `anbncn.txt` | Simular `aabbcc` hasta que acepte | Simulación |
| `anbncn-acepta-grafo.png` | `anbncn.txt` | La misma corrida de `aabbcc` | Grafo |
| `anbncn-rechaza-simulacion.png` | `anbncn.txt` | Simular `aabbc` hasta que rechace | Simulación |
| `anbncn-rechaza-grafo.png` | `anbncn.txt` | La misma corrida de `aabbc` | Grafo |
| `anbncn-ciclo-simulacion.png` | `anbncn-reconocedor.txt` | Agregar la transición δ(q1, B) = (q1, B, R) y simular `a` | Simulación |
| `anbncn-ciclo.md` | `anbncn-reconocedor.txt` | Escribir en dos o tres renglones lo que muestra la aplicación con esa cadena (¿avanza sin fin?, ¿se corta con un límite de pasos?, ¿qué mensaje da?) | — |
| `parentesis-definicion.png` | `parentesis.txt` | Capturar la máquina | Definición |
| `parentesis-acepta-simulacion.png` | `parentesis.txt` | Simular `(())` hasta que acepte | Simulación |
| `parentesis-acepta-grafo.png` | `parentesis.txt` | La misma corrida de `(())` | Grafo |
| `parentesis-rechaza-simulacion.png` | `parentesis.txt` | Simular `(()` hasta que rechace | Simulación |
| `parentesis-rechaza-grafo.png` | `parentesis.txt` | La misma corrida de `(()` | Grafo |
| `parentesis-ciclo-simulacion.png` | `parentesis-reconocedor.txt` | Agregar la transición δ(q1, B) = (q1, B, L) y simular `)` | Simulación |
| `parentesis-ciclo.md` | `parentesis-reconocedor.txt` | Escribir en dos o tres renglones lo que muestra la aplicación con esa cadena (¿avanza sin fin?, ¿se corta con un límite de pasos?, ¿qué mensaje da?) | — |
| `identificador-afd.png` | AFD del Ejercicio 3 (tabla en `docs/practica10/03-compiladores.md`) | Construir el AFD de tres estados con el alfabeto `l`, `d`, `_` | Autómatas finitos |
| `identificador-simulacion.png` | El mismo AFD | Simular `ld_` (acepta) y `dl` (rechaza) | Autómatas finitos |
| `hobbits-afd.png` (opcional) | AFD del Ejercicio 2 (sección 2.3) | Construir el AFD de 16 estados | Autómatas finitos |

Las demás cadenas de las tablas del Ejercicio 1 se simulan igual; no hace falta capturarlas todas.
