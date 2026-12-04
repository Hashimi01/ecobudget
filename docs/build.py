# Génère docs/index.html : le rapport EcoBudget en une page, autonome (aucun fichier externe).
# Usage : python docs/build.py   Tous les chiffres viennent de proofs/musee-vivant/ et de rendu/build/shots/ :
# aucun n'est saisi à la main. Le poids de la page, en pied de page, est calculé sur le fichier final.
import json, os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
P = os.path.join(ROOT, "proofs", "musee-vivant")
load = lambda f: json.load(open(os.path.join(P, f), encoding="utf-8"))
before, mid, after, cfg = load("before-df81dcc.json"), load("after-a9bd210.json"), load("after-final.json"), load("budget.json")
BP, BR, BCO2 = cfg["budget"]["page"], cfg["budget"]["request"], cfg["budget"]["co2PerVisitG"]
KWH, GRID = cfg["co2"]["kWhPerGB"], cfg["co2"]["gridGPerKWh"]
e = html.escape

REPO = "https://github.com/Hashimi01/ecobudget"
MUSEE = "https://github.com/Hashimi01/musee-vivant"
CI_RUN = MUSEE + "/actions/runs/47260103584"
CI_ALL = MUSEE + "/actions/workflows/ecobudget.yml"

# Cas de test N+1 : « 61 → 1 » lu dans la sortie réelle de check.
fx = open(os.path.join(ROOT, "rendu", "build", "shots", "fixture-after.txt"), encoding="utf-8").read()
m = re.search(r"\| `GET /api/works` \| (\d+) → \*\*(\d+)\*\*", fx)
sql0, sql1 = m.group(1), m.group(2)


def fr(x, d=None):
    s = f"{x:.{d}f}" if d is not None else str(x)
    return s.replace(".", ",")


def kfmt(n):  # 2834 → « 2 834 »
    return f"{n:,}".replace(",", " ")


kb0 = sum(p["transferKB"] for p in before["pages"])
kb1 = sum(p["transferKB"] for p in after["pages"])
c0 = sum(p["co2G"] for p in before["pages"])
c1 = sum(p["co2G"] for p in after["pages"])
gain = round(100 * (kb0 - kb1) / kb0)
n0, nmid, n1 = len(before["over"]), len(mid["over"]), len(after["over"])
pages = list(zip(before["pages"], after["pages"]))
hhmm = lambda r: r["measuredAt"][11:16]

# ---------- 1. Jauges : chaque page contre la ligne de budget ----------
SCALE = max(max(p["transferKB"] for p, _ in pages), BP["transferKB"]) * 1.08
pct = lambda v: f"{100 * v / SCALE:.2f}%"
gauges = ""
for p, q in sorted(pages, key=lambda t: -t[0]["transferKB"]):
    was = p["transferKB"] > BP["transferKB"]
    gauges += (
        f'<li class="g-row"><span class="g-name"><code>{e(p["name"])}</code></span>'
        f'<span class="g-track" aria-hidden="true"><span class="g-before{" is-over" if was else ""}" style="width:{pct(p["transferKB"])}"></span>'
        f'<span class="g-after" style="width:{pct(q["transferKB"])}"></span></span>'
        f'<span class="g-val"><s>{p["transferKB"]}</s> <b>{q["transferKB"]}</b> Ko'
        f'<span class="sr"> : avant {p["transferKB"]} Ko, après {q["transferKB"]} Ko{", était au-dessus du budget" if was else ""}</span></span></li>')

# ---------- 2. Petits multiples : 3 mesures par page ----------
METRICS = [("transferKB", "Ko", BP["transferKB"], None), ("requests", "requêtes", BP["requests"], None), ("co2G", "gCO2e", BCO2, 3)]


def mini(p, q, key, unit, lim, d):
    top = max(p[key], lim) * 1.15
    w = lambda v: f"{100 * v / top:.1f}%"
    over0, over1 = p[key] > lim, q[key] > lim
    v0, v1 = fr(p[key], d), fr(q[key], d)
    return (f'<div class="mm"><div class="mm-h"><span>{unit}</span><span class="mm-v">{v0} → <b>{v1}</b></span></div>'
            f'<div class="mm-bars" aria-hidden="true" style="--lim:{w(lim)}">'
            f'<i class="b0{" is-over" if over0 else ""}" style="width:{w(p[key])}"></i><i class="b1{" is-over" if over1 else ""}" style="width:{w(q[key])}"></i></div></div>')


