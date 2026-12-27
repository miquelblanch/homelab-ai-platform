---
title: How to tune a RAG, step by step
description: A repeatable process for fitting a RAG to a given set of documents, with the rule behind each decision and what is measured and what is not.
hide:
  - navigation
---

# How to tune a RAG, step by step

A RAG is an assistant that searches your documents before answering. No single setup works for everyone: in my tests, the search that won on technical manuals lost on my own notes. What you can repeat is **the way to find the right one**.

**The idea in one sentence:** prepare an exam, see where the fact gets lost, change one thing only, and keep it only if it passes a rule written beforehand.

This method comes from a single project, [my P1 lab](../apuntes/p1-en-un-vistazo.md), completed with what others recommend. Every part carries a label:

<div class="rag-legend">
<span><span class="rag-tag rag-tag--yes">Measured in P1</span> I tried it and have the numbers</span>
<span><span class="rag-tag rag-tag--mid">Untested</span> other sources recommend it or it is my own judgement, but I have not measured it</span>
</div>

## The process at a glance

<div class="rag-scroll">
<svg class="rag-svg" viewBox="0 0 920 372" role="img" aria-label="Six steps. One, decide what good means. Two, clean the documents. Three, prepare the exam. Four, measure a simple version. Five, a loop: see where the fact gets lost, change one piece, then measure and decide. Six, confirm with questions kept aside and keep watching.">
<defs><marker id="met-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>
<rect class="stage" x="14" y="14" width="200" height="82" rx="10"/><text class="b" x="114" y="48" text-anchor="middle">1. Decide what “good” is</text><text class="t-muted" x="114" y="72" text-anchor="middle" style="font-size:12px">accuracy, wait and cost</text>
<rect class="stage" x="245" y="14" width="200" height="82" rx="10"/><text class="b" x="345" y="48" text-anchor="middle">2. Clean the documents</text><text class="t-muted" x="345" y="72" text-anchor="middle" style="font-size:12px">copies, formats, languages</text>
<rect class="stage" x="476" y="14" width="200" height="82" rx="10"/><text class="b" x="576" y="48" text-anchor="middle">3. Prepare the exam</text><text class="t-muted" x="576" y="72" text-anchor="middle" style="font-size:12px">questions and a judge</text>
<rect class="stage" x="707" y="14" width="200" height="82" rx="10"/><text class="b" x="807" y="48" text-anchor="middle">4. Measure the simplest</text><text class="t-muted" x="807" y="72" text-anchor="middle" style="font-size:12px">your starting point</text>
<path class="arrow" d="M214 55 H241" marker-end="url(#met-ar)"/><path class="arrow" d="M445 55 H472" marker-end="url(#met-ar)"/><path class="arrow" d="M676 55 H703" marker-end="url(#met-ar)"/>
<path class="arrow" d="M807 96 V116 H124"/>
<rect class="grp-ret" x="14" y="134" width="662" height="224" rx="10"/>
<path class="arrow" d="M124 116 V174" marker-end="url(#met-ar)"/>
<text class="t-ret b" x="144" y="160">5. Improve, going round</text>
<rect class="stage-ret" x="30" y="178" width="188" height="92" rx="10"/><text class="b" x="124" y="214" text-anchor="middle">See where</text><text class="b" x="124" y="234" text-anchor="middle">the fact gets lost</text>
<rect class="stage-ret" x="251" y="178" width="188" height="92" rx="10"/><text class="b" x="345" y="214" text-anchor="middle">Change</text><text class="b" x="345" y="234" text-anchor="middle">one piece only</text>
<rect class="stage-ret" x="472" y="178" width="188" height="92" rx="10"/><text class="b" x="566" y="214" text-anchor="middle">Measure and decide</text><text class="t-muted" x="566" y="236" text-anchor="middle" style="font-size:12px">by the rule already written</text>
<path class="arrow" d="M218 224 H247" marker-end="url(#met-ar)"/><path class="arrow" d="M439 224 H468" marker-end="url(#met-ar)"/>
<path class="link-ret" d="M566 270 V314 H124 V274" marker-end="url(#met-ar)"/><text class="t-muted" x="345" y="338" text-anchor="middle" style="font-size:12px">another round, until you reach what you decided in step 1</text>
<rect class="stage-gen" x="707" y="178" width="200" height="92" rx="10"/><text class="t-gen b" x="807" y="214" text-anchor="middle">6. Confirm and watch</text><text class="t-muted" x="807" y="238" text-anchor="middle" style="font-size:12px">with questions kept aside</text>
<path class="arrow" d="M660 224 H703" marker-end="url(#met-ar)"/>
</svg>
</div>

