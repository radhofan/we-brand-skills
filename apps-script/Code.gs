/**
 * "Add a skill" form for the we-brand library, for coworkers without a GitHub account.
 * Setup steps are in apps-script/README.md.
 *
 * The page is a Google Apps Script web app. On submit it sends the skill to GitHub
 * (repository_dispatch "add-skill"), using a token kept in this script's properties.
 * The add-skill GitHub Action then adds it and rebuilds both plugins.
 *
 * Script property GITHUB_TOKEN (required): fine-grained token for radhofan/we-brand-skills
 * with Contents: Read and write.
 */
const REPO = 'radhofan/we-brand-skills';
const CATEGORIES = ['marketing', 'writing-docs', 'strategy', 'system-design-structural-thinking', 'research', 'business-analysis', 'operations',
  'product', 'sales', 'key-account-management', 'finance', 'people-ops', 'legal-compliance', 'design', 'data', 'productivity', 'engineering'];

function doGet(e) {
  const t = HtmlService.createTemplateFromFile('Form');
  t.p = (e && e.parameter) || {};
  t.categories = CATEGORIES;
  return t.evaluate()
    .setTitle('Add a we-brand skill')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

// Submissions from the form page on GitHub Pages (docs/add-skill/). The page posts
// JSON without Google cookies, which avoids Apps Script's "unable to open the file"
// error for browsers signed in to several Google accounts.
function doPost(e) {
  var out;
  try {
    out = { ok: true, result: submitSkill(JSON.parse(e.postData.contents)) };
  } catch (err) {
    out = { ok: false, error: String((err && err.message) || err) };
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}

function slug_(s) {
  return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '').replace(/claude/g, 'cld').replace(/anthropic/g, 'anthr').slice(0, 58).replace(/-+$/, '');
}

function submitSkill(form) {
  const name = slug_(form.name);
  const description = String(form.description || '').replace(/[<>]/g, '').replace(/\s+/g, ' ').trim();
  const instructions = String(form.instructions || '').trim();
  const category = CATEGORIES.indexOf(form.category) >= 0 ? form.category : '';
  if (!name) throw new Error('Skill name is empty.');
  if (description.length < 10) throw new Error('"When to use it" is too short.');
  if (instructions.length < 20) throw new Error('"Instructions" is too short.');
  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('The form is not set up yet: GITHUB_TOKEN is missing.');
  const res = UrlFetchApp.fetch('https://api.github.com/repos/' + REPO + '/dispatches', {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json' },
    payload: JSON.stringify({
      event_type: 'add-skill',
      client_payload: { name: name, category: category, description: description, instructions: instructions },
    }),
    muteHttpExceptions: true,
  });
  if (res.getResponseCode() !== 204) {
    throw new Error('GitHub refused the skill (' + res.getResponseCode() + '): ' + res.getContentText().slice(0, 300));
  }
  return {
    name: name,
    status: 'https://github.com/' + REPO + '/actions/workflows/add-skill.yml',
  };
}