cards = ""
for p, q in pages:
    was = any(p[k] > l for k, _, l, _ in METRICS)
    tag = '<span class="tag tag-fixed">était hors budget</span>' if was else '<span class="tag">déjà dans le budget</span>'
    d = round(100 * (p["transferKB"] - q["transferKB"]) / p["transferKB"])
    cards += (f'<article class="sm"><header><h3><code>{e(p["name"])}</code></h3>{tag}</header>'
              f'<p class="sm-big">−{d}<small> %</small></p>'
              + "".join(mini(p, q, k, u, l, dd) for k, u, l, dd in METRICS) + "</article>")

# ---------- 3. La sonde, sur une vraie requête ----------
r0 = after["requests"][0]
rq_rows = "".join(
    f'<tr><th scope="row"><code>{e(r["name"])}</code></th><td>{r["sqlQueries"]}</td><td>{r["outgoingCalls"]}</td>'
    f'<td>{fr(r["serverMs"])}</td><td>{fr(r["payloadKB"])}</td><td>{len(r["repeated"])}</td></tr>' for r in after["requests"])
maxsql = max(r["sqlQueries"] for r in after["requests"])
maxms = max(r["serverMs"] for r in after["requests"])

# ---------- 4. Frise CI ----------
overs = "".join(f"<li><code>{e(o)}</code></li>" for o in before["over"])
overs_mid = "".join(f"<li><code>{e(o)}</code></li>" for o in mid["over"])

