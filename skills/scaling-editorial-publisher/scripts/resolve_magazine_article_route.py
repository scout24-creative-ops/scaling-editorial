#!/usr/bin/env python3
"""Resolve candidate Magazine paths; never contact or change the CMS."""
import argparse
import json
from pathlib import Path
import re

CONFIG = Path(__file__).resolve().parents[1] / 'references' / 'portal-config.json'
LEAF = re.compile(r'/?([a-z0-9]+(?:-[a-z0-9]+)*)/?', re.ASCII)


def resolve(category, proposal):
    """Return one create path and every same-leaf path to check first."""
    cfg = json.loads(CONFIG.read_text(encoding='utf-8'))
    match = LEAF.fullmatch(proposal.strip())
    if not match:
        raise ValueError('Expected a single lowercase hyphenated article slug, not a path or URL.')
    site = cfg['sites']['magazine']
    group = cfg['displayGroups'].get(category)
    targets = site['placementTargets']
    if not group or group not in targets:
        raise ValueError('Editorial category does not map to a visible Magazine section.')
    leaf = match[1]
    create = f"{targets[group]['slug']}/{leaf}"
    flat = f"{site['internalSlugPrefix']}/{leaf}"
    alternatives = [f"{target['slug']}/{leaf}" for name, target in targets.items()
                    if name != group]
    return {'create_slug': create, 'lookup_slugs': [create, flat, *alternatives]}


def assess(paths, results):
    """Require one explicit normalized result per candidate; any hit blocks create."""
    if set(paths) != set(results):
        return 'stop-unverified'
    if any(results[p] == 'found' for p in paths):
        return 'stop-existing'
    if any(results[p] != 'not-found' for p in paths):
        return 'stop-unverified'
    return 'create-candidate'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--category', required=True)
    parser.add_argument('--slug', required=True)
    parser.add_argument('--lookup-results', type=Path,
                        help='Optional JSON mapping of exact paths to manually verified statuses.')
    args = parser.parse_args()
    try:
        result = resolve(args.category, args.slug)
        if args.lookup_results:
            statuses = json.loads(args.lookup_results.read_text(encoding='utf-8'))
            if not isinstance(statuses, dict):
                raise ValueError('Lookup results must be a JSON object.')
            result['decision'] = assess(result['lookup_slugs'], statuses)
    except (OSError, ValueError, KeyError) as err:
        parser.exit(2, f'{err}\n')
    print(json.dumps(result, ensure_ascii=False))
    return 1 if result.get('decision', '').startswith('stop-') else 0


if __name__ == '__main__':
    raise SystemExit(main())
