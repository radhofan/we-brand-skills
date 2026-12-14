# WE brand skills

7,000+ Claude skills for marketing, brand, strategy, market research, business analysis, product, sales, finance, ops, design, writing and engineering. All of them come in one Claude Code plugin, with three starter skills that find the right one for you.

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

claude.ai does not install from GitHub. The whole library goes up as one plugin zip. It holds the three starter skills (`/help-me`, `/im-lost`, `/list-skills`) and every library skill as its own `/<skill-name>` command. Descriptions are trimmed to claude.ai's 200-character limit. claude.ai allows 5,000 skills per plugin, so the 2,198 developer-only skills listed in [web-exclude.txt](web-exclude.txt) are left out of this zip (about 4,900 remain). Claude Code still gets every skill.

1. Build the zip (needs Python 3):
   ```bash
   python3 scripts/build_zips.py
   ```
2. The zip lands at `dist/claude-ai/we-brand.zip`.
3. In claude.ai, go to **Settings → Capabilities** and turn on **Code execution and file creation**.
4. Go to **Plugins → Upload a plugin** and pick `we-brand.zip`.
5. In chat, type `/help-me <task>`, `/im-lost`, `/list-skills`, or any `/<skill-name>` from [CATALOG.md](CATALOG.md).

On Team and Enterprise plans, an admin can add the skill for the whole organization.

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
- Vendored skills are set to `disable-model-invocation: true`. With 7,000+ skills, Claude can't keep every description in view, so the starter skills do the matching. They search `plugins/we-brand/catalog.tsv` and then load the chosen skill.
- `catalog.json`, `catalog.tsv` and `CATALOG.md` are generated. Don't edit them by hand.

## Maintainers: refresh from sources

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
