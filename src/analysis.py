"""
Analyselogikk: kapteinsvalg, overføringsmål, skaderisiko, fixture-difficulty.

Alle funksjoner tar rådata fra FPL API (bootstrap, fixtures) og returnerer
strukturerte dicts klare for rendering.
"""

from __future__ import annotations

from typing import Any

from .fpl_api import POSITION_MAP_SHORT, price_str

# ---------------------------------------------------------------------------
# Hjelpere
# ---------------------------------------------------------------------------

TEAM_NAMES: dict[int, str] = {}  # populert av build_team_map


def build_team_map(bootstrap: dict) -> dict[int, str]:
    global TEAM_NAMES
    TEAM_NAMES = {t["id"]: t["name"] for t in bootstrap["teams"]}
    return TEAM_NAMES


def team_name(team_id: int) -> str:
    return TEAM_NAMES.get(team_id, f"Team#{team_id}")


def fixture_difficulty_rating(
    fixtures: list[dict],
    team_id: int,
    next_gw: int,
    count: int = 6,
) -> list[dict]:
    upcoming = []
    for f in fixtures:
        if f["event"] is None or f["event"] < next_gw:
            continue
        if f["team_h"] != team_id and f["team_a"] != team_id:
            continue
        is_home = f["team_h"] == team_id
        opponent_id = f["team_a"] if is_home else f["team_h"]
        difficulty = f["team_h_difficulty"] if is_home else f["team_a_difficulty"]
        upcoming.append({
            "gw": f["event"],
            "opponent": team_name(opponent_id),
            "home": is_home,
            "difficulty": difficulty,
            "difficulty_label": _fdr_label(difficulty),
            "opponent_id": opponent_id,
        })
        if len(upcoming) >= count:
            break
    return upcoming


def _fdr_label(d: int) -> str:
    return {1: "🌟", 2: "✅", 3: "⚖️", 4: "⚠️", 5: "🧱"}.get(d, "⚖️")


def fixture_heatmap(
    fixtures: list[dict],
    bootstrap: dict,
    current_gw: int,
    count: int = 6,
    my_picks: list[dict] | None = None,
) -> dict:
    elements = {e["id"]: e for e in bootstrap["elements"]}
    teams = {t["id"]: t["name"] for t in bootstrap["teams"]}
    next_gw = current_gw + 1

    gw_set: set[int] = set()
    for f in fixtures:
        if f.get("event") and f["event"] >= next_gw:
            gw_set.add(f["event"])
    gw_labels = sorted(gw_set)[:count]

    team_fixtures: dict[int, list[dict]] = {tid: [] for tid in teams}
    for f in fixtures:
        if f.get("event") is None or f["event"] not in gw_labels:
            continue
        for tid in (f["team_h"], f["team_a"]):
            is_home = f["team_h"] == tid
            opp_id = f["team_a"] if is_home else f["team_h"]
            difficulty = f["team_h_difficulty"] if is_home else f["team_a_difficulty"]
            team_fixtures.setdefault(tid, []).append({
                "gw": f["event"],
                "opponent": teams.get(opp_id, f"Team#{opp_id}"),
                "opponent_short": bootstrap["teams"][opp_id - 1].get("short_name", teams.get(opp_id, "??")),
                "home": is_home,
                "difficulty": difficulty,
                "difficulty_label": _fdr_label(difficulty),
                "opponent_id": opp_id,
            })

    for tid in team_fixtures:
        team_fixtures[tid].sort(key=lambda x: x["gw"])
        existing_gws = {f["gw"] for f in team_fixtures[tid]}
        for gw in gw_labels:
            if gw not in existing_gws:
                team_fixtures[tid].append({
                    "gw": gw, "opponent": "—", "opponent_short": "—",
                    "home": None, "difficulty": None, "difficulty_label": "—", "opponent_id": None,
                })
        team_fixtures[tid].sort(key=lambda x: x["gw"])

    my_players_fixtures = []
    if my_picks:
        for pick in my_picks:
            player = elements.get(pick["element"])
            if not player:
                continue
            tid = player["team"]
            p_fixtures = team_fixtures.get(tid, [])
            my_players_fixtures.append({
                "id": player["id"],
                "web_name": player["web_name"],
                "team_name": teams.get(tid, "?"),
                "position": POSITION_MAP_SHORT.get(player["element_type"], "?"),
                "price": price_str(player["now_cost"]),
                "fixtures": p_fixtures,
            })

    return {"all_teams": team_fixtures, "my_players": my_players_fixtures, "gw_labels": gw_labels, "teams": teams}


