"""
HTML-generator for FPL Briefing.

Tar strukturerte data fra analysis-modulen og genererer en komplett
statisk HTML-side med dark mode, mobilvennlig layout.
"""

from __future__ import annotations

import html as html_mod
from datetime import datetime, timezone
from typing import Any

from .fpl_api import format_dt, player_status_emoji


def render_page(
    gw_overview: dict,
    my_team: dict | None,
    injuries: list[dict],
    suspensions: dict,
    recommendations: dict,
    config: dict | None = None,
) -> str:
    gw = gw_overview.get("next_gw", {})
    gw_num = gw.get("id", "?") if gw else "?"
    deadline = gw.get("deadline_time") if gw else None

    has_team = my_team is not None
    news = recommendations.get("news", [])
    heatmap = recommendations.get("fixture_heatmap")
    form = recommendations.get("form_trends")
    chips = recommendations.get("chips_planner")

    s = ""
    s += _section_gw_overview(gw_overview, gw_num)
    if has_team:
        s += _section_my_team(my_team)
    s += _section_injuries(injuries)
    s += _section_suspensions(suspensions)
    if news:
        s += _section_news(news)
    if heatmap and heatmap.get("gw_labels"):
        s += _section_fixture_heatmap(heatmap)
    if form and form.get("form_leaders"):
        s += _section_form_trends(form)
    if chips:
        s += _section_chips_planner(chips)
    s += _section_recommendations(recommendations, config)

    last_updated = datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC")

    nav_items = [
        ("gw-overview", "📋", "GW"),
        ("my-team", "🏠", "Lag"),
        ("injuries", "🏥", "Skader"),
        ("suspensions", "🟨", "Susp"),
        ("news", "📰", "Nyheter"),
        ("fixtures", "🗓️", "Kamper"),
        ("form-trends", "📈", "Trender"),
        ("chips", "🃏", "Chips"),
        ("recommendations", "⭐", "Anbef"),
    ]
    nav_html = '<nav id="topnav" class="section-nav">'
    for sid, icon, label in nav_items:
        nav_html += f'<a href="#{sid}" class="nav-btn" data-section="{sid}">{icon} {label}</a>'
    nav_html += "</nav>"

    return HTML_TEMPLATE.format(
        gw_num=gw_num,
        deadline_str=format_dt(deadline) if deadline else "Ingen deadline satt",
        nav=nav_html,
        sections=s,
        last_updated=last_updated,
        team_id=str(config.get("team_id", "")) if config else "",
    )


# ---------------------------------------------------------------------------
# Seksjoner
# ---------------------------------------------------------------------------

def _section_gw_overview(overview: dict, gw_num: int) -> str:
    gw = overview.get("next_gw") or overview.get("current_gw") or {}
    deadline = gw.get("deadline_time")
    fixtures = overview.get("fixtures", [])
    fr = ""
    for f in fixtures[:10]:
        home = f.get("team_h", {})
        away = f.get("team_a", {})
        hn = home.get("name", f"Team#{f.get('team_h', '?')}") if isinstance(home, dict) else _resolve_team_name(f.get("team_h"))
        an = away.get("name", f"Team#{f.get('team_a', '?')}") if isinstance(away, dict) else _resolve_team_name(f.get("team_a"))
        ko = format_dt(f.get("kickoff_time"))
        fr += f"<tr><td>{f.get('event', '?')}</td><td>{hn} vs {an}</td><td>{ko}</td></tr>"
    if not fr:
        fr = '<tr><td colspan="3">Ingen kamper denne GW-en</td></tr>'
    return f"""<section id="gw-overview"><h2>📋 GW {gw_num} — Oversikt</h2><div class="db"><span class="dl-label">Frist:</span><span class="dl-time">{format_dt(deadline) or 'Ukjent'}</span></div><h3>Kamper denne GW-en</h3><div class="tw"><table class="ft"><thead><tr><th>GW</th><th>Kamp</th><th>Avspark</th></tr></thead><tbody>{fr}</tbody></table></div></section>"""


def _resolve_team_name(team_id: int) -> str:
    from .analysis import team_name
    return team_name(team_id)