CSS = """
:root{--paper:#f3efe6;--paper-2:#ebe5d8;--card:#fbf9f4;--ink:#111a2b;--ink-2:#2a3447;--mute:#535a67;--rule:#d6cfbf;
--ok:#16613f;--ok-soft:#cfe3d4;--over:#a3311b;--over-soft:#efd3c8;--line:#111a2b;
--serif:"Iowan Old Style","Palatino Linotype","Book Antiqua",Palatino,Georgia,serif;
--sans:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;--mono:ui-monospace,"SFMono-Regular",Menlo,Consolas,monospace;
--w:1120px;--pad:clamp(18px,4.5vw,56px)}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.6 var(--sans);font-variant-numeric:tabular-nums}
a{color:var(--ink);text-decoration-thickness:1px;text-underline-offset:3px}
a:hover{color:var(--ok)}
:focus-visible{outline:3px solid var(--ok);outline-offset:3px}
code{font-family:var(--mono);font-size:.88em}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.skip{position:absolute;left:-999px;top:8px;background:var(--ink);color:var(--paper);padding:8px 12px}
.skip:focus{left:8px}
.wrap{max-width:var(--w);margin:0 auto;padding:0 var(--pad)}
/* masthead */
.mast{border-bottom:2px solid var(--ink)}
.mast .wrap{display:flex;justify-content:space-between;gap:16px;align-items:baseline;padding-top:14px;padding-bottom:10px;font:600 12px/1.4 var(--mono);letter-spacing:.06em;text-transform:uppercase}
.mast nav a{margin-left:18px;text-decoration:none}
.mast nav a:hover{text-decoration:underline}
/* hero */
.hero{position:relative;background:
 linear-gradient(var(--paper),rgba(243,239,230,.0) 30%),
 repeating-linear-gradient(0deg,transparent 0 23px,rgba(17,26,43,.06) 23px 24px),
 repeating-linear-gradient(90deg,transparent 0 23px,rgba(17,26,43,.06) 23px 24px);border-bottom:1px solid var(--rule)}
.hero .wrap{display:grid;grid-template-columns:1.25fr 1fr;gap:clamp(24px,5vw,72px);padding-top:clamp(36px,7vw,88px);padding-bottom:clamp(36px,6vw,72px);align-items:end}
.eyebrow{font:600 12px/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--mute);margin:0 0 18px}
h1{font:400 clamp(2.3rem,5.4vw,4.1rem)/1.02 var(--serif);letter-spacing:-.01em;margin:0 0 22px}
h1 em{font-style:italic;color:var(--ok)}
.lede{font-size:1.1rem;max-width:34em;color:var(--ink-2);margin:0}
.big{margin:0;font:400 clamp(6rem,17vw,12.5rem)/.82 var(--serif);letter-spacing:-.04em;color:var(--ink)}
.big small{font-size:.42em;letter-spacing:0;vertical-align:.95em;margin-left:.04em}
.big-cap{margin:14px 0 0;font:600 13px/1.5 var(--mono);color:var(--ink-2)}
.facts{display:grid;grid-template-columns:repeat(3,1fr);margin:30px 0 0;border-top:1px solid var(--ink)}
.facts div{padding:12px 12px 0 0}
.facts dt{font:600 11px/1.4 var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--mute)}
.facts dd{margin:4px 0 0;font:400 1.6rem/1.1 var(--serif)}
.facts dd b{font-weight:400;color:var(--ok)}
/* ruler: total vs budget */
.ruler{grid-column:1/-1;margin-top:30px}
.sm-key{background:var(--paper-2);font-size:14px;color:var(--ink-2)}
.sm-key h3{margin:0 0 10px;font:600 11px/1.4 var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--mute)}
.sm-key ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.sm-key i{display:inline-block;width:22px;height:5px;margin-right:8px;vertical-align:3px}
.sm-key .kd{width:0;height:13px;border-left:1.5px dashed var(--line);margin-left:10px;margin-right:20px;vertical-align:-2px}
.sm-key p{margin:14px 0 0;font:400 1.5rem/1.1 var(--serif);color:var(--ink)}
.ruler-track{position:relative;height:58px}
.ruler .bar{position:absolute;left:0;height:22px;border-radius:2px}
.ruler .bar.b0{top:0;background:repeating-linear-gradient(135deg,var(--over) 0 2px,var(--over-soft) 2px 7px);border:1px solid var(--over)}
.ruler .bar.b1{top:30px;background:var(--ok)}
.ruler .lim{position:absolute;top:-8px;bottom:-8px;border-left:2px dashed var(--line)}
.ruler .lim span{position:absolute;top:-22px;left:6px;font:600 11px/1 var(--mono);white-space:nowrap}
.ruler-legend{display:flex;flex-wrap:wrap;gap:6px 22px;margin:12px 0 0;padding:0;list-style:none;font:13px/1.4 var(--mono);color:var(--ink-2)}
.ruler-legend i{display:inline-block;width:14px;height:10px;margin-right:6px;vertical-align:-1px}
.k0{background:repeating-linear-gradient(135deg,var(--over) 0 2px,var(--over-soft) 2px 7px);border:1px solid var(--over)}
.k1{background:var(--ok)}
.kl{border-left:2px dashed var(--line);width:0!important;height:12px!important}
/* sections */
section{padding:clamp(48px,7vw,88px) 0;border-bottom:1px solid var(--rule)}
.sec-head{display:grid;grid-template-columns:120px 1fr;gap:20px;margin-bottom:34px}
.num{font:400 3.2rem/1 var(--serif);color:var(--mute)}
h2{font:400 clamp(1.8rem,3.4vw,2.6rem)/1.1 var(--serif);margin:0 0 10px;letter-spacing:-.01em}
.sec-head p{margin:0;max-width:40em;color:var(--ink-2)}
/* gauges */
.gauges{list-style:none;margin:0;padding:0}
.g-head,.g-row{display:grid;grid-template-columns:150px 1fr 150px;gap:18px;align-items:center}
.g-head{font:600 11px/1.4 var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--mute);padding-bottom:8px}
.g-row{padding:11px 0;border-top:1px solid var(--rule)}
.g-track{position:relative;height:26px;background:linear-gradient(90deg,transparent calc(var(--lim) - 1px),var(--line) calc(var(--lim) - 1px),var(--line) calc(var(--lim) + 1px),transparent calc(var(--lim) + 1px))}
.g-track::before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 calc(10% - 1px),rgba(17,26,43,.07) calc(10% - 1px) 10%)}
.g-before{position:absolute;left:0;top:2px;height:9px;background:var(--mute);opacity:.45;border-radius:1px}
.g-before.is-over{background:repeating-linear-gradient(135deg,var(--over) 0 2px,var(--over-soft) 2px 6px);opacity:1;outline:1px solid var(--over)}
.g-after{position:absolute;left:0;bottom:2px;height:12px;background:var(--ok);border-radius:1px}
.g-val{font:13px/1.3 var(--mono);text-align:right;color:var(--ink-2)}
.g-val s{color:var(--mute)}
.g-val b{font-size:15px;color:var(--ink)}
.g-axis{display:grid;grid-template-columns:150px 1fr 150px;gap:18px;font:11px/1 var(--mono);color:var(--mute);margin-top:6px}
.g-axis .ax{position:relative;height:14px}
.g-axis .ax span{position:absolute;transform:translateX(-50%)}
.g-axis .ax span.lim-l{color:var(--ink);font-weight:700}
/* small multiples */
.sms{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:1px;background:var(--rule);border:1px solid var(--rule)}
.sm{background:var(--card);padding:18px 18px 16px}
.sm header{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.sm h3{margin:0;font-size:15px;font-weight:600}
.tag{font:600 10.5px/1.2 var(--mono);text-transform:uppercase;letter-spacing:.05em;color:var(--mute);white-space:nowrap}
.tag-fixed{color:var(--over)}
.sm-big{font:400 2.7rem/1 var(--serif);margin:12px 0 14px}
.sm-big small{font-size:.5em}
.mm{margin-top:10px}
.mm-h{display:flex;justify-content:space-between;font:12px/1.3 var(--mono);color:var(--mute)}
.mm-v{color:var(--ink-2)}
.mm-v b{color:var(--ink)}
.mm-bars{position:relative;margin-top:5px;height:13px}
.mm-bars::after{content:"";position:absolute;left:var(--lim);top:-3px;bottom:-3px;border-left:1.5px dashed var(--line)}
.mm-bars i{position:absolute;left:0;height:5px;border-radius:1px}
.mm-bars .b0{top:0;background:var(--mute);opacity:.4}
.mm-bars .b0.is-over{background:var(--over);opacity:1}
.mm-bars .b1{bottom:0;background:var(--ok)}
.mm-bars .b1.is-over{background:var(--over)}
/* probe diagram */
.probe{display:grid;grid-template-columns:1fr 34px 1.25fr 34px 1.1fr;align-items:center}
.node{background:var(--card);border:1.5px solid var(--ink);padding:16px 18px;position:relative}
.node h3{margin:0 0 6px;font:600 11px/1.3 var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--mute)}
.node p{margin:0;font-size:15px}
.node.server{background:var(--ink);color:var(--paper)}
.node.server h3{color:#c9c2b2}
.node.server code{color:#fff}
.arrow{height:2px;background:var(--ink);position:relative}
.arrow::after{content:"";position:absolute;right:-1px;top:-5px;border:6px solid transparent;border-left:9px solid var(--ink);border-right:0}
.outs{display:grid;gap:8px}
.out{background:var(--card);border:1px solid var(--rule);border-left:4px solid var(--ok);padding:10px 14px;display:flex;justify-content:space-between;gap:12px;align-items:baseline}
.out span{font-size:14px;color:var(--ink-2)}
.out b{font:400 1.6rem/1 var(--serif)}
.out b small{font:12px var(--mono);color:var(--mute);margin-left:4px}
.probe-foot{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:34px}
.probe-foot p{margin:0;color:var(--ink-2)}
table{width:100%;border-collapse:collapse;font-size:14px;background:var(--card)}
caption{text-align:left;font:600 11px/1.4 var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--mute);padding:0 0 8px}
th,td{padding:8px 10px;border-bottom:1px solid var(--rule);text-align:right;white-space:nowrap}
th:first-child{text-align:left}
thead th{font:600 11px/1.3 var(--mono);text-transform:uppercase;letter-spacing:.04em;color:var(--mute);border-bottom:1.5px solid var(--ink)}
.scroll{overflow-x:auto;margin-top:34px}
/* timeline */
.tl{list-style:none;margin:0;padding:0;position:relative}
.tl::before{content:"";position:absolute;left:111px;top:8px;bottom:8px;width:2px;background:linear-gradient(var(--over) 0 52%,var(--ok) 62% 100%)}
.ev{display:grid;grid-template-columns:90px 44px 1fr;gap:0;padding:0 0 30px}
.ev time{font:600 13px/1.5 var(--mono);color:var(--mute);padding-top:3px}
.dot{width:20px;height:20px;border-radius:50%;margin:3px 0 0 12px;border:3px solid var(--paper);box-shadow:0 0 0 2px var(--over);background:var(--over);position:relative}
.ev.green .dot{box-shadow:0 0 0 2px var(--ok);background:var(--ok)}
.ev-body h3{margin:0;font:400 1.45rem/1.25 var(--serif)}
.ev-body p{margin:6px 0 0;color:var(--ink-2);max-width:44em}
.pill{display:inline-block;font:700 11px/1 var(--mono);text-transform:uppercase;letter-spacing:.06em;padding:5px 8px;border-radius:2px;margin-right:8px;vertical-align:3px}
.pill.red{background:var(--over);color:#fff}
.pill.green{background:var(--ok);color:#fff}
details{margin-top:8px}
summary{cursor:pointer;font:600 13px/1.5 var(--mono);color:var(--ink)}
details ul{margin:8px 0 0;padding-left:18px;font-size:13px;color:var(--ink-2)}
/* fixes ledger */
.ledger{display:grid;grid-template-columns:1fr 1fr 160px;border-top:1.5px solid var(--ink)}
.ledger>div{padding:14px 16px 14px 0;border-bottom:1px solid var(--rule);font-size:15px}
.ledger .lh{font:600 11px/1.4 var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--mute)}
.ledger .gain{font:400 1.25rem/1.2 var(--serif);text-align:right;padding-right:0}
.what-mob{display:none;color:var(--ink-2)}
/* install */
.install{background:var(--ink);color:var(--paper)}
.install .num{color:#9aa3b2}
.install h2{color:#fff}
.install .sec-head p{color:#d9d4c8}
.cmds{display:grid;gap:14px;counter-reset:s;margin:0;padding:0;list-style:none}
.cmd{display:grid;grid-template-columns:44px 1fr auto;gap:14px;align-items:center;border:1px solid #33405a;padding:14px 16px;counter-increment:s}
.cmd::before{content:counter(s);font:400 1.8rem/1 var(--serif);color:#9fd8b6}
.cmd p{margin:0 0 4px;font-size:14px;color:#d9d4c8}
.cmd pre{margin:0;font:14px/1.5 var(--mono);color:#fff;white-space:pre-wrap;word-break:break-word}
.copy{font:600 12px var(--mono);background:transparent;color:#fff;border:1px solid #5a6884;padding:9px 12px;min-height:36px;cursor:pointer}
.copy:hover{border-color:#9fd8b6;color:#9fd8b6}
.install a{color:#fff}
/* footer */
footer{padding:34px 0 48px;font:13px/1.6 var(--mono);color:var(--ink-2)}
footer .wrap{display:flex;flex-wrap:wrap;justify-content:space-between;gap:18px}
.weight b{font:400 1.4rem/1 var(--serif);color:var(--ink)}
@media (max-width:860px){
 .hero .wrap{grid-template-columns:1fr}
 .sec-head{grid-template-columns:1fr;gap:4px}
 .num{font-size:2.2rem}
 .probe{grid-template-columns:1fr}
 .arrow{width:2px;height:28px;margin:0 auto}
 .arrow::after{right:auto;left:-5px;top:auto;bottom:-1px;border:6px solid transparent;border-top:9px solid var(--ink);border-bottom:0}
 .probe-foot{grid-template-columns:1fr}
 .g-head,.g-row,.g-axis{grid-template-columns:1fr 118px}
 .g-head span:nth-child(2),.g-axis>span:first-child,.g-axis>span:last-child{display:none}
 .g-name{grid-column:1/-1}
 .g-track{grid-column:1}
 .ledger{grid-template-columns:1fr 84px}
 .ledger .lh:nth-child(2),.ledger .what{display:none}
 .what-mob{display:inline}
 .cmd{grid-template-columns:30px 1fr}
 .cmd .copy{grid-column:2;justify-self:start}
 .mast nav{display:none}
 .tl::before{left:9px}
 .ev{grid-template-columns:34px 1fr;grid-template-areas:"dot time" "dot body"}
 .ev time{grid-area:time;padding:0 0 4px}
 .dot{grid-area:dot;margin-left:0}
 .ev-body{grid-area:body}
}
@media (max-width:440px){.facts{grid-template-columns:1fr;}.facts div{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid var(--rule);padding:10px 0}}
"""

