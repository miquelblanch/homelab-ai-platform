---
title: RAG evaluation metrics
description: Where each RAG metric looks, what it needs, whether it is deterministic or an LLM judge, and what it scores on one homelab question.
hide:
  - navigation
---

# RAG evaluation metrics

Where each metric looks, what it needs, whether a formula or an LLM judge computes it, and what it would score on one question from my Traefik, Immich and Home Assistant corpus. I made it while studying DeepEval for [P1](../progreso.md): I was already measuring MRR, and wanted to see at a glance how it differs from Contextual Precision and the rest.

<div class="rag-legend">
<span><span class="rag-tag rag-tag--ret">Retriever</span> scores which chunks come back</span>
<span><span class="rag-tag rag-tag--gen">Generator</span> scores the answer</span>
<span><span class="rag-tag rag-tag--det">Deterministic</span> a formula, always the same result</span>
<span><span class="rag-tag rag-tag--judge">LLM judge</span> an LLM gives verdicts, then they are counted</span>
</div>

## The map

Each metric hangs off one stage of the pipeline. Retriever metrics look at the chunk list; generator metrics look at the answer. Below, what the golden set provides.

<div class="rag-scroll">
<svg class="rag-svg" viewBox="0 0 920 360" role="img" aria-label="RAG pipeline with its retriever and generator metrics">
<defs><marker id="rag-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>
<rect class="grp-ret" x="176" y="14" width="352" height="112" rx="10"/>
<text class="t-ret b" x="190" y="34" style="font-size:12px">SCORE THE RETRIEVER</text>
<rect class="chip-det" x="190" y="44" width="56" height="26" rx="3"/><text class="b" x="218" y="61" text-anchor="middle" style="font-size:12px">MRR</text>
<rect class="chip-det" x="252" y="44" width="72" height="26" rx="3"/><text class="b" x="288" y="61" text-anchor="middle" style="font-size:12px">nDCG@k</text>
<rect class="chip-det" x="330" y="44" width="92" height="26" rx="3"/><text class="b" x="376" y="61" text-anchor="middle" style="font-size:12px">Precision@k</text>
<rect class="chip-det" x="428" y="44" width="86" height="26" rx="3"/><text class="b" x="471" y="61" text-anchor="middle" style="font-size:12px">Recall@k</text>
<rect class="chip-judge" x="190" y="82" width="104" height="28" rx="14"/><text class="t-judge b" x="242" y="100" text-anchor="middle" style="font-size:11px">Ctx. Precision</text>
<rect class="chip-judge" x="300" y="82" width="96" height="28" rx="14"/><text class="t-judge b" x="348" y="100" text-anchor="middle" style="font-size:11px">Ctx. Recall</text>
<rect class="chip-judge" x="402" y="82" width="112" height="28" rx="14"/><text class="t-judge b" x="458" y="100" text-anchor="middle" style="font-size:11px">Ctx. Relevancy</text>
<rect class="grp-gen" x="556" y="14" width="352" height="112" rx="10"/>
<text class="t-gen b" x="570" y="34" style="font-size:12px">SCORE THE GENERATOR</text>
<text class="t-muted" x="570" y="62" style="font-size:12px">No useful deterministic metrics here</text>
<rect class="chip-judge" x="570" y="82" width="114" height="28" rx="14"/><text class="t-judge b" x="627" y="100" text-anchor="middle" style="font-size:11px">Answer Relevancy</text>
<rect class="chip-judge" x="690" y="82" width="96" height="28" rx="14"/><text class="t-judge b" x="738" y="100" text-anchor="middle" style="font-size:11px">Faithfulness</text>
<rect class="chip-judge" x="792" y="82" width="102" height="28" rx="14"/><text class="t-judge b" x="843" y="100" text-anchor="middle" style="font-size:11px">G-Eval*</text>
<path class="link-ret" d="M260 126 V158"/><path class="link-ret" d="M445 126 V158"/><path class="link-gen" d="M825 126 V158"/>
<rect class="stage" x="12" y="160" width="130" height="76" rx="10"/>
<text class="b" x="77" y="190" text-anchor="middle">Question</text><text class="t-muted t-mono" x="77" y="212" text-anchor="middle" style="font-size:11.5px">input</text>
<rect class="stage-ret" x="186" y="160" width="150" height="76" rx="10"/>
<text class="t-ret b" x="261" y="190" text-anchor="middle">Retriever</text><text class="t-muted" x="261" y="212" text-anchor="middle" style="font-size:11px">BM25 · dense · RRF</text>
<rect class="stage-ret" x="370" y="160" width="150" height="76" rx="10"/>
<text class="t-ret b" x="445" y="190" text-anchor="middle">Top-k chunks</text><text class="t-muted t-mono" x="445" y="212" text-anchor="middle" style="font-size:11.5px">retrieval_context</text>
<rect class="stage-gen" x="566" y="160" width="150" height="76" rx="10"/>
<text class="t-gen b" x="641" y="190" text-anchor="middle">Generator</text><text class="t-muted" x="641" y="212" text-anchor="middle" style="font-size:11.5px">LLM + prompt</text>
<rect class="stage-gen" x="750" y="160" width="150" height="76" rx="10"/>
<text class="t-gen b" x="825" y="190" text-anchor="middle">Answer</text><text class="t-muted t-mono" x="825" y="212" text-anchor="middle" style="font-size:11.5px">actual_output</text>
<path class="arrow" d="M142 198 H182" marker-end="url(#rag-ar)"/><path class="arrow" d="M336 198 H366" marker-end="url(#rag-ar)"/><path class="arrow" d="M520 198 H562" marker-end="url(#rag-ar)"/><path class="arrow" d="M716 198 H746" marker-end="url(#rag-ar)"/>
<rect class="golden" x="186" y="276" width="530" height="70" rx="10"/>
<text class="b" x="202" y="300" style="font-size:12px">GOLDEN SET (100 questions in P1)</text>
<text class="t-muted" x="202" y="322" style="font-size:12px"><tspan class="t-mono" style="fill:var(--rag-fg)">relevant IDs</tspan> → MRR, nDCG, P@k, R@k</text>
<text class="t-muted" x="202" y="338" style="font-size:12px"><tspan class="t-mono" style="fill:var(--rag-fg)">expected_output</tspan> → Ctx. Precision, Ctx. Recall (and G-Eval if asked)</text>
<text class="t-muted" x="736" y="300" style="font-size:11px">* G-Eval measures what</text>
<text class="t-muted" x="736" y="316" style="font-size:11px">you define; usually</text>
<text class="t-muted" x="736" y="332" style="font-size:11px">applied to the answer.</text>
</svg>
</div>

