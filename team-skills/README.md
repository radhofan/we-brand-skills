# Team skills

Skills the team adds with `/add-skill` (or the "Add a skill" issue form) land here as `team-<name>/SKILL.md`.
The bot copies them into the plugin and catalogs. After editing by hand, run:

```bash
python3 scripts/add_team_skill.py --sync-only && python3 scripts/build_zips.py
```
