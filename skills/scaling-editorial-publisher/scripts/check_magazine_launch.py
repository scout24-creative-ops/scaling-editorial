#!/usr/bin/env python3
"""Read-only preflight and readback for regular Magazine article drafts."""
import argparse
from dataclasses import dataclass, field
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

NOTICE_TITLE = 'Hinweis zu Stand und Einordnung'
NOTICE = ('Dieser Beitrag dient der allgemeinen Information und gibt den Wissensstand zum angegebenen Veröffentlichungs- oder Aktualisierungsdatum wieder. '
          'Spätere Entwicklungen können die dargestellten Informationen verändern. Genannte Daten und Studien beziehen sich auf die jeweils ausgewiesenen Zeiträume; '
          'angekündigte Vorhaben sind von bereits geltenden Regelungen zu unterscheiden. Die Inhalte ersetzen keine individuelle Rechts-, Steuer- oder Finanzberatung.')
PRESETS = Path(__file__).resolve().parents[1] / 'references/sidebar-search.json'
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
INERT = {'script', 'style', 'template', 'noscript'}
TABLE_WRAP = set('table-container scrollable margin-bottom-m palm-margin-bottom-l'.split())


@dataclass(eq=False)
class Node:
    tag: str
    attrs: dict = field(default_factory=dict)
    parent: object = None
    content: list = field(default_factory=list)

    @property
    def cls(self):
        return set((self.attrs.get('class') or '').split())

    def text(self):
        return ''.join(x if isinstance(x, str) else x.text() for x in self.content)

    def label(self):
        return ' '.join(self.text().split())

    def children(self, *tags):
        return [x for x in self.content if isinstance(x, Node) and (not tags or x.tag in tags)]

    def find(self, tag=None, cls=None):
        for x in self.children():
            if (not tag or x.tag == tag) and (not cls or cls in x.cls):
                yield x
            yield from x.find(tag, cls)


class DOM(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root = Node('document')
        self.stack = [self.root]
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        parent = self.stack[-1]
        node = Node(tag, dict(attrs), parent)
        if not any(n.tag in INERT or 'hidden' in n.attrs or n.attrs.get('aria-hidden') == 'true'
                   for n in self.stack + [node]):
            parent.content.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].content.append(data)


def normalize_path(href):
    if not href:
        return None
    u = urlsplit(href)
    if (u.scheme, u.netloc) not in {('', ''), ('https', 'magazin.sandbox-immobilienscout24.de')}:
        return None
    if u.query or u.fragment or not re.fullmatch(r'/[a-z0-9][a-z0-9-]*(?:/[a-z0-9][a-z0-9-]*)*/?', u.path):
        return None
    if u.path.strip('/') in {'immobilienmarkt', 'lifestyle', 'magazine'}:
        return None
    return u.path.rstrip('/')


def one(nodes):
    nodes = list(nodes)
    return nodes[0] if len(nodes) == 1 else None


def table_ok(t, doc):
    parent = t.parent
    cap = one(t.children('caption'))
    head = one(t.children('thead'))
    body = one(t.children('tbody'))
    if (not {'table', 'table--small'} <= t.cls or not TABLE_WRAP <= parent.cls
            or parent.children() != [t] or parent.attrs.get('role') != 'region'
            or parent.attrs.get('tabindex') != '0' or not cap or not head or not body
            or [n.tag for n in t.children()] != ['caption', 'thead', 'tbody']
            or not cap.label() or not {'font-body-medium-bold', 'align-left'} <= cap.cls
            or not cap.attrs.get('id') or parent.attrs.get('aria-labelledby') != cap.attrs['id']
            or sum(n.attrs.get('id') == cap.attrs['id'] for n in doc.find()) != 1):
        return False
    header = one(head.children('tr'))
    rows = body.children('tr')
    if not header or not rows or len(header.children()) < 2:
        return False
    cols = header.children()
    if any(c.tag != 'th' or c.attrs.get('scope') != 'col'
           or not {'table-header-cell', 'table-cell'} <= c.cls or not c.label() for c in cols):
        return False
    if not {'align-left', 'padding-left-none'} <= cols[0].cls or 'align-right' in cols[0].cls:
        return False
    if any('padding-left-none' in c.cls for c in cols[1:]):
        return False
    for row in rows:
        cells = row.children()
        if 'table-row' not in row.cls or len(cells) != len(cols):
            return False
        for i, (cell, col) in enumerate(zip(cells, cols)):
            if (cell.tag not in ('td', 'th') or (cell.tag == 'th' and cell.attrs.get('scope') != 'row')
                    or not {'table-cell', 'font-body-large-regular'} <= cell.cls
                    or ('padding-left-none' in cell.cls) != (i == 0)
                    or ('align-right' in cell.cls) != ('align-right' in col.cls)):
                return False
    return True


