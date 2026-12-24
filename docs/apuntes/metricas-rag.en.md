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

## Before you start: six ideas

Every metric on this page rests on these six ideas. If one of them is unclear, the rest takes twice the effort.

**1. A RAG has two parts that fail separately.** The **retriever** searches the corpus and returns pieces of text. The **generator** (the LLM) reads those pieces and writes the answer. When an answer is wrong, the first step is to find out which of the two failed, which is why each has its own metrics. Example: if you ask how to protect the Traefik dashboard and the answer is bad, the retriever may not have found the `basicAuth` page (retriever's fault), or it found it and the LLM ignored it (generator's fault).

**2. Chunk and top k.** A **chunk** is a piece of a document: Traefik's middlewares page split into fragments of a few hundred tokens. The retriever scores every chunk and keeps the **k** best, in order. That **top k** is all the LLM sees. In this page's example, k = 5.

**3. Relevant.** A chunk is **relevant** if it holds information needed to answer. There are two ways to know:

- With **labelled IDs**: in the golden set I note, for each question, which documents answer it. That is what I did in P1. Checking is immediate: the chunk comes from `traefik/basicauth`, that ID is on the list, so it is relevant.
- With an **LLM judge**: I label no IDs; I write the ideal answer (`expected_output`) and an LLM reads each chunk and decides whether it helps reach it.

**4. Deterministic versus LLM judge.** A **deterministic** metric is a formula: the same input always gives the same number, for free and instantly. An **LLM-judge** metric asks a model for verdicts (yes, no, unsure) and then counts them with a formula. It understands what the text means, but it costs tokens, takes time and can vary a little between runs.

**5. Computed per question, then averaged.** Each metric gives a number between 0 and 1 **for one question**. The number you report is the **mean** over the golden set. My MRR of 0.925 is the mean of 100 values, one per question. So it pays to look at the questions that drop too, not only the mean: in P1, RRF won on average, but on 13 of the 100 questions BM25 or dense search did better.

**6. Threshold.** DeepEval marks each case as passed or failed by comparing the score with a `threshold`, 0.5 by default. The threshold does not change the score; it only decides whether the test passes.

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

An **illustrative** case built from topics in my corpus (not taken from the real golden set). Every calculation uses this case with k = 5. The cards give the formula and the result; the step-by-step explanation of each metric is further down, in “Each metric, explained”.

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

## Each metric, explained

The cards above give the formula and the number. This section gives what you need to understand them: the question each one answers, a way to picture it, the step-by-step calculation on the Traefik case, when to use it and the traps that are easy to fall into.

### MRR · Mean Reciprocal Rank

**What it answers.** Does the first good result appear near the top?

**Intuition.** Picture someone reading results from the top down who stops as soon as one is useful. MRR measures how far down they have to go. If the first one is useful, full marks. If they have to reach the third, the score drops to a third.

**Step by step.**

1. For each question, find the position of the **first** relevant chunk. In the Traefik case it is position 2 (`traefik/basicauth`).
2. Compute the reciprocal rank: RR = 1 / position = 1/2 = 0.50. If there is no relevant chunk in the top k, RR = 0.
3. Average RR over all questions. That is the MRR.

**When to use it.** When one chunk is enough to answer, as in factual questions (“which port does Immich listen on?”). It is also the clearest metric for comparing retrievers with each other, as I did with BM25, dense, RRF and the reranker.

**Common mistakes.**

- It ignores everything after the first hit. A list with relevant chunks at 1, 2 and 3 and another with a relevant chunk only at 1 both get 1.00.
- It is not linear. Dropping from position 1 to 2 costs 0.50; from 5 to 10 only 0.10. An MRR of 0.50 does **not** mean “the first relevant chunk is at position 2 on average”.
- It depends on k. If the relevant chunk is at position 11 and k = 10, the question counts as 0.

### nDCG@k · Normalized Discounted Cumulative Gain

**What it answers.** How close is my list to the perfect list, counting **all** relevant chunks and their order?

