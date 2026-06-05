# Company Profile

Tubi 不是一家中國公司，它是一家總部位於美國的流媒體公司。
以下是關於 Tubi 公司背景的具體細節：
總部與背景：Tubi 於 2014 年在美國舊金山成立。
2020 年，美國媒體巨頭福斯公司（Fox Corporation）宣布收購 Tubi。
業務主體：它是一個主要針對北美用戶提供免費廣告支持的流媒體平台。
中國團隊：Tubi 在北京設有分公司（北京比圖科技有限公司），主要作為研發中心。

這個中國團隊並非總部的補充，而是深度參與技術研發。總結來說，Tubi 是美國起源並由美國媒體公司持有的企業，但在中國設有主要的工程技術研發團隊。
# Timeline

2020/08  Exploration & Diversity（Bandit + DPP reranking）
2020/09  系統初期：Popularity ranking + A/B test infra
              ↓ 個人化方向確立
2021/02  ML at Tubi（CF + Beaming cold-start）
              ↓ Content understanding 深化
2022/09  Project Spock + GBDT/DNN ranking 確認（70+ models）
              ↓ Retrieval 成為瓶頸
2023/07  Multi-Interest Real-time Retrieval（Popularity→MF→Two-Tower→Multi-Interest）
2023/09  Beyond Labels / Genre Spectrum（item feature 精細化）
              ↓ 系統規模增大，monitoring 成為必要
2024/01  Recommender System Monitoring（pipeline reliability）


#### Group A — 2020/09

**《I am the first ML Engineer, now what?》**（Tubi Tech Blog, 2020）

