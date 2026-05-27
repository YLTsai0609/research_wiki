# 📖 Paper Vault Index

> Maintained by Claude. Query via Dataview. Do not edit manually.

---

## All Papers

```dataview
TABLE title, year, status, relevance, tags
FROM "wiki/papers"
SORT year DESC
```

## Reading Queue

```dataview
TABLE title, year, authors
FROM "wiki/papers"
WHERE status = "reading" OR status = "backlog"
SORT relevance DESC
```

## Concepts

```dataview
LIST
FROM "wiki/concepts"
SORT file.name ASC
```

## Topics

```dataview
LIST
FROM "wiki/topics"
SORT file.name ASC
```
