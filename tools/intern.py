"""Sperre für interne Schnipsel im öffentlichen Repo.

Das Repo ist öffentlich, weil Instagram die Bilder über eine öffentliche URL
abholt. Hier gehört nur hin, was ohnehin gepostet wird, dazu die Werkzeuge.
Anlass: Prüfung aller Repos am 17.12.2026. Hier standen ein Link auf eine
private Claude-Session, Pfade in private Repos, Dateinamen vom Handy und ein
Entscheidungslog (Ja von Thomas, 17.12.2026).

Gesucht wird nach:
- Namen privater Repos und interner Projekte. Sie stehen nur als Hash in
  BEGRIFFE, damit dieses Repo die Namen nicht selbst nennt. Neuer Begriff:
  `python3 tools/intern.py --hash <begriff>` und den Wert in BEGRIFFE eintragen.
  Gezählt werden Wörter mit Bindestrich auch als Teil eines längeren Worts.
- Links auf Claude-Sessions, Artifacts, Chats und Projekte.
- Dateinamen vom Handy (IMG_1234) und lokale Pfade.
- Zugangsschlüssel (Meta, GitHub, Anthropic, Google).
- Finanzbegriffe und IBAN.

Eine Zeile, die die Sperre bewusst passieren soll, trägt `intern: ok`
(etwa Pfade zu Geschwister-Repos, die ein Werkzeug zum Laufen braucht).

Die Ausgabe nennt nur Datei, Zeile und Art, nie den Fund selbst: Die Logs der
Actions sind bei einem öffentlichen Repo öffentlich.

Aufruf aus dem Repo-Root:
    python3 tools/intern.py                      # alle Dateien im Repo
    python3 tools/intern.py plan/<ordner>/README.md caption.txt
    python3 tools/intern.py --hash <begriff>     # Hash für BEGRIFFE
Exit 1, sobald etwas gefunden ist. Tests: python3 tools/test_intern.py
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MARKE = 'intern: ok'
SELBST = {'tools/intern.py', 'tools/test_intern.py'}
BINAER = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.mp4', '.mov', '.m4a', '.mp3', '.wav', '.pdf', '.zip', '.ttf', '.otf', '.woff', '.woff2', '.ico'}

# Erste 16 Zeichen von sha256(begriff), Begriff klein geschrieben.
BEGRIFFE = {
    'bad7a0945398cf8e', '97075551a08ddb23', 'b0250e228dae6080', '444f25055128a339',
    '3a8d5d35873b5890', 'b7ef37b4e154c184', '435f08e4903e486d', '39a6d002064ce8ae',
    '565cc31fcee825a8', '503f9cf9589d78d8',
}

MUSTER = [
    ('Claude-Link', re.compile(r'claude\.ai/(?:code|artifact|chat|project|share)\b', re.I)),
    ('Dateiname vom Handy', re.compile(r'\bIMG_\d{3,5}\b')),
    ('Lokaler Pfad', re.compile(r'/home/user/|/Users/[A-Za-z]')),
    ('Zugangsschlüssel', re.compile(
        r'\bEAA[A-Za-z0-9]{40,}|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{20,}'
        r'|\bsk-ant-[A-Za-z0-9_-]{20,}|\bAIza[0-9A-Za-z_-]{35}')),
    ('Finanzen', re.compile(
        r'\b(?:Gründungszuschuss|Tagessatz|Stundensatz|Arbeitsagentur|Steuernummer|Kassensturz)\b'
        r'|\bDE\d{2}(?: ?\d{4}){4} ?\d{2}\b', re.I)),
]
WORT = re.compile(r'[a-z0-9äöüß]+(?:-[a-z0-9äöüß]+)*')


def schluessel(begriff):
    return hashlib.sha256(begriff.strip().lower().encode('utf-8')).hexdigest()[:16]


def _intern_wort(zeile, begriffe):
    for wort in WORT.findall(zeile.lower()):
        teile = wort.split('-')
        for i in range(len(teile)):
            for j in range(i + 1, len(teile) + 1):
                if schluessel('-'.join(teile[i:j])) in begriffe:
                    return True
    return False


def treffer(text, begriffe=None):
    """Liste von (zeilennummer, art) für einen Text."""
    begriffe = BEGRIFFE if begriffe is None else begriffe
    out = []
    for nr, zeile in enumerate(text.splitlines(), 1):
        if MARKE in zeile:
            continue
        if _intern_wort(zeile, begriffe):
            out.append((nr, 'Name eines privaten Repos oder internen Projekts'))
        for art, rx in MUSTER:
            if rx.search(zeile):
                out.append((nr, art))
    return out


def meldung(name, text):
    """Fehlertext für eine Datei oder Caption, None wenn sauber. Gleiche Form wie sprache.meldung."""
    t = treffer(text)
    if not t:
        return None
    return f'{name}: interner Inhalt, ' + ', '.join(f'Zeile {nr} {art}' for nr, art in t) + ' (tools/intern.py)'


def dateien():
    out = subprocess.run(['git', 'ls-files'], cwd=REPO, capture_output=True, text=True, check=True).stdout
    return [f for f in out.splitlines() if f not in SELBST and Path(f).suffix.lower() not in BINAER]


def pruefe(pfade):
    funde = []
    for f in pfade:
        p = Path(f) if Path(f).is_absolute() else REPO / f
        if not p.is_file():
            continue
        text = p.read_text(encoding='utf-8', errors='replace')
        funde += [(f, nr, art) for nr, art in treffer(text)]
    return funde


def main(args):
    if args[:1] == ['--hash']:
        for b in args[1:]:
            print(schluessel(b))
        return 0
    pfade = args or dateien()
    funde = pruefe(pfade)
    for f, nr, art in funde:
        print(f'{f}:{nr}: {art}')
    print(f'{len(pfade)} Dateien geprüft, {len(funde)} Funde.')
    return 1 if funde else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
