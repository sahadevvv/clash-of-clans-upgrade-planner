
import customtkinter as ctk
from api import get_player
from planner import get_upgrades

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Clash of Clans Upgrade Planner")
app.geometry("1100x700")

player = None
upgrades = []

# Sidebar
sidebar = ctk.CTkFrame(app, width=220, corner_radius=0)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

ctk.CTkLabel(
    sidebar,
    text="Clash Planner",
    font=("Arial", 24, "bold")
).pack(pady=25)

player_tag = ctk.CTkEntry(
    sidebar,
    placeholder_text="Enter player tag",
    width=180
)
player_tag.pack(pady=10)

# Main content area
main_frame = ctk.CTkFrame(app, fg_color="transparent")
main_frame.pack(side="left", fill="both", expand=True, padx=20, pady=20)

player_label = ctk.CTkLabel(
    main_frame,
    text="Load a village to begin",
    font=("Arial", 28, "bold")
)
player_label.pack(pady=10)

status_label = ctk.CTkLabel(main_frame, text="")
status_label.pack()

category_label = ctk.CTkLabel(
    main_frame,
    text="Overview",
    font=("Arial", 22, "bold")
)
category_label.pack(pady=15)

content = ctk.CTkScrollableFrame(main_frame)
content.pack(fill="both", expand=True)

# Clear previous content
def clear_content():
    for widget in content.winfo_children():
        widget.destroy()

# Display selected category
def show_category(category):
    clear_content()
    category_label.configure(text=category.title())

    if player is None:
        return

    if category == "overview":
        selected = upgrades
    else:
        selected = [
            unit for unit in upgrades
            if unit["category"] == category
        ]

    for unit in selected:
        card = ctk.CTkFrame(content)
        card.pack(fill="x", padx=10, pady=5)

        name = unit["name"]
        level = unit["level"]
        maximum = unit["max_level"]
        remaining = unit["remaining"]

        ctk.CTkLabel(
            card,
            text=name,
            font=("Arial", 17, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 0))

        if maximum is None:
            text = f"Level {level} | Max unknown"
        elif remaining == 0:
            text = f"Level {level}/{maximum} | MAXED"
        else:
            text = f"Level {level}/{maximum} | {remaining} upgrades remaining"

        ctk.CTkLabel(card, text=text).pack(
            anchor="w", padx=15
        )

        if maximum is not None and maximum > 0:
            progress = ctk.CTkProgressBar(card)
            progress.pack(fill="x", padx=15, pady=10)
            progress.set(min(level / maximum, 1))

            if remaining == 0:
                progress.configure(progress_color="#22c55e")

# Retrieve player data
def load_village():
    global player, upgrades

    try:
        player = get_player(player_tag.get())
        upgrades = get_upgrades(player)

        player_label.configure(
            text=f"{player['name']} | Town Hall {player['townHallLevel']}"
        )

        status_label.configure(text="")
        show_category("overview")

    except Exception as error:
        status_label.configure(text=str(error))

# Load button
ctk.CTkButton(
    sidebar,
    text="Load Village",
    command=load_village,
    width=180
).pack(pady=10)

# Navigation categories
categories = [
    "overview",
    "heroes",
    "troops",
    "spells",
    "siege machines",
    "pets",
    "equipment"
]

# Navigation buttons
for category in categories:
    ctk.CTkButton(
        sidebar,
        text=category.title(),
        width=180,
        height=40,
        command=lambda c=category: show_category(c)
    ).pack(pady=8)

app.mainloop()