# ---------------------------------------------------------------------------
# Seksjon 1: GW-oversikt
# ---------------------------------------------------------------------------

def gw_overview(bootstrap: dict, fixtures: list[dict], current_gw: int | None = None) -> dict:
    events = bootstrap["events"]
    now = current_gw or _find_current_gw(events)
    this_gw = next((e for e in events if e["id"] == now), None)
    next_gw = next((e for e in events if e["id"] == now + 1), None)
    gw_fixtures = _fixtures_for_gw(fixtures, now + 1 if this_gw and this_gw["is_current"] else now)
    return {"current_gw": this_gw, "next_gw": next_gw, "fixtures": gw_fixtures, "deadline": next_gw["deadline_time"] if next_gw else None}


def _find_current_gw(events: list[dict]) -> int:
    for e in events:
        if e["is_current"]:
            return e["id"]
    for e in events:
        if e["is_next"]:
            return e["id"] - 1
    return events[-1]["id"] if events else 1


def _fixtures_for_gw(fixtures: list[dict], gw: int) -> list[dict]:
    return sorted([f for f in fixtures if f["event"] == gw], key=lambda x: x.get("kickoff_time", ""))


# ---------------------------------------------------------------------------
# Seksjon 2: Mitt lag
# ---------------------------------------------------------------------------

def my_team(bootstrap: dict, picks: list[dict], team_id: int | None, gw: int, config: dict | None = None) -> dict | None:
    if not team_id or not picks:
        return None
    elements = {e["id"]: e for e in bootstrap["elements"]}
    element_types = {et["id"]: et for et in bootstrap["element_types"]}
    squad = []
    for pick in picks:
        player = elements.get(pick["element"])
        if not player:
            continue
        et = element_types.get(player["element_type"], {})
        squad.append({
            "id": player["id"], "name": f"{player['first_name']} {player['second_name']}", "web_name": player["web_name"],
            "position": POSITION_MAP_SHORT.get(player["element_type"], "?"), "position_id": player["element_type"],
            "team": team_name(player["team"]), "price": price_str(player["now_cost"]),
            "form": float(player.get("form", 0)), "total_points": player.get("total_points", 0),
            "points_per_game": float(player.get("points_per_game", 0)),
            "selected_by": float(player.get("selected_by_percent", 0)),
            "status": player.get("status", "a"), "chance_of_playing": player.get("chance_of_playing_this_round", 100),
            "news": player.get("news", "") or None, "multiplier": pick.get("multiplier", 0),
            "is_captain": pick.get("is_captain", False), "is_vice_captain": pick.get("is_vice_captain", False),
            "on_bench": pick.get("multiplier", 0) == 0,
            "fixture_difficulty": _player_fixture_difficulty(player["team"], bootstrap["teams"]),
        })
    squad.sort(key=lambda p: (p["on_bench"], -p["multiplier"]))
    return {"squad": squad, "team_id": team_id}


def _player_fixture_difficulty(team_id: int, teams: list[dict]) -> str:
    for t in teams:
        if t["id"] == team_id:
            return _fdr_label(t.get("strength_overall_home", 3))
    return "⚖️"


# ---------------------------------------------------------------------------
# Seksjon 3: Skader og tilgjengelighet
# ---------------------------------------------------------------------------

