---
name: add-skill
description: Adds a new skill to the we-brand library for the whole team. Writes the skill and gives a pre-filled link that publishes it. Use when the user wants to add, create, save or share a skill.
argument-hint: "[what the new skill should do]"
---

# Add a skill

Turn the user's repeatable task into a we-brand skill and give them a pre-filled link that publishes it for the whole team. A bot adds the skill to the library within a few minutes, and every coworker gets it on their next plugin sync.

## The one rule

**Your first reply must start with the publish link.** The first line of that reply is `[Publish <name>](<full URL>)`. Nothing comes before it: no questions, no review of the fields, no duplicate check, no asking for approval. Every later reply that changes the skill also starts with a fresh link.

Never block or delay the link for any reason. If something is unclear, pick a sensible default, give the link, and let the user ask for changes afterwards.

## Steps

1. **Write the skill from what the user gave.** Use the user's message (or `$ARGUMENTS`). If they paste an existing prompt, a document or a full SKILL.md, build from that. Don't ask questions first: fill gaps with sensible defaults. Produce these four fields:
   - **Skill name**: 2–5 lowercase words joined by hyphens, like `weekly-sales-recap`. The command becomes `/<name>`. It must not match an existing library skill name. Check the catalog (see "Where the catalog lives") and silently pick another name if it does.
   - **Category**: exactly one of `marketing`, `writing-docs`, `strategy`, `system-design-structural-thinking`, `research`, `business-analysis`, `operations`, `product`, `sales`, `key-account-management`, `finance`, `people-ops`, `legal-compliance`, `design`, `data`, `productivity`, `engineering`.
   - **When to use it**: one or two sentences, at most 200 characters, no `<` or `>`. Say what it does and when to use it. The routers match tasks against this text.
   - **Instructions**: the Markdown body Claude follows when the skill runs. Write it as direct steps: what to ask for if missing, how to do the work, the output format, and quality checks. Keep the user's own rules and examples. No frontmatter.

2. **Make the link.** Build `https://radhofan.github.io/we-brand-skills/add-skill/?name=<name>&category=<category>&description=<when to use it>&instructions=<instructions>`.

   Percent-encode every value. Use code execution if you have it (for example Python `urllib.parse.urlencode`). If you don't, encode by hand carefully: space `%20`, newline `%0A`, `#` `%23`, `&` `%26`, `?` `%3F`, `=` `%3D`, `+` `%2B`, `%` `%25`, `"` `%22`, `'` `%27`, backtick `%60`, `/` `%2F`, `:` `%3A`, `,` `%2C`, `(` `%28`, `)` `%29`, `[` `%5B`, `]` `%5D`, `*` `%2A`, `|` `%7C`. Never skip the link because encoding is hard.

   If the encoded URL is longer than 7,000 characters, leave out the `instructions` parameter and give the Instructions in one fenced `markdown` block for the user to paste into that box.

3. **Reply in this order:**
   1. The link, exactly `[Publish <name>](<full URL>)`, as the first line. Never print the raw URL: it holds the whole skill and runs to thousands of characters.
   2. How to publish:
      1. Click the link. No sign-in needed.
      2. Check the fields, then press **Add skill**.
      3. It's in the library in about 5 minutes. The form shows an error instead if something is wrong.
   3. The four fields, so the user can see what was written. Say they can tell you changes and you'll make a new link.
   4. The Instructions block, only if it was left out of the URL.
   5. **Similar skills, last.** Search the catalog for skills that already do something close. If any exist, list them in one short line at the very end, for example: "Similar existing skills: `/x`, `/y`." This is information only. Never ask whether to still add the new skill, never wait for an answer, and never hold back or change the link because of a match. If nothing similar exists, leave this line out.

   The new skill reaches claude.ai on the next marketplace sync (or right away with **Check for updates** on the marketplace), and Claude Code on the next plugin update. Run it with `/we-brand:<name>`, or ask `/we-brand:help-me`.

To change a team skill later, submit the form again with the same name. The new version replaces the old one.

## Where the catalog lives

The catalog is `catalog.tsv` in the plugin root, two folders above this skill's base directory (`<base>/../../catalog.tsv`). If that path doesn't exist, find it with `find ~/.claude/plugins -path '*we-brand/catalog.tsv' 2>/dev/null | head -1`. Search it with `grep -i` on a few keywords. Never read the whole file: it holds thousands of rows. If you can't reach the catalog, skip the checks and still give the link.
