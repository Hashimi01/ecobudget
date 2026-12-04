#!/usr/bin/env node
// EcoBudget: a measurable resource budget for a web project, checked against the real running code.
//   node ecobudget.mjs init  [budget.json]                 write a starter budget (edit it, then commit it)
//   node ecobudget.mjs check [budget.json] [--out r.json] [--baseline before.json] [--md report.md]
// check starts the project's server with the probe, measures every request and page of the budget,
// prints a table, writes the results, and exits 1 if anything is over budget (so CI fails).
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { existsSync, readFileSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const [cmd = 'check', ...rest] = process.argv.slice(2);
const flag = (n) => { const i = rest.indexOf(n); return i >= 0 ? rest[i + 1] : undefined; };
const budgetPath = resolve(rest.find((a, i) => !a.startsWith('--') && !rest[i - 1]?.startsWith('--')) ?? 'budget.json');

const STARTER = {
  project: 'Mon projet',
  start: { cwd: '.', command: ['node', 'server.js'], env: {}, port: 3299, ready: '/' },
  pages: ['/'],
  requests: [{ method: 'GET', path: '/' }],
  budget: {
    page: { transferKB: 500, requests: 30, jsKB: 150, sqlPerVisit: 20 },
    request: { sqlQueries: 5, serverMs: 20, payloadKB: 60, outgoingCalls: 0 },
    co2PerVisitG: 0.2,
  },
  co2: { model: 'Sustainable Web Design v3 (estimation)', kWhPerGB: 0.81, gridGPerKWh: 442 },
};

if (cmd === 'init') {
  if (existsSync(budgetPath)) { console.error(`${budgetPath} existe déjà : rien n'est écrasé.`); process.exit(2); }
  writeFileSync(budgetPath, JSON.stringify(STARTER, null, 2) + '\n');
  console.log(`Budget de départ écrit : ${budgetPath}. Renseignez start, pages et requests, puis ajustez les seuils.`);
  process.exit(0);
}
if (cmd !== 'check') { console.error('Usage: ecobudget.mjs init|check [budget.json] [--out r.json] [--baseline before.json] [--md report.md]'); process.exit(2); }

const cfg = JSON.parse(readFileSync(budgetPath, 'utf8'));
const root = resolve(dirname(budgetPath), cfg.start.cwd ?? '.');
const B = cfg.budget, port = cfg.start.port ?? 3299, base = `http://127.0.0.1:${port}`;
const tmp = mkdtempSync(join(tmpdir(), 'ecobudget-'));
const LOG = join(tmp, 'probe.jsonl');
const median = (a) => { const s = [...a].sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : 0; };
const readLog = () => existsSync(LOG) ? readFileSync(LOG, 'utf8').trim().split('\n').filter(Boolean).map((l) => JSON.parse(l)) : [];
const clearLog = () => writeFileSync(LOG, '');

// 1. start the server with the probe (its own PID, stopped at the end)
const [bin, ...args] = cfg.start.command;
const server = spawn(bin === 'node' ? process.execPath : bin, args, {
  cwd: root,
  env: { ...process.env, ...cfg.start.env, PORT: String(port), HOST: '127.0.0.1', ECOBUDGET_PROBE_LOG: LOG,
    NODE_OPTIONS: `${process.env.NODE_OPTIONS ?? ''} --import=${pathToFileURL(join(HERE, 'probe.mjs')).href}`.trim() },
  stdio: ['ignore', 'ignore', 'pipe'],
});
let errTail = '';
server.stderr.on('data', (d) => { errTail = (errTail + d).slice(-2000); });
const stop = () => { try { server.kill(); } catch {} };
process.on('exit', () => { stop(); rmSync(tmp, { recursive: true, force: true }); });

let up = false;
for (let i = 0; i < 120 && !up; i++) {
  try { up = (await fetch(base + (cfg.start.ready ?? '/'))).ok; } catch { await new Promise((r) => setTimeout(r, 500)); }
}
if (!up) { console.error('Le serveur ne démarre pas.\n' + errTail); process.exit(2); }

// 2. requests: one warm-up, then 5 runs; the median is kept
const results = { project: cfg.project, measuredAt: new Date().toISOString(), requests: [], pages: [] };
for (const r of cfg.requests ?? []) {
  const sizes = [];
  const once = async () => { const res = await fetch(base + r.path, { method: r.method ?? 'GET', headers: r.body ? { 'content-type': 'application/json' } : {}, body: r.body ? JSON.stringify(r.body) : undefined }); sizes.push((await res.arrayBuffer()).byteLength); };
  await once();
  clearLog(); sizes.length = 0;
  for (let i = 0; i < 5; i++) await once();
  await new Promise((res) => setTimeout(res, 50));
  const runs = readLog().filter((l) => l.url === r.path);
  results.requests.push({
    name: `${r.method ?? 'GET'} ${r.path}`,
    sqlQueries: median(runs.map((l) => l.sql)), outgoingCalls: median(runs.map((l) => l.fetch)),
    serverMs: median(runs.map((l) => l.ms)), payloadKB: +(median(sizes) / 1024).toFixed(1),
    repeated: runs.at(-1)?.repeated ?? [],
  });
}

// 3. pages: a real browser (Playwright from the project, if it has it), 390 px, empty cache
let chromium = null;
try { chromium = createRequire(join(root, 'package.json'))('playwright').chromium; } catch {}
if (chromium && (cfg.pages ?? []).length) {
  const browser = await chromium.launch();
  try {
    for (const path of cfg.pages) {
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
      const page = await ctx.newPage();
      const cdp = await ctx.newCDPSession(page);
      await cdp.send('Network.enable');
      const type = new Map(), url = new Map(), each = []; let bytes = 0, js = 0, n = 0;
      cdp.on('Network.responseReceived', (e) => { type.set(e.requestId, e.type); url.set(e.requestId, e.response.url); });
      cdp.on('Network.loadingFinished', (e) => { n++; bytes += e.encodedDataLength; each.push([url.get(e.requestId), e.encodedDataLength]); if (type.get(e.requestId) === 'Script') js += e.encodedDataLength; });
      clearLog();
      await page.goto(base + path, { waitUntil: 'networkidle' });
      await page.waitForTimeout(800);
      const sql = readLog().reduce((s, l) => s + l.sql, 0);
      await ctx.close();
      const gb = bytes / 1024 ** 3;
      results.pages.push({ name: path, transferKB: Math.round(bytes / 1024), requests: n, jsKB: Math.round(js / 1024), sqlPerVisit: sql,
        co2G: +(gb * cfg.co2.kWhPerGB * cfg.co2.gridGPerKWh).toFixed(3),
        heaviest: each.filter(([u]) => u).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([u, b]) => `${new URL(u).pathname} ${Math.round(b / 1024)} Ko`) });
    }
  } finally { await browser.close(); }
} else if ((cfg.pages ?? []).length) {
  results.pagesSkipped = 'Playwright introuvable dans le projet : pages non mesurées.';
}
stop();

