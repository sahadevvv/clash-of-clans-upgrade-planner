import requests # sends requests to API
import os # allows python to access the key
import json #

#Get API key from environment
api_key = os.getenv("COC_API_KEY")

#Get and format player tag
player_tag = input("Enter your player tag: ")
player_tag = player_tag.strip().upper().lstrip("#")

#Build API URL (%23 represents #)
url = "https://api.clashofclans.com/v1/players/%23" + player_tag

#Authenticate and send API request
headers = {"Authorization": "Bearer " + api_key}
response = requests.get(url, headers=headers, timeout=15)

#Load Town Hall upgrade limits
with open("data/upgrade_limits.json", "r") as file:
    upgrade_limits = json.load(file)

#Check if request was successful
if response.status_code == 200:
    player = response.json()
    town_hall = str(player["townHallLevel"])
    limits = upgrade_limits.get(town_hall, {})
    upgrades = [] # ALL UNFINISHED UPGRADES GO HERE


    #PLAYER STATS
    print("Player:", player["name"])
    print("Town Hall:", player["townHallLevel"])
    print("\n")


    #HEROES
    print("Heroes:")
    for hero in player["heroes"]:
        if hero["village"] == "home": #nobody cares about the battle machine and battle copter
            name = hero["name"]
            level = hero["level"]
            max_level = limits.get("heroes", {}).get(name)

            #Calculate remaining upgrades
            if max_level is None:
                print(name, "- Level", level, "- Max unknown")
            elif level >= max_level:
                print(name, "- Level", level, "- MAXED")
            else:
                remaining = max_level - level
                upgrades.append({"name": name, "category": "heroes", "level": level, "max_level": max_level, "remaining": remaining})
                print(name, "- Level", level, "/", max_level, "-", remaining, "upgrades remaining")
    print("\n")


    #TROOPS
    #super troops are shown as level 1 and cannot be individually upgraded so they stay shown as level 1. Their levels are in line with regular troop levels. 
    #super troops are therefore redundant to show and should be filtered out. 
    #unfortunately some super troops don't start with the word super so we have to resort to manual checking.
    super_troops = ["Super Barbarian", "Super Archer", "Super Giant", "Sneaky Goblin", "Super Wall Breaker", "Rocket Balloon", "Super Wizard", "Super Dragon", "Inferno Dragon", "Super Minion", "Super Yeti", "Super Valkyrie", "Super Witch", "Ice Hound", "Super Bowler", "Super Miner", "Super Hog Rider"]

    print("Troops:")
    for troop in player["troops"]:
        if troop["village"] == "home" and troop["name"] not in super_troops: #exclude builder base and super troops
            name = troop["name"]
            level = troop["level"]
            max_level = limits.get("troops", {}).get(name)

            if max_level is None:
                print(name, "- Level", level, "- Max unknown")
            elif level >= max_level:
                print(name, "- Level", level, "- MAXED")
            else:
                remaining = max_level - level
                upgrades.append({"name": name, "category": "troops", "level": level, "max_level": max_level, "remaining": remaining})
                print(name, "- Level", level, "/", max_level, "-", remaining, "upgrades remaining")
    print("\n")


    #SPELLS
    print("Spells:")
    for spell in player["spells"]: #spells don't even exist in builder base battles so one less step is required. 
        name = spell["name"]
        level = spell["level"]
        max_level = limits.get("spells", {}).get(name)

        if max_level is None:
            print(name, "- Level", level, "- Max unknown")
        elif level >= max_level:
            print(name, "- Level", level, "- MAXED")
        else:
            remaining = max_level - level
            upgrades.append({"name": name, "category": "spells", "level": level, "max_level": max_level, "remaining": remaining})
            print(name, "- Level", level, "/", max_level, "-", remaining, "upgrades remaining")

    print("\n")
        #Ask user what to prioritize
    print("What would you like to prioritize?")
    print("1. Heroes")
    print("2. Troops")
    print("3. Spells")
    print("4. Everything")

    choice = input("Enter your choice: ")
    #Validation
    while choice not in ["1", "2", "3", "4"]:
        choice = input("Invalid choice. Enter 1-4: ")

    #Filter upgrades based on user preference
    if choice == "1":
        selected = [u for u in upgrades if u["category"] == "heroes"]
    elif choice == "2":
        selected = [u for u in upgrades if u["category"] == "troops"]
    elif choice == "3":
        selected = [u for u in upgrades if u["category"] == "spells"]
    else:
        selected = upgrades

    #Sorts the upgrades by remaining levels. 
    selected.sort(key=lambda u: u["remaining"], reverse=True)
     

    #Once sorted, show the 5 recommended upgrades.
    print("\n")
    print("Recommended Upgrades:")

    if len(selected) == 0:
        print("No known unfinished upgrades in this category.")
    else:
        for i, upgrade in enumerate(selected[:5], start=1):
            print(i, "-", upgrade["name"], "- Level", upgrade["level"], "/", upgrade["max_level"], "-", upgrade["remaining"], "upgrades remaining")






else:
    print("Error retrieving player data")

