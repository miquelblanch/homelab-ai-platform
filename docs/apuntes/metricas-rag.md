---
title: Métricas de evaluación RAG
description: Dónde mira cada métrica RAG, qué necesita, si es determinista o LLM juez, y cuánto da sobre una misma pregunta del homelab.
hide:
  - navigation
---

# Métricas de evaluación RAG

Dónde mira cada métrica, qué necesita para calcularse, si la calcula una fórmula o un LLM juez, y cuánto daría sobre una misma pregunta de mi corpus de Traefik, Immich y Home Assistant. Lo hice mientras estudiaba DeepEval para [P1](../progreso.md): MRR ya lo medía, y quería ver de un vistazo en qué se diferencia de Contextual Precision y del resto.

<div class="rag-legend">
<span><span class="rag-tag rag-tag--ret">Retriever</span> evalúa qué chunks llegan</span>
<span><span class="rag-tag rag-tag--gen">Generador</span> evalúa la respuesta</span>
<span><span class="rag-tag rag-tag--det">Determinista</span> una fórmula, siempre el mismo resultado</span>
<span><span class="rag-tag rag-tag--judge">LLM juez</span> un LLM da veredictos y luego se cuentan</span>
</div>

## Antes de empezar: seis ideas

Todas las métricas de esta página se apoyan en estas seis ideas. Si alguna no queda clara, el resto cuesta el doble.

**1. Un RAG tiene dos piezas que fallan por separado.** El **retriever** busca en el corpus y devuelve unos trozos de texto. El **generador** (el LLM) lee esos trozos y redacta la respuesta. Si la respuesta sale mal, primero hay que saber cuál de los dos ha fallado: por eso hay métricas para cada uno. Ejemplo: si preguntas cómo proteger el dashboard de Traefik y la respuesta es mala, puede ser que el retriever no encontrara la página de `basicAuth` (culpa del retriever) o que la encontrara y el LLM la ignorara (culpa del generador).

**2. Chunk y top-k.** Un **chunk** es un trozo de documento: la página de Traefik sobre middlewares partida en fragmentos de unos cientos de tokens. El retriever puntúa todos los chunks y se queda con los **k** mejores, ordenados. Ese **top-k** es lo único que ve el LLM. En el ejemplo de esta página, k = 5.

**3. Relevante.** Un chunk es **relevante** si contiene información necesaria para responder. Hay dos maneras de saberlo:

- Con **IDs etiquetados**: en el golden set apunto, para cada pregunta, qué documentos la responden. Es lo que hice en P1. Comparar es inmediato: el chunk viene de `traefik/basicauth` y ese ID está en la lista, luego es relevante.
- Con un **LLM juez**: no etiqueto IDs; escribo la respuesta ideal (`expected_output`) y un LLM lee cada chunk y decide si ayuda a llegar a ella.

**4. Determinista frente a LLM juez.** Una métrica **determinista** es una fórmula: con la misma entrada da siempre el mismo número, es gratis e instantánea. Una métrica con **LLM juez** pide a un modelo veredictos (sí, no, dudoso) y luego los cuenta con una fórmula. Entiende el significado del texto, pero cuesta tokens, tarda y puede variar un poco entre ejecuciones.

**5. Se calcula por pregunta y se promedia.** Cada métrica da un número entre 0 y 1 **para una pregunta**. El número que se publica es la **media** sobre el golden set. Mi MRR de 0,925 es la media de 100 valores, uno por pregunta. Por eso conviene mirar también las preguntas que bajan, no solo la media: en P1, RRF ganaba en media, pero en 13 de las 100 preguntas BM25 o la búsqueda densa lo hacían mejor.

**6. Umbral.** DeepEval marca cada caso como aprobado o suspendido comparando la puntuación con un `threshold`, que por defecto es 0,5. El umbral no cambia la puntuación; solo decide si el test pasa.

## El mapa

Cada métrica cuelga de una etapa del pipeline. Las del retriever miran la lista de chunks; las del generador, la respuesta. Abajo, lo que aporta el golden set.

<div class="rag-scroll">
<svg class="rag-svg" viewBox="0 0 920 360" role="img" aria-label="Pipeline RAG con las métricas de retriever y de generador">
<defs><marker id="rag-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>
<rect class="grp-ret" x="176" y="14" width="352" height="112" rx="10"/>
<text class="t-ret b" x="190" y="34" style="font-size:12px">EVALÚAN EL RETRIEVER</text>
<rect class="chip-det" x="190" y="44" width="56" height="26" rx="3"/><text class="b" x="218" y="61" text-anchor="middle" style="font-size:12px">MRR</text>
<rect class="chip-det" x="252" y="44" width="72" height="26" rx="3"/><text class="b" x="288" y="61" text-anchor="middle" style="font-size:12px">nDCG@k</text>
<rect class="chip-det" x="330" y="44" width="92" height="26" rx="3"/><text class="b" x="376" y="61" text-anchor="middle" style="font-size:12px">Precision@k</text>
<rect class="chip-det" x="428" y="44" width="86" height="26" rx="3"/><text class="b" x="471" y="61" text-anchor="middle" style="font-size:12px">Recall@k</text>
<rect class="chip-judge" x="190" y="82" width="104" height="28" rx="14"/><text class="t-judge b" x="242" y="100" text-anchor="middle" style="font-size:11px">Ctx. Precision</text>
<rect class="chip-judge" x="300" y="82" width="96" height="28" rx="14"/><text class="t-judge b" x="348" y="100" text-anchor="middle" style="font-size:11px">Ctx. Recall</text>
<rect class="chip-judge" x="402" y="82" width="112" height="28" rx="14"/><text class="t-judge b" x="458" y="100" text-anchor="middle" style="font-size:11px">Ctx. Relevancy</text>
<rect class="grp-gen" x="556" y="14" width="352" height="112" rx="10"/>
<text class="t-gen b" x="570" y="34" style="font-size:12px">EVALÚAN EL GENERADOR</text>
<text class="t-muted" x="570" y="62" style="font-size:12px">Aquí no hay métricas deterministas útiles</text>
<rect class="chip-judge" x="570" y="82" width="114" height="28" rx="14"/><text class="t-judge b" x="627" y="100" text-anchor="middle" style="font-size:11px">Answer Relevancy</text>
<rect class="chip-judge" x="690" y="82" width="96" height="28" rx="14"/><text class="t-judge b" x="738" y="100" text-anchor="middle" style="font-size:11px">Faithfulness</text>
<rect class="chip-judge" x="792" y="82" width="102" height="28" rx="14"/><text class="t-judge b" x="843" y="100" text-anchor="middle" style="font-size:11px">G-Eval*</text>
<path class="link-ret" d="M260 126 V158"/><path class="link-ret" d="M445 126 V158"/><path class="link-gen" d="M825 126 V158"/>
<rect class="stage" x="12" y="160" width="130" height="76" rx="10"/>
<text class="b" x="77" y="190" text-anchor="middle">Pregunta</text><text class="t-muted t-mono" x="77" y="212" text-anchor="middle" style="font-size:11.5px">input</text>
<rect class="stage-ret" x="186" y="160" width="150" height="76" rx="10"/>
<text class="t-ret b" x="261" y="190" text-anchor="middle">Retriever</text><text class="t-muted" x="261" y="212" text-anchor="middle" style="font-size:11px">BM25 · denso · RRF</text>
<rect class="stage-ret" x="370" y="160" width="150" height="76" rx="10"/>
<text class="t-ret b" x="445" y="190" text-anchor="middle">Top-k chunks</text><text class="t-muted t-mono" x="445" y="212" text-anchor="middle" style="font-size:11.5px">retrieval_context</text>
<rect class="stage-gen" x="566" y="160" width="150" height="76" rx="10"/>
<text class="t-gen b" x="641" y="190" text-anchor="middle">Generador</text><text class="t-muted" x="641" y="212" text-anchor="middle" style="font-size:11.5px">LLM + prompt</text>
<rect class="stage-gen" x="750" y="160" width="150" height="76" rx="10"/>
<text class="t-gen b" x="825" y="190" text-anchor="middle">Respuesta</text><text class="t-muted t-mono" x="825" y="212" text-anchor="middle" style="font-size:11.5px">actual_output</text>
<path class="arrow" d="M142 198 H182" marker-end="url(#rag-ar)"/><path class="arrow" d="M336 198 H366" marker-end="url(#rag-ar)"/><path class="arrow" d="M520 198 H562" marker-end="url(#rag-ar)"/><path class="arrow" d="M716 198 H746" marker-end="url(#rag-ar)"/>
<rect class="golden" x="186" y="276" width="530" height="70" rx="10"/>
<text class="b" x="202" y="300" style="font-size:12px">GOLDEN SET (100 preguntas en P1)</text>
<text class="t-muted" x="202" y="322" style="font-size:12px"><tspan class="t-mono" style="fill:var(--rag-fg)">IDs relevantes</tspan> → MRR, nDCG, P@k, R@k</text>
<text class="t-muted" x="202" y="338" style="font-size:12px"><tspan class="t-mono" style="fill:var(--rag-fg)">expected_output</tspan> → Ctx. Precision, Ctx. Recall (y G-Eval si se pide)</text>
<text class="t-muted" x="736" y="300" style="font-size:11px">* G-Eval mide lo que</text>
<text class="t-muted" x="736" y="316" style="font-size:11px">tú definas; casi siempre</text>
<text class="t-muted" x="736" y="332" style="font-size:11px">se usa sobre la respuesta.</text>
</svg>
</div>

