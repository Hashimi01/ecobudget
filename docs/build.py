# Génère docs/index.html (rapport d'une page, autonome) à partir des mesures de proofs/musee-vivant/.
# Usage : python docs/build.py   (aucun chiffre n'est saisi à la main)
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "..", "proofs", "musee-vivant")
load = lambda f: json.load(open(os.path.join(P, f), encoding="utf-8"))
before, after, cfg = load("before-df81dcc.json"), load("after-final.json"), load("budget.json")
B = cfg["budget"]
e = html.escape

kb0 = sum(p["transferKB"] for p in before["pages"])
kb1 = sum(p["transferKB"] for p in after["pages"])
c0 = sum(p["co2G"] for p in before["pages"])
c1 = sum(p["co2G"] for p in after["pages"])
gain = round(100 * (kb0 - kb1) / kb0)
lim = {"transferKB": B["page"]["transferKB"], "co2G": cfg["budget"]["co2PerVisitG"]}


def cell(v0, v1, key):
    bad0 = " class=over" if v0 > lim[key] else ""
    bad1 = " class=over" if v1 > lim[key] else ""
    return f"<td><span{bad0}>{v0}</span> → <b{bad1}>{v1}</b></td>"


rows = "".join(
    f"<tr><th scope=row><code>{e(p['name'])}</code></th>{cell(p['transferKB'], q['transferKB'], 'transferKB')}"
    f"<td>{p['requests']} → {q['requests']}</td>{cell(p['co2G'], q['co2G'], 'co2G')}</tr>"
    for p, q in zip(before["pages"], after["pages"]))
api = "".join(
    f"<tr><th scope=row><code>{e(r['name'])}</code></th><td>{r['sqlQueries']}</td><td>{r['serverMs']}</td>"
    f"<td>{r['payloadKB']}</td><td>{r['outgoingCalls']}</td></tr>" for r in after["requests"])
overs = "".join(f"<li><code>{e(o)}</code></li>" for o in before["over"])

