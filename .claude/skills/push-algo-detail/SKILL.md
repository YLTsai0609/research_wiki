---
name: push-algo-detail
description: 依 company/push/overview.csv 的文章清單，深入分析某公司通知系統在 Targeting / Content / Send-time / Volume control / 目標 / 評估 / Serving / Channel 各面向的做法，並整理成演進 Timeline，寫入 company/push/{公司}.md。TRIGGER when 使用者要分析某公司推播 / 通知系統的技術細節或演進。SKIP 若主題是一般推薦 → 改用 recm-core-algo-detail。
---

# push-algo-detail

**範圍**：只處理通知系統。核心推薦系統請改用 `recm-core-algo-detail`。

**輸入**：`$ARGUMENTS` — 公司名稱

## Steps

0. 讀取 `company/push/overview.csv` 中該公司的列；若沒有任何列，先請使用者執行 `push-article-posts`
1. 將文章/連結內容 grouping，以該 grouping 當中最具代表性的文章名稱為 Group Name。同個主題可能會有 tech blog post、論文、slide share（例：LinkedIn KDD'18 論文 + Concourse blog），確認是同個公司、發表時間接近、語意相同者，grouping 成一份技術內容，並列出連結
2. 將每組技術內容依照以下 Dimension 分析成表格

| Dimension | 要回答的問題 |
|---|---|
| Targeting (who) | 怎麼決定要發給誰？有沒有考慮「不發」這個選項？ |
| Content (what) | 發的是 item 推薦、社交活動、還是固定文案 (template)？怎麼選？ |
| Send-time (when) | 即時觸發、排程批次、還是個人化發送時間？ |
| Volume control (how many) | 有無頻率上限、每週 budget、疲勞或退訂風險的建模？ |
| 優化目標 | CTR、DAU、Sessions、Retention、退訂率 / 關閉通知率，短期 vs 長期如何取捨 |
| 評估方式 | A/B、holdout、uplift / 因果推論、off-policy evaluation |
| Serving | Batch 或 near real-time、streaming 架構 (Kafka / Samza / Flink…)、fanout 規模 |
| Channel | Push、Email、In-app、SMS，是否跨 channel 協調 |

3. Based on 2，最後用 Timeline 總結該公司通知系統的演進年份，以及關鍵優化點
4. 標出和該公司核心推薦系統（`company/recm-core/{公司}.md`，若存在）共用或不同的地方，例如共用的 user embedding、ranking model

## Output

- 寫入 `company/push/{公司}.md`，檔名一律小寫、空白與符號改為 `-`
- 檔案開頭保留一行相關連結，例如 `相關：[[recm-core/{公司}]]`（若該檔存在）
- 若該組內容在 `wiki/papers/` 已有筆記，Timeline 中用 `[[note-slug]]` 連結
- 檔案已存在時，更新對應段落，不要覆蓋使用者手寫的內容