JS = """
document.querySelectorAll('.copy').forEach(function(b){b.addEventListener('click',function(){
 var t=b.parentNode.querySelector('pre').textContent;
 (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='Copié';},function(){b.textContent='Sélectionnez le texte';});
 setTimeout(function(){b.textContent='Copier';},1800);});});
"""

lim_pct = pct(BP["transferKB"])
ticks = "".join(f'<span style="left:{pct(v)}">{v}</span>' for v in range(0, int(SCALE), 200) if abs(v - BP["transferKB"]) > 60)
ticks += f'<span class="lim-l" style="left:{lim_pct}">{BP["transferKB"]}</span>'
TOT_LIM = BP["transferKB"] * len(pages)
TOT_SCALE = max(kb0, TOT_LIM) * 1.04
tp = lambda v: f"{100 * v / TOT_SCALE:.2f}%"

FIXES = [
    ("Les bandeaux de 44 px chargeaient la photo de 800 px", "Miniatures de 160 px", "/expositions", "668 → 224 Ko"),
    ("Une seule image de 800 px pour un cadre de 260 px", "srcset 560w / 800w et sizes", "/souvenirs, /salles", "676 → 382 Ko"),
    ("Le chargement différé natif prend toute la galerie sur téléphone", "Images chargées à un écran de distance", "/souvenirs", "382 → 253 Ko"),
    ("Une photo très détaillée pesait 68 Ko de plus", "Ré-encodée en qualité 0,7", "/salles", "297 → 283 Ko"),
    ("Fond de la fresque en 1 600 px sur tous les écrans", "Copie de 800 px pour les téléphones", "/fresque", "389 → 259 Ko"),
    ("Polices complètes (83 Ko pour la plus lourde)", "Réduites aux caractères utilisés, même aspect", "toutes", "149 → 129 Ko"),
]
ledger = "".join(f'<div><b>{e(a)}</b><br><span class="what-mob">{e(b)}</span></div><div class="what">{e(b)} <code>{e(c)}</code></div><div class="gain">{e(g)}</div>'
                 for a, b, c, g in FIXES)