def injuries(bootstrap: dict) -> list[dict]:
    players = []
    for e in bootstrap["elements"]:
        status = e.get("status", "a")
        if status == "a":
            continue
        players.append({
            "id": e["id"], "name": f"{e['first_name']} {e['second_name']}", "web_name": e["web_name"],
            "team": team_name(e["team"]), "position": POSITION_MAP_SHORT.get(e["element_type"], "?"),
            "status": status, "status_emoji": _status_emoji(status), "status_label": _status_label(status),
            "chance_of_playing": e.get("chance_of_playing_this_round"),
            "chance_of_playing_next": e.get("chance_of_playing_next_round"),
            "news": e.get("news", "") or "Ingen detaljer", "news_added": e.get("news_added", ""),
            "form": float(e.get("form", 0)), "selected_by": float(e.get("selected_by_percent", 0)),
            "price": price_str(e["now_cost"]),
        })
    status_order = {"n": 0, "i": 1, "d": 2, "u": 3}
    players.sort(key=lambda p: status_order.get(p["status"], 9))
    return players


# ---------------------------------------------------------------------------
# Seksjon 4: Suspensjoner
# ---------------------------------------------------------------------------

def suspensions(bootstrap: dict, fixtures: list[dict], current_gw: int) -> dict:
    yellow_threshold = 5
    if current_gw >= 32:
        yellow_threshold = 15
    elif current_gw >= 19:
        yellow_threshold = 10
    suspended = []
    one_away = []
    for e in bootstrap["elements"]:
        yellows = e.get("yellow_cards", 0)
        reds = e.get("red_cards", 0)
        if reds > 0:
            suspended.append({
                "id": e["id"], "name": f"{e['first_name']} {e['second_name']}", "web_name": e["web_name"],
                "team": team_name(e["team"]), "position": POSITION_MAP_SHORT.get(e["element_type"], "?"),
                "reason": f"{reds} rødt kort", "price": price_str(e["now_cost"]),
                "selected_by": float(e.get("selected_by_percent", 0)),
            })
        elif yellows >= yellow_threshold and yellows > 0:
            one_away.append({
                "id": e["id"], "name": f"{e['first_name']} {e['second_name']}", "web_name": e["web_name"],
                "team": team_name(e["team"]), "position": POSITION_MAP_SHORT.get(e["element_type"], "?"),
                "yellows": yellows, "threshold": yellow_threshold,
                "next_ban_in": yellow_threshold + 1 if yellow_threshold < 15 else None,
                "price": price_str(e["now_cost"]),
            })
    return {"suspended": suspended, "one_away": one_away, "threshold": yellow_threshold}


# ---------------------------------------------------------------------------
# Seksjon 10: Anbefalinger
# ---------------------------------------------------------------------------

def recommendations(bootstrap: dict, fixtures: list[dict], current_gw: int, my_picks: list[dict] | None = None, config: dict | None = None) -> dict:
    elements = bootstrap["elements"]
    teams = {t["id"]: t for t in bootstrap["teams"]}
    element_types = {et["id"]: et for et in bootstrap["element_types"]}
    active = [e for e in elements if e.get("minutes", 0) >= 90 and e.get("status", "a") == "a"]
    my_player_ids = {p["element"] for p in (my_picks or [])}
    captain_candidates = _captain_rankings(active, fixtures, current_gw, teams)
    transfer_targets = _transfer_targets(active, fixtures, current_gw, my_player_ids, teams)
    differentials = _differentials(active, fixtures, current_gw, teams)
    budget = _budget_picks(active, fixtures, current_gw, teams)
    return {"captain": captain_candidates, "transfers_in": transfer_targets["in"], "transfers_out": transfer_targets["out"], "differentials": differentials, "budget": budget}


def _captain_rankings(players: list[dict], fixtures: list[dict], gw: int, teams: dict) -> list[dict]:
    candidates = []
    next_gw_fixtures = _fixtures_for_gw(fixtures, gw)
    for p in players:
        if float(p.get("form", 0)) < 2.0:
            continue
        opponent_fdr = _opponent_fdr(p["team"], next_gw_fixtures, teams)
        if opponent_fdr is None:
            continue
        total = (float(p.get("form", 0)) * 2 + float(p.get("points_per_game", 0)) * 2 + float(p.get("expected_goal_involvements", 0)) * 3 + (6 - opponent_fdr) * 1.5 + float(p.get("threat", 0)) / 100 + p.get("bonus", 0) * 0.5 + min(p.get("minutes", 0) / 90, 10))
        chance = p.get("chance_of_playing_this_round", 100)
        if chance is not None and chance < 100:
            total *= chance / 100
        ownership = float(p.get("selected_by_percent", 0))
        if total >= 25 and ownership >= 10:
            tier = 1
        elif total >= 18 or ownership >= 5:
            tier = 2
        else:
            tier = 3
        candidates.append({
            "id": p["id"], "name": f"{p['first_name']} {p['second_name']}", "web_name": p["web_name"],
            "team": team_name(p["team"]), "position": POSITION_MAP_SHORT.get(p["element_type"], "?"),
            "form": float(p.get("form", 0)), "ppg": float(p.get("points_per_game", 0)),
            "xGI": float(p.get("expected_goal_involvements", 0)), "threat": float(p.get("threat", 0)),
            "selected_by": ownership, "price": price_str(p["now_cost"]), "score": round(total, 1),
            "opponent_fdr": opponent_fdr, "opponent_label": _fdr_label(opponent_fdr), "tier": tier,
        })
    candidates.sort(key=lambda x: (x["tier"], -x["score"]))
    return candidates[:12]