**Intuition.** Each relevant chunk earns points, but the points are “discounted” the lower it sits: a hit at position 1 is worth 1, at position 5 it is worth 0.39. That sum is then compared with what the ideal list would get, the one that puts every relevant chunk at the very top.

**Step by step.**

1. Give each position a gain: 1 if relevant, 0 if not (binary gain). Traefik case: 0, 1, 0, 1, 0.
2. Divide each gain by log2(position + 1). The divisors are: position 1 → 1; 2 → 1.58; 3 → 2; 4 → 2.32; 5 → 2.58.
3. Add up: DCG = 1/1.58 + 1/2.32 = 0.631 + 0.431 = 1.062.
4. Compute the same number for the ideal list. There are 3 relevant documents, so the ideal puts them at 1, 2 and 3: 1 + 0.631 + 0.5 = 2.131.
5. Divide: nDCG = 1.062 / 2.131 = 0.50.

**When to use it.** When the answer needs **several** chunks and their order matters. For example, “how do I publish Home Assistant over HTTPS behind Traefik?” needs both Home Assistant's `trusted_proxies` page and Traefik's routers page. Also when you label graded relevance (very useful = 2, somewhat useful = 1).

**Common mistakes.**

- The ideal must be computed from the relevant documents that **exist**, not only the retrieved ones. Some implementations use only the retrieved ones and report an inflated nDCG. Before comparing numbers from two libraries, check they use the same definition.
- With a single relevant document per question, nDCG and MRR move almost together and it adds little.

### Precision@k

**What it answers.** Of the k chunks I pass to the LLM, what share is useful?

**Intuition.** It is the share of wheat versus chaff in the backpack you hand to the LLM.

**Step by step.** Count the relevant chunks in the top k and divide by k. Traefik case: 2 relevant out of 5 → 0.40.

**When to use it.** To measure noise and cost. Each useless chunk costs tokens and can distract the LLM. If Precision@5 is low, k may be too large.

**Common mistakes.**

- It has a ceiling. If a question has only 1 relevant document in the whole corpus, the best possible Precision@5 is 1/5 = 0.20. That low score is not the retriever's fault.
- It ignores order: a relevant chunk at position 1 or 5 counts the same.

### Recall@k

**What it answers.** Of everything needed to answer, what share reaches the top k?

**Intuition.** It is the “is everything in the backpack?” question. If a piece is missing, the LLM cannot use it, however good it is.

**Step by step.** Count the relevant chunks in the top k and divide by the total relevant documents for that question in the golden set. Traefik case: 2 of 3 arrive (`traefik/htpasswd` is missing) → 0.67.

**When to use it.** It is the ceiling of the whole RAG: what is not retrieved cannot be answered well, unless the LLM knows it from memory, which is exactly what you want to avoid. Use it to pick k: raise k until recall stops improving.

**Common mistakes.**

- It rises on its own when you raise k. With k = 50 recall is high, but the context fills with noise (watch Precision@k at the same time).
- It needs to know **all** relevant documents. If the golden set forgot to label one, recall looks worse than it is.

### Contextual Precision (DeepEval)

**What it answers.** Are the useful chunks on top, **all** of them?

**Intuition.** It is MRR's older sibling. MRR only looks at the first hit; Contextual Precision looks at every hit and asks it “how much junk was above you?”. In information retrieval it is called *average precision*; DeepEval computes it with an LLM judge instead of IDs.

**Step by step.**

1. The judge reads `input`, `expected_output` and each chunk, and marks each chunk yes or no: did it help reach the ideal answer? Traefik case: no, yes, no, yes, no.
2. At each position marked yes, compute the precision so far: hits so far / position. Position 2: 1/2 = 0.50. Position 4: 2/4 = 0.50.
3. Average those values: (0.50 + 0.50) / 2 = 0.50.

**When to use it.** To evaluate order, for example a reranker, when you have ideal answers but no labelled IDs. Order matters because LLMs tend to make less use of what sits in the middle of a long context.

