### 整體演進一覽

```
2009   MF（Rating Prediction，explicit 5-star，Prize 競賽核心）
           ↓  Grand Prize 未上線，業務轉向串流
           ↓  Progress Prize MF 有上線；串流 behavior 取代 rating 成為核心 signal
2012～2013  Beyond 5 Stars（多演算法 ensemble，implicit streaming signal 取代 rating）
           ↓  OEC 轉型完成
2015   Algorithms + Business Value（Streaming Hours → Retention → $1B revenue）
           ↓  推薦個人化從 what → how
2017～2018  Artwork Personalization（presentation layer 個人化，Bandit + play event）
           ↓  長期 engagement 保護
2018   Calibrated Recommendations（genre portfolio calibration，anti-filter-bubble）
```

---

### 兩條核心演進線

**Line 1：OEC（Overall Evaluation Criterion）演進**

```
RMSE（rating prediction accuracy）（2009）
    → Streaming probability / play event（2012）
    → Streaming hours + Member Retention（2015，$1B/year 量化）
    → Play rate after artwork impression（2017，presentation quality）
    → Long-term genre calibration（2018，sustainable engagement）
```

**Line 2：個人化範疇擴展**

```
What to recommend（item-level rating prediction）（2009）
    → Which row to show first（row-level context bandit）（2012）
    → Why to recommend（evidence selection）（2015）
    → How to present it（artwork personalization）（2017）
    → How diverse should the portfolio be（calibration）（2018）
```

**一個核心觀察：Netflix 是這三家公司中唯一把「商業指標（Retention / Revenue）」和「推薦系統設計」之間的因果鏈條完整文字化並公開的公司。** 2015 年論文中的 Streaming Hours → Retention → $1B revenue 這條鏈，成為後來業界 OTT 推薦系統設計的標準參照框架，包括 Hulu、Tubi、Disney+ 在評估推薦系統 business value 時都在用類似的邏輯——只是大多數沒有公開揭露而已。


### Step 2：完整分析表格（依時間排序）

---

#### Group A — 2009

**《Recommender Systems [Netflix]》**（IEEE Computer, 2009）

