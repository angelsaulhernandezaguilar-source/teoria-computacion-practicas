# Práctica 10 · Introducción. Problemas decidibles e indecidibles y máquinas de Turing

[← Volver al índice](../../README.md)

## Problemas, lenguajes y máquinas

Un **problema de decisión** es una pregunta con respuesta «sí» o «no» sobre cada elemento de un conjunto de
*instancias*: ¿esta cadena tiene la forma aⁿbⁿcⁿ?, ¿esta mochila admite una carga de valor al menos K?, ¿este
programa se detiene? Si cada instancia se codifica como una cadena sobre un alfabeto Σ, el problema se convierte
en un **lenguaje**: el conjunto L ⊆ Σ* de las cadenas cuya respuesta es «sí». Resolver el problema es decidir la
pertenencia a L.

La **máquina de Turing** es el modelo que precisa qué significa «resolver con un algoritmo» (Turing, 1937). La
tesis de Church-Turing sostiene que todo procedimiento efectivo se puede realizar con una máquina de Turing; por
eso los resultados sobre estas máquinas son resultados sobre lo que cualquier computadora puede hacer. Con una
entrada w, una máquina M tiene tres comportamientos posibles: **acepta**, **rechaza** o **no se detiene**. De ahí
salen dos nociones distintas:

| | Definición | Otros nombres |
|---|---|---|
| M **reconoce** L | M acepta exactamente las cadenas de L; con las demás puede rechazar o no detenerse | L es *reconocible*, *recursivamente enumerable* |
| M **decide** L | M reconoce L y además **se detiene con toda entrada** | L es *decidible*, *recursivo* |

Un problema es **decidible** si su lenguaje lo decide alguna máquina de Turing, es decir, si existe un algoritmo
que siempre termina con la respuesta correcta (Sipser, 2013, §3.1). Es **indecidible** si no existe ninguna.

## La jerarquía

```text
regulares ⊂ independientes del contexto ⊂ decidibles ⊂ reconocibles ⊂ todos los lenguajes
  (AFD)          (autómatas de pila)       (MT que siempre     (MT)
                                             se detiene)
```

Todas las inclusiones son propias. Los lenguajes de las prácticas anteriores están en los tres primeros niveles;
esta práctica se ocupa de la frontera entre el tercero y el cuarto.

* **Decidibles.** Los dos lenguajes del [Ejercicio 1](01-detencion.md) y los tres problemas del
  [Ejercicio 2](02-modelado.md). También es decidible la pertenencia a un lenguaje regular o independiente del
  contexto, y el lenguaje de los AFD que aceptan una cadena (ejercicio 461 de la Lista 8, resuelto en la
  Práctica 9).
* **Reconocibles pero no decidibles.** A_MT = {⟨M, w⟩ : M acepta w}. La máquina universal de la Práctica 9 lo
  reconoce: simula a M con w y acepta si M acepta. Pero si M no se detiene, la simulación tampoco.
* **Ni siquiera reconocibles.** El complemento de A_MT. Un lenguaje es decidible exactamente cuando él y su
  complemento son reconocibles (Sipser, 2013, teorema 4.22); como A_MT es reconocible y no decidible, su
  complemento no puede ser reconocible.

Que existan lenguajes no reconocibles se sigue de un conteo: hay tantas máquinas de Turing como cadenas (una
cantidad numerable), y hay tantos lenguajes como subconjuntos de Σ* (una cantidad no numerable). La mayoría de
los lenguajes no tiene máquina.

## Por qué A_MT no es decidible

Supóngase que H decide A_MT. Se construye D: con la entrada ⟨M⟩, ejecuta H con ⟨M, ⟨M⟩⟩ y hace lo contrario:
acepta si H rechaza y rechaza si H acepta. Entonces D acepta ⟨D⟩ si y solo si D no acepta ⟨D⟩: una
contradicción. Luego H no existe (Sipser, 2013, teorema 4.11; Hopcroft et al., 2007, §9.2). Es un argumento de
diagonalización, y de él se deriva que tampoco es decidible el **problema de la detención**: si se pudiera saber
de antemano si M se detiene con w, bastaría simularla solo cuando se detiene para decidir A_MT.

## La detención es la diferencia

La distancia entre reconocer y decidir es exactamente la **garantía de detención**. Por eso el Ejercicio 1 no se
conforma con simular: una simulación que termina demuestra algo sobre una entrada; una que no termina no
demuestra nada, porque no distingue «no se detiene» de «todavía no se detiene». Que una máquina decide un
lenguaje se demuestra con un argumento sobre todas las entradas, por ejemplo una medida que baja en cada vuelta.

Decidible tampoco quiere decir resuelto en la práctica. Dentro de los problemas decidibles, la teoría de la
complejidad separa los que tienen un algoritmo de tiempo polinomial (la clase P) de aquellos para los que solo se
conocen algoritmos exponenciales, como los NP-completos (Sipser, 2013, cap. 7). El Ejercicio 2 muestra los dos
casos.

## Contenido de la práctica

| Documento | Contenido |
|---|---|
| [Ejercicio 1](01-detencion.md) | Dos máquinas que deciden (aⁿbⁿcⁿ y paréntesis balanceados): tupla, tabla, simulaciones, argumento de detención, y una variante de cada una que reconoce el mismo lenguaje sin decidirlo |
| [Ejercicio 2](02-modelado.md) | La mochila, los jarrones y los hobbits y los ogros como lenguajes, modelados con máquinas de Turing, gráficas, autómatas finitos y el anillo ℤ; decidible frente a eficiente |
| [Ejercicio 3](03-compiladores.md) | Las fases de un compilador y el modelo teórico de cada una, con un AFD para identificadores, una gramática de expresiones y una propiedad indecidible |
| [Conclusiones](04-conclusiones.md) | Retos, aprendizajes, aplicaciones y referencias |

## Referencias

Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson Addison-Wesley.

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society, s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