def _opponent_fdr(player_team_id: int, gw_fixtures: list[dict], teams: dict) -> int | None:
    for f in gw_fixtures:
        if f["team_h"] == player_team_id:
            return f.get("team_a_difficulty", 3)
        if f["team_a"] == player_team_id:
            return f.get("team_h_difficulty", 3)
    return None


def _transfer_targets(players: list[dict], fixtures: list[dict], gw: int, my_player_ids: set[int], teams: dict) -> dict:
    candidates = []
    next_fixtures = _fixtures_for_gw(fixtures, gw)
    for p in players:
        if p["id"] in my_player_ids:
            continue
        opponent_fdr = _opponent_fdr(p["team"], next_fixtures, teams)
        if opponent_fdr is None:
            continue
        form = float(p.get("form", 0))
        transfers_in = p.get("transfers_in_event", 0)
        net_transfers = transfers_in - p.get("transfers_out_event", 0)
        price_rise_risk = "📈" if net_transfers > 50000 else ""
        ownership = float(p.get("selected_by_percent", 0))
        score = (float(p.get("expected_goal_involvements", 0)) * 3 + form * 2 + float(p.get("points_per_game", 0)) * 2 + (6 - opponent_fdr) * 1.5 + (net_transfers / 100000))
        if score >= 20 and ownership >= 8:
            tier = 1
        elif score >= 14 or ownership >= 4:
            tier = 2
        else:
            tier = 3
        candidates.append({
            "id": p["id"], "name": f"{p['first_name']} {p['second_name']}", "web_name": p["web_name"],
            "team": team_name(p["team"]), "position": POSITION_MAP_SHORT.get(p["element_type"], "?"),
            "form": form, "ppg": float(p.get("points_per_game", 0)), "xGI": float(p.get("expected_goal_involvements", 0)),
            "selected_by": ownership, "price": price_str(p["now_cost"]), "score": round(score, 1),
            "opponent_fdr": opponent_fdr, "price_rise_risk": price_rise_risk, "transfers_in_event": transfers_in, "tier": tier,
        })
    candidates.sort(key=lambda x: (x["tier"], -x["score"]))
    out_candidates = []
    for p in players:
        if p["id"] in my_player_ids:
            continue
        form = float(p.get("form", 0))
        if form > 3.0:
            continue
        transfers_out = p.get("transfers_out_event", 0)
        if transfers_out < 10000:
            continue
        out_candidates.append({
            "id": p["id"], "name": f"{p['first_name']} {p['second_name']}", "web_name": p["web_name"],
            "team": team_name(p["team"]), "position": POSITION_MAP_SHORT.get(p["element_type"], "?"),
            "form": form, "price": price_str(p["now_cost"]), "transfers_out_event": transfers_out,
            "reason": "Dårlig form" if form < 2.0 else "Mange selger",
        })
    out_candidates.sort(key=lambda x: x["transfers_out_event"], reverse=True)
    return {"in": candidates[:10], "out": out_candidates[:5]}


