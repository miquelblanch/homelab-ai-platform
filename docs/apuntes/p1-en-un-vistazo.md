---
title: P1 en un vistazo
description: El mapa de mi laboratorio de RAG, con cómo funciona el asistente, cómo lo mido, qué probé, qué decidí y qué fue un desvío.
hide:
  - navigation
---

# P1 en un vistazo

P1 es mi laboratorio para medir un RAG, un asistente que busca en documentos antes de responder. Después de un mes de experimentos entendía cada pieza, pero me costaba ver el conjunto. Este es el mapa.

**La pregunta:** ¿ayuda de verdad la búsqueda híbrida, es decir, buscar de dos maneras a la vez?

**La respuesta:** depende de los documentos y de cómo se pregunta.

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
<p class="rag-note">De 100 preguntas sobre Traefik, Immich y Home Assistant. La diferencia todavía podría deberse al azar.</p>
</div>
<div class="rag-panel">
<h4>Mis notas: gana la semántica</h4>
<div class="rag-rows">
<div class="rag-row"><span>Palabra clave</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:50%"></i></div><span class="rag-val">15</span></div></div>
<div class="rag-row"><span><b>Semántica</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:76.7%"></i></div><span class="rag-val">23</span></div></div>
<div class="rag-row"><span>Híbrida</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:60%"></i></div><span class="rag-val">18</span></div></div>
</div>
<p class="rag-note">De 30 preguntas. La palabra clave encontraba tan poco que arrastró a la mezcla. Es un indicio, no una prueba.</p>
</div>
</div>

El porqué, los límites y los números completos están en el case study: [¿Ayuda de verdad la búsqueda híbrida?](../case-studies/hybrid-search.md)

## Cómo funciona el asistente

El modelo no conoce mis documentos. Primero se busca, y después responde leyendo solo lo encontrado.

<div class="rag-scroll">
<svg class="rag-svg" viewBox="0 0 920 300" role="img" aria-label="Los documentos se cortan, se buscan por palabra clave y por significado, las dos listas se juntan y el modelo responde. En las pruebas, un juez pone nota.">
<defs><marker id="p1-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>
<rect class="stage" x="14" y="66" width="180" height="84" rx="10"/>
<text class="b" x="104" y="100" text-anchor="middle">Cortar</text><text class="t-muted" x="104" y="124" text-anchor="middle" style="font-size:12px">documentos en fragmentos</text>
<rect class="grp-ret" x="236" y="14" width="416" height="188" rx="10"/>
<text class="t-ret b" x="252" y="38">Buscar</text>
<rect class="stage-ret" x="252" y="52" width="184" height="62" rx="10"/>
<text class="b" x="344" y="78" text-anchor="middle">Palabra clave</text><text class="t-muted" x="344" y="99" text-anchor="middle" style="font-size:12px">las mismas palabras</text>
<rect class="stage-ret" x="452" y="52" width="184" height="62" rx="10"/>
<text class="b" x="544" y="78" text-anchor="middle">Semántica</text><text class="t-muted" x="544" y="99" text-anchor="middle" style="font-size:12px">el mismo significado</text>
<path class="arrow" d="M344 114 V138" marker-end="url(#p1-ar)"/><path class="arrow" d="M544 114 V138" marker-end="url(#p1-ar)"/>
<rect class="stage-ret" x="252" y="142" width="384" height="46" rx="10"/>
<text x="444" y="170" text-anchor="middle"><tspan class="t-ret b">Híbrida:</tspan> premia lo que sale en las dos listas</text>
<rect class="stage-gen" x="694" y="66" width="212" height="84" rx="10"/>
<text class="t-gen b" x="800" y="100" text-anchor="middle">Responder</text><text class="t-muted" x="800" y="124" text-anchor="middle" style="font-size:12px">5 documentos, 3 fragmentos de cada</text>
<path class="arrow" d="M194 108 H232" marker-end="url(#p1-ar)"/><path class="arrow" d="M652 108 H690" marker-end="url(#p1-ar)"/>
<path class="link-gen" d="M800 150 V226"/>
<rect class="chip-judge" x="694" y="228" width="212" height="58" rx="14"/>
<text class="t-judge b" x="800" y="252" text-anchor="middle">Juez</text><text class="t-muted" x="800" y="272" text-anchor="middle" style="font-size:12px">solo en las pruebas</text>
</svg>
</div>

