## EcoBudget · Le Musée Vivant

Mesuré le 2026-12-04T03:19:56.121Z. **4 dépassement(s)**.

| Requête | SQL | Appels sortants | ms serveur | Ko |
|---|---|---|---|---|
| `GET /api/achievements?limit=100` | 1 | 0 | 12.49 → **9.02** | 28.5 |
| `GET /api/achievements/1` | 1 | 0 | 5.2 → **5.39** | 0.8 |
| `GET /api/hall-of-fame` | 1 | 0 | 6.18 → **9.12** | 7.1 |
| `GET /api/stats` | 1 | 0 | 13.3 → **7.39** | 0.1 |
| `GET /api/themes` | 0 | 0 | 6.92 → **3.32** | 0.3 |
| `GET /api/exhibitions` | 2 | 0 | 6.98 → **4.78** | 9.2 |
| `GET /api/exhibitions/1` | 2 | 0 | 4.27 → **6.37** | 5.3 |
| `GET /api/visite` | 2 | 0 | 6.22 → **5.6** | 4.5 |
| `GET /api/collections/hasards` | 2 | 0 | 6.78 → **5.02** | 3 |
| `GET /api/fresque` | 2 | 0 | 10.84 → **8.95** | 28.6 |

Budget par requête : ≤ 5 SQL, ≤ 0 appel sortant, ≤ 20 ms serveur, ≤ 40 Ko.

| Page (390 px, cache vide) | Ko transférés | Requêtes | JS Ko | SQL / visite | gCO2e (estimation) |
|---|---|---|---|---|---|
| `/` | 217 → **198** | 14 | 28 → **29** | 3 | 0.074 → **0.068** |
| `/fresque` | 389 → **259** | 14 | 28 → **29** | 3 | 0.133 → **0.088** |
| `/salles/espace` | 480 → **357** ✗ | 17 | 28 → **29** | 1 | 0.164 → **0.122** ✗ |
| `/oeuvre/1` | 202 → **186** | 13 | 28 → **29** | 2 | 0.069 → **0.063** |
| `/souvenirs` | 676 → **382** ✗ | 17 | 28 → **29** | 1 | 0.231 → **0.131** ✗ |
| `/expositions` | 668 → **224** | 22 | 28 → **29** | 4 | 0.228 → **0.076** |
| `/machines` | 202 → **186** | 15 | 32 → **33** | 6 | 0.069 → **0.064** |

Budget par page : ≤ 300 Ko, ≤ 25 requêtes, ≤ 100 Ko de JS, ≤ 15 SQL, ≤ 0.1 gCO2e. CO2 : Sustainable Web Design v3 (estimation), 0.81 kWh/Go, 442 gCO2e/kWh.

**Ressources les plus lourdes des pages hors budget :**

- `/salles/espace` : /assets/fonts/bricolage-var.woff2 70 Ko · /assets/oeuvres/s/w8.webp 68 Ko · /assets/oeuvres/s/w23.webp 41 Ko
- `/souvenirs` : /assets/fonts/bricolage-var.woff2 70 Ko · /assets/futur/s/vaccin-grippe.webp 65 Ko · /assets/futur/s/corail.webp 40 Ko

**Dépassements :**

- page /salles/espace : transferKB = 357 > 300
- page /salles/espace : co2G = 0.122 > 0.1 (estimation)
- page /souvenirs : transferKB = 382 > 300
- page /souvenirs : co2G = 0.131 > 0.1 (estimation)