## Qué necesita cada una

● obligatorio · ○ configurable · · no se usa. Las columnas son los campos de `LLMTestCase` de DeepEval, más los IDs de documentos relevantes del golden set.

<div class="rag-scroll">
<table class="rag-matrix">
<thead><tr><th>Métrica</th><th>Tipo</th><th>input</th><th>expected_<wbr>output</th><th>retrieval_<wbr>context</th><th>actual_<wbr>output</th><th>IDs relevantes</th><th>Responde a</th></tr></thead>
<tbody>
<tr class="grp grp-ret"><td colspan="8">Retriever · deterministas (las que ya calculo en P1)</td></tr>
<tr><td><b>MRR</b></td><td><span class="rag-tag rag-tag--det">Determinista</span></td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td>¿En qué posición sale el <b>primer</b> chunk relevante?</td></tr>
<tr><td><b>nDCG@k</b></td><td><span class="rag-tag rag-tag--det">Determinista</span></td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td>¿Están <b>todos</b> los relevantes arriba, comparado con el orden ideal?</td></tr>
<tr><td><b>Precision@k</b></td><td><span class="rag-tag rag-tag--det">Determinista</span></td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td>De los k que traigo, ¿cuántos sirven?</td></tr>
<tr><td><b>Recall@k</b></td><td><span class="rag-tag rag-tag--det">Determinista</span></td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td>De los relevantes que existen, ¿cuántos traigo en el top-k?</td></tr>
<tr class="grp grp-ret"><td colspan="8">Retriever · DeepEval con LLM juez</td></tr>
<tr><td><b>Contextual Precision</b></td><td><span class="rag-tag rag-tag--judge">LLM juez</span></td><td class="c">●</td><td class="c">●</td><td class="c">●</td><td class="c nn">·</td><td class="c nn">·</td><td>¿Los chunks útiles están <b>arriba</b>? (ponderado por posición)</td></tr>
<tr><td><b>Contextual Recall</b></td><td><span class="rag-tag rag-tag--judge">LLM juez</span></td><td class="c">●</td><td class="c">●</td><td class="c">●</td><td class="c nn">·</td><td class="c nn">·</td><td>¿El contexto contiene todo lo que dice la respuesta ideal?</td></tr>
<tr><td><b>Contextual Relevancy</b></td><td><span class="rag-tag rag-tag--judge">LLM juez</span></td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c nn">·</td><td>¿Cuánto del contexto es ruido para esta pregunta?</td></tr>
<tr class="grp grp-gen"><td colspan="8">Generador · DeepEval con LLM juez</td></tr>
<tr><td><b>Answer Relevancy</b></td><td><span class="rag-tag rag-tag--judge">LLM juez</span></td><td class="c">●</td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td>¿La respuesta habla de lo que se preguntó?</td></tr>
<tr><td><b>Faithfulness</b></td><td><span class="rag-tag rag-tag--judge">LLM juez</span></td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td class="c">●</td><td class="c nn">·</td><td>¿La respuesta contradice el contexto? (alucinación)</td></tr>
<tr><td><b>G-Eval</b></td><td><span class="rag-tag rag-tag--judge">LLM juez</span></td><td class="c opt">○</td><td class="c opt">○</td><td class="c opt">○</td><td class="c opt">○</td><td class="c nn">·</td><td>Lo que yo escriba como criterio (p. ej. «¿es correcta frente a la ideal?»)</td></tr>
</tbody>
</table>
</div>

Las deterministas necesitan saber **qué documentos** son relevantes. Las de DeepEval necesitan **texto** (la respuesta ideal) y un juez que decida: son más caras, más lentas y algo ruidosas, pero no exigen etiquetar IDs.

## Mis números de P1

MRR medio sobre las 100 preguntas del golden set.

<div class="rag-grid">
<div class="rag-panel">
<h4>De BM25 al re-ranker</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>Palabra clave<br><span class="rag-note">BM25</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:67.9%;opacity:0.45"></i></div><span class="rag-val">0,679</span></div></div><div class="rag-row rag-row--wide"><span>Semántica<br><span class="rag-note">denso</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:74.5%;opacity:0.6"></i></div><span class="rag-val">0,745</span></div></div><div class="rag-row rag-row--wide"><span>Híbrido<br><span class="rag-note">RRF</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:81.8%;opacity:0.78"></i></div><span class="rag-val">0,818</span></div></div><div class="rag-row rag-row--wide"><span>RRF + re-ranker<br><span class="rag-note">LLM listwise</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:92.5%;opacity:1"></i></div><span class="rag-val">0,925</span></div></div></div>
<p class="rag-note">MRR es la media de 1/posición del primer relevante. Con 0,925, en casi todas las preguntas el primer chunk ya es bueno.</p>
</div>
<div class="rag-panel">
<h4>Cuánto vale cada posición en MRR</h4>
<div class="rag-rows"><div class="rag-row"><span>posición 1</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div class="rag-row"><span>posición 2</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:50.0%"></i></div><span class="rag-val">0,50</span></div></div><div class="rag-row"><span>posición 3</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:33.3%"></i></div><span class="rag-val">0,33</span></div></div><div class="rag-row"><span>posición 4</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:25.0%"></i></div><span class="rag-val">0,25</span></div></div><div class="rag-row"><span>posición 5</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:20.0%"></i></div><span class="rag-val">0,20</span></div></div><div class="rag-row"><span>posición 10</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:10.0%"></i></div><span class="rag-val">0,10</span></div></div></div>
<p class="rag-note">Pasar de la posición 1 a la 2 cuesta media pregunta entera; de la 5 a la 10 apenas cambia nada. Por eso un re-ranker, que sube el bueno al primer puesto, mueve tanto el MRR.</p>
</div>
</div>

## MRR frente a Contextual Precision

MRR solo ve el primer acierto. Contextual Precision los ve todos.

