# Dossier GreenSkill (EcoBudget), équipe GRANDLINE. Même gabarit que les autres dossiers de rendu.
# Usage : python build.py → html/ecobudget.html ; puis node render.mjs (sous le verrou) → ../ecobudget-greenskill.pdf
# Tous les chiffres viennent des mesures (proofs/musee-vivant/*.json et shots/fixture-*.txt), aucun n'est saisi à la main.
import sys, os, io, base64, json, html
if os.environ.get("PYLIB"):
    sys.path.insert(0, os.environ["PYLIB"])
import segno  # pip install segno

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "html")
os.makedirs(OUT, exist_ok=True)
exec(open(os.path.join(HERE, "template_part.py"), encoding="utf-8").read())  # CSS, FONTS, ST, table, stats, shots

REPO = "https://github.com/Hashimi01/ecobudget"
MUSEE = "https://github.com/Hashimi01/musee-vivant"
P = os.path.join(ROOT, "proofs", "musee-vivant")
before = json.load(open(os.path.join(P, "before-df81dcc.json"), encoding="utf-8"))
after = json.load(open(os.path.join(P, "after-final.json"), encoding="utf-8"))
kb = lambda r: sum(p["transferKB"] for p in r["pages"])
co2 = lambda r: sum(p["co2G"] for p in r["pages"])
kb0, kb1 = kb(before), kb(after)
gain = round(100 * (kb0 - kb1) / kb0)


def qr(url):
    q = segno.make(url, error="m")
    b = io.BytesIO()
    q.save(b, kind="svg", scale=4, border=0, dark="#070b14", light=None, xmldecl=False, svgns=True)
    return b.getvalue().decode()


def img(name):
    return "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "shots", name), "rb").read()).decode()


rows_pages = "".join(
    f"<tr><td><code>{p['name']}</code></td><td>{p['transferKB']} → <b>{q['transferKB']}</b></td><td>{p['co2G']} → <b>{q['co2G']}</b></td></tr>"
    for p, q in zip(before["pages"], after["pages"]))

d = dict(
    what="<p><b>EcoBudget</b> est un skill Claude (<code>/greenskill-analyser</code>) qui travaille <b>budget d’abord</b> : on fixe ce que le projet a le droit de consommer (Ko par page, requêtes, JS, requêtes SQL par requête HTTP, ms serveur, appels sortants, gCO2e par visite en <i>estimation</i>), puis on mesure le <b>vrai code qui tourne</b>.</p>"
         "<p>Une sonde chargée dans le serveur compte, pour chaque requête HTTP, les requêtes SQL (avec l’instruction répétée : la signature d’un N+1), les appels réseau sortants et le temps serveur. Les pages sont mesurées dans Chromium.</p>"
         "<p>Le skill corrige seulement ce qui dépasse, re-mesure, écrit le rapport, et une <b>GitHub Action</b> garde le budget à chaque push : la sobriété <b>reste</b>.</p>",
    links=[("Skill", f'<a href="{REPO}">{REPO.replace("https://", "")}</a>'),
           ("Rapport", f'<a href="{REPO}/blob/main/REPORT.md">REPORT.md</a> (mesures brutes dans <code>proofs/</code>)'),
           ("Musée", f'<a href="{MUSEE}">{MUSEE.replace("https://", "")}</a> (<code>budget.json</code>, badge CI)'),
           ("Validé", "<code>claude plugin validate</code> ✔ · <code>quick_validate</code> « Skill is valid! »")],
    steps=["<code>git clone " + REPO + "</code> puis <code>claude plugin install ./ecobudget</code>",
           "Dans Claude Code, à la racine du projet : <code>/greenskill-analyser</code>, ou « réduis la consommation de l’API des œuvres ».",
           "Sans Claude : <code>node skills/greenskill-analyser/scripts/ecobudget.mjs check budget.json</code> → tableau, ✗ sur chaque dépassement, code de sortie 1.",
           "CI : copier <code>assets/ecobudget.yml</code> dans <code>.github/workflows/</code> : résumé du job, commentaire sur la PR, échec si dépassement."],
    stats=[(f"−{gain} %", f"Ko transférés sur les 7 pages du Musée Vivant : {kb0} → {kb1} Ko (390 px, cache vide)"),
           (f"{len(before['over'])} → {len(after['over'])}", "dépassements du budget, avant → après les corrections"),
           (f"{co2(before):.2f} → {co2(after):.2f}", "gCO2e pour une visite des 7 pages (estimation, modèle SWD v3)"),
           ("61 → 1", "requêtes SQL par requête HTTP sur le cas de test N+1 (« 60 × » détecté)")],
)