## What each one needs

● required · ○ configurable · · not used. Columns are DeepEval's `LLMTestCase` fields, plus the golden set's relevant document IDs.

<div class="rag-scroll">
<table class="rag-matrix">
<thead><tr><th>Metric</th><th>Type</th><th>input</th><th>expected_<wbr>output</th><th>retrieval_<wbr>context</th><th>actual_<wbr>output</th><th>Relevant IDs</th><th>Answers</th></tr></thead>
<tbody>
<tr class="grp grp-ret"><td colspan="8">Retriever · deterministic (the ones I already compute in P1)</td></tr>
<tr><td><b>MRR</b></td><td><span class="rag-tag rag-tag--det">Deterministic</span></td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td>At what position does the <b>first</b> relevant chunk appear?</td></tr>
<tr><td><b>nDCG@k</b></td><td><span class="rag-tag rag-tag--det">Deterministic</span></td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td>Are <b>all</b> relevant chunks near the top, compared with the ideal order?</td></tr>
<tr><td><b>Precision@k</b></td><td><span class="rag-tag rag-tag--det">Deterministic</span></td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td>Of the k I return, how many are useful?</td></tr>
<tr><td><b>Recall@k</b></td><td><span class="rag-tag rag-tag--det">Deterministic</span></td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td>Of the relevant ones that exist, how many are in the top k?</td></tr>
<tr class="grp grp-ret"><td colspan="8">Retriever · DeepEval with an LLM judge</td></tr>
<tr><td><b>Contextual Precision</b></td><td><span class="rag-tag rag-tag--judge">LLM judge</span></td><td class="c">●</td><td class="c">●</td><td class="c">●</td><td class="c nn">·</td><td class="c nn">·</td><td>Are the useful chunks <b>on top</b>? (position-weighted)</td></tr>
<tr><td><b>Contextual Recall</b></td><td><span class="rag-tag rag-tag--judge">LLM judge</span></td><td class="c">●</td><td class="c">●</td><td class="c">●</td><td class="c nn">·</td><td class="c nn">·</td><td>Does the context contain everything the ideal answer says?</td></tr>
<tr><td><b>Contextual Relevancy</b></td><td><span class="rag-tag rag-tag--judge">LLM judge</span></td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td class="c nn">·</td><td>How much of the context is noise for this question?</td></tr>
<tr class="grp grp-gen"><td colspan="8">Generator · DeepEval with an LLM judge</td></tr>
<tr><td><b>Answer Relevancy</b></td><td><span class="rag-tag rag-tag--judge">LLM judge</span></td><td class="c">●</td><td class="c nn">·</td><td class="c nn">·</td><td class="c">●</td><td class="c nn">·</td><td>Does the answer address what was asked?</td></tr>
<tr><td><b>Faithfulness</b></td><td><span class="rag-tag rag-tag--judge">LLM judge</span></td><td class="c">●</td><td class="c nn">·</td><td class="c">●</td><td class="c">●</td><td class="c nn">·</td><td>Does the answer contradict the context? (hallucination)</td></tr>
<tr><td><b>G-Eval</b></td><td><span class="rag-tag rag-tag--judge">LLM judge</span></td><td class="c opt">○</td><td class="c opt">○</td><td class="c opt">○</td><td class="c opt">○</td><td class="c nn">·</td><td>Whatever I write as the criterion (e.g. “is it correct against the ideal answer?”)</td></tr>
</tbody>
</table>
</div>