**Common mistakes.**

- It divides by the relevant chunks **retrieved**, not those that exist. If the retriever brings only 1 relevant chunk and puts it first, it scores 1.00 even if three others are missing. Always read it together with Contextual Recall.
- If no relevant chunk arrives, it is 0.
- A “half useful” chunk can get yes in one run and no in another. With few questions, that judge noise matters.

### Contextual Recall (DeepEval)

**What it answers.** Does the context contain everything the ideal answer says?

**Intuition.** Take the ideal answer, read it sentence by sentence, and for each sentence ask: “which chunk could I have got this from?”. If a sentence comes from no chunk, the context is missing something.

**Step by step.**

1. The judge splits `expected_output` into sentences. Traefik case: (1) basicAuth, (2) htpasswd, (3) dashboard router.
2. For each sentence it decides whether it can be attributed to some chunk: (1) yes, chunk 2; (2) no; (3) yes, chunk 4.
3. Attributable sentences / total = 2/3 = 0.67.

**When to use it.** It is Recall@k for when you have no labelled IDs. Very useful when changing the chunking: if a document is cut badly, the key sentence ends up split and stops being attributable.

**Common mistakes.**

- It depends on the quality of `expected_output`. If the ideal answer includes something you know but that is in no document of the corpus, the metric unfairly blames the retriever.
- A long sentence that mixes two facts is judged as a whole: if only one is in the context, the verdict can go either way.

### Contextual Relevancy (DeepEval)

**What it answers.** What share of the text the LLM receives has to do with the question?

**Intuition.** It is Precision@k at sentence level. It does not ask whether the whole chunk is useful, but what proportion of what it says is on point.

**Step by step.**

1. The judge splits each chunk into statements. Traefik case: 2 + 3 + 2 + 3 + 2 = 12 statements.
2. It marks each statement as relevant or not to `input`. 5 come out relevant: 3 from the basicAuth chunk and 2 from the dashboard one.
3. Relevant / total, pooling all chunks: 5/12 = 0.42.

**When to use it.** To tune chunk size and k: large chunks drag in many off-topic sentences. Since it needs no `expected_output`, it can run on real questions in production.

**Common mistakes.**

- A useful but long chunk lowers the score even when the retriever got it right.
- It tends to be low even in good systems. Compare it with your own baseline, not with an absolute value.

### Answer Relevancy (DeepEval)

**What it answers.** Does the answer address what I asked, or does it wander off?

**Intuition.** Picture underlining every sentence of the answer and asking “does this answer my question?”. The score is the underlined share.

**Step by step.**

1. The judge splits `actual_output` into statements. Traefik case: 5.
2. It marks each as yes, no or borderline (unsure). Yes: basicAuth, htpasswd, plain text, router. No: the Immich one.
3. (Yes + borderline) / total = 4/5 = 0.80.

**When to use it.** To catch answers that ramble or pad. It needs neither context nor an ideal answer, so it also works in production.

**Common mistakes.**

- It does not measure truth. “You can write the password in plain text” is false and dangerous, but on topic, so it counts as relevant. Truth is Faithfulness's job.
- Useful caveats (“keep in mind that…”) tend to come out borderline and pass.

### Faithfulness (DeepEval)

**What it answers.** Does the answer say something the context contradicts?

**Intuition.** It is the hallucination detector **relative to the context**. The judge acts as a fact-checker: it takes each claim in the answer and checks it against what the chunks say.

**Step by step.**

1. The judge extracts the “truths” from `retrieval_context` (for example, “passwords are hashed”).
2. It extracts the claims from `actual_output`. Traefik case: 5.
3. For each claim it gives a verdict: **yes** (agrees), **no** (contradicts) or **borderline** (the context says nothing). Here: basicAuth yes, htpasswd borderline, plain text **no**, router yes, Immich yes.
4. By default yes and borderline pass: 4/5 = 0.80. With `penalize_ambiguous_claims=True` only yes passes: 3/5 = 0.60.

