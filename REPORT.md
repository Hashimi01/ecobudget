# EcoBudget on our national project: Le Musée Vivant

Code: https://github.com/Hashimi01/musee-vivant. Before: commit `df81dcc`. After: commit `a9bd210`.

Measurement conditions:
- `ecobudget.mjs check budget.json`, with the server on an in-memory database;
- requests: one warm-up, then the median of 5 runs;
- pages: Chromium at 390 px, device pixel ratio 1, empty cache, local server;
- raw results in [proofs/musee-vivant/](proofs/musee-vivant/).

## 1. The budget (set before measuring)

| Per page | Per request |
|---|---|
| ≤ 300 KB transferred, ≤ 25 requests, ≤ 100 KB of JS, ≤ 15 SQL per visit, ≤ 0.1 gCO2e (estimation) | ≤ 5 SQL queries, ≤ 20 ms server, ≤ 40 KB, 0 outgoing calls |

The CO2 figure is an **estimation** from the Sustainable Web Design model v3: transfer × 0.81 kWh/GB × 442 gCO2e/kWh.

## 2. Before → after

| Page | KB transferred | gCO2e (estimation) |
|---|---|---|
| `/expositions` | 668 → **224** (−66 %) | 0.228 → **0.076** |
| `/souvenirs` | 676 → **382** (−43 %) ✗ | 0.231 → **0.131** ✗ |
| `/salles/espace` | 480 → **357** (−26 %) ✗ | 0.164 → **0.122** ✗ |
| `/fresque` | 389 → **259** (−33 %) | 0.133 → **0.088** |
| `/` | 217 → **198** (−9 %) | 0.074 → **0.068** |
| `/oeuvre/1` | 202 → **186** (−8 %) | 0.069 → **0.063** |
| `/machines` | 202 → **186** (−8 %) | 0.069 → **0.064** |
| **Total, 7 pages** | **2 834 → 1 792 KB (−37 %)** | **0.968 → 0.612** |

Budget overruns: **8 → 4**. Number of requests, JS (28–33 KB) and SQL per visit (1–6) were already within budget and did not change.

The 10 API requests were already within budget before the changes: 0 to 2 SQL queries each, 0 outgoing calls, 4 to 13 ms, at most 28.6 KB. The «instructions répétées» list was empty, so there is no N+1 in this code. The last one had been removed earlier (`20c4434`: `byTitles`, 10 → 2 SQL per request). **Nothing to fix there, and nothing was changed there.**

## 3. The fixes (each one comes from a measured overrun)

| Overrun found by the measurement | Structure in the code | Fix | Measured gain |
|---|---|---|---|
| `/expositions`: the heaviest items were the full photos w22 and w2 (78 KB each) | `app/public/assets/app.js`, `expoCard` / `hasardsCard`: the 44 px strip loaded the 800 px photo | `art(a, 80, 100, 'thumb')` → 160 px thumbnails in `oeuvres/t/` and `futur/t/` (6 KB instead of 58 KB for w9) | page 668 → 224 KB |
| `/souvenirs`, `/salles`: illustrations of 96–135 KB in 260 px frames | `art()`: one 800 px file for every size | `srcset` 560w/800w + `sizes` (560 px copies in `s/`). Up to a 2× screen, the card stays sharp; the work's own page keeps the full picture | 676 → 382 KB; 480 → 357 KB |
| `/fresque`: the heaviest item was the background `atrium.webp` (188 KB) | `route-home.js`: one 1600 px background for all screens | `srcset` with an 800 px copy (73 KB) for phones | 389 → 259 KB |
| Every page: the display font is the 2nd heaviest file (83 KB) | Full character sets in the 5 fonts | Subset to the characters the site uses (Latin, Latin Ext-A, French punctuation, arrows). Both axes of the variable font are kept, so the look is unchanged | fonts 149 → 129 KB; `/` 217 → 198 KB |

The behaviour is identical: same pictures, same text, same fonts. The tests pass (19/19).

## 4. Still over budget, and why

- `/souvenirs` (382 KB) and `/salles/espace` (357 KB) are galleries of 9 and 7 works. Chromium's native `loading="lazy"` already loads images about 1 250 px ahead of the screen, so on a phone almost every work is fetched.
  - Next step: load the works beyond the first screen only when they come close, using an IntersectionObserver with a small margin.
  - Pinning the display font's `opsz` axis would save another 33 KB per page (70 → 37 KB). It slightly changes how titles render, so it needs the owner's visual approval first.
- Writes (`POST`) are not in the budget, because they would be repeated 6 times on the database.

The CI keeps these 2 overruns visible on every push until they are fixed. That is the point of a budget.
