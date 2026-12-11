#!/usr/bin/env python3
"""
fetch_paper.py - Fetch papers (arXiv, DOI, PDF) as Markdown and archive them under raw/papers/.

Usage (run from the vault root, with the research_wiki conda env):
    python .claude/skills/fetch-paper/scripts/fetch_paper.py <input> [<input> ...]
    python .claude/skills/fetch-paper/scripts/fetch_paper.py --dry-run 2205.04507 10.1145/3394486.3403351

<input> can be:
    arXiv ID or URL      2205.04507, https://arxiv.org/abs/2205.04507
    DOI or DOI URL       10.1145/3219819.3219906, https://doi.org/..., https://dl.acm.org/doi/...
    PDF URL or file      https://example.com/paper.pdf, ~/Downloads/paper.pdf
                         (needs --title and --year, or --doi to take metadata from)

Sources, in order:
    arXiv: ar5iv HTML, then arxiv.org/html -> clean Markdown with figures;
           arxiv.org/pdf + poppler when there is no HTML, the HTML looks truncated
           (no bibliography), or --use-pdf is given
    DOI:   metadata + abstract from OpenAlex (and Semantic Scholar for arXiv/OA links).
           If the paper is on arXiv, the arXiv route is used. Otherwise the PDF is taken
           from --pdf-source, an existing paper.pdf in the folder, or open-access links.
           No PDF found -> paper.md with metadata + abstract only (access: paywalled).

For each paper it writes raw/papers/{year}_{slug}/:
    paper.pdf     original PDF (when one is available)
    paper.html    raw HTML (arXiv HTML route only)
    paper.md      Markdown with frontmatter (source, doi, arxiv, access, converted, fetched)
    images/       figures (HTML: <figure> images; PDF: embedded raster images)
    figures.json  figure index with captions

Existing papers are skipped unless --force. Nothing on disk is deleted: files that a
forced run regenerates are renamed to *.stale first.

Requires:
    HTML route: beautifulsoup4, markdownify
    PDF route:  poppler (pdftotext, pdfimages)  (brew install poppler). Without poppler the
                PDF is still saved and paper.md holds metadata only; rerun with --force later.
"""

import argparse
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urljoin

UA = {"User-Agent": "Mozilla/5.0 (fetch-paper)"}
OUT_ROOT = os.path.join("raw", "papers")
TODAY = datetime.date.today().isoformat()

ARXIV_ID_RE = re.compile(r"(\d{4}\.\d{4,5})(v\d+)?")
DOI_RE = re.compile(r"(10\.\d{4,9}/[^\s?#]+)")


def get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.geturl(), resp.read()


def get_json(url, timeout=30):
    _, data = get(url, timeout)
    return json.loads(data)


