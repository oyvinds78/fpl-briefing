"""
FPL API client med caching og rate-limit-respekt.
Bruker kun stdlib — ingen eksterne avhengigheter.

API-dokumentasjon: https://fantasy.premierleague.com/api/
Ingen API-nøkkel nødvendig — FPL-APIet er offentlig.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CACHE_DIR = Path(__file__).resolve().parent.parent / "cache"
CACHE_TTL = 600  # 10 min mellom hver cache-bust
REQUEST_DELAY = 0.5  # mellom hver API-request (rate limit: ~20/min)


class FPLAPI:
    """Wrapper rundt FPL-APIet med disk-cache og polite requests."""

    BASE = "https://fantasy.premierleague.com/api"

    def __init__(self, cache_ttl: int = CACHE_TTL) -> None:
        self.cache_ttl = cache_ttl
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Public endpoints (ingen auth)
    # ------------------------------------------------------------------

    def bootstrap(self) -> dict[str, Any]:
        """Hoveddatasett: events, teams, players (elements), element_types."""
        return self._fetch("bootstrap-static/")

    def fixtures(self) -> list[dict[str, Any]]:
        """Alle kamper for sesongen."""
        return self._fetch("fixtures/")

    def element_summary(self, element_id: int) -> dict[str, Any]:
        """Historikk og fixtures for én spiller (element)."""
        return self._fetch(f"element-summary/{element_id}/")

    def event_live(self, gw: int) -> dict[str, Any]:
        """Live-data for en spesifikk gameweek."""
        return self._fetch(f"event/{gw}/live/")

    def event_status(self) -> dict[str, Any]:
        """Status per event (hvilken GW er aktiv)."""
        return self._fetch("event-status/")

    # ------------------------------------------------------------------
    # Entry-endpoints (krever team ID)
    # ------------------------------------------------------------------

    def entry(self, team_id: int) -> dict[str, Any]:
        """Grunnleggende info om et lag."""
        return self._fetch(f"entry/{team_id}/")

    def entry_event_picks(self, team_id: int, gw: int) -> dict[str, Any]:
        """Lagets picks for en gitt GW."""
        return self._fetch(f"entry/{team_id}/event/{gw}/picks/")

    def entry_transfers(self, team_id: int) -> list[dict[str, Any]]:
        """Historikk over transfers."""
        return self._fetch(f"entry/{team_id}/transfers/")

    def entry_history(self, team_id: int) -> dict[str, Any]:
        """Historiske resultater per GW."""
        return self._fetch(f"entry/{team_id}/history/")

    def league_classic(self, league_id: int) -> dict[str, Any]:
        """Klassisk liga (standings)."""
        return self._fetch(f"leagues-classic/{league_id}/standings/")

    def league_h2h(self, league_id: int) -> dict[str, Any]:
        """H2H-liga."""
        return self._fetch(f"leagues-h2h/{league_id}/standings/")

    # ------------------------------------------------------------------
    # Internt
    # ------------------------------------------------------------------

    def _fetch(self, path: str) -> Any:
        url = f"{self.BASE}/{path}"
        cache_key = path.rstrip("/").replace("/", "_")
        cache_path = CACHE_DIR / f"{cache_key}.json"

        # Sjekk cache
        if cache_path.exists():
            age = time.time() - cache_path.stat().st_mtime
            if age < self.cache_ttl:
                with open(cache_path) as f:
                    return json.load(f)

        # Request med urllib
        data = self._request(url)

        # Skriv cache
        with open(cache_path, "w") as f:
            json.dump(data, f)

        return data

    def _request(self, url: str) -> Any:
        """Gjør HTTP GET med retry på 429."""
        time.sleep(REQUEST_DELAY)
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "FPLBriefing/1.0 (norwegian fpl analyst)"},
        )
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    body = resp.read().decode()
                return json.loads(body)
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    wait = int(e.headers.get("Retry-After", 60))
                    print(f"  ⏳ Rate-limited. Venter {wait}s …")
                    time.sleep(wait)
                    continue
                if e.code == 404:
                    print(f"  ❌ 404: {url} — finnes ikke (f.eks. feil GW?)")
                    return {}
                raise
            except urllib.error.URLError as e:
                print(f"  ⚠️ Nettverksfeil: {e.reason}. Prøver igjen om 5s …")
                time.sleep(5)
                continue
        print(f"  ❌ Klarte ikke hente {url} etter 3 forsøk")
        return {}

    def bust_cache(self, path_pattern: str | None = None) -> None:
        """Tøm cachen (hele eller pattern som 'event_*')."""
        if path_pattern:
            for p in CACHE_DIR.glob(f"{path_pattern}.json"):
                p.unlink()
        else:
            for p in CACHE_DIR.glob("*.json"):
                p.unlink()


# ------------------------------------------------------------------
# Hjelpefunksjoner
# ------------------------------------------------------------------

POSITION_MAP = {1: "KEEPER", 2: "FORSVAR", 3: "MIDTBANE", 4: "ANGREP"}
POSITION_MAP_SHORT = {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}


def player_status_emoji(status: str) -> str:
    return {"a": "🟢", "d": "🟡", "i": "🔴", "n": "⚫", "u": "⚪"}.get(status, "⚪")


def player_status_label(status: str) -> str:
    labels = {
        "a": "Tilgjengelig",
        "d": "Tvilsom",
        "i": "Skadet",
        "n": "Utilgjengelig",
        "u": "Ukjent",
    }
    return labels.get(status, "Ukjent")


def price_str(cost: int) -> str:
    """Pris i millioner (now_cost = pris i 0.1m)."""
    return f"£{cost / 10:.1f}m"


def format_dt(dt_str: str | None, tz: str = "Europe/Oslo") -> str:
    """ISO-datostreng → lesbar norsk tid."""
    if not dt_str:
        return "ukjent"
    try:
        dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        fmt = "%a %d. %b %H:%M"
        return dt.strftime(fmt)
    except ValueError:
        return dt_str


def deadline_passed(dt_str: str | None) -> bool:
    if not dt_str:
        return False
    try:
        dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        return dt < datetime.now(timezone.utc)
    except ValueError:
        return False
