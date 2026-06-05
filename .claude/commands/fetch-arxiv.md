TRIGGER when: the user provides an arXiv URL for reading, fetching, or research — e.g. "read this paper", "fetch this", "看這篇論文", a URL matching arxiv.org/abs/ or arxiv.org/pdf/ appears in the conversation. When triggered, invoke this skill BEFORE doing a plain WebFetch. SKIP if the user explicitly asks to just read without saving.

---

# fetch-arxiv

Fetch an arXiv paper as clean Markdown via ar5iv, then offer to archive it with extracted figures.

## Arguments
`$ARGUMENTS` — an arXiv URL or paper ID (e.g. `https://arxiv.org/abs/2205.04507` or `2205.04507`)

## Steps

### 1. Extract arXiv paper ID
From `$ARGUMENTS`, extract the paper ID:
- `arxiv.org/abs/XXXX.XXXXX` → `XXXX.XXXXX`
- `arxiv.org/pdf/XXXX.XXXXX` → `XXXX.XXXXX`
- Bare ID (e.g. `2205.04507`) → use as-is

### 2. Fetch ar5iv HTML
Construct the ar5iv URL: `https://ar5iv.labs.arxiv.org/html/{paper_id}`
Use WebFetch to retrieve the full HTML. Do NOT fetch the original arxiv.org URL — ar5iv gives clean HTML without JS.

### 3. Extract paper title
Find the first `<h1>` element in the HTML. That is the paper title.

### 4. Extract year from paper ID
- Paper ID format: `YYMM.NNNNN`
- Year = `20` + first two digits (e.g. `2205` → `2022`, `1806` → `2018`)

### 5. Ask user whether to save
Present to the user:

> Found: **{title}**
> arXiv ID: `{paper_id}` ({year})
> Save to `raw/papers/`? [y/n]

If **n**: Stop. You may still use the fetched HTML content to answer the user's question.

### 6. Save paper (only if user answers y)

a. Generate slug from title:
   - Lowercase, replace non-alphanumeric characters with `-`, strip leading/trailing `-`, max 55 chars
   - Example: "PinnerFormer: Sequence Modeling for User Representation" → `pinnerformer-sequence-modeling-for-user-representation`

b. Create paper directory:
   ```
   raw/papers/{year}_{slug}/
   ```

c. Write the full ar5iv HTML to a temporary file:
   ```
   raw/papers/{year}_{slug}/paper.html
   ```

d. Run the figure extractor:
   ```bash
   /Users/joetsai/miniconda3/envs/research_wiki/bin/python scripts/parse_arxiv.py raw/papers/{year}_{slug}/paper.html {paper_id}
   ```
   This downloads all `<figure>` images to `raw/papers/{year}_{slug}/images/` and writes `figures.json`.

e. Convert HTML to Markdown and write `paper.md` with a header:
   ```bash
   /Users/joetsai/miniconda3/envs/research_wiki/bin/python - <<'PYEOF'
   from markdownify import markdownify as md
   from bs4 import BeautifulSoup

   paper_id = "{paper_id}"
   title = "{title}"
   year = "{year}"
   slug = "{slug}"

   with open(f"raw/papers/{year}_{slug}/paper.html", encoding="utf-8") as f:
       html = f.read()

   soup = BeautifulSoup(html, "html.parser")
   article = soup.find("article") or soup.find("body") or soup
   for tag in article.find_all(["script", "style", "nav"]):
       tag.decompose()

   body_md = md(str(article), heading_style="ATX", strip=["script", "style"])

   header = f"---\nsource: https://arxiv.org/abs/{paper_id}\nar5iv: https://ar5iv.labs.arxiv.org/html/{paper_id}\n---\n\n# {title}\n\n- **arXiv**: https://arxiv.org/abs/{paper_id}\n- **Year**: {year}\n\n---\n\n"

   with open(f"raw/papers/{year}_{slug}/paper.md", "w", encoding="utf-8") as f:
       f.write(header + body_md)

   print(f"Saved paper.md ({len(body_md):,} chars)")
   PYEOF
   ```

f. Delete the temporary HTML file:
   ```bash
   rm raw/papers/{year}_{slug}/paper.html
   ```

g. Report to user:
   > Saved to `raw/papers/{year}_{slug}/`
   > - `paper.md` — full paper in Markdown (with arXiv header)
   > - `images/` — {N} figures downloaded
   > - `figures.json` — figure index with captions