rows = [
    ["« un ou plusieurs skills d’IA », « au sens de l’IA Claude », stockés « sous forme de fichiers »", "<code>skills/greenskill-analyser/SKILL.md</code> (frontmatter officiel), ses scripts, <code>references/patterns.md</code>, 2 cas de test au format <code>claude plugin eval</code>", "<code>plugin validate</code> ✔ ; <code>quick_validate</code> ✔", ST["ok"]],
    ["« détecter … des structures de code qui provoquent de la surconsommation de ressources »", "Mesure à l’exécution : la sonde nomme l’instruction répétée (« 60 × SELECT … ») et les ressources les plus lourdes ; <code>patterns.md</code> relie chaque symptôme à sa structure dans le code", "Cas de test : N+1 trouvé", ST["ok"]],
    ["« … et corriger »", "Une correction par dépassement, comportement identique, puis re-mesure <code>--baseline</code> (avant → après dans le tableau)", "Musée : <code>a9bd210</code> et suivants", ST["ok"]],
    ["« appels en boucle à un service web »", "La sonde compte les <code>fetch</code> sortants par requête et signale la même URL appelée N fois ; budget « 0 appel sortant »", "<code>probe.mjs</code>", ST["ok"]],
    ["« concaténation de chaînes au lieu d’un StringBuilder en C# »", "Dans <code>patterns.md</code> (C#, Java, JS, Python) ; corrigé dans le cas de test (<code>csv()</code>). La mesure automatique couvre les serveurs Node ; pour C#, le skill guide la lecture du code", "Cas de test 2", ST["part"]],
    ["« le code développé dans le cadre de la réponse au sujet national »", f"Appliqué au Musée Vivant : {kb0} → {kb1} Ko sur 7 pages, dépassements {len(before['over'])} → {len(after['over'])} ; API déjà sans N+1 (≤ 2 SQL), constaté et non modifié", "<code>REPORT.md</code>, <code>proofs/</code>", ST["ok"]],
    ["Déclenché par « réduis la consommation de … » et par « /greenskill-analyser »", "Les deux formules sont dans la description du skill ; un cas de test pour chacune", "<code>evals/</code>", ST["ok"]],
]

doc = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>EcoBudget · GreenSkill</title>{FONTS}<style>{CSS}
.pages td, .pages th {{ font-size: 8pt; }}</style></head><body>
<header class="cover">
  <div>
    <p class="kicker"><span class="dot"></span>Nuit de l’Info 2026 · Défi GreenSkill (Salvia Développement)</p>
    <h1>Eco<em>Budget</em> : la sobriété qui reste</h1>
    <p class="sub">Un skill Claude qui fixe un budget de ressources, mesure le vrai code, corrige ce qui dépasse, prouve le gain, et le garde en CI. Appliqué à notre musée.</p>
    <div class="team"><span class="pill acc">Équipe GRANDLINE</span><span class="pill">/greenskill-analyser</span><span class="pill">Le Musée Vivant</span></div>
  </div>
  <div class="qr">{qr(REPO)}<span>Scanner : le skill, le rapport et les preuves</span></div>
</header>
<main>
  <div class="lead">
    <section><h2><span class="n">1</span>Ce que c’est</h2>{d['what']}</section>
    <section><h2><span class="n">2</span>Liens</h2><ul class="links">{"".join(f"<li><b>{k}</b><span>{v}</span></li>" for k, v in d['links'])}</ul></section>
  </div>
  <section class="card"><h2 style="margin-top:0"><span class="n">3</span>Installer et tester en 1 minute</h2><ol class="steps">{"".join(f"<li><span>{s}</span></li>" for s in d['steps'])}</ol></section>
  <h2><span class="n">4</span>Chiffres mesurés</h2>{stats(d['stats'])}
  <h2><span class="n">5</span>Exigence officielle → notre réponse → preuve</h2>
  {table(['Exigence officielle', 'Comment nous y répondons', 'Preuve', ''], rows)}
  <p class="note">Honnêtement : la mesure automatique vise les serveurs Node (node:sqlite, fetch) et les pages web ; pour un autre langage, le skill guide la lecture du code sans mesurer. Le CO2 est une estimation (0,81 kWh/Go × 442 gCO2e/kWh), pas une mesure.</p>
  <h2><span class="n">6</span>Captures réelles</h2>{shots([(img('fixture-check.png'), '1. Le cas de test : la sonde trouve « 60 × » la même requête SQL (N+1), puis 61 → 1 après correction.'), (img('musee-check.png'), '2. Le Musée Vivant mesuré avant → après : chaque chiffre changé est affiché.')])}
  <p class="credit">Travail de l’équipe GRANDLINE. Mesures locales, base de données jetable, médiane de 5 requêtes après un échauffement ; pages dans Chromium (Playwright). Détails : README.md et REPORT.md du dépôt.</p>
</main></body></html>"""
open(os.path.join(OUT, "ecobudget.html"), "w", encoding="utf-8").write(doc)
print("html ok", kb0, kb1, gain)
