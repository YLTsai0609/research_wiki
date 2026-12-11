---
name: fetch-paper
description: "Fetch a paper — arXiv ID/URL, DOI (ACM DL, KDD, RecSys, doi.org …), or a PDF URL/file — as Markdown with its PDF, figures and metadata, and archive it under raw/papers/{year}_{slug}/. TRIGGER when: the user gives a paper link, arXiv ID or DOI to read, fetch, or research — e.g. \"read this paper\", \"fetch this\", \"看這篇論文\", \"把這些論文抓下來\" — or a URL matching arxiv.org/abs/, arxiv.org/pdf/, doi.org/, dl.acm.org/doi/ appears. Invoke BEFORE a plain WebFetch. SKIP for tech blog posts (not papers), and if the user explicitly asks to just read without saving."
---

# fetch-paper

把論文抓成 Markdown（附原始 PDF、圖和中繼資料），存到 `raw/papers/{year}_{slug}/`，之後寫 `wiki/papers/` 筆記時當原始資料。支援 arXiv、DOI（ACM DL / KDD / RecSys 等）以及 PDF 網址或本機 PDF。

Tech blog 不在這個 skill 的範圍內（那些存到 `raw/blogs/`）。

## Arguments

`$ARGUMENTS`：一個或多個輸入，可以混著給：

| 輸入 | 例子 |
|---|---|
| arXiv ID / URL | `2205.04507`、`https://arxiv.org/abs/2205.04507` |
| DOI / DOI URL | `10.1145/3219819.3219906`、`https://doi.org/...`、`https://dl.acm.org/doi/...` |
| PDF URL / 本機 PDF | `https://.../paper.pdf`、`~/Downloads/paper.pdf`（要加 `--title --year`，或 `--doi` 帶入中繼資料） |

## 資料夾結構

```
raw/papers/
└── {year}_{slug}/
    ├── paper.md          # 一定有；frontmatter 記錄來源和取得狀態
    ├── paper.pdf         # 有拿到 PDF 才有
    ├── paper.html        # 只有 arXiv HTML 路線才有
    ├── images/
    └── figures.json
```

`slug` 預設由標題產生（小寫、非英數字轉 `-`，最多 55 字元）；要對到既有資料夾時用 `--slug`。

`paper.md` 的 frontmatter：

```yaml
source:     # 主要連結（arXiv abs 或 doi.org）
doi:
arxiv:
pdf:        # PDF 從哪來（URL / local file / paper.pdf already in folder）
access:     # open | local | blocked | paywalled
converted:  # html | pdf | none
fetched:    # YYYY-MM-DD
```

## 各輸入的處理方式

**arXiv**
1. 先試 ar5iv HTML，再試 arxiv.org/html：段落、標題、圖說最乾淨，圖會下載到 `images/`。
2. 兩個 HTML 來源都沒有、HTML 被截斷（沒有 `ltx_bibliography`），或加了 `--use-pdf`：改用 poppler 轉 PDF。

**DOI**
1. 從 OpenAlex 取標題、作者、venue、年份、摘要，再從 OpenAlex + Semantic Scholar 找 arXiv 版本和開放取用的 PDF。
2. 有 arXiv 版本：直接走 arXiv 路線，frontmatter 一併記下 DOI 和 venue。
3. 沒有 arXiv 版本：PDF 依序取自 `--pdf-source`、資料夾裡已有的 `paper.pdf`、開放取用連結，然後用 poppler 轉換。
4. 都拿不到時，`paper.md` 只有中繼資料和摘要：
   - `access: blocked`：有開放取用 PDF，但出版商拒絕程式下載（ACM 常見）
   - `access: paywalled`：找不到公開版本

**PDF URL / 本機 PDF**：直接轉換。中繼資料來自 `--doi`，否則必須給 `--title` 和 `--year`（可以先用 Read 讀 PDF 第一頁找出來）。

PDF 轉出來的 `paper.md` 有幾個限制，引用前要對照 `paper.pdf`：
- 每一頁是一個 `## Page N` 段落，沒有章節標題層級
- 數學式和表格只剩純文字，常常排版錯亂
- `images/` 只有內嵌的點陣圖，向量圖抽不出來。`figures.json` 列出圖說和頁碼，要看圖就用 Read 讀 `paper.pdf` 的那一頁