def _section_my_team(data: dict) -> str:
    squad = data.get("squad", [])
    rows = ""
    for p in squad:
        st = p.get("status", "a")
        em = {"a": "🟢", "d": "🟡", "i": "🔴", "n": "⚫", "u": "⚪"}.get(st, "⚪")
        ch = p.get("chance_of_playing")
        cs = f"{ch}%" if ch is not None and ch < 100 else ""
        nw = p.get("news")
        ns = f"<br><span class='nws'>{html_mod.escape(nw)}</span>" if nw else ""
        rl = " ⭐ (K)" if p.get("is_captain") else (" ⭐ (VC)" if p.get("is_vice_captain") else "")
        bc = " class='br'" if p.get("on_bench") else ""
        rows += f"<tr{bc}><td>{em}</td><td>{p['web_name']}{rl}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td>{p['form']}</td><td>{p['total_points']}</td><td>{p['selected_by']}%</td><td>{cs}</td><td>{ns}</td></tr>"
    if not rows:
        return "<section id='my-team'><h2>🏠 Mitt lag</h2><p>Ingen lagsdata — sett team_id i config.json</p></section>"
    return f"""<section id="my-team"><h2>🏠 Mitt lag</h2><p class="hint">🟢 Tilgjengelig  🟡 Tvilsom  🔴 Skadet  ⚫ Utilgjengelig</p><div class="tw"><table class="ft st" id="squad-table"><thead><tr><th data-sort="string">S</th><th data-sort="string">Spiller</th><th data-sort="string">Pos</th><th data-sort="string">Klubb</th><th data-sort="float">Pris</th><th data-sort="float">Form</th><th data-sort="int">Poeng</th><th data-sort="float">Eid</th><th data-sort="string">Sjanse</th><th data-sort="string">Nyheter</th></tr></thead><tbody>{rows}</tbody></table></div><p class="hint"><em>Grå rader = på benken</em></p></section>"""


def _section_injuries(injuries_data: list[dict]) -> str:
    if not injuries_data:
        return "<section id='injuries'><h2>🏥 Skader</h2><p>✅ Ingen rapporterte skader.</p></section>"
    rows = ""
    for p in injuries_data:
        ch = p.get("chance_of_playing")
        cs = f"{ch}%" if ch is not None else "—"
        rows += f"<tr><td>{p['status_emoji']}</td><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['status_label']}</td><td>{cs}</td><td>{html_mod.escape(p['news'])}</td><td>{p['price']}</td><td>{p['selected_by']}%</td></tr>"
    return f"""<section id="injuries"><h2>🏥 Skader og tilgjengelighet</h2><div class="tw"><table class="ft st" id="injuries-table"><thead><tr><th></th><th data-sort="string">Spiller</th><th data-sort="string">Pos</th><th data-sort="string">Klubb</th><th data-sort="string">Status</th><th data-sort="string">Sjanse</th><th data-sort="string">Detaljer</th><th data-sort="float">Pris</th><th data-sort="float">Eid</th></tr></thead><tbody>{rows}</tbody></table></div></section>"""


def _section_suspensions(data: dict) -> str:
    suspended = data.get("suspended", [])
    one_away = data.get("one_away", [])
    threshold = data.get("threshold", 5)
    html = "<section id='suspensions'><h2>🟨 Suspensjoner</h2>"
    if suspended:
        rows = "".join(f"<tr><td>{p.get('web_name', p.get('name', '?'))}</td><td>{p.get('position', '?')}</td><td>{p.get('team', '?')}</td><td>{html_mod.escape(p.get('reason', ''))}</td><td>{p.get('price', '?')}</td></tr>" for p in suspended)
        html += f"<h3>🔴 Suspenderte</h3><div class='tw'><table class='ft'><thead><tr><th>Spiller</th><th>Pos</th><th>Klubb</th><th>Årsak</th><th>Pris</th></tr></thead><tbody>{rows}</tbody></table></div>"
    else:
        html += "<p>✅ Ingen suspenderte.</p>"
    if one_away:
        rows = "".join(f"<tr><td>{p.get('web_name', p.get('name', '?'))}</td><td>{p.get('position', '?')}</td><td>{p.get('team', '?')}</td><td>{p.get('yellows', 0)}/{p.get('threshold', '?')}</td><td>{'(' + str(p.get('next_ban_in', '?')) + ' før stengt)' if p.get('next_ban_in') else ''}</td><td>{p.get('price', '?')}</td></tr>" for p in one_away)
        html += f"<h3>⚠️ Én advarsel unna (terskel: {threshold})</h3><div class='tw'><table class='ft'><thead><tr><th>Spiller</th><th>Pos</th><th>Klubb</th><th>Gule</th><th>Neste stengt</th><th>Pris</th></tr></thead><tbody>{rows}</tbody></table></div>"
    else:
        html += "<p>✅ Ingen på grensen.</p>"
    html += "</section>"
    return html