def slugify(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s[:55].rstrip("-")


def set_aside(path):
    """Rename instead of deleting (vault rule: never delete existing files)."""
    if not os.path.exists(path):
        return
    target, n = path.rstrip("/") + ".stale", 1
    while os.path.exists(target):
        n += 1
        target = f"{path.rstrip('/')}.stale{n}"
    os.rename(path, target)
    print(f"  moved {path} -> {target}")


def warn(msg):
    print(f"  WARN: {msg}", file=sys.stderr)


# ---------- input classification ----------

def classify(arg):
    expanded = os.path.expanduser(arg)
    if os.path.isfile(expanded):
        return "file", os.path.abspath(expanded)
    if "arxiv.org" in arg or re.fullmatch(r"\d{4}\.\d{4,5}(v\d+)?", arg):
        m = ARXIV_ID_RE.search(arg)
        if m:
            return "arxiv", m.group(1)
    m = DOI_RE.search(urllib.parse.unquote(arg))
    if m:
        doi = re.sub(r"^(pdf|abs|full|epdf)/", "", m.group(1)).rstrip(".")
        return "doi", doi
    if arg.startswith(("http://", "https://")):
        return "url", arg
    raise ValueError(f"not an arXiv ID, DOI, PDF URL or file: {arg}")


# ---------- metadata ----------

def arxiv_meta(paper_id):
    _, data = get(f"https://export.arxiv.org/api/query?id_list={paper_id}", timeout=30)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    entry = ET.fromstring(data).find("a:entry", ns)
    title = entry.findtext("a:title", default="", namespaces=ns) if entry is not None else ""
    title = re.sub(r"\s+", " ", title).strip()
    if not title or title.lower() == "error":
        raise RuntimeError(f"arXiv API has no entry for {paper_id}")
    authors = [a.findtext("a:name", default="", namespaces=ns) for a in entry.findall("a:author", ns)]
    abstract = re.sub(r"\s+", " ", entry.findtext("a:summary", default="", namespaces=ns)).strip()
    return {"title": title, "authors": authors, "abstract": abstract}


def openalex_meta(doi):
    w = get_json(f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}")
    inv = w.get("abstract_inverted_index") or {}
    words = sorted((pos, word) for word, poss in inv.items() for pos in poss)
    pdfs, arxiv_id = [], None
    for loc in [w.get("best_oa_location")] + (w.get("locations") or []):
        if not loc:
            continue
        for u in (loc.get("pdf_url"), loc.get("landing_page_url")):
            if u and "arxiv.org" in u and not arxiv_id:
                m = ARXIV_ID_RE.search(u)
                arxiv_id = m.group(1) if m else None
        if loc.get("pdf_url") and loc["pdf_url"] not in pdfs:
            pdfs.append(loc["pdf_url"])
    venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    return {
        "title": re.sub(r"\s+", " ", w.get("title") or "").strip(),
        "year": w.get("publication_year"),
        "authors": [a["author"]["display_name"] for a in w.get("authorships", [])],
        "venue": venue,
        "abstract": " ".join(word for _, word in words),
        "pdf_candidates": pdfs,
        "arxiv_id": arxiv_id,
    }


def s2_links(doi):
    """Semantic Scholar: arXiv ID and open-access PDF. Best effort (rate limited)."""
    try:
        d = get_json(f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}"
                     "?fields=externalIds,openAccessPdf")
    except (urllib.error.URLError, OSError, ValueError) as e:
        warn(f"Semantic Scholar lookup failed: {e}")
        return None, None
    arxiv_id = (d.get("externalIds") or {}).get("ArXiv")
    pdf = (d.get("openAccessPdf") or {}).get("url") or None
    return arxiv_id, pdf


# ---------- arXiv HTML route ----------

def fetch_html(paper_id):
    sources = [
        f"https://ar5iv.labs.arxiv.org/html/{paper_id}",
        f"https://arxiv.org/html/{paper_id}",
    ]
    for url in sources:
        try:
            final_url, data = get(url)
        except (urllib.error.URLError, OSError) as e:
            warn(f"{url}: {e}")
            continue
        html = data.decode("utf-8", errors="replace")
        # ar5iv redirects to arxiv.org/abs when it has no rendering
        if "/abs/" in final_url or "<article" not in html:
            warn(f"{url}: no HTML rendering")
            continue
        # ar5iv sometimes stops converting part-way; a complete render ends with a bibliography
        if "ltx_bibliography" not in html:
            warn(f"{url}: HTML looks truncated (no bibliography)")
            continue
        return final_url, html
    return None, None


def clean_title(soup):
    h1 = soup.find("h1")
    if not h1:
        return None
    for tag in h1.find_all(["sup", "a", "annotation", "annotation-xml"]):
        tag.decompose()
    for br in h1.find_all("br"):
        br.replace_with(" ")
    return re.sub(r"\s+", " ", h1.get_text("")).strip()


