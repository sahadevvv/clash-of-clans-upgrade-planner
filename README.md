# Clash of Clans Upgrade Planner

A Python tool that tracks Clash of Clans upgrades and recommends what to prioritize using live player data.

The Problem
Clash of Clans has hundreds of upgrades, making it difficult for players to track their progress and decide what to upgrade next. Players often have to manually search for maximum levels for their Town Hall and compare them with their current levels.
The goal of this project is to automate this process and provide personalized upgrade recommendations based on player preferences.

How It Works:
The program asks the user for their Clash of Clans player tag and retrieves their account information using the official Clash of Clans API.
The program then compares the player's current hero, troop, and spell levels with Town Hall-specific maximum levels stored in a local JSON file. Builder Base units and super troops are filtered out because they are not relevant to the upgrade planner.
Unfinished upgrades are stored in a list of dictionaries. The user selects which category they want to prioritize, and the program sorts the upgrades based on how many levels are remaining. The five highest-priority upgrades are then displayed.

System Diagram:
![System Diagram](docs/system_diagram.png)

MVP Features:
- Retrieve live player information.
- Display hero, troop, and spell levels.
- Filter out Builder Base units and super troops.
- Support multiple Town Hall levels.
- Identify maxed units.
- Calculate remaining upgrades.
- Generate personalized upgrade recommendations.
- Handle invalid API requests and menu selections.

Tech Stack:

- Language: Python 3
- Libraries: requests, json, os
- Tools: Git, GitHub, curl, Terminal, Vim
- Data Storage: JSON
- Data Source: Official Clash of Clans API

Setup Instructions

1. Install Python

Make sure Python 3 and Git are installed on your computer.

2. Clone the Repository

```bash
git clone https://github.com/sahadevvv/clash-of-clans-upgrade-planner.git
cd clash-of-clans-upgrade-planner
```

3. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

4. Install Dependencies

```bash
python3 -m pip install -r requirements.txt
```

5. Obtain an API Key

Visit https://developer.clashofclans.com/ and create an account.

Generate an API key authorized for your IP.

Store the API key:

```bash
export COC_API_KEY="YOUR_API_KEY"
```

6. Run the Program

From the main project directory, run:

```bash
python3 src/main.py
```

Enter a valid Clash of Clans player tag when prompted.

Example Input and Output


TO TEST CODE, USE PLAYER TAGS LQ8ULCYJ2 AND QU9C8L2GR. If you have your own clash of clans account, feel free to use that tag aswell!

Example player input:

```text
Enter your player tag: #LQ8ULCYJ2
```

Example output (abbreviated):

```text
Player: Sydd
Town Hall: 15

Heroes:
Barbarian King - Level 80 / 90 - 10 upgrades remaining
Archer Queen - Level 90 - MAXED
Grand Warden - Level 65 - MAXED
Royal Champion - Level 37 / 40 - 3 upgrades remaining
Minion Prince - Level 61 / 70 - 9 upgrades remaining
```

The program then asks the user what they want to prioritize:

```text
What would you like to prioritize?
1. Heroes
2. Troops
3. Spells
4. Everything

Enter your choice: 1
```

Example recommendations:

```text
Recommended Upgrades:
1 - Barbarian King - Level 80 / 90 - 10 upgrades remaining
2 - Minion Prince - Level 61 / 70 - 9 upgrades remaining
3 - Royal Champion - Level 37 / 40 - 3 upgrades remaining
```

Actual results will vary depending on the player's current account information and the upgrade limits dataset.

Roadmap

Completed

- [x] Create GitHub repository
- [x] Create Eisenhower Matrix
- [x] Create system diagram
- [x] Connect to the Clash of Clans API
- [x] Retrieve live player information
- [x] Display hero, troop, and spell levels
- [x] Filter out Builder Base units and super troops [SCHEDULE FEATURE, not on HW9]
- [x] Create Town Hall-specific JSON dataset
- [x] Calculate remaining upgrades
- [x] Implement user priority selection
- [x] Create upgrade recommendation algorithm
- [x] Test multiple accounts
- [x] Implement input validation

Future Plans

- [ ] Calculate upgrade costs and completion times
- [ ] Create upgrade schedules based on available builders
- [ ] Track defense and wall upgrades
- [ ] Save player progress over time
- [ ] Improve recommendations based on strategic importance

Current Limitations

- Recommendations are based on remaining upgrade levels rather than strategic importance.
- Upgrade costs and durations are not currently considered.
- The JSON dataset must be updated when new units or levels are introduced.
- Units missing from the dataset cannot be included in recommendations.
- The Clash of Clans API requires an API key authorized for the user's current IP address.
- Is not updated to the new introduction of squads released in the version 19.32.10 update.

Documentation

The Eisenhower Matrix and System Diagram are available in the `docs/` folder.

Demo

[Watch the project walkthrough](YOUR_YOUTUBE_LINK)