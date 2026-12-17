"""Tests für tools/intern.py, ohne Netz und ohne Pakete.

Aufruf aus dem Repo-Root: python3 tools/test_intern.py
Echte Namen privater Repos stehen hier nicht: Die Tests nutzen einen eigenen Begriff.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import intern  # noqa: E402

TEST = {intern.schluessel('geheim-repo')}

ENGLISCH = '''30 excuses.
30 books.

Most of us use at least one.
Each one has a book that takes it apart.

Books from this post: link in bio.

#books #bookstagram #bookrecommendations'''


def arten(text, begriffe=TEST):
    return [art for _, art in intern.treffer(text, begriffe)]


class Begriffe(unittest.TestCase):
    def test_name_im_pfad(self):
        self.assertEqual(arten('Quelle: `geheim-repo/content/posts/`'), ['Name eines privaten Repos oder internen Projekts'])

    def test_gross_geschrieben(self):
        self.assertTrue(arten('Formate aus dem Geheim-Repo'))

    def test_teil_eines_laengeren_worts(self):
        self.assertTrue(arten('siehe geheim-repo-alt und mehr'))

    def test_ohne_bindestrich_kein_fund(self):
        self.assertEqual(arten('ein geheim repo'), [])
        self.assertEqual(arten('geheimrepo'), [])

    def test_hashes_sind_16_zeichen_hex(self):
        for h in intern.BEGRIFFE:
            self.assertRegex(h, r'^[0-9a-f]{16}$')

    def test_hash_befehl(self):
        self.assertEqual(intern.schluessel(' Geheim-Repo '), intern.schluessel('geheim-repo'))


class Muster(unittest.TestCase):
    def test_claude_link(self):
        self.assertIn('Claude-Link', arten('Session https://claude.ai/code/session_' + 'x' * 12))
        self.assertIn('Claude-Link', arten('Seite https://claude.ai/artifact/' + 'y' * 10))

    def test_claude_ohne_link_kein_fund(self):
        self.assertEqual(arten('Built with Claude. Ask claude.ai anything.'), [])

    def test_handy_datei(self):
        self.assertIn('Dateiname vom Handy', arten('Reel aus IMG_3001'))
        self.assertEqual(arten('IMG und 3001 getrennt'), [])

    def test_lokaler_pfad(self):
        self.assertIn('Lokaler Pfad', arten('liegt unter /home/user/irgendwas'))

    def test_schluessel(self):
        self.assertIn('Zugangsschlüssel', arten('token EAA' + 'b1' * 30))
        self.assertIn('Zugangsschlüssel', arten('ghp_' + 'a' * 36))

    def test_finanzen(self):
        self.assertIn('Finanzen', arten('Der Tagessatz liegt bei'))
        self.assertIn('Finanzen', arten('IBAN DE12 3456 7890 1234 5678 90'))

    def test_marke_laesst_zeile_durch(self):
        self.assertEqual(arten("WEB = REPO.parent / 'geheim-repo'  # intern: ok"), [])


class Captions(unittest.TestCase):
    def test_englische_caption_sauber(self):
        self.assertIsNone(intern.meldung('caption.txt', ENGLISCH))

    def test_meldung_nennt_zeile_nicht_den_fund(self):
        m = intern.meldung('README.md', 'Zeile eins\nIMG_1234 hier')
        self.assertIn('Zeile 2', m)
        self.assertNotIn('IMG_1234', m)


class Bestand(unittest.TestCase):
    def test_repo_ist_sauber(self):
        funde = intern.pruefe(intern.dateien())
        self.assertEqual(funde, [], '\n'.join(f'{f}:{nr}: {art}' for f, nr, art in funde))


if __name__ == '__main__':
    unittest.main(verbosity=1)