<div class="rag-panel">
<div class="rag-cmp"><div class="h">Top-3 (✓ relevante)</div><div class="h">MRR</div><div class="h">Contextual Precision</div><div class="rag-strip"><span class="rag-chk y" title="relevante">1</span><span class="rag-chk y" title="relevante">2</span><span class="rag-chk n" title="no relevante">3</span></div><div><div class="rag-meter"><div class="rag-bar"><i class="muted" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div class="rag-strip"><span class="rag-chk y" title="relevante">1</span><span class="rag-chk n" title="no relevante">2</span><span class="rag-chk y" title="relevante">3</span></div><div><div class="rag-meter"><div class="rag-bar"><i class="muted" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:83.3%"></i></div><span class="rag-val">0,83</span></div></div><div class="rag-strip"><span class="rag-chk n" title="no relevante">1</span><span class="rag-chk y" title="relevante">2</span><span class="rag-chk y" title="relevante">3</span></div><div><div class="rag-meter"><div class="rag-bar"><i class="muted" style="width:50.0%"></i></div><span class="rag-val">0,50</span></div></div><div><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:58.3%"></i></div><span class="rag-val">0,58</span></div></div><div class="rag-strip"><span class="rag-chk n" title="no relevante">1</span><span class="rag-chk n" title="no relevante">2</span><span class="rag-chk y" title="relevante">3</span></div><div><div class="rag-meter"><div class="rag-bar"><i class="muted" style="width:33.3%"></i></div><span class="rag-val">0,33</span></div></div><div><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:33.3%"></i></div><span class="rag-val">0,33</span></div></div></div>
<p class="rag-note">En la segunda fila MRR sigue en 1,00 aunque el segundo chunk útil haya bajado al puesto 3; Contextual Precision sí lo nota (0,83). Fórmula de DeepEval: media de la precisión@k en cada posición k donde hay un chunk relevante.</p>
</div>

## Una pregunta, todas las métricas

Caso **ilustrativo** construido con temas de mi corpus (no sale del golden set real). Todos los cálculos usan este caso con k = 5. Las fichas dan la fórmula y el resultado; la explicación paso a paso de cada métrica está más abajo, en «Cada métrica, explicada».

<div class="rag-case">
<div class="rag-qa">
<span class="k">input</span><div class="d">¿Cómo protejo el dashboard de Traefik con usuario y contraseña?</div>
<span class="k">expected_output</span><div class="d">(1) Se usa el middleware <code>basicAuth</code>. (2) Los usuarios se generan con <code>htpasswd</code>. (3) El middleware se asigna al router del dashboard (<code>api@internal</code>).</div>
<span class="k">IDs relevantes</span><div class="d"><code>traefik/basicauth</code>, <code>traefik/dashboard</code>, <code>traefik/htpasswd</code> (3 en total)</div>
<span class="k">retrieval_context</span><div class="d"><div class="rag-chunks">
<div class="rag-chunk"><span class="rag-chk n">1</span><span>Configurar <code>trusted_proxies</code> en Home Assistant detrás de un proxy</span><span class="src">ha/http</span></div>
<div class="rag-chunk"><span class="rag-chk y">2</span><span>Middleware <code>basicAuth</code>: lista de usuarios, contraseñas hasheadas</span><span class="src">traefik/basicauth</span></div>
<div class="rag-chunk"><span class="rag-chk n">3</span><span>Immich detrás de Traefik: labels del contenedor</span><span class="src">immich/proxy</span></div>
<div class="rag-chunk"><span class="rag-chk y">4</span><span>Exponer el dashboard con un router a <code>api@internal</code> y middlewares</span><span class="src">traefik/dashboard</span></div>
<div class="rag-chunk"><span class="rag-chk n">5</span><span>EntryPoints <code>web</code> y <code>websecure</code></span><span class="src">traefik/entrypoints</span></div>
</div><p class="rag-note"><code>traefik/htpasswd</code> no llegó al top-5.</p></div>
<span class="k">actual_output</span><div class="d">«Añade un middleware basicAuth con usuarios en formato htpasswd. Puedes escribir la contraseña en texto plano. Asigna el middleware al router del dashboard. Immich también se puede publicar detrás de Traefik.»</div>
</div>
</div>

<div class="rag-cards">
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--det">Determinista</span></div>
<h4>MRR · Mean Reciprocal Rank</h4>
<p class="rag-q">¿En qué posición sale el primer relevante?</p>
<pre class="rag-formula">RR  = 1 / posición del 1.er relevante
MRR = media de RR sobre las preguntas</pre>
<div class="rag-strip"><span class="rag-chk n" title="no relevante">1</span><span class="rag-chk y" title="relevante">2</span><span class="rag-chk n" title="no relevante">3</span><span class="rag-chk y" title="relevante">4</span><span class="rag-chk n" title="no relevante">5</span></div>
<p class="rag-work">Primer relevante en la posición 2 → RR = 1/2. El de la posición 4 no cuenta.</p>
<div class="rag-result"><span class="rag-note">Esta pregunta</span><span class="rag-num">0,50</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--det">Determinista</span></div>
<h4>nDCG@5</h4>
<p class="rag-q">¿Cuánto se parece mi orden al orden perfecto?</p>
<pre class="rag-formula">DCG  = Σ rel_i / log2(i + 1)
nDCG = DCG / DCG del orden ideal</pre>
<div class="rag-strip"><span class="rag-chk n" title="no relevante">1</span><span class="rag-chk y" title="relevante">2</span><span class="rag-chk n" title="no relevante">3</span><span class="rag-chk y" title="relevante">4</span><span class="rag-chk n" title="no relevante">5</span></div>
<p class="rag-work">DCG = 1/log2(3) + 1/log2(5) = 0,631 + 0,431 = 1,062<br>Ideal (3 relevantes en 1, 2, 3) = 1 + 0,631 + 0,5 = 2,131<br>1,062 / 2,131 = 0,498 (ganancia binaria 0/1)</p>
<div class="rag-result"><span class="rag-note">Penaliza el orden y el relevante que falta</span><span class="rag-num">0,50</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--det">Determinista</span></div>
<h4>Precision@5</h4>
<p class="rag-q">De los 5 que traigo, ¿cuántos sirven?</p>
<pre class="rag-formula">P@k = relevantes en el top-k / k</pre>
<div class="rag-strip"><span class="rag-chk n" title="no relevante">1</span><span class="rag-chk y" title="relevante">2</span><span class="rag-chk n" title="no relevante">3</span><span class="rag-chk y" title="relevante">4</span><span class="rag-chk n" title="no relevante">5</span></div>
<p class="rag-work">2 relevantes / 5 traídos. No le importa el orden.</p>
<div class="rag-result"><span class="rag-note">Esta pregunta</span><span class="rag-num">0,40</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--det">Determinista</span></div>
<h4>Recall@5</h4>
<p class="rag-q">De los relevantes que existen, ¿cuántos traigo?</p>
<pre class="rag-formula">R@k = relevantes en el top-k / relevantes totales</pre>
<div class="rag-strip"><span class="rag-chk n" title="no relevante">1</span><span class="rag-chk y" title="relevante">2</span><span class="rag-chk n" title="no relevante">3</span><span class="rag-chk y" title="relevante">4</span><span class="rag-chk n" title="no relevante">5</span><span class="rag-note">+1 relevante fuera del top-5</span></div>
<p class="rag-work">2 de 3. El documento <code>traefik/htpasswd</code> no aparece.</p>
<div class="rag-result"><span class="rag-note">Esta pregunta</span><span class="rag-num">0,67</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--judge">LLM juez</span></div>
<h4>Contextual Precision</h4>
<p class="rag-q">¿Los chunks útiles están arriba?</p>
<pre class="rag-formula">CP = (1 / nº relevantes recuperados)
     × Σ_k (relevantes hasta k / k) · r_k</pre>
