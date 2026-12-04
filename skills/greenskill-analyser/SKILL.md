---
name: greenskill-analyser
description: EcoBudget. Sets a measurable resource budget for a web project (KB per page, requests, JS, SQL queries per request, server ms, outgoing calls, estimated gCO2e per visit), measures the real running code against it, finds the code structures behind every overrun (N+1 queries, web-service calls in a loop, string building in a loop, oversized images and fonts, polling, missing cache or index), fixes them one by one, re-measures and writes a before/after report, then keeps the budget in CI. Use it whenever the user says « réduis la consommation de … », « /greenskill-analyser », asks to make code or a site lighter, greener, more frugal or eco-designed, to cut its CPU, memory, I/O, network or carbon cost, or to set a performance or carbon budget, even if they do not name the skill.
---

# EcoBudget · greenskill-analyser

A finding is only worth fixing if it costs something measurable. So this skill works **budget first**: decide what the project may spend, measure what it really spends on the running code, fix only what is over budget, prove the gain with a second measurement, and keep the budget in CI so the sobriety stays.

The scripts are in `scripts/` next to this file. They need Node 22+. Pages are measured in a real browser when the project has Playwright installed. Without it, only requests are measured.

## 1. Set the budget

Look for `budget.json` at the root of the project. If there is none, run `node <skill>/scripts/ecobudget.mjs init budget.json` and fill it in with the user:

- `start`: how to start the server **on a throwaway database**. Never point it at real data, because the measurement sends requests. Give `cwd`, `command`, `env`, a free `port` and a `ready` URL that answers 200.
- `pages`: the pages a visitor actually opens.
- `requests`: the read endpoints those pages call. Leave out endpoints that write: they would be called 6 times.
- `budget`: the limits. Starting points that hold for most sites:

| Limit | Per page | Per request |
|---|---|---|
| Transfer | ≤ 300 to 500 KB on mobile | payload ≤ 40 to 60 KB |
| Requests, JS | ≤ 25 requests, ≤ 100 to 150 KB of JS | |
| Database | ≤ 15 SQL queries per visit | ≤ 5 SQL queries |
| Server | | ≤ 20 ms |
| Network | | 0 outgoing calls when nothing external is needed |
| Carbon | ≤ 0.1 to 0.2 gCO2e per visit | |

Explain each number in one sentence, because a budget nobody understands is not kept.

The CO2 figure is an **estimation**, from the Sustainable Web Design model v3: transfer × 0.81 kWh/GB × 442 gCO2e/kWh. Always label it that way.

## 2. Measure

```bash
node <skill>/scripts/ecobudget.mjs check budget.json --out ecobudget-before.json
```

What happens:
1. The project's server starts with `scripts/probe.mjs` preloaded. The probe is for measurement only and is never shipped.
2. For each HTTP request it counts the SQL statements executed (node:sqlite), the outgoing `fetch` calls and the server time.
3. Each request runs once to warm up, then 5 times, and the median is kept.
4. Each page loads in Chromium at 390 px with an empty cache.
5. The script prints a table with ✗ on overruns and exits with code 1 when anything is over budget.

Read three parts of the output:
- **Dépassements**: what to fix.
- **Instructions répétées dans une même requête**: the same SQL statement or the same URL run N times while serving one request. That is the runtime signature of a loop: an N+1 query, or a web service called in a loop. It points straight at the code.
- **Ressources les plus lourdes**: the files that make a page heavy.

## 3. Find the structure behind each overrun

Go from the symptom to the code. Open the handler, or the component that loads the heavy resource. Then read `references/patterns.md`: it lists the resource-hungry structures, how to recognise each one in code, and its usual fix, for JS/TS, Python, C# and SQL.

Order of work: **server and database first** (they cost on every visit, for every visitor), then payloads, then images and fonts, then front-end JS.

## 4. Fix, one overrun at a time

Make the smallest change that removes the overrun and keeps the behaviour identical:
- an N+1 becomes one `IN (…)` or `JOIN`;
- a call in a loop becomes a single batch call or a cache;
- a 800 px photo in a 44 px slot gets a thumbnail.

Run the project's tests after each fix. If code belongs to someone else, write the fix as a proposal instead of editing it.

## 5. Re-measure and report

```bash
node <skill>/scripts/ecobudget.mjs check budget.json --baseline ecobudget-before.json --out ecobudget-after.json --md ECOBUDGET.md
```

Every changed number shows `avant → **après**`. Write the report from this output. Keep it short:
1. the budget;
2. a before/after table;
3. one line per fix: what, where (file:line), and the measured gain;
4. what is still over budget and why.

Do not round a gain up and do not claim a figure you did not measure. Give the measurement conditions (390 px, empty cache, local server, throwaway database).

## 6. Keep it: the budget in CI

Add the GitHub Action, so every push and pull request runs `check` and fails when a budget is exceeded. On a pull request, the table is posted as a comment. Copy `assets/ecobudget.yml` into `.github/workflows/`. Lowering a limit is a team decision; raising one should need a reason in the pull request.
