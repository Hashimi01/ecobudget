# EcoBudget on our national project: Le Musée Vivant

Code: https://github.com/Hashimi01/musee-vivant. Before: commit `df81dcc`. After: commits `a9bd210` and `f43b311`.

Measurement conditions:
- `ecobudget.mjs check budget.json`, with the server on an in-memory database;
- requests: one warm-up, then the median of 5 runs;
- pages: Chromium at 390 px, device pixel ratio 1, empty cache, local server.

Raw results are in [proofs/musee-vivant/](proofs/musee-vivant/): `before-df81dcc.json`, `after-final.json` and `check-final.md`.

## 1. The budget (set before measuring, unchanged since)

| Per page | Per request |
|---|---|
| ≤ 300 KB transferred, ≤ 25 requests, ≤ 100 KB of JS, ≤ 15 SQL per visit, ≤ 0.1 gCO2e (estimation) | ≤ 5 SQL queries, ≤ 20 ms server, ≤ 40 KB, 0 outgoing calls |

The CO2 figure is an **estimation** from the Sustainable Web Design model v3: transfer × 0.81 kWh/GB × 442 gCO2e/kWh.

## 2. Before → after: the budget is met on every page

| Page | KB transferred | gCO2e (estimation) |
|---|---|---|
| `/expositions` | 668 → **224** (−66 %) | 0.228 → **0.077** |
| `/souvenirs` | 676 → **253** (−63 %) | 0.231 → **0.086** |
| `/salles/espace` | 480 → **283** (−41 %) | 0.164 → **0.096** |
| `/fresque` | 389 → **259** (−33 %) | 0.133 → **0.088** |
| `/` | 217 → **198** (−9 %) | 0.074 → **0.068** |
| `/oeuvre/1` | 202 → **186** (−8 %) | 0.069 → **0.064** |
| `/machines` | 202 → **187** (−7 %) | 0.069 → **0.064** |
| **Total, 7 pages** | **2 834 → 1 590 KB (−44 %)** | **0.968 → 0.543** |

Budget overruns: **8 → 0** (`check` exits 0). Requests per page fell from 17 to 14 on `/salles` and to 13 on `/souvenirs`. JS (29–33 KB) and SQL per visit (1–6) were already within budget.

The 10 API requests were already within budget before the changes: 0 to 2 SQL queries each, 0 outgoing calls, 4 to 13 ms, at most 28.6 KB. The «instructions répétées» list was empty, so there is no N+1 in this code. The last one had been removed earlier (`20c4434`: `byTitles`, 10 → 2 SQL per request). **Nothing to fix there, and nothing was changed there.**

## 3. The fixes (each one comes from a measured overrun)

| Overrun found by the measurement | Structure in the code | Fix | Measured gain |
|---|---|---|---|
| `/expositions`: the heaviest items were the full photos w22 and w2 (78 KB each) | `app/public/assets/app.js`, `expoCard` / `hasardsCard`: the 44 px strip loaded the 800 px photo | `art(a, 80, 100, 'thumb')` → 160 px thumbnails in `oeuvres/t/` and `futur/t/` (6 KB instead of 58 KB for w9) | page 668 → 224 KB |
| `/souvenirs`, `/salles`: illustrations of 96–135 KB in 260 px frames | `art()`: one 800 px file for every size | `srcset` 560w/800w + `sizes` (560 px copies in `s/`). Up to a 2× screen, the card stays sharp; the work's own page keeps the full picture | 676 → 382 KB; 480 → 357 KB |
| Galleries still over budget: Chromium's `loading="lazy"` fetches about 1 250 px ahead, so on a phone the whole gallery loads | native lazy loading only | `app.js`: pictures get their `srcset` when they come within one screen (IntersectionObserver plus a MutationObserver for pictures added later). Checked: 2–3 of 9 load at open, 9/9 after scrolling, no errors | `/souvenirs` 382 → 253 KB; `/salles` 357 → 297 KB |
| `/salles` still over the CO2 limit (0.101 g): its heaviest card copy w8 was 68 KB, against 30–40 KB for the others | one detailed photo | that card copy re-encoded at quality 0.7 (98 → 52 KB at 560 px) | `/salles` 297 → 283 KB, 0.096 g |
| `/fresque`: the heaviest item was the background `atrium.webp` (188 KB) | `route-home.js`: one 1600 px background for all screens | `srcset` with an 800 px copy (73 KB) for phones | 389 → 259 KB |
| Every page: the display font is the 2nd heaviest file (83 KB) | full character sets in the 5 fonts | subset to the characters the site uses (Latin, Latin Ext-A, French punctuation, arrows); both axes of the variable font are kept, so the look is unchanged | fonts 149 → 129 KB; `/` 217 → 198 KB |

The behaviour is identical: same pictures, same text, same fonts. The tests pass (19/19).

## 4. What we did not do, and why

- **Pin the display font's `opsz` axis.** It would save another 33 KB per page (70 → 37 KB), but it slightly changes how titles render, so it needs the owner's visual approval first.
- **Subset the fonts to French only, without Latin Ext-A.** We measured it: under 0.3 KB saved. Not worth losing the characters of visitors' names.
- **Writes** (`POST`) are not in the budget, because measuring them would repeat them 6 times on the database.

## 5. The budget stays

`.github/workflows/ecobudget.yml` in the musee-vivant repo runs the same check on every push and pull request:
- the table goes in the job summary;
- on a pull request, it is also posted as a comment;
- the job fails as soon as one limit is exceeded.

The README badge shows the state of `main`.
