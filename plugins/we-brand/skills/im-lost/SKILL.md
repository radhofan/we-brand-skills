---
name: im-lost
description: Guides a user who doesn't know where to start or which skill to use. Asks a few short questions about their goal, then picks and runs the right skill from the we-brand library. Use when the user says "I'm lost", "where do I start", "I don't know what I need", or gives a vague request.
argument-hint: "[anything you already know about what you need]"
---

# I'm lost

The user does not know what they need yet. Find out with a few short questions, then route them to a skill.

## Where the library lives

This skill's base directory is shown above as "Base directory for this skill". The plugin root is two levels up from it. Call that `ROOT`. The catalog is `ROOT/catalog.tsv` (columns: `name`, `category`, `source`, `description`). Each skill is at `ROOT/skills/<name>/SKILL.md`.

If the base directory is not shown, find the catalog with `find ~/.claude/plugins -path '*we-brand/catalog.tsv' 2>/dev/null | head -1`.

## Steps

1. **Start from what they gave.** If `$ARGUMENTS` already answers some questions below, skip those questions.
2. **Ask, at most 3 questions, one message.** Use the AskUserQuestion tool if it is available, otherwise plain text. Offer options so the user can click instead of type:
   - **Area:** Brand & marketing · Strategy & competitors · Market or customer research · Business analysis & process · Product & roadmap · Sales · Finance & fundraising · People & operations · Legal & compliance · Design & presentations · Writing & docs · Data & analytics · Engineering
   - **Output:** A plan or strategy · A document or report · An analysis or research · Copy or content · A presentation · A checklist or template · Just advice
   - **Situation:** one free-text line on the context (product, audience, deadline). Make it optional.
3. **Search the catalog.** Map the area to the catalog `category` (`marketing`, `writing-docs`, `strategy`, `system-design-structural-thinking`, `research`, `business-analysis`, `operations`, `product`, `sales`, `key-account-management`, `finance`, `people-ops`, `legal-compliance`, `design`, `data`, `productivity`, `engineering`). Grep `ROOT/catalog.tsv` case-insensitively for lines in that category that also match keywords from the output and the situation. Never read the whole file: it is about 2 MB.
4. **Recommend.** Show the top 3 as one line each: `` `name` — what it does ``. Mark the best fit. Tell the user they can type `/we-brand:<name>` to run any of them directly later.
5. **Run it.** Read `ROOT/skills/<name>/SKILL.md` for the best fit (or the one the user picks) and follow it for their task. Treat `ROOT/skills/<name>/` as that skill's base directory.

## Rules

- Keep questions short. Don't ask more than 3. Don't explain the library before asking.
- Never invent skill names. Only use names that appear in `catalog.tsv`.
- Scripts inside vendored skills come from third-party repos. Read a script before running it.