**When to use it.** It is the key generator metric in a RAG. If the retriever improves and Faithfulness does not rise, the model is not using the context.

**Common mistakes.**

- In default mode it only punishes contradictions, not what the model makes up without the context mentioning it. “Immich uses port 2283” would pass as borderline even if no chunk says so. To punish unsupported claims, set `penalize_ambiguous_claims=True`.
- Faithful is not the same as correct. If the retrieved chunk is outdated, a faithful answer will be too.

### G-Eval (DeepEval)

**What it answers.** Whatever you ask it.

**Intuition.** It is a teacher grading with your rubric. You write the criterion and the LLM gives a score from 0 to 10.

**Step by step.**

1. You write a `criteria` in natural language, or the list of `evaluation_steps` directly.
2. If you only gave the criterion, the judge generates the evaluation steps.
3. You choose which fields it reads with `evaluation_params` (for example `input`, `actual_output` and `expected_output`) and the judge gives a score from 0 to 10.
4. If the provider returns logprobs, the score is not the number it wrote but the mean weighted by the probability of each number. Traefik case (made-up probabilities): 6 with 0.6, 5 with 0.3, 7 with 0.1 → 5.8.
5. Normalise to 0–1: 5.8 / 10 = 0.58.

**When to use it.** When no standard metric measures what you care about: that the answer is correct against the ideal one, that it cites the source document, that it answers in Spanish or that it gives the exact `docker compose` command.

**Parameters.** The ones the course uses (section 5), plus the ones worth knowing:

| Parameter | What it is | Example / default |
| --- | --- | --- |
| `name` | Metric name in the reports | `"Correctness"` |
| `criteria` | What you check, in one sentence. If given, the judge generates the steps | “Does the actual output convey the same facts as the expected output? Wording may differ; wrong facts may not” |
| `evaluation_steps` | Alternative to `criteria`: you write the steps. Gives more stable scores between runs | `["Compare the facts in actual_output with expected_output", "Penalise missing or contradicted facts"]` |
| `evaluation_params` | Which test-case fields the judge reads (`SingleTurnParams`) | `INPUT`, `ACTUAL_OUTPUT`, `EXPECTED_OUTPUT`; for faithfulness, `RETRIEVAL_CONTEXT` |
| `threshold` | Minimum score to pass. Passes if `score >= threshold` | Default 0.5. The course uses 0.8 for correctness |
| `model` | The judge LLM | `OpenAIModel(model="gpt-6-luna")` |
| `strict_mode` | Sets the threshold to 1: perfect or fail | `False` |
| `rubric` | Optional: what each score band means | `0–3` wrong, `4–7` partial, `8–10` correct |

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

The test case needs `expected_output`: in P1 it is the golden set's `answer` field.

**What I learned in the course.**

- DeepEval has no ready-made correctness metric. Answer Relevancy scores “the capital of India is Mumbai” well because it is on topic. Correctness is built with G-Eval.
- The lecture titled “custom Faithfulness” actually builds Correctness (it compares with `expected_output`). Faithfulness compares with `retrieval_context`.
- In the demo, a score of 0.80 with threshold 0.80 failed. In the 4.3.6 code the rule is `score >= threshold`, so most likely the real score was 0.7999… shown rounded. Avoid putting the threshold exactly on a round value the judge often gives.
- `gpt-6-luna` returns no logprobs, so with it the score is the one the judge writes (steps of 0.1) and is noisier.

**Common mistakes.**

- A vague criterion gives unstable scores. Fix the `evaluation_steps` so the metric is reproducible between runs.
- Judges tend to reward long, well-written answers even when they are not better.
- Without logprobs the score is an integer and noisier.

### Reading them in pairs

No single metric tells the whole story. The useful pairs are:

