#!/usr/bin/env python3
"""Build data/stats.json for the video from the public Mielenosoitukset.fi API.

Usage: python3 scripts/analytics.py [year] [--details details.json]

The public API gives the events. View counts and organiser names are not in it,
so pass them in a file shaped like
    {"<demonstration id>": {"views": 12, "organizers": ["Name"]}}
Only organisations belong in it; never include private people.
Also writes julkaisuteksti.txt (the caption) from the same numbers.
"""
import argparse
import difflib
import json
import urllib.request
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://mielenosoitukset.fi/api/demonstrations"
SIMILARITY = 0.8
MONTHS = ["tammikuu", "helmikuu", "maaliskuu", "huhtikuu", "toukokuu", "kesäkuu",
          "heinäkuu", "elokuu", "syyskuu", "lokakuu", "marraskuu", "joulukuu"]


def fetch_events(year):
    events, page, pages = [], 1, 1
    while page <= pages:
        url = f"{API}?date_start={year}-01-01&date_end={year}-12-31&per_page=100&page={page}"
        request = urllib.request.Request(url, headers={"User-Agent": "mielenosoitukset-wrapped"})
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
        pages = data["total_pages"]
        events += data.get("results") or data.get("demonstrations") or []
        page += 1
    return [event for event in events if not event.get("cancelled")]


def dedupe(events):
    """Drop same-day, same-city events whose titles are nearly identical."""
    kept = []
    for event in events:
        title = (event.get("title") or "").strip().lower()
        twin = any(
            other["date"] == event["date"]
            and other.get("city") == event.get("city")
            and difflib.SequenceMatcher(None, title, other["title"].strip().lower()).ratio() >= SIMILARITY
            for other in kept
        )
        if not twin:
            kept.append(event)
    return kept


def build(year, details):
    raw = fetch_events(year)
    events = dedupe(raw)
    for event in events:
        extra = details.get(event["_id"], {})
        event["views"] = extra.get("views", 0)
        event["organizers"] = extra.get("organizers", [])

    months = Counter(e["date"][:7] for e in events)
    cities = Counter(e["city"] for e in events if e.get("city"))
    organisers = Counter(name for e in events for name in set(e["organizers"]))
    ranked = sorted(events, key=lambda e: e["views"], reverse=True)
    month = months.most_common(1)[0]
    best = organisers.most_common(1)[0] if organisers else ("-", 0)
    tied = sorted(name for name, count in organisers.items() if count == best[1]) or [best[0]]
    return {
        "meta": {"year": year, "generated_at": datetime.now(timezone.utc).isoformat(),
                 "deduped_events": len(events), "raw_demo_documents": len(raw)},
        "totals": {"demonstrations": len(events), "cities": len(cities)},
        "top_month": {"month": month[0], "count": month[1]},
        "months": [months.get(f"{year}-{number:02d}", 0) for number in range(1, 13)],
        "top_cities": [{"city": c, "count": n} for c, n in cities.most_common(10)],
        "top_organizations": {"by_demo_count": {"name": " & ".join(tied), "count": best[1]}},
        "top_demos_by_views": [{k: e.get(k) for k in ("title", "date", "city", "views")} for e in ranked[:10]],
    }


def caption(stats, settings):
    year = stats["meta"]["year"]
    city = stats["top_cities"][0]
    month = stats["top_month"]
    demo = stats["top_demos_by_views"][0]
    organiser = stats["top_organizations"]["by_demo_count"]
    names = organiser["name"].split(" & ")
    title = demo["title"].strip()
    title = title.capitalize() if title.isupper() else title
    day = date.fromisoformat(demo["date"])
    inessive = MONTHS[int(month["month"][5:7]) - 1].replace("kuu", "kuussa")
    organised = (f"Eniten mielenosoituksia järjestivät {' ja '.join(names)}, {organiser['count']} kumpikin."
                 if len(names) > 1 else
                 f"Eniten mielenosoituksia järjesti {names[0]}, yhteensä {organiser['count']}.")
    lines = [
        f"Millainen oli vuosi {year}?", "",
        f"Meille ilmoitettiin {stats['totals']['demonstrations']} mielenosoitusta "
        f"{stats['totals']['cities']} paikkakunnalta. {city['city']} oli selvä ykkönen: {city['count']} mielenosoitusta. "
        f"Vilkkainta oli {inessive}.", "",
        f"Sivustolla katsotuin oli {title}, {demo['city']} {day.day}.{day.month}. {organised}", "",
        "Kiitos, kun järjestit, osallistuit tai kerroit meille tapahtumasta. Hyvää uutta vuotta!",
    ]
    fundraiser = settings["fundraiser"]
    if fundraiser["show"]:
        lines += ["", f"Pienkeräys on auki {fundraiser['openUntil']} asti: {fundraiser['url']}",
                  "MobilePay 9697CK", "Tilisiirto FI46 5723 0221 4975 19, BIC OKOYFIHH", "",
                  ". ".join(fundraiser["legal"]) + "."]
    lines += ["", "#mielenosoitukset #vuosikooste #mielenosoitusvapaus"]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("year", nargs="?", type=int, default=date.today().year)
    parser.add_argument("--details", type=Path, help="views and organisation names per demonstration id")
    args = parser.parse_args()
    details = json.loads(args.details.read_text()) if args.details else {}
    stats = build(args.year, details)
    settings = json.loads((ROOT / "data" / "settings.json").read_text())
    (ROOT / "data" / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n")
    (ROOT / "julkaisuteksti.txt").write_text(caption(stats, settings))
    print(json.dumps(stats["totals"]), stats["top_month"], stats["top_organizations"])


if __name__ == "__main__":
    main()