Deterministic metrics need to know **which documents** are relevant. DeepEval's need **text** (the ideal answer) and a judge to decide: they cost more, run slower and are somewhat noisy, but need no labelled IDs.

## My P1 numbers

Mean MRR over the golden set's 100 questions.

<div class="rag-grid">
<div class="rag-panel">
<h4>From BM25 to the reranker</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>Keyword<br><span class="rag-note">BM25</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:67.9%;opacity:0.45"></i></div><span class="rag-val">0.679</span></div></div><div class="rag-row rag-row--wide"><span>Semantic<br><span class="rag-note">dense</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:74.5%;opacity:0.6"></i></div><span class="rag-val">0.745</span></div></div><div class="rag-row rag-row--wide"><span>Hybrid<br><span class="rag-note">RRF</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:81.8%;opacity:0.78"></i></div><span class="rag-val">0.818</span></div></div><div class="rag-row rag-row--wide"><span>RRF + reranker<br><span class="rag-note">LLM listwise</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:92.5%;opacity:1"></i></div><span class="rag-val">0.925</span></div></div></div>
<p class="rag-note">MRR is the mean of 1/position of the first relevant chunk. At 0.925, the first chunk is already good for almost every question.</p>
</div>
<div class="rag-panel">
<h4>What each position is worth in MRR</h4>
<div class="rag-rows"><div class="rag-row"><span>position 1</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div class="rag-row"><span>position 2</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:50.0%"></i></div><span class="rag-val">0.50</span></div></div><div class="rag-row"><span>position 3</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:33.3%"></i></div><span class="rag-val">0.33</span></div></div><div class="rag-row"><span>position 4</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:25.0%"></i></div><span class="rag-val">0.25</span></div></div><div class="rag-row"><span>position 5</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:20.0%"></i></div><span class="rag-val">0.20</span></div></div><div class="rag-row"><span>position 10</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:10.0%"></i></div><span class="rag-val">0.10</span></div></div></div>
<p class="rag-note">Dropping from position 1 to 2 costs half a question; from 5 to 10 barely changes anything. That is why a reranker, which lifts the good chunk to first place, moves MRR so much.</p>
</div>
</div>

## MRR versus Contextual Precision

MRR only sees the first hit. Contextual Precision sees all of them.

