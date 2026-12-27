---
title: P1 at a glance
description: The map of my RAG lab, with how the assistant works, how I measure it, what I tried, what I decided and what was a detour.
hide:
  - navigation
---

# P1 at a glance

P1 is my lab for measuring a RAG, an assistant that searches documents before answering. After a month of experiments I understood every piece but struggled to see the whole. This is the map.

**The question:** does hybrid search, that is, searching in two ways at once, actually help?

**The answer:** it depends on the documents and on how people ask.

## The result

How many times the right document came **first**:

<div class="rag-grid">
<div class="rag-panel">
<h4>Manuals: hybrid wins, narrowly</h4>
<div class="rag-rows">
<div class="rag-row"><span>Keyword</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:56%"></i></div><span class="rag-val">56</span></div></div>
<div class="rag-row"><span>Semantic</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:62%"></i></div><span class="rag-val">62</span></div></div>
<div class="rag-row"><span><b>Hybrid</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:72%"></i></div><span class="rag-val">72</span></div></div>
</div>
<p class="rag-note">Out of 100 questions about Traefik, Immich and Home Assistant. The difference could still be chance.</p>
</div>
<div class="rag-panel">
<h4>My notes: semantic wins</h4>
<div class="rag-rows">
<div class="rag-row"><span>Keyword</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:50%"></i></div><span class="rag-val">15</span></div></div>
<div class="rag-row"><span><b>Semantic</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:76.7%"></i></div><span class="rag-val">23</span></div></div>
<div class="rag-row"><span>Hybrid</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:60%"></i></div><span class="rag-val">18</span></div></div>
</div>
<p class="rag-note">Out of 30 questions. Keyword search found so little that it dragged the mix down.</p>
</div>
</div>

The reasons, the limits and the full numbers are in the case study: [Does hybrid search actually help?](../case-studies/hybrid-search.md)

## How the assistant works

The model does not know my documents. The search comes first, and then the model answers from what was found and nothing else.

<div class="rag-scroll">
<svg class="rag-svg" viewBox="0 0 920 300" role="img" aria-label="Documents are split, searched by keyword and by meaning, the two lists are merged and the model answers. In tests, a judge scores the answer.">
<defs><marker id="p1-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>
<rect class="stage" x="14" y="66" width="180" height="84" rx="10"/>
<text class="b" x="104" y="100" text-anchor="middle">Split</text><text class="t-muted" x="104" y="124" text-anchor="middle" style="font-size:12px">documents into chunks</text>
<rect class="grp-ret" x="236" y="14" width="416" height="188" rx="10"/>
<text class="t-ret b" x="252" y="38">Search</text>
<rect class="stage-ret" x="252" y="52" width="184" height="62" rx="10"/>
<text class="b" x="344" y="78" text-anchor="middle">Keyword</text><text class="t-muted" x="344" y="99" text-anchor="middle" style="font-size:12px">the same words</text>
<rect class="stage-ret" x="452" y="52" width="184" height="62" rx="10"/>
<text class="b" x="544" y="78" text-anchor="middle">Semantic</text><text class="t-muted" x="544" y="99" text-anchor="middle" style="font-size:12px">the same meaning</text>
<path class="arrow" d="M344 114 V138" marker-end="url(#p1-ar)"/><path class="arrow" d="M544 114 V138" marker-end="url(#p1-ar)"/>
<rect class="stage-ret" x="252" y="142" width="384" height="46" rx="10"/>
<text x="444" y="170" text-anchor="middle"><tspan class="t-ret b">Hybrid:</tspan> rewards what appears in both lists</text>
<rect class="stage-gen" x="694" y="66" width="212" height="84" rx="10"/>
<text class="t-gen b" x="800" y="100" text-anchor="middle">Answer</text><text class="t-muted" x="800" y="124" text-anchor="middle" style="font-size:12px">5 documents, 3 chunks each</text>
<path class="arrow" d="M194 108 H232" marker-end="url(#p1-ar)"/><path class="arrow" d="M652 108 H690" marker-end="url(#p1-ar)"/>
<path class="link-gen" d="M800 150 V226"/>
<rect class="chip-judge" x="694" y="228" width="212" height="58" rx="14"/>
<text class="t-judge b" x="800" y="252" text-anchor="middle">Judge</text><text class="t-muted" x="800" y="272" text-anchor="middle" style="font-size:12px">only in tests</text>
</svg>
</div>