def _section_news(news: list[dict]) -> str:
    html = "<section id='news'><h2>📰 Ukens innsikter</h2><p class='hint'>Automatisk generert fra FPL API-data.</p>"
    for imp in ("høy", "middels", "lav"):
        items = [n for n in news if n.get("importance") == imp]
        if not items:
            continue
        labels = {"høy": ("🔴 Viktig", 1), "middels": ("🟡 Verdt å vite", 2), "lav": ("⚪ Observasjon", 3)}
        label, tn = labels[imp]
        oa = "open" if imp == "høy" else ""
        html += f"<details class='tg' {oa}><summary class='ts ts-{tn}'><span>{label}</span><span class='tc'>{len(items)}</span></summary>"
        for n in items:
            html += f"<div class='ni'><span class='ni-icon'>{n.get('icon', '📌')}</span><div class='ni-body'><strong>{html_mod.escape(n['title'])}</strong><p>{html_mod.escape(n['body'])}</p><span class='ni-src'>Kilde: {html_mod.escape(n.get('source', 'FPL API'))}</span></div></div>"
        html += "</details>"
    html += "</section>"
    return html


def _section_fixture_heatmap(heatmap: dict) -> str:
    all_teams = heatmap.get("all_teams", {})
    my_players = heatmap.get("my_players", [])
    gw_labels = heatmap.get("gw_labels", [])
    teams = heatmap.get("teams", {})
    html = "<section id='fixtures'><h2>🗓️ Fixture heatmap</h2><p class='hint'>🌟 Enkel  ✅ Grei  ⚖️ Medium  ⚠️ Tøff  🧱 Vanskelig  · <strong>H</strong> hjemme  <strong>B</strong> borte</p>"
    gh = "".join(f'<th class="gc">GW{g}</th>' for g in gw_labels)
    rows = ""
    for tid, name in sorted(teams.items(), key=lambda x: x[1]):
        ch = ""
        for f in all_teams.get(tid, []):
            if f.get("difficulty") is None:
                ch += '<td class="he">—</td>'
            else:
                d = f["difficulty"]
                cls = {1: "h1", 2: "h2", 3: "h3", 4: "h4", 5: "h5"}.get(d, "h3")
                loc = "H" if f.get("home") else "B"
                ch += f'<td class="{cls}"><span class="ho">{f["opponent_short"]}</span><span class="hl">{loc}</span></td>'
        rows += f"<tr><td class='ht'>{name}</td>{ch}</tr>"
    html += f"<h3>📊 Alle lag</h3><div class='tw hw'><table class='htbl'><thead><tr><th>Klubb</th>{gh}</tr></thead><tbody>{rows}</tbody></table></div>"
    if my_players:
        gh2 = "".join(f'<th class="gc">GW{g}</th>' for g in gw_labels)
        r2 = ""
        for p in my_players:
            ch = ""
            for f in p.get("fixtures", []):
                if f.get("difficulty") is None:
                    ch += '<td class="he">—</td>'
                else:
                    d = f["difficulty"]
                    cls = {1: "h1", 2: "h2", 3: "h3", 4: "h4", 5: "h5"}.get(d, "h3")
                    loc = "H" if f.get("home") else "B"
                    ch += f'<td class="{cls}"><span class="ho">{f["opponent_short"]}</span><span class="hl">{loc}</span></td>'
            r2 += f"<tr><td class='ht'>{p['web_name']}</td><td class='hs'>{p['team_name']}</td>{ch}</tr>"
        html += f"<h3>🏠 Dine spillere</h3><div class='tw hw'><table class='htbl'><thead><tr><th>Spiller</th><th>Klubb</th>{gh2}</tr></thead><tbody>{r2}</tbody></table></div>"
    html += "</section>"
    return html


