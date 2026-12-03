"""Regression coverage for the Publisher's centrally styled Magazine elements."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

PUB = Path(__file__).resolve().parents[1] / 'skills/scaling-editorial-publisher'


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class MagazineBridgeTemplates(unittest.TestCase):
    def test_scoped_template_elements_leave_presentation_to_bridge(self):
        parser = Tags()
        parser.feed((PUB / 'references/component-library.html').read_text())
        expected = {
            'lpb-editorial-article__subline': 3,
            'lpb-editorial-ux-compact__image': 10,
            'lpb-editorial-ux-reading__image': 6,
            'lpb-editorial-ux-plus__image': 3,
        }
        for name, count in expected.items():
            elements = [attrs for _, attrs in parser.tags if name in attrs.get('class', '').split()]
            self.assertEqual(len(elements), count, name)
            self.assertTrue(all('style' not in e for e in elements), name)
            if name in ('lpb-editorial-ux-compact__image', 'lpb-editorial-ux-reading__image'):
                self.assertTrue(all((e.get('width'), e.get('height')) == ('128', '72') for e in elements))
        self.assertNotIn('aspect-ratio:16/9!important;', (PUB / 'references/component-library.html').read_text())
        props = [attrs for _, attrs in parser.tags if 'lpb-editorial-ux-property__image' in attrs.get('class', '').split()]
        self.assertTrue(props)
        self.assertTrue(all(e.get('style') == 'flex-basis:128px;width:128px;height:72px;' for e in props))

    def test_current_instructions_do_not_restore_inline_rules(self):
        for path in ('SKILL.md', 'references/portal-ux.md', 'references/news-selection.md', 'references/image-roles.md'):
            source = (PUB / path).read_text()
            self.assertNotIn('font-size:20px!important', source, path)
            self.assertNotIn('aspect-ratio:16/9!important;', source, path)
