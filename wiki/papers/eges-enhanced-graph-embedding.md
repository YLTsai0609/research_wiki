---
title: "Enhanced Graph Embedding with Side Information for Recommendation"
authors: ["Wang, Jiancan", "He, Xiangnan", "Wang, Meng", "Feng, Fuli", "Chua, Tat-Seng"]
year: 2018
venue: "KDD"
source: "https://arxiv.org/abs/1803.02349"
tags: [recsys, graph-learning, embedding, side-information, candidate-generation]
status: done
relevance: high
date_added: 2026-05-27
---

## TL;DR

EGES extends DeepWalk-style graph random walks on item co-occurrence graphs by fusing side information (category, shop, brand) into the item embeddings via a learned weighted aggregation. Applied at Taobao scale, it significantly improved CTR in candidate generation over plain graph embeddings.

## Key Contributions

- Proposes a **weighted sum aggregation** of base item embedding + side-info embeddings using a softmax-normalized attention weight per item
- Demonstrates that side information reduces the **cold-start problem** for new items with few interactions
- Scales to billions of items at Alibaba/Taobao with an efficient training pipeline

## Method Overview

Graph construction → Random walk sampling → Skip-gram training with aggregated embeddings

Each item's final embedding:
```
e_v = Σ_s  α_s · W_s · x_vs
```
where `α_s` is a learned scalar attention weight for side-info type `s`.

![[raw/images/eges-architecture.png]]

## Strengths & Weaknesses

**Strengths**
- Simple aggregation, easy to implement on top of existing graph embedding pipelines
- Side-info weights are interpretable
- Works well for industrial-scale sparse graphs

**Weaknesses**
- Static graph — does not capture temporal dynamics
- Side-info fusion is shallow (single weighted sum, not deep cross)
- Random walk quality depends heavily on graph construction choices

## Related Papers

- [[graph-sage]] — inductive approach vs. EGES transductive
- [[item2vec]] — simpler baseline without graph structure
- [[pinsage]] — Pinterest's production graph embedding

## Related Concepts

- [[graph-embedding]]
- [[side-information-fusion]]
- [[candidate-generation]]
- [[cold-start]]

## Personal Notes

<!-- Your own thoughts. Claude does not touch this section. -->