**Con qué está hecho:** <code>bge-m3</code> para la búsqueda semántica, BM25 para la palabra clave, <code>gpt-6-luna</code> para responder y <code>muse-glimmer-1.5:30b</code>, en mi Mac Mini, como juez.

## Cómo corto los documentos

El buscador no compara la pregunta con documentos enteros, sino con fragmentos (*chunks*). Los hago con dos reglas:

1. **Un corte en cada título**, para que cada fragmento hable de un solo tema.
2. **Si un apartado pasa de 300 palabras, se parte en trozos de 300 que comparten 50**, para que un dato que cae en el borde no quede partido.

<div class="rag-scroll">
<svg class="rag-svg" viewBox="0 0 920 306" role="img" aria-label="Un documento con tres apartados se corta por sus títulos. El apartado de 500 palabras se parte en dos fragmentos que comparten 50 palabras.">
<defs><marker id="cut-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>
<text class="b" x="14" y="22">Un documento</text><text class="b" x="470" y="22">Sus fragmentos</text>
<rect class="stage" x="14" y="36" width="340" height="62" rx="6"/><text class="b" x="30" y="62"># Para qué sirve</text><text class="t-muted" x="30" y="83">180 palabras</text>
<rect class="stage" x="14" y="106" width="340" height="122" rx="6"/><text class="b" x="30" y="132"># Opciones</text><text class="t-muted" x="30" y="153">500 palabras, demasiado para un solo fragmento</text>
<rect class="stage" x="14" y="236" width="340" height="62" rx="6"/><text class="b" x="30" y="262"># Ejemplo</text><text class="t-muted" x="30" y="283">90 palabras</text>
<path class="arrow" d="M354 67 H464" marker-end="url(#cut-ar)"/><path class="arrow" d="M354 150 H400 V130 H464" marker-end="url(#cut-ar)"/><path class="arrow" d="M354 184 H400 V204 H464" marker-end="url(#cut-ar)"/><path class="arrow" d="M354 267 H464" marker-end="url(#cut-ar)"/>
<rect class="stage-ret" x="470" y="36" width="436" height="62" rx="6"/><text x="486" y="72">El apartado entero</text>
<rect class="stage-ret" x="470" y="106" width="436" height="72" rx="6"/><text x="486" y="132">Palabras 1 a 300</text>
<rect class="stage-ret" x="470" y="156" width="436" height="72" rx="6"/><rect class="grp-gen" x="472" y="157" width="432" height="21"/><text class="t-gen b" x="486" y="172" style="font-size:12px">50 palabras repetidas en los dos</text><text x="486" y="208">Palabras 251 a 500</text>
<rect class="stage-ret" x="470" y="236" width="436" height="62" rx="6"/><text x="486" y="272">El apartado entero</text>
</svg>
</div>

Así, los 364 documentos de los manuales se convierten en 4.422 fragmentos.

## Cuánto influye el corte en la respuesta

Los cortes influyen sea cual sea la búsqueda, porque las tres trabajan con los mismos fragmentos. Y encontrar el documento correcto no basta: al modelo solo le llegan algunos de sus fragmentos. **Si el dato está en otro, no puede responder bien.**

Un caso real: pregunté qué responde Traefik cuando se supera un límite de peticiones. El buscador encontró el documento correcto, pero el fragmento con el dato, `HTTP 429`, era el quinto de ese documento y solo pasaban tres. El asistente contestó «no lo sé».

<div class="rag-grid">
<div class="rag-panel">
<h4>¿Llega el dato al modelo?</h4>
<div class="rag-rows">
<div class="rag-row"><span>1 fragmento</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:52.5%"></i></div><span class="rag-val">42</span></div></div>
<div class="rag-row"><span><b>3 fragmentos</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:83.75%"></i></div><span class="rag-val">67</span></div></div>
<div class="rag-row"><span>5 fragmentos</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:91.25%"></i></div><span class="rag-val">73</span></div></div>
</div>
<p class="rag-note">De 80 preguntas, según cuántos fragmentos paso de cada documento.</p>
</div>
<div class="rag-panel">
<h4>¿Aprueba la respuesta?</h4>
<div class="rag-rows">
<div class="rag-row"><span><b>3 fragmentos</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:81.25%"></i></div><span class="rag-val">65</span></div></div>
<div class="rag-row"><span>5 fragmentos</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:83.75%"></i></div><span class="rag-val">67</span></div></div>
</div>
<p class="rag-note">De las mismas 80. Con 5 llega más texto y cada respuesta cuesta la mitad más, pero casi no mejora.</p>
</div>
</div>

