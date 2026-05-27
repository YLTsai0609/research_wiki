---
title: "Graph Embedding"
tags: [graph-learning, embedding, recsys]
---

## Definition

Graph embedding is the process of learning low-dimensional dense vector representations for nodes (and optionally edges) in a graph, such that structural proximity and relational patterns in the graph are preserved in the embedding space.

## Why It Matters

In recommendation systems, items and users can be modeled as nodes in a co-occurrence or interaction graph. Graph embeddings capture higher-order co-occurrence signals that simple matrix factorization misses — e.g., "items that are 2 hops away but frequently co-occur in the same sessions."

## Core Approaches

| Method | Key Idea |
|--------|----------|
| DeepWalk | Random walk + Skip-gram |
| Node2Vec | Biased random walk (BFS/DFS balance) |
| LINE | Preserves 1st and 2nd order proximity |
| GraphSAGE | Inductive, aggregates neighbor features |
| EGES | Graph walk + side-information fusion |

## Papers Using This Concept

- [[eges-enhanced-graph-embedding]]

## See Also

- [[side-information-fusion]]
- [[candidate-generation]]
- [[ann-search]]