def _differentials(players: list[dict], fixtures: list[dict], gw: int, teams: dict) -> list[dict]:
    diffs = []
    next_fixtures = _fixtures_for_gw(fixtures, gw)
    for p in players:
        if float(p.get("selected_by_percent", 100)) >= 10:
            continue
        if float(p.get("form", 0)) < 2.0:
            continue
        opponent_fdr = _opponent_fdr(p["team"], next_fixtures, teams)
        if opponent_fdr is None:
            continue
        diffs.append({
            "id": p["id"], "name": f"{p['first_name']} {p['second_name']}", "web_name": p["web_name"],
            "team": team_name(p["team"]), "position": POSITION_MAP_SHORT.get(p["element_type"], "?"),
            "form": float(p.get("form", 0)), "xGI": float(p.get("expected_goal_involvements", 0)),
            "selected_by": float(p.get("selected_by_percent", 0)), "price": price_str(p["now_cost"]),
            "opponent_fdr": opponent_fdr,
        })
    diffs.sort(key=lambda x: x["form"], reverse=True)
    return diffs[:8]


def _budget_picks(players: list[dict], fixtures: list[dict], gw: int, teams: dict) -> list[dict]:
    budget = []
    next_fixtures = _fixtures_for_gw(fixtures, gw)
    for p in players:
        cost = p.get("now_cost", 100)
        if cost >= 50:
            continue
        if float(p.get("form", 0)) < 1.0:
            continue
        opponent_fdr = _opponent_fdr(p["team"], next_fixtures, teams)
        if opponent_fdr is None:
            continue
        ppg = float(p.get("points_per_game", 0))
        value = ppg / (cost / 10) if cost > 0 else 0
        budget.append({
            "id": p["id"], "name": f"{p['first_name']} {p['second_name']}", "web_name": p["web_name"],
            "team": team_name(p["team"]), "position": POSITION_MAP_SHORT.get(p["element_type"], "?"),
            "form": float(p.get("form", 0)), "ppg": ppg, "value": round(value, 2),
            "price": price_str(p["now_cost"]), "selected_by": float(p.get("selected_by_percent", 0)),
            "opponent_fdr": opponent_fdr,
        })
    budget.sort(key=lambda x: x["value"], reverse=True)
    return budget[:8]


# ---------------------------------------------------------------------------
# Seksjon 5/9: Nyhetsdigest og form/trender
# ---------------------------------------------------------------------------