<div class="rag-panel">
<div class="rag-cmp"><div class="h">Top 3 (✓ relevant)</div><div class="h">MRR</div><div class="h">Contextual Precision</div><div class="rag-strip"><span class="rag-chk y" title="relevant">1</span><span class="rag-chk y" title="relevant">2</span><span class="rag-chk n" title="not relevant">3</span></div><div><div class="rag-meter"><div class="rag-bar"><i class="muted" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div class="rag-strip"><span class="rag-chk y" title="relevant">1</span><span class="rag-chk n" title="not relevant">2</span><span class="rag-chk y" title="relevant">3</span></div><div><div class="rag-meter"><div class="rag-bar"><i class="muted" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:83.3%"></i></div><span class="rag-val">0.83</span></div></div><div class="rag-strip"><span class="rag-chk n" title="not relevant">1</span><span class="rag-chk y" title="relevant">2</span><span class="rag-chk y" title="relevant">3</span></div><div><div class="rag-meter"><div class="rag-bar"><i class="muted" style="width:50.0%"></i></div><span class="rag-val">0.50</span></div></div><div><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:58.3%"></i></div><span class="rag-val">0.58</span></div></div><div class="rag-strip"><span class="rag-chk n" title="not relevant">1</span><span class="rag-chk n" title="not relevant">2</span><span class="rag-chk y" title="relevant">3</span></div><div><div class="rag-meter"><div class="rag-bar"><i class="muted" style="width:33.3%"></i></div><span class="rag-val">0.33</span></div></div><div><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:33.3%"></i></div><span class="rag-val">0.33</span></div></div></div>
<p class="rag-note">In the second row MRR stays at 1.00 even though the second useful chunk dropped to position 3; Contextual Precision notices (0.83). DeepEval's formula: the mean of precision@k at each position k that holds a relevant chunk.</p>
</div>

## One question, every metric

An **illustrative** case built from topics in my corpus (not taken from the real golden set). Every calculation uses this case with k = 5.

<div class="rag-case">
<div class="rag-qa">
<span class="k">input</span><div class="d">How do I protect the Traefik dashboard with a username and password?</div>
<span class="k">expected_output</span><div class="d">(1) Use the <code>basicAuth</code> middleware. (2) Users are generated with <code>htpasswd</code>. (3) The middleware is attached to the dashboard router (<code>api@internal</code>).</div>
<span class="k">relevant IDs</span><div class="d"><code>traefik/basicauth</code>, <code>traefik/dashboard</code>, <code>traefik/htpasswd</code> (3 in total)</div>
<span class="k">retrieval_context</span><div class="d"><div class="rag-chunks">
<div class="rag-chunk"><span class="rag-chk n">1</span><span>Setting <code>trusted_proxies</code> in Home Assistant behind a proxy</span><span class="src">ha/http</span></div>
<div class="rag-chunk"><span class="rag-chk y">2</span><span><code>basicAuth</code> middleware: list of users, hashed passwords</span><span class="src">traefik/basicauth</span></div>
<div class="rag-chunk"><span class="rag-chk n">3</span><span>Immich behind Traefik: container labels</span><span class="src">immich/proxy</span></div>
<div class="rag-chunk"><span class="rag-chk y">4</span><span>Exposing the dashboard with a router to <code>api@internal</code> and middlewares</span><span class="src">traefik/dashboard</span></div>
<div class="rag-chunk"><span class="rag-chk n">5</span><span>EntryPoints <code>web</code> and <code>websecure</code></span><span class="src">traefik/entrypoints</span></div>
</div><p class="rag-note"><code>traefik/htpasswd</code> did not make the top 5.</p></div>
<span class="k">actual_output</span><div class="d">“Add a basicAuth middleware with users in htpasswd format. You can write the password in plain text. Attach the middleware to the dashboard router. Immich can also be published behind Traefik.”</div>
</div>
</div>

