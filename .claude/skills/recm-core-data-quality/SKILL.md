---
name: recm-core-data-quality
description: 以 Sr. MLE 角度，實際檢視指定公司主產品網站/App 的資料樣態，評估推薦系統可用資料的品質（Engagement / Item side info / User side info / Business），寫入 company/recm-core/{公司}.md。TRIGGER when 使用者要評估某產品推薦用的資料品質、可用特徵。SKIP 若主題是推播 / 通知資料 → 改用 push-data-quality。
---

# recm-core-data-quality

**範圍**：推薦系統的站內資料（互動、內容、使用者）。通知相關的訊號（opt-in、開啟率、退訂）請改用 `push-data-quality`。

**輸入**：`$ARGUMENTS` — 公司列表

使用輸入的公司列表，找到其對應的主產品網頁

As a Sr Machine Learning Engineer

1. 實際網站資料樣態
2. 研究者對於該網站資料品質的評價

檢視資料品質，從 Engagement Quality / Item Side Information / User Side information / Business 去觀察

Engagement
- engagement 有哪些按鈕可以達成，是否是容易灌水的
- comment/review 是否豐富，是否容易造假
- 除了 Item Click，還有哪一些 Click, 或關鍵行為 具有 User x Item 的互動強度意義
- 有無 Tag based, Genre Based, Taxonomy Based 等較 Item 顆粒度粗的地方可互動
- 有無 Search, Search Tags 等互動方式

Item Side Information
- 該公司 Item Page 陳列，以及 Item Image / Video，是否容易清晰的辨識圖片內容
- 有無 Tags, 豐富程度，層狀結構
- 從 DataBase Administrator 的角度看，可能會有哪些資料，再從 Machine Learning Engineer 的角度看，哪些資料有作為特徵得潛力

User Side Information
- 是否需要註冊，是否可以得知年齡
- 廣告渠道有無相關資訊
- 該公司可互動的 Items 有哪些，是否會形成長期興趣

Business
- 使用者進站，行為 vs 其他已輸入的公司產品，有什麼不同，可再各大討論區搜集資料並整理
- 短期興趣 or 長期偏好更佔優勢
- 從商業模式的角度來看，該公司主要商業模式 & 獲利來源是哪一些渠道

## Output

寫入 `company/recm-core/{公司}.md` 的 `## Data Quality` 段落（檔名小寫，規則同 `recm-core-algo-detail`）。
