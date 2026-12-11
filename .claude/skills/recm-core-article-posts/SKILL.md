---
name: recm-core-article-posts
description: 蒐集指定公司「核心推薦系統」(candidate generation / ranking / reranking / user & item representation) 的歷年公開技術文章（論文、tech blog、slides），產出 csv 並併入 company/recm-core/overview.csv。TRIGGER when 使用者要找某公司推薦系統的文章清單、技術演進素材。SKIP 若主題是 push / email / 通知 → 改用 push-article-posts。
---

# recm-core-article-posts

**範圍**：只收錄核心推薦系統（首頁 / 相關推薦 / 搜尋個人化 / user & item embedding …）。以「通知」為主體（要發給誰、發什麼、何時發、發多少）的文章請改用 `push-article-posts`。

**輸入**：`$ARGUMENTS` — 一或多個公司名稱

## Steps

1. 對於輸入的公司，尋找該公司最早期的推薦系統架構，以及其公開分享文章 (論文/技術分享/簡報)，並詢問使用者，要找幾篇文章，或者至今所有
2. 產出 1 個 csv，務必遵守以下 Schema，並按照以下範例來呈現
3. 輸出之前，請對給定連結進行 get，並以 response 的內容確定該網頁確實有內容；若為付費論文 (例如 ACM DL) 無法取得全文，在主題分類後註記 `(paywalled)`
4. 將結果 append 到 `company/recm-core/overview.csv`（UTF-8、逗號分隔，標題含逗號時用雙引號包起來），先檢查是否已有相同連結，避免重複

```
公司,年份,標題,主題分類,連結
Netflix,2012,Netflix Recommendations: Beyond the 5 Stars (Part 1),Ranking / CF,https://netflixtechblog.com/netflix-recommendations-beyond-the-5-stars-part-1-55838468f429
Hulu,2011,Hulu's Recommendation System,CF / System Architecture / Diversity Reranking,https://www.cnblogs.com/zhenjing/articles/hulu-recommendation-system.html
Amazon Prime Video,2021,Exploring Heterogeneous Metadata for Video Recommendation with Two-tower Model,Two-Tower / Cold-start / Metadata Fusion,https://arxiv.org/abs/2109.11059
iQIYI,2017,【行业应用】爱奇艺个性化推荐排序实践,Ranking,https://zhuanlan.zhihu.com/p/90743839
Tubi,2020,I Am the First Machine Learning Engineer Now What,RecSys / Engineering,https://code.tubitv.com/i-am-the-first-machine-learning-engineer-now-what-b9ca1d1540a4
```

## 下一步

csv 完成後，可接著用 `recm-core-algo-detail` 做逐篇分析與 Timeline。