<div class="rag-cards">
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--det">Deterministic</span></div>
<h4>MRR · Mean Reciprocal Rank</h4>
<p class="rag-q">At what position does the first relevant chunk appear?</p>
<pre class="rag-formula">RR  = 1 / position of the 1st relevant
MRR = mean RR over the questions</pre>
<div class="rag-strip"><span class="rag-chk n" title="not relevant">1</span><span class="rag-chk y" title="relevant">2</span><span class="rag-chk n" title="not relevant">3</span><span class="rag-chk y" title="relevant">4</span><span class="rag-chk n" title="not relevant">5</span></div>
<p class="rag-work">First relevant at position 2 → RR = 1/2. The one at position 4 does not count.</p>
<div class="rag-result"><span class="rag-note">This question</span><span class="rag-num">0.50</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--det">Deterministic</span></div>
<h4>nDCG@5</h4>
<p class="rag-q">How close is my order to the perfect order?</p>
<pre class="rag-formula">DCG  = Σ rel_i / log2(i + 1)
nDCG = DCG / DCG of the ideal order</pre>
<div class="rag-strip"><span class="rag-chk n" title="not relevant">1</span><span class="rag-chk y" title="relevant">2</span><span class="rag-chk n" title="not relevant">3</span><span class="rag-chk y" title="relevant">4</span><span class="rag-chk n" title="not relevant">5</span></div>
<p class="rag-work">DCG = 1/log2(3) + 1/log2(5) = 0.631 + 0.431 = 1.062<br>Ideal (3 relevant at 1, 2, 3) = 1 + 0.631 + 0.5 = 2.131<br>1.062 / 2.131 = 0.498 (binary gain 0/1)</p>
<div class="rag-result"><span class="rag-note">Penalises the order and the missing relevant one</span><span class="rag-num">0.50</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--det">Deterministic</span></div>
<h4>Precision@5</h4>
<p class="rag-q">Of the 5 I return, how many are useful?</p>
<pre class="rag-formula">P@k = relevant in the top k / k</pre>
<div class="rag-strip"><span class="rag-chk n" title="not relevant">1</span><span class="rag-chk y" title="relevant">2</span><span class="rag-chk n" title="not relevant">3</span><span class="rag-chk y" title="relevant">4</span><span class="rag-chk n" title="not relevant">5</span></div>
<p class="rag-work">2 relevant / 5 returned. Order does not matter.</p>
<div class="rag-result"><span class="rag-note">This question</span><span class="rag-num">0.40</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--det">Deterministic</span></div>
<h4>Recall@5</h4>
<p class="rag-q">Of the relevant ones that exist, how many do I return?</p>
<pre class="rag-formula">R@k = relevant in the top k / total relevant</pre>
<div class="rag-strip"><span class="rag-chk n" title="not relevant">1</span><span class="rag-chk y" title="relevant">2</span><span class="rag-chk n" title="not relevant">3</span><span class="rag-chk y" title="relevant">4</span><span class="rag-chk n" title="not relevant">5</span><span class="rag-note">+1 relevant outside the top 5</span></div>
<p class="rag-work">2 of 3. The <code>traefik/htpasswd</code> document is missing.</p>
<div class="rag-result"><span class="rag-note">This question</span><span class="rag-num">0.67</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--judge">LLM judge</span></div>
<h4>Contextual Precision</h4>
<p class="rag-q">Are the useful chunks on top?</p>
<pre class="rag-formula">CP = (1 / no. of relevant retrieved)
     × Σ_k (relevant up to k / k) · r_k</pre>
<div class="rag-strip"><span class="rag-chk n" title="not relevant">1</span><span class="rag-chk y" title="relevant">2</span><span class="rag-chk n" title="not relevant">3</span><span class="rag-chk y" title="relevant">4</span><span class="rag-chk n" title="not relevant">5</span></div>
<p class="rag-work">The judge decides, chunk by chunk, whether it helped reach <code>expected_output</code>: no, yes, no, yes, no.<br>k=2: 1/2 = 0.50 · k=4: 2/4 = 0.50 → (0.50 + 0.50) / 2</p>
<div class="rag-result"><span class="rag-note">It divides by the relevant chunks <b>retrieved</b> (2), not the 3 that exist. What is missing is Contextual Recall's job.</span><span class="rag-num">0.50</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--judge">LLM judge</span></div>
<h4>Contextual Recall</h4>
<p class="rag-q">Does the context contain everything the ideal answer says?</p>
<pre class="rag-formula">CR = expected_output sentences attributable to the context
     / expected_output sentences</pre>
