"""Regression cases for the regular Magazine draft gate, without CMS writes."""
from html import escape
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PACKAGE = Path(__file__).resolve().parents[1] / 'skills/scaling-editorial-publisher'
SCRIPT = PACKAGE / 'scripts/check_magazine_launch.py'
SEARCH = json.loads((PACKAGE / 'references/sidebar-search.json').read_text())
NOTICE = ('Dieser Beitrag dient der allgemeinen Information und gibt den Wissensstand zum angegebenen Veröffentlichungs- oder Aktualisierungsdatum wieder. '
          'Spätere Entwicklungen können die dargestellten Informationen verändern. Genannte Daten und Studien beziehen sich auf die jeweils ausgewiesenen Zeiträume; '
          'angekündigte Vorhaben sind von bereits geltenden Regelungen zu unterscheiden. Die Inhalte ersetzen keine individuelle Rechts-, Steuer- oder Finanzberatung.')
TABLE = """<div class="table-container scrollable margin-bottom-m palm-margin-bottom-l" role="region" aria-labelledby="t1" tabindex="0">
<table class="table table--small"><caption id="t1" class="font-body-medium-bold align-left">Einheit: Euro</caption>
<thead><tr><th class="table-header-cell table-cell align-left padding-left-none" scope="col">Stadt</th>
<th class="table-header-cell table-cell align-right" scope="col">Wert</th></tr></thead>
<tbody><tr class="table-row"><th scope="row" class="table-cell font-body-large-regular align-left padding-left-none">Berlin</th>
<td class="table-cell font-body-large-regular align-right">4.100</td></tr></tbody></table></div>"""


def cards(items):
    return '<ul>' + ''.join(
        f'<li><a href="{escape(url)}" class="lpb-editorial-ux-card__link"><img src="{escape(image)}" width="128" height="72" alt="" loading="lazy">'
        f'<div><h3>{escape(title)}</h3></div></a></li>' for url, image, title in items) + '</ul>'


def article(table=TABLE, variant='kaufen'):
    recs = [(f'/story-{i}', f'https://example.org/compact-{i}.webp', f'Story {i}') for i in range(3)]
    search = [(r['url'], r['image'], r['title']) for r in SEARCH[variant]]
    return f'''<div class="lpb-editorial-ux--article"><section class="lpb-editorial-article">
    <div class="lpb-editorial-article__body">{table}</div>
    <aside class="lpb-editorial-article__sources" role="note" aria-labelledby="n"><h2 id="n">Hinweis zu Stand und Einordnung</h2><p>{NOTICE}</p></aside>
    <aside class="lpb-editorial-article__sources"><h2>Quellen</h2><ul class="lpb-editorial-article__sources-list"><li>Quelle</li></ul></aside></section>
    <aside class="lpb-editorial-ux-article-layout__sidebar">
    <section class="lpb-editorial-ux-reading"><h2>Weiterlesen</h2>{cards(recs)}</section>
    <section class="lpb-editorial-ux-reading"><h2>{'Immobilien kaufen' if variant == 'kaufen' else 'Wohnung mieten'}</h2>{cards(search)}</section>
    </aside></div>'''


class Launch(unittest.TestCase):
    def run_check(self, html, expected=None, overviews=None, variant='kaufen', count=1):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'a.html').write_text(html, encoding='utf-8')
            cmd = [sys.executable, str(SCRIPT), '--html', str(root/'a.html'),
                   '--article-path', '/draft/', '--search', variant, '--table-count', str(count)]
            if expected is not None:
                (root/'e.html').write_text(expected, encoding='utf-8')
                cmd += ['--expected-html', str(root/'e.html')]
            if overviews is not None:
                for n, val in zip(('news', 'rubric'), overviews):
                    (root/f'{n}.html').write_text(val, encoding='utf-8')
                    cmd += [f'--{n}-html', str(root/f'{n}.html')]
            p = subprocess.run(cmd, capture_output=True, text=True)
            self.assertTrue(p.stdout, p.stderr)
            return p.returncode, json.loads(p.stdout)

    def test_valid_table_and_optional_table(self):
        for t in (TABLE, ''):
            for v in ('kaufen', 'mieten'):
                self.assertEqual(self.run_check(article(t, v), variant=v, count=int(bool(t)))[0], 0)

    def test_missing_notice_custom_table_and_missing_sidebar_fail(self):
        broken = article().replace(NOTICE, ' ').replace('table table--small', 'lpb-editorial-table').replace('>Weiterlesen<', '>Kein Weiterlesen<').replace('>Immobilien kaufen<', '>Keine Suche<')
        status, result = self.run_check(broken)
        self.assertNotEqual(status, 0)
        self.assertEqual(set(result['errors']), {'notice', 'table', 'reading', 'search'})

    def test_misaligned_first_cell_wrong_caption_reference_and_wrong_search_fail(self):
        for before, after in (('align-left padding-left-none', 'align-left'),
                              ('aria-labelledby="t1"', 'aria-labelledby="other"'),
                              ('immobilie-kaufen', 'wohnung-mieten'),
                              ('href="/story-2"', 'href="/story-0"'),
                              ('href="/story-0"', 'href="/draft"')):
            with self.subTest(before=before):
                self.assertNotEqual(self.run_check(article().replace(before, after, 1))[0], 0)

    def test_dropped_package_table_fails(self):
        self.assertIn('table', self.run_check(article(''))[1]['errors'])

    def test_notice_must_be_directly_before_sources(self):
        self.assertNotEqual(self.run_check(article().replace('</aside>\n    <aside class="lpb-editorial-article__sources">','</aside><p>Zwischenstück</p><aside class="lpb-editorial-article__sources">'))[0],0)

    def test_changed_table_cell_detected_on_readback(self):
        self.assertIn('readback', self.run_check(article().replace('4.100', '4.001'), article())[1]['errors'])

    def test_each_overview_needs_exactly_one_target(self):
        link = '<a href="/draft">Entwurf</a>'
        self.assertEqual(self.run_check(article(), overviews=(link, link))[0], 0)
        self.assertIn('rubric-placement', self.run_check(article(), overviews=(link, ''))[1]['errors'])
        self.assertIn('news-placement', self.run_check(article(), overviews=(link * 2, link))[1]['errors'])


if __name__ == '__main__':
    unittest.main()