## 環境

一律用 conda env 的 Python：`/Users/joetsai/miniconda3/envs/research_wiki/bin/python`（下文簡寫為 `$PY`）。

| 路線 | 需要 | 檢查 |
|---|---|---|
| HTML | `beautifulsoup4`、`markdownify`（env 裡已有） | `$PY -c "import bs4, markdownify"` |
| PDF | poppler（`pdftotext`、`pdfimages`） | `which pdftotext pdfimages` |

沒有 poppler 時，PDF 仍會存下來，但 `paper.md` 只有中繼資料（`converted: none`）。請使用者 `brew install poppler` 後再加 `--force` 重跑（`pip install` 在 settings 裡被擋）。

## Steps

1. **整理輸入**：從 `$ARGUMENTS` 取出 arXiv ID、DOI 或 PDF。若使用者給的是投影片、部落格或其他文件，先從文字和超連結找出引用的論文；只有標題時，用 OpenAlex（`https://api.openalex.org/works?search=<title>`）查 DOI，並核對標題和作者。查不到的列出來告訴使用者，不要猜。

2. **先查是否已存過**：搜 `raw/papers/`（標題關鍵字、DOI、arXiv ID）。已有手動整理的資料夾時（例如 slug 和標題不同），用 `--slug` 對到同一個資料夾。

3. **預覽**：在 vault 根目錄執行

   ```bash
   $PY .claude/skills/fetch-paper/scripts/fetch_paper.py --dry-run <input> [<input> ...]
   ```

   會印出標題、年份、目標資料夾、會走哪條路線，以及是否已經存過（已存過的預設跳過）。

4. **確認**：使用者只是丟一個連結時，先問要不要存：

   > Found: **{title}** ({year})
   > Save to `raw/papers/{year}_{slug}/`? [y/n]

   回答 n 就停在這裡，可以直接讀網頁回答問題。使用者已經明確要求下載（例如「把這些論文抓下來」）就略過這步。

5. **下載**：

   ```bash
   $PY .claude/skills/fetch-paper/scripts/fetch_paper.py <input> [<input> ...]
   ```

   常用參數：

   | 參數 | 用途 |
   |---|---|
   | `--force` | 重抓已經存過的論文；被覆蓋的檔案會先改名成 `*.stale`，不會刪除 |
   | `--use-pdf` | arXiv：略過 HTML，改轉 PDF（HTML 不完整時用） |
   | `--pdf-source <url 或檔案>` | DOI：指定 PDF 來源（例如使用者手動下載的檔案） |
   | `--doi` / `--title` / `--year` / `--venue` | 單獨給 PDF 時提供中繼資料 |
   | `--slug` | 指定資料夾名稱，對到既有資料夾 |

6. **處理沒拿到全文的論文**（`access: blocked` 或 `paywalled`）：
   - `blocked`：把 `pdf:` 的連結給使用者，請他用瀏覽器下載，然後執行 `--pdf-source ~/Downloads/xxx.pdf --force`。
   - `paywalled`：可以搜尋作者個人頁或公司 lab 頁的公開版本，找到後把連結**給使用者確認**，再用 `--pdf-source` 下載。不要用腳本自動繞過出版商的阻擋。
   - 使用者也可以直接把 `paper.pdf` 放進資料夾，再加 `--force` 重跑。

7. **回報**：列出存好的資料夾、各篇用的路線（arxiv/html、pdf、metadata only）、圖片數量，以及沒拿到全文的論文和原因。若使用者接著要寫筆記，依 CLAUDE.md 格式在 `wiki/papers/` 建立 paper note，`source:` 填 `paper.md` frontmatter 的 `source`，圖用 `![[...]]` 連到 `images/`。

## 注意

- 手動整理過的 `paper.md`（例如 `2018_pinterest-notification-volume-control/`）用 `--force` 會被改名成 `paper.md.stale`，重跑前先問使用者。
- 不要刪除任何檔案（`rm` 在 `.claude/settings.json` 被擋，CLAUDE.md 也禁止），舊版本一律保留成 `.stale`。
- 舊的 `scripts/parse_arxiv.py` 已被這個 skill 的腳本取代，新流程不再呼叫它。
