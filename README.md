# EcoBudget · `/greenskill-analyser`

A Claude skill for the GreenSkill challenge (Salvia Développement), by team GRANDLINE (Nuit de l'Info 2026).

**The idea:** sobriety you can measure, and that lasts. EcoBudget works in five steps:
1. It sets a **budget** for the project: KB per page, requests, JS, SQL queries per request, server ms, outgoing calls, and gCO2e per visit (an estimation).
2. It **measures the real running code** against that budget.
3. It finds the code structure behind each overrun: N+1 query, web service called in a loop, string building in a loop, oversized image or font.
4. It fixes the overrun and **measures again**.
5. A GitHub Action then fails any push or pull request that goes over the budget again.

## Installer en 30 s

```bash
git clone https://github.com/Hashimi01/ecobudget
claude plugin install ./ecobudget      # or copy skills/greenskill-analyser into ~/.claude/skills/
```

Then, in Claude Code, at the root of your project:

```
/greenskill-analyser
```

or simply: « réduis la consommation de l'API des œuvres ».

The scripts need Node 22+. Pages are measured in Chromium if your project has Playwright. Without it, the HTTP requests are still measured.

## Use the scripts directly

```bash
node skills/greenskill-analyser/scripts/ecobudget.mjs init budget.json        # starter budget
node skills/greenskill-analyser/scripts/ecobudget.mjs check budget.json --out before.json
# … fixes …
node skills/greenskill-analyser/scripts/ecobudget.mjs check budget.json --baseline before.json --md ECOBUDGET.md
```

`check` exits with code 1 when a budget is exceeded. The table shows `avant → après` for every number that changed.

## The budget in CI

Copy [skills/greenskill-analyser/assets/ecobudget.yml](skills/greenskill-analyser/assets/ecobudget.yml) to `.github/workflows/`. Every push and pull request is then measured:
- the table goes in the job summary;
- on a pull request, it is also posted as a comment;
- the job fails when a budget is exceeded.

## What is measured, and how

| Measure | How |
|---|---|
| SQL queries per request, with the repeated statements | `probe.mjs`, preloaded in the server with `NODE_OPTIONS=--import`: it wraps `node:sqlite` statements and attributes them to the HTTP request with `AsyncLocalStorage` |
| Outgoing calls per request | the same probe wraps `fetch` |
| Server ms | the probe times each request; median of 5 runs after one warm-up |
| Payload KB | bytes received by the client |
| KB, requests and JS per page | Chromium (Playwright), 390 px, empty cache, DevTools protocol `encodedDataLength` |
| gCO2e per visit | **estimation**: Sustainable Web Design v3, 0.81 kWh/GB × 442 gCO2e/kWh |

The probe is for measurement only and never ships. The server always runs on a throwaway database.

## Applied to our national project: Le Musée Vivant

See [REPORT.md](REPORT.md): the budget, the before/after measurements and every fix (repo https://github.com/Hashimi01/musee-vivant).

## Checks

- `claude plugin validate .` → ✔ Validation passed
- skill-creator `quick_validate` → Skill is valid!
- Tests in the official layout: `skills/greenskill-analyser/evals/` (2 cases, readable by `claude plugin eval`).

Licence MIT.