- **Contextual Recall + Contextual Precision**: whether everything needed is there, and whether it is on top. High CP with low CR means “it orders well the little it brings”.
- **Recall@k + Precision@k**: how much of what is needed arrives versus how much noise comes with it. As k rises, the first goes up and the second goes down.
- **Faithfulness + Answer Relevancy**: whether the answer is faithful to the context and whether it answers the question. In the Traefik case, AR 0.80 with Faithfulness 0.60 (strict mode) says: on topic, but it adds things the context does not back.

## What the P1 exercises taught me

These notes say what each metric measures. The DeepEval course exercises on my own corpus (December 2026, judge `gpt-6-luna`) showed where each one fails. Four lessons:

<div class="rag-grid">
<div class="rag-panel">
<h4>1 · Relevant is not correct</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>A · complete<br><span class="rag-note">Answer Relevancy</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div class="rag-row rag-row--wide"><span>A · complete<br><span class="rag-note">G-Eval Correctness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div class="rag-row rag-row--wide"><span>B · no deprecation<br><span class="rag-note">Answer Relevancy</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div class="rag-row rag-row--wide"><span>B · no deprecation<br><span class="rag-note">G-Eval Correctness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:60.0%"></i></div><span class="rag-val">0.60</span></div></div><div class="rag-row rag-row--wide"><span>C · off topic<br><span class="rag-note">Answer Relevancy</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div class="rag-row rag-row--wide"><span>C · off topic<br><span class="rag-note">G-Eval Correctness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:10.0%"></i></div><span class="rag-val">0.10</span></div></div></div>
<p class="rag-note">Question q001, same judge. Answer Relevancy gives 1.00 even to an answer that does not answer (and makes up its reason). G-Eval against the ideal answer separates all three. The metric was the problem, not the model.</p>
</div>
<div class="rag-panel">
<h4>2 · Right document, wrong chunk</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>q027<br><span class="rag-note">RRF chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0.00</span></div></div><div class="rag-row rag-row--wide"><span>q027<br><span class="rag-note">evidence chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div class="rag-row rag-row--wide"><span>q032<br><span class="rag-note">RRF chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0.00</span></div></div><div class="rag-row rag-row--wide"><span>q032<br><span class="rag-note">evidence chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div class="rag-row rag-row--wide"><span>q083<br><span class="rag-note">RRF chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0.00</span></div></div><div class="rag-row rag-row--wide"><span>q083<br><span class="rag-note">evidence chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div></div>
<p class="rag-note">Contextual Recall. In 3 of 6 questions the right document was already in the top 5, but with the wrong chunk (for q083, the introduction). Swapping only the chunk takes all 6 to 1.00. MRR misses it: q083 has MRR 1.</p>
</div>
<div class="rag-panel">
<h4>3 · The judge reasons well but scores alike</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>q001<br><span class="rag-note">my label: wrong</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:80.0%"></i></div><span class="rag-val">0.80</span></div></div><div class="rag-row rag-row--wide"><span>q002<br><span class="rag-note">my label: wrong</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:80.0%"></i></div><span class="rag-val">0.80</span></div></div><div class="rag-row rag-row--wide"><span>q004<br><span class="rag-note">my label: ok</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:80.0%"></i></div><span class="rag-val">0.80</span></div></div><div class="rag-row rag-row--wide"><span>q003<br><span class="rag-note">my label: wrong</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0.00</span></div></div></div>
<p class="rag-note">G-Eval Correctness against my 10 labels: 8/10 agree. Its reasons do see what is missing in q001 and q002, yet it gives them the same 0.80 as q004, which is right. No threshold separates the three. Calibrating = reading reasons and scale, not just counting matches.</p>
</div>
<div class="rag-panel">
<h4>4 · Faithfulness misses invented facts</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>q019 · 45 days<br><span class="rag-note">built-in Faithfulness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:1.5%"></i></div><span class="rag-val">0.00</span></div></div><div class="rag-row rag-row--wide"><span>q019 · 45 days<br><span class="rag-note">G-Eval Faithfulness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:10.0%"></i></div><span class="rag-val">0.10</span></div></div><div class="rag-row rag-row--wide"><span>q022 · sessionAffinity<br><span class="rag-note">built-in Faithfulness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:100.0%"></i></div><span class="rag-val">1.00</span></div></div><div class="rag-row rag-row--wide"><span>q022 · sessionAffinity<br><span class="rag-note">G-Eval Faithfulness</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:40.0%"></i></div><span class="rag-val">0.40</span></div></div></div>
<p class="rag-note">Two lies planted in correct answers. The built-in metric catches the one that <b>contradicts</b> the context (30 vs 45 days) but not the made-up option: nothing contradicts it, so it counts as "ambiguous" and passes by default. G-Eval catches both.</p>
</div>
</div>

