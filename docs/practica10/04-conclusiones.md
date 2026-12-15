# Práctica 10 · Conclusiones y referencias

[← Volver al índice](../../README.md)

## Retos

* **Demostrar la detención en lugar de observarla.** Lo más difícil del Ejercicio 1 no fue construir las
  máquinas, que venían de la Práctica 8, sino justificar que se detienen con *toda* entrada. Hubo que encontrar
  una cantidad que bajara en cada vuelta (los símbolos sin marcar) y acotar por separado la duración de cada
  vuelta. La cota que salió del argumento, 2(n + 1)², resultó holgada frente a lo medido, pero es la que se puede
  demostrar.
* **Construir una máquina que no se detiene a propósito.** La variante debía reconocer exactamente el mismo
  lenguaje. La solución fue agregar la transición nueva solo donde el decididor ya había decidido rechazar: así
  no puede cambiar ninguna aceptación. Después hubo que demostrar la no detención con un invariante, porque
  ninguna simulación la muestra.
* **Pasar de un acertijo a un lenguaje.** En el Ejercicio 2, lo que costó fue fijar qué es la instancia y cómo se
  codifica. Los hobbits y los ogros admiten dos lenguajes distintos (las soluciones y las instancias con
  solución), y la elección de la codificación (unario o binario) cambia la respuesta sobre la eficiencia en los
  jarrones.
* **Una corrida que no termina, en un simulador.** En JFLAP, *Multiple Run* sirve para las cadenas con las que
  la máquina se detiene; con las variantes hubo que usar *Step* y cortar la corrida a un número fijo de pasos.
  Para que el reporte se pueda revisar sin JFLAP, cada máquina se dejó también como tupla y tabla en Markdown y
  como archivo de texto, y se ejecutó con el simulador del repositorio.

## Aprendizajes

* **Reconocer no es decidir.** Dos máquinas pueden aceptar exactamente las mismas cadenas y diferir en lo que
  hacen con las demás. La decidibilidad es una propiedad del lenguaje (existe *algún* decididor), no de una
  máquina concreta.
* **Una simulación es evidencia, no demostración.** Sirve para encontrar errores y para confirmar casos, pero
  Σ* es infinito. La detención se demuestra con una medida; la no detención, con un invariante.
* **Decidible no es eficiente.** Los tres problemas del Ejercicio 2 son decidibles por la misma razón (un espacio
  de búsqueda finito), pero solo en dos el espacio es pequeño o hay un atajo. La mochila es decidible y, hasta
  donde se sabe, intratable.
* **El mismo problema admite varios modelos.** Los jarrones son una gráfica, un autómata finito y un ideal de ℤ.
  Cada modelo contesta una pregunta distinta: la gráfica da el camino más corto, el autómata describe todas las
  soluciones y el anillo da el criterio sin buscar.
* **El curso completo cabe en un compilador.** Las expresiones regulares, las gramáticas y la indecidibilidad no
  son temas separados: son las tres primeras fases de un compilador y el límite de la cuarta.

## Aplicaciones

* **Verificación de programas.** Los argumentos de terminación con una medida decreciente son los que usan los
  verificadores formales; el teorema de Rice explica por qué esos verificadores piden ayuda al programador o
  contestan «no sé».
* **Planificación e inteligencia artificial.** Los jarrones y los hobbits y los ogros son los ejemplos clásicos de
  búsqueda en un espacio de estados (Russell y Norvig, 2021, cap. 3); el mismo modelo sirve para rutas,
  planificación de tareas y verificación de protocolos.
* **Optimización.** La mochila modela la asignación de recursos con presupuesto (carga, inversión, selección de
  proyectos). Saber que es NP-completa orienta hacia la programación dinámica cuando los números son pequeños y
  hacia aproximaciones cuando no.
* **Herramientas de lenguajes.** Los analizadores léxicos y sintácticos, los validadores de formatos y los
  resaltadores de sintaxis son autómatas finitos y de pila generados a partir de expresiones y gramáticas.

## Referencias

Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2007). *Compilers: Principles, techniques, and tools* (2.ª
ed.). Pearson Addison-Wesley. ISBN 978-0-321-48681-3.

Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4.ª ed.). MIT
Press. ISBN 978-0-262-04630-5.

Garey, M. R., & Johnson, D. S. (1979). *Computers and intractability: A guide to the theory of NP-completeness*.
W. H. Freeman. ISBN 978-0-7167-1045-5.

Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3.ª ed.). Pearson Addison-Wesley. ISBN 978-0-321-45536-9.

Rice, H. G. (1953). Classes of recursively enumerable sets and their decision problems. *Transactions of the
American Mathematical Society, 74*(2), 358–366. https://doi.org/10.1090/S0002-9947-1953-0053041-6

Rodger, S. H. (s.f.). *JFLAP* (versión 7.1) [Software]. Duke University. https://www.jflap.org/

Russell, S., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4.ª ed.). Pearson. ISBN
978-0-13-461099-3.

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning. ISBN
978-1-133-18779-0. (El enunciado cita la edición con pie de imprenta 2012; es la misma tercera edición.)

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the
London Mathematical Society, s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230

La bibliografía de todas las prácticas está en [docs/bibliografia.md](../bibliografia.md).
