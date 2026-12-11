
import json
from pathlib import Path

# Locate upgrade limits
data_path = Path(__file__).resolve().parent.parent / "data" / "upgrade_limits.json"

with open(data_path, "r") as file:
    upgrade_limits = json.load(file)

# Super Troops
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

# Hero pets
pets = [
    "L.A.S.S.I",
    "Electro Owl",
    "Mighty Yak",
    "Unicorn",
    "Frosty",
    "Diggy",
    "Poison Lizard",
    "Phoenix",
    "Spirit Fox",
    "Angry Jelly",
    "Sneezy"
]

# Siege machines
siege_machines = [
    "Wall Wrecker",
    "Battle Blimp",
    "Stone Slammer",
    "Siege Barracks",
    "Log Launcher",
    "Flame Flinger",
    "Battle Drill",
    "Troop Launcher"
]

# Retrieve upgrade information
def get_upgrades(player):
    town_hall = str(player["townHallLevel"])
    limits = upgrade_limits.get(town_hall, {})
    upgrades = []

    for category in ["heroes", "troops", "spells", "heroEquipment"]:
        for unit in player.get(category, []):

            # Exclude Builder Base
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

            # Squad maximum at TH19
            if name.endswith(" Squad") and int(town_hall) == 19:
                max_level = 3

            # Assign display category
            display_category = category

            if name in pets:
                display_category = "pets"

            elif name in siege_machines:
                display_category = "siege machines"

            elif category == "heroEquipment":
                display_category = "equipment"
                max_level = unit.get("maxLevel")

            # Calculate remaining upgrades
            remaining = None

            if max_level is not None:
                remaining = max(0, max_level - level)

            # Store unit information
            upgrades.append({
                "name": name,
                "category": display_category,
                "level": level,
                "max_level": max_level,
                "remaining": remaining
            })

    return upgrades


# Calculate upgrade statistics
def get_statistics(upgrades):

    # Include units with known maximum levels
    known = [
        unit for unit in upgrades
        if unit["max_level"] is not None
        and unit["max_level"] > 0
    ]

    # Total possible upgrade levels
    total_levels = sum(
        max(0, unit["max_level"] - 1)
        for unit in known
    )

    # Completed upgrade levels
    completed_levels = sum(
        max(0, min(unit["level"], unit["max_level"]) - 1)
        for unit in known
    )

    # Remaining upgrades
    remaining = sum(
        unit["remaining"] for unit in known
    )

    # Number of maxed units
    maxed = sum(
        1 for unit in known
        if unit["remaining"] == 0
    )

    # Calculate completion percentage
    completion = 0

    if total_levels > 0:
        completion = completed_levels / total_levels * 100
    elif known:
        completion = 100

    return {
        "completion": completion,
        "remaining": remaining,
        "maxed": maxed,
        "total": len(upgrades),
        "unknown": len(upgrades) - len(known)
    }
