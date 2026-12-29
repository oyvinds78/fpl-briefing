#!/usr/bin/env python3
"""
FPL Briefing — oppdateringsskript.

Henter data fra FPL API, analyserer, og genererer statisk HTML-side.
Output i docs/ for GitHub Pages.

Bruk:
    python update.py                    # full oppdatering
    python update.py --bust-cache       # tøm cache først
    python update.py --gw 28            # spesifiser GW
    python update.py --mock             # offline test
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.fpl_api import FPLAPI
from src.analysis import (
    build_team_map,
    chips_planner,
    fixture_heatmap,
    gw_overview,
    injuries,
    my_team,
    news_digest,
    form_trends,
    recommendations,
    suspensions,
)
from src.renderer import render_page


def main() -> None:
    parser = argparse.ArgumentParser(description="FPL Briefing — generer GW-side")
    parser.add_argument("--bust-cache", action="store_true", help="Tøm cache")
    parser.add_argument("--gw", type=int, help="Spesifikk GW")
    parser.add_argument("--mock", action="store_true", help="Bruk mockdata")
    args = parser.parse_args()

    config_path = BASE_DIR / "config.json"
    if not config_path.exists():
        print("❌ config.json ikke funnet.")
        sys.exit(1)
    with open(config_path) as f:
        config = json.load(f)

    team_id = config.get("team_id")
    print(f"📊 FPL Briefing — oppdatering")
    print(f"   Team ID: {team_id or 'ikke satt'}")
    if args.mock:
        print("   🎭 Modus: MOCKDATA")

    api = FPLAPI(cache_ttl=300)
    if args.bust_cache:
        api.bust_cache()
        time.sleep(1)

    if args.mock:
        from src.mock_data import generate_all
        generate_all()

    bootstrap = api.bootstrap()
    if not bootstrap.get("elements"):
        print("❌ Ingen data. Prøv --mock.")
        sys.exit(1)
    print(f"   ✅ {len(bootstrap['elements'])} spillere, {len(bootstrap['teams'])} lag")

    fixtures = api.fixtures()
    print(f"   ✅ {len(fixtures)} kamper")
    build_team_map(bootstrap)

    events = bootstrap["events"]
    current_gw = args.gw
    if not current_gw:
        for e in events:
            if e["is_current"]:
                current_gw = e["id"]; break
        if not current_gw:
            for e in events:
                if e["is_next"]:
                    current_gw = e["id"] - 1; break
    if not current_gw:
        current_gw = events[-1]["id"] if events else 1

    next_gw_obj = next((e for e in events if e["id"] == current_gw + 1), None)
    target_gw = current_gw + 1 if next_gw_obj else current_gw
    print(f"   🎯 GW: {target_gw}")

    picks = None
    if team_id:
        try:
            team_data = api.entry(team_id)
            picks_gw = current_gw if not events[current_gw - 1].get("finished") else current_gw + 1
            picks_data = api.entry_event_picks(team_id, picks_gw)
            picks = picks_data.get("picks", [])
            print(f"   ✅ {len(picks)} spillere (GW {picks_gw}) — {team_data.get('name', '')}")
            config["team_name"] = team_data.get("name", "")
        except Exception as e:
            print(f"   ⚠️ Lagdata: {e}")

    overview = gw_overview(bootstrap, fixtures, current_gw)
    team_section = my_team(bootstrap, picks, team_id, target_gw, config) if picks else None
    injury_data = injuries(bootstrap)
    suspension_data = suspensions(bootstrap, fixtures, current_gw)
    news = news_digest(bootstrap, fixtures, current_gw, picks)
    form = form_trends(bootstrap, fixtures, current_gw, picks)
    heatmap = fixture_heatmap(fixtures, bootstrap, current_gw, count=6, my_picks=picks)
    chips = chips_planner(config, bootstrap, fixtures, current_gw)

    recs = recommendations(bootstrap, fixtures, target_gw, picks, config)
    recs["news"] = news
    recs["form_trends"] = form
    recs["fixture_heatmap"] = heatmap
    recs["chips_planner"] = chips

    print(f"   {len(injury_data)} skader, {len(suspension_data['suspended'])} susp, {len(news)} nyheter")

    html = render_page(overview, team_section, injury_data, suspension_data, recs, config)

    docs_dir = BASE_DIR / "docs"
    docs_dir.mkdir(exist_ok=True)
    (docs_dir / "index.html").write_text(html, encoding="utf-8")
    gw_dir = docs_dir / "gw" / str(target_gw)
    gw_dir.mkdir(parents=True, exist_ok=True)
    (gw_dir / "index.html").write_text(html, encoding="utf-8")
    print(f"   ✅ docs/index.html ({len(html)} bytes)")
    print(f"\n✅ Ferdig! Åpne docs/index.html eller push til GitHub.")


if __name__ == "__main__":
    main()
