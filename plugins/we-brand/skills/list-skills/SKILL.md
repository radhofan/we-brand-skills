---
name: list-skills
description: Lists the skills in the we-brand library, by category or by keyword. Use when the user asks what skills are available, wants to browse skills, or runs /list-skills.
argument-hint: "[category or keyword]"
---

# List skills

Show what is in the we-brand library.

## Where the library lives

This skill's base directory is shown above as "Base directory for this skill". The plugin root is two levels up from it. Call that `ROOT`. The catalog is `ROOT/catalog.tsv` (columns: `name`, `category`, `source`, `description`). It is about 2 MB, so never read the whole file.

If the base directory is not shown, find it with `find ~/.claude/plugins -path '*we-brand/catalog.tsv' 2>/dev/null | head -1`.

## Steps

**No argument, or the user asks what we-brand is or what skills exist.** Read `OVERVIEW.md` in this skill's base directory and output it exactly as written: the same sentence, table, rows, order, numbers and wording. Never recount the catalog, rename or reorder categories, or rewrite the "Typical uses" text. If the user writes in another language, translate only the first sentence, the "Typical uses" cells and the bullet text; keep category labels, names, numbers and commands unchanged.

**Argument is a category name** (`marketing`, `writing-docs`, `strategy`, `system-design-structural-thinking`, `research`, `business-analysis`, `operations`, `product`, `sales`, `key-account-management`, `finance`, `people-ops`, `legal-compliance`, `design`, `data`, `productivity`, `engineering`):

```bash
awk -F'\t' -v c="CATEGORY" '$2==c {printf "%s\t%s\n", $1, substr($4,1,110)}' ROOT/catalog.tsv
```

**Any other argument:** treat it as a keyword search across name and description:

```bash
grep -i -- "KEYWORD" ROOT/catalog.tsv | awk -F'\t' '{printf "%s\t%s\t%s\n", $1, $2, substr($4,1,110)}'
```

## Output

- One line per skill: `` `name` — short description ``.
- If there are more than 60 results, show the first 60, then say how many more there are and suggest a narrower keyword.
- Tell the user any skill runs with `/we-brand:<name>`.
- The full browsable list is `CATALOG.md` in the repo root on GitHub.