| Dimension                          | 內容                                                                                                                              |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | [I am the first ML Engineer, now what?](https://code.tubitv.com/i-am-the-first-machine-learning-engineer-now-what-b9ca1d1540a4) |
| **Algorithm：Candidate Generation** | Popularity-based 召回：依 country / genre 過濾後，用 watch hours 排序縮小候選集                                                                 |
| **Algorithm：Scoring**              | Watch hours（1d / 3d / 7d），recent > old；強調需排除被推薦曝光後虛高的 watch hours（natural watch hours only）                                     |
| **Algorithm：Reranking**            | 無描述                                                                                                                             |
| **Serving Method**                 | Offline batch precompute；popularity list 預先計算好，request 來時直接查表                                                                   |
| **Data Freshness**                 | Daily batch；1d watch hours 效果優於 7d，資料越新越好                                                                                       |
| **Data Quality**                   | 明確意識到 feedback loop：被推薦的 title 有虛高 watch hours → 須用自然產生的觀看資料；A/B test 作為決策依據                                                    |
| **Scene**                          | Homepage ranking（非個人化的 popularity ranking），適用所有用戶，尤其是新用戶                                                                        |
| **承上改善**                           | 系統起點，無前文可承                                                                                                                      |

#### Group B — 2020/08 ～ 2021/02

**《ML at Tubi + Exploration & Diversity in Recommender Systems》**（PyTorch Blog + SlideShare, 2020–2021）

| Dimension                          | 內容                                                                                                                                                                                                                                                                              |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | [ML at Tubi（PyTorch Blog）](https://medium.com/pytorch/machine-learning-at-tubi-powering-free-movies-tv-and-news-for-all-51499643018e) ＋ [Exploration & Diversity（SlideShare）](https://www.slideshare.net/JayaKawale/exploration-and-diversity-in-recommender-systems-237852372) |
| **Algorithm：Candidate Generation** | Collaborative Filtering（Matrix Factorization）；Spock embedding（content-based）作為補充；Beaming：content embedding 投影到 CF latent space，讓新 title 繼承 warm item 的鄰域位置                                                                                                                      |
| **Algorithm：Scoring**              | CF dot product（user vector × item vector）；Contextual Bandit（Thompson Sampling / UCB）；GBDT + DNN（提及，細節未公開）                                                                                                                                                                       |
| **Algorithm：Reranking**            | **Diversity reranking 公式公開揭露：**<br>`rerankScore = (1 - λ) × relevancyScore + λ × diversityScore`<br>DPP（Determinantal Point Process）用於多樣性計算                                                                                                                                           |
| **Serving Method**                 | Offline：CF batch precompute + Spock embedding batch inference；Online：Contextual Bandit real-time serving（context = past viewing history + time of day + country/DMA）                                                                                                            |
| **Data Freshness**                 | Offline CF：batch（頻率未說明）；Bandit posterior：online 更新                                                                                                                                                                                                                              |
| **Data Quality**                   | Implicit feedback（watch/click）的 bias 問題明確提出：position bias、recommendation feedback loop；提出 Counterfactual Evaluation（IPS，Inverse Propensity Scoring）作為 offline 評估去偏方法；Online 指標：**Streaming（觀看時長）、Retention（留存）**，非 CTR                                                          |
| **Scene**                          | u2i Homepage 全場景（returning user + new user）；Container/row ordering；cold-start new titles（Beaming）                                                                                                                                                                               |
| **承上改善**                           | 承 Group A：Popularity ranking → 加入 CF 個人化；新增 diversity reranking 解決相關性過高造成的列表同質化；新增 Bandit 解決 cold-start 與 exploration 問題                                                                                                                                                        |

#### Group C — 2021/02 ～ 2022/09

**《Project Spock: Content Understanding with Deep Learning》**（PyTorch Blog + SlideShare, 2021–2022）

| Dimension                          | 內容                                                                                                                                                                                                                                                      |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | [Project Spock（PyTorch Blog）](https://medium.com/pytorch/project-spock-at-tubi-understanding-content-using-deep-learning-for-nlp-2b102ca25ed9) ＋ [ML at Tubi 2022（SlideShare）](https://www.slideshare.net/slideshow/machine-learning-at-tubi/252890858) |
| **Algorithm：Candidate Generation** | Spock Platform 生成多種 embedding（Doc2Vec, BERT, ELMO, Autoencoder, Multi-task DNN, Actor/Genre/Demo embedding）；**70+ models** 共同構建 homepage；Two-tower 架構引入（SlideShare 明確提及）；Distilled models 供新用戶使用                                                        |
| **Algorithm：Scoring**              | **GBDT + DNN 明確確認**（SlideShare Slide 14）；user features + past interactions 作為 scoring input；Offline metrics：NDCG, NMRR, Precision@K；Online metrics：Streaming, Retention                                                                                 |
| **Algorithm：Reranking**            | Image Ranking（封面圖個人化）列為獨立 ML module；Container/row ranking 獨立 model                                                                                                                                                                                      |
| **Serving Method**                 | Batch：Databricks + Spark + S3/Delta Lake；Spock embedding offline inference；MLeap 讓 Spark model 在 low-latency serving 環境運行；Online feature store 供 near-realtime user feature 更新                                                                          |
| **Data Freshness**                 | Embedding：週期性 batch 更新；User feature：near-realtime（online feature store）；Model training：batch（週期未公開）                                                                                                                                                     |
| **Data Quality**                   | Multi-source content knowledge：metadata + reviews（sentiment）+ CV（poster/trailer）+ subtitles + NLP synopsis；「Embedding Menagerie」：不同任務用不同 embedding，非單一表示；Transformer-based fusion 取代 simple averaging（解決 averaging 損失語境資訊的問題）                           |
| **Scene**                          | u2i Homepage 全場景；i2i cold-start（Beaming Universe→Tubiverse）；Image ranking（artwork 個人化）；Search；Notifications；Container ranking                                                                                                                           |
| **承上改善**                           | 承 Group B：CF 的 user vector 用 Spock multi-modal embedding 強化 item representation；Two-tower 正式引入取代純 MF；加入 image ranking 作為新的個人化 module                                                                                                                    |

#### Group D — 2023/07

**《Powering Personalized Binge-Watching: Multi-Interest Real-time Retrieval》**（Tubi Tech Blog, 2023）

| Dimension                          | 內容                                                                                                                                                                                                                                                                                                                        |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | [Powering Personalized Binge-Watching](https://code.tubitv.com/powering-personalized-binge-watching-a-journey-of-real-time-multi-interest-based-retrieval-8aa39ed127a)                                                                                                                                                    |
| **Algorithm：Candidate Generation** | **完整 Retrieval 演進史：**<br>Stage 1：Popularity-based（country / language / genre / external measures）<br>→ Stage 2：MF dot product<br>→ Stage 3：Two-tower（user embedding + item embedding ANN）<br>→ Stage 4：**Multi-interest retrieval**（多個 user interest vector，每個 vector 分別 ANN 查詢，結果合併）；Spock embedding 作為 item side feature 注入 two-tower |
| **Algorithm：Scoring**              | Retrieval 的 score = user interest vector × item embedding 的內積（dot product）；Multi-interest：對每個 interest cluster 分別計算 affinity，取 max 或 sum 後進 ranking                                                                                                                                                                       |
| **Algorithm：Reranking**            | 文章未描述（Retrieval 聚焦文章）                                                                                                                                                                                                                                                                                                     |
| **Serving Method**                 | **Real-time retrieval**：用戶 request 進來時 online 計算；ANN index 預先建好，online query；Multi-interest vector 並行查詢後 merge；引用 PinnerSage 作為 multi-interest 設計靈感                                                                                                                                                                       |
| **Data Freshness**                 | **Near-realtime**：用戶最近行為即時反映到 interest vector；ANN index：定期更新（頻率未說明）；Retrieval 從 daily batch → real-time serving 是這篇的核心 infra 改進                                                                                                                                                                                           |
| **Data Quality**                   | 明確指出 MF 的兩個瓶頸：①user vector 儲存量太大；②單一 user vector 無法表達多元興趣；Multi-interest 解決 interest collapse（單一向量被多個興趣平均後失去精準度）                                                                                                                                                                                                          |
| **Scene**                          | u2i Homepage（returning user 個人化召回）；Autoplay 候選生成；new user 仍用 popularity-based                                                                                                                                                                                                                                             |
| **承上改善**                           | 承 Group C：Two-tower → Multi-interest（解決單一 user vector 的 interest collapse）；Batch retrieval → Real-time retrieval（解決 compute 和 personalization 的 tradeoff）；引入 PinnerSage 概念到 AVOD 場景                                                                                                                                       |

#### Group E — 2023/09

**《Beyond Labels: Leveraging Deep Learning and LLMs for Content Metadata》**（RecSys 2023）

| Dimension                          | 內容                                                                                                                                                             |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | [Beyond Labels: Leveraging Deep Learning and LLMs for Content Metadata（RecSys 2023）](https://arxiv.org/abs/2309.08787)                                         |
| **Algorithm：Candidate Generation** | Genre Spectrum 提升 item-side feature 表達，間接改善 content-based retrieval 的相似度計算精準度                                                                                  |
| **Algorithm：Scoring**              | Genre Spectrum 作為 ranking model 的 item feature：將 binary genre label 改為連續分布向量，讓 scoring model 能更精細地描述 item 的風格                                                  |
| **Algorithm：Reranking**            | LLM 輔助 row/container 主題生成（homepage 2D grid 的 row label 個人化）                                                                                                    |
| **Serving Method**                 | Offline：Deep learning model + LLM inference 生成 genre spectrum；結果存為 item feature，供 ranking model 使用                                                             |
| **Data Freshness**                 | Batch：新 title 上架時觸發 inference，生成 genre spectrum；非 realtime                                                                                                     |
| **Data Quality**                   | 核心貢獻：傳統 binary genre label（Horror: 0/1）→ **連續 genre 分布**（Horror: 0.8, Thriller: 0.6, Drama: 0.3）；解決一部片跨多 genre 時 label 表達不足的問題；LLM 協助生成更語義豐富的 row 主題 label     |
| **Scene**                          | i2i（genre-based item similarity）；u2i Homepage row 組織；Cold-start new title 的初始 genre representation                                                             |
| **承上改善**                           | 承 Group C（Spock 的 content embedding）：Spock 產出 embedding → Beyond Labels 重新定義 genre label 的 granularity，讓 embedding 的語義更精準；補強 cold-start item 的 feature quality |

#### Group F — 2024/01

**《How to Monitor a Recommender System》**（Tubi Tech Blog, 2024）

| Dimension                          | 內容                                                                                                                                                        |
| ---------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Titles & Links**                 | [How to Monitor a Recommender System](https://code.tubitv.com/how-to-monitor-a-recommender-system-6d720c922c90)                                           |
| **Algorithm：Candidate Generation** | 未描述（Monitoring 文章）                                                                                                                                        |
| **Algorithm：Scoring**              | 揭露 pipeline 結構：Model inference → Post-process → Final result；model output distribution 是監控對象之一                                                            |
| **Algorithm：Reranking**            | Post-process step 是 reranking 的入口，文章確認其存在但不描述細節                                                                                                           |
| **Serving Method**                 | 完整 pipeline：User Request → Backend → Recommender Server（model inference）→ Post-process → Final Result；每個環節有獨立 monitoring                                  |
| **Data Freshness**                 | Training data monitoring：daily 檢查 row count、positive label ratio、missing value ratio；發現大幅變化即觸發 alert                                                      |
| **Data Quality**                   | 三個高信號 early warning 指標：①training data row count 異常；②positive label ratio 飄移；③feature missing value ratio 上升；recommendation size < X 的比例：pipeline 健康度的全局指標 |
| **Scene**                          | 跨全場景的 infra 監控，非特定 recommendation scenario                                                                                                                |
| **承上改善**                           | 承所有前文：系統複雜度增加（70+ models，multi-interest retrieval，real-time serving）後，monitoring 的重要性提升；這篇是 Tubi 系統成熟後的 reliability 補強                                    |