def _section_form_trends(form: dict) -> str:
    html = "<section id='form-trends'><h2>📈 Form og trender</h2>"
    leaders = form.get("form_leaders", [])
    if leaders:
        rows = "".join(f"<tr><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td class='v'>{p['form']}</td><td>{p['ppg']}</td><td>{p['xGI']}</td><td>{p['selected_by']}%</td></tr>" for p in leaders)
        html += f"<h3>🔥 Høyest form siste 5 GW</h3><div class='tw'><table class='ft st'><thead><tr><th data-sort='string'>Spiller</th><th data-sort='string'>Pos</th><th data-sort='string'>Klubb</th><th data-sort='float'>Pris</th><th data-sort='float'>Form</th><th data-sort='float'>PPG</th><th data-sort='float'>xGI</th><th data-sort='float'>Eid</th></tr></thead><tbody>{rows}</tbody></table></div>"
    over = form.get("overperformers", [])
    if over:
        rows = "".join(f"<tr><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td>{p['form']}</td><td>{p['ppg']}</td><td>{p['xGI']}</td><td><span class='pos'>{p['xGI_diff']:+.1f}</span></td></tr>" for p in over)
        html += f"<h3>🎯 Overpresterer xGI</h3><div class='tw'><table class='ft st'><thead><tr><th data-sort='string'>Spiller</th><th data-sort='string'>Pos</th><th data-sort='string'>Klubb</th><th data-sort='float'>Pris</th><th data-sort='float'>Form</th><th data-sort='float'>PPG</th><th data-sort='float'>xGI</th><th data-sort='float'>Diff</th></tr></thead><tbody>{rows}</tbody></table></div>"
    under = form.get("underperformers", [])
    if under:
        rows = "".join(f"<tr><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td>{p['form']}</td><td>{p['ppg']}</td><td>{p['xGI']}</td><td><span class='neg'>{p['xGI_diff']:+.1f}</span></td></tr>" for p in under)
        html += f"<h3>🎯 Underpresterer xGI</h3><div class='tw'><table class='ft st'><thead><tr><th data-sort='string'>Spiller</th><th data-sort='string'>Pos</th><th data-sort='string'>Klubb</th><th data-sort='float'>Pris</th><th data-sort='float'>Form</th><th data-sort='float'>PPG</th><th data-sort='float'>xGI</th><th data-sort='float'>Diff</th></tr></thead><tbody>{rows}</tbody></table></div>"
    risers = form.get("price_risers", [])
    if risers:
        rows = "".join(f"<tr><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td>{p['form']}</td><td>{p['net_transfers']:,}</td></tr>" for p in risers)
        html += f"<h3>📈 Prisstigningskandidater</h3><div class='tw'><table class='ft st'><thead><tr><th data-sort='string'>Spiller</th><th data-sort='string'>Pos</th><th data-sort='string'>Klubb</th><th data-sort='float'>Pris</th><th data-sort='float'>Form</th><th data-sort='int'>Netto inn</th></tr></thead><tbody>{rows}</tbody></table></div>"
    fallers = form.get("price_fallers", [])
    if fallers:
        rows = "".join(f"<tr><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td>{p['form']}</td><td>{p['net_transfers']:,}</td></tr>" for p in fallers)
        html += f"<h3>📉 Prisfallrisiko</h3><div class='tw'><table class='ft st'><thead><tr><th data-sort='string'>Spiller</th><th data-sort='string'>Pos</th><th data-sort='string'>Klubb</th><th data-sort='float'>Pris</th><th data-sort='float'>Form</th><th data-sort='int'>Netto ut</th></tr></thead><tbody>{rows}</tbody></table></div>"
    html += "</section>"
    return html


def _section_chips_planner(chips_data: dict) -> str:
    chips = chips_data.get("chips", {})
    blank_gws = chips_data.get("blank_gws", {})
    double_gws = chips_data.get("double_gws", {})
    html = "<section id='chips'><h2>🃏 Chips planner</h2>"
    html += '<div class="db db-green">🔄 <strong>Chips nullstilt etter GW19.</strong> Du har 1 wildcard tilgjengelig for 2. halvdel.</div>'
    if blank_gws or double_gws:
        html += "<h3>📅 Blank/Double GW-er</h3>"
        for gw, tms in list(blank_gws.items())[:3]:
            html += f'<span class="cb cb-red">⚠️ Blank GW {gw}: {", ".join(tms[:5])}{" m.fl." if len(tms) > 5 else ""}</span>'
        for gw, tms in list(double_gws.items())[:3]:
            html += f'<span class="cb cb-green">🎯 DGW {gw}: {", ".join(tms[:5])}{" m.fl." if len(tms) > 5 else ""}</span>'
    html += "<h3>💎 Dine chips</h3><div class='cg'>"
    for key, chip in chips.items():
        rem = chip.get("remaining", 0)
        sc = "ca" if rem > 0 else "cu"
        st = f"✅ {rem} igjen" if rem > 0 else f"❌ Brukt"
        sug = chip.get("suggestion")
        html += f"<div class='cc {sc}'><div class='ch'><span class='ci'>{chip.get('icon', '❓')}</span><span class='cn'>{chip.get('name', '?')}</span><span class='cs'>{st}</span></div><p class='cd'>{chip.get('desc', '')}</p>"
        if sug:
            gw = sug.get("gw")
            reason = sug.get("reason", "")
            conf = sug.get("confidence", "lav")
            ci = {"høy": "🟢", "middels": "🟡", "lav": "🔴"}.get(conf, "⚪")
            html += f"<div class='csug'><strong>{'Foreslått: GW ' + str(gw) if gw else 'Vent'}</strong> {ci}<p>{reason}</p></div>"
        html += "</div>"
    html += "</div></section>"
    return html