## Steps 1 to 4: before touching anything

<div class="rag-cards">
<div class="rag-card">
<h4>1. Decide what “good” is</h4>
<div class="rag-tags"><span class="rag-tag rag-tag--mid">Untested</span></div>
<p class="rag-work">Write down how many answers must be right, how long people can wait, how much it can cost and which documents can't leave your network.</p>
<p class="rag-work"><b>Rule:</b> if everything fits in about 500 pages, first try giving it all to the model. You may not need a RAG <a href="#sources">[1]</a>.</p>
</div>
<div class="rag-card">
<h4>2. Clean the documents</h4>
<div class="rag-tags"><span class="rag-tag rag-tag--yes">Partly measured in P1</span></div>
<p class="rag-work">Remove copies and old versions. See which formats, languages and codes there are. Then <b>read 20 chunks after cutting</b>.</p>
<p class="rag-work"><b>Why:</b> my program made bad cuts in 105 of 364 documents and split words with accents. Nothing warned me.</p>
</div>
<div class="rag-card">
<h4>3. Prepare the exam</h4>
<div class="rag-tags"><span class="rag-tag rag-tag--yes">Partly measured in P1</span></div>
<p class="rag-work">Real questions, each with its document, the sentence that holds the fact and the right answer. And a judge to grade the answers.</p>
<p class="rag-work"><b>Rule:</b> 30 questions to start and see the big failures; 100 or more to choose between similar options. For me, 100 were not enough to prove a small difference.</p>
</div>
<div class="rag-card">
<h4>4. Measure the simplest version</h4>
<div class="rag-tags"><span class="rag-tag rag-tag--mid">Untested</span></div>
<p class="rag-work">Cut at headings, with 300 words at most. Use semantic search alone and pass 3 chunks from each of the top 5 documents.</p>
<p class="rag-work"><b>Rule:</b> this is a starting point, not a recommendation. Every piece you add has to earn its place.</p>
</div>
</div>

### An exam that doesn't fool you

