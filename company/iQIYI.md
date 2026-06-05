### 整體演進一覽

```
2017  Group A：排序模型演進（LR → GBDT+LR → GBDT+FM → DNN+GBDT+FM）
           ↓  模型效果達到瓶頸，實時性不足
2019  Group B：在線學習（Kafka 實時流 + 離線熱啟動，解決模型 staleness）
           ↓  GBDT 阻礙端到端訓練
2020  Group C：雙DNN知識蒸餾（去掉 GBDT，Teacher-Student 平衡效果與延遲）
           ↓  四階段漏斗中粗排成為瓶頸
2021/02 Group D：粗排模型優化（蒸餾粗排，鏈路目標一致性）
           ↓  召回階段用戶多興趣問題
2021/04 Group E：多興趣召回（單激活多興趣網絡，解決家庭帳號/多元偏好）
           ↓  業務目標從單一 CTR 擴展到社區多目標
2021/06 Group F：多目標排序（樣本加權 → 多模型+PSO → MMoE）
```

**一個核心觀察：愛奇藝的推薦系統技術演進高度集中在 2019–2021 年**，並且聚焦的是推薦系統完整漏斗中的四個層次，每篇文章清楚對應一個層次的問題：召回（多興趣）、粗排（鏈路一致性）、精排（在線學習 + 知識蒸餾 + 多目標）。這條脈絡清晰完整，是中國 OTT 平台中少數把推薦系統工業實踐描述得如此系統化的技術輸出。


## 愛奇藝推薦系統技術里程碑：完整分析

### Step 1：Grouping

