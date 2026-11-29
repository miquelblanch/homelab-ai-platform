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

Caso **ilustrativo** construido con temas de mi corpus (no sale del golden set real). Todos los cálculos usan este caso con k = 5.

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

- Fórmulas de DeepEval comprobadas en el código fuente de `deepeval` 4.3.6 (PyPI, 29-11-2026): el método `_calculate_score` de cada métrica y `calculate_weighted_summed_score` de G-Eval. Umbral de aprobado por defecto: 0,5.
- MRR, nDCG, Precision@k y Recall@k: definiciones estándar de recuperación de información, con ganancia binaria en nDCG.
- Números de «Mis números de P1»: mis ejecuciones del 23 y el 27-11-2026. El caso de «Una pregunta, todas las métricas» es ilustrativo.
