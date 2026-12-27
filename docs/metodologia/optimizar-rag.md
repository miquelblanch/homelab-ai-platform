---
title: Cómo afinar un RAG, paso a paso
description: Un proceso repetible para ajustar un RAG a unos documentos concretos, con la regla de cada decisión y lo que está medido y lo que no.
hide:
  - navigation
---

# Cómo afinar un RAG, paso a paso

Un RAG es un asistente que busca en tus documentos antes de responder. No hay una configuración buena para todos: en mis pruebas, la búsqueda que ganó en unos manuales perdió en mis notas. Lo que sí se puede repetir es **la forma de encontrarla**.

**La idea en una frase:** prepara un examen, mira dónde se pierde el dato, cambia una sola cosa y quédatela solo si supera una regla escrita antes.

Este método sale de un único proyecto, [mi laboratorio P1](../apuntes/p1-en-un-vistazo.md), completado con lo que recomiendan otros. Cada parte lleva su etiqueta:

<div class="rag-legend">
<span><span class="rag-tag rag-tag--yes">Medido en P1</span> lo probé y tengo los números</span>
<span><span class="rag-tag rag-tag--mid">Sin probar</span> lo recomiendan otras fuentes o es criterio mío, pero no lo he medido</span>
</div>

## El proceso en un vistazo

<div class="rag-scroll">
<svg class="rag-svg" viewBox="0 0 920 372" role="img" aria-label="Seis pasos. Uno, decide qué es bien. Dos, limpia los documentos. Tres, prepara el examen. Cuatro, mide una versión sencilla. Cinco, un bucle: mira dónde se pierde el dato, cambia una sola pieza, y mide y decide. Seis, confirma con preguntas reservadas y vigila.">
<defs><marker id="met-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>
<rect class="stage" x="14" y="14" width="200" height="82" rx="10"/><text class="b" x="114" y="48" text-anchor="middle">1. Decide qué es «bien»</text><text class="t-muted" x="114" y="72" text-anchor="middle" style="font-size:12px">acierto, espera y coste</text>
<rect class="stage" x="245" y="14" width="200" height="82" rx="10"/><text class="b" x="345" y="48" text-anchor="middle">2. Limpia los documentos</text><text class="t-muted" x="345" y="72" text-anchor="middle" style="font-size:12px">copias, formatos, idiomas</text>
<rect class="stage" x="476" y="14" width="200" height="82" rx="10"/><text class="b" x="576" y="48" text-anchor="middle">3. Prepara el examen</text><text class="t-muted" x="576" y="72" text-anchor="middle" style="font-size:12px">preguntas y juez</text>
<rect class="stage" x="707" y="14" width="200" height="82" rx="10"/><text class="b" x="807" y="48" text-anchor="middle">4. Mide lo más sencillo</text><text class="t-muted" x="807" y="72" text-anchor="middle" style="font-size:12px">tu punto de partida</text>
<path class="arrow" d="M214 55 H241" marker-end="url(#met-ar)"/><path class="arrow" d="M445 55 H472" marker-end="url(#met-ar)"/><path class="arrow" d="M676 55 H703" marker-end="url(#met-ar)"/>
<path class="arrow" d="M807 96 V116 H124"/>
<rect class="grp-ret" x="14" y="134" width="662" height="224" rx="10"/>
<path class="arrow" d="M124 116 V174" marker-end="url(#met-ar)"/>
<text class="t-ret b" x="144" y="160">5. Mejora, dando vueltas</text>
<rect class="stage-ret" x="30" y="178" width="188" height="92" rx="10"/><text class="b" x="124" y="214" text-anchor="middle">Mira dónde</text><text class="b" x="124" y="234" text-anchor="middle">se pierde el dato</text>
<rect class="stage-ret" x="251" y="178" width="188" height="92" rx="10"/><text class="b" x="345" y="214" text-anchor="middle">Cambia</text><text class="b" x="345" y="234" text-anchor="middle">una sola pieza</text>
<rect class="stage-ret" x="472" y="178" width="188" height="92" rx="10"/><text class="b" x="566" y="214" text-anchor="middle">Mide y decide</text><text class="t-muted" x="566" y="236" text-anchor="middle" style="font-size:12px">con la regla ya escrita</text>
<path class="arrow" d="M218 224 H247" marker-end="url(#met-ar)"/><path class="arrow" d="M439 224 H468" marker-end="url(#met-ar)"/>
<path class="link-ret" d="M566 270 V314 H124 V274" marker-end="url(#met-ar)"/><text class="t-muted" x="345" y="338" text-anchor="middle" style="font-size:12px">otra vuelta, mientras no llegues a lo que decidiste en el paso 1</text>
<rect class="stage-gen" x="707" y="178" width="200" height="92" rx="10"/><text class="t-gen b" x="807" y="214" text-anchor="middle">6. Confirma y vigila</text><text class="t-muted" x="807" y="238" text-anchor="middle" style="font-size:12px">con preguntas reservadas</text>
<path class="arrow" d="M660 224 H703" marker-end="url(#met-ar)"/>
</svg>
</div>

