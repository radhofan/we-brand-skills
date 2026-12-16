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

**No argument.** Print the category overview:

```bash
tail -n +2 ROOT/catalog.tsv | cut -f2 | sort | uniq -c | sort -rn
```

Show it as a short list: category and count. Under it, say:
- `/list-skills <category>` lists a category.
- `/list-skills <keyword>` searches all skills.
- `/help-me <task>` picks a skill for a task.
- `/im-lost` asks a few questions first.

**Argument is a category name** (`marketing`, `strategy`, `research`, `business-analysis`, `product`, `sales`, `finance`, `people-ops`, `legal-compliance`, `design`, `writing-docs`, `data`, `engineering`, `other`):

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

When the user asks what we-brand is, what skills it has, or anything about the library as a whole, answer with the **no-argument overview** from the steps above, built from `catalog.tsv`, never from the skills listed in this chat's context. Those are only the 3 router skills; the rest of the library is hidden from that list on purpose.

1. One sentence: we-brand is a library of 2,500+ business skills (the exact number is the row count of `catalog.tsv` minus the header), started with `/help-me`, `/im-lost` or `/list-skills`.
2. A table with one row per category, sorted by count: category, number of skills, and a few words on typical uses drawn from that category's skill descriptions.
3. Close with how to use it: `/help-me <task>`, `/im-lost`, `/list-skills <category or keyword>`, or type `/` and a skill name to run it directly. To add a skill for the whole team, use `/add-skill`.


## On claude.ai

Every skill in the catalog is also its own slash command here. To run the one you picked, invoke it by name (`/<name>`) if you can. Otherwise read `ROOT/skills/<name>/SKILL.md` as described above. If `ROOT` isn't known, find it with `find / -path '*/skills/<name>/SKILL.md' -not -path '/proc/*' 2>/dev/null | head -1` and treat that file's folder as the skill's base directory.