def _section_recommendations(data: dict, config: dict | None = None) -> str:
    captain = data.get("captain", [])
    transfers_in = data.get("transfers_in", [])
    differentials = data.get("differentials", [])
    budget = data.get("budget", [])
    html = "<section id='recommendations'><h2>⭐ Anbefalinger</h2>"

    html += "<h3>🧢 Kapteinsvalg</h3>"
    if captain:
        tl = {1: ("Mest anbefalt", "Trygge valg"), 2: ("Delvis risiko", ""), 3: ("Høy risiko", "Med belegg")}
        for tier in (1, 2, 3):
            tp = [p for p in captain if p.get("tier") == tier]
            if not tp:
                continue
            label, _ = tl.get(tier, ("", ""))
            oa = "open" if tier == 1 else ""
            html += f"<details class='tg' {oa}><summary class='ts ts-{tier}'><span>{label}</span><span class='tc'>{len(tp)}</span></summary><div class='tw'><table class='ft st'><thead><tr><th>#</th><th data-sort='string'>Spiller</th><th data-sort='string'>Pos</th><th data-sort='string'>Klubb</th><th data-sort='float'>Pris</th><th data-sort='float'>Form</th><th data-sort='float'>PPG</th><th data-sort='float'>xGI</th><th data-sort='float'>Eid</th><th data-sort='string'>FDR</th><th data-sort='float'>Score</th></tr></thead><tbody>"
            for i, p in enumerate(tp):
                m = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i + 1, f"{i+1}.")
                html += f"<tr><td>{m}</td><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td class='v'>{p['form']}</td><td>{p['ppg']}</td><td>{p['xGI']}</td><td>{p['selected_by']}%</td><td>{p['opponent_label']}</td><td class='v'>{p['score']}</td></tr>"
            html += "</tbody></table></div></details>"
    else:
        html += "<p>Ingen data.</p>"

    ftw = ""
    if config and config.get("free_transfers", 1) == 0:
        ftw = '<div class="db db-yellow">⚠️ <strong>0 FT igjen.</strong> Alle transfers koster -4.</div>'
    html += f"<h3>📥 Kjøpskandidater</h3>{ftw}"
    if transfers_in:
        tl = {1: ("Mest anbefalt", ""), 2: ("Delvis risiko", ""), 3: ("Høy risiko", "")}
        for tier in (1, 2, 3):
            tp = [p for p in transfers_in if p.get("tier") == tier]
            if not tp:
                continue
            label, _ = tl.get(tier, ("", ""))
            oa = "open" if tier == 1 else ""
            html += f"<details class='tg' {oa}><summary class='ts ts-{tier}'><span>{label}</span><span class='tc'>{len(tp)}</span></summary><div class='tw'><table class='ft st'><thead><tr><th data-sort='string'>Spiller</th><th data-sort='string'>Pos</th><th data-sort='string'>Klubb</th><th data-sort='float'>Pris</th><th data-sort='float'>Form</th><th data-sort='float'>xGI</th><th data-sort='float'>Eid</th><th data-sort='string'>FDR</th></tr></thead><tbody>"
            for p in tp:
                html += f"<tr><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td>{p['form']}</td><td>{p['xGI']}</td><td>{p['selected_by']}%</td><td>{p['opponent_fdr']} {p.get('price_rise_risk', '')}</td></tr>"
            html += "</tbody></table></div></details>"
    else:
        html += "<p>Ingen funnet.</p>"

    html += "<h3>🎯 Differensials (&lt;10% eid)</h3>"
    if differentials:
        rows = "".join(f"<tr><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td>{p['form']}</td><td>{p['xGI']}</td><td>{p['selected_by']}%</td><td>{p['opponent_fdr']}</td></tr>" for p in differentials)
        html += f"<div class='tw'><table class='ft st'><thead><tr><th data-sort='string'>Spiller</th><th data-sort='string'>Pos</th><th data-sort='string'>Klubb</th><th data-sort='float'>Pris</th><th data-sort='float'>Form</th><th data-sort='float'>xGI</th><th data-sort='float'>Eid</th><th data-sort='string'>FDR</th></tr></thead><tbody>{rows}</tbody></table></div>"
    else:
        html += "<p>Ingen funnet.</p>"

    html += "<h3>💰 Budsjettspillere (&lt;£5.0m)</h3>"
    if budget:
        rows = "".join(f"<tr><td>{p['web_name']}</td><td>{p['position']}</td><td>{p['team']}</td><td>{p['price']}</td><td>{p['form']}</td><td>{p['ppg']}</td><td class='v'>{p['value']}</td><td>{p['selected_by']}%</td></tr>" for p in budget)
        html += f"<div class='tw'><table class='ft st'><thead><tr><th data-sort='string'>Spiller</th><th data-sort='string'>Pos</th><th data-sort='string'>Klubb</th><th data-sort='float'>Pris</th><th data-sort='float'>Form</th><th data-sort='float'>PPG</th><th data-sort='float'>Verdi</th><th data-sort='float'>Eid</th></tr></thead><tbody>{rows}</tbody></table></div>"
    else:
        html += "<p>Ingen funnet.</p>"
    html += "</section>"
    return html


