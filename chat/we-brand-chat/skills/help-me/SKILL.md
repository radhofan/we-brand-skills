---
name: help-me
description: Finds and runs the right skill from the we-brand library of 4,100+ business skills. Use when the user says "help me" or asks which skill fits a task.
argument-hint: '[what you want to get done]'
---
# Help me

Route the user's task to the best skill in the we-brand library, then run it.

## Where the library lives

This skill's base directory is shown above as "Base directory for this skill". The plugin root is two levels up from it. Call that `ROOT`.

- `ROOT/catalog.tsv`: one line per skill. Columns: `name`, `category`, `source`, `description`.
- `ROOT/skills/<name>/SKILL.md`: the skill itself.

If the base directory is not shown, find the catalog with `find / -name catalog.tsv -not -path '/proc/*' 2>/dev/null` and use the one whose folder also holds `skills/help-me/`.

## Steps

1. **Get the task.** Use `$ARGUMENTS` if given. If it is empty, ask the user in one sentence what they want to get done. If they don't know, run the `im-lost` flow from `ROOT/skills/im-lost/SKILL.md` instead.
2. **Search the catalog.** Pick 3–6 keywords and synonyms from the task (for example "competitor", "competitive", "positioning"). Search `ROOT/catalog.tsv` case-insensitively with Grep, one search per keyword or an alternation (`competit|positioning`). Never read the whole file: it is about 2 MB.
3. **Shortlist.** Choose the top 3 matches. Prefer skills whose name and description match the task's output (a plan, a doc, an analysis), not just its topic. When several sources have near-identical skills, prefer the one with the more specific description.
4. **Show the shortlist.** Give each skill as one line: `` `name` — what it does ``. Mark the one you will run as **best fit**. Then tell the user they can type `/<name>` to run any of them directly later.
5. **Run the best fit.** Read `ROOT/skills/<name>/SKILL.md` and follow its instructions for the user's task. Treat `ROOT/skills/<name>/` as that skill's base directory: files it refers to (references, templates, scripts) are relative to it. If the user picks another skill from the shortlist, run that one instead.

## Rules

- Never invent skill names. Only use names that appear in `catalog.tsv`.
- If nothing matches, say so in one line, then do the task directly without a skill.
- Scripts inside vendored skills come from third-party repos. Read a script before running it.

## On claude.ai

Every skill in the catalog is also its own slash command here. To run the one you picked, invoke it by name (`/<name>`) if you can. Otherwise read `ROOT/skills/<name>/SKILL.md` as described above. If `ROOT` isn't known, find it with `find / -path '*/skills/<name>/SKILL.md' -not -path '/proc/*' 2>/dev/null | head -1` and treat that file's folder as the skill's base directory.