def news_digest(bootstrap: dict, fixtures: list[dict], current_gw: int, my_picks: list[dict] | None = None) -> list[dict]:
    elements = bootstrap["elements"]
    teams = {t["id"]: t for t in bootstrap["teams"]}
    news = []
    for e in elements:
        net = e.get("transfers_in_event", 0) - e.get("transfers_out_event", 0)
        if net > 100000:
            news.append({"type": "price_rise", "icon": "📈", "title": "Prisstigning varslet", "body": f"{e['web_name']} ({team_name(e['team'])}, {POSITION_MAP_SHORT.get(e['element_type'], '?')}) har {net:,} netto transfers inn. Prisen kan stige før deadline.", "importance": "høy", "player_id": e["id"], "source": "FPL API — transfers_in_event"})
        elif net < -50000:
            news.append({"type": "price_fall", "icon": "📉", "title": "Prisfall risiko", "body": f"{e['web_name']} ({team_name(e['team'])}) har {abs(net):,} netto transfers ut. Prisen kan falle.", "importance": "middels", "player_id": e["id"], "source": "FPL API — transfers_out_event"})
    for e in elements:
        form = float(e.get("form", 0))
        ppg = float(e.get("points_per_game", 0))
        if form < 2.0 or ppg < 1.0:
            continue
        if form >= ppg * 1.8 and ppg > 0:
            news.append({"type": "hot_streak", "icon": "🔥", "title": "Høy form", "body": f"{e['web_name']} ({team_name(e['team'])}) har {form:.1f} poeng snitt siste 5 GW — {ppg:.1f} sesongen. Overpresterer kraftig.", "importance": "høy", "player_id": e["id"], "source": "FPL API — form vs points_per_game"})
        elif form <= ppg * 0.4 and ppg > 3.0:
            news.append({"type": "cold_streak", "icon": "🧊", "title": "Formkollaps", "body": f"{e['web_name']} ({team_name(e['team'])}) har {form:.1f} siste 5 GW ({ppg:.1f} sesongen). Kraftig underprestasjon.", "importance": "høy", "player_id": e["id"], "source": "FPL API — form vs points_per_game"})
    for e in elements:
        xgi = float(e.get("expected_goal_involvements", 0))
        actual = float(e.get("points_per_game", 0))
        if xgi < 0.2:
            continue
        diff = actual - xgi
        if diff > 1.0:
            news.append({"type": "overperformance", "icon": "🎯", "title": "Overpresterer xGI", "body": f"{e['web_name']} ({team_name(e['team'])}) har {actual:.1f} poeng mot {xgi:.1f} xGI — overpresterer med {diff:+.1f}. Forvent noe tilbakegang.", "importance": "middels", "player_id": e["id"], "source": "FPL API — expected_goal_involvements vs poeng"})
        elif diff < -0.8:
            news.append({"type": "underperformance", "icon": "🎯", "title": "Underpresterer xGI", "body": f"{e['web_name']} ({team_name(e['team'])}) har {actual:.1f} poeng mot {xgi:.1f} xGI — underpresterer med {diff:+.1f}. Kan være på vei mot bedre tall.", "importance": "middels", "player_id": e["id"], "source": "FPL API — expected_goal_involvements vs poeng"})
    for e in elements:
        ownership = float(e.get("selected_by_percent", 0))
        form = float(e.get("form", 0))
        minutes = e.get("minutes", 0)
        if ownership < 5 or form > 3.0:
            continue
        if minutes > 900 and form < 1.5:
            news.append({"type": "minutes_concern", "icon": "⏱️", "title": "Minutter — lav avkastning", "body": f"{e['web_name']} ({team_name(e['team'])}) har {minutes} minutter men bare {form:.1f} i form. Eid av {ownership:.1f}% — vurder alternativer.", "importance": "middels", "player_id": e["id"], "source": "FPL API — minutes vs form"})
    for e in elements:
        bonus = e.get("bonus", 0)
        total = e.get("total_points", 0)
        if total < 20 or bonus < 5:
            continue
        bonus_share = bonus / total * 100
        if bonus_share > 25:
            news.append({"type": "bonus_magnet", "icon": "🌟", "title": "Bonuspoeng-magnet", "body": f"{e['web_name']} ({team_name(e['team'])}) har {bonus} bonuspoeng ({bonus_share:.0f}% av totalen). Høy BPS — lavterskel for ekstra poeng.", "importance": "lav", "player_id": e["id"], "source": "FPL API — bonus vs total_points"})
    team_xgc: dict[int, float] = {}
    team_clean: dict[int, int] = {}
    for e in elements:
        tid = e["team"]
        team_xgc[tid] = team_xgc.get(tid, 0) + float(e.get("expected_goals_conceded", 0))
        team_clean[tid] = team_clean.get(tid, 0) + (1 if e.get("clean_sheets", 0) > 0 else 0)
    gw_so_far = current_gw - 1
    for tid, total_xgc in team_xgc.items():
        if gw_so_far < 5:
            continue
        xgc_per_gw = total_xgc / gw_so_far if gw_so_far > 0 else 0
        cs_per_gw = team_clean.get(tid, 0) / gw_so_far if gw_so_far > 0 else 0
        if xgc_per_gw < 1.0 and cs_per_gw > 0.3:
            news.append({"type": "defensive_form", "icon": "🛡️", "title": f"{team_name(tid)} — solid defensivt", "body": f"{team_name(tid)} slipper inn {xgc_per_gw:.1f} xGC per kamp og holder nullen {cs_per_gw:.0%} av tiden.", "importance": "middels", "player_id": None, "source": "FPL API — expected_goals_conceded / clean_sheets"})
    for e in elements:
        ownership = float(e.get("selected_by_percent", 0))
        transfers_in = e.get("transfers_in_event", 0)
        if ownership > 30 and transfers_in > 50000:
            news.append({"type": "template_alert", "icon": "👥", "title": "Template-spiller", "body": f"{e['web_name']} ({team_name(e['team'])}) er eid av {ownership:.1f}% og har {transfers_in:,} transfers inn.", "importance": "lav", "player_id": e["id"], "source": "FPL API — selected_by_percent / transfers_in"})
    importance_order = {"høy": 0, "middels": 1, "lav": 2}
    news.sort(key=lambda n: (importance_order.get(n["importance"], 9), n["title"]))
    return news[:30]