**Rules I keep.**

- Answer Relevancy is only useful next to a correctness metric.
- Before blaming the retriever, check which **chunk** arrived, not only which document.
- A judge is calibrated against my own labels and by reading its reasons. With 10 cases it is a rehearsal, not a validation.
- For hallucinations, the built-in Faithfulness needs `penalize_ambiguous_claims=True` or a custom G-Eval.
- The golden set can be wrong too: q002 and q083 were missing relevant documents.
- For a bad answer: first the document, then the chunk, then generation.
- A change designed on some questions is confirmed on others that were not used.
- Synthetic questions work for identifier ones; I write the semantic ones.

## What exercises 7 and 8 added

Exercise 7 went from 20 to 100 golden-set questions and tried 3 chunks per document; exercise 8 compared synthetic questions with mine (2026-12-24, same judge). Four more diagrams:

<h4>5 · Where a RAG fails: three questions in order</h4>

<div class="rag-diag">
<div class="rag-drow rag-drow--head"><span>Question</span><span>If the answer is no</span><span>Example in P1</span></div>
<div class="rag-drow"><span class="ret">Is the document in the top 5?</span><span>Search fails: hybrid, re-ranker, more depth</span><span>q068: the document is not even in the top 20</span></div>
<div class="rag-drow"><span class="ret">Is the chunk with the answer there?</span><span>Chunk selection fails: more chunks per document, other chunking</span><span>q083 with 1 chunk: the right document arrives as its introduction</span></div>
<div class="rag-drow"><span class="gen">Everything is there and the answer is still wrong</span><span>Generation fails: prompt, model or judge</span><span>q027: the context mentions the redirect and it answers "I don't know"</span></div>
</div>

<p class="rag-note">Contextual Recall and Faithfulness tell the last two apart; MRR only sees the first. Keep the order: fixing generation is no use if the fact never arrives.</p>

