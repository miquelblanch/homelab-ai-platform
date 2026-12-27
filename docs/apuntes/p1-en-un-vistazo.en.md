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
<p class="rag-note">Out of 30 questions. Keyword search found so little that it dragged the mix down. It is a hint, not proof.</p>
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

**What it is made of:** <code>bge-m3</code> for semantic search, BM25 for keyword search, <code>gpt-6-luna</code> to answer and <code>muse-glimmer-1.5:30b</code>, on my Mac Mini, as the judge.

## How I split the documents

The search does not compare the question with whole documents, but with chunks. I make them with two rules:

1. **One cut at every heading**, so that each chunk is about a single topic.
2. **If a section is longer than 300 words, it is cut into pieces of 300 that share 50**, so that a fact on the edge is not cut in half.

<div class="rag-scroll">
<svg class="rag-svg" viewBox="0 0 920 306" role="img" aria-label="A document with three sections is split at its headings. The 500-word section becomes two chunks that share 50 words.">
<defs><marker id="cut-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>
<text class="b" x="14" y="22">One document</text><text class="b" x="470" y="22">Its chunks</text>
<rect class="stage" x="14" y="36" width="340" height="62" rx="6"/><text class="b" x="30" y="62"># What it is for</text><text class="t-muted" x="30" y="83">180 words</text>
<rect class="stage" x="14" y="106" width="340" height="122" rx="6"/><text class="b" x="30" y="132"># Options</text><text class="t-muted" x="30" y="153">500 words, too long for a single chunk</text>
<rect class="stage" x="14" y="236" width="340" height="62" rx="6"/><text class="b" x="30" y="262"># Example</text><text class="t-muted" x="30" y="283">90 words</text>
<path class="arrow" d="M354 67 H464" marker-end="url(#cut-ar)"/><path class="arrow" d="M354 150 H400 V130 H464" marker-end="url(#cut-ar)"/><path class="arrow" d="M354 184 H400 V204 H464" marker-end="url(#cut-ar)"/><path class="arrow" d="M354 267 H464" marker-end="url(#cut-ar)"/>
<rect class="stage-ret" x="470" y="36" width="436" height="62" rx="6"/><text x="486" y="72">The whole section</text>
<rect class="stage-ret" x="470" y="106" width="436" height="72" rx="6"/><text x="486" y="132">Words 1 to 300</text>
<rect class="stage-ret" x="470" y="156" width="436" height="72" rx="6"/><rect class="grp-gen" x="472" y="157" width="432" height="21"/><text class="t-gen b" x="486" y="172" style="font-size:12px">50 words repeated in both</text><text x="486" y="208">Words 251 to 500</text>
<rect class="stage-ret" x="470" y="236" width="436" height="62" rx="6"/><text x="486" y="272">The whole section</text>
</svg>
</div>

That turns the 364 documents of the manuals into 4,422 chunks.

## How much splitting affects the answer

Splitting matters whichever search I use, because all three work on the same chunks. And finding the right document is not enough: only some of its chunks reach the model. **If the fact is in another one, the model cannot answer well.**

A real case: I asked what Traefik responds when a request limit is exceeded. The search found the right document, but the chunk with the fact, `HTTP 429`, ranked fifth within that document and only three were passed on. The assistant answered "I don't know".

<div class="rag-grid">
<div class="rag-panel">
<h4>Does the fact reach the model?</h4>
<div class="rag-rows">
<div class="rag-row"><span>1 chunk</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:52.5%"></i></div><span class="rag-val">42</span></div></div>
<div class="rag-row"><span><b>3 chunks</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:83.75%"></i></div><span class="rag-val">67</span></div></div>
<div class="rag-row"><span>5 chunks</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:91.25%"></i></div><span class="rag-val">73</span></div></div>
</div>
<p class="rag-note">Out of 80 questions, by how many chunks I pass from each document.</p>
</div>
<div class="rag-panel">
<h4>Does the answer pass?</h4>
<div class="rag-rows">
<div class="rag-row"><span><b>3 chunks</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:81.25%"></i></div><span class="rag-val">65</span></div></div>
<div class="rag-row"><span>5 chunks</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:83.75%"></i></div><span class="rag-val">67</span></div></div>
</div>
<p class="rag-note">Out of the same 80. With 5, more text arrives and each answer costs half as much again, but it barely improves.</p>
</div>
</div>

