
import json
from pathlib import Path

# Locate data directory
data_path = Path(__file__).resolve().parent.parent / "data"

# Load upgrade limits
with open(data_path / "upgrade_limits.json", "r") as file:
    upgrade_limits = json.load(file)

# Load equipment database
with open(data_path / "equipment.json", "r") as file:
    equipment_database = json.load(file)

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

# Equipment caps by Town Hall
equipment_caps = {
    8:  {"Common": 9,  "Epic": 12, "Legendary": 15},
    9:  {"Common": 9,  "Epic": 12, "Legendary": 15},
    10: {"Common": 12, "Epic": 15, "Legendary": 18},
    11: {"Common": 12, "Epic": 15, "Legendary": 18},
    12: {"Common": 15, "Epic": 18, "Legendary": 21},
    13: {"Common": 15, "Epic": 18, "Legendary": 21},
    14: {"Common": 18, "Epic": 21, "Legendary": 24},
    15: {"Common": 18, "Epic": 24, "Legendary": 27},
    16: {"Common": 18, "Epic": 27, "Legendary": 30},
    17: {"Common": 18, "Epic": 27, "Legendary": 30},
    18: {"Common": 18, "Epic": 27, "Legendary": 33},
    19: {"Common": 18, "Epic": 27, "Legendary": 33}
}

# Build equipment lookup
equipment_lookup = {}

for hero, rarities in equipment_database.items():
    for rarity, items in rarities.items():
        for name in items:
            equipment_lookup[name] = {
                "hero": hero,
                "rarity": rarity
            }


# Retrieve equipment maximum
def get_equipment_max(town_hall, rarity):

    return equipment_caps.get(
        int(town_hall), {}
    ).get(rarity)


# Retrieve all equipment
def get_equipment(player):

    town_hall = player["townHallLevel"]

    owned_equipment = {
        unit["name"]: unit
        for unit in player.get("heroEquipment", [])
        if unit.get("village", "home") == "home"
    }

    equipment = []

    # Include every known equipment piece
    for name, details in equipment_lookup.items():

        owned = name in owned_equipment
        unit = owned_equipment.get(name, {})

        level = unit.get("level", 0)
        rarity = details["rarity"]
        hero = details["hero"]

        max_level = get_equipment_max(
            town_hall,
            rarity
        )

        remaining = None

        if owned and max_level is not None:
            remaining = max(0, max_level - level)

        equipment.append({
            "name": name,
            "category": "equipment",
            "hero": hero,
            "rarity": rarity,
            "owned": owned,
            "level": level,
            "max_level": max_level,
            "remaining": remaining
        })

    # Preserve equipment missing from our database
    for name, unit in owned_equipment.items():

        if name in equipment_lookup:
            continue

        equipment.append({
            "name": name,
            "category": "equipment",
            "hero": "Unknown",
            "rarity": "Unknown",
            "owned": True,
            "level": unit["level"],
            "max_level": None,
            "remaining": None
        })

    return equipment


# Retrieve upgrade information
def get_upgrades(player):

    town_hall = str(player["townHallLevel"])
    limits = upgrade_limits.get(town_hall, {})
    upgrades = []

    for category in ["heroes", "troops", "spells"]:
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

            # Calculate remaining upgrades
            remaining = None

            if max_level is not None:
                remaining = max(0, max_level - level)

            upgrades.append({
                "name": name,
                "category": display_category,
                "level": level,
                "max_level": max_level,
                "remaining": remaining,
                "owned": True
            })

    # Add owned equipment to existing upgrade tracker
    upgrades.extend(
        unit for unit in get_equipment(player)
        if unit["owned"]
    )

    return upgrades


# Calculate upgrade statistics
def get_statistics(upgrades):

    # Exclude unowned units
    tracked = [
        unit for unit in upgrades
        if unit.get("owned", True)
    ]

    # Include units with known maximum levels
    known = [
        unit for unit in tracked
        if unit["max_level"] is not None
        and unit["max_level"] > 0
    ]

    total_levels = sum(
        max(0, unit["max_level"] - 1)
        for unit in known
    )

    completed_levels = sum(
        max(0, min(unit["level"], unit["max_level"]) - 1)
        for unit in known
    )

    remaining = sum(
        unit["remaining"] for unit in known
    )

    maxed = sum(
        1 for unit in known
        if unit["remaining"] == 0
    )

    completion = 0

    if total_levels > 0:
        completion = completed_levels / total_levels * 100
    elif known:
        completion = 100

    return {
        "completion": completion,
        "remaining": remaining,
        "maxed": maxed,
        "total": len(tracked),
        "unknown": len(tracked) - len(known)
    }


# Calculate equipment collection statistics
def get_equipment_statistics(player):

    equipment = get_equipment(player)

    owned = sum(
        1 for unit in equipment
        if unit["owned"]
    )

    total = len(equipment)

    return {
        "owned": owned,
        "unowned": total - owned,
        "total": total,
        "completion": owned / total * 100 if total else 0
    }