<div class="rag-strip"><span class="rag-chk n" title="no relevante">1</span><span class="rag-chk y" title="relevante">2</span><span class="rag-chk n" title="no relevante">3</span><span class="rag-chk y" title="relevante">4</span><span class="rag-chk n" title="no relevante">5</span></div>
<p class="rag-work">El juez decide chunk a chunk si sirvió para llegar a <code>expected_output</code>: no, sí, no, sí, no.<br>k=2: 1/2 = 0,50 · k=4: 2/4 = 0,50 → (0,50 + 0,50) / 2</p>
<div class="rag-result"><span class="rag-note">Divide por los relevantes <b>recuperados</b> (2), no por los 3 que existen. Lo que falta lo mide Contextual Recall.</span><span class="rag-num">0,50</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--judge">LLM juez</span></div>
<h4>Contextual Recall</h4>
<p class="rag-q">¿El contexto contiene todo lo que dice la respuesta ideal?</p>
<pre class="rag-formula">CR = frases de expected_output atribuibles al contexto
     / frases de expected_output</pre>
<div class="rag-stmts">
<div class="rag-st"><span class="rag-v y">✓</span><span>(1) middleware basicAuth → chunk 2</span></div>
<div class="rag-st"><span class="rag-v n">✗</span><span>(2) generar usuarios con htpasswd → en ningún chunk</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>(3) asignarlo al router del dashboard → chunk 4</span></div>
</div>
<div class="rag-result"><span class="rag-note">Como Recall@5, pero frase a frase y sin IDs</span><span class="rag-num">0,67</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--judge">LLM juez</span></div>
<h4>Contextual Relevancy</h4>
<p class="rag-q">¿Cuánto del contexto es ruido?</p>
<pre class="rag-formula">CRel = afirmaciones del contexto relevantes al input
       / afirmaciones totales del contexto</pre>
<div class="rag-stmts"><div class="rag-crel"><span class="rag-note">1</span><code>ha/http</code><span><span class="rag-v sm n">✗</span> <span class="rag-v sm n">✗</span></span></div><div class="rag-crel"><span class="rag-note">2</span><code>traefik/basicauth</code><span><span class="rag-v sm y">✓</span> <span class="rag-v sm y">✓</span> <span class="rag-v sm y">✓</span></span></div><div class="rag-crel"><span class="rag-note">3</span><code>immich/proxy</code><span><span class="rag-v sm n">✗</span> <span class="rag-v sm n">✗</span></span></div><div class="rag-crel"><span class="rag-note">4</span><code>traefik/dashboard</code><span><span class="rag-v sm y">✓</span> <span class="rag-v sm y">✓</span> <span class="rag-v sm n">✗</span></span></div><div class="rag-crel"><span class="rag-note">5</span><code>traefik/entrypoints</code><span><span class="rag-v sm n">✗</span> <span class="rag-v sm n">✗</span></span></div></div>
<p class="rag-work">El juez parte cada chunk en afirmaciones: 5 relevantes de 12.</p>
<div class="rag-result"><span class="rag-note">No usa expected_output: solo pregunta y contexto</span><span class="rag-num">0,42</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--gen">Generador</span><span class="rag-tag rag-tag--judge">LLM juez</span></div>
<h4>Answer Relevancy</h4>
<p class="rag-q">¿La respuesta habla de lo que se preguntó?</p>
<pre class="rag-formula">AR = afirmaciones de la respuesta relevantes al input
     / afirmaciones totales de la respuesta</pre>
<div class="rag-stmts">
<div class="rag-st"><span class="rag-v y">✓</span><span>Añade un middleware basicAuth</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>Usuarios en formato htpasswd</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>Contraseña en texto plano</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>Asígnalo al router del dashboard</span></div>
<div class="rag-st"><span class="rag-v n">✗</span><span>Immich se puede publicar detrás de Traefik</span></div>
</div>
<div class="rag-result"><span class="rag-note">«Texto plano» es falso pero relevante: AR no mide si es verdad. Un veredicto «borderline» también cuenta como acierto.</span><span class="rag-num">0,80</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--gen">Generador</span><span class="rag-tag rag-tag--judge">LLM juez</span></div>
<h4>Faithfulness</h4>
<p class="rag-q">¿La respuesta contradice el contexto?</p>
<pre class="rag-formula">F = afirmaciones que no contradicen el contexto
    / afirmaciones totales de la respuesta</pre>
<div class="rag-stmts">
<div class="rag-st"><span class="rag-v y">✓</span><span>basicAuth → lo dice el chunk 2</span></div>
<div class="rag-st"><span class="rag-v b">?</span><span>htpasswd → el contexto no lo menciona (borderline)</span></div>
<div class="rag-st"><span class="rag-v n">✗</span><span>texto plano → el chunk 2 dice «hasheadas»</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>router del dashboard → chunk 4</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>Immich detrás de Traefik → chunk 3</span></div>
</div>
<div class="rag-result"><span class="rag-note">Por defecto «borderline» cuenta como fiel (4/5). Con <code>penalize_ambiguous_claims=True</code> no cuenta (3/5 = 0,60).</span><span class="rag-num">0,80</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--gen">Generador</span><span class="rag-tag rag-tag--judge">LLM juez</span></div>
<h4>G-Eval</h4>
<p class="rag-q">La pregunta la escribo yo.</p>
<pre class="rag-formula">1. Criterio → el juez genera pasos de evaluación
2. Nota 0–10, ponderada por la probabilidad
   (logprobs) de cada token de nota
3. score = (nota − mín) / (máx − mín)</pre>
<p class="rag-work">Criterio: «¿La respuesta es correcta y completa frente a <code>expected_output</code>?». Parámetros: <code>input</code>, <code>actual_output</code>, <code>expected_output</code>.<br>Probabilidad del token de nota: 6 → 0,6 · 5 → 0,3 · 7 → 0,1<br>Nota = 6·0,6 + 5·0,3 + 7·0,1 = 5,8 → 5,8 / 10</p>
<div class="rag-result"><span class="rag-note">Probabilidades inventadas para ilustrar. Si el modelo no devuelve logprobs, usa la nota tal cual.</span><span class="rag-num">0,58</span></div>
</div>
</div>

<div class="rag-panel">
<h4>Resumen del caso</h4>
<div class="rag-rows"><div class="rag-row"><span>MRR</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:50.0%"></i></div><span class="rag-val">0,50</span></div></div><div class="rag-row"><span>nDCG@5</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:49.8%"></i></div><span class="rag-val">0,50</span></div></div><div class="rag-row"><span>Precision@5</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:40.0%"></i></div><span class="rag-val">0,40</span></div></div><div class="rag-row"><span>Recall@5</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:66.7%"></i></div><span class="rag-val">0,67</span></div></div><div class="rag-row"><span>Contextual Precision</span><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:50.0%"></i></div><span class="rag-val">0,50</span></div></div><div class="rag-row"><span>Contextual Recall</span><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:66.7%"></i></div><span class="rag-val">0,67</span></div></div><div class="rag-row"><span>Contextual Relevancy</span><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:41.7%"></i></div><span class="rag-val">0,42</span></div></div><div class="rag-row"><span>Answer Relevancy</span><div class="rag-meter"><div class="rag-bar"><i class="gen" style="width:80.0%"></i></div><span class="rag-val">0,80</span></div></div><div class="rag-row"><span>Faithfulness</span><div class="rag-meter"><div class="rag-bar"><i class="gen" style="width:80.0%"></i></div><span class="rag-val">0,80</span></div></div><div class="rag-row"><span>G-Eval</span><div class="rag-meter"><div class="rag-bar"><i class="gen" style="width:58.0%"></i></div><span class="rag-val">0,58</span></div></div></div>
<p class="rag-note">El retriever trae casi todo pero mal ordenado (MRR 0,50, CP 0,50) y se deja una pieza (Recall 0,67). El generador responde al tema (AR 0,80) pero mete un error que el contexto contradice (Faithfulness 0,80; 0,60 en modo estricto).</p>
</div>

