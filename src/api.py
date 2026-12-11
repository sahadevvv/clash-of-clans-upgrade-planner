import requests
import os

def get_player(player_tag):
    api_key = os.getenv("COC_API_KEY")

    if not api_key:
        raise ValueError("API key missing")

    player_tag = player_tag.strip().upper().lstrip("#")

    url = "https://api.clashofclans.com/v1/players/%23" + player_tag
    headers = {"Authorization": "Bearer " + api_key}

    response = requests.get(url, headers=headers, timeout=15)

    if response.status_code == 200:
        return response.json()
    else:
        raise ValueError(f"API error: {response.status_code}")