## Pasos 1 a 4: antes de tocar nada

<div class="rag-cards">
<div class="rag-card">
<h4>1. Decide qué es «bien»</h4>
<div class="rag-tags"><span class="rag-tag rag-tag--mid">Sin probar</span></div>
<p class="rag-work">Escribe cuántas respuestas deben ser correctas, cuánto puede esperar la gente, cuánto puede costar y qué documentos no pueden salir de tu red.</p>
<p class="rag-work"><b>Regla:</b> si todo cabe en unas 500 páginas, prueba antes a dárselo entero al modelo. Quizá no necesites un RAG <a href="#fuentes">[1]</a>.</p>
</div>
<div class="rag-card">
<h4>2. Limpia los documentos</h4>
<div class="rag-tags"><span class="rag-tag rag-tag--yes">Medido en P1, en parte</span></div>
<p class="rag-work">Quita copias y versiones viejas. Mira qué formatos, idiomas y códigos hay. Después, <b>lee 20 fragmentos ya cortados</b>.</p>
<p class="rag-work"><b>Por qué:</b> mi programa cortaba mal en 105 de 364 documentos y partía las palabras con acento. Ningún aviso lo decía.</p>
</div>
<div class="rag-card">
<h4>3. Prepara el examen</h4>
<div class="rag-tags"><span class="rag-tag rag-tag--yes">Medido en P1, en parte</span></div>
<p class="rag-work">Preguntas reales, cada una con su documento, la frase que contiene el dato y la respuesta correcta. Y un juez que ponga nota.</p>
<p class="rag-work"><b>Regla:</b> 30 preguntas para empezar y ver los fallos grandes; 100 o más para elegir entre opciones parecidas. A mí, 100 no me bastaron para demostrar una diferencia pequeña.</p>
</div>
<div class="rag-card">
<h4>4. Mide lo más sencillo</h4>
<div class="rag-tags"><span class="rag-tag rag-tag--mid">Sin probar</span></div>
<p class="rag-work">Corta por títulos, con 300 palabras como máximo. Usa solo la búsqueda semántica y pasa 3 fragmentos de cada uno de los 5 primeros documentos.</p>
<p class="rag-work"><b>Regla:</b> es un punto de partida, no una recomendación. Cada pieza que añadas tiene que ganarse el sitio.</p>
</div>
</div>

### Un examen que no te engañe