Lo que aprendí:

- **Lo que más influyó fue cuántos fragmentos paso.** Pasar de 1 a 3 hizo que el dato llegara en 25 preguntas más.
- **Corregir los cortes casi no cambió nada.** Al principio cortaba también en los comentarios del código, porque empiezan por `#` como los títulos. Al arreglarlo, el dato llega en el mismo número de preguntas, 67, y aprueban 66 respuestas en vez de 65. En 75 de las 80, el fragmento con el dato era idéntico.
- **Tampoco cambió qué búsqueda gana.** En los manuales, la híbrida quedó primera con los dos cortes.

**Lo que no sé:** si 300 palabras y 50 repetidas son buenas medidas. Fueron mi punto de partida y no las he comparado con otras. Además, estas pruebas están hechas solo con la búsqueda híbrida y sobre los manuales. Los dos gráficos son de antes de corregir los cortes.

## Cómo sé si funciona

Tres herramientas, cada una para una pregunta distinta.

<div class="rag-cards" style="grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr))">
<div class="rag-card">
<span class="rag-num">130 preguntas</span>
<h4>¿Encuentra el documento?</h4>
<p class="rag-work">Cada una con el documento que la responde ya apuntado: 100 sobre los manuales y 30 sobre mis notas. Es el <i>golden set</i>.</p>
</div>
<div class="rag-card">
<span class="rag-num">1 juez</span>
<h4>¿La respuesta es correcta?</h4>
<p class="rag-work">Un modelo local que compara la respuesta con la de referencia. Antes lo examiné con 80 respuestas: detectó los 40 errores plantados y aprobó las 40 buenas. Era un examen fácil: es fiable, no infalible.</p>
</div>
<div class="rag-card">
<span class="rag-num">Trazas</span>
<h4>¿En qué paso falló?</h4>
<p class="rag-work">El registro de lo que ocurre dentro de una pregunta, en Langfuse. Un caso real: el asistente dijo «no lo sé», y la traza mostró que el fragmento con el dato no le había llegado. Falló buscar, no responder.</p>
</div>
</div>

Las métricas, una por una, están en [Métricas de evaluación RAG](metricas-rag.md).

## Hasta dónde me fío del juez

<div class="rag-cards" style="grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr))">
<div class="rag-card">
<h4>Mis correcciones no servían de vara</h4>
<p class="rag-work">Corregí 20 respuestas a mano, y el primer juez, <code>gpt-6-luna</code>, coincidió conmigo en 15. Al día siguiente las corregí otra vez sin mirar las primeras: también coincidí conmigo mismo en 15.</p>
</div>
<div class="rag-card">
<h4>Por eso planté errores</h4>
<p class="rag-work">Si el error lo pongo yo, sé con certeza qué debe suspender. Así vi que el aprobado en 0,8 dejaba pasar respuestas a las que les faltaba un dato, y lo subí a 0,9.</p>
</div>
<div class="rag-card">
<h4>No toda métrica ve lo inventado</h4>
<p class="rag-work">Planté dos mentiras. La métrica de fidelidad que trae DeepEval solo detectó una: no ve lo que el documento ni menciona. G-Eval, donde los criterios los escribo yo, detectó las dos. Uso G-Eval.</p>
</div>
</div>

## Qué probé y qué decidí

Solo tres piezas contestan a la pregunta de P1. Las demás mejoran el asistente o la forma de medir, y una fue un desvío.

### Contestan a la pregunta