- **Mix ways of asking:** with exact names (“what does <code>forwardAuth</code> do?”) and in everyday language. Look at the results separately, because the average hides which one fails. <span class="rag-tag rag-tag--yes">Measured in P1</span>
- **Include questions your documents don't answer.** There the right answer is “I don't know”, which models find hard [[2]](#sources). Mine all had an answer. <span class="rag-tag rag-tag--mid">Untested</span>
- **Keep some aside and don't look at them until the end**, say 40 out of 100. If you always choose with the same questions, you end up fitting the RAG to that exam [[3]](#sources). In P1 I kept 80 aside, but used them several times. <span class="rag-tag rag-tag--mid">Not fully tested</span>
- **Examine the judge too.** Give it good answers and others with errors you planted. That is how I found out that, with the pass mark at 0.8, the first judge I tried let through 8 of 40 errors; at 0.9, none. <span class="rag-tag rag-tag--yes">Measured in P1</span>
- **If a model writes the questions, review them.** Out of 10 generated, I could use 4 in one test and 3 in another. <span class="rag-tag rag-tag--yes">Measured in P1</span>

## Step 5: see where the fact gets lost

Don't start with whichever piece is in fashion. Take the failed questions and ask yourself the following, **in this order**. The first “no” tells you what to change.

<div class="rag-diag">
<div class="rag-drow rag-drow--head"><span>Ask yourself</span><span>If the answer is no</span><span>What to change</span></div>
<div class="rag-drow"><span><b>1. Is the fact in your documents?</b></span><span>There is nothing to tune.</span><span class="ret">Add the document, or accept an “I don't know”</span></div>
<div class="rag-drow"><span><b>2. Does search bring the right document?</b></span><span>Search is failing.</span><span class="ret">Type of search, embedding model, reranking</span></div>
<div class="rag-drow"><span><b>3. Does the chunk with the fact reach the model?</b></span><span>The choice of chunks is failing.</span><span class="ret">How many chunks you pass, how you cut</span></div>
<div class="rag-drow"><span><b>4. Is the answer right?</b></span><span>The model had the fact and didn't use it well.</span><span class="gen">Instructions, model or less text</span></div>
<div class="rag-drow"><span><b>5. Do you agree with the grade?</b></span><span>The judge is failing, not the RAG.</span><span>Fix the judge and examine it again</span></div>
</div>

**A real case.** In P1 there were 12 questions where the fact did not arrive, whichever way I cut. In 7, the right document was there, but other chunks of it were passed. In 4, not even the document was there. In the last one, the saved data does not say. A better search could clearly help only in 4: the main problem was elsewhere. <span class="rag-tag rag-tag--yes">Measured in P1</span>

## Step 5: change one piece only

If you change two things at once, you won't know which one helped [[4]](#sources). The pieces are in the order the fact travels through them: **if you change one, measure the ones below it again.**

<div class="rag-scroll">
<table class="rag-matrix">
<thead><tr><th>Piece</th><th>What to compare</th><th>Keep it if…</th><th>What I saw in P1</th></tr></thead>
<tbody>
<tr class="grp grp-ret"><td colspan="4">Search: free or nearly, no answers generated</td></tr>
<tr><td><b>Cut</b></td><td>Two or three sizes, for example 150, 300 and 600 words, passing the same total amount of text</td><td>the fact reaches the model in more questions</td><td><span class="rag-tag rag-tag--mid">Sizes, untested</span><br>Others did see differences <a href="#sources">[5]</a>. I only fixed the bad cuts: 67 of 80 before and after.</td></tr>
<tr><td><b>Embeddings</b></td><td>Yours and one alternative you can run</td><td>it wins on <i>your</i> documents, not on a public leaderboard</td><td><span class="rag-tag rag-tag--yes">Measured</span><br>A tie. The public benchmark put one of the two 10 points ahead. *</td></tr>
<tr><td><b>Type of search</b></td><td>Keyword, semantic and hybrid</td><td>it beats the <b>better</b> of the other two, not their average</td><td><span class="rag-tag rag-tag--yes">Measured</span><br>Right document in first place. Manuals: hybrid 72, semantic 62, keyword 56, out of 100. My notes: semantic 23, hybrid 18, keyword 15, out of 30.</td></tr>
<tr><td><b>Reranking</b></td><td>With and without a second model that orders the results</td><td>it improves and the wait fits what you set</td><td><span class="rag-tag rag-tag--yes">Measured</span><br>The right one comes first in 88 of 100, instead of 74. In exchange, the slowest take almost 4 seconds more. *</td></tr>
<tr><td><b>How many chunks</b></td><td>1, 3 and 5 per document</td><td>the fact arrives <b>and</b> more answers pass</td><td><span class="rag-tag rag-tag--yes">Measured</span><br>The fact arrives in 42, 67 and 73 of 80. But 67 answers pass with 5 and 65 with 3, and each one costs half as much again. I stayed at 3. *</td></tr>
<tr class="grp grp-gen"><td colspan="4">Answer: costs money or time, so it comes later</td></tr>
<tr><td><b>Instructions and model</b></td><td>Two versions, with the same chunks</td><td>more answers pass, without making things up or holding back too much</td><td><span class="rag-tag rag-tag--mid">Untested</span><br>I didn't compare answers between types of search either, only whether they found the document.</td></tr>
</tbody>
</table>
</div>

<p class="rag-note">* Measured before fixing the cuts: not comparable with the other figures.</p>

**Two filters, the free one first.** Check whether the fact reaches the model more often. Only if it does, pay to generate and grade answers. You need both: with 5 chunks the fact arrived in 6 more questions, but only 2 more answers passed. <span class="rag-tag rag-tag--yes">Measured in P1</span>

## Step 5: a real improvement, or luck?

**Write the rule before measuring**, with two numbers: how much it has to improve, and how much you are willing to pay or wait. If you are fixing a clear bug, it only has to not get worse.

To avoid mistaking luck for improvement, look only at **the questions that change**: how many get better and how many get worse. This table says how many improvements you need:

<div class="rag-scroll">
<table class="rag-matrix" style="min-width:0">
<thead><tr><th>Get worse</th><th>0</th><th>1</th><th>2</th><th>3</th><th>5</th><th>10</th><th>14</th></tr></thead>
<tbody><tr><td><b>Must improve</b></td><td>6</td><td>8</td><td>10</td><td>12</td><td>15</td><td>23</td><td style="min-width:0">28</td></tr></tbody>
</table>
</div>

<p class="rag-note">This is the sign test, at 95% confidence. It only counts how many change, not by how much. I did not decide with it in P1: I applied it afterwards, because it is the simplest way to check.</p>

Applied to my own results, it is demanding:

<div class="rag-diag">
<div class="rag-drow"><span><b>From 1 to 3 chunks</b></span><span>11 more answers pass and none stops passing.</span><span class="ret">Clear improvement</span></div>
<div class="rag-drow"><span><b>Hybrid against semantic, on the manuals</b></span><span>24 better, 14 worse. It would take 28.</span><span class="gen">Not proven</span></div>
<div class="rag-drow"><span><b>Semantic against hybrid, on my notes</b></span><span>10 better, 3 worse. It would take 12.</span><span class="gen">Points that way, doesn't prove it</span></div>
<div class="rag-drow"><span><b>From 3 to 5 chunks</b></span><span>3 answers better, 1 worse.</span><span class="gen">Could be luck</span></div>
</div>

**If it isn't clear, stay with the simplest and cheapest option**, or gather more questions.

**When to stop:** when you reach what you decided in step 1, or when no change aimed at the main failure passes the rule.

## Step 6: confirm and watch

<div class="rag-tags"><span class="rag-tag rag-tag--mid">Untested</span></div>

1. **Run the questions you kept aside once.** A slightly lower score is normal. If it collapses, you had fitted the RAG to the exam.
2. **Write down the setup and the results together**, so you can go back.
3. **Once people use it, read their failed questions** and add them to the exam.
4. **Repeat the exam** when the documents, the model or the way people ask changes.

## An example from start to finish

Made up, to see the method at work: a company's training assistant.

<div class="rag-diag">
<div class="rag-drow"><span><b>1. Decide</b></span><span>85% of answers right and a wait under 5 seconds.</span><span>The rule: the table above must say it isn't luck</span></div>
<div class="rag-drow"><span><b>2. Clean</b></span><span>Of 400 documents, 30 are old versions.</span><span>Out</span></div>
<div class="rag-drow"><span><b>3. Examine</b></span><span>100 real questions from employees.</span><span>60 for tuning and 40 kept aside</span></div>
<div class="rag-drow"><span><b>4. Measure the simplest</b></span><span>36 of 60 pass.</span><span>Of the 24 failures, in 12 the chunk doesn't arrive, in 8 the document isn't found and in 4 the answer is bad</span></div>
<div class="rag-drow"><span><b>5. First round:</b> pass 5 chunks instead of 3</span><span>11 improve and 1 gets worse: 46 of 60.</span><span class="ret">It stays</span></div>
<div class="rag-drow"><span><b>5. Second round:</b> now finding the document fails most, above all with codes like “SEG-204”. Hybrid search</span><span>7 improve and none gets worse: 53 of 60, 88%.</span><span class="ret">It stays, and 85% is reached</span></div>
<div class="rag-drow"><span><b>6. Confirm</b></span><span>With the 40 kept aside, 34 pass, 85%.</span><span class="ret">Ready to try with users</span></div>
</div>

Here passing 5 chunks pays off, and in P1 it didn't. That is the reason to measure instead of copying someone else's setup.

## How far I trust this method

- **It comes from a single project**, with one search engine, some technical manuals and my notes.
- **I have not followed it from start to finish.** It is the order I would use now, not the one I followed.
- **The questions in P1 did not come from real users**, so that part of the exam is the least tested.
- **Some options are missing because I haven't touched them:** giving one search more weight than the other when mixing them, which in one study beat the method I used [[6]](#sources), adding context to each chunk [[1]](#sources), or rewriting the question before searching.

## Sources

The overall order matches Microsoft's guide, which also evaluates each phase separately and recommends preparing questions the documents don't answer [[7]](#sources).

1. Anthropic, [*Contextual Retrieval*](https://www.anthropic.com/engineering/contextual-retrieval): when giving the model everything is enough, and why to test the number of chunks.
2. Chen et al., [*Benchmarking LLMs in Retrieval-Augmented Generation*](https://arxiv.org/abs/2309.01431): models struggle to reject what they can't answer.
3. Google Research, [*The reusable holdout*](https://research.google/blog/the-reusable-holdout-preserving-validity-in-adaptive-data-analysis/): what happens when the questions kept aside are reused.
4. Google Cloud, [*Optimizing RAG retrieval*](https://cloud.google.com/blog/products/ai-machine-learning/optimizing-rag-retrieval): one single change between tests.
5. Chroma, [*Evaluating Chunking Strategies for Retrieval*](https://www.trychroma.com/research/evaluating-chunking): on the same texts, chunks of 400 tokens with no overlap found more than chunks of 800 with 400 repeated.
6. Bruch et al., [*An Analysis of Fusion Functions for Hybrid Retrieval*](https://arxiv.org/abs/2210.11934): mixing with weights beat *reciprocal rank fusion*.
7. Microsoft, [*Designing and developing a RAG solution*](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide).

The P1 numbers are in [`ai-engineering-lab`](https://github.com/miquelblanch/ai-engineering-lab/tree/main/projects/p1-rag-evals-lab) and in the case study [Does hybrid search actually help?](../case-studies/hybrid-search.md)