# ---------------------------------------------------------------------------
# Hoved-HTML-template — Emerald palette
# ---------------------------------------------------------------------------

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="nb">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>FPL Briefing — GW {gw_num}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&display=swap" rel="stylesheet">
<style>
:root {{
    --bg: #0b0f0e;
    --bg-card: #111615;
    --bg-elevated: #161c19;
    --bg-hover: #181f1b;
    --text: #e0e9e4;
    --text-muted: #6b7a71;
    --text-dim: #3d4a43;
    --accent: #34d399;
    --accent-dim: rgba(52,211,153,0.12);
    --green: #34d399;
    --yellow: #fbbf24;
    --red: #f87171;
    --orange: #fb923c;
    --border: #1a221f;
    --radius: 8px;
    --font: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    --nav-h: 44px;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    background: var(--bg);
    color: var(--text);
    font-family: var(--font);
    font-size: 15px;
    line-height: 1.55;
    padding: 1.25rem;
    padding-top: calc(1.25rem + var(--nav-h) + 16px);
    max-width: 960px;
    margin: 0 auto;
    -webkit-font-smoothing: antialiased;
}}
.section-nav {{
    position: fixed; top: 0; left: 0; right: 0; z-index: 100;
    background: rgba(11,15,14,0.92); backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
    display: flex; gap: 0; overflow-x: auto;
    padding: 0 1rem; height: var(--nav-h); align-items: stretch;
    scrollbar-width: none; -webkit-overflow-scrolling: touch;
}}
.section-nav::-webkit-scrollbar {{ display: none; }}
.nav-btn {{
    flex: 0 0 auto; display: flex; align-items: center; gap: 0.3rem;
    padding: 0 0.7rem; font-size: 0.78rem; font-weight: 500;
    color: var(--text-muted); border-bottom: 2px solid transparent;
    transition: color 0.15s, border-color 0.15s; white-space: nowrap;
    text-decoration: none;
}}
.nav-btn:hover {{ color: var(--text); }}
.nav-btn.active {{ color: var(--accent); border-bottom-color: var(--accent); }}
.nav-btn.hidden {{ display: none; }}
header {{
    display: flex; justify-content: space-between; align-items: flex-end;
    flex-wrap: wrap; gap: 0.5rem; padding: 1.25rem 0 1rem;
    border-bottom: 1px solid var(--border); margin-bottom: 1.25rem;
}}
header h1 {{ font-size: 1.5rem; font-weight: 700; color: var(--text); letter-spacing: -0.02em; }}
header .meta {{ font-size: 0.8rem; color: var(--text-muted); text-align: right; line-height: 1.4; }}
header .meta span {{ display: block; }}
section {{
    background: var(--bg-card); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 1.25rem;
    margin-bottom: 1rem; scroll-margin-top: calc(var(--nav-h) + 16px);
}}
section h2 {{
    font-size: 1.05rem; font-weight: 600; margin-bottom: 0.75rem;
    padding-bottom: 0.6rem; border-bottom: 1px solid var(--border);
    letter-spacing: -0.01em;
}}
section h3 {{
    font-size: 0.9rem; font-weight: 600; margin: 1rem 0 0.5rem;
    color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.04em;
}}
.db {{
    background: var(--accent-dim); border: 1px solid rgba(52,211,153,0.15);
    border-radius: var(--radius); padding: 0.65rem 0.9rem; margin-bottom: 0.75rem;
    display: flex; gap: 0.5rem; align-items: center; flex-wrap: wrap;
    font-size: 0.85rem;
}}
.db-yellow {{ background: rgba(251,191,36,0.08); border-color: rgba(251,191,36,0.15); }}
.db-green {{ background: rgba(52,211,153,0.08); border-color: rgba(52,211,153,0.15); }}
.dl-label {{ font-weight: 600; font-size: 0.85rem; }}
.dl-time {{ font-size: 1rem; font-weight: 700; color: var(--accent); }}
.hint {{ font-size: 0.78rem; color: var(--text-muted); margin-bottom: 0.5rem; }}
.tw {{ overflow-x: auto; margin: 0.5rem 0; }}
.ft {{ width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.82rem; white-space: nowrap; }}
.ft th {{
    background: var(--bg); padding: 0.45rem 0.55rem; text-align: left;
    font-weight: 600; font-size: 0.72rem; text-transform: uppercase;
    letter-spacing: 0.04em; color: var(--text-dim);
    border-bottom: 1px solid var(--border); cursor: pointer;
    user-select: none; position: sticky; top: 0; z-index: 2;
}}
.ft th:hover {{ color: var(--text-muted); }}
.ft th::after {{ content: ' ↕'; font-size: 0.6rem; opacity: 0.2; margin-left: 0.15rem; }}
.ft th.sort-asc::after {{ content: ' ↑'; opacity: 1; color: var(--accent); }}
.ft th.sort-desc::after {{ content: ' ↓'; opacity: 1; color: var(--accent); }}
.ft td {{ padding: 0.38rem 0.55rem; border-bottom: 1px solid rgba(26,34,31,0.6); vertical-align: middle; }}
.ft tr:hover td {{ background: var(--bg-hover); }}
.ft .br td {{ opacity: 0.45; font-style: italic; }}
.nws {{ font-size: 0.75rem; color: var(--yellow); }}
.v {{ font-weight: 600; color: var(--accent); }}
@media (max-width: 640px) {{
    body {{ padding: 0.75rem; padding-top: calc(0.75rem + var(--nav-h) + 10px); }}
    header h1 {{ font-size: 1.2rem; }}
    section {{ padding: 0.9rem; }}
    .ft {{ font-size: 0.72rem; }}
    .ft th, .ft td {{ padding: 0.3rem 0.4rem; }}
}}
footer {{ text-align: center; padding: 2rem 0 1rem; font-size: 0.75rem; color: var(--text-dim); }}
.tg {{ background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius); margin-bottom: 0.6rem; overflow: hidden; }}
.ts {{ padding: 0.5rem 0.85rem; cursor: pointer; font-weight: 600; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center; user-select: none; transition: background 0.1s; }}
.ts:hover {{ background: var(--bg-hover); }}
.ts-1 {{ color: var(--green); }}
.ts-2 {{ color: var(--yellow); }}
.ts-3 {{ color: var(--red); }}
.tc {{ font-size: 0.72rem; color: var(--text-dim); font-weight: 400; background: var(--bg-card); padding: 0.1rem 0.45rem; border-radius: 99px; }}
.tg[open] .ts {{ border-bottom: 1px solid var(--border); }}
.tg .tw {{ margin: 0; padding: 0.1rem 0; }}
.ni {{ display: flex; gap: 0.6rem; padding: 0.55rem 0.85rem; border-bottom: 1px solid rgba(26,34,31,0.5); }}
.ni:last-child {{ border-bottom: none; }}
.ni-icon {{ font-size: 1.1rem; flex-shrink: 0; margin-top: 0.1rem; }}
.ni-body {{ flex: 1; min-width: 0; }}
.ni-body strong {{ font-size: 0.85rem; display: block; margin-bottom: 0.1rem; color: var(--text); }}
.ni-body p {{ font-size: 0.8rem; color: var(--text-muted); margin: 0 0 0.15rem; line-height: 1.4; }}
.ni-src {{ font-size: 0.7rem; color: var(--text-dim); }}
.pos {{ color: var(--green); font-weight: 600; }}
.neg {{ color: var(--red); font-weight: 600; }}
.hw {{ margin: 0.5rem 0; overflow-x: auto; }}
.htbl {{ border-collapse: separate; border-spacing: 2px; font-size: 0.78rem; width: 100%; min-width: 420px; }}
.htbl th {{ padding: 0.35rem 0.4rem; text-align: center; font-weight: 600; font-size: 0.7rem; text-transform: uppercase; color: var(--text-dim); }}
.htbl td {{ padding: 0.3rem 0.35rem; text-align: center; font-size: 0.72rem; white-space: nowrap; border-radius: 4px; }}
.htbl .ht {{ text-align: left; font-weight: 600; font-size: 0.78rem; padding-right: 0.6rem; position: sticky; left: 0; background: var(--bg-card); z-index: 1; }}
.htbl .hs {{ text-align: left; font-size: 0.7rem; color: var(--text-dim); padding-right: 0.6rem; }}
.ho {{ font-weight: 600; margin-right: 0.15rem; }}
.hl {{ font-size: 0.6rem; opacity: 0.6; }}
.h1 {{ background: rgba(52,211,153,0.18); color: var(--green); }}
.h2 {{ background: rgba(52,211,153,0.07); color: #a3e635; }}
.h3 {{ background: rgba(251,191,36,0.08); color: var(--yellow); }}
.h4 {{ background: rgba(251,146,60,0.14); color: var(--orange); }}
.h5 {{ background: rgba(248,113,113,0.18); color: var(--red); }}
.he {{ background: transparent; color: var(--text-dim); opacity: 0.25; }}
.cg {{ display: flex; flex-direction: column; gap: 0.6rem; }}
.cc {{ background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius); padding: 0.75rem 0.9rem; }}
.ca {{ border-left: 3px solid var(--green); }}
.cu {{ border-left: 3px solid var(--text-dim); opacity: 0.6; }}
.ch {{ display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.3rem; }}
.ci {{ font-size: 1.2rem; }}
.cn {{ font-weight: 600; font-size: 0.9rem; flex: 1; }}
.cs {{ font-size: 0.75rem; color: var(--text-dim); }}
.cd {{ font-size: 0.8rem; color: var(--text-muted); margin: 0 0 0.4rem; line-height: 1.4; }}
.csug {{ background: var(--accent-dim); border: 1px solid rgba(52,211,153,0.1); border-radius: var(--radius); padding: 0.45rem 0.7rem; margin-top: 0.3rem; }}
.csug strong {{ font-size: 0.82rem; display: block; margin-bottom: 0.15rem; }}
.csug p {{ font-size: 0.78rem; color: var(--text-muted); margin: 0; line-height: 1.4; }}
.cb {{ display: inline-block; font-size: 0.75rem; padding: 0.25rem 0.55rem; border-radius: var(--radius); margin: 0.2rem; }}
.cb-red {{ background: rgba(248,113,113,0.08); border: 1px solid rgba(248,113,113,0.15); color: var(--red); }}
.cb-green {{ background: rgba(52,211,153,0.08); border: 1px solid rgba(52,211,153,0.15); color: var(--green); }}
</style>
</head>
<body>

<nav id="topnav" class="section-nav">{nav}</nav>

<header>
    <h1>📊 FPL Briefing</h1>
    <div class="meta">
        <span>GW {gw_num}</span>
        <span>🕐 Frist: {deadline_str}</span>
        <span>Sist: {last_updated}</span>
    </div>
</header>

{sections}

<footer>
    <p>Generert av FPL Briefing · Data fra fantasy.premierleague.com</p>
</footer>

<script>
document.querySelectorAll('.st').forEach(table => {{
    table.querySelectorAll('th[data-sort]').forEach((header, col) => {{
        header.addEventListener('click', () => {{
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr'));
            const type = header.dataset.sort;
            const asc = header.classList.contains('sort-asc');
            header.closest('tr').querySelectorAll('th').forEach(h => h.classList.remove('sort-asc', 'sort-desc'));
            header.classList.add(asc ? 'sort-desc' : 'sort-asc');
            rows.sort((a, b) => {{
                const av = (a.children[col]?.textContent || '').trim();
                const bv = (b.children[col]?.textContent || '').trim();
                if (type === 'int') return (parseInt(av)||0) - (parseInt(bv)||0);
                if (type === 'float') return (parseFloat(av.replace(/[£,%]/g,''))||0) - (parseFloat(bv.replace(/[£,%]/g,''))||0);
                return av.localeCompare(bv, 'nb');
            }});
            if (asc) rows.reverse();
            rows.forEach(r => tbody.appendChild(r));
        }});
    }});
}});
document.addEventListener('DOMContentLoaded', () => {{
    const nav = document.getElementById('topnav');
    nav.querySelectorAll('.nav-btn').forEach(btn => {{
        if (!document.getElementById(btn.dataset.section)) btn.classList.add('hidden');
    }});
    const sections = document.querySelectorAll('section[id]');
    const btns = document.querySelectorAll('.nav-btn');
    const update = () => {{
        let cur = '';
        sections.forEach(s => {{ if (s.getBoundingClientRect().top <= 120) cur = s.id; }});
        btns.forEach(b => b.classList.toggle('active', b.dataset.section === cur));
    }};
    window.addEventListener('scroll', update);
    update();
    btns.forEach(b => b.addEventListener('click', e => {{
        e.preventDefault();
        document.getElementById(b.dataset.section)?.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    }}));
}});
</script>
</body>
</html>"""
