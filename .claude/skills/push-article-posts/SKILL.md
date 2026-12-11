---
name: push-article-posts
description: 蒐集指定公司 Push Notification / Email / In-app 通知系統的歷年公開技術文章（論文、tech blog、slides），產出 csv 並併入 company/push/overview.csv。TRIGGER when 使用者要找某公司推播、通知、notification volume / send-time / targeting 相關文章。SKIP 若主題是一般推薦（首頁、相關推薦、ranking）→ 改用 recm-core-article-posts。
---

# push-article-posts

**範圍**：只收錄以「通知」為主體的內容，也就是要發給誰、發什麼、何時發、發多少。一般推薦系統文章請改用 `recm-core-article-posts`。

**輸入**：`$ARGUMENTS` — 一或多個公司名稱

## Steps

1. 對於輸入的公司，尋找該公司通知系統最早期的架構，以及其公開分享文章 (論文/技術分享/簡報)，並詢問使用者，要找幾篇文章，或者至今所有
	- 同主題的 tech blog post、論文、slide share，若為同公司且發表時間接近，在 csv 中各列一行，分析時再 grouping（見 `push-algo-detail`）
2. 產出 1 個 csv，務必遵守以下 Schema，並按照以下範例來呈現；主題分類只用通知系統的詞彙（Targeting / Content / Send-time / Volume Control / Channel / Serving …），不需要加 `Push /` 前綴
3. 輸出之前，請對給定連結進行 get，並以 response 的內容確定該網頁確實有內容；若為付費論文 (例如 ACM DL) 無法取得全文，在主題分類後註記 `(paywalled)`；Medium 系站台被擋時可改用 `https://web.archive.org/web/2025/{url}` 驗證
4. 將結果 append 到 `company/push/overview.csv`（UTF-8、逗號分隔，標題含逗號時用雙引號包起來），先檢查是否已有相同連結，避免重複

```
公司,年份,標題,主題分類,連結
Pinterest,2018,Notification Volume Control and Optimization System at Pinterest,Volume Control / Weekly Budget (paywalled),https://doi.org/10.1145/3219819.3219906
LinkedIn,2018,Air Traffic Controller: Member-First Notifications at LinkedIn,Channel / Send-time / Volume Control,https://www.linkedin.com/blog/engineering/messaging-notifications/air-traffic-controller-member-first-notifications-at-linkedin
Duolingo,2020,"A Sleeping, Recovering Bandit Algorithm for Optimizing Recurring Notifications",Content / Bandit,https://research.duolingo.com/papers/yancey.kdd20.pdf
Netflix,2026,Thinking Fast & Slow for a Personalized Notification System,Volume Control / Hierarchical Policy,https://netflixtechblog.com/thinking-fast-slow-for-a-personalized-notification-system-4d89b26525cd
```

## 下一步

csv 完成後，可接著用 `push-algo-detail` 做逐篇分析與 Timeline。
