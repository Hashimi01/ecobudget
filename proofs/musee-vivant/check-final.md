## EcoBudget · Le Musée Vivant

Mesuré le 2026-12-04T03:30:51.569Z. **Budget respecté**.

| Requête | SQL | Appels sortants | ms serveur | Ko |
|---|---|---|---|---|
| `GET /api/achievements?limit=100` | 1 | 0 | 12.49 → **17.7** | 28.5 |
| `GET /api/achievements/1` | 1 | 0 | 5.2 → **7.85** | 0.8 |
| `GET /api/hall-of-fame` | 1 | 0 | 6.18 → **8.36** | 7.1 |
| `GET /api/stats` | 1 | 0 | 13.3 → **5.73** | 0.1 |
| `GET /api/themes` | 0 | 0 | 6.92 → **6.87** | 0.3 |
| `GET /api/exhibitions` | 2 | 0 | 6.98 → **8.24** | 9.2 |
| `GET /api/exhibitions/1` | 2 | 0 | 4.27 → **7.8** | 5.3 |
| `GET /api/visite` | 2 | 0 | 6.22 → **7.64** | 4.5 |
| `GET /api/collections/hasards` | 2 | 0 | 6.78 → **5.27** | 3 |
| `GET /api/fresque` | 2 | 0 | 10.84 → **15.56** | 28.6 |

Budget par requête : ≤ 5 SQL, ≤ 0 appel sortant, ≤ 20 ms serveur, ≤ 40 Ko.

| Page (390 px, cache vide) | Ko transférés | Requêtes | JS Ko | SQL / visite | gCO2e (estimation) |
|---|---|---|---|---|---|
| `/` | 217 → **198** | 14 | 28 → **29** | 3 | 0.074 → **0.068** |
| `/fresque` | 389 → **259** | 14 | 28 → **29** | 3 | 0.133 → **0.088** |
| `/salles/espace` | 480 → **283** | 17 → **14** | 28 → **29** | 1 | 0.164 → **0.096** |
| `/oeuvre/1` | 202 → **186** | 13 | 28 → **29** | 2 | 0.069 → **0.064** |
| `/souvenirs` | 676 → **253** | 17 → **13** | 28 → **29** | 1 | 0.231 → **0.086** |
| `/expositions` | 668 → **224** | 22 | 28 → **29** | 4 | 0.228 → **0.077** |
| `/machines` | 202 → **187** | 15 | 32 → **33** | 6 | 0.069 → **0.064** |

Budget par page : ≤ 300 Ko, ≤ 25 requêtes, ≤ 100 Ko de JS, ≤ 15 SQL, ≤ 0.1 gCO2e. CO2 : Sustainable Web Design v3 (estimation), 0.81 kWh/Go, 442 gCO2e/kWh.