<div class="rag-grid">
<div class="rag-panel">
<h4>6 · From 1 to 3 chunks per document</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>Home Assistant<br><span class="rag-note">1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:80.0%"></i></div><span class="rag-val">0.80</span></div></div><div class="rag-row rag-row--wide"><span>Home Assistant<br><span class="rag-note">3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:98.0%"></i></div><span class="rag-val">0.98</span></div></div><div class="rag-row rag-row--wide"><span>Immich<br><span class="rag-note">1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:73.0%"></i></div><span class="rag-val">0.73</span></div></div><div class="rag-row rag-row--wide"><span>Immich<br><span class="rag-note">3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:86.0%"></i></div><span class="rag-val">0.86</span></div></div><div class="rag-row rag-row--wide"><span>Traefik<br><span class="rag-note">1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:87.0%"></i></div><span class="rag-val">0.87</span></div></div><div class="rag-row rag-row--wide"><span>Traefik<br><span class="rag-note">3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:93.0%"></i></div><span class="rag-val">0.93</span></div></div><div class="rag-row rag-row--wide"><span>All 80<br><span class="rag-note">1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:78.0%"></i></div><span class="rag-val">0.78</span></div></div><div class="rag-row rag-row--wide"><span>All 80<br><span class="rag-note">3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:93.0%"></i></div><span class="rag-val">0.93</span></div></div></div>
<p class="rag-note">Contextual Recall on the 80 questions not used to design the change. It is the fix for panel 2: passed cases from 63 to 74, a gain in all three corpora, and no question goes from pass to fail. Cost: twice the tokens per answer. It is now the P1 default.</p>
</div>
<div class="rag-panel">
<h4>7 · Validate on unused questions</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>20 design<br><span class="rag-note">identifier · 1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:80.0%"></i></div><span class="rag-val">0.80</span></div></div><div class="rag-row rag-row--wide"><span>20 design<br><span class="rag-note">semantic · 1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:55.0%"></i></div><span class="rag-val">0.55</span></div></div><div class="rag-row rag-row--wide"><span>80 unused<br><span class="rag-note">identifier · 1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:78.0%"></i></div><span class="rag-val">0.78</span></div></div><div class="rag-row rag-row--wide"><span>80 unused<br><span class="rag-note">semantic · 1 chunk</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:79.0%"></i></div><span class="rag-val">0.79</span></div></div><div class="rag-row rag-row--wide"><span>80 unused<br><span class="rag-note">identifier · 3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:96.0%"></i></div><span class="rag-val">0.96</span></div></div><div class="rag-row rag-row--wide"><span>80 unused<br><span class="rag-note">semantic · 3 chunks</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:89.0%"></i></div><span class="rag-val">0.89</span></div></div></div>
<p class="rag-note">Contextual Recall by type. With 20 questions the semantic ones looked much worse; on the 80 with 1 chunk the gap disappears (0.78 and 0.79). With 3 chunks a small one comes back (0.96 and 0.89). With 20 cases, which ones you pick matters more than the type.</p>
</div>
<div class="rag-panel">
<h4>8 · Which questions an LLM can write</h4>
<div class="rag-rows"><div class="rag-row rag-row--wide"><span>keep<br><span class="rag-note">useful and correct</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="gen" style="width:40.0%"></i></div><span class="rag-val">4/10</span></div></div><div class="rag-row rag-row--wide"><span>duplicate<br><span class="rag-note">already had it</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="muted" style="width:20.0%"></i></div><span class="rag-val">2/10</span></div></div><div class="rag-row rag-row--wide"><span>discard<br><span class="rag-note">vague or wrong</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="judge" style="width:40.0%"></i></div><span class="rag-val">4/10</span></div></div><div class="rag-row rag-row--wide"><span>keep · text already covered<br><span class="rag-note">3 of 6</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:50.0%"></i></div><span class="rag-val">3/6</span></div></div><div class="rag-row rag-row--wide"><span>keep · text with no questions<br><span class="rag-note">1 of 4</span></span><div class="rag-meter rag-meter--wide"><div class="rag-bar"><i class="ret" style="width:25.0%"></i></div><span class="rag-val">1/4</span></div></div></div>
<p class="rag-note">10 synthetic questions from 3 Traefik documents, a single model: it points a direction, it does not prove one. It writes exact-fact (identifier) questions well. None reads like a user describing a problem, as q021 or q033 do, and two questions in one is common. For the vault: mixed use, with a local model.</p>
</div>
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

- "What exercises 7 and 8 added": exercises 7 and 8, run on 2026-12-24 (`ex07_dataset.py --set holdout` and `ex08_synthetic.py`). The panel 5 examples come from exercises 4 and 7 and from the re-ranker (q068).
- "What the P1 exercises taught me": exercises 1 to 6 of the DeepEval course, run between 30-11 and 05-12-2026 (code in `ai-engineering-lab`, folder `projects/p1-rag-evals-lab/exercises`).
- DeepEval formulas checked against the `deepeval` 4.3.6 source code (PyPI, 2026-11-29): each metric's `_calculate_score` method and G-Eval's `calculate_weighted_summed_score`. Default pass threshold: 0.5.
- MRR, nDCG, Precision@k and Recall@k: standard information retrieval definitions, with binary gain in nDCG.
- “My P1 numbers”: my runs of 2026-11-23 and 2026-11-27. The “One question, every metric” case is illustrative.
