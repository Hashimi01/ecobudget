# EcoBudget · `/greenskill-analyser`

**Rapport en une page : https://hashimi01.github.io/ecobudget/** (mesures avant → après sur Le Musée Vivant, budget, CI du rouge au vert).

Un skill Claude pour le défi GreenSkill (Salvia Développement), par l'équipe GRANDLINE (Nuit de l'Info 2026).

**L'idée :** une sobriété qui se mesure, et qui dure. EcoBudget travaille en cinq étapes :
1. Il fixe un **budget** pour le projet : Ko par page, requêtes, JS, requêtes SQL par requête HTTP, ms serveur, appels sortants, et gCO2e par visite (une estimation).
2. Il **mesure le vrai code qui tourne** par rapport à ce budget.
3. Il trouve la structure de code derrière chaque dépassement : requête N+1, service web appelé en boucle, chaîne construite en boucle, image ou police trop lourde.
4. Il corrige le dépassement et **mesure de nouveau**.
5. Une GitHub Action fait ensuite échouer tout push ou pull request qui dépasse de nouveau le budget.

## Installer en 30 s

```bash
git clone https://github.com/Hashimi01/ecobudget
claude plugin install ./ecobudget      # ou copier skills/greenskill-analyser dans ~/.claude/skills/
```

Puis, dans Claude Code, à la racine de votre projet :

```
/greenskill-analyser
```

ou simplement : « réduis la consommation de l'API des œuvres ».

Les scripts demandent Node 22 ou plus. Les pages sont mesurées dans Chromium si le projet a Playwright. Sans lui, les requêtes HTTP sont quand même mesurées.

## Utiliser les scripts directement

```bash
node skills/greenskill-analyser/scripts/ecobudget.mjs init budget.json        # budget de départ
node skills/greenskill-analyser/scripts/ecobudget.mjs check budget.json --out before.json
# … corrections …
node skills/greenskill-analyser/scripts/ecobudget.mjs check budget.json --baseline before.json --md ECOBUDGET.md
```

`check` sort avec le code 1 quand un budget est dépassé. Le tableau affiche `avant → après` pour chaque chiffre qui a changé.

## Le budget en CI

Copiez [skills/greenskill-analyser/assets/ecobudget.yml](skills/greenskill-analyser/assets/ecobudget.yml) dans `.github/workflows/`. Chaque push et chaque pull request est alors mesuré :
- le tableau va dans le résumé du job ;
- sur une pull request, il est aussi publié en commentaire ;
- le job échoue quand un budget est dépassé.

## Ce qui est mesuré, et comment

| Mesure | Comment |
|---|---|
| Requêtes SQL par requête HTTP, avec les instructions répétées | `probe.mjs`, préchargé dans le serveur avec `NODE_OPTIONS=--import` : il enveloppe les instructions `node:sqlite` et les rattache à la requête HTTP avec `AsyncLocalStorage` |
| Appels sortants par requête | la même sonde enveloppe `fetch` |
| ms serveur | la sonde chronomètre chaque requête ; médiane de 5 appels après un échauffement |
| Ko de réponse | octets reçus par le client |
| Ko, requêtes et JS par page | Chromium (Playwright), 390 px, cache vide, `encodedDataLength` du protocole DevTools |
| gCO2e par visite | **estimation** : Sustainable Web Design v3, 0,81 kWh/Go × 442 gCO2e/kWh |

La sonde sert uniquement à mesurer et n'est jamais livrée. Le serveur tourne toujours sur une base de données jetable.

## Appliqué à notre projet national : Le Musée Vivant

Voir le [rapport en une page](https://hashimi01.github.io/ecobudget/) et [REPORT.md](REPORT.md) : le budget, les mesures avant/après et chaque correction (dépôt https://github.com/Hashimi01/musee-vivant). Les mesures brutes sont dans [proofs/musee-vivant/](proofs/musee-vivant/) ; `python docs/build.py` régénère le rapport à partir d'elles.

## Vérifications

- `claude plugin validate .` → ✔ Validation passed
- `quick_validate` de skill-creator → Skill is valid!
- Cas de test au format officiel : `skills/greenskill-analyser/evals/` (2 cas, lisibles par `claude plugin eval`).

Licence MIT.
