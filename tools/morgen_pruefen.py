"""Prüft neue Morgen-Posts vor der Freigabe (Skill morgen-posts-thefke).

Aufruf aus dem Repo-Root von wsc-public:
    python3 tools/morgen_pruefen.py <captions-ordner> slug1 slug2 ...

Erwartet zwei Geschwister-Repos neben diesem: WEB (Post-Dateien, books.json)
und VAULT (Buchnotizen), Pfade unten. Je Slug:
- Post-Datei WEB/tools/social/posts/<slug>.json: jedes Buch gelesen
  (hero, read, reading) mit Cover, wie lib.mjs es auswählt, keins doppelt,
  kein Em-Dash
- Caption <captions-ordner>/<slug>.md: ohne Hashtags und ohne Bio-Zeile
  (setzt plan_add.py), kein Em-Dash, keine Ausrufezeichen, englisch
  (tools/sprache.py), höchstens 2.100 Zeichen, jedes Zitat ab 40 Zeichen
  wörtlich in books.json oder im Vault
Ein Hook in Anführungszeichen (die Behauptung des Freundes) ist kein Buchzitat
und kann als „nicht wörtlich gefunden“ erscheinen. Dann von Hand prüfen.
Exit-Code 1, wenn ein Post Befunde hat.
"""
import glob
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sprache  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
WEB = REPO.parent / 'wsc-web'  # intern: ok, Werkzeug braucht den Pfad
VAULT = REPO.parent / 'wsc-library'  # intern: ok, Werkzeug braucht den Pfad
READ = {'hero', 'read', 'reading'}


def norm(s):
    s = unicodedata.normalize('NFKC', s)
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'),
                 ('—', '-'), ('–', '-'), ('…', '...')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip().lower()


def korpus(books):
    teile = []
    for b in books:
        for k in ('summary', 'topHighlights', 'coreLearnings', 'actionItems', 'description'):
            v = b.get(k)
            if isinstance(v, list):
                teile += [x if isinstance(x, str) else json.dumps(x, ensure_ascii=False) for x in v]
            elif isinstance(v, str):
                teile.append(v)
    for f in glob.glob(str(VAULT / '*.md')):
        teile.append(Path(f).read_text(encoding='utf-8'))
    return norm('\n'.join(teile))


def buch(books, prefix):
    hits = [b for b in books if b['title'].startswith(prefix) and b['status'] in READ and b.get('cover')]
    hits.sort(key=lambda b: (b['status'] != 'hero', len(b['title'])))
    return hits[0] if hits else None


def pruefe(slug, caps, books, text):
    fehler = []
    post = json.loads((WEB / 'tools/social/posts' / f'{slug}.json').read_text(encoding='utf-8'))
    titel = []
    for it in post['items']:
        b = buch(books, it['book'])
        if not b:
            fehler.append(f'Buch fehlt oder ungelesen: {it["book"]}')
            continue
        titel.append(b['title'])
    dup = sorted({t for t in titel if titel.count(t) > 1})
    if dup:
        fehler.append(f'doppelt: {dup}')
    if '—' in json.dumps(post, ensure_ascii=False):
        fehler.append('Em-Dash in der Post-Datei')
    cap = (caps / f'{slug}.md').read_text(encoding='utf-8')
    if '—' in cap:
        fehler.append('Em-Dash in der Caption')
    if '!' in cap:
        fehler.append('Ausrufezeichen in der Caption')
    if '#' in cap:
        fehler.append('Hashtag in der Caption (setzt plan_add.py)')
    if 'link in bio' in cap.lower():
        fehler.append('Bio-Zeile in der Caption (setzt plan_add.py)')
    m = sprache.meldung(slug, cap)
    if m:
        fehler.append(m)
    for q in re.findall(r'[“"]([^”"]{40,})[”"]', cap):
        if norm(q).rstrip('.') not in text:
            fehler.append(f'Zitat nicht wörtlich gefunden: {q[:70]}…')
    if len(cap) > 2100:
        fehler.append(f'Caption {len(cap)} Zeichen')
    return len(post['items']), fehler


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    caps = Path(sys.argv[1])
    books = json.loads((WEB / 'src/data/books.json').read_text(encoding='utf-8'))
    text = korpus(books)
    schlecht = 0
    for slug in sys.argv[2:]:
        n, fehler = pruefe(slug, caps, books, text)
        print(('OK   ' if not fehler else 'FEHL ') + f'{slug} ({n} Items)')
        for f in fehler:
            print('  ' + f)
        schlecht += bool(fehler)
    sys.exit(1 if schlecht else 0)


if __name__ == '__main__':
    main()
