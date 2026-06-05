
### 整體演進一覽

```
2015  Human Curation + ConvNet（Curation Graph 作為核心 signal，i2i Related Pins）
           ↓  系統 3 年演進揭露 + Deep Learning 引入
2017  Related Pins Evolution + Pin2Vec → DNN（batch serving 成瓶頸）
2017  Pixie（Hadoop → Real-time Graph Random Walk，serving 革命）
           ↓  embedding 品質升級
2018  PinSage（GCN + MapReduce，3B nodes，工業級 embedding）
           ↓  user side 問題浮現
2020  PinnerSage（Multi-interest User Embedding，Ward Clustering + Medoid）
           ↓  staleness + temporal modeling
2022  PinnerFormer（Transformer + Dense All-Action Loss，batch 接近 realtime）
```

---

### 兩條核心演進線

**Line 1：Item Representation 演進**

```
Co-occurrence count（PinJoin）（2015）
    → Hand-crafted features + ConvNet（2015–2017）
    → Pin2Vec word2vec-style embedding（2016）
    → PinSage GCN embedding（graph structure + node features）（2018）
    → PinSage embedding 沿用至今（作為基礎設施）
```

**Line 2：User Representation 演進**

```
Query = source pin（i2i，無 user model）（2015）
    → Session pins as query（Pixie random walk）（2017）
    → Single user embedding（average of action embeddings）（2018）
    → PinnerSage：Multi-interest clusters + Medoid（2020）
    → PinnerFormer：Transformer sequence + dense loss（2022）
```

**一個核心觀察：Pinterest 的技術演進有一個清晰的雙軌邏輯——Item side（PinSage）先達到足夠的品質後，才能支撐 User side（PinnerSage、PinnerFormer）做更精細的建模。** 兩條線在 2020 年後充分整合：PinnerSage 和 PinnerFormer 都依賴 PinSage embedding 作為 item representation 的基礎。這種「先把 item 表示搞定，再深化 user 建模」的順序，是有意為之的技術路線，也是 Pinterest 推薦系統論文序列中最清晰的一條脈絡。


## Pinterest 推薦系統技術演進：完整分析

### Step 1：Grouping