## How I know whether it works

Three tools, each for a different question.

<div class="rag-cards" style="grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr))">
<div class="rag-card">
<span class="rag-num">130 questions</span>
<h4>Does it find the document?</h4>
<p class="rag-work">Each one with the document that answers it written down beforehand: 100 about the manuals and 30 about my notes. This is the <i>golden set</i>.</p>
</div>
<div class="rag-card">
<span class="rag-num">1 judge</span>
<h4>Is the answer correct?</h4>
<p class="rag-work">A local model that compares the answer with the reference one. I tested it first on 80 answers: it caught the 40 planted errors and passed the 40 good ones. It was an easy exam, so the judge is reliable, not infallible.</p>
</div>
<div class="rag-card">
<span class="rag-num">Traces</span>
<h4>Which step failed?</h4>
<p class="rag-work">The record of what happens inside one question, in Langfuse. A real case: the assistant said "I don't know", and the trace showed that the chunk with the fact never reached it. The search failed, not the answer.</p>
</div>
</div>

The metrics, one by one, are in [RAG evaluation metrics](metricas-rag.md).

## What I tried and what I decided

Only three pieces answer the P1 question. The rest improve the assistant or the way I measure it, and one was a detour.

### They answer the question

<div class="rag-diag">
<div class="rag-drow"><span><b>Which search does best on the manuals?</b></span><span>Hybrid: 72 out of 100, against 62 and 56.</span><span class="ret">Hybrid, without calling it proven</span></div>
<div class="rag-drow"><span><b>And on my notes?</b></span><span>Semantic: 23 out of 30, against 18 for hybrid.</span><span class="ret">The data points to semantic search alone</span></div>
<div class="rag-drow"><span><b>What if I change the embedding model, the one that turns text into meaning?</b></span><span>On the manuals, <code>bge-m3</code> and <code>qwen3-embedding:0.6b</code> tie. With both, hybrid beats semantic. *</span><span class="ret">I keep <code>bge-m3</code></span></div>
</div>

### They improve the assistant or the measurement

<div class="rag-diag">
<div class="rag-drow"><span><b>What if a model reorders the results?</b></span><span>The right document goes from first in 74 questions to 88, but the slowest ones wait almost 4 more seconds. *</span><span class="ret">It works; not in the assistant yet</span></div>
<div class="rag-drow"><span><b>How many chunks per document?</b></span><span>With 1, the fact reached the model in 42 of 80 questions; with 3, in 67. With 5, answers barely improve and cost half as much again. *</span><span class="ret">3 chunks</span></div>
<div class="rag-drow"><span><b>Which judge do I use?</b></span><span>The local model tied with the paid one on the 80-answer exam.</span><span class="ret">The local one: free and private</span></div>
<div class="rag-drow"><span><b>Was I splitting documents wrongly?</b></span><span>Yes: I took code comments for headings. After the fix, 66 of 80 answers pass instead of 65.</span><span class="ret">New split, because it is the correct one</span></div>
</div>

### The detour

<div class="rag-diag">
<div class="rag-drow"><span><b>Would a private chat on my Mac be useful to me?</b></span><span>Without documents, the local model starts answering in about 2 seconds. With documents, in about 29.</span><span class="ret">It says nothing about hybrid search, but that model ended up as my judge</span></div>
</div>

<p class="rag-note">* Measured with the old way of splitting documents: not comparable with the result above.</p>

## Rules I am keeping

- **Measure on your own documents.** What won on the manuals lost on my notes.
- **If the answer is bad, first look at what reached the model.** Sometimes it answers well with what it has, and what is missing is the fact.
- **Test the judge too.** One that passes everything looks good when almost every answer is good.
- **Rule first, measurement second.** Deciding in advance what counts as an improvement stops you falling for a difference that may be chance.

A made-up example of how I would apply this: before turning on hybrid search in a company's training assistant, I would collect about 30 real questions from employees, write down which document answers each one and measure all three searches.
