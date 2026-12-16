---
name: list-skills
description: 'Explains the we-brand library of 2,500+ skills: a table of categories with counts and examples, or skills by keyword. Use when asked what we-brand is or what skills exist.'
argument-hint: '[category or keyword]'
---
# List skills

Show what is in the we-brand library.

## Where the library lives

This skill's base directory is shown above as "Base directory for this skill". The plugin root is two levels up from it. Call that `ROOT`. The catalog is `ROOT/catalog.tsv` (columns: `name`, `category`, `source`, `description`). It is about 2 MB, so never read the whole file.

If the base directory is not shown, find it with `find / -name catalog.tsv -not -path '/proc/*' 2>/dev/null` and use the one whose folder also holds `skills/help-me/`.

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
- Tell the user any skill runs with `/<name>`.
- The full browsable list is `CATALOG.md` in the repo root on GitHub.

## How to answer "what is we-brand?" on claude.ai

When the user asks what we-brand is, what skills it has, or anything about the library as a whole, output `OVERVIEW.md` from this skill's base directory exactly as described in the no-argument step above. Never build the answer from the skills listed in this chat's context: those are only the router skills, and the rest of the library is hidden from that list on purpose.


## On claude.ai

Every skill in the catalog is also its own slash command here. To run the one you picked, invoke it by name (`/<name>`) if you can. Otherwise read `ROOT/skills/<name>/SKILL.md` as described above. If `ROOT` isn't known, find it with `find / -path '*/skills/<name>/SKILL.md' -not -path '/proc/*' 2>/dev/null | head -1` and treat that file's folder as the skill's base directory.