- **Mezcla formas de preguntar:** con nombres exactos («¿qué hace <code>forwardAuth</code>?») y en lenguaje corriente. Mira los resultados por separado, porque la media esconde cuál falla. <span class="rag-tag rag-tag--yes">Medido en P1</span>
- **Incluye preguntas sin respuesta en tus documentos.** Ahí lo correcto es «no lo sé», y es algo que a los modelos les cuesta [[2]](#fuentes). Las mías tenían todas respuesta. <span class="rag-tag rag-tag--mid">Sin probar</span>
- **Reserva una parte y no la mires hasta el final**, por ejemplo 40 de cada 100. Si eliges siempre con las mismas preguntas, acabas ajustando el RAG a ese examen [[3]](#fuentes). En P1 reservé 80, pero las usé varias veces. <span class="rag-tag rag-tag--mid">Sin probar del todo</span>
- **Examina también al juez.** Dale respuestas buenas y otras con errores puestos por ti. Así descubrí que, con el aprobado en 0,8, el primer juez que probé dejaba pasar 8 de 40 errores; con 0,9, ninguno. <span class="rag-tag rag-tag--yes">Medido en P1</span>
- **Si las preguntas las escribe un modelo, revísalas.** De 10 generadas, aproveché 4 en una prueba y 3 en otra. <span class="rag-tag rag-tag--yes">Medido en P1</span>

## Paso 5: mira dónde se pierde el dato

No empieces por la pieza que está de moda. Coge las preguntas falladas y hazte estas preguntas, **en este orden**. El primer «no» te dice qué tocar.

<div class="rag-diag">
<div class="rag-drow rag-drow--head"><span>Pregúntate</span><span>Si la respuesta es no</span><span>Qué tocar</span></div>
<div class="rag-drow"><span><b>1. ¿El dato está en tus documentos?</b></span><span>No hay nada que afinar.</span><span class="ret">Añade el documento, o acepta un «no lo sé»</span></div>
<div class="rag-drow"><span><b>2. ¿El buscador trae el documento correcto?</b></span><span>Falla la búsqueda.</span><span class="ret">Tipo de búsqueda, modelo de embeddings, reordenar</span></div>
<div class="rag-drow"><span><b>3. ¿Le llega al modelo el fragmento con el dato?</b></span><span>Falla la elección de fragmentos.</span><span class="ret">Cuántos fragmentos pasas, cómo cortas</span></div>
<div class="rag-drow"><span><b>4. ¿La respuesta es correcta?</b></span><span>El modelo tenía el dato y no lo usó bien.</span><span class="gen">Instrucciones, modelo o menos texto</span></div>
<div class="rag-drow"><span><b>5. ¿Estás de acuerdo con la nota?</b></span><span>Falla el juez, no el RAG.</span><span>Corrige el juez y vuelve a examinarlo</span></div>
</div>

**Un caso real.** En P1 había 12 preguntas a las que el dato no les llegaba, cortara como cortara. En 7, el documento correcto estaba, pero pasaban otros fragmentos suyos. En 4, ni siquiera estaba el documento. En la última, los datos guardados no lo aclaran. Un buscador mejor solo podía ayudar claramente en 4: el problema principal era otro. <span class="rag-tag rag-tag--yes">Medido en P1</span>

## Paso 5: cambia una sola pieza

Si cambias dos cosas a la vez, no sabrás cuál ayudó [[4]](#fuentes). Las piezas van en el orden en que el dato las recorre: **si cambias una, vuelve a medir las que tiene debajo.**

<div class="rag-scroll">
<table class="rag-matrix">
<thead><tr><th>Pieza</th><th>Qué comparar</th><th>Quédatela si…</th><th>Qué vi en P1</th></tr></thead>
<tbody>
<tr class="grp grp-ret"><td colspan="4">Buscar: gratis o casi, sin generar respuestas</td></tr>
<tr><td><b>Corte</b></td><td>Dos o tres tamaños, por ejemplo 150, 300 y 600 palabras, pasando el mismo total de texto</td><td>el dato llega al modelo en más preguntas</td><td><span class="rag-tag rag-tag--mid">Tamaños, sin probar</span><br>Otros sí vieron diferencias <a href="#fuentes">[5]</a>. Yo solo corregí los cortes mal hechos: 67 de 80 antes y después.</td></tr>
<tr><td><b>Embeddings</b></td><td>El tuyo y una alternativa que puedas ejecutar</td><td>gana con <i>tus</i> documentos, no en una tabla pública</td><td><span class="rag-tag rag-tag--yes">Medido</span><br>Empate. La tabla pública daba 10 puntos de ventaja a uno de los dos. *</td></tr>
<tr><td><b>Tipo de búsqueda</b></td><td>Palabra clave, semántica e híbrida</td><td>supera a la <b>mejor</b> de las otras dos, no a la media</td><td><span class="rag-tag rag-tag--yes">Medido</span><br>Documento correcto el primero. Manuales: híbrida 72, semántica 62, palabra clave 56, de 100. Mis notas: semántica 23, híbrida 18, palabra clave 15, de 30.</td></tr>
<tr><td><b>Reordenar</b></td><td>Con y sin un segundo modelo que ordene los resultados</td><td>mejora y la espera cabe en lo que fijaste</td><td><span class="rag-tag rag-tag--yes">Medido</span><br>El correcto sale primero en 88 de 100, en vez de 74. A cambio, las más lentas tardan casi 4 segundos más. *</td></tr>
<tr><td><b>Cuántos fragmentos</b></td><td>1, 3 y 5 por documento</td><td>llega el dato <b>y además</b> aprueban más respuestas</td><td><span class="rag-tag rag-tag--yes">Medido</span><br>El dato llega en 42, 67 y 73 de 80. Pero con 5 aprueban 67 respuestas y con 3, 65, y cada una cuesta la mitad más. Me quedé en 3. *</td></tr>
<tr class="grp grp-gen"><td colspan="4">Responder: cuesta dinero o tiempo, así que va después</td></tr>
<tr><td><b>Instrucciones y modelo</b></td><td>Dos versiones, con los mismos fragmentos</td><td>aprueban más respuestas, sin inventar ni callarse de más</td><td><span class="rag-tag rag-tag--mid">Sin probar</span><br>Tampoco comparé respuestas entre tipos de búsqueda, solo si encontraban el documento.</td></tr>
</tbody>
</table>
</div>

<p class="rag-note">* Medido antes de corregir los cortes: no se compara con las demás cifras.</p>

**Dos filtros, primero el gratis.** Comprueba si el dato llega más veces al modelo. Solo si pasa, paga por generar y corregir respuestas. Hacen falta los dos: con 5 fragmentos el dato llegaba en 6 preguntas más, pero solo aprobaron 2 respuestas más. <span class="rag-tag rag-tag--yes">Medido en P1</span>

## Paso 5: ¿mejora de verdad o es suerte?

**Escribe la regla antes de medir**, con dos números: cuánto tiene que mejorar y cuánto estás dispuesto a pagar o a esperar. Si estás corrigiendo un error claro, basta con que no empeore.

Para no confundir suerte con mejora, mira solo **las preguntas que cambian**: cuántas van mejor y cuántas peor. Esta tabla dice cuántas mejoras hacen falta:

<div class="rag-scroll">
<table class="rag-matrix" style="min-width:0">
<thead><tr><th>Empeoran</th><th>0</th><th>1</th><th>2</th><th>3</th><th>5</th><th>10</th><th>14</th></tr></thead>
<tbody><tr><td><b>Deben mejorar</b></td><td>6</td><td>8</td><td>10</td><td>12</td><td>15</td><td>23</td><td style="min-width:0">28</td></tr></tbody>
</table>
</div>

<p class="rag-note">Es la prueba de signos, con un 95 % de confianza. Solo cuenta cuántas cambian, no cuánto. En P1 no decidí con ella: la he aplicado después, porque es la forma más sencilla de comprobarlo.</p>

Aplicada a mis propios resultados, es exigente:

<div class="rag-diag">
<div class="rag-drow"><span><b>De 1 a 3 fragmentos</b></span><span>11 respuestas más aprueban y ninguna deja de aprobar.</span><span class="ret">Mejora clara</span></div>
<div class="rag-drow"><span><b>Híbrida contra semántica, en los manuales</b></span><span>24 mejor, 14 peor. Harían falta 28.</span><span class="gen">No demostrado</span></div>
<div class="rag-drow"><span><b>Semántica contra híbrida, en mis notas</b></span><span>10 mejor, 3 peor. Harían falta 12.</span><span class="gen">Apunta, pero no lo demuestra</span></div>
<div class="rag-drow"><span><b>De 3 a 5 fragmentos</b></span><span>3 respuestas mejor, 1 peor.</span><span class="gen">Puede ser suerte</span></div>
</div>

**Si no está claro, quédate con lo más sencillo y barato**, o reúne más preguntas.

**Cuándo parar:** cuando llegues a lo que decidiste en el paso 1, o cuando ningún cambio que ataque el fallo principal supere la regla.

## Paso 6: confirma y vigila

<div class="rag-tags"><span class="rag-tag rag-tag--mid">Sin probar</span></div>

1. **Pasa una sola vez las preguntas reservadas.** Es normal que la nota baje un poco. Si se desploma, habías ajustado el RAG al examen.
2. **Apunta la configuración y los resultados juntos**, para poder volver atrás.
3. **Con gente usándolo, lee sus preguntas falladas** y añádelas al examen.
4. **Repite el examen** cuando cambien los documentos, el modelo o la forma de preguntar.

## Un ejemplo de principio a fin

Inventado, para ver el método en marcha: el asistente de formación de una empresa.

<div class="rag-diag">
<div class="rag-drow"><span><b>1. Decide</b></span><span>85 % de respuestas correctas y menos de 5 segundos de espera.</span><span>La regla: que la tabla de arriba diga que no es suerte</span></div>
<div class="rag-drow"><span><b>2. Limpia</b></span><span>De 400 documentos, 30 son versiones antiguas.</span><span>Fuera</span></div>
<div class="rag-drow"><span><b>3. Examina</b></span><span>100 preguntas reales de empleados.</span><span>60 para ajustar y 40 reservadas</span></div>
<div class="rag-drow"><span><b>4. Mide lo sencillo</b></span><span>Aprueban 36 de 60.</span><span>De los 24 fallos, en 12 no llega el fragmento, en 8 no sale el documento y en 4 la respuesta es mala</span></div>
<div class="rag-drow"><span><b>5. Primera vuelta:</b> pasar 5 fragmentos en vez de 3</span><span>11 mejoran y 1 empeora: 46 de 60.</span><span class="ret">Se queda</span></div>
<div class="rag-drow"><span><b>5. Segunda vuelta:</b> ahora falla más encontrar el documento, sobre todo con códigos como «SEG-204». Búsqueda híbrida</span><span>7 mejoran y ninguna empeora: 53 de 60, un 88 %.</span><span class="ret">Se queda, y ya se llega al 85 %</span></div>
<div class="rag-drow"><span><b>6. Confirma</b></span><span>Con las 40 reservadas aprueban 34, un 85 %.</span><span class="ret">Listo para probarlo con usuarios</span></div>
</div>

Aquí pasar 5 fragmentos compensa, y en P1 no compensó. Ese es el motivo de medir en vez de copiar la configuración de otro.

## Hasta dónde me fío de este método

- **Sale de un solo proyecto**, con un único buscador, unos manuales técnicos y mis notas.
- **No lo he seguido entero de principio a fin.** Es el orden en que lo haría ahora, no el que seguí.
- **Las preguntas de P1 no eran de usuarios reales**, así que esa parte del examen es la menos probada.
- **Hay opciones que no aparecen porque no las he tocado:** dar más peso a un buscador que a otro al mezclarlos, que en un estudio superó al método que yo usé [[6]](#fuentes), añadir contexto a cada fragmento [[1]](#fuentes) o reescribir la pregunta antes de buscar.

## Fuentes

El orden general coincide con la guía de Microsoft, que también evalúa cada fase por separado y recomienda preparar preguntas que los documentos no responden [[7]](#fuentes).

1. Anthropic, [*Contextual Retrieval*](https://www.anthropic.com/engineering/contextual-retrieval): cuándo basta con darle todo al modelo, y por qué hay que probar el número de fragmentos.
2. Chen y otros, [*Benchmarking LLMs in Retrieval-Augmented Generation*](https://arxiv.org/abs/2309.01431): a los modelos les cuesta rechazar lo que no pueden responder.
3. Google Research, [*The reusable holdout*](https://research.google/blog/the-reusable-holdout-preserving-validity-in-adaptive-data-analysis/): qué pasa al reutilizar las preguntas reservadas.
4. Google Cloud, [*Optimizing RAG retrieval*](https://cloud.google.com/blog/products/ai-machine-learning/optimizing-rag-retrieval): un solo cambio entre prueba y prueba.
5. Chroma, [*Evaluating Chunking Strategies for Retrieval*](https://www.trychroma.com/research/evaluating-chunking): con los mismos textos, fragmentos de 400 tokens sin repetir encontraron más que los de 800 con 400 repetidos.
6. Bruch y otros, [*An Analysis of Fusion Functions for Hybrid Retrieval*](https://arxiv.org/abs/2210.11934): mezclar con pesos superó a *reciprocal rank fusion*.
7. Microsoft, [*Designing and developing a RAG solution*](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide).

Los números de P1 están en [`ai-engineering-lab`](https://github.com/miquelblanch/ai-engineering-lab/tree/main/projects/p1-rag-evals-lab) y en el case study [¿Ayuda de verdad la búsqueda híbrida?](../case-studies/hybrid-search.md)