## Cada métrica, explicada

Las fichas de arriba dan la fórmula y el número. Aquí va lo que hace falta para entenderlas: qué pregunta responde cada una, una forma de imaginarla, el cálculo paso a paso con el caso de Traefik, cuándo usarla y en qué trampas es fácil caer.

### MRR · Mean Reciprocal Rank

**Qué responde.** ¿Lo primero bueno que encuentro sale arriba?

**Intuición.** Piensa en alguien que lee los resultados de arriba abajo y para en cuanto encuentra uno que sirve. MRR mide cuánto tiene que bajar. Si el primero ya sirve, nota máxima. Si tiene que bajar al tercero, la nota cae a un tercio.

**Paso a paso.**

1. Para cada pregunta, busca la posición del **primer** chunk relevante. En el caso de Traefik, el primero relevante está en la posición 2 (`traefik/basicauth`).
2. Calcula el rango recíproco: RR = 1 / posición = 1/2 = 0,50. Si no hay ningún relevante en el top-k, RR = 0.
3. Haz la media de RR sobre todas las preguntas. Eso es el MRR.

**Cuándo usarla.** Cuando un solo chunk basta para responder, como en preguntas de dato concreto («¿en qué puerto escucha Immich?»). También es la métrica más clara para comparar retrievers entre sí, como hice con BM25, denso, RRF y re-ranker.

**Errores típicos.**

- Ignora todo lo que hay después del primer acierto. Una lista con relevantes en 1, 2 y 3 y otra con relevante solo en 1 sacan el mismo 1,00.
- No es lineal. Pasar de la posición 1 a la 2 resta 0,50; pasar de la 5 a la 10 resta solo 0,10. Un MRR de 0,50 **no** significa «el primer relevante sale de media en la posición 2».
- Depende de k. Si el relevante está en la posición 11 y k = 10, la pregunta cuenta como 0.

### nDCG@k · Normalized Discounted Cumulative Gain

**Qué responde.** ¿Cuánto se parece mi lista a la lista perfecta, teniendo en cuenta **todos** los relevantes y su orden?

**Intuición.** Cada chunk relevante suma puntos, pero los puntos se «descuentan» cuanto más abajo aparece: un acierto en la posición 1 vale 1, en la posición 5 vale 0,39. Luego se compara esa suma con la que tendría la lista ideal, la que pone todos los relevantes arriba del todo.

**Paso a paso.**

1. Da a cada posición una ganancia: 1 si es relevante, 0 si no (ganancia binaria). Caso Traefik: 0, 1, 0, 1, 0.
2. Divide cada ganancia por log2(posición + 1). Los divisores son: posición 1 → 1; 2 → 1,58; 3 → 2; 4 → 2,32; 5 → 2,58.
3. Suma: DCG = 1/1,58 + 1/2,32 = 0,631 + 0,431 = 1,062.
4. Calcula el mismo número para la lista ideal. Existen 3 relevantes, así que el ideal los pone en 1, 2 y 3: 1 + 0,631 + 0,5 = 2,131.
5. Divide: nDCG = 1,062 / 2,131 = 0,50.

**Cuándo usarla.** Cuando la respuesta necesita **varios** chunks y su orden importa. Por ejemplo, «¿cómo publico Home Assistant por HTTPS detrás de Traefik?» necesita a la vez la página de `trusted_proxies` de Home Assistant y la de routers de Traefik. También cuando etiquetas relevancia graduada (muy útil = 2, algo útil = 1).

**Errores típicos.**

- El ideal debe calcularse con los relevantes que **existen**, no solo con los recuperados. Algunas implementaciones usan solo los recuperados y dan un nDCG inflado. Antes de comparar números de dos librerías, comprueba que usan la misma definición.
- Con un solo relevante por pregunta, nDCG y MRR se mueven casi igual y no aporta mucho más.

### Precision@k

**Qué responde.** De los k chunks que le paso al LLM, ¿qué parte sirve?

**Intuición.** Es la proporción de grano frente a paja en la mochila que le das al LLM.

**Paso a paso.** Cuenta los relevantes del top-k y divide por k. Caso Traefik: 2 relevantes entre 5 → 0,40.

**Cuándo usarla.** Para medir ruido y coste. Cada chunk inútil cuesta tokens y puede distraer al LLM. Si Precision@5 es baja, quizá k es demasiado grande.

**Errores típicos.**

- Tiene techo. Si una pregunta solo tiene 1 documento relevante en todo el corpus, el máximo posible de Precision@5 es 1/5 = 0,20. Esa nota baja no es culpa del retriever.
- No mira el orden: un relevante en la posición 1 o en la 5 cuenta igual.

### Recall@k

**Qué responde.** De todo lo que hace falta para responder, ¿qué parte llega al top-k?

**Intuición.** Es la pregunta de «¿está todo en la mochila?». Si falta una pieza, el LLM no puede usarla, por bueno que sea.

**Paso a paso.** Cuenta los relevantes del top-k y divide por el total de relevantes de esa pregunta en el golden set. Caso Traefik: llegan 2 de los 3 (falta `traefik/htpasswd`) → 0,67.

**Cuándo usarla.** Es el techo de todo el RAG: lo que no se recupera no se puede responder bien, salvo que el LLM lo sepa de memoria, que es justo lo que quieres evitar. Sirve para elegir k: sube k hasta que el recall deje de mejorar.

**Errores típicos.**

- Sube sola si subes k. Con k = 50 el recall es alto, pero el contexto se llena de ruido (mira Precision@k a la vez).
- Necesita conocer **todos** los relevantes. Si el golden set olvidó etiquetar uno, el recall parece peor de lo que es.

### Contextual Precision (DeepEval)

**Qué responde.** ¿Los chunks útiles están arriba, **todos** ellos?

**Intuición.** Es el hermano mayor de MRR. MRR solo mira el primer acierto; Contextual Precision mira cada acierto y le pregunta «¿cuánta basura había por encima de ti?». En recuperación de información se llama *average precision*; DeepEval la calcula con un LLM juez en lugar de IDs.

**Paso a paso.**

1. El juez lee `input`, `expected_output` y cada chunk, y marca cada chunk con sí o no: ¿fue útil para llegar a la respuesta ideal? Caso Traefik: no, sí, no, sí, no.
2. En cada posición marcada con sí, calcula la precisión hasta ahí: aciertos acumulados / posición. Posición 2: 1/2 = 0,50. Posición 4: 2/4 = 0,50.
3. Haz la media de esos valores: (0,50 + 0,50) / 2 = 0,50.

**Cuándo usarla.** Para evaluar el orden, por ejemplo un re-ranker, cuando tienes respuestas ideales pero no IDs etiquetados. El orden importa porque los LLM tienden a aprovechar peor lo que queda en mitad de un contexto largo.

**Errores típicos.**

- Divide por los relevantes **recuperados**, no por los que existen. Si el retriever solo trae 1 relevante y lo pone el primero, saca 1,00 aunque falten otros tres. Léela siempre junto a Contextual Recall.
- Si no llega ningún relevante, vale 0.
- Un chunk «a medias» útil puede recibir sí en una ejecución y no en otra. Con pocas preguntas, ese ruido del juez pesa.

### Contextual Recall (DeepEval)

**Qué responde.** ¿El contexto contiene todo lo que dice la respuesta ideal?

**Intuición.** Coges la respuesta ideal, la lees frase a frase y para cada frase te preguntas: «¿de qué chunk he podido sacar esto?». Si alguna frase no sale de ningún chunk, al contexto le falta algo.

