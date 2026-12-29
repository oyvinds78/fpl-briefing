# 📊 FPL Briefing

Pre-gameweek briefing-side for Fantasy Premier League.
Norsk språk, dark mode, mobilvennlig. Null eksterne avhengigheter.

## Kom i gang

```bash
# 1. Klon repoet
git clone <url>
cd fpl-briefing

# 2. Fyll inn din FPL team ID
nano config.json
# → sett "team_id": 1234567 (din manager-ID)

# 3. Kjør
python3 update.py

# 4. Åpne site/index.html i en browser
```

**Ingen pip install.** Skriptet bruker kun Python standard library.

## Offline testing

```bash
python3 update.py --mock
```
Genererer syntetiske data slik at du kan se hvordan siden ser ut uten internett.

## Kommandoer

| Kommando | Hva |
|---|---|
| `python3 update.py` | Full oppdatering (krever nett) |
| `python3 update.py --mock` | Bruk mockdata (offline) |
| `python3 update.py --bust-cache` | Tøm cache før kjøring |
| `python3 update.py --gw 30` | Spesifiser GW (f.eks. GW 30) |

## Output

```
site/
├── index.html          # Siste GW (åpne denne)
├── data.json           # Metadata
├── gw/
│   └── 29/
│       └── index.html  # Arkivert per GW
└── assets/
    └── style.css       # (innebygd i HTML for MVP)
```

## Datakilder

- [FPL API](https://fantasy.premierleague.com/api/) — offentlig, ingen API-nøkkel
- Data caches i `cache/` i 10 minutter

## Planlagte seksjoner (MVP)

- [x] GW-oversikt med deadline og fixtures
- [x] Mitt lag (krever team_id i config)
- [x] Skader og tilgjengelighet
- [x] Suspensjoner
- [x] Kapteinsanbefalinger (topp 8)
- [x] Overføringsmål (kjøp/salg)
- [x] Differensials (<10% eid)
- [x] Budsjettspillere (<£5.0m)
- [ ] Press conference digest
- [ ] Form and trends (xGI vs actual)
- [ ] Fixture difficulty heatmap
- [ ] Chips planner
- [ ] Mini-league view
- [ ] Devil's advocate

## Automatisering (kommer)

Kjør via cron:
```cron
0 6 * * 4,5,6 cd /sti/til/fpl-briefing && python3 update.py
```