def download_figures(soup, base_url, paper_dir):
    images_dir = os.path.join(paper_dir, "images")
    os.makedirs(images_dir, exist_ok=True)
    manifest = []
    # ltx_table figures are tables, not images
    figures = [
        f for f in soup.find_all("figure")
        if not f.find_parent("figure") and "ltx_table" not in (f.get("class") or [])
    ]
    for i, fig in enumerate(figures, 1):
        # ar5iv embeds SVG figures as <object data=...>, raster ones as <img src=...>
        node = fig.find(lambda t: (t.name == "img" and t.get("src", "").split(":")[0] != "data")
                        or (t.name == "object" and t.get("data")))
        if node is None:
            continue
        url = urljoin(base_url, node.get("src") or node.get("data"))
        m = re.search(r"\.(png|jpe?g|svg|gif|webp)(\?.*)?$", url, re.I)
        filename = f"fig{i:02d}.{m.group(1).lower() if m else 'png'}"
        cap = fig.find("figcaption")
        caption = re.sub(r"\s+", " ", cap.get_text(" ")).strip() if cap else ""
        try:
            _, data = get(url, timeout=30)
            with open(os.path.join(images_dir, filename), "wb") as f:
                f.write(data)
            manifest.append({"index": i, "file": filename, "caption": caption})
        except (urllib.error.URLError, OSError) as e:
            warn(f"figure {i}: {url}: {e}")
    with open(os.path.join(paper_dir, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return len(manifest), len(figures)


def html_to_markdown(soup):
    from markdownify import markdownify as md
    article = soup.find("article") or soup.find("body") or soup
    for tag in article.find_all(["script", "style", "nav"]):
        tag.decompose()
    return md(str(article), heading_style="ATX", strip=["script", "style"])


# ---------- PDF route ----------

def have_poppler():
    return all(shutil.which(t) for t in ("pdftotext", "pdfimages"))


def download_pdf(url, paper_dir, timeout=120):
    _, data = get(url, timeout=timeout)
    if not data.startswith(b"%PDF"):
        raise RuntimeError(f"{url} did not return a PDF")
    path = os.path.join(paper_dir, "paper.pdf")
    set_aside(path)
    with open(path, "wb") as f:
        f.write(data)
    return path


CAPTION_RE = re.compile(r"^(Figure|Fig\.)\s*(\d+)\s*[:.|]\s*(.*)", re.I)


def pdf_to_markdown(pdf_path):
    """Plain-text conversion: one '## Page N' section per page, paragraphs reflowed."""
    text = subprocess.run(["pdftotext", "-enc", "UTF-8", pdf_path, "-"],
                          check=True, capture_output=True, text=True).stdout
    pages = text.split("\f")
    out, captions = [], {}
    for n, page in enumerate(pages, 1):
        if not page.strip():
            continue
        paras = []
        for block in re.split(r"\n\s*\n", page):
            lines = [l.strip() for l in block.splitlines() if l.strip()]
            if not lines:
                continue
            para = " ".join(lines)
            para = re.sub(r"(\w)- (\w)", r"\1\2", para)  # undo end-of-line hyphenation
            m = CAPTION_RE.match(para)
            if m and m.group(2) not in captions:
                captions[m.group(2)] = {"figure": int(m.group(2)), "page": n,
                                        "caption": para}
            paras.append(para)
        out.append(f"## Page {n}\n\n" + "\n\n".join(paras))
    return "\n\n".join(out) + "\n", sorted(captions.values(), key=lambda c: c["figure"])


def pdf_images(pdf_path, paper_dir, captions):
    images_dir = os.path.join(paper_dir, "images")
    os.makedirs(images_dir, exist_ok=True)
    # -p adds the page number to each file name: img-<page>-<n>.png
    subprocess.run(["pdfimages", "-png", "-p", pdf_path, os.path.join(images_dir, "img")],
                   check=True, capture_output=True)
    files = []
    for path in sorted(glob.glob(os.path.join(images_dir, "img-*.png"))):
        # drop tiny images (logos, icons, masks) that pdfimages just extracted
        if os.path.getsize(path) < 5_000:
            os.remove(path)
            continue
        m = re.match(r"img-(\d+)-(\d+)\.png", os.path.basename(path))
        files.append({"file": os.path.basename(path), "page": int(m.group(1)) if m else None})
    manifest = {
        "source": "pdf",
        "note": "Images are embedded raster images from the PDF; vector figures are not "
                "extracted. Read paper.pdf at the listed page to see a figure.",
        "captions": captions,
        "images": files,
    }
    with open(os.path.join(paper_dir, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return len(files), len(captions)


# ---------- output ----------

def write_paper_md(paper_dir, meta, fields, body, note=""):
    fm = "\n".join(f"{k}: {v}" for k, v in fields.items() if v)
    lines = [f"# {meta['title']}", ""]
    if meta.get("authors"):
        lines.append(f"- **Authors**: {', '.join(meta['authors'])}")
    if meta.get("venue"):
        lines.append(f"- **Venue**: {meta['venue']}")
    lines.append(f"- **Year**: {meta['year']}")
    for label, key in (("arXiv", "arxiv"), ("DOI", "doi")):
        if fields.get(key):
            lines.append(f"- **{label}**: {fields[key]}")
    if note:
        lines.append(f"- **Note**: {note}")
    if not body and meta.get("abstract"):
        body = f"## Abstract\n\n{meta['abstract']}\n"
    text = f"---\n{fm}\n---\n\n" + "\n".join(lines) + "\n\n---\n\n" + (body or "")
    with open(os.path.join(paper_dir, "paper.md"), "w", encoding="utf-8") as f:
        f.write(text)
    return len(body or "")


def convert_pdf(pdf_path, paper_dir, meta, fields):
    if not have_poppler():
        fields["converted"] = "none"
        write_paper_md(paper_dir, meta, fields, "",
                       "paper.pdf saved but not converted (poppler missing: `brew install "
                       "poppler`, then rerun with --force)")
        return "PDF saved, NOT converted (no poppler)"
    for name in ("images", "figures.json"):
        set_aside(os.path.join(paper_dir, name))
    body, captions = pdf_to_markdown(pdf_path)
    n_images, n_captions = pdf_images(pdf_path, paper_dir, captions)
    fields["converted"] = "pdf"
    n = write_paper_md(paper_dir, meta, fields, body,
                       "converted from PDF (plain text, one section per page; check "
                       "equations and tables against paper.pdf)")
    return f"paper.md {n:,} chars [pdf], captions {n_captions}, raster images {n_images}"


# ---------- per-input flows ----------

class Job:
    def __init__(self, args):
        self.args = args

    def target(self, meta):
        slug = self.args.slug or slugify(meta["title"])
        return os.path.join(OUT_ROOT, f"{meta['year']}_{slug}")

    def prepare(self, meta, route):
        """Print the plan; return paper_dir, or None when nothing should be written."""
        paper_dir = self.target(meta)
        exists = os.path.exists(os.path.join(paper_dir, "paper.md"))
        note = ""
        if exists:
            note = "  (already saved, will overwrite; old files -> *.stale)" if self.args.force \
                else "  (already saved, skip; use --force)"
        print(f"{meta['title']} ({meta['year']})\n  -> {paper_dir}/  [{route}]{note}")
        if self.args.dry_run or (exists and not self.args.force):
            return None
        os.makedirs(paper_dir, exist_ok=True)
        set_aside(os.path.join(paper_dir, "paper.md"))
        return paper_dir

    # arXiv ----------------------------------------------------------
    def arxiv(self, paper_id, extra=None):
        extra = extra or {}
        meta = {"year": "20" + paper_id[:2], "venue": extra.get("venue", ""),
                "authors": extra.get("authors", []), "abstract": extra.get("abstract", "")}
        try:
            api = arxiv_meta(paper_id)
            meta["title"] = api["title"]
            meta["authors"] = meta["authors"] or api["authors"]
            meta["abstract"] = meta["abstract"] or api["abstract"]
        except (urllib.error.URLError, OSError, RuntimeError, ET.ParseError) as e:
            warn(f"arXiv API: {e}")
        if extra.get("year"):
            meta["year"] = extra["year"]

        base_url = html = soup = None
        if not self.args.use_pdf:
            base_url, html = fetch_html(paper_id)
        if html:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")
            meta["title"] = clean_title(soup) or meta.get("title")
        if not meta.get("title"):
            raise RuntimeError(f"no title found for arXiv {paper_id}")

        route = "arxiv/html" if html else "arxiv/pdf"
        paper_dir = self.prepare(meta, route)
        if not paper_dir:
            return
        fields = {"source": f"https://arxiv.org/abs/{paper_id}",
                  "arxiv": f"https://arxiv.org/abs/{paper_id}",
                  "doi": extra.get("doi") and f"https://doi.org/{extra['doi']}",
                  "access": "open", "fetched": TODAY}
        try:
            pdf_path = download_pdf(f"https://arxiv.org/pdf/{paper_id}", paper_dir)
            fields["pdf"] = f"https://arxiv.org/pdf/{paper_id}"
        except (urllib.error.URLError, OSError, RuntimeError) as e:
            if not html:
                raise
            pdf_path = None
            warn(f"PDF download failed: {e}")

        if html:
            for name in ("paper.html", "images", "figures.json"):
                set_aside(os.path.join(paper_dir, name))
            with open(os.path.join(paper_dir, "paper.html"), "w", encoding="utf-8") as f:
                f.write(html)
            if not base_url.endswith("/"):
                base_url += "/"
            saved, total = download_figures(soup, base_url, paper_dir)
            fields["html"] = base_url
            fields["converted"] = "html"
            n = write_paper_md(paper_dir, meta, fields, html_to_markdown(soup))
            summary = f"paper.md {n:,} chars [html], figures {saved}/{total}"
        else:
            set_aside(os.path.join(paper_dir, "paper.html"))
            summary = convert_pdf(pdf_path, paper_dir, meta, fields)
        print(f"  {summary}" + ("" if pdf_path else ", no PDF"))

    # DOI ------------------------------------------------------------
    def doi(self, doi):
        meta = openalex_meta(doi)
        s2_arxiv, s2_pdf = s2_links(doi)
        arxiv_id = meta["arxiv_id"] or s2_arxiv
        if s2_pdf and s2_pdf not in meta["pdf_candidates"]:
            meta["pdf_candidates"].append(s2_pdf)
        if self.args.title:
            meta["title"] = self.args.title
        if self.args.year:
            meta["year"] = self.args.year
        if not meta["title"] or not meta["year"]:
            raise RuntimeError(f"OpenAlex has no title/year for {doi}; pass --title and --year")

        if arxiv_id and not self.args.pdf_source:
            print(f"  {doi} is on arXiv as {arxiv_id}; using the arXiv route")
            return self.arxiv(arxiv_id, {"doi": doi, "venue": meta["venue"],
                                         "authors": meta["authors"], "year": meta["year"]})

        self.pdf_flow(meta, {"source": f"https://doi.org/{doi}", "doi": f"https://doi.org/{doi}"},
                      self.args.pdf_source, meta["pdf_candidates"])

    # PDF URL / file ---------------------------------------------------
    def pdf_input(self, kind, value):
        if self.args.doi:
            self.args.pdf_source = value
            return self.doi(self.args.doi)
        if not (self.args.title and self.args.year):
            raise RuntimeError("a bare PDF needs --title and --year (or --doi for metadata)")
        meta = {"title": self.args.title, "year": self.args.year,
                "venue": self.args.venue or "", "authors": [], "abstract": ""}
        source = value if kind == "url" else ""
        self.pdf_flow(meta, {"source": source}, value, [])

    def pdf_flow(self, meta, fields, pdf_source, candidates):
        """Get a PDF from pdf_source, an existing paper.pdf, or the candidates; then convert."""
        target = self.target(meta)
        existing = os.path.join(target, "paper.pdf")
        if pdf_source:
            plan = f"pdf from {pdf_source}"
        elif os.path.exists(existing):
            plan = "pdf already in folder"
        elif candidates:
            plan = f"pdf, {len(candidates)} open-access link(s) to try"
        else:
            plan = "metadata only (no open-access PDF)"
        paper_dir = self.prepare(meta, plan)
        if not paper_dir:
            return
        fields.update({"fetched": TODAY})

        pdf_path = None
        if pdf_source and os.path.isfile(os.path.expanduser(pdf_source)):
            src = os.path.abspath(os.path.expanduser(pdf_source))
            pdf_path = os.path.join(paper_dir, "paper.pdf")
            if src != os.path.abspath(pdf_path):
                set_aside(pdf_path)
                shutil.copyfile(src, pdf_path)
            fields.update({"pdf": "local file", "access": "local"})
        elif pdf_source:
            pdf_path = download_pdf(pdf_source, paper_dir)
            fields.update({"pdf": pdf_source, "access": "open"})
        elif os.path.exists(existing):
            pdf_path = existing
            fields.update({"pdf": "paper.pdf (already in folder)", "access": "local"})
        else:
            for url in candidates:
                try:
                    pdf_path = download_pdf(url, paper_dir)
                    fields.update({"pdf": url, "access": "open"})
                    break
                except (urllib.error.URLError, OSError, RuntimeError) as e:
                    warn(f"{url}: {e}")

        if pdf_path:
            summary = convert_pdf(pdf_path, paper_dir, meta, fields)
        elif candidates:
            fields.update({"access": "blocked", "converted": "none", "pdf": candidates[0]})
            write_paper_md(paper_dir, meta, fields, "",
                           f"open-access PDF exists but refused scripted download: "
                           f"{candidates[0]} . Download it in a browser and rerun with "
                           f"--pdf-source <file> --force")
            summary = f"NO FULL TEXT (download refused): get {candidates[0]} manually"
        else:
            fields.update({"access": "paywalled", "converted": "none"})
            write_paper_md(paper_dir, meta, fields, "",
                           "full text NOT downloaded. Find a copy (author page, company lab "
                           "page, Wayback) and rerun with --pdf-source, or drop paper.pdf "
                           "into this folder and rerun with --force")
            summary = "NO FULL TEXT: metadata + abstract only"
        print(f"  {summary}")

    def run(self, arg):
        kind, value = classify(arg)
        if kind == "arxiv":
            return self.arxiv(value)
        if kind == "doi":
            return self.doi(value)
        return self.pdf_input(kind, value)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", help="arXiv IDs/URLs, DOIs, PDF URLs or PDF files")
    ap.add_argument("--dry-run", action="store_true", help="only print title, target folder and route")
    ap.add_argument("--force", action="store_true", help="re-fetch papers that are already saved")
    ap.add_argument("--use-pdf", action="store_true", help="arXiv: skip HTML, convert the PDF")
    ap.add_argument("--pdf-source", help="DOI: PDF URL or local file to use as the full text")
    ap.add_argument("--doi", help="bare PDF: take metadata from this DOI")
    ap.add_argument("--title", help="override / provide the title")
    ap.add_argument("--year", help="override / provide the year")
    ap.add_argument("--venue", help="bare PDF: venue")
    ap.add_argument("--slug", help="folder slug instead of one built from the title "
                                   "(use it to match an existing folder)")
    args = ap.parse_args()
    if len(args.inputs) > 1 and (args.pdf_source or args.doi or args.title or args.slug):
        ap.error("--pdf-source, --doi, --title and --slug apply to a single input")

    job, failed = Job(args), []
    for p in args.inputs:
        try:
            job.run(p)
        except Exception as e:  # keep going on batch runs
            print(f"ERROR {p}: {e}", file=sys.stderr)
            failed.append(p)
    if failed:
        print(f"\nFailed: {' '.join(failed)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