|Group|文章 / 連結|時間|依據|
|---|---|---|---|
|**Group A**「排序模型演進：LR → DNN」|Tech Blog：[愛奇藝個性化推薦排序實踐](https://zhuanlan.zhihu.com/p/90743839)（知乎）/ [原始出處](https://www.iqiyi.com/common/20171025/46d31f38d4cb7ee2.html)（iqiyi.com）/ [轉載](https://mp.weixin.qq.com/s/lUP2BehOh7KczR3WRnOqFw)（微信公眾號）|2017/10（原文），2019/11（知乎整理版）|同一篇文章在多個平台有轉載版本，內容完全相同，是同一份技術輸出|
|**Group B**「Online Learning + 實時訓練」|Tech Blog：[在線學習在愛奇藝信息流推薦業務中的探索與實踐](https://blog.csdn.net/weixin_38753262/article/details/102849460)（CSDN）/ [6aiq 轉載](https://www.6aiq.com/article/1574147863075)|2019/11|同一篇文章在 CSDN 首發、6aiq 等多平台同步轉載，同一時期技術輸出|
|**Group C**「Double DNN + 在線知識蒸餾」|Tech Blog：[雙DNN排序模型：在線知識蒸餾在愛奇藝推薦的實踐](https://cloud.tencent.com/developer/article/1590447)（騰訊雲）/ [CSDN 版本](https://blog.csdn.net/weixin_38753262)|2020/02|同一篇文章，騰訊雲社區與 CSDN 同期發布，描述同一個雙DNN系統|
|**Group D**「粗排模型演進 + 鏈路一致性」|Tech Blog：[如何提升鏈路目標一致性？愛奇藝短視頻推薦之粗排模型優化歷程](https://blog.csdn.net/weixin_38753262/article/details/114362164)（CSDN）/ [InfoQ 版本](https://www.infoq.cn/article/qbdu3ffuvalqx63ubusl)|2021/02|同一篇文章在 CSDN 和 InfoQ 同步發布|
|**Group E**「多興趣召回技術演變」|Tech Blog：[千人萬面，奇妙自見：愛奇藝短視頻推薦技術中多興趣召回技術的演變](https://blog.csdn.net/weixin_38753262/article/details/116246579)（CSDN）/ [InfoQ 版本](https://www.infoq.cn/article/7hilshlfrjckpw8rr1yp)/ [智源社區轉載](https://hub.baai.ac.cn/view/8109)|2021/04|同一篇文章在多平台同步發布|
|**Group F**「多目標排序：一矢多穿」|Tech Blog：[一矢多穿：多目標排序在愛奇藝短視頻推薦中的應用](https://blog.csdn.net/weixin_38753262/article/details/118227978)（CSDN）/ [網易轉載](https://www.163.com/dy/article/GDDBJ9SL0511831M.html)/ [InfoQ 版本](https://www.infoq.cn/article/5t4aukargjnwupk7etig)|2021/06|同一篇文章跨平台同步發布|

---

### Step 2：完整分析表格（依時間排序）

---

#### Group A — 2017/10（知乎整理版 2019/11）

**《愛奇藝個性化推薦排序實踐》**

|Dimension|內容|
|---|---|
|**Algorithm：Candidate Generation**|文章未明確描述召回階段；隱含使用多路召回（CF、熱度、標籤召回）後送入排序模型|
|**Algorithm：Scoring（排序模型演進史）**|**上古時期：LR（Logistic Regression）**：人工特徵工程，特徵：用戶行為特徵 + 視頻基本特徵 + 交叉特徵，缺點：記憶能力差，特徵組合需人工設計<br>→ **GBDT + LR**（Facebook 方案）：GBDT 做特徵轉換（葉節點 one-hot），LR 做最終預測；線上效果提升 ~5%；解決特徵交叉問題，但不支持高維稀疏特徵<br>→ **GBDT + FM**：用 FM（Factorization Machine）替換 LR，支持高維稀疏特徵（視頻ID、標籤、主題等百萬維特徵）；效果相比 GBDT+LR 提升 4%~6%<br>→ **DNN + GBDT + FM（Ensemble）**：三層結構：DNN 最後隱藏層 + GBDT 葉節點 + 高維稀疏特徵，全部輸入 FM 融合層；效果相比 GBDT+FM 提升 4%|
|**Algorithm：Reranking**|文章未涉及，聚焦 Scoring 模型的演進|
|**Serving Method**|Offline batch 訓練，Online serving；文章未說明 serving 延遲或架構細節|
|**Data Freshness**|Batch 訓練（無明確時間窗口說明）；訓練樣本為歷史行為資料|
|**Data Quality**|Implicit feedback（點擊、播放、搜尋）+ 稠密通用特徵（幾百維）+ 高維稀疏特徵（百萬維，視頻ID/標籤/主題）；明確指出純 GBDT 不支持高維稀疏特徵是核心瓶頸|
|**Scene**|u2i，首頁個人化推薦（信息流排序）；長視頻 + UGC 短視頻混合場景|

---

#### Group B — 2019/11

**《在線學習在愛奇藝信息流推薦業務中的探索與實踐》**

|Dimension|內容|
|---|---|
|**Algorithm：Candidate Generation**|文章未涉及，聚焦 Scoring 模型的實時更新機制|
|**Algorithm：Scoring**|基礎排序模型：**DNN + GBDT + FM Ensemble**（同 Group A 的最終版）；**在線學習框架**：Wide 側（FM）遷移到在線學習（FTRL 優化器），消費 Kafka 實時數據流；DNN 部分仍用離線訓練（在線學習 DNN 收斂難題尚未解決）；「**離線 + 在線熱啟動**」範式：離線模型基於 7 天歷史資料訓練，每日為在線學習模型提供熱啟動（warm start）；在線學習持續消費實時 Kafka 流|
|**Algorithm：Reranking**|文章未涉及|
|**Serving Method**|**雙軌並行**：左側在線學習（消費 Kafka 實時流）+ 右側離線訓練（7 天歷史 batch）；**實時 Join**：樣本、特徵、時長資料在線 Join，全程通過 Kafka 傳遞；模型每日熱啟動重載|
|**Data Freshness**|**核心貢獻：從日更降低到近實時**；在線學習捕捉用戶動態行為變化；挑戰：①正樣本 Delay（時長 label 需等用戶觀看完成才上報）②OOV（新 ID 特徵在在線持續訓練下出現率大增）③Wide 側 FTRL 可收斂但 DNN 在線收斂尚不穩定|
|**Data Quality**|**正樣本 Delay 問題**：短視頻 label 需關聯「時長日誌」才算正樣本（點擊但未觀看不算正樣本）；需等時長日誌到來後才能生成訓練樣本，引入 delay 和 distribution shift 問題；**實時分佈糾偏**：在線學習資料分佈與真實分佈不一致時需糾偏|
|**Scene**|u2i，信息流推薦（Feed Ranking）；每天數十億規模 feed 瀏覽|

---

#### Group C — 2020/02

**《雙DNN排序模型：在線知識蒸餾在愛奇藝推薦的實踐》**

|Dimension|內容|
|---|---|
|**Algorithm：Candidate Generation**|文章未涉及|
|**Algorithm：Scoring**|**問題出發點**：Group A 的 DNN+GBDT+FM Ensemble 存在兩個弊端：①GBDT 是 CTR 模型外的預處理組件，不適合端到端訓練；②稀疏特徵只進入 Wide 側，不支持顯式高階建模 → **轉型目標**：去掉 GBDT，實現端到端訓練；需解決稠密特徵 + 稀疏特徵的高階特徵組合問題 → **雙DNN架構（Teacher-Student）**：Teacher DNN（大模型，更寬更深）負責效果；Student DNN（輕量模型）負責推理效率；**在線知識蒸餾**：Teacher 和 Student 同時訓練，Student 除了學習 ground truth label，也學習 Teacher 的 soft prediction（蒸餾）；Serving 時只跑 Student，Teacher 只在訓練時參與|
|**Algorithm：Reranking**|文章未涉及|
|**Serving Method**|Online Serving 只跑輕量 Student DNN，大幅降低推理延遲；Teacher DNN 只在訓練時存在，不參與線上推理；端到端訓練（去掉 GBDT 預處理步驟），支持 online learning 的端到端更新|
|**Data Freshness**|端到端訓練後，去掉 GBDT 的離線預處理瓶頸，理論上支持更高頻的模型更新；配合 Group B 的在線學習框架使用|
|**Data Quality**|訓練資料：Short Video 信息流 + 圖文信息流兩個場景；**Knowledge Distillation 的核心優勢**：Student 除了學習 hard label（用戶點擊/完播），還學習 Teacher 的 soft output（概率分布），有效利用了 Teacher 學到的特徵交叉知識，在保持推理效率的同時提升效果|
|**Scene**|u2i，短視頻信息流 + 圖文信息流排序；兩個場景都有明顯效果提升|

---

#### Group D — 2021/02

**《如何提升鏈路目標一致性？愛奇藝短視頻推薦之粗排模型優化歷程》**

|Dimension|內容|
|---|---|
|**Algorithm：Candidate Generation**|明確描述推薦系統完整四階段漏斗：**召回 → 粗排 → 精排 → 重排**；本文聚焦粗排階段（Coarse Ranking）|
|**Algorithm：Scoring（粗排演進史）**|**Phase 1（最早期）**：直接用召回分截斷（無模型）；或用全局 CTR 統計指標截斷<br>→ **Phase 2：輕量模型粗排**（向量內積）：雙塔模型（Two-Tower）離線計算 item embedding + user embedding，online 做內積打分；速度快但精度有限<br>→ **Phase 3：蒸餾粗排**（本文核心）：用精排模型（Teacher）蒸餾出輕量粗排模型（Student）；**鏈路目標一致性**：粗排目標和精排目標保持一致（都是預測精排分），而非讓粗排用不同的 proxy（如 CTR）預測精排用的 CVR；避免粗排和精排目標不一致導致優質候選被粗排濾掉的問題|
|**Algorithm：Reranking**|文章未詳述重排，但提及四階段漏斗的完整框架|
|**Serving Method**|粗排需要在**低延遲**下處理大規模召回候選（從萬級篩到千級）；蒸餾粗排的 Student 模型輕量，可在嚴格 latency 約束下跑推理；精排模型作為 Teacher 只在 offline 訓練時參與，不影響 serving latency|
|**Data Freshness**|蒸餾訓練：Teacher（精排 DNN）產出的 soft label 作為 Student（粗排模型）的訓練目標；更新頻率：粗排模型和精排模型需同步更新，以保持一致性|
|**Data Quality**|**核心問題：粗排 label 選擇**：直接用 click label 會讓粗排目標和精排目標不一致（精排優化的是更精細的 engagement 分數）；用精排輸出的 soft score 作為粗排訓練 label，確保鏈路一致性；**Training distribution shift**：粗排看到的是召回候選（全集），精排只看到粗排後的候選（子集），分佈不同，需注意|
|**Scene**|u2i，短視頻推薦粗排階段（漏斗第二層）；候選規模：從召回的萬級篩到精排的千級|

---

#### Group E — 2021/04

**《千人萬面，奇妙自見：愛奇藝短視頻推薦技術中多興趣召回技術的演變》**

|Dimension|內容|
|---|---|
|**Algorithm：Candidate Generation（多興趣召回演進史）**|**Phase 1：單向量召回**（Traditional）：單一 user embedding，ANN 查找最近鄰；缺點：單一向量無法表達多元興趣（同 PinnerSage 指出的 interest collapse 問題）<br>→ **Phase 2：單激活多興趣網絡（初版）**：借鑒 MIND（Tmall）和 ComiRec（阿里）架構；學習多個 interest vector，每次召回用「最匹配當前 item 的那個 interest vector」查找（single activation）；不同 interest vector 因採樣隨機性和正交性，能覆蓋不同年齡段用戶（解決愛奇藝家庭帳號共用問題）；上線效果：全端 CTR 提升 2%，全端時長提升 1.5%，人均播放提升 1.5%，多樣性提升 4%<br>→ **Phase 3～4：多次迭代改進**（細節未全部公開）：解決不同興趣向量召回結果重疊問題（diversity 控制）；加入更精細的 interest routing 機制|
|**Algorithm：Scoring**|多興趣召回屬於 Candidate Generation 層；文章未詳述 Scoring（精排）的改動|
|**Algorithm：Reranking**|文章未涉及|
|**Serving Method**|每個 interest vector 分別做 ANN 查詢；多個 interest vector 的召回結果合併去重；online 選擇哪個 interest vector 激活：根據當前 context（最近行為）選最匹配的 interest vector 查詢|
|**Data Freshness**|User interest vector：Offline batch 更新；ANN index：定期更新；未提及 real-time interest 更新機制（對比 PinnerSage 的 online version）|
|**Data Quality**|**家庭帳號共用的獨特問題**：同一帳號下有不同年齡段用戶的行為混合（比如父母和小孩共用帳號），單一 user embedding 會被平均，多興趣向量因正交性可以分別對應不同年齡段偏好；正交性作為 interest diversity 的隱式保障|
|**Scene**|u2i，短視頻推薦召回階段；「千人萬面」：突破傳統「千人千面」，讓同一用戶的推薦結果更多元（覆蓋其多個潛在興趣）|

---

#### Group F — 2021/06

**《一矢多穿：多目標排序在愛奇藝短視頻推薦中的應用》**

|Dimension|內容|
|---|---|
|**Algorithm：Candidate Generation**|文章未涉及，聚焦排序的多目標問題|
|**Algorithm：Scoring（多目標演進史）**|**Phase 1：樣本加權**（單模型 + 時長 weight）：把完播時長轉為樣本權重，加進 CTR 模型 loss；優點：簡單；缺點：本質是 proxy，時長信息利用不充分，收益有限<br>→ **Phase 2：多模型融合**（各目標獨立訓練 + 分數合併）：CTR 模型 + 時長模型各自獨立訓練；Online Serving 時用加法或乘法融合兩個模型的預估分；超參（融合係數）靠 Grid Search 離線調，效率低，無法動態適應<br>→ **Phase 2.5：PSO 自動搜參**：引入粒子群算法（PSO）搜索融合係數，逼近多目標 Pareto 前沿；PSO 部署到集群，實現模型和融合參數同步更新，降低人工調參成本<br>→ **Phase 3：MMoE 多任務學習**：隨刻 App 社區化後，業務目標擴展（點擊、完播、時長、評論、點讚）；多模型融合成本過高，引入 **MMoE（Multi-gate Mixture-of-Experts）**；底層共享多個 Expert，各 Task 通過獨立 Gate 控制權重；所有目標的 joint loss 同時優化；Online 時各子目標預估分融合排序|
|**Algorithm：Reranking**|文章未涉及|
|**Serving Method**|Phase 2：多模型 serving（需跑多個 model，計算量大）；Phase 3（MMoE）：單模型 serving，多個 task head 輸出多個分，融合後排序；相比多模型方案大幅降低 serving 計算量|
|**Data Freshness**|MMoE 的訓練資料涵蓋所有子目標的行為 log（點擊、時長、評論、點讚）；各 task 的資料密度不同（點擊量 >> 評論量），MMoE 的 Expert sharing 可緩解稀疏 task 的資料不足問題|
|**Data Quality**|**多目標訓練的核心挑戰**：各目標信號密度不均衡（點擊頻繁 vs 評論稀少）；各目標之間存在 tension（高完播率 vs 高互動率不一定正相關）；PSO 搜參需保證「總目標定義足夠完美」，驗證集需無偏，否則搜出的參數方向容易被某個子目標帶偏|
|**Scene**|u2i，短視頻排序（隨刻 App 信息流）；多目標同時優化：觀看時長、完播率、評論、點讚等社區互動指標|