// 4. compare with the budget (and with a previous run, if given)
const over = [];
const lim = { ...B.request }, plim = { ...B.page };
for (const r of results.requests) for (const k of Object.keys(lim)) if (r[k] > lim[k]) over.push(`${r.name} : ${k} = ${r[k]} > ${lim[k]}`);
for (const p of results.pages) {
  for (const k of Object.keys(plim)) if (p[k] > plim[k]) over.push(`page ${p.name} : ${k} = ${p[k]} > ${plim[k]}`);
  if (B.co2PerVisitG != null && p.co2G > B.co2PerVisitG) over.push(`page ${p.name} : co2G = ${p.co2G} > ${B.co2PerVisitG} (estimation)`);
}
results.over = over;
const before = flag('--baseline') ? JSON.parse(readFileSync(flag('--baseline'), 'utf8')) : null;
const was = (list, name, k) => before?.[list]?.find((x) => x.name === name)?.[k];
const cell = (v, b, list, name, k) => { const p = was(list, name, k); const s = p != null && p !== v ? `${p} → **${v}**` : `${v}`; return b != null && v > b ? `${s} ✗` : s; };

const md = [];
md.push(`## EcoBudget · ${cfg.project}`, '', `Mesuré le ${results.measuredAt}. ${over.length ? `**${over.length} dépassement(s)**` : '**Budget respecté**'}.`, '');
if (results.requests.length) {
  md.push('| Requête | SQL | Appels sortants | ms serveur | Ko |', '|---|---|---|---|---|');
  for (const r of results.requests) md.push(`| \`${r.name}\` | ${cell(r.sqlQueries, lim.sqlQueries, 'requests', r.name, 'sqlQueries')} | ${cell(r.outgoingCalls, lim.outgoingCalls, 'requests', r.name, 'outgoingCalls')} | ${cell(r.serverMs, lim.serverMs, 'requests', r.name, 'serverMs')} | ${cell(r.payloadKB, lim.payloadKB, 'requests', r.name, 'payloadKB')} |`);
  md.push('', `Budget par requête : ≤ ${lim.sqlQueries} SQL, ≤ ${lim.outgoingCalls} appel sortant, ≤ ${lim.serverMs} ms serveur, ≤ ${lim.payloadKB} Ko.`, '');
}
if (results.pages.length) {
  md.push('| Page (390 px, cache vide) | Ko transférés | Requêtes | JS Ko | SQL / visite | gCO2e (estimation) |', '|---|---|---|---|---|---|');
  for (const p of results.pages) md.push(`| \`${p.name}\` | ${cell(p.transferKB, plim.transferKB, 'pages', p.name, 'transferKB')} | ${cell(p.requests, plim.requests, 'pages', p.name, 'requests')} | ${cell(p.jsKB, plim.jsKB, 'pages', p.name, 'jsKB')} | ${cell(p.sqlPerVisit, plim.sqlPerVisit, 'pages', p.name, 'sqlPerVisit')} | ${cell(p.co2G, B.co2PerVisitG, 'pages', p.name, 'co2G')} |`);
  md.push('', `Budget par page : ≤ ${plim.transferKB} Ko, ≤ ${plim.requests} requêtes, ≤ ${plim.jsKB} Ko de JS, ≤ ${plim.sqlPerVisit} SQL, ≤ ${B.co2PerVisitG} gCO2e. CO2 : ${cfg.co2.model}, ${cfg.co2.kWhPerGB} kWh/Go, ${cfg.co2.gridGPerKWh} gCO2e/kWh.`, '');
}
const heavy = results.pages.filter((p) => over.some((o) => o.startsWith(`page ${p.name} :`)));
if (heavy.length) { md.push('**Ressources les plus lourdes des pages hors budget :**', ''); for (const p of heavy) md.push('- `' + p.name + '` : ' + p.heaviest.join(' · ')); md.push(''); }
if (results.pagesSkipped) md.push(`> ${results.pagesSkipped}`, '');
const rep = results.requests.filter((r) => r.repeated.length);
if (rep.length) {
  md.push('**Instructions répétées dans une même requête** (signature d’une boucle : N+1, appel réseau en boucle) :', '');
  for (const r of rep) for (const x of r.repeated) md.push(`- \`${r.name}\` : ${x.n} × \`${x.t}\``);
  md.push('');
}
if (over.length) md.push('**Dépassements :**', '', ...over.map((o) => `- ${o}`), '');
const text = md.join('\n');
console.log(text);
if (flag('--out')) writeFileSync(flag('--out'), JSON.stringify(results, null, 2) + '\n');
if (flag('--md')) writeFileSync(flag('--md'), text + '\n');
process.exitCode = over.length ? 1 : 0;