def form_trends(bootstrap: dict, fixtures: list[dict], current_gw: int, my_picks: list[dict] | None = None) -> dict:
    elements = bootstrap["elements"]
    teams = {t["id"]: t for t in bootstrap["teams"]}
    overperformers, underperformers, price_risers, price_fallers, form_leaders = [], [], [], [], []
    for e in elements:
        if e.get("status", "a") != "a" or e.get("minutes", 0) < 90:
            continue
        form = float(e.get("form", 0))
        ppg = float(e.get("points_per_game", 0))
        xgi = float(e.get("expected_goal_involvements", 0))
        net = e.get("transfers_in_event", 0) - e.get("transfers_out_event", 0)
        ownership = float(e.get("selected_by_percent", 0))
        xgi_diff = ppg - xgi
        player = {"id": e["id"], "web_name": e["web_name"], "team": team_name(e["team"]), "position": POSITION_MAP_SHORT.get(e["element_type"], "?"), "form": form, "ppg": ppg, "xGI": xgi, "xGI_diff": round(xgi_diff, 2), "price": price_str(e["now_cost"]), "selected_by": ownership, "net_transfers": net}
        if form > 5.0:
            form_leaders.append(player)
        if xgi_diff > 0.8:
            overperformers.append(player)
        elif xgi_diff < -0.6:
            underperformers.append(player)
        if net > 80000:
            price_risers.append(player)
        elif net < -40000:
            price_fallers.append(player)
    form_leaders.sort(key=lambda p: -p["form"])
    overperformers.sort(key=lambda p: -p["xGI_diff"])
    underperformers.sort(key=lambda p: p["xGI_diff"])
    price_risers.sort(key=lambda p: -p["net_transfers"])
    price_fallers.sort(key=lambda p: p["net_transfers"])
    return {"form_leaders": form_leaders[:8], "overperformers": overperformers[:8], "underperformers": underperformers[:8], "price_risers": price_risers[:8], "price_fallers": price_fallers[:8]}


# ---------------------------------------------------------------------------
# Seksjon 11: Chips planner
# ---------------------------------------------------------------------------

def chips_planner(config: dict, bootstrap: dict, fixtures: list[dict], current_gw: int) -> dict:
    chips_used = set(config.get("chips_used", []))
    chip_defs = {
        "wildcard": {"name": "Wildcard", "icon": "🃏", "desc": "Ubegrenset transfers i én GW. Tilbakestilles etter GW19.", "max": 2},
        "free_hit": {"name": "Free Hit", "icon": "🎯", "desc": "Ubegrenset transfers kun for én GW. Laget tilbakestilles automatisk.", "max": 1},
        "bench_boost": {"name": "Bench Boost", "icon": "🪑", "desc": "Poeng fra benken teller med i én GW.", "max": 1},
        "triple_captain": {"name": "Triple Captain", "icon": "⭐", "desc": "Kapteinen gir 3× poeng i én GW.", "max": 1},
    }
    gw_fixture_count: dict[int, dict[int, int]] = {}
    for f in fixtures:
        gw = f.get("event")
        if gw is None or gw <= current_gw:
            continue
        if gw not in gw_fixture_count:
            gw_fixture_count[gw] = {}
        for tid in (f["team_h"], f["team_a"]):
            gw_fixture_count[gw][tid] = gw_fixture_count[gw].get(tid, 0) + 1
    blank_gws: dict[int, list[str]] = {}
    double_gws: dict[int, list[str]] = {}
    for gw, team_counts in gw_fixture_count.items():
        for tid, cnt in team_counts.items():
            tname = TEAM_NAMES.get(tid, f"Team#{tid}")
            if cnt == 0:
                blank_gws.setdefault(gw, []).append(tname)
            elif cnt >= 2:
                double_gws.setdefault(gw, []).append(tname)
    chip_status = {}
    for chip_key, info in chip_defs.items():
        used_count = 1 if chip_key in chips_used else 0
        remaining = info["max"] - used_count
        if chip_key == "wildcard" and remaining > 0 and current_gw >= 19:
            remaining = 1
        status = "brukt" if remaining == 0 else "tilgjengelig"
        if chip_key == "wildcard" and used_count == 1 and current_gw < 19:
            status = "brukt (2. wildcard fra GW19)"
        chip_entry = {"key": chip_key, "icon": info["icon"], "name": info["name"], "desc": info["desc"], "status": status, "remaining": remaining, "used": used_count, "max": info["max"], "suggestion": None}
        if remaining > 0:
            if chip_key == "wildcard":
                chip_entry["suggestion"] = _suggest_wildcard(fixtures, current_gw, blank_gws, double_gws)
            elif chip_key == "free_hit":
                chip_entry["suggestion"] = _suggest_free_hit(blank_gws, current_gw)
            elif chip_key == "bench_boost":
                chip_entry["suggestion"] = _suggest_bench_boost(double_gws, fixtures, current_gw)
            elif chip_key == "triple_captain":
                chip_entry["suggestion"] = _suggest_triple_captain(fixtures, current_gw, double_gws)
        chip_status[chip_key] = chip_entry
    return {"chips": chip_status, "blank_gws": {str(gw): teams for gw, teams in sorted(blank_gws.items())}, "double_gws": {str(gw): teams for gw, teams in sorted(double_gws.items())}}