def page(weight_html):
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EcoBudget · la sobriété qui reste · Le Musée Vivant mesuré</title>
<meta name="description" content="EcoBudget, skill Claude du défi GreenSkill : budget de ressources, mesure du vrai code, corrections, CI. Le Musée Vivant : −{gain} % de Ko, {n0} → {n1} dépassements.">
<meta name="color-scheme" content="light"><link rel="icon" href="data:,">
<style>{CSS}</style></head><body>
<a class="skip" href="#main">Aller au contenu</a>
<div class="mast"><div class="wrap"><span>EcoBudget · Défi GreenSkill · Équipe GRANDLINE</span>
<nav aria-label="Sections"><a href="#budget">Budget</a><a href="#pages">Pages</a><a href="#sonde">Sonde</a><a href="#ci">CI</a><a href="#installer">Installer</a></nav></div></div>
<main id="main">
<header class="hero"><div class="wrap">
  <div>
    <p class="eyebrow">Nuit de l’Info 2026 · Projet national : Le Musée Vivant</p>
    <h1>La sobriété <em>qui reste</em>.</h1>
    <p class="lede"><b>EcoBudget</b> est un skill Claude (<code>/greenskill-analyser</code>). Il fixe d’abord un budget de ressources, mesure le vrai code qui tourne, corrige ce qui dépasse, prouve le gain, puis garde le budget à chaque push.</p>
    <dl class="facts">
      <div><dt>Dépassements</dt><dd>{n0} → <b>{n1}</b></dd></div>
      <div><dt>gCO2e / visite*</dt><dd>{fr(c0, 2)} → <b>{fr(c1, 2)}</b></dd></div>
      <div><dt>SQL, cas N+1</dt><dd>{sql0} → <b>{sql1}</b></dd></div>
    </dl>
  </div>
  <div>
    <p class="big" aria-label="moins {gain} pour cent">−{gain}<small>%</small></p>
    <p class="big-cap">de données transférées sur les 7 pages du musée :<br>{kfmt(kb0)} → {kfmt(kb1)} Ko, mesuré dans Chromium</p>
  </div>
  <figure class="ruler" style="margin:0">
    <figcaption class="sr">Total des 7 pages : avant {kb0} Ko, au-dessus de la somme des budgets ({TOT_LIM} Ko) ; après {kb1} Ko, en dessous.</figcaption>
    <div class="ruler-track" aria-hidden="true">
      <span class="bar b0" style="width:{tp(kb0)}"></span><span class="bar b1" style="width:{tp(kb1)}"></span>
      <span class="lim" style="left:{tp(TOT_LIM)}"><span>budget 7 × {BP["transferKB"]} Ko</span></span>
    </div>
    <ul class="ruler-legend" aria-hidden="true"><li><i class="k0"></i>avant · {kfmt(kb0)} Ko</li><li><i class="k1"></i>après · {kfmt(kb1)} Ko</li><li><i class="kl"></i>budget · {kfmt(TOT_LIM)} Ko</li></ul>
  </figure>
