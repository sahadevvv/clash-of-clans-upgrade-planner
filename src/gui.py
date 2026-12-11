import customtkinter as ctk
from api import get_player

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Clash of Clans Upgrade Planner")
app.geometry("1100x700")

title = ctk.CTkLabel(
    app,
    text="Clash of Clans Upgrade Planner",
    font=("Arial", 28, "bold")
)
title.pack(pady=30)

player_tag = ctk.CTkEntry(
    app,
    placeholder_text="Enter player tag",
    width=300,
    height=40
)
player_tag.pack(pady=10)

def load_village():
    try:
        player = get_player(player_tag.get())

        result_label.configure(
            text=f"{player['name']}\nTown Hall {player['townHallLevel']}"
        )

    except Exception as error:
        result_label.configure(text=str(error))

load_button = ctk.CTkButton(
    app,
    text="Load Village",
    width=150,
    height=40,
    command=load_village
)
load_button.pack(pady=10)

result_label = ctk.CTkLabel(
    app,
    text="",
    font=("Arial", 24, "bold")
)
result_label.pack(pady=20)

app.mainloop()
