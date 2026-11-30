import requests # sends requests to API
import os # allows python to access the key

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

#Check if request was successful
if response.status_code == 200:
    player = response.json()

    #Display basic player information
    print("Player:", player["name"])
    print("Town Hall:", player["townHallLevel"])
else:
    print("Error retrieving player data:", response.status_code)