<div class="rag-stmts">
<div class="rag-st"><span class="rag-v y">✓</span><span>(1) basicAuth middleware → chunk 2</span></div>
<div class="rag-st"><span class="rag-v n">✗</span><span>(2) generate users with htpasswd → in no chunk</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>(3) attach it to the dashboard router → chunk 4</span></div>
</div>
<div class="rag-result"><span class="rag-note">Like Recall@5, but sentence by sentence and without IDs</span><span class="rag-num">0.67</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--ret">Retriever</span><span class="rag-tag rag-tag--judge">LLM judge</span></div>
<h4>Contextual Relevancy</h4>
<p class="rag-q">How much of the context is noise?</p>
<pre class="rag-formula">CRel = context statements relevant to the input
       / total context statements</pre>
<div class="rag-stmts"><div class="rag-crel"><span class="rag-note">1</span><code>ha/http</code><span><span class="rag-v sm n">✗</span> <span class="rag-v sm n">✗</span></span></div><div class="rag-crel"><span class="rag-note">2</span><code>traefik/basicauth</code><span><span class="rag-v sm y">✓</span> <span class="rag-v sm y">✓</span> <span class="rag-v sm y">✓</span></span></div><div class="rag-crel"><span class="rag-note">3</span><code>immich/proxy</code><span><span class="rag-v sm n">✗</span> <span class="rag-v sm n">✗</span></span></div><div class="rag-crel"><span class="rag-note">4</span><code>traefik/dashboard</code><span><span class="rag-v sm y">✓</span> <span class="rag-v sm y">✓</span> <span class="rag-v sm n">✗</span></span></div><div class="rag-crel"><span class="rag-note">5</span><code>traefik/entrypoints</code><span><span class="rag-v sm n">✗</span> <span class="rag-v sm n">✗</span></span></div></div>
<p class="rag-work">The judge splits each chunk into statements: 5 relevant out of 12.</p>
<div class="rag-result"><span class="rag-note">Does not use expected_output: only question and context</span><span class="rag-num">0.42</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--gen">Generator</span><span class="rag-tag rag-tag--judge">LLM judge</span></div>
<h4>Answer Relevancy</h4>
<p class="rag-q">Does the answer address what was asked?</p>
<pre class="rag-formula">AR = answer statements relevant to the input
     / total answer statements</pre>
<div class="rag-stmts">
<div class="rag-st"><span class="rag-v y">✓</span><span>Add a basicAuth middleware</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>Users in htpasswd format</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>Password in plain text</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>Attach it to the dashboard router</span></div>
<div class="rag-st"><span class="rag-v n">✗</span><span>Immich can be published behind Traefik</span></div>
</div>
<div class="rag-result"><span class="rag-note">“Plain text” is false but relevant: AR does not check truth. A “borderline” verdict also counts as a pass.</span><span class="rag-num">0.80</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--gen">Generator</span><span class="rag-tag rag-tag--judge">LLM judge</span></div>
<h4>Faithfulness</h4>
<p class="rag-q">Does the answer contradict the context?</p>
<pre class="rag-formula">F = claims that do not contradict the context
    / total answer claims</pre>
<div class="rag-stmts">
<div class="rag-st"><span class="rag-v y">✓</span><span>basicAuth → chunk 2 says so</span></div>
<div class="rag-st"><span class="rag-v b">?</span><span>htpasswd → the context does not mention it (borderline)</span></div>
<div class="rag-st"><span class="rag-v n">✗</span><span>plain text → chunk 2 says “hashed”</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>dashboard router → chunk 4</span></div>
<div class="rag-st"><span class="rag-v y">✓</span><span>Immich behind Traefik → chunk 3</span></div>
</div>
<div class="rag-result"><span class="rag-note">By default “borderline” counts as faithful (4/5). With <code>penalize_ambiguous_claims=True</code> it does not (3/5 = 0.60).</span><span class="rag-num">0.80</span></div>
</div>
<div class="rag-card">
<div class="rag-tags"><span class="rag-tag rag-tag--gen">Generator</span><span class="rag-tag rag-tag--judge">LLM judge</span></div>
<h4>G-Eval</h4>
<p class="rag-q">I write the question.</p>
<pre class="rag-formula">1. Criterion → the judge generates evaluation steps
2. Score 0–10, weighted by the probability
   (logprobs) of each score token
