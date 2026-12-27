---
title: Does hybrid search actually help?
description: I measured the same hybrid search on technical manuals and on my own notes. It narrowly won on one and made results worse on the other.
hide:
  - navigation
---

# Does hybrid search actually help?

**It depends. When one of the two search methods is very bad, it drags the other one down, and you are better off keeping only the good one.** On my notes, the good one was semantic search. On a set of technical manuals, however, hybrid came first, though not by much.

## The question

An assistant that answers from your documents has to find them first. There are two common ways to search:

- **Keyword search** finds texts that contain the same words as the question.
- **Semantic search** finds texts about the same thing, even if they use other words.

**Hybrid search** runs both and merges the two lists. It sounds like it can only help. On this very site I explained [why my system uses both](rag.md#why-both), and also admitted that I had never measured it.

So I measured it.

## The test

I ran the same three search methods over two very different collections:

- **Manuals:** the public documentation of Traefik, Immich and Home Assistant, with 100 questions.
- **My notes:** 566 personal notes, with 30 questions. Everything ran on my Mac Mini, and I only publish averages and counts here.

For each question, the document that answers it was written down beforehand. I also set the rule before measuring: hybrid had to beat the better of the other two by a specific margin to count as the winner.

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
<p class="rag-note">Out of 100 questions.</p>
</div>
<div class="rag-panel">
<h4>My notes: semantic wins</h4>
<div class="rag-rows">
<div class="rag-row"><span>Keyword</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:50%"></i></div><span class="rag-val">15</span></div></div>
<div class="rag-row"><span><b>Semantic</b></span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="ret" style="width:76.7%"></i></div><span class="rag-val">23</span></div></div>
<div class="rag-row"><span>Hybrid</span><div class="rag-meter"><div class="rag-bar rag-bar--tall"><i class="muted" style="width:60%"></i></div><span class="rag-val">18</span></div></div>
</div>
<p class="rag-note">Out of 30 questions. It is a hint, not proof.</p>
</div>
</div>

I got both predictions wrong. On the manuals I expected keyword search to win, and it came last. On my notes I expected hybrid to win, and it made worse what semantic search already did well on its own.

## Why it drags

The hybrid search I tested merges the lists with a very common method, *reciprocal rank fusion*. It ignores how confident each method is, looks only at each document's position, and **rewards whatever appears in both lists**.

That helps when both lists are partly right. Two real questions about the Immich manual, with the position of the right document:

<div class="rag-grid">
<div class="rag-panel">
<p><b>What format does <code>IMMICH_TRUSTED_PROXIES</code> expect?</b></p>
<div class="rag-rows">
<div class="rag-row"><span>Keyword</span><span class="rag-val">11th</span></div>
<div class="rag-row"><span>Semantic</span><span class="rag-val">14th</span></div>
<div class="rag-row"><span><b>Hybrid</b></span><span class="rag-val"><span class="rag-tag rag-tag--ret">1st</span></span></div>
</div>
</div>
<div class="rag-panel">
<p><b>How can I hide some private photos so they only open with a code?</b></p>
<div class="rag-rows">
<div class="rag-row"><span>Keyword</span><span class="rag-val">not found</span></div>
<div class="rag-row"><span><b>Semantic</b></span><span class="rag-val"><span class="rag-tag rag-tag--ret">1st</span></span></div>
<div class="rag-row"><span>Hybrid</span><span class="rag-val">4th</span></div>
</div>
</div>
</div>

In the first one, neither method was sure, but both had the document on their list. Merging them takes it to the top.

In the second, semantic search was already right. Keyword search did not find the document, so others that were on both lists overtook it. With this method and lists of 20, any document on both lists beats the first of a single one.

There were 14 questions where semantic search found the document and keyword search did not have it in its top 20. **In all 14, hybrid did worse than semantic search.** What differs between the two collections is how often that happens: 6 out of 100 on the manuals and 8 out of 30 on my notes.

## How people ask matters too

On the manuals, almost all of hybrid's advantage comes from questions with an exact name, such as a configuration variable: it gets 39 of 48 right, against 31 for semantic search. On questions in everyday language they almost tie, 33 against 31 out of 52.

On my notes, the trouble is in the everyday-language questions. Out of 15, keyword search puts the right note first in only 2, and hybrid drops from semantic search's 8 to 4.

## What I would tell someone about to turn it on

Don't turn it on by default. First:

1. **Collect about 30 real questions** from your users and write down which document answers each one.
2. **Measure each method separately.** Look at how often one of them does not find the document at all.
3. **If both work reasonably well, try hybrid** and compare it with the better of the two.
4. **If one is very bad, keep the good one.** On my notes that was semantic search; on your documents it could be the other.

A made-up example: a company's training assistant. If employees ask "when does course SEG-204 expire?", hybrid may help, because there is an exact code. If most of them ask "do I have to repeat the safety training?", it may get in the way.

## How far this goes

- **I measured whether each search finds the document, not whether the final answer gets better.** I did not compare the assistant's answers from one search with those from another.
- **The win on the manuals is not proven.** It barely clears the margin I set, and with 100 questions the difference could still be chance.
- **That semantic search wins on my notes is a hint, not proof.** There are only 30 questions, on a single collection. Against hybrid it did better in 10 and worse in 3, and ruling out luck [would take 12 against 3](../metodologia/optimizar-rag.md#step-5-a-real-improvement-or-luck). The result says that hybrid does not always help, not that it always hurts on personal notes.
- **The test on my notes works against keyword search.** Half of the questions were asked to avoid the words in the note. Part of the drop may come from that, and I have not measured how much.
- **The questions did not come from users.** Claude wrote the ones for the manuals. A local model proposed the ones for my notes and also picked the right notes: I checked that the questions made sense, but did not check every note in depth.
- **It is a single fusion method**, with no extra weight for either side. And it is a search engine built for this experiment, not the one I use every day at home.

I also tried having a language model reorder the results, and [it helped a lot](../learning-log/2026-11-27-reranker-llm.md). I measured that with an earlier version of the search engine, so those numbers can't be compared with the ones on this page.

## The full numbers

??? note "MRR by type of question"

    MRR is 1 if the right document always comes first, 0.5 if it always comes second, and so on. The margin I set was 0.05.

    | Manuals (100) | Exact name | Everyday language | All |
    | --- | ---: | ---: | ---: |
    | Keyword | 0.797 | 0.560 | 0.673 |
    | Semantic | 0.791 | 0.721 | 0.755 |
    | **Hybrid** | **0.885** | **0.736** | **0.808** |

    | My notes (30) | Exact name | Everyday language | All |
    | --- | ---: | ---: | ---: |
    | Keyword | 0.900 | 0.197 | 0.548 |
    | **Semantic** | **1.000** | **0.700** | **0.850** |
    | Hybrid | 0.947 | 0.445 | 0.696 |

    Hybrid minus semantic: +0.053 on the manuals, with a 95% interval from −0.008 to 0.114, which includes zero. On my notes, −0.154.

    Keyword: BM25. Semantic: local `bge-m3` embeddings. Fusion: RRF with k = 60 over the top 20 documents of each list. Measured on 27 December 2026.

The code, the 100 questions about the manuals and the log of every experiment are in [`ai-engineering-lab`](https://github.com/miquelblanch/ai-engineering-lab/tree/main/projects/p1-rag-evals-lab). The questions about my notes are not published. The map of the whole project is in my notes section: [P1 at a glance](../apuntes/p1-en-un-vistazo.md).