def _suggest_wildcard(fixtures: list[dict], current_gw: int, blank_gws: dict, double_gws: dict) -> dict:
    next_gw = current_gw + 1
    if current_gw < 19:
        return {"gw": 20, "reason": "2. wildcard aktiveres etter GW19. GW20 er første mulighet.", "confidence": "høy"}
    upcoming_blanks = [gw for gw in sorted(blank_gws.keys()) if gw <= next_gw + 3]
    if upcoming_blanks:
        gw = upcoming_blanks[0] - 1
        return {"gw": gw if gw > current_gw else next_gw, "reason": f"Blank GW {upcoming_blanks[0]} — wildcard uken før.", "confidence": "høy"}
    return {"gw": next_gw + 2, "reason": "Ingen blanks i sikte. Vent på fixture-swing.", "confidence": "middels"}


def _suggest_free_hit(blank_gws: dict, current_gw: int) -> dict:
    for gw in sorted(blank_gws.keys()):
        n_blanks = len(blank_gws[gw])
        if n_blanks >= 4:
            return {"gw": gw, "reason": f"GW {gw} har {n_blanks} lag uten kamp. Free Hit lar deg hente inn spillere som faktisk spiller.", "confidence": "høy"}
    return {"gw": None, "reason": "Ingen større blank GW-er. Vent.", "confidence": "lav"}


def _suggest_bench_boost(double_gws: dict, fixtures: list[dict], current_gw: int) -> dict:
    for gw in sorted(double_gws.keys()):
        n_doubles = len(double_gws[gw])
        if n_doubles >= 2:
            return {"gw": gw, "reason": f"GW {gw} har {n_doubles} lag med dobbelkamp.", "confidence": "høy"}
    return {"gw": None, "reason": "Ingen double GW-er. Vent.", "confidence": "lav"}


def _suggest_triple_captain(fixtures: list[dict], current_gw: int, double_gws: dict) -> dict:
    for gw in sorted(double_gws.keys()):
        n_doubles = len(double_gws[gw])
        if n_doubles >= 2:
            return {"gw": gw, "reason": f"GW {gw} har {n_doubles} lag med dobbelkamp. Triple Captain på premiumspiller.", "confidence": "høy"}
    return {"gw": None, "reason": "Ingen double GW-er. Vent.", "confidence": "lav"}


# ---------------------------------------------------------------------------
# Interne status-hjelpere
# ---------------------------------------------------------------------------

def _status_emoji(status: str) -> str:
    return {"a": "🟢", "d": "🟡", "i": "🔴", "n": "⚫", "u": "⚪"}.get(status, "⚪")


def _status_label(status: str) -> str:
    labels = {"a": "Tilgjengelig", "d": "Tvilsom", "i": "Skadet", "n": "Utilgjengelig", "u": "Ukjent"}
    return labels.get(status, "Ukjent")
