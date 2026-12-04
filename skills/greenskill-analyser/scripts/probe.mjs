// EcoBudget probe. Loaded INTO the measured Node server with NODE_OPTIONS="--import=<this file>" (measurement only,
// never in production). For each HTTP request it records: SQL statements executed (node:sqlite), outgoing fetch()
// calls, CPU time and wall time. One JSON line per finished request goes to ECOBUDGET_PROBE_LOG.
import http from 'node:http';
import { AsyncLocalStorage } from 'node:async_hooks';
import { appendFileSync } from 'node:fs';
import { performance } from 'node:perf_hooks';

const LOG = process.env.ECOBUDGET_PROBE_LOG;
const als = new AsyncLocalStorage();

function note(kind, text) {
  const st = als.getStore();
  if (!st) return;
  st[kind]++;
  if (text) st.top.set(text, (st.top.get(text) ?? 0) + 1);
}

// SQL: node:sqlite (built in). Each execution of a prepared statement counts once.
try {
  const sqlite = await import('node:sqlite');
  const S = sqlite.StatementSync?.prototype;
  if (S) for (const m of ['all', 'get', 'run', 'iterate']) {
    const orig = S[m];
    if (typeof orig !== 'function') continue;
    S[m] = function (...args) { note('sql', 'SQL ' + String(this.sourceSQL ?? '?').replace(/\s+/g, ' ').trim().slice(0, 160)); return orig.apply(this, args); };
  }
  const D = sqlite.DatabaseSync?.prototype;
  if (D?.exec) { const orig = D.exec; D.exec = function (sql) { note('sql', 'SQL ' + String(sql).replace(/\s+/g, ' ').trim().slice(0, 160)); return orig.call(this, sql); }; }
} catch { /* no node:sqlite: SQL is not counted */ }

// Outgoing network calls made while serving a request (the «web service called in a loop» pattern).
if (typeof globalThis.fetch === 'function') {
  const orig = globalThis.fetch;
  globalThis.fetch = function (input, init) {
    let u = typeof input === 'string' ? input : input?.url ?? String(input);
    try { const x = new URL(u); u = x.origin + x.pathname; } catch {}
    note('fetch', 'FETCH ' + u);
    return orig.call(this, input, init);
  };
}

const emit = http.Server.prototype.emit;
http.Server.prototype.emit = function (ev, req, res) {
  if (ev !== 'request' || !LOG) return emit.apply(this, arguments);
  const st = { sql: 0, fetch: 0, top: new Map(), cpu0: process.cpuUsage(), t0: performance.now() };
  let bytes = 0;
  const w = res.write, e = res.end;
  res.write = function (chunk, ...rest) { if (chunk) bytes += Buffer.byteLength(chunk); return w.call(this, chunk, ...rest); };
  res.end = function (chunk, ...rest) { if (chunk && typeof chunk !== 'function') bytes += Buffer.byteLength(chunk); return e.call(this, chunk, ...rest); };
  res.once('finish', () => {
    const cpu = process.cpuUsage(st.cpu0);
    const top = [...st.top].filter(([, n]) => n > 1).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([t, n]) => ({ n, t }));
    appendFileSync(LOG, JSON.stringify({
      method: req.method, url: req.url, status: res.statusCode, sql: st.sql, fetch: st.fetch,
      cpuMs: +((cpu.user + cpu.system) / 1000).toFixed(2), ms: +(performance.now() - st.t0).toFixed(2), bytes, repeated: top,
    }) + '\n');
  });
  return als.run(st, () => emit.apply(this, arguments));
};