</div></header>

<section id="budget"><div class="wrap">
  <div class="sec-head"><span class="num" aria-hidden="true">01</span><div><h2>Chaque page contre son budget</h2>
  <p>Le budget a été fixé <b>avant</b> de mesurer : {BP["transferKB"]} Ko, {BP["requests"]} requêtes, {BP["jsKB"]} Ko de JS et {BP["sqlPerVisit"]} requêtes SQL par page ; {fr(BCO2)} gCO2e par visite. La ligne pointillée est la limite de {BP["transferKB"]} Ko. Barre fine : avant (hachurée si elle dépassait). Barre pleine : après.</p></div></div>
  <div class="g-head" aria-hidden="true"><span>Page</span><span>Ko transférés (390 px, cache vide)</span><span style="text-align:right">avant · après</span></div>
  <ul class="gauges" style="--lim:{lim_pct}">{gauges}</ul>
  <div class="g-axis" aria-hidden="true"><span></span><span class="ax">{ticks}</span><span></span></div>
</div></section>

<section id="pages"><div class="wrap">
  <div class="sec-head"><span class="num" aria-hidden="true">02</span><div><h2>Avant → après, page par page</h2>
  <p>Trois mesures par page, même échelle de lecture : la ligne pointillée est le budget. Rouge : au-dessus. Vert : après correction. Le contenu, les images et les polices n’ont pas changé.</p></div></div>
  <div class="sms">{cards}<aside class="sm sm-key" aria-label="Légende"><h3>Lire une carte</h3><ul>
    <li><i style="background:var(--mute);opacity:.4"></i>avant, dans le budget</li>
    <li><i style="background:var(--over)"></i>au-dessus du budget</li>
    <li><i style="background:var(--ok)"></i>après correction</li>
    <li><i class="kd"></i>limite du budget</li></ul>
    <p>{len([1 for p, _ in pages if any(p[k] > l for k, _, l, _ in METRICS)])} pages sur {len(pages)} étaient hors budget. Toutes y sont.</p></aside></div>