|Dimension|內容|
|---|---|
|**Titles & Links**|論文 PDF 直連：[https://datajobs.com/data-science-repo/Recommender-Systems-[Netflix].pdf](https://datajobs.com/data-science-repo/Recommender-Systems-%5BNetflix%5D.pdf) IEEE Xplore：[https://ieeexplore.ieee.org/document/5197422](https://ieeexplore.ieee.org/document/5197422)|
|**Algorithm：Candidate Generation**|**Matrix Factorization（MF）**：把 user-item rating matrix 分解為 user latent factor matrix（U）× item latent factor matrix（V）；以 SGD 或 ALS 在稀疏 explicit rating 上優化；**Neighborhood methods**：user-based CF 和 item-based CF 作為對照和 ensemble 成員|
|**Algorithm：Scoring**|預測公式：`r̂(u,i) = μ + bu + bi + qiᵀpu`；其中 μ = global mean、bu = user bias、bi = item bias、qi/pu = latent factors；**Temporal dynamics**：user bias `bu(t)` 隨時間漂移（用戶口味改變）；item bias `bi(t)` 隨時間漂移（新片剛上線評分偏高）；**Implicit feedback 整合**：把 user 有無互動過的 item 也納入 user factor 計算（不只用評分過的）|
|**Algorithm：Reranking**|論文層面未涉及；競賽層面：最終獲獎解是 **107 個模型的 ensemble**，blending 是 reranking 的一種形式|
|**Serving Method**|Offline batch：預先計算所有 user 的 top-N 推薦，存表後 query 時直接查詢；無 real-time 成分|
|**Data Freshness**|訓練資料：靜態 rating dataset（Netflix Prize 提供的 1 億筆評分）；模型更新：batch 重訓，頻率未說明|
|**Data Quality**|全為 **explicit 5-star rating**；論文明確指出 selection bias（用戶只對看過且有強烈感受的內容評分）；temporal dynamics 是對「評分隨時間變化」的直接回應；implicit feedback 的初步整合嘗試|
|**Scene**|**u2i，Rating Prediction**：預測 user 對未看過 item 的評分，再用分數排序作為推薦依據；場景為 DVD rental 時代的「你可能會喜歡的電影」|
|**⚠️ 上線狀況**|**Grand Prize 獲獎解（107 個 ensemble）：從未上線**。Netflix 官方 2012 年 Tech Blog 明確說明兩個原因：①「additional accuracy gains did not justify the engineering effort」②「our focus had shifted to the next level」——串流業務興起後，**預測 rating 已不再是核心問題，預測 streaming behavior 才是**。但 **2007 年 Progress Prize 解（8.43% 改進，MF + RBM 組合）** 確實有被 Netflix productionize，包括重寫 code、讓模型可以 incrementally retrain。MF 作為技術本身（非競賽 ensemble）在 Netflix 系統中持續使用多年|
|**承上改善**|系統起點，無前文可承；**但這篇的核心歷史意義：確立了 MF 作為工業標準，影響了整個業界（包括 Hulu 2011 的 ItemCF、YouTube 的 CF 系統）**|

---

#### Group B — 2012/04 ～ 2013/11

**《Netflix Recommendations: Beyond the 5 Stars》（Part 1 & Part 2）**
Xavier Amatriain & Justin Basilico，Netflix Personalization Science and Engineering

|Dimension|內容|
|---|---|
|**Titles & Links**|Tech Blog Part 1：[https://netflixtechblog.com/netflix-recommendations-beyond-the-5-stars-part-1-55838468f429](https://netflixtechblog.com/netflix-recommendations-beyond-the-5-stars-part-1-55838468f429) Tech Blog Part 2：[https://netflixtechblog.com/netflix-recommendations-beyond-the-5-stars-part-2-d9b96aa399f5](https://netflixtechblog.com/netflix-recommendations-beyond-the-5-stars-part-2-d9b96aa399f5) Slides（MLConf 2013）：[https://www.slideshare.net/slideshow/mlconf/28382089](https://www.slideshare.net/slideshow/mlconf/28382089)|
|**Algorithm：Candidate Generation**|**六條並行 retrieval 路徑，每條對應不同 row 類型：** ①**Personalized Video Ranker（PVR）**：主力個人化排序，user 行為 + item 特徵輸入的 learning-to-rank，生成「Top Picks for You」類 row 的候選集<br>②**Top-N Video Ranker**：非個人化人氣排序，作為 cold-start 用戶或低行為用戶的 fallback<br>③**Trending Now**：近期 momentum 強的 title（短時窗觀看量快速上升），時效性 signal 驅動<br>④**Continue Watching**：用戶未完播的 title，基於 completion rate 判斷是否應重新呈現（完播率 < 閾值 = 還在追，> 閾值 = 不再推）<br>⑤**Video-Video Similarity（sims）**：**i2i 路徑**，從 user 近期互動的 title 出發，找相似 title 作為候選；原文關鍵段落：「*Similarity is also an important source of personalization in our service. It is used to generate rows of 'adhoc genres' based on similarity to titles that a member has interacted with recently.*」→ 這是「Because You Watched X」row 的底層邏輯：以 seed item 為起點做 item-item retrieval，生成動態 adhoc genre row，row label 由 seed item 決定（即 evidence）；MLE 視角：sims 本質是 i2i retrieval，而非 u2i；row 概念讓 i2i 結果有了直接呈現位置<br>⑥**Page Generation**：頂層 row 排序與選擇，決定哪些 row 出現在 homepage 及其位置（屬於 Reranking 層）|
|**Algorithm：Scoring**|**各路徑獨立 scoring，不共享模型：**<br>PVR scoring：learning-to-rank（features = user history、implicit feedback 向量、item metadata、contextual signals）；<br>sims scoring：**多信號 ensemble 的 item-item 相似度**——4 種 similarity 子模型同時運行並加權融合：(1) metadata/tag similarity（類型、演員、導演等結構化特徵），(2) user play behavior similarity（共同播放的用戶重疊），(3) user rating behavior similarity（共同評分的用戶相關性），(4) graph-based similarity（SimRank 原理：「two objects are similar if they are referenced by similar objects」）；<br>**根本性 OEC 轉移**：2013 Slides 明確揭露 Netflix 已放棄 RMSE（rating accuracy），轉向「streaming probability」作為模型優化目標；rating 降格為眾多 feature 之一，地位與 play event、browse event 並列；5 星評分實質權重大幅降低（2017 年正式廢除改為 thumbs，但此時工程端已提前切換）|
|**Algorithm：Reranking**|**二維重排：Row 排序 × Row 內 Item 排序**<br>①**Row-level（Page Generation 演算法）**：根據 user context（裝置、時間、最近行為）動態調整各 row 的出現順序；不同用戶 homepage 的 row 排列完全不同<br>②**Row 內 item ranking**：每條 row 有獨立的 item 排序邏輯（PVR row 用 LTR 分排；sims row 用 similarity score 排）；**Diversity 約束**（初版）：跨 row 去重，避免同一 title 出現在多個 row|
|**Serving Method**|**Offline precompute + Online assembly 混合架構：** Item-level score（PVR、sims 等）：offline batch 預計算，存入 precomputed table；Homepage assembly：online（request 時）根據 user context 決定 row 順序與最終呈現；**核心架構選擇原因**：item-level scoring 計算量大，必須 offline；row-level ranking 依賴 real-time context（裝置、時間），必須 online；**A/B test infrastructure** 在此階段大規模建立，成為所有演算法上線的標準決策機制|
|**Data Freshness**|**Implicit feedback 近乎 real-time 收集，model 仍是 batch 更新；** 2013 Slides 揭露資料規模（2013 年，40M+ 訂戶）：**50M+ plays/day**（主要 engagement signal）、**5M ratings/day**（explicit，數量遠少於 play）、**3M+ searches/day**；plays 與 ratings 的數量比 = 10:1，implicit 壓倒性優勢；**關鍵數字校正**：5B 是 Q3 2013 累積串流時數（quarterly），非每日 play 事件數|
|**Data Quality**|**Engagement signal 的品質層次（從高到低信噪比）：**<br>①**Re-watch**：用戶重複觀看同一 title，極強正向信號，幾乎無噪<br>②**Completion rate**：完播比例，比點擊可靠；但長片（電影）vs 短片（劇集單集）的完播率定義需分開處理<br>③**Play event**：有開始播放，比 click 可靠（排除縮圖點擊後立刻離開的情況）<br>④**Browse event**：看了但沒播，弱正向信號（有興趣但時機不對），也可能是 false positive<br>⑤**Rating（5-star）**：原文明確說「*a valuable but noisy signal*」——selection bias 嚴重（只有對內容有強烈感受的用戶才評分），且評分行為比播放行為稀疏 10 倍；**Contextual signal 初步引入**：裝置類型（TV vs mobile）、時間（weekday evening vs weekend afternoon）、星期幾 → 不同 context 下用戶的 content preference 不同，開始影響 candidate selection 和 row ordering|
|**Scene**|**Homepage 多 row 二維矩陣（u2i）**：首次完整揭露 Rows × Items 結構；已出現的 row 類型：「Continue Watching」、「Trending Now」、「Because You Watched [X]」（sims）、「Top Picks for You」（PVR）、「[Genre] You Might Like」（adhoc genre from sims）；**Search（u2i + query-aware）**：search results 也納入個人化，非純 keyword match；全平台（TV、mobile、web）homepage 共用同一套 row 架構，只有 row 排序因裝置 context 不同而有差異|
|**承上改善**|承 Group A（MF + rating prediction）：**最根本的架構轉變：從單一 MF 模型 → 六條並行 retrieval 路徑的「演算法動物園」**；OEC 從 RMSE → streaming probability / play event；i2i（sims）首次作為獨立 retrieval 路徑出現，並直接映射為 homepage 上的 adhoc genre row（「Because You Watched X」的 UX 形態）；**明確回答 Grand Prize 未上線的原因**：「additional accuracy gains did not justify the engineering effort」+ 「our focus had shifted」——業務目標已從 rating accuracy 轉移到 streaming engagement，107 個 ensemble 模型的 RMSE 改進對 play event 預測毫無幫助|

---

#### Group C — 2015

**《Algorithms, Value and Measurement at Netflix》**（ACM TMIS, 2015）

|Dimension|內容|
|---|---|
|**Titles & Links**|論文（ACM TMIS）：[https://dl.acm.org/doi/pdf/10.1145/2843948](https://dl.acm.org/doi/pdf/10.1145/2843948) Tech Blog（Personalized Homepage）：[https://netflixtechblog.com/learning-a-personalized-homepage-aa8ec670359a](https://netflixtechblog.com/learning-a-personalized-homepage-aa8ec670359a) Slides（Amatriain @ RecSys/ACM）：[https://www.slideshare.net/xamat/netflix-recommendations-beyond-the-5-stars](https://www.slideshare.net/xamat/netflix-recommendations-beyond-the-5-stars)|
|**Algorithm：Candidate Generation**|**兩層架構正式確立**：①Row generator（每個 row 的候選 items）②Row ranker（哪個 row 排前面）；每個 row generator 是獨立演算法（PVR / Top-N / sims / Trending / Continue Watching）；候選生成層沒有單一 model，是各演算法 parallel 輸出|
|**Algorithm：Scoring**|Row-level：**Contextual Bandit**，根據 user context（時間、裝置、最近行為）決定 row 順序；Item-level（PVR）：learning-to-rank，features 包含 user history + item metadata + contextual signals；**Evidence 系統**：每個推薦結果都有對應的 evidence（row label 就是 evidence，如「Because You Watched X」）|
|**Algorithm：Reranking**|**Diversity 約束**：同一 row 不重複 genre；跨 row 不重複 item；**Freshness 約束**：定期更換已出現多次但未被點選的 item（implicit negative signal）|
|**Serving Method**|**Offline + Online 混合架構**：Item-level scoring offline 預計算；Row-level ordering online 根據 context 決定；**A/B test 是核心決策工具**：每個演算法改動都需 A/B test 驗證，test 週期以週為單位（比 CTR 型公司長，因為要測 retention）|
|**Data Freshness**|Item-level：daily batch；Row-level bandit：online 更新 posterior；**Retention 測量**：需要數週的 A/B test 才能看到 retention 信號，論文明確說「the time scale of our A/B tests might seem long compared to those optimizing CTR」|
|**Data Quality**|**⭐ 核心商業價值分析（本篇最重要的貢獻）**：論文明確建立三個層次的指標關係：<br>①**Streaming hours（觀看時長）** = 最直接的 engagement proxy，可在 A/B test 中短期量測<br>②**Member Retention（留存率）** = 真正的 business OEC，「the time our members spend viewing content is strongly correlated with improving retention」<br>③**Revenue impact**：論文估算推薦系統的商業價值達 **$1B per year**（透過降低 churn rate 實現），而非廣告收益；推薦系統影響 **80% of streamed content**，剩餘 20% 來自 search；**為什麼不用 CTR**：Netflix 論文直接對比「click-through rates（like many other companies）」和自己的 retention-focused metric，明確說明 CTR 是 short-term proxy，Netflix 需要的是 long-term engagement 和 retention|
|**Scene**|**Homepage 完整二維矩陣（u2i）**：Row × Item 的個人化；**Search（query + u2i）**；**Evidence selection**：每個 item 顯示哪條推薦理由（「Because You Watched X」vs「Top Picks for You」）也是個人化的|
|**承上改善**|承 Group B：把多演算法系統正式學術化描述；**最重要的新貢獻：建立了 Streaming Hours → Retention → Revenue 的完整商業價值鏈**；首次把推薦系統的 OEC 從模型層（RMSE）拉升到商業層（churn reduction）；Evidence 系統將「推薦理由」也納入個人化範疇|

---

#### Group D — 2017 ～ 2018

**《Artwork Personalization at Netflix》**（Netflix Tech Blog + RecSys 2018）

|Dimension|內容|
|---|---|
|**Titles & Links**|Tech Blog（主要版）：[https://netflixtechblog.com/artwork-personalization-c589f074ad76](https://netflixtechblog.com/artwork-personalization-c589f074ad76) 論文（RecSys 2018 Extended Abstract）：[https://dl.acm.org/doi/10.1145/3240323.3241729](https://dl.acm.org/doi/10.1145/3240323.3241729) Slides：[https://www.slideshare.net/slideshow/artwork-personalization-at-netflix-fernando-amat-recsys2018-118208854/118208854](https://www.slideshare.net/slideshow/artwork-personalization-at-netflix-fernando-amat-recsys2018-118208854/118208854)|
|**Algorithm：Candidate Generation**|對每部 title 生成多張候選 artwork（不同截圖、構圖重點）；**CV model**：分析每張 artwork 的視覺特徵（人臉比例、場景類型、情緒強度、色調）；候選 artwork pool 由設計師 + CV model 共同建立|
|**Algorithm：Scoring**|**Contextual Bandit（Thompson Sampling）**：對每個 user × title pair 選擇最佳 artwork；Arm = 每張候選 artwork<br>Reward = user 看到 artwork 後是否播放（**play event，非 click**）；<br>Context features = user 的 genre 偏好、過去互動過的 artwork 風格、裝置、時間|
|**Algorithm：Reranking**|不涉及 item ranking，只涉及 artwork selection；但 artwork 選擇影響 **take rate**（點了之後有沒有播放），因此 reward 設計同時考慮 impression → click → play 的完整漏斗|
|**Serving Method**|**Online Bandit serving**：每次 homepage 渲染時，針對每個 item card 做 Thompson Sampling；Offline：Bandit prior 由 batch 訓練；Online：posterior 每次 impression 後更新；**Replay metric**：offline evaluation 方法，用 historical impressions 評估新 model 的 play rate|
|**Data Freshness**|Bandit posterior：**near-realtime 更新**（每次 impression 即更新）；CV feature extraction：batch（靜態圖片不會變）；**Cold-start 問題**：新 title 新 artwork 沒有任何 impression 資料 → 用 CV feature similarity 做 prior|
|**Data Quality**|**Reward signal 設計的核心洞察**：純 CTR（點擊率）被否定——用戶可能因為標題黨 artwork 而點擊但馬上離開；reward = **impression → play completion（downstream engagement）**，確保 artwork 吸引到真正有興趣的用戶；明確區分「吸引點擊的 artwork」vs「吸引觀看的 artwork」，Netflix 只要後者|
|**Scene**|**全 Homepage 的每個 item card（非推薦位個人化）**：不改變推薦「哪部片」，只改變「怎麼呈現這部片」；Search results 頁；Email / push notification 裡的 artwork；**首次把呈現層（presentation layer）納入個人化 pipeline**|
|**承上改善**|承 Group C：Evidence 系統讓 row label 個人化 → Artwork Personalization 讓 item card 視覺呈現個人化；**推薦個人化從「what to recommend」擴展到「how to present it」**；Bandit 從 Group C 的 row-level 下沉到 item-level artwork|

---

#### Group E — 2018

**《Calibrated Recommendations》**（RecSys 2018）

| Dimension                          | 內容                                                                                                                                                                                                                                                                                                  |
| ---------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | 論文 PDF：[https://dl.acm.org/doi/pdf/10.1145/3240323.3240372](https://dl.acm.org/doi/pdf/10.1145/3240323.3240372) Slides：[https://www.slideshare.net/slideshow/calibrated-recommendations/119981934](https://www.slideshare.net/slideshow/calibrated-recommendations/119981934)                       |
| **Algorithm：Candidate Generation** | 沿用既有系統（MF / deep embedding）；Calibration 作用在 reranking 層，不改變候選生成                                                                                                                                                                                                                                     |
| **Algorithm：Scoring**              | 沿用既有 relevance score；**新增 Calibration score**：衡量當前推薦結果的 genre distribution 與 user 歷史觀看的 genre distribution 之間的 **KL divergence**（`KL(p                                                                                                                                                              |
| **Algorithm：Reranking**            | **Greedy Calibration Reranking**：每次選下一個推薦 item 時，同時考慮 relevance score 和加入該 item 後 portfolio 是否更接近目標 genre 分布；最終 score = `(1-λ) × relevance + λ × calibration`<br>λ 控制 accuracy vs calibration 的 tradeoff<br>區分 **long-term interest**（過去 1 年觀看紀錄，代表穩定偏好）vs **short-term interest**（最近 2 週，代表當前情境偏好），可加權混合 |
| **Serving Method**                 | **Post-candidate Greedy reranking**：在 candidate 縮小到幾百個之後執行；Batch serving；計算量可控（greedy 逐一選取，非 combinatorial optimization）                                                                                                                                                                            |
| **Data Freshness**                 | User genre distribution：定期 batch 更新；Short-term window（2 週）vs Long-term window（1 年）分別維護；Reranking 本身是 online（每次 request 時執行）但 genre distribution 是 offline 計算的                                                                                                                                       |
| **Data Quality**                   | **User preference 的新表示方式**：不用 latent factor（黑盒），改用「user 歷史 genre 分布」（可解釋）；論文揭示 relevance-only 優化導致的 **filter bubble**：long-tail genre 被系統性壓制，用戶反映「怎麼都是同類型」；**Long vs Short-term 的 tension**：user 長期喜歡 Action，短期在追 Drama → 系統需要判斷要 honor 哪個                                                          |
| **Scene**                          | **Homepage 主推薦 row 的 reranking（u2i）**；解決的是長期使用後的 filter bubble 和 genre 單一化問題；**多樣性（Diversity）× 準確度（Accuracy）的 tradeoff 正式化**                                                                                                                                                                        |
| **承上改善**                           | 承 Group C：Streaming hours 和 Retention 是 OEC → 但純 relevance 優化長期會導致 genre 窄化，最終傷害 retention（用戶覺得膩）→ Calibration 是對 long-term retention 的主動保護；**這篇是 Netflix 推薦系統從「短期 engagement」向「長期用戶健康」演進的標誌性論文**                                                                                                   |