<div class="rag-diag">
<div class="rag-drow"><span><b>¿Qué búsqueda acierta más en los manuales?</b></span><span>La híbrida: 72 de 100, contra 62 y 56.</span><span class="ret">Híbrida, sin darla por demostrada</span></div>
<div class="rag-drow"><span><b>¿Y en mis notas?</b></span><span>La semántica: 23 de 30, contra 18 de la híbrida.</span><span class="ret">Los datos apuntan a la semántica sola</span></div>
<div class="rag-drow"><span><b>¿Y si cambio el modelo de embeddings, el que convierte texto en significado?</b></span><span>En los manuales, <code>bge-m3</code> y <code>qwen3-embedding:0.6b</code> empatan. Con ambos, la híbrida supera a la semántica. *</span><span class="ret">Sigo con <code>bge-m3</code></span></div>
</div>

### Mejoran el asistente o la medida

<div class="rag-diag">
<div class="rag-drow"><span><b>¿Y si un modelo reordena los resultados?</b></span><span>El documento correcto pasa de salir primero en 74 preguntas a 88, pero las más lentas esperan casi 4 segundos más. *</span><span class="ret">Funciona; aún no está en el asistente</span></div>
<div class="rag-drow"><span><b>¿Cuántos fragmentos de cada documento?</b></span><span>Con 1, el dato llegaba al modelo en 42 de 80 preguntas; con 3, en 67. Con 5, las respuestas apenas mejoran y cuestan la mitad más. *</span><span class="ret">3 fragmentos</span></div>
<div class="rag-drow"><span><b>¿Qué juez uso?</b></span><span>El modelo local empató con el de pago en el examen de 80 respuestas.</span><span class="ret">El local: gratis y privado</span></div>
<div class="rag-drow"><span><b>¿Cortaba mal los documentos?</b></span><span>Sí: tomaba comentarios del código por títulos. Al arreglarlo aprueban 66 respuestas de 80, en vez de 65.</span><span class="ret">Corte nuevo, porque es el correcto</span></div>
<div class="rag-drow"><span><b>¿Buscaba bien las palabras con acento?</b></span><span>No: partía «contraseña» en «contrase» y «a». Lo arreglé antes de la medición final, sin medir su efecto por separado.</span><span class="ret">Quitar los acentos antes de buscar</span></div>
</div>

### El desvío

<div class="rag-diag">
<div class="rag-drow"><span><b>¿Me serviría un chat privado en mi Mac?</b></span><span>Sin documentos, el modelo local empieza a contestar en unos 2 segundos. Con documentos, en unos 29.</span><span class="ret">No dice nada sobre la híbrida, pero ese modelo acabó siendo mi juez</span></div>
</div>

<p class="rag-note">* Medido con el corte antiguo de los documentos: no se compara con el resultado de arriba.</p>

## Lo que P1 no demuestra

- **No sé si la híbrida da mejores respuestas.** Comparé las tres búsquedas por si encuentran el documento. Las respuestas solo las evalué con la híbrida y en los manuales; con mis notas, ninguna.
- **Las preguntas no son de usuarios reales.** Las de los manuales las escribió Claude, y las de mis notas las propuso un modelo local. Son solo 30, y la mitad evita a propósito las palabras de la nota, lo que perjudica a la palabra clave.
- **No comprobé a fondo qué nota responde cada pregunta.** Las señaló el mismo modelo local.
- **Al juez local solo lo he examinado con errores plantados**, no con las respuestas que corregí a mano ni con mis notas.

## Lo que se quedó fuera

Estaba en el plan de P1 y no lo hice:

- **Comparar tamaños de fragmento.** Solo he probado el de 300 palabras.
- **Claude como segundo juez.** Comparé `gpt-6-luna` con un modelo local.
- **Trazas de mis otros asistentes de casa.** Langfuse solo lo he usado con preguntas sueltas de este laboratorio.

## Reglas que me quedo

- **Mide con tus propios documentos.** Lo que ganó en los manuales perdió en mis notas.
- **Si la respuesta es mala, mira antes qué le llegó al modelo.** A veces responde bien con lo que tiene, y lo que falta es el dato.
- **Al juez también se le examina.** Uno que lo aprueba todo parece bueno si casi todas las respuestas son buenas.
- **Primero la regla, luego la medida.** Decidir antes qué cuenta como mejora evita enamorarse de una diferencia que puede ser azar.

Un ejemplo inventado de cómo lo aplicaría: antes de activar la híbrida en el asistente de formación de una empresa, reuniría unas 30 preguntas reales de empleados, apuntaría qué documento responde cada una y mediría las tres búsquedas.
