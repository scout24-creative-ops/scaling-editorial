#!/usr/bin/env python3
"""Compute and optionally check the News teaser order. No CMS writes."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from check_magazine_launch import DOM, one

CONFIG = Path(__file__).resolve().parents[1] / "references/portal-config.json"
GROUPS = ("Immobilienmarkt", "Lifestyle")
ZONES = ("lead", "right", *GROUPS)
HOSTS = {"magazin.immobilienscout24.de", "magazin.sandbox-immobilienscout24.de"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def article_path(value, relative_only=False):
    u = urlsplit(value or "")
    require((not u.scheme and not u.netloc) or
            (not relative_only and u.scheme == "https" and u.netloc in HOSTS),
            f"Invalid article URL: {value}")
    require(not u.query and not u.fragment and
            re.fullmatch(r"/[a-z0-9][a-z0-9-]*(?:/[a-z0-9][a-z0-9-]*)*/?", u.path)
            and u.path.strip("/") not in {"magazine", "lifestyle", "immobilienmarkt"}
            and not u.path.startswith("/magazine/"), f"Invalid article path: {value}")
    return u.path.rstrip("/")


def read_news(html):
    doc = DOM(html).root
    home = one(doc.find("section", "lpb-editorial-ux--home"))
    require(home is not None, "Expected exactly one News section")
    hero = one(home.find(cls="lpb-editorial-ux-home-lead"))
    require(hero is not None, "Expected exactly one News hero")
    rail = one(hero.find(cls="lpb-editorial-ux-home-lead__recommendations"))
    sections = {g: one(x for x in home.find("section", "lpb-editorial-ux-section")
                       if x.attrs.get("aria-label") == g + " aktuell") for g in GROUPS}
    require(all(x is not None for x in sections.values()), "Missing or duplicate News category section")
    holders = {
        "lead": list(hero.find("article", "lpb-editorial-ux-card--home-lead")),
        "right": list(rail.find("article", "lpb-editorial-ux-card--compact")) if rail is not None else [],
        **{g: list(sections[g].find("article", "lpb-editorial-ux-card--card")) for g in GROUPS},
    }
    linked = {z: [] for z in ZONES}
    dates = {}
    seen_anchors = set()
    for zone, cards in holders.items():
        for card in cards:
            anchor = one(card.find("a", "lpb-editorial-ux-card__link"))
            if anchor is None:
                require(not list(card.find("a")), f"Card lacks exactly one canonical link: {zone}")
                require(card.attrs.get("aria-label") == "Layout-Platzhalter, kein Artikel"
                        and not list(card.find("time")), f"Unexpected unlinked card: {zone}")
                continue
            path = article_path(anchor.attrs.get("href"))
            require(path not in dates, f"Duplicate article: {path}")
            times = list(card.find("time"))
            require(len(times) <= 1, f"Multiple dates: {path}")
            dates[path] = times[0].attrs.get("datetime") if times else None
            linked[zone].append(path)
            seen_anchors.add(anchor)
    require(set(home.find("a", "lpb-editorial-ux-card__link")) == seen_anchors,
            "News article link outside the expected zones")
    require(len(holders["lead"]) == 1 and len(holders["right"]) <= 5, "Invalid hero or rail capacity")
    return linked, dates, len(holders["right"]), home.attrs.get("data-lpb-news-pinned-entry-id")


def plan_news(before_html, manifest, mapping):
    before, before_dates, capacity, pin = read_news(before_html)
    rows = manifest["articles"]
    new = article_path(manifest["new_path"], relative_only=True)
    records, ids = {}, set()
    for row in rows:
        path = article_path(row["path"], relative_only=True)
        entry_id, group, value = row["entry_id"], mapping.get(row["category"]), row.get("date")
        require(isinstance(entry_id, str) and re.fullmatch(r"[A-Za-z0-9_-]+", entry_id)
                and entry_id not in ids and path not in records, f"Invalid or duplicate article identity: {path}")
        require(group in GROUPS, f"Unknown category: {path}")
        require(value is None or (isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)),
                f"Expected an editorial ISO date or null: {path}")
        records[path] = (date.fromisoformat(value).toordinal() if value is not None else 0, group, entry_id)
        if path in before_dates and before_dates[path] is not None:
            require(before_dates[path] == value, f"Editorial date differs from existing News: {path}")
        ids.add(entry_id)
    require(new not in before_dates and set(records) == set(before_dates) | {new},
            "Manifest must contain exactly the existing articles and one new article")
    require(records[new][0] > 0, "New article needs an editorial publication date")
    previous = {p: i for i, p in enumerate(p for zone in ZONES for p in before[zone])}
    ordered = sorted(records, key=lambda p: (-records[p][0], previous.get(p, len(previous)), records[p][2]))
    if pin:
        lead = next((p for p in ordered if records[p][2] == pin), None)
        require(lead is not None, "Pinned article not verified in the manifest")
    else:
        lead = ordered[0]
    rest = [p for p in ordered if p != lead]
    right, lower = rest[:capacity], rest[capacity:]
    # Keep both represented categories below when possible, without replacing the lead.
    for group in GROUPS:
        if any(records[p][1] == group for p in lower):
            continue
        moved = next((p for p in reversed(right) if records[p][1] == group), None)
        if moved is None:
            continue
        right.remove(moved)
        lower.append(moved)
        other = [p for p in rest if p in lower and records[p][1] != group]
        if len(other) > 1:
            right.append(other[0])
            lower.remove(other[0])
    zones = {"lead": [lead], "right": [p for p in rest if p in right],
             **{g: [p for p in rest if p in lower and records[p][1] == g] for g in GROUPS}}
    return zones, {article_path(row["path"], relative_only=True): row.get("date") for row in rows}, capacity, pin


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-html", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--news-html", type=Path, help="Omit to print the placement plan only.")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        mapping = json.loads(CONFIG.read_text(encoding="utf-8"))["displayGroups"]
        wanted, dates, capacity, pin = plan_news(args.baseline_html.read_text(encoding="utf-8"), manifest, mapping)
        if args.news_html:
            actual, observed_dates, actual_capacity, actual_pin = read_news(args.news_html.read_text(encoding="utf-8"))
            require(wanted == actual, "News placement or order differs from plan")
            require(dates == observed_dates, "News editorial dates differ from manifest")
            require(actual_capacity <= capacity and actual_pin == pin, "News capacity expanded or editorial pin changed")
        print(json.dumps({"ok": True, "zones": wanted}, ensure_ascii=False))
        return 0
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
