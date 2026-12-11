
import json
from pathlib import Path

# Locate the upgrade limits file
data_path = Path(__file__).resolve().parent.parent / "data" / "upgrade_limits.json"

with open(data_path, "r") as file:
    upgrade_limits = json.load(file)

# Super Troops cannot be upgraded independently
super_troops = [
    "Super Barbarian",
    "Super Archer",
    "Super Giant",
    "Sneaky Goblin",
    "Super Wall Breaker",
    "Rocket Balloon",
    "Super Wizard",
    "Super Dragon",
    "Inferno Dragon",
    "Super Minion",
    "Super Yeti",
    "Super Valkyrie",
    "Super Witch",
    "Ice Hound",
    "Super Bowler",
    "Super Miner",
    "Super Hog Rider"
]

def get_upgrades(player):
    town_hall = str(player["townHallLevel"])
    limits = upgrade_limits.get(town_hall, {})
    upgrades = []

    # Process heroes, troops and spells
    for category in ["heroes", "troops", "spells"]:
        for unit in player.get(category, []):

            # Exclude Builder Base units
            if unit.get("village", "home") != "home":
                continue

            name = unit["name"]

            # Exclude Super Troops
            if name in super_troops:
                continue

            # Exclude squads below TH19
            if name.endswith(" Squad") and int(town_hall) < 19:
                continue

            level = unit["level"]
            max_level = limits.get(category, {}).get(name)

            # Squads can reach level 2 at TH19
            if name.endswith(" Squad") and int(town_hall) == 19:
                max_level = 2

            # Calculate remaining upgrades
            remaining = None

            if max_level is not None:
                remaining = max(0, max_level - level)

            # Store unit information
            upgrades.append({
                "name": name,
                "category": category,
                "level": level,
                "max_level": max_level,
                "remaining": remaining
            })

    return upgrades
