---
name: recm-core-algo-detail
description: 依 company/recm-core/overview.csv 的文章清單，深入分析某公司「核心推薦系統」各時期的演算法、serving、資料新鮮度、資料品質、場景，並整理成演進 Timeline，寫入 company/recm-core/{公司}.md。TRIGGER when 使用者要分析某公司推薦系統技術細節或演進。SKIP 若主題是 push / 通知 → 改用 push-algo-detail。
---

# recm-core-algo-detail

**範圍**：只處理核心推薦系統。通知系統請改用 `push-algo-detail`。

**輸入**：`$ARGUMENTS` — 公司名稱

## Steps

0. 讀取 `company/recm-core/overview.csv` 中該公司的列；若沒有任何列，先請使用者執行 `recm-core-article-posts`
1. 將文章/連結內容 grouping，以該 grouping 當中最具代表性的文章名稱為 Group Name，同個主題可能會有 tech blog post, 論文, slide share，確認是同個公司，發表時間很接近的，先群組起來，在文章/簡報語意，判斷是否為一組，是的話則 grouping 成一份技術內容，並列出連結
2. 將文章內容分析，並按照以下 Dimension 分析成表格
	1. Algorithm (Candidate Generation, Scoring, Reranking)
	2. Serving Method
	3. Data Freshness
	4. Data Quality
	5. Scene (i2i, u2i, ...)
3. Based on 2，最後用 Timeline 總結該公司的推薦系統演進的年份，以及關鍵優化點

## Output

- 寫入 `company/recm-core/{公司}.md`，檔名一律小寫、空白與符號改為 `-`（例：`hulu-disney.md`、`iqiyi.md`）
- 檔案已存在時，更新對應段落，不要覆蓋使用者手寫的內容
- 若 `company/push/{公司}.md` 存在，在檔案開頭保留一行 `相關：[[push/{公司}]]`