def card_list(block):
    lst = one(block.children('ul')) if block else None
    if not lst:
        return []
    cards = []
    for item in lst.children():
        anchor = one(item.children('a'))
        if (item.tag != 'li' or not anchor or item.children() != [anchor]
                or 'lpb-editorial-ux-card__link' not in anchor.cls):
            return []
        media = one(anchor.children('img'))
        copy = one(anchor.children('div'))
        heading = one(copy.children('h3')) if copy else None
        if not media or not heading or not heading.label() or [c.tag for c in anchor.children()] != ['img', 'div']:
            return []
        src = media.attrs.get('src') or ''
        url = urlsplit(src)
        if (url.scheme != 'https' or not url.netloc or not url.path.lower().endswith('.webp')
                or [media.attrs.get(k) for k in ('width', 'height', 'alt', 'loading')] != ['128','72','','lazy']):
            return []
        cards.append((anchor.attrs.get('href'), src, heading.label()))
    return cards


def inspect(html, path, variant, presets, table_count):
    doc = DOM(html).root
    art = one(doc.find(cls='lpb-editorial-article'))
    errors = []
    if not art:
        return ['article'], ()
    notes = [n for n in art.find('aside') if n.attrs.get('role') == 'note']
    notes = [n for n in notes if any(h.label() == NOTICE_TITLE for h in n.children('h2'))]
    note = one(notes)
    sources = one(x.parent for x in art.find(cls='lpb-editorial-article__sources-list')
                  if x.parent.tag == 'aside' and any(h.label() == 'Quellen' for h in x.parent.children('h2')))
    if not note or not sources or note.parent is not sources.parent:
        errors.append('notice')
    else:
        siblings = note.parent.children()
        title = one(note.children('h2'))
        para = one(note.children('p'))
        if (siblings.index(sources) != siblings.index(note) + 1 or not title or not para or para.label() != NOTICE
                or not title.attrs.get('id') or note.attrs.get('aria-labelledby') != title.attrs['id']
                or sum(n.attrs.get('id') == title.attrs['id'] for n in doc.find()) != 1):
            errors.append('notice')
    main = one(art.find(cls='lpb-editorial-article__body'))
    tables = list(art.find('table'))
    body_tables = set(main.find('table')) if main else set()
    if len(tables) != table_count or any(t not in body_tables or not table_ok(t, doc) for t in tables):
        errors.append('table')

    side = one(doc.find(cls='lpb-editorial-ux-article-layout__sidebar'))
    blocks = list(side.find('section', 'lpb-editorial-ux-reading')) if side else []
    titles = [(one(n.children('h2')).label() if one(n.children('h2')) else '') for n in blocks]
    reading = card_list(blocks[0]) if titles and titles[0] == 'Weiterlesen' else []
    rec_paths = [normalize_path(url) for url, _, _ in reading]
    if not (3 <= len(reading) <= 5 and all(rec_paths) and path not in rec_paths and len(set(rec_paths)) == len(rec_paths)):
        errors.append('reading')
    allowed_title = {'kaufen': {'Immobilie kaufen', 'Immobilien kaufen'}, 'mieten': {'Wohnung mieten'}}[variant]
    search = card_list(blocks[1]) if len(titles) == 2 and titles[1] in allowed_title else []
    expected = [(c['url'], c['image'], c['title']) for c in presets[variant]]
    if search != expected:
        errors.append('search')

    sig = (note.label() if note else '', [
        [(n.tag, n.label(), sorted(n.cls), n.attrs.get('scope')) for n in t.find() if n.tag in ('caption','th','td')]
        for t in tables], reading, search)
    return errors, sig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--expected-html', type=Path)
    parser.add_argument('--article-path', required=True)
    parser.add_argument('--search', required=True, choices=('kaufen','mieten'))
    parser.add_argument('--table-count', type=int, required=True, help='Count from the supplied Article Package, not the generated HTML.')
    parser.add_argument('--news-html', type=Path)
    parser.add_argument('--rubric-html', type=Path)
    args = parser.parse_args()
    path = normalize_path(args.article_path)
    if args.table_count < 0 or not path or bool(args.news_html) != bool(args.rubric_html):
        parser.error('Supply the exact Magazine article path and either both overview readbacks or neither.')
    presets = json.loads(PRESETS.read_text(encoding='utf-8'))
    errors, signature = inspect(args.html.read_text(encoding='utf-8'), path, args.search, presets, args.table_count)
    if args.expected_html:
        before_errors, before = inspect(args.expected_html.read_text(encoding='utf-8'), path, args.search, presets, args.table_count)
        if before_errors or signature != before:
            errors.append('readback')
    for kind, file in (('news', args.news_html), ('rubric', args.rubric_html)):
        if file:
            doc = DOM(file.read_text(encoding='utf-8')).root
            count = sum(normalize_path(a.attrs.get('href')) == path for a in doc.find('a'))
            if count != 1:
                errors.append(kind + '-placement')
    print(json.dumps({'ok': not errors, 'errors': errors}))
    return int(bool(errors))


if __name__ == '__main__':
    raise SystemExit(main())