| Group                                                          | 文章 / 連結                                                                                                                                                                                                                                                                                      | 時間                | 依據                                                                                                   |
| -------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------- | ---------------------------------------------------------------------------------------------------- |
| **Group A**「Related Pins 起源 + Human Curation」                  | 論文：[Human Curation and Convnets（arXiv 2015）](https://arxiv.org/abs/1511.04003)                                                                                                                                                                                                               | 2015/11           | 獨立論文，Related Pins 的第一篇正式學術發表，描述 Curation Graph + ConvNet 結合的 i2i 架構                                  |
| **Group B**「Related Pins 三年演進全景」                               | 論文：[Related Pins at Pinterest: The Evolution of a Real-World Recommender System（WWW 2017）](https://arxiv.org/abs/1702.07969) ＋ Engineering Blog：[Applying Deep Learning to Related Pins（2017）](https://medium.com/pinterest-engineering/applying-deep-learning-to-related-pins-a6fee3c92f5e) | 2017/02 ～ 2017/09 | WWW 2017 論文是 2014–2017 年系統演進的完整回顧；Engineering Blog 同期發表，深入描述 deep learning 在 Related Pins 的落地，主題高度互補 |
| **Group C**「Pixie：大規模 Real-time Graph 推薦」                      | 論文：[Pixie（arXiv 2017 / WWW 2018）](https://arxiv.org/abs/1711.07601)                                                                                                                                                                                                                          | 2017/11           | 獨立論文，解決的是 serving 層的 scale 問題（Hadoop → real-time graph random walk），與 Group B 的 algorithm 演進是正交的兩個維度 |
| **Group D**「PinSage：工業級 GCN Embedding」                         | 論文：[PinSage（arXiv 2018 / KDD 2018）](https://arxiv.org/abs/1806.01973) ＋ Engineering Blog：[PinSage: A new GCN for web-scale recommender systems](https://medium.com/pinterest-engineering/pinsage-a-new-graph-convolutional-neural-network-for-web-scale-recommender-systems-88795a107f48)    | 2018/06 ～ 2018/11 | 論文為正式 KDD 發表；Engineering Blog 為同期工程師視角補充，描述 MapReduce inference 等 production 細節，互為補充                 |
| **Group E**「PinnerSage：多興趣 User Embedding」                     | 論文：[PinnerSage（arXiv 2020 / KDD 2020）](https://arxiv.org/abs/2007.03634) ＋ Engineering Blog：[PinnerSage Engineering Blog](https://medium.com/pinterest-engineering/pinnersage-multi-modal-user-embedding-framework-for-recommendations-at-pinterest-bfd116b49475)                            | 2020/07 ～ 2020/08 | 論文與 Blog 為同一系統的正式版與工程版，一週內發出，互相對應                                                                    |
| **Group F**「PinnerFormer：Transformer 序列建模 User Representation」 | 論文：[PinnerFormer（arXiv 2022 / KDD 2022）](https://arxiv.org/abs/2205.04507)                                                                                                                                                                                                                   | 2022/05           | 獨立論文，上線於 2021 年秋，2022 年在 KDD 正式發表                                                                    |

---

### Step 2：完整分析表格（依時間排序）

---

#### Group A — 2015/11

| Dimension                          | 內容                                                                                                                                                                                                                                                                                                                                                                                                |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | 論文 PDF：[https://arxiv.org/pdf/1511.04003](https://arxiv.org/pdf/1511.04003) arXiv 頁：[https://arxiv.org/abs/1511.04003](https://arxiv.org/abs/1511.04003)                                                                                                                                                                                                                                          |
| **Algorithm：Candidate Generation** | **PinJoin（Curation Graph Co-occurrence）**：統計哪些 pin 被用戶 co-save 到同一個 board；board 內的 pin co-occurrence 構成候選相關 pin 的原始池；由此產生一張 item-item 相關表（annotation-based CF）；補充：metadata-based 候選（title、description text 的 TF-IDF 相似度）                                                                                                                                                                          |
| **Algorithm：Scoring**              | **Learning-to-Rank 框架**：把 CF-based 的 co-occurrence score 和 content-based 的 visual/text feature 合併為 ranking features；**ConvNet Visual Features**：用 VGG-style CNN 提取 pin image 的視覺 embedding，計算 image 相似度作為 ranking signal；feature 組合：co-occurrence count + image similarity（ConvNet）+ text similarity（metadata）                                                                                    |
| **Algorithm：Reranking**            | 論文描述的是整體 ranking pipeline；最終輸出為 Related Pins 列表，無額外 reranking 步驟描述                                                                                                                                                                                                                                                                                                                                |
| **Serving Method**                 | Offline batch：PinJoin 相關表定期預計算；online query 時查表並 re-score；**非 real-time**，屬於 precomputed result serving                                                                                                                                                                                                                                                                                           |
| **Data Freshness**                 | PinJoin co-occurrence table：定期 batch 更新（頻率未說明）；ConvNet feature：靜態（圖片不變則 feature 不變）；**沒有 user-level real-time 成分**                                                                                                                                                                                                                                                                                |
| **Data Quality**                   | **核心洞見：Human Curation Signal > 純 CF**：論文證明 pinning（用戶主動把 pin 存到 board）是比 click 更強的 intent signal；board 內的 co-occurrence 代表用戶認為這兩個 pin「屬於同一個 topic」，語義上高度相關；**Engagement metric 定義**：「percentage of users clicking off-site or saving recommended content in one day given they see at least one Pin Recommendation」（非 CTR，而是有意義的 downstream action）；A/B test 結果：May 2015 後 engagement rate 提升 50% |
| **Scene**                          | **i2i：Related Pins**，用戶點開一個 pin closeup 時，右側出現的相關推薦；超過 20% 的 page view 來自這個場景                                                                                                                                                                                                                                                                                                                     |
| **承上改善**                           | 系統起點，無前文可承；**關鍵貢獻：確立 Pinterest 推薦系統的 DNA——Human Curation Graph 是核心 signal，不是傳統 user-item 行為矩陣**                                                                                                                                                                                                                                                                                                   |

---

#### Group B — 2017/02 ～ 2017/09

| Dimension                          | 內容                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | 論文（WWW 2017）：[https://arxiv.org/abs/1702.07969](https://arxiv.org/abs/1702.07969) Engineering Blog（Deep Learning）：[https://medium.com/pinterest-engineering/applying-deep-learning-to-related-pins-a6fee3c92f5e](https://medium.com/pinterest-engineering/applying-deep-learning-to-related-pins-a6fee3c92f5e)                                                                                                                                     |
| **Algorithm：Candidate Generation** | **三年演進史（2014→2017）：**<br>Phase 1（2014）：純 annotation-based CF，用 board co-occurrence 產生候選<br>Phase 2（2015）：加入 content-based visual features（ConvNet），構成 Group A 的系統<br>Phase 3（2016）：**Pin2Vec**（word2vec-style pin embedding），把 pin 映射到 dense embedding space，用 ANN 查找語義相近的 candidate<br>Phase 4（2017）：**Deep Learning 全面整合**：用 multi-task DNN（同時訓練 click prediction + save prediction）生成 pin embedding，替代前幾代的 heuristic feature combination                     |
| **Algorithm：Scoring**              | **Phase 1–2**：Logistic Regression 作為 ranking model，feature = co-occurrence count + visual similarity + text similarity<br>**Phase 3**：Pin2Vec embedding 的 cosine similarity 直接作為 relevance score<br>**Phase 4（Deep Learning）**：Multi-task DNN，input = pin content features（image embedding + text embedding + metadata）+ context（source pin features）；output = click probability + save probability；兩個 task 共享 bottom layers，各自有 task-specific top layer |
| **Algorithm：Reranking**            | Diversity constraint：避免 Related Pins 列表中出現視覺外觀過於相似的 pin；**Feedback loop 防治**：論文明確描述 Related Pins 系統面臨的 feedback loop 問題（被推薦的 pin 有更多曝光 → 更多 engagement → 系統繼續推 → 長尾 pin 被系統性壓制），並採用 exploration strategy 緩解                                                                                                                                                                                                                                        |
| **Serving Method**                 | **Legacy（2014–2016）**：Hadoop batch job 每日計算全量 pin-pin relevance table，serving 時查表；**Phase 4 問題**：DNN 的 inference 計算量讓 batch pipeline 無法在 24 小時內跑完全量 3B pin；**→ 觸發了 Group C（Pixie）的 real-time 系統需求**                                                                                                                                                                                                                                                |
| **Data Freshness**                 | 2014–2016：Daily batch（Hadoop）；新 pin 上架後需等到下一次 batch 才有 Related Pins（cold-start 問題）；Deep learning 引入後 staleness 更嚴重 → real-time serving 成為 priority                                                                                                                                                                                                                                                                                                 |
| **Data Quality**                   | **三年演進帶來的 data quality 認知升級**：Feedback loop 是最大的 data quality 威脅；保留 long-tail pin 的曝光機會需要 exploration；**Engagement 指標演進**：從 CTR → 「save + click combined engagement」→「downstream repins」（save 後有沒有繼續擴散）；**Long-term engagement 比 short-term click 更能反映推薦品質**                                                                                                                                                                                       |
| **Scene**                          | **i2i：Related Pins**，全場景（桌面、Mobile、Email）；**Related Pins 佔 Pinterest 全站 40% 以上的 user engagement**                                                                                                                                                                                                                                                                                                                                                  |
| **承上改善**                           | 承 Group A：ConvNet + LTR → Pin2Vec embedding → Multi-task DNN；確立 deep embedding 取代 hand-crafted feature 的方向；**揭示 Hadoop batch serving 已成為 scaling 瓶頸，為 Pixie 埋下伏筆**                                                                                                                                                                                                                                                                                 |

---

#### Group C — 2017/11

| Dimension                          | 內容                                                                                                                                                                                                                                                                                                                                                                        |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | 論文 PDF：[https://arxiv.org/pdf/1711.07601](https://arxiv.org/pdf/1711.07601) arXiv 頁：[https://arxiv.org/abs/1711.07601](https://arxiv.org/abs/1711.07601)                                                                                                                                                                                                                  |
| **Algorithm：Candidate Generation** | **Pixie Random Walk**：在 Pinterest 的 Bipartite Graph（3B nodes，17B edges）上執行 personalized random walk；query = user 當前 session 的互動 pin 集合（最近 board actions）；random walk 從 query pin 出發，沿 edge 隨機遊走，記錄訪問頻率；訪問頻率最高的 pin → candidate set；**Graph Pruning**：對每個 query pin 計算「相關 board 的 diversity」，裁剪掉相關 board 過度集中的 edge（避免熱門 board 壟斷 walk 路徑），額外提升 58% recommendation quality |
| **Algorithm：Scoring**              | Random walk 的 visit count 即為 relevance score；**Biased Walk**：對不同 edge 加權（recent save > old save；engaged board > passive board）；最終結果依 visit count 排序作為候選輸出，再交給 downstream ranking model                                                                                                                                                                                    |
| **Algorithm：Reranking**            | Pixie 本身是 Candidate Generation 系統，不做 reranking；Downstream ranking 沿用既有 DNN scoring model                                                                                                                                                                                                                                                                                  |
| **Serving Method**                 | **這篇的核心貢獻是 Serving 架構的根本性變革**：Hadoop batch（D+1）→ **Real-time single-server**<br>單台 server 在 60ms 內完成 random walk，1,200 QPS<br>graph 常駐記憶體（整張 3B node 圖放進 RAM）<br>支援 real-time query（user 當前 session 的 pin 直接作為 query，不需要 batch 預計算）；graph 定期 incremental update（新 pin / 新 board 可以快速加入，不需要重跑整個 batch）                                                                              |
| **Data Freshness**                 | **Real-time：**用戶當前 session 的行為立即反映在 query 中；Graph edge 更新：near-realtime（新 save 在幾分鐘內加入 graph）；**解決了 Group B 的 cold-start 問題**：新 pin 一旦被 save 到 board，立即有 edge，立即可以被 random walk 訪問到                                                                                                                                                                                       |
| **Data Quality**                   | **Graph Pruning 解決 popularity bias**：熱門 board 有大量 edge，如果不做 pruning，random walk 會被熱門 board 吸走，推薦結果會集中在熱門 pin；pruning 讓 walk 可以探索到語義相關但不那麼熱門的 pin；**Visit count 天然包含 diversity**：random walk 的隨機性讓結果不會只有一種風格的 pin                                                                                                                                                          |
| **Scene**                          | **i2i + u2i（session-based）**：Related Pins（i2i，source pin 作為 query）；Homepage（u2i，user 最近行為的 pin set 作為 query）；Shopping / Ads（item-to-item 相關推薦）；**核心突破：第一次讓 Pinterest 推薦系統真正做到 real-time，user 動作後幾秒內就能反映在推薦結果**                                                                                                                                                            |
| **承上改善**                           | 承 Group B：Hadoop batch serving 瓶頸 → Pixie real-time graph serving；演算法本身（random walk）比 DNN embedding 簡單，但 serving 速度提升讓整體系統 engagement 提升 50%；**關鍵教訓：serving freshness 有時比 algorithm sophistication 更重要**                                                                                                                                                                  |

---

#### Group D — 2018/06 ～ 2018/11

|Dimension|內容|
|---|---|
|**Titles & Links**|論文（KDD 2018）：[https://arxiv.org/abs/1806.01973](https://arxiv.org/abs/1806.01973) 論文 PDF：[https://arxiv.org/pdf/1806.01973](https://arxiv.org/pdf/1806.01973) Engineering Blog：[https://medium.com/pinterest-engineering/pinsage-a-new-graph-convolutional-neural-network-for-web-scale-recommender-systems-88795a107f48](https://medium.com/pinterest-engineering/pinsage-a-new-graph-convolutional-neural-network-for-web-scale-recommender-systems-88795a107f48)|
|**Algorithm：Candidate Generation**|**PinSage（GCN-based embedding）**：對每個 pin 學習一個 dense embedding，融合 graph 結構（鄰居 pin 的資訊）+ node features（image embedding + text embedding）；**Random Walk-based neighborhood sampling**：不用 full graph Laplacian，改用 random walk 採樣每個 node 的「重要鄰居」（訪問頻率最高的 k 個），解決了 GCN 在十億節點 graph 上的 scalability 問題；**Curriculum training（Harder-and-harder negatives）**：訓練時逐漸增加難度——先用隨機 negative，再用「語義相近但不相關」的 hard negative，提升 embedding 的鑑別能力|
|**Algorithm：Scoring**|PinSage embedding 的 cosine similarity 作為 i2i relevance score；embedding 建好後，ANN（Approximate Nearest Neighbor）查詢最相近的 pin；embedding 可以跨任務複用（Related Pins、Search、Shopping、Ads 全部用同一套 PinSage embedding）|
|**Algorithm：Reranking**|沿用既有 downstream ranking model；PinSage 的主要貢獻在 Candidate Generation 的 embedding quality|
|**Serving Method**|**MapReduce offline inference**：對 2B+ pins 生成 embedding，整個過程用 MapReduce decompose：<br>Map：每個 node 投影到 latent space<br>Join：把 neighbor embeddings 送到對應的 parent node<br>Reduce：aggregation 生成 embedding；幾百台機器，數小時內完成全量 2B pin 的 embedding；embedding 結果存入 ANN index（類似 Annoy / HNSW），online query 時直接查；不是 real-time inference，而是 **daily batch embedding + real-time ANN query**|
|**Data Freshness**|Embedding：**Daily batch**（每天重新跑一次全量 MapReduce inference）；ANN index：隨 embedding 更新；新 pin 的 embedding：次日才有（daily batch 的限制）；**注意：Pixie 是 real-time graph walk，PinSage 是 daily batch embedding，兩者在 Pinterest 系統中並存，各有分工**|
|**Data Quality**|訓練資料：7.5B examples（pin pair + label），圖規模 3B nodes / 18B edges；**Hard negative mining**：從同一 board 的其他 pin 或 semantic neighborhood 中採樣 hard negative，防止 embedding 只學到粗粒度的 topic separation；**Multi-task 潛力**：同一個 embedding 用於 Related Pins、Search、Shopping 的實驗都有正向結果，代表 embedding 學到了通用語義|
|**Scene**|**i2i：Related Pins、Search、Shopping、Ads**（同一套 embedding 供多場景使用）；embedding 成為 Pinterest item representation 的統一基礎設施|
|**承上改善**|承 Group B 的 Pin2Vec / DNN embedding：hand-crafted feature + LR → **graph-aware GCN embedding**；相比 Group C（Pixie 的 visit count），PinSage 的 embedding 包含了 neighborhood aggregation 的語義資訊，品質更高；**GCN 首次真正在工業級規模（3B nodes）上落地，解決了學術 GCN 無法 scale 的問題**|

---

#### Group E — 2020/07 ～ 2020/08

|Dimension|內容|
|---|---|
|**Titles & Links**|論文（KDD 2020）：[https://arxiv.org/abs/2007.03634](https://arxiv.org/abs/2007.03634) 論文 PDF：[https://cs.stanford.edu/people/jure/pubs/pinnersage-kdd20.pdf](https://cs.stanford.edu/people/jure/pubs/pinnersage-kdd20.pdf) Engineering Blog：[https://medium.com/pinterest-engineering/pinnersage-multi-modal-user-embedding-framework-for-recommendations-at-pinterest-bfd116b49475](https://medium.com/pinterest-engineering/pinnersage-multi-modal-user-embedding-framework-for-recommendations-at-pinterest-bfd116b49475)|
|**Algorithm：Candidate Generation**|**PinnerSage（Multi-interest User Embedding）**：不再用單一 user embedding 代表整個 user，改用多個 embedding（每個代表一個 interest cluster）；**Ward Hierarchical Clustering**：對 user 最近的行為 pin（repins + clicks）的 PinSage embedding 做 hierarchical clustering，自動決定 cluster 數量（不設固定 K）；**Medoid 作為 cluster 代表**：選 cluster 內最接近 centroid 的那個 pin（Medoid）作為代表，而非計算 centroid average；online serving 時從多個 cluster 中各選一個 Medoid，分別做 ANN query，結果合併|
|**Algorithm：Scoring**|每個 interest cluster 有一個 **importance score**（基於 cluster size、recency、action type）；online serving 時 sample top-K clusters（按 importance），對每個 cluster 的 medoid 做 ANN query；多個 cluster 的結果合併後，交給 downstream ranking model scoring|
|**Algorithm：Reranking**|論文未詳述；downstream ranking 沿用既有系統|
|**Serving Method**|**Batch + Online 混合**：Batch（daily）：Ward Clustering 跑在全量 user 的歷史行為上，輸出每個 user 的 cluster set + medoid；Online（request 時）：sample clusters → ANN query per cluster → merge candidates；**Medoid 的 caching 優勢**：medoid 本身是 pin ID，embedding 已存在 ANN index，不需要額外儲存 user-specific embedding，大幅降低儲存成本；**Batch + Online 並行**：論文描述有兩個版本：batch version（最近幾週行為）+ online version（最近幾個 action，即時反應），兩個版本的 cluster 合併使用|
|**Data Freshness**|Batch clustering：**Daily**（整週行為 → cluster）；Online version：**Near-realtime**（最近幾個 action 即時更新）；兩個版本合併使用，balance long-term stability 和 short-term responsiveness|
|**Data Quality**|**核心問題：Single user embedding 的 interest collapse**——用戶同時喜歡「食譜 + 登山裝備 + 室內設計」，average embedding 落在三個 interest 之間，哪個都不代表；Ward Clustering 強制把行為分到語義一致的 cluster，每個 cluster 的 Medoid 精確代表一個具體 interest；**Medoid vs Centroid**：centroid 是 average vector，不對應任何真實 pin；medoid 是真實 pin，embedding 高品質，且可以作為「推薦理由」直接展示給 user（可解釋性）；**A/B test**：Pinterest 全站多個 surface 均有顯著 engagement 提升|
|**Scene**|**u2i：Homepage（多 interest 個人化召回）**；Related Pins（user context-aware）；Notifications；Search 個人化|
|**承上改善**|承 Group D（PinSage）：PinSage 解決了 item embedding 的品質問題 → PinnerSage 解決了 user embedding 的 multi-interest 問題；**從 item-side 深化轉移到 user-side 深化**；**Interest collapse 是單一 user embedding 系統的根本性缺陷，PinnerSage 是第一個在 Pinterest scale 上系統性解決這個問題的方案**|

---

#### Group F — 2022/05（上線 2021 秋）

|Dimension|內容|
|---|---|
|**Titles & Links**|論文（KDD 2022）：[https://arxiv.org/abs/2205.04507](https://arxiv.org/abs/2205.04507) 論文 PDF：[https://arxiv.org/pdf/2205.04507](https://arxiv.org/pdf/2205.04507) ACM DL：[https://dl.acm.org/doi/10.1145/3534678.3539156](https://dl.acm.org/doi/10.1145/3534678.3539156)|
|**Algorithm：Candidate Generation**|**PinnerFormer（Transformer-based sequential user embedding）**：把 user 最近 N 個行為作為 sequence，每個行為 = PinSage embedding（item side）+ meta features（action type, surface, timestamp, action duration）；Transformer（causal masking）encode sequence → 在每個時間步輸出一個 user embedding；最終 user embedding 供 ANN query 做候選生成|
|**Algorithm：Scoring**|User embedding × item embedding（PinSage）的 dot product 作為 relevance score；**Dense All-Action Loss**：訓練目標不是預測「下一個 action」，而是預測「未來 28 天所有 positive action」；每個 sequence position 都有對應的 future action label，所有 position 的 loss 同時 backprop（「Dense」的含義）；相比 next-action prediction，dense loss 讓每個 training example 貢獻更多 gradient，收斂更快，且 representation 更適合 batch serving|
|**Algorithm：Reranking**|沿用既有系統|
|**Serving Method**|**核心貢獻：用 Dense All-Action Loss 解決 batch serving 的 staleness 問題**；傳統 sequential model（SASRec 等）需要 streaming infrastructure：每次 user 有新 action 就重新 encode sequence → 昂貴且複雜；PinnerFormer 設計為 **daily batch inference**（每天跑一次全量 user 的 sequence encoding），但 dense loss 的訓練方式讓 daily batch 的品質接近 real-time 的水準；論文量化：batch inference（daily）vs real-time inference 的 Recall@10 差距：SASRec 差 13.9%，PinnerFormer 差只 8.3%|
|**Data Freshness**|User embedding：**Daily batch**（每天更新一次）；**PinnerFormer 的關鍵設計哲學：透過 training objective 的設計（dense all-action loss），讓 daily batch embedding 的效果接近 realtime**；2021 年秋季上線後，A/B test 顯示 user retention 和 engagement 均有顯著提升|
|**Data Quality**|**28-day future window > 14-day**：實驗證明預測更長的未來窗口效果更好，因為 label 更多，training 更充分；**Positive-only training**：只用 positive signal（click, save, watch > 10s），不用 explicit negative（hide 等），因為 negative signal 噪聲較大；**In-batch negatives + random negatives**：訓練時的 negative 來自 batch 內其他 user 的 target pin，讓 model 學習在 embedding space 中 push away 不相關的 pin|
|**Scene**|**u2i：全 Pinterest 場景（Homepage、Related Pins、Search 個人化、Notifications）**；PinnerFormer 取代 PinnerSage 成為 user representation 的核心，供所有需要 user embedding 的下游系統使用|
|**承上改善**|承 Group E（PinnerSage）：Ward Clustering → **Transformer sequence modeling**，能夠捕捉 action 的時間順序和上下文關係（PinnerSage 的 clustering 不考慮順序）；**解決了 PinnerSage 的 batch staleness 問題**（daily batch 的 cluster 無法感知用戶當天的行為漂移）→ Dense all-action loss 讓 batch embedding 在 staleness 問題上大幅改善；**從 multi-interest clustering → sequential temporal modeling，是 user representation 從靜態到動態的升級**|