0. 請使用者給定 `Rec-Articles.csv`，沒有提供請參考 `Rec-article-posts.md`
1. 將文章/連結內容 grouping，以該 grouping 當中最具代表性的文章名稱為 Group Name，同個主題可能會有 tech blog post, 論文, slide share，確認是同個公司，發表時間很接近的，先群組起來，在文章/簡報語意，判斷是否為一組，是的話則 grouping 成一份技術內容，並列出連結
2. 將文章內容分析，並按照以下 Dimension 分析成表格
	1. Algorithm (Candidate Generation, Scoring, Reranking)
	2. Serving Method 
	3. Data Freshness
	4. Data Quality
	5. Scene (i2i, u2i, ...)

3. Based on 2，最後用 Timeline 總結該公司的推薦系統演進的年份，以及關鍵優化點