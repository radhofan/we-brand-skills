/**
 * "Add a skill" form for the we-brand library, for coworkers without a GitHub account.
 * Setup steps are in apps-script/README.md.
 *
 * The page is a Google Apps Script web app. On submit it sends the skill to GitHub
 * (repository_dispatch "add-skill"), using a token kept in this script's properties.
 * The add-skill GitHub Action then adds it and rebuilds both plugins.
 *
 * Script properties:
 *   GITHUB_TOKEN    required. Fine-grained token for radhofan/we-brand-skills with
 *                   Contents: Read and write.
 *   ALLOWED_DOMAIN  optional. Only emails ending in @<domain> may submit, e.g. "example.com".
 *   ALLOWED_EMAILS  optional. Comma-separated emails that may submit.
 * With neither set, anyone who can open the web app may submit.
 */
const REPO = 'radhofan/we-brand-skills';
const CATEGORIES = ['marketing', 'strategy', 'research', 'product', 'business-analysis', 'sales', 'finance',
  'people-ops', 'legal-compliance', 'design', 'data', 'writing-docs', 'engineering', 'other'];

function doGet(e) {
  const t = HtmlService.createTemplateFromFile('Form');
  t.p = (e && e.parameter) || {};
  t.categories = CATEGORIES;
  return t.evaluate()
    .setTitle('Add a we-brand skill')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

function slug_(s) {
  return String(s || '').toLowerCase().replace(/^team-/, '').replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '').replace(/claude/g, 'cld').replace(/anthropic/g, 'anthr').slice(0, 58).replace(/-+$/, '');
}

function checkAllowed_(email) {
  const props = PropertiesService.getScriptProperties();
  const domain = (props.getProperty('ALLOWED_DOMAIN') || '').trim().toLowerCase();
  const emails = (props.getProperty('ALLOWED_EMAILS') || '').toLowerCase().split(',').map(function (s) { return s.trim(); }).filter(String);
  if (!domain && !emails.length) return;
  const me = String(email || '').toLowerCase();
  if (!me) throw new Error('Sign in with your work Google account to add a skill.');
  if (emails.indexOf(me) >= 0) return;
  if (domain && me.slice(-(domain.length + 1)) === '@' + domain) return;
  throw new Error(me + ' is not allowed to add skills. Ask the library owner to add you.');
}

function submitSkill(form) {
  checkAllowed_(Session.getActiveUser().getEmail());
  const name = slug_(form.name);
  const description = String(form.description || '').replace(/[<>]/g, '').replace(/\s+/g, ' ').trim();
  const instructions = String(form.instructions || '').trim();
  const category = CATEGORIES.indexOf(form.category) >= 0 ? form.category : 'other';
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
    name: 'team-' + name,
    status: 'https://github.com/' + REPO + '/actions/workflows/add-skill.yml',
  };
}