</div></section>

<section id="sonde"><div class="wrap">
  <div class="sec-head"><span class="num" aria-hidden="true">03</span><div><h2>La sonde : ce qu’une requête coûte vraiment</h2>
  <p>La sonde est chargée dans le serveur par <code>NODE_OPTIONS=--import</code>, sans toucher au code. Elle rattache chaque requête SQL et chaque appel sortant à la requête HTTP qui l’a causé. Exemple réel :</p></div></div>
  <div class="probe">
    <div class="node"><h3>Requête HTTP</h3><p><code>{e(r0["name"])}</code></p></div>
    <div class="arrow" aria-hidden="true"></div>
    <div class="node server"><h3>Serveur Node + probe.mjs</h3><p><code>node:sqlite</code> et <code>fetch</code> enveloppés ; <code>AsyncLocalStorage</code> suit la requête</p></div>
    <div class="arrow" aria-hidden="true"></div>
    <div class="outs">
      <div class="out"><span>Requêtes SQL</span><b>{r0["sqlQueries"]}<small>≤ {BR["sqlQueries"]}</small></b></div>
      <div class="out"><span>Appels sortants</span><b>{r0["outgoingCalls"]}<small>= {BR["outgoingCalls"]}</small></b></div>
      <div class="out"><span>ms serveur (médiane)</span><b>{fr(r0["serverMs"])}<small>≤ {BR["serverMs"]}</small></b></div>
    </div>
  </div>
  <div class="probe-foot">
    <p><b>Le N+1 se voit tout seul.</b> Quand la même instruction revient dans une requête, la sonde la nomme : sur le cas de test, « 60 × <code>SELECT name FROM rooms WHERE id = ?</code> », soit {sql0} requêtes SQL. Après correction : {sql1}.</p>
    <p><b>Sur le musée, rien à corriger côté API.</b> Les {len(after["requests"])} requêtes mesurées font au plus {maxsql} requêtes SQL et {fr(maxms)} ms, sans appel sortant ni instruction répétée. Nous l’avons constaté, et nous n’y avons pas touché.</p>
  </div>
  <div class="scroll" role="region" aria-label="Tableau des requêtes de l’API, défilable" tabindex="0"><table><caption>Les {len(after["requests"])} requêtes de l’API du musée (médiane de 5 après un échauffement)</caption>
  <thead><tr><th scope="col">Requête</th><th scope="col">SQL</th><th scope="col">Sortants</th><th scope="col">ms</th><th scope="col">Ko</th><th scope="col">Répétées</th></tr></thead>
  <tbody>{rq_rows}</tbody></table></div>
</div></section>

