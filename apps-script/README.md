# "Add a skill" Google form

A Google Apps Script web app that lets coworkers add skills with their work Google account, with no GitHub account. `/add-skill` gives them a pre-filled link to it. On submit, it sends the skill to GitHub with your token. The `add-skill` GitHub Action then adds it as `/<name>` and rebuilds both plugins.

## One-time setup (repo owner)

1. **Create a GitHub token.** Go to GitHub → Settings → Developer settings → Fine-grained tokens → **Generate new token**.
   - Repository access: **Only select repositories** → `radhofan/we-brand-skills`.
   - Permissions: **Contents: Read and write**.
   - Copy the token.
2. **Create the script.** Go to [script.google.com](https://script.google.com) → **New project**.
   - Replace `Code.gs` with [Code.gs](Code.gs).
   - Click **+** → **HTML**, name it `Form`, and replace its contents with [Form.html](Form.html).
3. **Set the token.** Open **Project Settings** → **Script properties** and add `GITHUB_TOKEN` with the token from step 1.
4. **Deploy.** Click **Deploy → New deployment**, pick **Web app**, and set:
   - Execute as: **Me**.
   - Who has access: whoever should be able to add skills, for example **Anyone within <your organization>**.
   Approve the permission prompt, then copy the **Web app URL** (ends in `/exec`).
5. **Connect the form page.** The form coworkers open is `docs/add-skill/index.html`, served by GitHub Pages at `https://radhofan.github.io/we-brand-skills/add-skill/`. It posts to the web app URL (set as `ENDPOINT` in that file), without Google cookies, so browsers signed in to several Google accounts don't hit Apps Script's "unable to open the file" error. `/add-skill` links to that page.

   Old step, for the web app's own page: Put the URL in `plugins/we-brand/skills/add-skill/SKILL.md` on the line `**Google form URL:**`, then run `python3 scripts/build_zips.py`, commit and push.

The token never leaves the script's properties. Coworkers only see the form.

Anyone who can open the web app URL can add skills to everyone's library.

## After editing Code.gs or Form.html

**Deploy → Manage deployments** → edit the deployment → Version: **New version** → **Deploy**. The URL stays the same.
