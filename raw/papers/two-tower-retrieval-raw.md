# [RAW] Two-Tower Model for Retrieval

source: https://research.google/pubs/pub48840/
date_dropped: 2026-05-27
status: unprocessed

---

## Quick Notes (Human)

- Google's industrial two-tower model for YouTube recommendations
- Separate towers for query (user) and item, trained with in-batch softmax
- Key trick: streaming fresh data for training

## Abstract (Pasted)

We present a two-tower neural network architecture for large-scale retrieval. The model consists of a query tower encoding user context and an item tower encoding item features, with dot-product similarity at serving time.

## Figures to Screenshot

- Figure 2: overall architecture
- Table 1: offline metrics comparison

---

<!-- 
  DROP ZONE: paste raw notes, quotes, abstract here.
  Claude will process this into wiki/papers/ and clean it up.
  Do NOT edit the wiki/ output directly — edit here and re-run Claude.
-->