<section id="ci"><div class="wrap">
  <div class="sec-head"><span class="num" aria-hidden="true">04</span><div><h2>Du rouge au vert, puis gardé</h2>
  <p>Le 4 décembre 2026 (heures UTC). Chaque étape est une mesure enregistrée dans <a href="{REPO}/tree/main/proofs/musee-vivant"><code>proofs/</code></a>.</p></div></div>
  <ol class="tl">
    <li class="ev"><time datetime="{before["measuredAt"]}">{hhmm(before)}</time><span class="dot" aria-hidden="true"></span><div class="ev-body">
      <h3><span class="pill red">Rouge</span>Première mesure : {n0} dépassements</h3>
      <p>Commit <code>df81dcc</code>. <code>check</code> sort avec le code 1 : 4 pages au-dessus de {BP["transferKB"]} Ko et de {fr(BCO2)} gCO2e.</p>
      <details><summary>Les {n0} dépassements</summary><ul>{overs}</ul></details></div></li>
    <li class="ev"><time datetime="{mid["measuredAt"]}">{hhmm(mid)}</time><span class="dot" aria-hidden="true"></span><div class="ev-body">
      <h3><span class="pill red">Rouge</span>Miniatures, srcset, fond, polices : {nmid} dépassements</h3>
      <p>Commit <code>a9bd210</code>. <code>/expositions</code> et <code>/fresque</code> passent. Les galeries restent trop lourdes sur téléphone.</p>
      <details><summary>Les {nmid} dépassements restants</summary><ul>{overs_mid}</ul></details></div></li>
    <li class="ev green"><time datetime="{after["measuredAt"]}">{hhmm(after)}</time><span class="dot" aria-hidden="true"></span><div class="ev-body">
      <h3><span class="pill green">Vert</span>Budget respecté : {n1} dépassement</h3>
      <p>Commit <code>f43b311</code> : images chargées à un écran de distance, une photo ré-encodée. <code>check</code> sort avec le code 0.</p></div></li>
    <li class="ev green"><time datetime="2026-12-04T03:33">03:33</time><span class="dot" aria-hidden="true"></span><div class="ev-body">
      <h3><span class="pill green">Vert</span>GitHub Actions confirme sur <code>main</code></h3>
      <p>Le job EcoBudget mesure de nouveau, sur la machine de GitHub : <a href="{CI_RUN}">voir le job réussi</a>. Désormais, tout push ou pull request qui dépasse le budget fait échouer le job, et le tableau est publié en commentaire de la pull request (<a href="{CI_ALL}">historique</a>).</p></div></li>
  </ol>
</div></section>

<section id="corrections"><div class="wrap">
  <div class="sec-head"><span class="num" aria-hidden="true">05</span><div><h2>Une correction par dépassement mesuré</h2>
  <p>Rien n’a été corrigé « au cas où » : chaque ligne vient d’une ressource que la mesure a désignée comme la plus lourde.</p></div></div>
  <div class="ledger"><div class="lh">Ce que la mesure a montré</div><div class="lh">Correction</div><div class="lh" style="text-align:right">Gain mesuré</div>{ledger}</div>
</div></section>

<section id="installer" class="install"><div class="wrap">
  <div class="sec-head"><span class="num" aria-hidden="true">06</span><div><h2>Installer en 30 s</h2>
  <p>Node 22 ou plus. Les pages sont mesurées si le projet a Playwright ; sinon, seules les requêtes HTTP le sont.</p></div></div>
  <ol class="cmds">
    <li class="cmd"><div><p>Récupérer et installer le skill</p><pre>git clone {REPO}
claude plugin install ./ecobudget</pre></div><button class="copy" type="button">Copier</button></li>
    <li class="cmd"><div><p>Dans Claude Code, à la racine de votre projet</p><pre>/greenskill-analyser</pre></div><button class="copy" type="button">Copier</button></li>
    <li class="cmd"><div><p>Ou sans Claude, puis dans la CI (<code>assets/ecobudget.yml</code>)</p><pre>node skills/greenskill-analyser/scripts/ecobudget.mjs check budget.json</pre></div><button class="copy" type="button">Copier</button></li>
  </ol>
  <p style="margin:26px 0 0;color:#d9d4c8">Ou simplement, dans Claude Code : « réduis la consommation de l’API des œuvres ». Code et rapport détaillé : <a href="{REPO}">github.com/Hashimi01/ecobudget</a> · <a href="{REPO}/blob/main/REPORT.md">REPORT.md</a> · projet mesuré : <a href="{MUSEE}">musee-vivant</a>.</p>
</div></section>
</main>
<footer><div class="wrap">
  <p class="weight" style="margin:0">Cette page : <b>{weight_html}</b> · un seul fichier HTML, aucune police, image ni script externe.</p>
  <p style="margin:0;max-width:40em">* gCO2e : <b>estimation</b>, modèle Sustainable Web Design v3 ({fr(KWH)} kWh/Go × {GRID} gCO2e/kWh), pas une mesure. Chiffres générés depuis <code>proofs/</code> par <code>docs/build.py</code>. Équipe GRANDLINE, licence MIT.</p>
</div></footer>
<script>{JS}</script>
</body></html>
"""


# Le poids affiché est celui du fichier final : on itère jusqu'à ce que le chiffre soit stable.
w = "0 Ko"
for _ in range(4):
    doc = page(w)
    size = len(doc.encode("utf-8"))
    g = size / 1e9 * KWH * GRID
    nw = f"{fr(size / 1024, 1)} Ko · {fr(g, 4)} gCO2e*"
    if nw == w:
        break
    w = nw
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8", newline="\n").write(doc)
print("ok", kb0, kb1, gain, n0, nmid, n1, sql0, sql1, w)
