import importlib.util
import pathlib
import unittest

PATH = pathlib.Path(__file__).resolve().parents[1] / 'skills/scaling-editorial-publisher/scripts/resolve_magazine_article_route.py'
spec = importlib.util.spec_from_file_location('resolve_magazine_article_route', PATH)
routes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(routes)


class MagazineRoutesTest(unittest.TestCase):
    def test_all_seven_editorial_categories_map_to_two_visible_sections(self):
        for category in ('Immobilienmarkt', 'Mieten', 'Kaufen & Verkaufen', 'Finanzen',
                         'Recht & Politik', 'Wohnen & Architektur', 'Lifestyle'):
            with self.subTest(category=category):
                section = 'lifestyle' if category == 'Lifestyle' else 'immobilienmarkt'
                other = 'immobilienmarkt' if section == 'lifestyle' else 'lifestyle'
                result = routes.resolve(category, 'mein-artikel-2026')
                self.assertEqual(result['create_slug'], f'/magazine/{section}/mein-artikel-2026')
                self.assertEqual(result['lookup_slugs'], [result['create_slug'],
                    '/magazine/mein-artikel-2026', f'/magazine/{other}/mein-artikel-2026'])

    def test_accepts_single_segment_in_older_package(self):
        self.assertEqual(routes.resolve('Mieten', '/mein-artikel/'),
                         routes.resolve('Mieten', 'mein-artikel'))

    def test_rejects_bad_slugs_and_unknown_category(self):
        for slug in ('', 'Miete', 'https://magazine.example/artikel', 'immobilienmarkt/artikel',
                     '/magazine/artikel', '//artikel//', 'foo--bar', 'foo?test=1', '%2f', '..'):
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                routes.resolve('Mieten', slug)
        for category in ('News', '', 'Wohnen'):
            with self.subTest(category=category), self.assertRaises(ValueError):
                routes.resolve(category, 'artikel')

    def test_preflight_is_fail_closed(self):
        paths = routes.resolve('Mieten', 'artikel')['lookup_slugs']
        missing = dict.fromkeys(paths, 'not-found')
        self.assertEqual(routes.assess(paths, missing), 'create-candidate')
        for path in paths:
            self.assertEqual(routes.assess(paths, missing | {path: 'found'}), 'stop-existing')
            self.assertEqual(routes.assess(paths, missing | {path: 'unverified'}), 'stop-unverified')
        self.assertEqual(routes.assess(paths, {}), 'stop-unverified')
        self.assertEqual(routes.assess(paths, missing | {'/wrong': 'not-found'}), 'stop-unverified')