What I learned:

- **What mattered most was how many chunks I pass on.** Going from 1 to 3 made the fact arrive in 25 more questions.
- **Fixing the cuts changed almost nothing.** At first I also cut at code comments, because they start with `#` like headings. After the fix, the fact arrives in the same number of questions, 67, and 66 answers pass instead of 65. In 75 of the 80, the chunk with the fact was identical.
- **It did not change which search wins either.** On the manuals, hybrid came first with both ways of splitting.

**What I don't know:** whether 300 words with 50 repeated are good sizes. They were my starting point and I have not compared them with others. Also, these tests were run with hybrid search only, and on the manuals. Both charts are from before I fixed the cuts.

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

## How far I trust the judge

<div class="rag-cards" style="grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr))">
<div class="rag-card">
<h4>My own marks were no yardstick</h4>
<p class="rag-work">I marked 20 answers by hand, and the first judge, <code>gpt-6-luna</code>, agreed with me on 15. The next day I marked them again without looking at my first marks: I also agreed with myself on 15.</p>
</div>
<div class="rag-card">
<h4>So I planted errors</h4>
<p class="rag-work">If I plant the error, I know for certain what must fail. That showed me that a pass mark of 0.8 let through answers with a missing fact, so I raised it to 0.9.</p>
</div>
<div class="rag-card">
<h4>Not every metric sees what is made up</h4>
<p class="rag-work">I planted two lies. DeepEval's built-in faithfulness metric caught only one: it misses what the document never mentions. G-Eval, where I write the criteria, caught both. I use G-Eval.</p>
</div>
</div>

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
<div class="rag-drow"><span><b>Did keyword search handle accents?</b></span><span>No: it cut "contraseña" into "contrase" and "a". I fixed it before the final measurement, without measuring its effect separately.</span><span class="ret">Drop accents before searching</span></div>
</div>

### The detour

<div class="rag-diag">
<div class="rag-drow"><span><b>Would a private chat on my Mac be useful to me?</b></span><span>Without documents, the local model starts answering in about 2 seconds. With documents, in about 29.</span><span class="ret">It says nothing about hybrid search, but that model ended up as my judge</span></div>
</div>

<p class="rag-note">* Measured with the old way of splitting documents: not comparable with the result above.</p>

## What P1 does not prove

- **I don't know whether hybrid gives better answers.** I compared the three searches on whether they find the document. I only evaluated answers with hybrid search and on the manuals; on my notes, none.
- **The questions do not come from real users.** Claude wrote the ones about the manuals, and a local model proposed the ones about my notes. Those are only 30, and half of them avoid the words of the note on purpose, which works against keyword search.
- **I did not check in depth which note answers each question.** The same local model picked them.
- **I have only tested the local judge on planted errors**, not on the answers I marked by hand nor on my notes.

## What was left out

It was in the P1 plan and I did not do it:

- **Comparing chunk sizes.** I have only tried 300 words.
- **Claude as a second judge.** I compared `gpt-6-luna` with a local model.
- **Traces of my other assistants at home.** I have only used Langfuse with single questions from this lab.

## Rules I am keeping

- **Measure on your own documents.** What won on the manuals lost on my notes.
- **If the answer is bad, first look at what reached the model.** Sometimes it answers well with what it has, and what is missing is the fact.
- **Test the judge too.** One that passes everything looks good when almost every answer is good.
- **Rule first, measurement second.** Deciding in advance what counts as an improvement stops you falling for a difference that may be chance.

A made-up example of how I would apply this: before turning on hybrid search in a company's training assistant, I would collect about 30 real questions from employees, write down which document answers each one and measure all three searches.
