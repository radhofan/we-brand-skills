# WE brand skills

4,700+ Claude skills for marketing, brand, strategy, market research, business analysis, product, sales, finance, ops, design, writing and engineering. All of them come in one Claude Code plugin, with three starter skills that find the right one for you.

| Command | What it does |
|---|---|
| `/we-brand:help-me <task>` | Finds the best skill for your task and runs it. |
| `/we-brand:im-lost` | Asks you up to 3 quick questions, then picks and runs a skill. |
| `/we-brand:list-skills [category or keyword]` | Lists skills by category, or searches them. |
| `/we-brand:<skill-name>` | Runs one skill directly. |

You can type `/help-me`, `/im-lost` or `/list-skills` and pick the match from the autocomplete.

The full list is in [CATALOG.md](CATALOG.md).

## Install (Claude Code: desktop app Code tab or CLI)

You need `git` and Claude Code. You don't need a GitHub account.

Run this once in a terminal:

```bash
claude plugin marketplace add radhofan/we-brand-skills && claude plugin install we-brand@we-brand-skills
```

Restart Claude Code. The skills are now on in every project.

Inside Claude Code you can do the same with two commands:

```
/plugin marketplace add radhofan/we-brand-skills
/plugin install we-brand@we-brand-skills
```

### Update

```bash
claude plugin marketplace update we-brand-skills && claude plugin update we-brand@we-brand-skills
```

### Uninstall

```bash
claude plugin uninstall we-brand@we-brand-skills
```

## claude.ai (web and desktop chat)

claude.ai installs the `we-brand-chat` plugin from this repo as a marketplace and syncs updates from GitHub, so nobody re-uploads anything. It holds the three starter skills (`/help-me`, `/im-lost`, `/list-skills`) and every library skill as its own `/<skill-name>` command. Descriptions are trimmed to claude.ai's 200-character limit. claude.ai allows 5,000 skills per plugin, so the 2,198 developer-only skills listed in [web-exclude.txt](web-exclude.txt) are left out (about 2,500 remain). Claude Code still gets every skill.

**Install (once per person):**
1. In claude.ai, go to **Settings → Capabilities** and turn on **Code execution and file creation**.
2. Go to **Customize → Plugins → Add → Add marketplace** and enter `radhofan/we-brand-skills`.
3. Turn on **Sync automatically** for that marketplace.
4. Add the **we-brand-chat** plugin (not `we-brand`, which is the Claude Code version).
5. In chat, type `/help-me <task>`, `/im-lost`, `/list-skills`, or any `/<skill-name>` from [CATALOG.md](CATALOG.md).

**Update (maintainers):** run `python3 scripts/build_zips.py`, then commit and push. It rewrites `chat/we-brand-chat/` with a new version. claude.ai picks it up on its next sync, or right away with **Check for updates**.

The same build also writes `dist/claude-ai/we-brand.zip` for **Upload a plugin**, if a marketplace can't be used. An uploaded zip does not update itself.

## Add a skill (anyone on the team, no repo access)

1. In Claude chat or Claude Code, type `/add-skill` and describe the skill. Claude writes it and gives a pre-filled link.
2. Open the link and submit. With the Google form ([apps-script/](apps-script/), set up once by the repo owner) that's a work Google sign-in and **Add skill**, with no GitHub account. Without it, the link goes to a GitHub issue form: sign in to GitHub (a free account works) and press **Submit new issue**.
3. A GitHub Action adds the skill under the name the author chose, rebuilds both plugins, pushes, and closes the issue, usually within 5 minutes. Everyone gets it on their next sync or plugin update.

The GitHub form only accepts usernames listed in [.github/skill-authors.txt](.github/skill-authors.txt). The repo is public and every skill reaches everyone's Claude, so issues from anyone else are closed without changes. Submitting the same name again replaces that skill. Team skills live in [team-skills/](team-skills/).

claude.ai allows 5,000 skills per plugin, and the chat plugin is close to that limit. When it's full, the Action fails and comments on the issue; make room by adding names to [web-exclude.txt](web-exclude.txt).

## claude.ai/code (cloud sessions)

Cloud sessions run on a GitHub repo. To use these skills there, add this to that repo's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "we-brand-skills": {
      "source": { "source": "github", "repo": "radhofan/we-brand-skills" }
    }
  },
  "enabledPlugins": {
    "we-brand@we-brand-skills": true
  }
}
```

## How it works

- Every skill lives in `plugins/we-brand/skills/<source>-<name>/`. The `<source>` prefix keeps same-named skills from different sources apart, so overlapping skills are all kept.
- Categories are fixed in [categories.json](categories.json): 17 categories, each with a label and a "Typical uses" line, plus `overrides` that pin every existing skill to one category. Keywords only sort new skills. The build writes `skills/list-skills/OVERVIEW.md`, and `/list-skills` prints it word for word, so the category answer is the same every time. To re-apply after editing the file, run `python3 scripts/vendor.py --recategorize`, then `python3 scripts/build_zips.py`.
- Vendored skills are set to `disable-model-invocation: true`. With 4,700+ skills, Claude can't keep every description in view, so the starter skills do the matching. They search `plugins/we-brand/catalog.tsv` and then load the chosen skill.
- `catalog.json`, `catalog.tsv` and `CATALOG.md` are generated. Don't edit them by hand.

## Maintainers: refresh from sources

Skills listed in [remove.txt](remove.txt) (off-topic skills and duplicate copies) are left out of both plugins on every refresh.

Sources are listed in [sources.json](sources.json). To pull the latest version of every source and rebuild:

```bash
python3 scripts/vendor.py --cache .cache
```

Add a source by adding an entry to `sources.json`:
- `id`: the short prefix for its skills.
- `repo`: `owner/name` on GitHub.
- `roots` (optional): folders to scan.
- `"mode": "md"`: for repos whose skills are plain `.md` files instead of `SKILL.md` folders.

Then run the script again.

## Sources

| Prefix | Repo |
|---|---|
| `kwp` | [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) |
| `corey` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |
| `phuryn` | [phuryn/pm-skills](https://github.com/phuryn/pm-skills) |
| `boring` | [boringmarketer/boring-marketing-skills](https://github.com/boringmarketer/boring-marketing-skills) |
| `wshobson` | [wshobson/agents](https://github.com/wshobson/agents) |
| `alirez` | [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) |
| `sickn33` | [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) |
| `mohit` | [mohitagw15856/pm-claude-skills](https://github.com/mohitagw15856/pm-claude-skills) |
| `rebecca` | [thatrebeccarae/claude-marketing](https://github.com/thatrebeccarae/claude-marketing) |
| `bmad` | [itsdik/bmad-skill](https://github.com/itsdik/bmad-skill) |
| `lyndon` | [lyndonkl/claude](https://github.com/lyndonkl/claude) |
| `w95` | [w95/awesome-claude-corporate-skills](https://github.com/w95/awesome-claude-corporate-skills) |
| `startup` | [bwerneckm/startup-skills](https://github.com/bwerneckm/startup-skills) |
| `aapersh` | [aapersh/strategy-skills-for-claude](https://github.com/aapersh/strategy-skills-for-claude) |
| `stratarts` | [maigentic/stratarts](https://github.com/maigentic/stratarts) |
| `affaan` | [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) (market-research) |
| `ajgeddes` | [aj-geddes/claude-code-bmad-skills](https://github.com/aj-geddes/claude-code-bmad-skills) |
| `omni` | [diegosouzapw/awesome-omni-skills](https://github.com/diegosouzapw/awesome-omni-skills) (business-analyst) |
