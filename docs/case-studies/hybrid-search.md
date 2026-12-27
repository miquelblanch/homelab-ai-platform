---
title: ¿Ayuda de verdad la búsqueda híbrida?
description: Medí la misma búsqueda híbrida con manuales técnicos y con mis notas. En un sitio ganó por poco y en el otro empeoró los resultados.
hide:
  - navigation
---

# ¿Ayuda de verdad la búsqueda híbrida?

**Depende. Cuando uno de los dos buscadores es muy malo, arrastra al otro, y entonces es mejor quedarse solo con el bueno.** En mis notas, el bueno era la búsqueda semántica. En unos manuales técnicos, en cambio, la híbrida quedó primera, aunque por poco.

## La pregunta

Un asistente que responde con tus documentos primero tiene que encontrarlos. Hay dos formas habituales de buscar:

- **Por palabra clave:** encuentra los textos que contienen las mismas palabras que la pregunta.
- **Semántica:** encuentra los textos que hablan de lo mismo, aunque usen otras palabras.

La **híbrida** hace las dos búsquedas y junta las dos listas. Suena a que solo puede sumar. De hecho, en esta misma web expliqué [por qué mi sistema usa las dos](rag.md#por-que-las-dos), y también reconocí que nunca lo había medido.

Así que lo medí.

## La prueba

Pasé los mismos tres buscadores por dos colecciones de documentos muy distintas:

- **Manuales:** la documentación pública de Traefik, Immich y Home Assistant, con 100 preguntas.
- **Mis notas:** 566 notas personales, con 30 preguntas. Todo se ejecutó en mi Mac Mini, y aquí solo publico medias y recuentos.

Para cada pregunta estaba apuntado de antemano qué documento la responde. Antes de medir fijé también la regla: la híbrida tenía que superar al mejor de los otros dos por un margen concreto para darla por ganadora.

## El resultado

Cuántas veces salió el documento correcto **en primer lugar**:

<div class="rag-grid">
<div class="rag-panel">
<h4>Manuales: gana la híbrida, por poco</h4>
<div class="rag-rows">
<div class="rag-row"><span>Palabra clave</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:56%"></i></div><span class="rag-val">56</span></div></div>
<div class="rag-row"><span>Semántica</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:62%"></i></div><span class="rag-val">62</span></div></div>
<div class="rag-row"><span><b>Híbrida</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:72%"></i></div><span class="rag-val">72</span></div></div>
</div>
<p class="rag-note">De 100 preguntas.</p>
</div>
<div class="rag-panel">
<h4>Mis notas: gana la semántica</h4>
<div class="rag-rows">
<div class="rag-row"><span>Palabra clave</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:50%"></i></div><span class="rag-val">15</span></div></div>
<div class="rag-row"><span><b>Semántica</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:76.7%"></i></div><span class="rag-val">23</span></div></div>
<div class="rag-row"><span>Híbrida</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:60%"></i></div><span class="rag-val">18</span></div></div>
</div>
<p class="rag-note">De 30 preguntas. Es un indicio, no una prueba.</p>
</div>
</div>

Fallé las dos predicciones. En los manuales esperaba que ganara la palabra clave, y quedó última. En mis notas esperaba que ganara la híbrida, y empeoró lo que la semántica ya hacía bien sola.

## Por qué arrastra

La híbrida que probé junta las listas con un método muy común, *reciprocal rank fusion*. No mira lo seguro que está cada buscador, solo el puesto de cada documento, y **premia lo que aparece en las dos listas**.

Eso ayuda cuando las dos listas tienen algo de razón. Dos preguntas reales sobre el manual de Immich, con el puesto en que salió el documento correcto:

<div class="rag-grid">
<div class="rag-panel">
<p><b>¿Qué formato espera <code>IMMICH_TRUSTED_PROXIES</code>?</b></p>
<div class="rag-rows">
<div class="rag-row"><span>Palabra clave</span><span class="rag-val">11.º</span></div>
<div class="rag-row"><span>Semántica</span><span class="rag-val">14.º</span></div>
<div class="rag-row"><span><b>Híbrida</b></span><span class="rag-val"><span class="rag-tag rag-tag--ret">1.º</span></span></div>
</div>
</div>
<div class="rag-panel">
<p><b>¿Cómo oculto fotos privadas para que solo se abran con un código?</b></p>
<div class="rag-rows">
<div class="rag-row"><span>Palabra clave</span><span class="rag-val">no sale</span></div>
<div class="rag-row"><span><b>Semántica</b></span><span class="rag-val"><span class="rag-tag rag-tag--ret">1.º</span></span></div>
<div class="rag-row"><span>Híbrida</span><span class="rag-val">4.º</span></div>
</div>
</div>
</div>

En la primera, ninguno de los dos lo veía claro, pero ambos lo tenían en su lista. Al juntarlas, sube al primer puesto.

En la segunda, la semántica ya había acertado. La palabra clave no encontró el documento, y por eso lo adelantaron otros que sí estaban en las dos listas. Con este método, y con listas de 20, cualquier documento que esté en ambas supera al primero de una sola.

Hubo 14 preguntas en las que la semántica encontraba el documento y la palabra clave no lo tenía entre sus 20 primeros. **En las 14, la híbrida quedó peor que la semántica.** La diferencia entre las dos colecciones está en cuántas veces ocurre: 6 de 100 en los manuales y 8 de 30 en mis notas.

## También importa cómo se pregunta

En los manuales, casi toda la ventaja de la híbrida viene de las preguntas con un nombre exacto, como el de una variable de configuración: acierta 39 de 48, y la semántica 31. Con preguntas hechas en lenguaje corriente casi empatan, 33 contra 31 de 52.

En mis notas, el problema está en las preguntas en lenguaje corriente. De 15, la palabra clave solo pone la nota correcta en primer lugar en 2, y la híbrida baja de las 8 de la semántica a 4.

## Qué le diría a quien quiera activarla

No la actives por defecto. Antes:

1. **Reúne unas 30 preguntas reales** de tus usuarios y apunta qué documento responde cada una.
2. **Mide cada buscador por separado.** Fíjate en cuántas veces uno de los dos ni siquiera encuentra el documento.
3. **Si los dos funcionan razonablemente bien, prueba la híbrida** y compárala con el mejor de los dos.
4. **Si uno es muy malo, quédate con el bueno.** En mis notas fue la semántica; en tus documentos podría ser el otro.

Un ejemplo inventado: el asistente de formación de una empresa. Si los empleados preguntan «¿cuándo caduca el curso SEG-204?», la híbrida puede ayudar, porque hay un código exacto. Si casi todos preguntan «¿tengo que repetir la formación de seguridad?», puede estorbar.

## Hasta dónde llega esto

- **Medí si cada búsqueda encuentra el documento, no si la respuesta final mejora.** No comparé las respuestas del asistente con una búsqueda y con otra.
- **La victoria en los manuales no está demostrada.** Supera por muy poco el margen que fijé, y con 100 preguntas la diferencia todavía podría deberse al azar.
- **Que la semántica gane en mis notas es un indicio, no una prueba.** Son solo 30 preguntas, sobre una única colección. Contra la híbrida quedó mejor en 10 y peor en 3, y para descartar la suerte [harían falta 12 contra 3](../metodologia/optimizar-rag.md#paso-5-mejora-de-verdad-o-es-suerte). Dice que la híbrida no siempre ayuda, no que siempre estorbe en unas notas personales.
- **La prueba de mis notas perjudica a la palabra clave.** En la mitad de las preguntas se pidió evitar las palabras de la nota. Parte de la caída puede venir de ahí, y no he medido cuánta.
- **Las preguntas no salieron de usuarios.** Las de los manuales las escribió Claude. Las de mis notas las propuso un modelo local, que también señaló las notas correctas: yo revisé que las preguntas tuvieran sentido, pero no comprobé a fondo cada nota.
- **Es un solo método de fusión**, sin dar más peso a un buscador que a otro. Y es un buscador hecho para este experimento, no el que uso a diario en casa.

También probé a que un modelo de lenguaje reordenara los resultados, y [mejoró mucho](../learning-log/2026-11-27-reranker-llm.md). Lo medí con una versión anterior del buscador, así que esos números no se pueden comparar con los de esta página.

## Los números completos

??? note "MRR por tipo de pregunta"

    El MRR vale 1 si el documento correcto sale siempre el primero, 0,5 si sale siempre el segundo, y así sucesivamente. El margen que fijé era de 0,05.

    | Manuales (100) | Nombre exacto | Lenguaje corriente | Todas |
    | --- | ---: | ---: | ---: |
    | Palabra clave | 0,797 | 0,560 | 0,673 |
    | Semántica | 0,791 | 0,721 | 0,755 |
    | **Híbrida** | **0,885** | **0,736** | **0,808** |

    | Mis notas (30) | Nombre exacto | Lenguaje corriente | Todas |
    | --- | ---: | ---: | ---: |
    | Palabra clave | 0,900 | 0,197 | 0,548 |
    | **Semántica** | **1,000** | **0,700** | **0,850** |
    | Híbrida | 0,947 | 0,445 | 0,696 |

    Híbrida menos semántica: +0,053 en los manuales, con un intervalo del 95 % de −0,008 a 0,114, que incluye el cero. En mis notas, −0,154.

    Palabra clave: BM25. Semántica: embeddings `bge-m3` en local. Fusión: RRF con k = 60 sobre los 20 primeros documentos de cada lista. Medido el 27 de diciembre de 2026.

El código, las 100 preguntas de los manuales y el registro de cada experimento están en [`ai-engineering-lab`](https://github.com/miquelblanch/ai-engineering-lab/tree/main/projects/p1-rag-evals-lab). Las preguntas de mis notas no se publican. El mapa de todo el proyecto está en mis apuntes: [P1 en un vistazo](../apuntes/p1-en-un-vistazo.md).