**Paso a paso.**

1. El juez divide `expected_output` en frases. Caso Traefik: (1) basicAuth, (2) htpasswd, (3) router del dashboard.
2. Para cada frase decide si se puede atribuir a algún chunk: (1) sí, chunk 2; (2) no; (3) sí, chunk 4.
3. Frases atribuibles / total = 2/3 = 0,67.

**Cuándo usarla.** Es el Recall@k de quien no tiene IDs etiquetados. Muy útil al cambiar el chunking: si cortas mal un documento, la frase clave queda partida y deja de ser atribuible.

**Errores típicos.**

- Depende de la calidad de `expected_output`. Si la respuesta ideal incluye algo que sabes tú pero no está en ningún documento del corpus, la métrica culpa al retriever injustamente.
- Una frase larga que mezcla dos hechos se juzga entera: si solo uno está en el contexto, el veredicto puede salir en cualquier sentido.

### Contextual Relevancy (DeepEval)

**Qué responde.** ¿Qué parte del texto que recibe el LLM tiene que ver con la pregunta?

**Intuición.** Es Precision@k a nivel de frase. No pregunta si el chunk sirve entero, sino qué proporción de lo que dice viene al caso.

**Paso a paso.**

1. El juez parte cada chunk en afirmaciones. Caso Traefik: 2 + 3 + 2 + 3 + 2 = 12 afirmaciones.
2. Marca cada afirmación como relevante o no para `input`. Salen 5 relevantes: 3 del chunk de basicAuth y 2 del de dashboard.
3. Relevantes / total, juntando todos los chunks: 5/12 = 0,42.

**Cuándo usarla.** Para ajustar el tamaño de chunk y k: chunks grandes arrastran muchas frases que no vienen al caso. Como no necesita `expected_output`, se puede calcular sobre preguntas reales en producción.

**Errores típicos.**

- Un chunk útil pero largo baja la nota aunque el retriever haya acertado.
- Suele salir baja incluso en sistemas buenos. Compárala con tu propia línea base, no con un valor absoluto.

### Answer Relevancy (DeepEval)

**Qué responde.** ¿La respuesta contesta a lo que pregunté, o se va por las ramas?

**Intuición.** Imagina que subrayas cada frase de la respuesta y te preguntas «¿esto responde a mi pregunta?». La nota es la parte subrayada.

**Paso a paso.**

1. El juez parte `actual_output` en afirmaciones. Caso Traefik: 5.
2. Marca cada una como sí, no o borderline (dudosa). Sí: basicAuth, htpasswd, texto plano, router. No: lo de Immich.
3. (Sí + borderline) / total = 4/5 = 0,80.

**Cuándo usarla.** Para detectar respuestas que divagan o rellenan. No necesita contexto ni respuesta ideal, así que también vale para producción.

**Errores típicos.**

- No mide si es verdad. «Puedes escribir la contraseña en texto plano» es falso y peligroso, pero está en tema, así que cuenta como relevante. Para la verdad está Faithfulness.
- Las aclaraciones útiles («ten en cuenta que…») suelen salir borderline y aprueban.

### Faithfulness (DeepEval)

**Qué responde.** ¿La respuesta dice algo que el contexto contradice?

**Intuición.** Es el detector de alucinaciones **respecto al contexto**. El juez hace de verificador: coge cada afirmación de la respuesta y la contrasta con lo que dicen los chunks.

**Paso a paso.**

1. El juez extrae las «verdades» del `retrieval_context` (por ejemplo, «las contraseñas van hasheadas»).
2. Extrae las afirmaciones de `actual_output`. Caso Traefik: 5.
3. Para cada afirmación da un veredicto: **sí** (concuerda), **no** (lo contradice) o **borderline** (el contexto no dice nada). Aquí: basicAuth sí, htpasswd borderline, texto plano **no**, router sí, Immich sí.
4. Por defecto aprueban sí y borderline: 4/5 = 0,80. Con `penalize_ambiguous_claims=True` solo aprueba sí: 3/5 = 0,60.

**Cuándo usarla.** Es la métrica clave del generador en un RAG. Si el retriever mejora y Faithfulness no sube, el modelo no está usando el contexto.

**Errores típicos.**

- En modo por defecto solo castiga contradicciones, no lo que el modelo se inventa sin que el contexto lo mencione. «Immich usa el puerto 2283» pasaría como borderline aunque no esté en ningún chunk. Si quieres castigar lo no respaldado, activa `penalize_ambiguous_claims=True`.
- Fiel no es lo mismo que correcto. Si el chunk recuperado está desactualizado, una respuesta fiel también lo estará.

### G-Eval (DeepEval)

**Qué responde.** Lo que tú le pidas.

**Intuición.** Es un profesor que corrige con tu rúbrica. Tú escribes el criterio y el LLM pone una nota del 0 al 10.

**Paso a paso.**

1. Escribes un `criteria` en lenguaje natural, o directamente la lista de `evaluation_steps`.
2. Si solo diste el criterio, el juez genera los pasos de evaluación.
3. Eliges qué campos lee con `evaluation_params` (por ejemplo `input`, `actual_output` y `expected_output`) y el juez pone una nota de 0 a 10.
4. Si el proveedor devuelve logprobs, la nota no es el número que escribió sino la media ponderada por la probabilidad de cada número. Caso Traefik (probabilidades inventadas): 6 con 0,6, 5 con 0,3, 7 con 0,1 → 5,8.
5. Normaliza a 0–1: 5,8 / 10 = 0,58.

**Cuándo usarla.** Cuando ninguna métrica estándar mide lo que te importa: que la respuesta sea correcta frente a la ideal, que cite el documento de origen, que responda en español o que dé el comando `docker compose` exacto.

**Parámetros.** Los que usa el curso (sección 5), más los que conviene conocer:

| Parámetro | Qué es | Ejemplo / valor por defecto |
| --- | --- | --- |
| `name` | Nombre de la métrica en los informes | `"Correctness"` |
| `criteria` | Qué compruebas, en una frase. Si lo das, el juez genera los pasos | «¿La respuesta transmite la misma información factual que la esperada? Diferencias de redacción sí; hechos erróneos no» |
| `evaluation_steps` | Alternativa a `criteria`: tú escribes los pasos. Da notas más estables entre ejecuciones | `["Compara los hechos de actual_output con expected_output", "Penaliza los hechos que falten o se contradigan"]` |
| `evaluation_params` | Qué campos del caso de prueba lee el juez (`SingleTurnParams`) | `INPUT`, `ACTUAL_OUTPUT`, `EXPECTED_OUTPUT`; para fidelidad, `RETRIEVAL_CONTEXT` |
| `threshold` | Nota mínima para aprobar. Aprueba si `score >= threshold` | Por defecto 0,5. El curso usa 0,8 para corrección |
| `model` | El LLM juez | `OpenAIModel(model="gpt-6-luna")` |
| `strict_mode` | Pone el umbral a 1: o perfecto o suspende | `False` |
| `rubric` | Opcional: qué significa cada tramo de nota | `0–3` incorrecta, `4–7` parcial, `8–10` correcta |

```python
correctness = GEval(
    name="Correctness",
    criteria="Does the actual output convey the same facts as the expected output? Wording may differ; wrong or missing facts may not.",
    evaluation_params=[
        SingleTurnParams.INPUT,
        SingleTurnParams.ACTUAL_OUTPUT,
        SingleTurnParams.EXPECTED_OUTPUT,
    ],
    threshold=0.8,
    model=OpenAIModel(model="gpt-6-luna"),
)
```

El caso de prueba necesita `expected_output`: en P1 es el campo `answer` del golden set.

**Lo que aprendí en el curso.**