3. score = (score − min) / (max − min)</pre>
<p class="rag-work">Criterion: “Is the answer correct and complete against <code>expected_output</code>?”. Parameters: <code>input</code>, <code>actual_output</code>, <code>expected_output</code>.<br>Score token probability: 6 → 0.6 · 5 → 0.3 · 7 → 0.1<br>Score = 6·0.6 + 5·0.3 + 7·0.1 = 5.8 → 5.8 / 10</p>
<div class="rag-result"><span class="rag-note">Probabilities made up to illustrate. If the model returns no logprobs, the raw score is used.</span><span class="rag-num">0.58</span></div>
</div>
</div>

<div class="rag-panel">
<h4>Case summary</h4>
<div class="rag-rows"><div class="rag-row"><span>MRR</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:50.0%"></i></div><span class="rag-val">0.50</span></div></div><div class="rag-row"><span>nDCG@5</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:49.8%"></i></div><span class="rag-val">0.50</span></div></div><div class="rag-row"><span>Precision@5</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:40.0%"></i></div><span class="rag-val">0.40</span></div></div><div class="rag-row"><span>Recall@5</span><div class="rag-meter"><div class="rag-bar"><i class="ret" style="width:66.7%"></i></div><span class="rag-val">0.67</span></div></div><div class="rag-row"><span>Contextual Precision</span><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:50.0%"></i></div><span class="rag-val">0.50</span></div></div><div class="rag-row"><span>Contextual Recall</span><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:66.7%"></i></div><span class="rag-val">0.67</span></div></div><div class="rag-row"><span>Contextual Relevancy</span><div class="rag-meter"><div class="rag-bar"><i class="judge" style="width:41.7%"></i></div><span class="rag-val">0.42</span></div></div><div class="rag-row"><span>Answer Relevancy</span><div class="rag-meter"><div class="rag-bar"><i class="gen" style="width:80.0%"></i></div><span class="rag-val">0.80</span></div></div><div class="rag-row"><span>Faithfulness</span><div class="rag-meter"><div class="rag-bar"><i class="gen" style="width:80.0%"></i></div><span class="rag-val">0.80</span></div></div><div class="rag-row"><span>G-Eval</span><div class="rag-meter"><div class="rag-bar"><i class="gen" style="width:58.0%"></i></div><span class="rag-val">0.58</span></div></div></div>
<p class="rag-note">The retriever brings back almost everything but in a poor order (MRR 0.50, CP 0.50) and misses one piece (Recall 0.67). The generator stays on topic (AR 0.80) but adds an error the context contradicts (Faithfulness 0.80; 0.60 in strict mode).</p>
</div>

## What to change when one drops

<div class="rag-diag">
<div class="rag-drow rag-drow--head"><span>Drops</span><span>Means</span><span>Typical lever</span></div>
<div class="rag-drow"><span class="ret">Recall@k / Ctx. Recall</span><span>The information does not reach the top k</span><span>Raise k, hybrid search (RRF), better chunking or embeddings</span></div>
<div class="rag-drow"><span class="ret">MRR / nDCG / Ctx. Precision</span><span>It arrives, but in a poor order</span><span>Reranker (my jump from 0.818 to 0.925)</span></div>
<div class="rag-drow"><span class="ret">Precision@k / Ctx. Relevancy</span><span>Lots of noise in the context</span><span>Lower k, cut by reranker score, smaller chunks</span></div>
<div class="rag-drow"><span class="gen">Faithfulness</span><span>The generator invents or contradicts</span><span>“Answer only from the context” prompt, ask for citations, another model</span></div>
<div class="rag-drow"><span class="gen">Answer Relevancy</span><span>The answer drifts off topic</span><span>Tighter prompt, remove irrelevant context</span></div>
<div class="rag-drow"><span class="gen">G-Eval</span><span>My own criterion fails</span><span>Depends on the criterion: correctness, tone, format, citations</span></div>
</div>

## Sources

- DeepEval formulas checked against the `deepeval` 4.3.6 source code (PyPI, 2026-11-29): each metric's `_calculate_score` method and G-Eval's `calculate_weighted_summed_score`. Default pass threshold: 0.5.
- MRR, nDCG, Precision@k and Recall@k: standard information retrieval definitions, with binary gain in nDCG.
- “My P1 numbers”: my runs of 2026-11-23 and 2026-11-27. The “One question, every metric” case is illustrative.
