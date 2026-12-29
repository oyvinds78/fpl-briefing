"""
Generer syntetisk FPL-data for testing uten internett.

Produserer et bootstrap-datasett som ligner på det ekte FPL APIet
og fixtures. Bruk: python update.py --mock
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

CACHE_DIR = Path(__file__).resolve().parent.parent / "cache"

# ---------------------------------------------------------------------------
# Klubbdata (Premier League 2024/25)
# ---------------------------------------------------------------------------

TEAMS = [
    {"id": 1, "name": "Arsenal", "short_name": "ARS", "strength": 5},
    {"id": 2, "name": "Aston Villa", "short_name": "AVL", "strength": 4},
    {"id": 3, "name": "Bournemouth", "short_name": "BOU", "strength": 3},
    {"id": 4, "name": "Brentford", "short_name": "BRE", "strength": 3},
    {"id": 5, "name": "Brighton", "short_name": "BRI", "strength": 3},
    {"id": 6, "name": "Chelsea", "short_name": "CHE", "strength": 4},
    {"id": 7, "name": "Crystal Palace", "short_name": "CRY", "strength": 3},
    {"id": 8, "name": "Everton", "short_name": "EVE", "strength": 3},
    {"id": 9, "name": "Fulham", "short_name": "FUL", "strength": 3},
    {"id": 10, "name": "Ipswich", "short_name": "IPS", "strength": 2},
    {"id": 11, "name": "Leicester", "short_name": "LEI", "strength": 2},
    {"id": 12, "name": "Liverpool", "short_name": "LIV", "strength": 5},
    {"id": 13, "name": "Man City", "short_name": "MCI", "strength": 5},
    {"id": 14, "name": "Man Utd", "short_name": "MUN", "strength": 4},
    {"id": 15, "name": "Newcastle", "short_name": "NEW", "strength": 4},
    {"id": 16, "name": "Nott'm Forest", "short_name": "NFO", "strength": 3},
    {"id": 17, "name": "Southampton", "short_name": "SOU", "strength": 2},
    {"id": 18, "name": "Spurs", "short_name": "TOT", "strength": 4},
    {"id": 19, "name": "West Ham", "short_name": "WHU", "strength": 3},
    {"id": 20, "name": "Wolves", "short_name": "WOL", "strength": 3},
]

# ---------------------------------------------------------------------------
# Spillere
# ---------------------------------------------------------------------------

STAR_PLAYERS = [
    # (first, last, element_type, team_id, price, form, ppg, xGI, status)
    ("Erling", "Haaland", 4, 13, 150, 8.5, 9.2, 1.8, "a"),
    ("Mohamed", "Salah", 3, 12, 125, 7.8, 8.1, 1.5, "a"),
    ("Bukayo", "Saka", 3, 1, 105, 6.5, 6.8, 1.2, "a"),
    ("Cole", "Palmer", 3, 6, 110, 7.2, 7.5, 1.4, "a"),
    ("Alexander", "Isak", 4, 15, 85, 6.0, 6.5, 1.0, "a"),
    ("Son", "Heung-min", 3, 18, 100, 5.8, 6.0, 0.9, "a"),
    ("Phil", "Foden", 3, 13, 95, 4.5, 5.2, 0.8, "a"),
    ("Martin", "Ødegaard", 3, 1, 85, 5.2, 5.5, 0.8, "a"),
    ("Bruno", "Fernandes", 3, 14, 85, 4.8, 5.0, 0.7, "a"),
    ("Kevin", "De Bruyne", 3, 13, 95, 3.5, 4.5, 0.6, "d"),
    ("Darwin", "Núñez", 4, 12, 75, 3.2, 3.8, 0.5, "a"),
    ("Trent", "Alexander-Arnold", 2, 12, 70, 4.5, 4.8, 0.4, "a"),
    ("Virgil", "van Dijk", 2, 12, 65, 4.0, 4.2, 0.3, "a"),
    ("William", "Saliba", 2, 1, 60, 4.2, 4.0, 0.2, "a"),
    ("Gabriel", "Magalhães", 2, 1, 60, 3.8, 3.5, 0.2, "a"),
    ("Rúben", "Dias", 2, 13, 55, 3.5, 3.2, 0.2, "a"),
    ("Kyle", "Walker", 2, 13, 50, 3.0, 3.0, 0.1, "a"),
    ("Andrew", "Robertson", 2, 12, 65, 3.8, 3.5, 0.3, "a"),
    ("Alisson", "Becker", 1, 12, 55, 4.5, 4.2, 0.0, "a"),
    ("David", "Raya", 1, 1, 55, 4.2, 4.0, 0.0, "a"),
    ("Ederson", "Santana", 1, 13, 55, 4.0, 3.8, 0.0, "a"),
    ("Jarrod", "Bowen", 3, 19, 75, 5.5, 5.8, 0.8, "a"),
    ("Eberechi", "Eze", 3, 7, 65, 4.5, 5.0, 0.6, "a"),
    ("Bryan", "Mbeumo", 3, 4, 70, 5.0, 5.2, 0.7, "a"),
    ("Antoine", "Semenyo", 3, 3, 55, 4.2, 4.5, 0.5, "a"),
    ("Morgan", "Rogers", 3, 2, 50, 4.0, 4.2, 0.5, "a"),
    ("Chris", "Wood", 4, 16, 65, 5.5, 5.8, 0.9, "a"),
    ("Matheus", "Cunha", 4, 20, 70, 5.0, 5.5, 0.8, "a"),
    ("Yoane", "Wissa", 4, 4, 60, 4.8, 5.0, 0.7, "a"),
    ("Dominic", "Solanke", 4, 18, 75, 4.5, 5.0, 0.7, "a"),
    ("Raúl", "Jiménez", 4, 9, 55, 3.5, 3.8, 0.4, "a"),
    ("Kieran", "Trippier", 2, 15, 60, 3.2, 3.5, 0.3, "d"),
    ("Luke", "Shaw", 2, 14, 50, 0.0, 0.0, 0.0, "i"),
    ("Tyler", "Dibling", 3, 17, 45, 3.5, 3.8, 0.4, "a"),
    ("Adam", "Armstrong", 4, 17, 55, 2.8, 3.0, 0.3, "a"),
    ("Rico", "Lewis", 2, 13, 45, 2.5, 2.8, 0.1, "a"),
    ("Josko", "Gvardiol", 2, 13, 55, 3.2, 3.0, 0.2, "a"),
    ("Kai", "Havertz", 3, 1, 80, 5.0, 5.5, 0.8, "a"),
    ("Leandro", "Trossard", 3, 1, 70, 4.2, 4.5, 0.6, "a"),
    ("Gabriel", "Jesus", 4, 1, 70, 2.5, 3.0, 0.4, "i"),
    ("Marcus", "Rashford", 3, 14, 75, 2.0, 2.5, 0.3, "a"),
    ("Alejandro", "Garnacho", 3, 14, 55, 3.5, 4.0, 0.5, "a"),
    ("Rasmus", "Højlund", 4, 14, 65, 2.5, 3.0, 0.4, "a"),
    ("Nicolas", "Jackson", 4, 6, 75, 4.5, 5.0, 0.7, "a"),
    ("Enzo", "Fernández", 3, 6, 55, 3.0, 3.2, 0.3, "a"),
    ("Malo", "Gusto", 2, 6, 50, 3.5, 3.2, 0.2, "a"),
    ("Reece", "James", 2, 6, 50, 0.5, 1.0, 0.1, "i"),
    ("Pedro", "Porro", 2, 18, 55, 3.8, 3.5, 0.2, "a"),
    ("Cristian", "Romero", 2, 18, 55, 3.0, 3.0, 0.2, "d"),
    ("James", "Maddison", 3, 18, 75, 4.0, 4.5, 0.6, "a"),
    ("Brennan", "Johnson", 3, 18, 60, 4.5, 4.8, 0.6, "a"),
    ("Dejan", "Kulusevski", 3, 18, 65, 4.2, 4.5, 0.5, "a"),
    ("Richarlison", "Andrade", 4, 18, 65, 2.0, 2.5, 0.3, "d"),
    ("Anthony", "Gordon", 3, 15, 70, 5.0, 5.2, 0.7, "a"),
    ("Alexander", "Murphy", 3, 15, 50, 3.5, 3.8, 0.4, "a"),
    ("Lewis", "Hall", 2, 15, 45, 2.5, 2.8, 0.1, "a"),
    ("Nick", "Pope", 1, 15, 50, 3.8, 3.5, 0.0, "a"),
    ("Diogo", "Jota", 3, 12, 75, 3.5, 4.0, 0.5, "d"),
    ("Darwin", "Núñez", 4, 12, 75, 3.0, 3.5, 0.5, "a"),
    ("Cody", "Gakpo", 3, 12, 70, 3.8, 4.0, 0.5, "a"),
    ("Dominik", "Szoboszlai", 3, 12, 65, 3.5, 3.8, 0.4, "a"),
    ("Luis", "Díaz", 3, 12, 75, 4.5, 5.0, 0.7, "a"),
    ("Ibrahima", "Konaté", 2, 12, 50, 3.0, 3.0, 0.1, "a"),
    ("Amad", "Diallo", 3, 14, 50, 3.5, 3.8, 0.4, "a"),
    ("Kobbie", "Mainoo", 3, 14, 45, 2.5, 2.8, 0.2, "a"),
    ("Leny", "Yoro", 2, 14, 45, 2.0, 2.2, 0.1, "i"),
    ("Diogo", "Dalot", 2, 14, 50, 2.8, 3.0, 0.1, "a"),
    ("Noussair", "Mazraoui", 2, 14, 50, 2.5, 2.8, 0.1, "a"),
    ("Joshua", "Zirkzee", 4, 14, 60, 2.0, 2.5, 0.3, "a"),
    ("Leon", "Bailey", 3, 2, 55, 2.5, 3.0, 0.3, "d"),
    ("Ollie", "Watkins", 4, 2, 90, 6.0, 6.5, 1.0, "a"),
    ("Youri", "Tielemans", 3, 2, 55, 3.0, 3.2, 0.3, "a"),
    ("John", "McGinn", 3, 2, 55, 2.8, 3.0, 0.2, "a"),
    ("Pau", "Torres", 2, 2, 50, 3.0, 2.8, 0.1, "a"),
    ("Emiliano", "Martínez", 1, 2, 50, 3.5, 3.2, 0.0, "a"),
    ("Dwight", "McNeil", 3, 8, 55, 3.5, 3.8, 0.4, "a"),
    ("Jarrad", "Branthwaite", 2, 8, 45, 2.5, 2.8, 0.1, "a"),
    ("Jordan", "Pickford", 1, 8, 50, 3.2, 3.0, 0.0, "a"),
    ("Dominic", "Calvert-Lewin", 4, 8, 55, 2.5, 3.0, 0.3, "a"),
    ("James", "Tarkowski", 2, 8, 45, 2.0, 2.5, 0.1, "a"),
    ("Iliman", "Ndiaye", 3, 8, 50, 3.0, 3.5, 0.3, "a"),
    ("Carlos", "Baleba", 3, 5, 50, 2.5, 2.8, 0.2, "a"),
    ("Kaoru", "Mitoma", 3, 5, 65, 4.5, 4.8, 0.6, "a"),
    ("João", "Pedro", 4, 5, 60, 4.0, 4.5, 0.6, "a"),
    ("Danny", "Welbeck", 4, 5, 55, 3.5, 3.8, 0.4, "d"),
    ("Lewis", "Dunk", 2, 5, 50, 2.5, 2.8, 0.1, "a"),
    ("Jan Paul", "van Hecke", 2, 5, 45, 2.0, 2.5, 0.1, "a"),
    ("Bart", "Verbruggen", 1, 5, 50, 3.0, 3.0, 0.0, "a"),
    ("Dan", "Burn", 2, 15, 45, 2.0, 2.5, 0.1, "a"),
    ("Joelinton", "Cassio", 3, 15, 60, 3.0, 3.5, 0.3, "a"),
    ("Bruno", "Guimarães", 3, 15, 60, 3.5, 3.8, 0.3, "a"),
    ("Sandro", "Tonali", 3, 15, 55, 3.0, 3.2, 0.2, "a"),
    ("Harvey", "Barnes", 3, 15, 60, 3.5, 4.0, 0.4, "a"),
    ("Callum", "Wilson", 4, 15, 70, 2.5, 3.0, 0.4, "i"),
    ("Elliot", "Anderson", 3, 16, 50, 3.5, 3.8, 0.4, "a"),
    ("Anthony", "Elanga", 3, 16, 55, 3.0, 3.5, 0.4, "a"),
    ("Morgan", "Gibbs-White", 3, 16, 60, 4.0, 4.2, 0.5, "a"),
    ("Taiwo", "Awoniyi", 4, 16, 55, 2.5, 3.0, 0.3, "d"),
    ("Murillo", "Santiago", 2, 16, 45, 2.5, 2.8, 0.1, "a"),
    ("Nikola", "Milenković", 2, 16, 45, 2.0, 2.5, 0.1, "a"),
    ("Matz", "Sels", 1, 16, 50, 3.5, 3.2, 0.0, "a"),
    ("Andreas", "Pereira", 3, 9, 55, 3.5, 3.8, 0.4, "a"),
    ("Emile", "Smith Rowe", 3, 9, 55, 3.0, 3.5, 0.4, "a"),
    ("Alex", "Iwobi", 3, 9, 50, 3.5, 3.8, 0.4, "a"),
    ("Harry", "Wilson", 3, 9, 50, 2.5, 3.0, 0.3, "i"),
    ("Rodrigo", "Muniz", 4, 9, 55, 2.5, 3.0, 0.3, "a"),
    ("Antonee", "Robinson", 2, 9, 50, 3.0, 3.0, 0.2, "a"),
    ("Calvin", "Bassey", 2, 9, 45, 2.0, 2.5, 0.1, "a"),
    ("Bernd", "Leno", 1, 9, 50, 3.5, 3.2, 0.0, "a"),
    ("Sasa", "Kalajdzic", 4, 20, 50, 1.5, 2.0, 0.2, "i"),
    ("Matheus", "Cunha", 4, 20, 70, 5.0, 5.5, 0.8, "a"),
    ("Rayan", "Aït-Nouri", 2, 20, 50, 3.0, 3.0, 0.2, "a"),
    ("Nélson", "Semedo", 2, 20, 45, 2.5, 2.8, 0.1, "a"),
    ("João", "Gomes", 3, 20, 50, 2.5, 3.0, 0.2, "a"),
    ("José", "Sá", 1, 20, 50, 2.5, 2.8, 0.0, "a"),
    ("Max", "Kilman", 2, 19, 50, 2.5, 2.8, 0.1, "a"),
    ("Aaron", "Wan-Bissaka", 2, 19, 45, 2.0, 2.5, 0.1, "a"),
    ("Tomáš", "Souček", 3, 19, 55, 3.0, 3.5, 0.3, "a"),
    ("Lucas", "Paquetá", 3, 19, 60, 3.0, 3.5, 0.3, "a"),
    ("Mohammed", "Kudus", 3, 19, 65, 4.0, 4.5, 0.6, "a"),
    ("Michail", "Antonio", 4, 19, 60, 2.0, 2.5, 0.3, "i"),
    ("Alphonse", "Areola", 1, 19, 45, 2.5, 2.8, 0.0, "a"),
    ("Mikkel", "Damsgaard", 3, 4, 50, 3.0, 3.2, 0.3, "a"),
    ("Keane", "Lewis-Potter", 3, 4, 50, 2.5, 3.0, 0.3, "a"),
    ("Vitaly", "Janelt", 3, 4, 50, 2.0, 2.5, 0.2, "a"),
    ("Ethan", "Pinnock", 2, 4, 45, 2.5, 2.8, 0.1, "a"),
    ("Mark", "Flekken", 1, 4, 50, 3.0, 3.0, 0.0, "a"),
    ("Nathan", "Collins", 2, 4, 45, 2.0, 2.5, 0.1, "a"),
    ("Dominic", "Solanke", 4, 18, 75, 4.5, 5.0, 0.7, "a"),
    ("Timo", "Werner", 4, 18, 60, 1.5, 2.0, 0.2, "a"),
    ("Pape", "Sarr", 3, 18, 55, 3.0, 3.5, 0.4, "a"),
    ("Yves", "Bissouma", 3, 18, 50, 2.0, 2.5, 0.1, "a"),
    ("Micky", "van de Ven", 2, 18, 55, 3.5, 3.0, 0.1, "d"),
    ("Destiny", "Udogie", 2, 18, 50, 3.0, 3.0, 0.2, "a"),
    ("Guglielmo", "Vicario", 1, 18, 50, 3.5, 3.2, 0.0, "a"),
    ("Tyler", "Adams", 3, 3, 50, 2.5, 2.8, 0.2, "a"),
    ("Justin", "Kluivert", 3, 3, 55, 3.5, 3.8, 0.4, "a"),
    ("Marcus", "Tavernier", 3, 3, 55, 3.0, 3.5, 0.4, "a"),
    ("Dango", "Ouattara", 3, 3, 50, 2.5, 3.0, 0.3, "a"),
    ("Evanilson", "Batista", 4, 3, 60, 3.0, 3.5, 0.4, "d"),
    ("Dean", "Huijsen", 2, 3, 45, 2.5, 2.8, 0.1, "a"),
    ("Ilya", "Zabarnyi", 2, 3, 45, 2.0, 2.5, 0.1, "a"),
    ("Kepa", "Arrizabalaga", 1, 3, 50, 3.0, 3.0, 0.0, "a"),
    ("Adam", "Wharton", 3, 7, 50, 2.5, 2.8, 0.2, "a"),
    ("Jean-Philippe", "Mateta", 4, 7, 65, 4.0, 4.5, 0.6, "a"),
    ("Eberechi", "Eze", 3, 7, 65, 4.5, 5.0, 0.6, "a"),
    ("Ismaïla", "Sarr", 3, 7, 55, 3.0, 3.5, 0.4, "a"),
    ("Daniel", "Muñoz", 2, 7, 50, 2.5, 3.0, 0.2, "a"),
    ("Marc", "Guéhi", 2, 7, 50, 2.5, 2.8, 0.1, "a"),
    ("Dean", "Henderson", 1, 7, 45, 3.0, 2.8, 0.0, "a"),
    ("Liam", "Delap", 4, 10, 55, 3.0, 3.5, 0.4, "a"),
    ("Omari", "Hutchinson", 3, 10, 50, 2.5, 3.0, 0.3, "a"),
    ("Sam", "Morsy", 3, 10, 45, 2.0, 2.5, 0.1, "a"),
    ("Cameron", "Burgess", 2, 10, 40, 2.0, 2.2, 0.1, "a"),
    ("Arijanet", "Muric", 1, 10, 45, 2.0, 2.5, 0.0, "a"),
    ("Leif", "Davis", 2, 10, 45, 2.5, 2.8, 0.1, "a"),
    ("Jamie", "Vardy", 4, 11, 55, 3.5, 3.8, 0.5, "a"),
    ("Stephy", "Mavididi", 3, 11, 50, 2.5, 3.0, 0.3, "a"),
    ("Facundo", "Buonanotte", 3, 11, 50, 3.0, 3.5, 0.4, "a"),
    ("Abdul", "Fatawu", 3, 11, 50, 2.5, 3.0, 0.3, "i"),
    ("Harry", "Winks", 3, 11, 45, 2.0, 2.5, 0.1, "a"),
    ("Wout", "Faes", 2, 11, 45, 2.0, 2.5, 0.1, "a"),
    ("Mads", "Hermansen", 1, 11, 50, 3.0, 3.0, 0.0, "a"),
    ("Ben", "Brereton Díaz", 4, 17, 55, 3.0, 3.5, 0.4, "a"),
    ("Flynn", "Downes", 3, 17, 45, 2.5, 2.8, 0.2, "a"),
    ("Joe", "Aribo", 3, 17, 50, 2.0, 2.5, 0.2, "a"),
    ("Jan", "Bednarek", 2, 17, 40, 2.0, 2.2, 0.1, "a"),
    ("Kyle", "Walker-Peters", 2, 17, 45, 2.5, 2.8, 0.1, "a"),
    ("Aaron", "Ramsdale", 1, 17, 50, 3.0, 3.0, 0.0, "a"),
]


def _generate_element_types() -> list[dict]:
    return [
        {"id": 1, "singular_name": "Goalkeeper", "plural_name": "Goalkeepers",
         "singular_name_short": "GK", "plural_name_short": "GKs"},
        {"id": 2, "singular_name": "Defender", "plural_name": "Defenders",
         "singular_name_short": "DEF", "plural_name_short": "DEFs"},
        {"id": 3, "singular_name": "Midfielder", "plural_name": "Midfielders",
         "singular_name_short": "MID", "plural_name_short": "MIDs"},
        {"id": 4, "singular_name": "Forward", "plural_name": "Forwards",
         "singular_name_short": "FWD", "plural_name_short": "FWDs"},
    ]


def _generate_events() -> list[dict]:
    """Generer 38 GW-er med mock-data."""
    events = []
    for i in range(1, 39):
        is_current = i == 28
        is_next = i == 29
        deadline = f"2025-04-{5 + i:02d}T13:30:00Z"
        events.append({
            "id": i,
            "name": f"Gameweek {i}",
            "deadline_time": deadline,
            "is_current": is_current,
            "is_next": is_next,
            "is_previous": i == 27,
            "finished": i < 28,
            "data_checked": i < 28,
        })
    return events


def _generate_players() -> list[dict]:
    """Bygg FPL-format elementer fra STAR_PLAYERS."""
    players = []
    for idx, (first, last, etype, team, price, form, ppg, xgi, status) in enumerate(
        STAR_PLAYERS, start=1
    ):
        total_points = int(ppg * 20 + random.uniform(-5, 5))
        minutes = int(random.uniform(500, 1800))
        threat = random.uniform(20, 120)
        creativity = random.uniform(20, 100)
        influence = random.uniform(20, 100)
        ict = round((threat + creativity + influence) / 100, 1)
        selected = random.uniform(0.5, 25.0)
        transfers_in = int(random.uniform(10000, 200000))
        transfers_out = int(random.uniform(5000, 100000))

        # Gjør noen spillere rød-gule
        chance = None
        news = None
        if status == "d":
            chance = random.choice([25, 50, 75])
            news = "Tvilsom — trener avgjør før kamp"
        elif status == "i":
            chance = 0
            news = random.choice([
                "Hamstringskade — ute i 2-3 uker",
                "Ankelproblemer — returnerer om 1 uke",
                "Lårskade — under medisinsk vurdering",
                "Sykdom — daglig vurdering",
            ])
        elif status == "n":
            chance = 0
            news = "Internasjonal turnering — utilgjengelig"

        players.append({
            "id": idx,
            "code": 10000 + idx,
            "first_name": first,
            "second_name": last,
            "web_name": last if len(last) > 2 else first,
            "element_type": etype,
            "team": team,
            "now_cost": price,
            "form": f"{form:.1f}",
            "points_per_game": f"{ppg:.1f}",
            "total_points": total_points,
            "minutes": minutes,
            "goals_scored": int(form * 1.5),
            "assists": int(form),
            "clean_sheets": int(form * 0.5) if etype <= 2 else 0,
            "goals_conceded": int(minutes / 90 * 1.2),
            "own_goals": 0,
            "penalties_saved": 0,
            "penalties_missed": 0,
            "yellow_cards": random.randint(0, 6),
            "red_cards": 1 if idx in (42, 85) else 0,  # noen suspendert
            "saves": random.randint(0, 40) if etype == 1 else 0,
            "bonus": random.randint(0, 12),
            "bps": random.randint(50, 400),
            "influence": f"{influence:.1f}",
            "creativity": f"{creativity:.1f}",
            "threat": f"{threat:.1f}",
            "ict_index": f"{ict:.1f}",
            "expected_goals": round(xgi * 0.6, 2),
            "expected_assists": round(xgi * 0.4, 2),
            "expected_goal_involvements": round(xgi, 2),
            "expected_goals_conceded": round(1.5 if etype <= 2 else 0.3, 2),
            "selected_by_percent": f"{selected:.1f}",
            "transfers_in_event": transfers_in,
            "transfers_out_event": transfers_out,
            "transfers_in": int(transfers_in * 1.5),
            "transfers_out": int(transfers_out * 1.5),
            "status": status,
            "chance_of_playing_this_round": chance,
            "chance_of_playing_next_round": chance,
            "news": news,
            "news_added": "2025-04-01T12:00:00Z" if news else None,
            "ep_this": f"{xgi:.1f}",
            "ep_next": f"{xgi:.1f}",
            "cost_change_start": 0,
            "cost_change_event": 0,
            "cost_change_start_fall": 0,
            "cost_change_event_fall": 0,
            "in_dreamteam": False,
            "dreamteam_count": 0,
            "element_type": etype,
            "team": team,
        })
    return players


def _generate_fixtures() -> list[dict]:
    """Generer 380 kamper (20 lag × 38 GW / 2)."""
    fixtures = []
    fixture_id = 0

    # Enkel round-robin: hvert lag møter hverandre 2 ganger
    # Forenklet: generer 10 kamper per GW
    for gw in range(1, 39):
        home_teams = list(range(1, 21))
        random.shuffle(home_teams)
        for i in range(0, 20, 2):
            if i + 1 >= len(home_teams):
                break
            fixture_id += 1
            home = home_teams[i]
            away = home_teams[i + 1]
            # FDR: difficulty for hjemme- og bortelag
            h_strength = TEAMS[home - 1]["strength"]
            a_strength = TEAMS[away - 1]["strength"]
            h_diff = max(1, min(5, 6 - h_strength + 2))  # lettere for sterke lag
            a_diff = max(1, min(5, 6 - a_strength + 2))
            fixtures.append({
                "id": fixture_id,
                "event": gw,
                "team_h": home,
                "team_a": away,
                "team_h_difficulty": h_diff if h_diff <= 5 else 5,
                "team_a_difficulty": a_diff if a_diff <= 5 else 5,
                "kickoff_time": f"2025-04-{5 + gw:02d}T15:00:00Z",
                "started": gw < 28,
                "finished": gw < 28,
                "team_h_score": random.randint(0, 4) if gw < 28 else None,
                "team_a_score": random.randint(0, 4) if gw < 28 else None,
                "code": 50000 + fixture_id,
                "stats": [],
            })
    return fixtures


def generate_all() -> dict:
    """Generer komplett mock-datasett og cache til disk."""
    data = {
        "events": _generate_events(),
        "teams": TEAMS,
        "elements": _generate_players(),
        "element_types": _generate_element_types(),
        "total_players": 12000000,
    }

    # Skriv bootstrap
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    bp_path = CACHE_DIR / "bootstrap-static.json"
    with open(bp_path, "w") as f:
        json.dump(data, f)
    print(f"   ✅ Mock bootstrap: {len(data['elements'])} spillere → {bp_path}")

    # Skriv fixtures
    fixtures = _generate_fixtures()
    fx_path = CACHE_DIR / "fixtures.json"
    with open(fx_path, "w") as f:
        json.dump(fixtures, f)
    print(f"   ✅ Mock fixtures: {len(fixtures)} kamper → {fx_path}")

    return data


if __name__ == "__main__":
    generate_all()
