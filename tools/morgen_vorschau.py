"""Baut die Vorschau-Seite neuer Morgen-Posts zur Freigabe (Skill morgen-posts-thefke in thomas-hefke-os).
Aufruf aus dem Repo-Root: python3 tools/morgen_vorschau.py <spec.json> <ausgabe.html>

spec.json ist dieselbe Datei wie für tools/plan_add.py, je Eintrag zusätzlich
"muster_label" (Anzeige des Musters) und "zeit" (Uhrzeit aus queue_plan.ZEITEN).
Die Slides werden auf 432 x 540 verkleinert und als data-URI eingebettet,
26 Posts ergeben rund 6 MB. Die Seite wird als privates Artifact veröffentlicht,
nie ins Repo: wsc-public ist öffentlich."""
import base64, html, io, json, sys, datetime as dt
from pathlib import Path
from PIL import Image

spec = json.load(open(sys.argv[1]))
muster = json.load(open(Path(__file__).resolve().parent.parent / 'plan' / 'muster.json'))['muster']
DOW = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']


def thumb(p):
    im = Image.open(p).convert('RGB')
    im.thumbnail((432, 540))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=72)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


cards = []
for s in spec:
    d = dt.date.fromisoformat(s['date'])
    slides = sorted(Path(s['src']).glob('*.png'))
    cap = Path(s['caption']).read_text(encoding='utf-8').strip()
    imgs = ''.join(f'<img src="{thumb(p)}" alt="Slide {i + 1}" loading="lazy">' for i, p in enumerate(slides))
    cards.append(f'''<article class="post" id="p-{s['slug']}">
<header><span class="day">{DOW[d.weekday()]} {d:%d.%m.}</span><span class="time">{s['zeit']} Uhr</span><span class="chip">{html.escape(s['muster_label'])}</span></header>
<h2>{html.escape(s['title'])}</h2>
<p class="meta">{len(slides)} Slides · Slug <code>{s['slug']}</code></p>
<div class="strip">{imgs}</div>
<details><summary>Caption</summary><pre>{html.escape(cap)}

Books from this post: link in bio.

#bookstagram #bookrecommendations #books</pre></details>
</article>''')

zaehl = {}
for s in spec:
    zaehl[s['muster_label']] = zaehl.get(s['muster_label'], 0) + 1
mix = ' · '.join(f'{k} {v}' for k, v in zaehl.items())

page = f'''<title>Morgen-Posts @thefke</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@500;700&display=swap">
<style>
/* Layout: eine Spalte, je Tag ein Block mit Slide-Streifen zum Wischen. Design-System Thomas Hefke, nur hell. */
:root {{
  --bg: #f9f9f9; --surface: #ffffff; --fg: #1a1a1a; --muted: #5c5c5c; --line: #e2e2e2; --accent: #b7102a;
  --display: "Space Grotesk", "Helvetica Neue", Arial, sans-serif;
  --body: "Inter", "Helvetica Neue", Arial, sans-serif;
  color-scheme: light;
}}
body {{ background: var(--bg); color: var(--fg); font: 16px/1.5 var(--body); }}
main {{ max-width: 760px; margin: 0 auto; padding-block: 24px 64px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); display: grid; gap: 20px; }}
.label {{ font: 600 12px/1.2 var(--body); letter-spacing: .12em; text-transform: uppercase; color: var(--accent); }}
h1 {{ font: 700 clamp(28px, 6vw, 40px)/1.1 var(--display); margin: 6px 0 10px; text-wrap: balance; }}
.intro p {{ margin: 0 0 8px; max-width: 65ch; color: var(--muted); }}
.post {{ background: var(--surface); border: 1px solid var(--line); padding: 16px; display: grid; gap: 10px; min-width: 0; }}
.post header {{ display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: baseline; }}
.day {{ font: 700 18px var(--display); }}
.time {{ color: var(--muted); font-variant-numeric: tabular-nums; }}
.chip {{ font: 600 11px/1 var(--body); letter-spacing: .1em; text-transform: uppercase; border: 1px solid var(--line); padding: 5px 7px; color: var(--muted); }}
h2 {{ font: 700 21px/1.2 var(--display); margin: 0; text-wrap: balance; }}
.meta {{ margin: 0; color: var(--muted); font-size: 14px; }}
code {{ font-size: 13px; }}
.strip {{ display: flex; gap: 8px; overflow-x: auto; scroll-snap-type: x mandatory; padding-bottom: 6px; }}
.strip img {{ width: min(72vw, 288px); max-width: 100%; aspect-ratio: 4 / 5; flex: none; scroll-snap-align: start; border: 1px solid var(--line); background: var(--bg); }}
details summary {{ cursor: pointer; font-weight: 600; color: var(--accent); }}
details summary:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
pre {{ white-space: pre-wrap; font: 15px/1.5 var(--body); margin: 10px 0 0; background: var(--bg); padding: 12px; border: 1px solid var(--line); }}
</style>
<main>
<section class="intro">
<div class="label">Früh-Slot automatisch</div>
<h1>Morgen-Posts @thefke ab 14.12.</h1>
<p>{len(spec)} Karussells vom {dt.date.fromisoformat(spec[0]['date']):%d.%m.} bis {dt.date.fromisoformat(spec[-1]['date']):%d.%m.%Y}, je eins am Morgen, ohne Musik. Muster: {mix}.</p>
<p>Wischen zeigt alle Slides. Mit deinem Ja kommen sie in die Queue und posten sich selbst.</p>
</section>
{''.join(cards)}
</main>'''
Path(sys.argv[2]).write_text(page, encoding='utf-8')
print(sys.argv[2], round(len(page) / 1e6, 2), 'MB')