- DeepEval no trae una métrica de corrección ya hecha. Answer Relevancy da buena nota a «la capital de la India es Bombay» porque está en tema. La corrección se construye con G-Eval.
- La lección titulada «custom Faithfulness» construye en realidad Correctness (compara con `expected_output`). Faithfulness compara con `retrieval_context`.
- En la demo, una nota de 0,80 con umbral 0,80 suspendió. En el código de 4.3.6 la regla es `score >= threshold`, así que lo más probable es que la nota real fuera 0,7999… y se mostrara redondeada. Conviene no poner el umbral justo en un valor redondo que el juez da a menudo.
- `gpt-6-luna` no devuelve logprobs, así que con él la nota es la que escribe el juez (pasos de 0,1) y es más ruidosa.

**Errores típicos.**

- Un criterio vago da notas inestables. Fija los `evaluation_steps` para que la métrica sea reproducible entre ejecuciones.
- Los jueces tienden a premiar respuestas largas y bien redactadas aunque no sean mejores.
- Sin logprobs la nota es un entero y es más ruidosa.

### Cómo leerlas por parejas

Ninguna métrica sola cuenta la historia completa. Las parejas útiles son:

- **Contextual Recall + Contextual Precision**: si está todo lo necesario y si está arriba. Una CP alta con CR baja significa «lo poco que trae lo ordena bien».
- **Recall@k + Precision@k**: cuánto de lo necesario llega frente a cuánto ruido viene con ello. Al subir k, la primera sube y la segunda baja.
- **Faithfulness + Answer Relevancy**: si la respuesta es fiel al contexto y si responde a lo preguntado. En el caso de Traefik, AR 0,80 con Faithfulness 0,60 (modo estricto) dice: está en tema, pero mete cosas que el contexto no respalda.

## Lo que me enseñaron los ejercicios de P1

Los apuntes dicen qué mide cada métrica. Los ejercicios del curso de DeepEval sobre mi propio corpus (diciembre de 2026, juez `gpt-6-luna`) enseñaron dónde falla cada una. Cuatro lecciones:

<div class="rag-grid">
<div class="rag-panel">
<h4>1 · Relevante no es correcto</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>A · completa<br><span class="rag-note">Answer Relevancy</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div class="rag-row rag-row--wide"><span>A · completa<br><span class="rag-note">G-Eval Correctness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div class="rag-row rag-row--wide"><span>B · sin deprecación<br><span class="rag-note">Answer Relevancy</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div class="rag-row rag-row--wide"><span>B · sin deprecación<br><span class="rag-note">G-Eval Correctness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:60.0%"></i></div><span class="rag-val">0,60</span></div></div><div class="rag-row rag-row--wide"><span>C · fuera de tema<br><span class="rag-note">Answer Relevancy</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div class="rag-row rag-row--wide"><span>C · fuera de tema<br><span class="rag-note">G-Eval Correctness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:10.0%"></i></div><span class="rag-val">0,10</span></div></div></div>
<p class="rag-note">Pregunta q001, mismo juez. Answer Relevancy da 1,00 incluso a una respuesta que no contesta (y se inventa el motivo). G-Eval contra la respuesta ideal sí separa las tres. El fallo era la métrica, no el modelo.</p>
</div>
<div class="rag-panel">
<h4>2 · El documento acierta, el chunk no</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>q027<br><span class="rag-note">chunk de RRF</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0,00</span></div></div><div class="rag-row rag-row--wide"><span>q027<br><span class="rag-note">chunk con la evidencia</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div class="rag-row rag-row--wide"><span>q032<br><span class="rag-note">chunk de RRF</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0,00</span></div></div><div class="rag-row rag-row--wide"><span>q032<br><span class="rag-note">chunk con la evidencia</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div class="rag-row rag-row--wide"><span>q083<br><span class="rag-note">chunk de RRF</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0,00</span></div></div><div class="rag-row rag-row--wide"><span>q083<br><span class="rag-note">chunk con la evidencia</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div></div>
<p class="rag-note">Contextual Recall. En 3 de 6 preguntas el documento correcto ya estaba en el top 5, pero con el chunk equivocado (en q083, la introducción). Cambiando solo el chunk, las 6 llegan a 1,00. MRR no lo ve: q083 tiene MRR 1.</p>
</div>
<div class="rag-panel">
<h4>3 · El juez razona bien pero puntúa igual</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>q001<br><span class="rag-note">mi etiqueta: mal</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:80.0%"></i></div><span class="rag-val">0,80</span></div></div><div class="rag-row rag-row--wide"><span>q002<br><span class="rag-note">mi etiqueta: mal</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:80.0%"></i></div><span class="rag-val">0,80</span></div></div><div class="rag-row rag-row--wide"><span>q004<br><span class="rag-note">mi etiqueta: bien</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:80.0%"></i></div><span class="rag-val">0,80</span></div></div><div class="rag-row rag-row--wide"><span>q003<br><span class="rag-note">mi etiqueta: mal</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0,00</span></div></div></div>
<p class="rag-note">G-Eval Correctness frente a mis 10 etiquetas: 8/10 de acuerdo. Sus motivos sí ven lo que falta en q001 y q002, pero les da el mismo 0,80 que a q004, que está bien. Ningún umbral separa los tres. Calibrar = mirar motivos y escala, no solo contar aciertos.</p>
</div>
<div class="rag-panel">
<h4>4 · Faithfulness no ve lo inventado</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>q019 · 45 días<br><span class="rag-note">Faithfulness integrada</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0,00</span></div></div><div class="rag-row rag-row--wide"><span>q019 · 45 días<br><span class="rag-note">G-Eval Faithfulness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:10.0%"></i></div><span class="rag-val">0,10</span></div></div><div class="rag-row rag-row--wide"><span>q022 · sessionAffinity<br><span class="rag-note">Faithfulness integrada</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1,00</span></div></div><div class="rag-row rag-row--wide"><span>q022 · sessionAffinity<br><span class="rag-note">G-Eval Faithfulness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:40.0%"></i></div><span class="rag-val">0,40</span></div></div></div>
<p class="rag-note">Dos mentiras plantadas en respuestas correctas. La métrica integrada caza la que <b>contradice</b> el contexto (30 frente a 45 días) pero no la opción inventada: como nada la contradice, cuenta como «dudosa» y por defecto pasa. G-Eval caza las dos.</p>
</div>
</div>

**Reglas que me quedo.**

- Answer Relevancy solo sirve junto a una métrica de corrección.
- Antes de culpar al retriever, mirar qué **chunk** llegó, no solo qué documento.
- Un juez se calibra contra etiquetas propias y leyendo sus motivos. Con 10 casos es un ensayo, no una validación.
- Para alucinaciones, la Faithfulness integrada necesita `penalize_ambiguous_claims=True` o un G-Eval propio.
- El golden set también se equivoca: a q002 y q083 les faltaban documentos relevantes.
- Ante una respuesta mala: primero el documento, luego el chunk, luego la generación.
- Un cambio diseñado con unas preguntas se confirma con otras que no se usaron.
- Las preguntas sintéticas sirven para las identifier; las semantic las escribo yo.

## Lo que añadieron los ejercicios 7 y 8

El ejercicio 7 pasó de 20 a 100 preguntas del golden set y probó 3 chunks por documento; el 8 comparó preguntas sintéticas con las mías (24-12-2026, mismo juez). Cuatro esquemas más:

<h4>5 · Dónde falla un RAG: tres preguntas en orden</h4>

