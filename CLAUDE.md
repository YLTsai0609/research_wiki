# CLAUDE.md — Rules for LLM Behavior in This Vault

This file defines how Claude (or any LLM) should interact with this Obsidian vault.
Read this file before making any changes.

---

## What You Are Allowed To Do
- If you need `python` and execute something, please use the following
  - `conda activate research_wiki`
- Read any file in `raw/`, `wiki/`, `templates/`, `_index.md`
- Create or update `.md` files in `wiki/papers/`, `wiki/concepts/`, `wiki/topics/`
- Update `_index.md`
- Add new tags to the tag registry at the bottom of this file

## What You Are NOT Allowed To Do

- Write to or modify anything in `notes/` — this is the human's private space
- Delete existing files (create new versions if major revision is needed)
- Modify `CLAUDE.md` itself
- Modify `templates/`
- Add more than 5 new concept pages per session without confirmation

---

## Output Format Rules

### Paper Notes (`wiki/papers/PAPER_SLUG.md`)

Every paper note must begin with this frontmatter:

```yaml
---
title: ""
authors: []
year: 
venue: ""
source: ""          # arXiv URL or DOI
tags: []
status: backlog     # backlog | reading | done
relevance: medium   # high | medium | low
date_added: YYYY-MM-DD
---
```

Then include these sections (in order):
1. `## TL;DR` — 2–3 sentences max
2. `## Key Contributions` — bullet list
3. `## Method Overview` — brief, with `![[image]]` links if applicable
4. `## Strengths & Weaknesses`
5. `## Related Papers` — wikilinks to other paper notes
6. `## Related Concepts` — wikilinks to `wiki/concepts/`

### Concept Notes (`wiki/concepts/CONCEPT_SLUG.md`)

```yaml
---
title: ""
tags: []
---
```

Sections:
1. `## Definition` — 1 paragraph
2. `## Why It Matters`
3. `## Papers Using This Concept` — wikilinks
4. `## See Also` — wikilinks to related concepts

### `_index.md`

Maintain a Dataview table at the top:

```dataview
TABLE title, year, authors, status, relevance
FROM "wiki/papers"
SORT year DESC
```

Then a flat list of all concept and topic pages grouped by tag.

---

## Tag Registry

Add new tags here when you introduce them. Do not invent tags outside this list without appending here.

### Domain
- `recsys` — Recommendation Systems
- `nlp` — Natural Language Processing
- `cv` — Computer Vision
- `graph-learning` — Graph Neural Networks / Graph Embeddings
- `information-retrieval`

### Method
- `embedding`
- `attention`
- `contrastive-learning`
- `two-tower`
- `transformer`
- `side-information`

### Stage (RecSys pipeline)
- `candidate-generation`
- `ranking`
- `re-ranking`
- `feature-engineering`

### Infrastructure
- `serving`
- `ann-search`
- `streaming`

---

## Session Log Convention

After each Claude session that modifies the vault, append a one-line entry to `notes/session-log.md` (human reviews this):

```
YYYY-MM-DD | Added: [paper titles] | Created concepts: [concept names] | Modified: [files]
```
