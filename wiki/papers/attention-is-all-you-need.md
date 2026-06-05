---
title: "Attention Is All You Need"
authors: [Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin]
year: 2017
venue: "NeurIPS"
source: "https://arxiv.org/abs/1706.03762"
tags: [nlp, attention, transformer]
status: done
relevance: high
date_added: 2026-06-05
---

## TL;DR

提出 **Transformer**，完全捨棄 RNN 和 CNN，純用 self-attention 做 sequence-to-sequence。
在 WMT 2014 英德翻譯上達到 28.4 BLEU，比當時 SOTA 高出 2+ BLEU，且訓練成本低一個數量級。

## Key Contributions

- 提出第一個純 attention 的 sequence transduction 架構（無 recurrence、無 convolution）
- **Scaled Dot-Product Attention**：`Attention(Q,K,V) = softmax(QKᵀ/√d_k)V`，以 √d_k 縮放避免梯度消失
- **Multi-Head Attention**：8 個 head 並行學習不同 subspace 的表示，最後 concat 再線性投影
- **Sinusoidal Positional Encoding**：`PE(pos,2i) = sin(pos/10000^(2i/d_model))`，使模型能感知相對位置
- 理論分析：self-attention 的 sequential ops 為 O(1)，路徑長度 O(1)，優於 RNN 的 O(n)

## Method Overview

![[fig01.png]]

**Encoder**（6 層，每層兩個 sublayer）：
1. Multi-Head Self-Attention
2. Position-wise Feed-Forward（d_ff = 2048）

每個 sublayer 都包 residual connection + LayerNorm。

**Decoder**（6 層，每層三個 sublayer）：
1. Masked Multi-Head Self-Attention（防止 attend 到未來位置）
2. Encoder-Decoder Cross-Attention（query 來自 decoder，key/value 來自 encoder output）
3. Position-wise Feed-Forward

**超參數（base model）**：d_model=512，h=8，d_k=d_v=64，N=6，dropout=0.1

**訓練**：Adam（β₁=0.9, β₂=0.98），warmup_steps=4000，label smoothing ε=0.1，8×P100，12 小時（base）/ 3.5 天（big）

![[fig02.png]]

## Strengths & Weaknesses

**Strengths**
- 完全可並行化，訓練速度大幅快於 LSTM/GRU
- O(1) 的任意位置依賴路徑，長距離依賴學習能力強
- Ablation 證實 8 heads > 1 head（+0.9 BLEU），架構設計有充分實驗支撐

**Weaknesses**
- Self-attention 的計算複雜度是 O(n²·d)，序列很長時記憶體爆炸
- Positional Encoding 是固定函數，對超出訓練長度的序列外推能力有限
- 生成仍是 autoregressive（sequential），inference 速度受限

## Related Papers

- [[eges-enhanced-graph-embedding]] — 同樣使用 attention weighting 做 side-information 融合

## Related Concepts

- [[wiki/concepts/attention-mechanism]] — scaled dot-product & multi-head attention 的核心機制
- [[wiki/concepts/transformer-architecture]] — 本文提出的完整架構
- [[wiki/concepts/positional-encoding]] — sinusoidal vs learned 的比較