doc = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EcoBudget sur Le Musée Vivant : rapport mesuré</title>
<meta name="description" content="Budget de ressources, mesures avant/après et CI : EcoBudget appliqué au Musée Vivant.">
<style>
:root {{ --ink:#14161c; --mute:#5b6070; --line:#e3e0d8; --bg:#fbfaf6; --acc:#1f6f4a; --bad:#b3261e; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif; }}
main {{ max-width:860px; margin:0 auto; padding:40px 20px 64px; }}
h1 {{ font-size:clamp(1.8rem,5vw,2.6rem); line-height:1.1; margin:.2em 0 .3em; }}
h2 {{ margin-top:2.2em; font-size:1.35rem; }}
.kicker {{ color:var(--mute); font-size:.9rem; margin:0; }}
.stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:12px; margin:28px 0; }}
.stat {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:16px; }}
.stat b {{ display:block; font-size:1.7rem; color:var(--acc); }}
.stat span {{ color:var(--mute); font-size:.9rem; }}
.scroll {{ overflow-x:auto; }}
table {{ width:100%; border-collapse:collapse; background:#fff; border:1px solid var(--line); font-size:.95rem; }}
th, td {{ padding:8px 10px; border-bottom:1px solid var(--line); text-align:left; white-space:nowrap; }}
thead th {{ background:#f1eee6; font-size:.85rem; }}
.over {{ color:var(--bad); font-weight:700; }}
.over::after {{ content:" (dépasse)"; font-size:.75em; font-weight:400; }}
code {{ font:.9em ui-monospace,Consolas,monospace; }}
.ci {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; }}
.ci div {{ border-radius:10px; padding:16px; border:1px solid var(--line); background:#fff; }}
.ci .red {{ border-left:6px solid var(--bad); }} .ci .green {{ border-left:6px solid var(--acc); }}
.note {{ color:var(--mute); font-size:.9rem; }}
a {{ color:var(--acc); }}
@media (max-width:600px) {{ .ci {{ grid-template-columns:1fr; }} }}
</style></head><body><main>
<p class="kicker">Nuit de l’Info 2026 · Défi GreenSkill · Équipe GRANDLINE</p>
<h1>EcoBudget sur Le Musée Vivant</h1>
<p>Nous avons fixé un <b>budget de ressources</b> avant de mesurer, mesuré le <b>vrai code</b> du Musée Vivant, corrigé chaque dépassement, puis re-mesuré. Une GitHub Action garde ce budget à chaque push.</p>

<div class="stats">
  <div class="stat"><b>−{gain} %</b><span>Ko transférés sur 7 pages : {kb0} → {kb1}</span></div>
  <div class="stat"><b>{len(before['over'])} → {len(after['over'])}</b><span>dépassements du budget</span></div>
  <div class="stat"><b>{c0:.2f} → {c1:.2f}</b><span>gCO2e pour une visite des 7 pages (estimation)</span></div>
</div>

<h2>1. Le budget (fixé avant de mesurer)</h2>
<div class="scroll"><table>
<thead><tr><th>Par page</th><th>Limite</th><th>Par requête API</th><th>Limite</th></tr></thead>
<tbody>
<tr><td>Ko transférés</td><td>≤ {B['page']['transferKB']}</td><td>Requêtes SQL</td><td>≤ {B['request']['sqlQueries']}</td></tr>
<tr><td>Requêtes réseau</td><td>≤ {B['page']['requests']}</td><td>Temps serveur (ms)</td><td>≤ {B['request']['serverMs']}</td></tr>
<tr><td>JavaScript (Ko)</td><td>≤ {B['page']['jsKB']}</td><td>Réponse (Ko)</td><td>≤ {B['request']['payloadKB']}</td></tr>
<tr><td>SQL par visite</td><td>≤ {B['page']['sqlPerVisit']}</td><td>Appels sortants</td><td>{B['request']['outgoingCalls']}</td></tr>
<tr><td>gCO2e par visite (estimation)</td><td>≤ {cfg['budget']['co2PerVisitG']}</td><td></td><td></td></tr>
</tbody></table></div>

<h2>2. Avant → après, mesuré</h2>
<p class="note">Avant : commit <code>df81dcc</code>. Après : <code>a9bd210</code> et suivants. Chromium à 390 px, cache vide, base de données jetable.</p>
<div class="scroll"><table>
<thead><tr><th>Page</th><th>Ko transférés</th><th>Requêtes</th><th>gCO2e (estimation)</th></tr></thead>
<tbody>{rows}</tbody></table></div>

<h2>3. L’API : déjà dans le budget</h2>
<p>Médiane de 5 appels après un échauffement. Aucune instruction SQL répétée (pas de N+1) : rien à corriger, rien n’a été changé.</p>
<div class="scroll"><table>
<thead><tr><th>Requête</th><th>SQL</th><th>ms serveur</th><th>Ko</th><th>Appels sortants</th></tr></thead>
<tbody>{api}</tbody></table></div>

<h2>4. La CI : du rouge au vert</h2>
<div class="ci">
  <div class="red"><b>Avant (<code>df81dcc</code>) : rouge</b>
    <p><code>ecobudget.mjs check budget.json</code> sort avec le code 1 : {len(before['over'])} dépassements.</p>
    <details><summary>Voir les dépassements</summary><ul>{overs}</ul></details></div>
  <div class="green"><b>Après : vert</b>
    <p>« Budget respecté », code 0. Le job <a href="https://github.com/Hashimi01/musee-vivant/actions/workflows/ecobudget.yml">EcoBudget</a> passe sur <code>main</code>.</p>
    <p>Si un push dépasse de nouveau, le job échoue, et sur une pull request le tableau est publié en commentaire.</p></div>
</div>

<h2>5. Ce que nous avons corrigé</h2>
<ul>
<li>Les bandeaux de 44 px chargeaient la photo de 800 px : miniatures de 160 px.</li>
<li>Une seule image de 800 px pour toutes les tailles : <code>srcset</code> 560w/800w et <code>sizes</code>.</li>
<li>Toute la galerie se chargeait sur téléphone : les images se chargent à un écran de distance.</li>
<li>Fond de la fresque en 1600 px pour tous : copie de 800 px pour les téléphones.</li>
<li>Polices complètes : réduites aux caractères utilisés, sans changer leur aspect.</li>
</ul>
<p>Même contenu, mêmes images, mêmes polices. Les tests passent.</p>

<p class="note">Le CO2 est une <b>estimation</b> (modèle Sustainable Web Design v3 : 0,81 kWh/Go × 442 gCO2e/kWh), pas une mesure.
Mesures brutes : <a href="https://github.com/Hashimi01/ecobudget/tree/main/proofs/musee-vivant">proofs/musee-vivant</a> ·
détail : <a href="https://github.com/Hashimi01/ecobudget/blob/main/REPORT.md">REPORT.md</a> ·
skill : <a href="https://github.com/Hashimi01/ecobudget">Hashimi01/ecobudget</a></p>
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(doc)
print("ok", kb0, kb1, gain, len(before["over"]), len(after["over"]))
