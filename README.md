# 📚 Obsidian Paper Vault

A minimum working example for managing academic papers with Obsidian + Claude/LLM collaboration.

## Design Philosophy

```
You drop papers → Claude organizes → You control everything via Git
```

- **`raw/`** — your inputs (PDFs, markdown summaries, image screenshots)
- **`wiki/`** — LLM-maintained structured knowledge base
- **`notes/`** — your private scratch space (LLM never touches this)
- **`CLAUDE.md`** — rules that define how Claude should behave in this vault

## Quickstart

### 1. Clone & open in Obsidian

```bash
git clone https://github.com/YOUR_USERNAME/obsidian-paper-vault
```

Open the repo root as an Obsidian vault: **Obsidian → Open folder as vault**.

### 2. Install recommended plugins

In Obsidian → Settings → Community Plugins, install:

| Plugin | Purpose |
|--------|---------|
| [Dataview](https://github.com/blacksmithgu/obsidian-dataview) | SQL-like queries across your paper notes |
| [Templater](https://github.com/SilentVoid13/Templater) | Auto-fill frontmatter when adding a paper |
| [PDF++](https://github.com/RyotaUshio/obsidian-pdf-plus) | Annotate PDFs directly inside Obsidian |
| [Zotero Integration](https://github.com/mgmeyers/obsidian-zotero-integration) | Pull citation metadata from Zotero (optional) |

### 3. Add a paper (manual flow)

1. Drop the PDF into `raw/papers/`
2. Screenshot key figures → save to `raw/images/`
3. Copy the paper template from `templates/paper-note.md`
4. Fill in metadata and paste your notes into `wiki/papers/`
5. Ask Claude to update `wiki/concepts/` and `_index.md`

### 4. Add a paper (Claude Code flow)

```bash
# In your vault root:
claude
> Read all files in raw/ and update the wiki following the rules in CLAUDE.md
```

## Folder Structure

```
obsidian-paper-vault/
├── raw/
│   ├── papers/          # Drop PDFs or .md summaries here
│   └── images/          # Figures / screenshots from papers
├── wiki/
│   ├── papers/          # One .md note per paper (LLM-maintained)
│   ├── concepts/        # One .md per key concept (LLM-maintained)
│   └── topics/          # Broader topic overviews (LLM-maintained)
├── notes/               # Your personal scratch space (LLM never writes here)
├── templates/
│   └── paper-note.md    # Template for new paper notes
├── _index.md            # Master index (LLM-maintained)
├── CLAUDE.md            # Rules for Claude / LLM behavior
└── .obsidian/           # Obsidian config (committed for reproducibility)
```

## Human Control Checklist

- [ ] `CLAUDE.md` defines what Claude can and cannot do
- [ ] `notes/` folder is always written by you, never by LLM
- [ ] Every LLM update is a separate Git commit → always revertable
- [ ] Dataview queries (not LLM memory) are your source of truth

## References

See [REFERENCES.md](./REFERENCES.md) for the sources this workflow is based on.
