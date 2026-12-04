CSS = """
@font-face { font-family: 'IS'; src: local('Instrument Serif'); }
:root {
  --ui-bg: #070b14; --ui-bg-2: #0c1424; --ui-surface: #121a2b; --ui-ink: #f3efe6; --ui-muted: #a3adbd;
  --ui-accent: #ffb46b; --ui-accent-ink: #1d1206; --ui-paper: #f4efe4; --ui-paper-ink: #1a1712;
  --ui-ok: #8fe0a8; --ui-warn: #ffd27a; --ui-danger: #ff9f8a;
  --ui-display: 'Instrument Serif', Georgia, serif; --ui-body: Inter, 'Segoe UI', system-ui, sans-serif;
  --ui-r-paper: 4px; --ui-r-card: 12px; --line: #ddd4c2; --soft: #6b6457;
}
@page { size: A4; margin: 11mm 0 14mm 0; } @page :first { margin-top: 0; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; background: #fff; color: var(--ui-paper-ink); font: 9.6pt/1.5 var(--ui-body); }
.cover { background: radial-gradient(120% 140% at 85% 0%, #16213a 0%, var(--ui-bg) 60%); color: var(--ui-ink); padding: 13mm 15mm 11mm; display: grid; grid-template-columns: 1fr auto; gap: 8mm; align-items: center; position: relative; }
.cover::after { content: ''; position: absolute; left: 15mm; right: 15mm; bottom: 0; height: 2px; background: linear-gradient(90deg, var(--ui-accent), transparent); }
.kicker { font: 600 7.6pt/1 var(--ui-body); letter-spacing: .14em; text-transform: uppercase; color: var(--ui-accent); margin: 0 0 3mm; display: flex; gap: 8px; align-items: center; }
.kicker .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--ui-accent); box-shadow: 0 0 10px var(--ui-accent); }
h1 { margin: 0; font: 400 30pt/1.02 var(--ui-display); letter-spacing: -.01em; }
h1 em { color: var(--ui-accent); }
.sub { margin: 3mm 0 0; color: var(--ui-muted); font-size: 9.4pt; max-width: 125mm; }
.team { margin-top: 4mm; display: flex; flex-wrap: wrap; gap: 6px; }
.pill { display: inline-flex; align-items: center; min-height: 18px; padding: 0 9px; border-radius: 999px; border: 1px solid rgba(160,215,245,.3); background: rgba(127,214,255,.08); color: var(--ui-ink); font: 600 7.4pt var(--ui-body); letter-spacing: .03em; }
.pill.acc { border-color: var(--ui-accent); color: var(--ui-accent); }
.qr { background: var(--ui-paper); border-radius: 10px; padding: 9px 9px 6px; width: 36mm; text-align: center; }
.qr svg { width: 100%; height: auto; display: block; }
.qr span { display: block; margin-top: 4px; font: 600 6.6pt/1.25 var(--ui-body); color: var(--ui-paper-ink); }
main { padding: 6mm 15mm 0; }
.lead { display: grid; grid-template-columns: 1.05fr 1fr; gap: 7mm; margin-bottom: 4mm; }
h2 { font: 400 15pt/1.1 var(--ui-display); margin: 5mm 0 2.5mm; display: flex; align-items: baseline; gap: 8px; break-after: avoid; }
h2 .n { font: 700 7.4pt var(--ui-body); color: var(--ui-accent-ink); background: var(--ui-accent); border-radius: 999px; padding: 2px 7px; position: relative; top: -2px; }
p { margin: 0 0 2mm; }
.links { margin: 0; padding: 0; list-style: none; display: grid; gap: 1.6mm; }
.links li { display: grid; grid-template-columns: 19mm 1fr; gap: 3mm; padding-bottom: 1.6mm; border-bottom: 1px solid var(--line); }
.links b { font-size: 7.6pt; letter-spacing: .08em; text-transform: uppercase; color: var(--soft); padding-top: 1px; }
.links span { font-size: 8.6pt; } .links a, .links code { color: #8a4a10; text-decoration: none; overflow-wrap: anywhere; font-weight: 600; } .links a { white-space: normal; }
code { font: 8.4pt/1.4 ui-monospace, Consolas, monospace; background: #f1e9da; border-radius: 3px; padding: 0 3px; }
.steps { margin: 0; padding: 0; list-style: none; counter-reset: s; display: grid; gap: 1.8mm; }
.steps li { counter-increment: s; display: grid; grid-template-columns: 7mm 1fr; gap: 2mm; align-items: start; }
.steps li::before { content: counter(s); width: 6mm; height: 6mm; border-radius: 50%; background: var(--ui-bg); color: var(--ui-accent); font: 700 8pt/6mm var(--ui-body); text-align: center; }
.card { background: var(--ui-paper); border-radius: var(--ui-r-card); padding: 4mm 5mm; }
table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 8.4pt; line-height: 1.42; margin: 0 0 3mm; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }
th { background: var(--ui-bg); color: var(--ui-ink); text-align: left; font: 600 7.2pt var(--ui-body); letter-spacing: .07em; text-transform: uppercase; padding: 2.2mm 2.6mm; }
td { padding: 2mm 2.6mm; vertical-align: top; border-top: 1px solid var(--line); }
tr { break-inside: avoid; }
tbody tr:nth-child(even) td { background: #faf5ea; }
td:first-child { font-weight: 600; }
.st { display: inline-block; padding: 1px 7px; border-radius: 999px; font: 700 7pt var(--ui-body); white-space: nowrap; }
.ok { background: #d9f3e1; color: #1d5c33; } .part { background: #fff0cf; color: #6e4a00; } .no { background: #ffe0d8; color: #7a2513; }
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; margin: 1mm 0 3mm; }
.stat { background: var(--ui-bg); color: var(--ui-ink); border-radius: var(--ui-r-card); padding: 3.2mm 3.6mm; break-inside: avoid; }
.stat b { display: block; font: 400 19pt/1 var(--ui-display); color: var(--ui-accent); }
.stat code { background: none; color: var(--ui-ink); padding: 0; font-size: 7.2pt; } .stat span { display: block; margin-top: 1.4mm; font-size: 7.4pt; line-height: 1.35; color: var(--ui-muted); }
figure { margin: 0 0 3mm; break-inside: avoid; }
figure img { width: 100%; display: block; border-radius: 8px; border: 1px solid #1d2740; }
figcaption { margin-top: 1.4mm; font-size: 7.6pt; color: var(--soft); }
.shots { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }
.shots.one { grid-template-columns: 1fr; }
.note { font-size: 7.8pt; color: var(--soft); border-left: 2px solid var(--ui-accent); padding-left: 3mm; margin: 2mm 0 3mm; }
.credit { margin-top: 4mm; font-size: 7.6pt; color: var(--soft); }
.brk { break-before: page; padding-top: 8mm; }
"""

# Polices du site (Instrument Serif + Inter), chargées au rendu.
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;600;700&display=block" rel="stylesheet">'

ST = {"ok": '<span class="st ok">Fait</span>', "part": '<span class="st part">Partiel</span>', "no": '<span class="st no">Manque</span>'}


def table(head, rows):
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


def stats(items):
    return '<div class="stats">' + "".join(f'<div class="stat"><b>{v}</b><span>{l}</span></div>' for v, l in items) + "</div>"


def shots(items, one=False):
    return f'<div class="shots{" one" if one else ""}">' + "".join(f'<figure><img src="{s}" alt=""><figcaption>{c}</figcaption></figure>' for s, c in items) + "</div>"