<div class="rag-diag">
<div class="rag-drow rag-drow--head"><span>Pregunta</span><span>Si la respuesta es no</span><span>Ejemplo en P1</span></div>
<div class="rag-drow"><span class="ret">¿Está el documento en el top 5?</span><span>Falla la búsqueda: híbrida, re-ranker, más profundidad</span><span>q068: el documento no está ni en el top 20</span></div>
<div class="rag-drow"><span class="ret">¿Está el chunk con la respuesta?</span><span>Falla la selección de chunks: más chunks por documento, otro troceado</span><span>q083 con 1 chunk: llega la introducción del documento correcto</span></div>
<div class="rag-drow"><span class="gen">Está todo y aun así responde mal</span><span>Falla la generación: prompt, modelo o juez</span><span>q027: el contexto menciona la redirección y responde «I don't know»</span></div>
</div>

<p class="rag-note">Contextual Recall y Faithfulness separan los dos últimos casos; MRR solo ve el primero. Sigue el orden: arreglar la generación no sirve si el dato no llega.</p>

<div class="rag-grid">
<div class="rag-panel">
<h4>6 · De 1 a 3 chunks por documento</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>Home Assistant<br><span class="rag-note">1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:80.0%"></i></div><span class="rag-val">0,80</span></div></div><div class="rag-row rag-row--wide"><span>Home Assistant<br><span class="rag-note">3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:98.0%"></i></div><span class="rag-val">0,98</span></div></div><div class="rag-row rag-row--wide"><span>Immich<br><span class="rag-note">1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:73.0%"></i></div><span class="rag-val">0,73</span></div></div><div class="rag-row rag-row--wide"><span>Immich<br><span class="rag-note">3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:86.0%"></i></div><span class="rag-val">0,86</span></div></div><div class="rag-row rag-row--wide"><span>Traefik<br><span class="rag-note">1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:87.0%"></i></div><span class="rag-val">0,87</span></div></div><div class="rag-row rag-row--wide"><span>Traefik<br><span class="rag-note">3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:93.0%"></i></div><span class="rag-val">0,93</span></div></div><div class="rag-row rag-row--wide"><span>Las 80<br><span class="rag-note">1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:78.0%"></i></div><span class="rag-val">0,78</span></div></div><div class="rag-row rag-row--wide"><span>Las 80<br><span class="rag-note">3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:93.0%"></i></div><span class="rag-val">0,93</span></div></div></div>
<p class="rag-note">Contextual Recall en las 80 preguntas no usadas al diseñar el cambio. Es la solución al panel 2: aprobadas de 63 a 74, sube en los tres corpus y ninguna pasa de aprobar a suspender. Coste: el doble de tokens por respuesta. Ahora es el valor por defecto de P1.</p>
</div>
<div class="rag-panel">
<h4>7 · Validar con preguntas no usadas</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>20 de diseño<br><span class="rag-note">identifier · 1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:80.0%"></i></div><span class="rag-val">0,80</span></div></div><div class="rag-row rag-row--wide"><span>20 de diseño<br><span class="rag-note">semantic · 1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:55.0%"></i></div><span class="rag-val">0,55</span></div></div><div class="rag-row rag-row--wide"><span>80 no usadas<br><span class="rag-note">identifier · 1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:78.0%"></i></div><span class="rag-val">0,78</span></div></div><div class="rag-row rag-row--wide"><span>80 no usadas<br><span class="rag-note">semantic · 1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:79.0%"></i></div><span class="rag-val">0,79</span></div></div><div class="rag-row rag-row--wide"><span>80 no usadas<br><span class="rag-note">identifier · 3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:96.0%"></i></div><span class="rag-val">0,96</span></div></div><div class="rag-row rag-row--wide"><span>80 no usadas<br><span class="rag-note">semantic · 3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:89.0%"></i></div><span class="rag-val">0,89</span></div></div></div>
<p class="rag-note">Contextual Recall por tipo. Con 20 preguntas las semantic parecían mucho peores; en las 80 con 1 chunk la diferencia desaparece (0,78 y 0,79). Con 3 chunks vuelve una pequeña (0,96 y 0,89). Con 20 casos importa más cuáles eliges que el tipo.</p>
</div>
<div class="rag-panel">
<h4>8 · Qué preguntas sabe escribir un LLM</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>keep<br><span class="rag-note">útil y correcta</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:40.0%"></i></div><span class="rag-val">4/10</span></div></div><div class="rag-row rag-row--wide"><span>duplicate<br><span class="rag-note">ya la tenía</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:20.0%"></i></div><span class="rag-val">2/10</span></div></div><div class="rag-row rag-row--wide"><span>discard<br><span class="rag-note">vaga o errónea</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:40.0%"></i></div><span class="rag-val">4/10</span></div></div><div class="rag-row rag-row--wide"><span>keep · texto ya cubierto<br><span class="rag-note">3 de 6</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:50.0%"></i></div><span class="rag-val">3/6</span></div></div><div class="rag-row rag-row--wide"><span>keep · texto sin preguntas<br><span class="rag-note">1 de 4</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:25.0%"></i></div><span class="rag-val">1/4</span></div></div></div>
<p class="rag-note">10 preguntas sintéticas de 3 documentos de Traefik, un solo modelo: orienta, no demuestra. Escribe bien las de dato concreto (identifier). Ninguna suena a un usuario que cuenta su problema, como q021 o q033, y juntar dos preguntas en una es habitual. Para el vault: uso mixto, con modelo local.</p>
</div>
</div>

## Qué tocar cuando una baja

<div class="rag-diag">
<div class="rag-drow rag-drow--head"><span>Baja</span><span>Significa</span><span>Palanca típica</span></div>
<div class="rag-drow"><span class="ret">Recall@k / Ctx. Recall</span><span>La información no llega al top-k</span><span>Subir k, búsqueda híbrida (RRF), mejor chunking o embeddings</span></div>
<div class="rag-drow"><span class="ret">MRR / nDCG / Ctx. Precision</span><span>Llega, pero mal ordenada</span><span>Re-ranker (mi salto de 0,818 a 0,925)</span></div>
<div class="rag-drow"><span class="ret">Precision@k / Ctx. Relevancy</span><span>Mucho ruido en el contexto</span><span>Bajar k, cortar por la puntuación del re-ranker, chunks más pequeños</span></div>
<div class="rag-drow"><span class="gen">Faithfulness</span><span>El generador inventa o contradice</span><span>Prompt «responde solo con el contexto», pedir citas, otro modelo</span></div>
<div class="rag-drow"><span class="gen">Answer Relevancy</span><span>La respuesta se va del tema</span><span>Prompt más acotado, quitar contexto irrelevante</span></div>
<div class="rag-drow"><span class="gen">G-Eval</span><span>Falla mi criterio propio</span><span>Depende del criterio: corrección, tono, formato, citas</span></div>
</div>

## Fuentes

- «Lo que añadieron los ejercicios 7 y 8»: ejercicios 7 y 8, ejecutados el 24-12-2026 (`ex07_dataset.py --set holdout` y `ex08_synthetic.py`). Los ejemplos del panel 5 salen de los ejercicios 4 y 7 y del re-ranker (q068).
- «Lo que me enseñaron los ejercicios de P1»: ejercicios 1 a 6 del curso de DeepEval, ejecutados entre el 30-11 y el 05-12-2026 (código en `ai-engineering-lab`, carpeta `projects/p1-rag-evals-lab/exercises`).
- Fórmulas de DeepEval comprobadas en el código fuente de `deepeval` 4.3.6 (PyPI, 29-11-2026): el método `_calculate_score` de cada métrica y `calculate_weighted_summed_score` de G-Eval. Umbral de aprobado por defecto: 0,5.
- MRR, nDCG, Precision@k y Recall@k: definiciones estándar de recuperación de información, con ganancia binaria en nDCG.
- Números de «Mis números de P1»: mis ejecuciones del 23 y el 27-11-2026. El caso de «Una pregunta, todas las métricas» es ilustrativo.
