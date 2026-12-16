---
name: im-lost
description: Asks up to 3 quick questions, then picks and runs a we-brand skill. Use when the user is lost, unsure where to start, or vague.
argument-hint: '[anything you already know about what you need]'
---
# I'm lost

The user does not know what they need yet. Find out with a few short questions, then route them to a skill.

## Where the library lives

This skill's base directory is shown above as "Base directory for this skill". The plugin root is two levels up from it. Call that `ROOT`. The catalog is `ROOT/catalog.tsv` (columns: `name`, `category`, `source`, `description`). Each skill is at `ROOT/skills/<name>/SKILL.md`.

If the base directory is not shown, find the catalog with `find / -name catalog.tsv -not -path '/proc/*' 2>/dev/null` and use the one whose folder also holds `skills/help-me/`.

## Steps

1. **Start from what they gave.** If `$ARGUMENTS` already answers some questions below, skip those questions.
2. **Ask, at most 3 questions, one message.** Use the AskUserQuestion tool if it is available, otherwise plain text. Offer options so the user can click instead of type:
   - **Area:** Brand & marketing · Strategy & competitors · Market or customer research · Business analysis & process · Product & roadmap · Sales · Finance & fundraising · People & operations · Legal & compliance · Design & presentations · Writing & docs · Data & analytics · Engineering
   - **Output:** A plan or strategy · A document or report · An analysis or research · Copy or content · A presentation · A checklist or template · Just advice
   - **Situation:** one free-text line on the context (product, audience, deadline). Make it optional.
3. **Search the catalog.** Map the area to the catalog `category` (`marketing`, `writing-docs`, `strategy`, `system-design-structural-thinking`, `research`, `business-analysis`, `operations`, `product`, `sales`, `key-account-management`, `finance`, `people-ops`, `legal-compliance`, `design`, `data`, `productivity`, `engineering`). Grep `ROOT/catalog.tsv` case-insensitively for lines in that category that also match keywords from the output and the situation. Never read the whole file: it is about 2 MB.
4. **Recommend.** Show the top 3 as one line each: `` `name` — what it does ``. Mark the best fit. Tell the user they can type `/<name>` to run any of them directly later.
5. **Run it.** Read `ROOT/skills/<name>/SKILL.md` for the best fit (or the one the user picks) and follow it for their task. Treat `ROOT/skills/<name>/` as that skill's base directory.

## Rules

- Keep questions short. Don't ask more than 3. Don't explain the library before asking.
- Never invent skill names. Only use names that appear in `catalog.tsv`.
- Scripts inside vendored skills come from third-party repos. Read a script before running it.

## On claude.ai

Every skill in the catalog is also its own slash command here. To run the one you picked, invoke it by name (`/<name>`) if you can. Otherwise read `ROOT/skills/<name>/SKILL.md` as described above. If `ROOT` isn't known, find it with `find / -path '*/skills/<name>/SKILL.md' -not -path '/proc/*' 2>/dev/null | head -1` and treat that file's folder as the skill's base directory.
