// 1) the two real captures (tool output rendered as a terminal), 2) HTML → PDF. Run under the heavy lock.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const require = createRequire(join(HERE, '../../../musee-vivant/app/node_modules/x.js'));
const { chromium } = require('playwright');
const esc = (s) => s.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 640, height: 300 }, deviceScaleFactor: 2 });
const term = (title, text) => `<!doctype html><meta charset="utf-8"><body style="margin:0;background:#0b1020">
  <div style="font:600 12px 'Segoe UI',sans-serif;color:#8fa0b6;padding:10px 16px;border-bottom:1px solid #1d2740">${esc(title)}</div>
  <pre style="margin:0;padding:14px 16px;font:12px/1.45 Consolas,ui-monospace,monospace;color:#e6edf3;white-space:pre-wrap">${esc(text)}</pre></body>`;
const step = process.argv[2] ?? 'all'; // shots | pdf | all
if (step !== 'pdf') for (const [name, title, files] of [
  ['fixture-check', '$ node ecobudget.mjs check budget.json   (cas de test N+1, avant puis après)', ['fixture-before.txt', 'fixture-after.txt']],
  ['musee-check', '$ node ecobudget.mjs check budget.json --baseline before.json   (Le Musée Vivant)', ['musee-check.md']],
]) {
  let text = files.map((f) => readFileSync(join(HERE, 'shots', f), 'utf8')).join('\n');
  const keep = name === 'musee-check' ? /^(\| `\/|\| Page|Mesuré)/ : /^(\| `GET|- `GET \/api\/works` :|Mesuré)/;
  text = text.split('\n').filter((l) => keep.test(l))
    .map((l) => l.replace(/\*\*/g, '').replace(/`/g, '').replace(/^\| /, '').replace(/ \|$/, '').replace(/ \| /g, '  ·  ')).join('\n');
  await page.setContent(term(title, text));
  await page.screenshot({ path: join(HERE, 'shots', `${name}.png`), fullPage: true });
}
if (step !== 'shots') {
await page.goto(pathToFileURL(join(HERE, 'html', 'ecobudget.html')).href, { waitUntil: 'networkidle' });
await page.evaluate(() => document.fonts.ready);
await page.pdf({
  path: join(HERE, '..', 'ecobudget-greenskill.pdf'),
  format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>', preferCSSPageSize: true,
  footerTemplate: '<div style="width:100%;font:7px Inter,Segoe UI,sans-serif;color:#6b6457;padding:0 15mm;display:flex;justify-content:space-between"><span>Équipe GRANDLINE · Nuit de l’Info 2026 · GreenSkill : EcoBudget</span><span>Page <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
});
}
await browser.close();
console.log('pdf ok');
