# 📊 FPL Briefing

Pre-gameweek briefing-side for Fantasy Premier League.
Norsk språk, dark mode, mobilvennlig. Null eksterne avhengigheter.

🌐 **Live:** https://oyvinds78.github.io/fpl-briefing/

## Kom i gang

```bash
git clone https://github.com/oyvinds78/fpl-briefing
cd fpl-briefing
# Fyll inn team ID i config.json
python3 update.py
open docs/index.html
```

**Ingen pip install.** Kun Python standard library.

## Kommandoer

| Kommando | Hva |
|---|---|
| `python3 update.py` | Full oppdatering |
| `python3 update.py --mock` | Offline test |
| `python3 update.py --bust-cache` | Tøm cache |
| `python3 update.py --gw 30` | Spesifiser GW |

## Automatisk oppdatering

GitHub Actions kjører `update.py` torsdag–lørdag før deadline.
Kan også kjøres manuelt fra Actions-fanen.

## Datakilder

- [FPL API](https://fantasy.premierleague.com/api/) — offentlig

## Seksjoner

- GW-oversikt med deadline og fixtures
- Mitt lag (fargekodet 🟢🟡🔴)
- Skader og tilgjengelighet
- Suspensjoner
- Nyhetsdigest (prisendringer, form, xGI, bonustrender)
- Fixture heatmap (6 GW × 20 lag + dine spillere)
- Form og trender (xGI vs actual, price changes)
- Chips planner
- Kapteinsanbefalinger (3 risikonivåer)
- Overføringsmål, differensials, budsjettspillere
