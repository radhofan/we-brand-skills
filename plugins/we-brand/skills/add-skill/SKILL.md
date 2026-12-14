---
name: add-skill
description: Adds a new skill to the we-brand library for the whole team. Interviews the user, writes the skill, and gives a pre-filled link that publishes it. Use when the user wants to add, create, save or share a skill.
argument-hint: "[what the new skill should do]"
---

# Add a skill

Help the user turn a repeatable task into a we-brand skill and publish it for the whole team. Nobody needs repo access: the user submits a pre-filled GitHub form, and a bot adds the skill to the library within a few minutes. Every coworker gets it on their next plugin sync.

## Steps

1. **Understand the task.** If the user's message (or `$ARGUMENTS`) doesn't already say, ask in one short message:
   - What should the skill do, and what does it produce (a report, a plan, copy, a table)?
   - When would someone use it? What would they type?
   - Any fixed steps, rules, format, tone or examples it must follow?
   Ask at most once more if something essential is still missing. If the user pastes an existing prompt, a document or a full SKILL.md, build from that.

2. **Check for duplicates.** Search the library catalog for skills that already do this (see "Where the catalog lives"). If one fits closely, name it, then ask whether to still add a new one.

3. **Write the skill.** Produce these four fields:
   - **Skill name**: 2–5 lowercase words joined by hyphens, like `weekly-sales-recap`. The command becomes `/<name>`. It must not match an existing library skill: check the catalog, and pick another name if it does.
   - **Category**: exactly one of `marketing`, `strategy`, `research`, `product`, `business-analysis`, `sales`, `finance`, `people-ops`, `legal-compliance`, `design`, `data`, `writing-docs`, `engineering`, `other`.
   - **When to use it**: one or two sentences, at most 200 characters, no `<` or `>`. Say what it does and when to use it. The routers match tasks against this text.
   - **Instructions**: the Markdown body Claude follows when the skill runs. Write it as direct steps: what to ask for if missing, how to do the work, the output format, and quality checks. Keep the user's own rules and examples. No frontmatter.

   Show the user the four fields and ask for changes. Apply them until they're happy.

4. **Make the link.** Two ways to publish exist. Use the Google form when its URL is set, because it needs no GitHub account.

   **Google form URL:** `https://script.google.com/macros/s/AKfycbwStD2q-GkKXAgnGutYn6_TIqY8aWzZR2XsADCxSCqFhYE5uvutX6VEy671naprsVFRmQ/exec`

   - **Google form** (URL set above): build `<form URL>?name=<name>&category=<category>&description=<when to use it>&instructions=<instructions>`.
   - **GitHub form** (no URL set): build `https://github.com/radhofan/we-brand-skills/issues/new?template=add-skill.yml&title=Add skill: <name>&name=<name>&category=<category>&description=<when to use it>&instructions=<instructions>`.

   Percent-encode every value with code execution, for example Python `urllib.parse.urlencode`, never by hand. If the encoded URL is longer than 7,000 characters, leave out the `instructions` parameter. Then give the Instructions in one fenced `markdown` block for the user to paste into that box.

5. **Tell the user how to publish.** Give the link as a short Markdown link, exactly `[Publish <name>](<full URL>)`. Never print the raw URL: it holds the whole skill and runs to thousands of characters. Then give the steps for that form:
   - **Google form:**
     1. Click the link.
     2. Check the fields, then press **Add skill**.
     3. It's in the library in about 5 minutes. The form shows an error instead if something is wrong.
   - **GitHub form:**
     1. Open the link and sign in to GitHub. A free account works. Your GitHub username must be in the repo's `.github/skill-authors.txt`. If it isn't, ask the repo owner to add it.
     2. Check the fields, then press **Submit new issue**.
     3. The bot adds the skill and closes the issue with a comment, usually within 5 minutes. If something is wrong, it comments with the reason. Edit the issue to try again.

   Either way, the new skill reaches claude.ai on the next marketplace sync (or right away with **Check for updates** on the marketplace), and Claude Code on the next plugin update. Run it with `/we-brand:<name>`, or ask `/we-brand:help-me`.

To change a team skill later, submit the form again with the same name. The new version replaces the old one.

## Where the catalog lives

The catalog is `catalog.tsv` in the plugin root, two folders above this skill's base directory (`<base>/../../catalog.tsv`). If that path doesn't exist, find it with `find ~/.claude/plugins -path '*we-brand/catalog.tsv' 2>/dev/null | head -1`. Search it with `grep -i` on a few keywords. Never read the whole file: it holds thousands of rows.
