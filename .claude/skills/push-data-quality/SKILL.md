---
name: push-data-quality
description: 以 Sr. MLE 角度，實際檢視指定公司 App / 網站的通知機制，評估做推播優化時可用的訊號品質（權限與 opt-in、回饋訊號、通知內容與頻率、跨 channel、商業目的），寫入 company/push/{公司}.md。TRIGGER when 使用者要評估某產品推播 / 通知相關資料品質或可用特徵。SKIP 若主題是站內推薦資料 → 改用 recm-core-data-quality。
---

# push-data-quality

**範圍**：通知系統的資料與訊號。站內推薦用的互動 / item / user 資料請改用 `recm-core-data-quality`。

**輸入**：`$ARGUMENTS` — 公司列表

使用輸入的公司列表，找到其對應的主產品（App 為主、網站為輔），以及其通知設定頁面、Help Center 中與通知相關的說明

As a Sr Machine Learning Engineer

1. 實際通知樣態（可從 Help Center、App Store 評論、論壇截圖、使用者分享整理）
2. 研究者 / 使用者對於該產品通知品質的評價（是否過多、是否相關）

檢視資料品質，從 Permission & Opt-in / Feedback Signal / Notification Inventory / Channel / Business 去觀察

Permission & Opt-in
- 推播權限在什麼時機請求（首次開啟、完成某行為後、pre-permission prompt）
- 使用者可在 App 內關閉的通知種類有多細（全關、依類型、依頻率）
- 是否需要登入 / 註冊才能收到個人化通知；能否得知時區、語言、裝置

Feedback Signal
- 除了 open / click，還有哪些可觀測的回饋：dismiss、關閉某類通知、全域退訂、刪除 App
- 負向訊號（opt-out、disable）是否稀疏，是否需要額外的 cost 項來避免「一直發」
- 通知帶來的行為能否和自然進站區分（歸因時間窗、holdout 可行性）

Notification Inventory
- 通知類型：交易型（訊息、訂單、提醒）vs 行銷 / 推薦型（新內容、活動）的比例
- 內容是 item 推薦、社交動態、還是固定文案 template；template 是否有 eligibility 條件
- 實際觀察到的頻率、時段、是否有 digest / 聚合

Channel
- 有哪些 channel（Push、Email、In-app、SMS），是否看得出跨 channel 協調（同一件事不重複發）
- 各 channel 的開啟率特性與使用者偏好

Business
- 通知對該公司的重要性：DAU / retention 的主要驅動，還是輔助
- 使用者回訪模式：每日習慣型（如 Duolingo streak）、週期型、事件觸發型
- 從商業模式的角度看，通知主要服務哪個目標（訂閱留存、廣告曝光、交易轉換）

## Output

寫入 `company/push/{公司}.md` 的 `## Data Quality` 段落（檔名小寫，規則同 `push-algo-detail`）。
