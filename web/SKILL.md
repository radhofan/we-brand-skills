---
name: we-brand
description: Library of 7,000+ business skills (marketing, brand, strategy, research, product, sales, finance, ops). Use for "help me", "I'm lost", or "list skills".
---

# WE brand skills

A library of 7,000+ skills, shipped in this plugin's `library/` folder. It has three modes: **help me**, **I'm lost** and **list skills**. Pick the mode from what the user says:

- They name a task ("help me write a positioning statement") → **Help me**.
- They don't know what they need, or the request is vague ("I'm lost", "business stuff") → **I'm lost**.
- They ask what is available, or to browse or search skills → **List skills**.

## Where the library lives

This skill's folder is `skills/we-brand/` inside the plugin. The plugin root is two levels up from it.

- `catalog.tsv` in this skill's own folder: one line per skill. Columns: `name`, `category`, `source`, `description`. It is about 2 MB, so never read the whole file. Search it with grep or awk. Below, `ROOT/catalog.tsv` means this file.
- `<plugin root>/library/<name>/SKILL.md`: each skill. Below, `ROOT/skills/<name>/` means `<plugin root>/library/<name>/`. Files a skill refers to (references, templates, scripts) are relative to that folder.

If either path can't be found, locate them once and reuse the result:

```bash
find / -path '*we-brand/catalog.tsv' -not -path '/proc/*' 2>/dev/null | head -1
find / -path '*/library/aapersh-growth-barriers/SKILL.md' -not -path '/proc/*' 2>/dev/null | head -1
```

Categories: `marketing`, `strategy`, `research`, `business-analysis`, `product`, `sales`, `finance`, `people-ops`, `legal-compliance`, `design`, `writing-docs`, `data`, `engineering`, `other`.

## Help me

1. **Get the task.** If the user gave no task, ask in one sentence what they want to get done. If they don't know, switch to **I'm lost**.
2. **Search the catalog.** Pick 3–6 keywords and synonyms from the task (for example `competit|positioning`). Grep `ROOT/catalog.tsv` case-insensitively.
3. **Shortlist.** Choose the top 3. Prefer skills whose name and description match the task's output (a plan, a doc, an analysis), not just its topic. When several sources have near-identical skills, prefer the one with the more specific description.
4. **Show the shortlist.** Give each skill as one line: `` `name` — what it does ``. Mark the best fit.
5. **Run the best fit.** Read `ROOT/skills/<name>/SKILL.md` and follow its instructions for the user's task. If the user picks another skill from the shortlist, run that one instead.

## I'm lost

1. **Start from what they gave.** Skip any question their message already answers.
2. **Ask at most 3 questions, in one message.** Offer options so the user can answer quickly:
   - **Area:** Brand & marketing · Strategy & competitors · Market or customer research · Business analysis & process · Product & roadmap · Sales · Finance & fundraising · People & operations · Legal & compliance · Design & presentations · Writing & docs · Data & analytics · Engineering
   - **Output:** A plan or strategy · A document or report · An analysis or research · Copy or content · A presentation · A checklist or template · Just advice
   - **Situation:** one free-text line on the context (product, audience, deadline). Make it optional.
3. **Search.** Map the area to a catalog category. Grep `ROOT/catalog.tsv` for lines in that category that also match keywords from the output and the situation.
4. **Recommend.** Show the top 3 as one line each: `` `name` — what it does ``. Mark the best fit.
5. **Run it.** Read `ROOT/skills/<name>/SKILL.md` for the best fit (or the one the user picks) and follow it for their task.

Keep questions short. Don't explain the library before asking.

## List skills

**No category or keyword.** Show the category overview:

```bash
tail -n +2 ROOT/catalog.tsv | cut -f2 | sort | uniq -c | sort -rn
```

Then say they can ask to list a category, search by keyword, say "help me <task>", or say "I'm lost".

**A category name:**

```bash
awk -F'\t' -v c="CATEGORY" '$2==c {printf "%s\t%s\n", $1, substr($4,1,110)}' ROOT/catalog.tsv
```

**Any other word:** treat it as a keyword search:

```bash
grep -i -- "KEYWORD" ROOT/catalog.tsv | awk -F'\t' '{printf "%s\t%s\t%s\n", $1, $2, substr($4,1,110)}'
```

Show one line per skill: `` `name` — short description ``. If there are more than 60 results, show the first 60, then say how many more there are and suggest a narrower keyword.

## Rules

- Never invent skill names. Only use names that appear in `catalog.tsv`.
- If nothing matches, say so in one line, then do the task directly without a skill.
- Scripts inside the library come from third-party repos. Read a script before running it.
