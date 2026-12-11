
import customtkinter as ctk

from api import get_player
from planner import (
    get_upgrades,
    get_statistics,
    get_equipment,
    get_equipment_statistics
)

# Application settings
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Clash of Clans Upgrade Planner")
app.geometry("1200x800")
app.minsize(1000, 650)

player = None
upgrades = []
equipment = []

current_category = "overview"

categories = [
    "overview",
    "heroes",
    "troops",
    "spells",
    "siege machines",
    "pets",
    "equipment"
]

heroes = [
    "All Heroes",
    "Barbarian King",
    "Archer Queen",
    "Grand Warden",
    "Royal Champion",
    "Minion Prince",
    "Dragon Duke",
    "Unknown"
]

rarities = [
    "All Rarities",
    "Common",
    "Epic",
    "Legendary",
    "Unknown"
]

rarity_colors = {
    "Common": "#60a5fa",
    "Epic": "#a855f7",
    "Legendary": "#eab308",
    "Unknown": "#9ca3af"
}

sort_options = [
    "Default",
    "Alphabetical",
    "Most upgrades remaining",
    "Fewest upgrades remaining",
    "Highest completion",
    "Lowest completion"
]

# Filter variables
search_var = ctk.StringVar(value="")
sort_var = ctk.StringVar(value="Default")
hide_maxed_var = ctk.BooleanVar(value=False)

hero_var = ctk.StringVar(value="All Heroes")
rarity_var = ctk.StringVar(value="All Rarities")
ownership_var = ctk.StringVar(value="All Equipment")

# Sidebar
sidebar = ctk.CTkFrame(
    app,
    width=220,
    corner_radius=0
)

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

# Main area
main_frame = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

main_frame.pack(
    side="left",
    fill="both",
    expand=True,
    padx=20,
    pady=20
)

player_label = ctk.CTkLabel(
    main_frame,
    text="Load a village to begin",
    font=("Arial", 28, "bold")
)

player_label.pack(pady=10)

status_label = ctk.CTkLabel(
    main_frame,
    text=""
)

status_label.pack()

category_label = ctk.CTkLabel(
    main_frame,
    text="Overview",
    font=("Arial", 22, "bold")
)

category_label.pack(pady=15)

# General filters
filter_frame = ctk.CTkFrame(
    main_frame,
    fg_color="transparent"
)

search_entry = ctk.CTkEntry(
    filter_frame,
    placeholder_text="Search units...",
    textvariable=search_var
)

search_entry.pack(
    side="left",
    fill="x",
    expand=True,
    padx=5
)

sort_menu = ctk.CTkOptionMenu(
    filter_frame,
    values=sort_options,
    variable=sort_var,
    width=210,
    command=lambda value: refresh_category()
)

sort_menu.pack(side="left", padx=5)

hide_maxed_checkbox = ctk.CTkCheckBox(
    filter_frame,
    text="Hide maxed",
    variable=hide_maxed_var,
    command=lambda: refresh_category()
)

hide_maxed_checkbox.pack(side="left", padx=5)

# Equipment filters
equipment_filter_frame = ctk.CTkFrame(
    main_frame,
    fg_color="transparent"
)

hero_menu = ctk.CTkOptionMenu(
    equipment_filter_frame,
    values=heroes,
    variable=hero_var,
    width=170,
    command=lambda value: refresh_category()
)

hero_menu.pack(side="left", padx=5)

rarity_menu = ctk.CTkOptionMenu(
    equipment_filter_frame,
    values=rarities,
    variable=rarity_var,
    width=150,
    command=lambda value: refresh_category()
)

rarity_menu.pack(side="left", padx=5)

ownership_menu = ctk.CTkOptionMenu(
    equipment_filter_frame,
    values=[
        "All Equipment",
        "Owned",
        "Unowned"
    ],
    variable=ownership_var,
    width=150,
    command=lambda value: refresh_category()
)

ownership_menu.pack(side="left", padx=5)

# Scrollable content
content = ctk.CTkScrollableFrame(main_frame)
content.pack(fill="both", expand=True)


# Clear displayed content
def clear_content():

    for widget in content.winfo_children():
        widget.destroy()


# Calculate unit completion
def unit_completion(unit):

    if not unit.get("owned", True):
        return None

    maximum = unit["max_level"]

    if maximum is None or maximum <= 0:
        return None

    if maximum == 1:
        return 1.0 if unit["level"] >= 1 else 0.0

    return max(
        0,
        min(
            (unit["level"] - 1) / (maximum - 1),
            1
        )
    )


# Apply search and filters
def filter_units(units):

    selected = list(units)

    search = search_var.get().strip().lower()

    if search:
        selected = [
            unit for unit in selected
            if search in unit["name"].lower()
        ]

    if hide_maxed_var.get():
        selected = [
            unit for unit in selected
            if unit["remaining"] != 0
        ]

    # Equipment-specific filters
    if current_category == "equipment":

        hero = hero_var.get()
        rarity = rarity_var.get()
        ownership = ownership_var.get()

        if hero != "All Heroes":
            selected = [
                unit for unit in selected
                if unit.get("hero") == hero
            ]

        if rarity != "All Rarities":
            selected = [
                unit for unit in selected
                if unit.get("rarity") == rarity
            ]

        if ownership == "Owned":
            selected = [
                unit for unit in selected
                if unit.get("owned", True)
            ]

        elif ownership == "Unowned":
            selected = [
                unit for unit in selected
                if not unit.get("owned", True)
            ]

    sort = sort_var.get()

    if sort == "Alphabetical":
        return sorted(
            selected,
            key=lambda unit: unit["name"].lower()
        )

    if sort == "Default":
        return selected

    known = [
        unit for unit in selected
        if unit_completion(unit) is not None
    ]

    unknown = [
        unit for unit in selected
        if unit_completion(unit) is None
    ]

    if sort == "Most upgrades remaining":
        known.sort(
            key=lambda unit: unit["remaining"],
            reverse=True
        )

    elif sort == "Fewest upgrades remaining":
        known.sort(
            key=lambda unit: unit["remaining"]
        )

    elif sort == "Highest completion":
        known.sort(
            key=unit_completion,
            reverse=True
        )

    elif sort == "Lowest completion":
        known.sort(key=unit_completion)

    return known + unknown


# Create dashboard statistic card
def create_stat_card(
    parent,
    label,
    value,
    row,
    column,
    color="#60a5fa"
):

    card = ctk.CTkFrame(parent)

    card.grid(
        row=row,
        column=column,
        padx=8,
        pady=8,
        sticky="nsew"
    )

    ctk.CTkLabel(
        card,
        text=label,
        font=("Arial", 14)
    ).pack(pady=(15, 0))

    ctk.CTkLabel(
        card,
        text=value,
        font=("Arial", 30, "bold"),
        text_color=color
    ).pack(pady=(5, 15))


# Display equipment collection
def show_equipment_collection():

    stats = get_equipment_statistics(player)

    ctk.CTkLabel(
        content,
        text="Equipment Collection",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", padx=15, pady=(15, 5))

    stats_frame = ctk.CTkFrame(
        content,
        fg_color="transparent"
    )

    stats_frame.pack(fill="x", padx=10)

    for column in range(3):
        stats_frame.grid_columnconfigure(
            column,
            weight=1
        )

    create_stat_card(
        stats_frame,
        "Owned",
        str(stats["owned"]),
        0,
        0,
        "#22c55e"
    )

    create_stat_card(
        stats_frame,
        "Unowned",
        str(stats["unowned"]),
        0,
        1,
        "#9ca3af"
    )

    create_stat_card(
        stats_frame,
        "Collection",
        f"{stats['completion']:.1f}%",
        0,
        2
    )

    progress = ctk.CTkProgressBar(content)

    progress.pack(
        fill="x",
        padx=20,
        pady=10
    )

    progress.set(stats["completion"] / 100)

    # Collection progress by hero
    for hero in heroes[1:]:

        hero_equipment = [
            unit for unit in equipment
            if unit.get("hero") == hero
        ]

        if not hero_equipment:
            continue

        owned = sum(
            1 for unit in hero_equipment
            if unit["owned"]
        )

        total = len(hero_equipment)

        hero_frame = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        hero_frame.pack(
            fill="x",
            padx=20,
            pady=4
        )

        ctk.CTkLabel(
            hero_frame,
            text=hero,
            width=145,
            anchor="w"
        ).pack(side="left")

        hero_progress = ctk.CTkProgressBar(
            hero_frame
        )

        hero_progress.pack(
            side="left",
            fill="x",
            expand=True,
            padx=10
        )

        hero_progress.set(owned / total)

        if owned == total:
            hero_progress.configure(
                progress_color="#22c55e"
            )

        ctk.CTkLabel(
            hero_frame,
            text=f"{owned}/{total}",
            width=45
        ).pack(side="right")


# Display overview dashboard
def show_overview():

    stats = get_statistics(upgrades)

    stats_frame = ctk.CTkFrame(
        content,
        fg_color="transparent"
    )

    stats_frame.pack(
        fill="x",
        padx=10,
        pady=10
    )

    stats_frame.grid_columnconfigure(0, weight=1)
    stats_frame.grid_columnconfigure(1, weight=1)

    completion = (
        f"{stats['completion']:.1f}%"
        if stats["total"] > stats["unknown"]
        else "N/A"
    )

    create_stat_card(
        stats_frame,
        "Overall Completion",
        completion,
        0,
        0
    )

    create_stat_card(
        stats_frame,
        "Known Remaining Upgrades",
        str(stats["remaining"]),
        0,
        1
    )

    create_stat_card(
        stats_frame,
        "Maxed Units",
        str(stats["maxed"]),
        1,
        0
    )

    create_stat_card(
        stats_frame,
        "Tracked Units",
        str(stats["total"]),
        1,
        1
    )

    if stats["unknown"] > 0:

        ctk.CTkLabel(
            content,
            text=(
                f"{stats['unknown']} units have "
                "unknown maximum levels"
            ),
            text_color="#f59e0b"
        ).pack(pady=5)

    ctk.CTkLabel(
        content,
        text="Category Progress",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", padx=20, pady=15)

    for category in categories[1:]:

        selected = [
            unit for unit in upgrades
            if unit["category"] == category
        ]

        if not selected:
            continue

        stats = get_statistics(selected)

        card = ctk.CTkFrame(content)

        card.pack(
            fill="x",
            padx=15,
            pady=5
        )

        ctk.CTkLabel(
            card,
            text=category.title(),
            font=("Arial", 17, "bold")
        ).pack(
            anchor="w",
            padx=15,
            pady=(10, 0)
        )

        known = stats["total"] - stats["unknown"]

        if known == 0:
            text = "Maximum levels unknown"

        else:
            text = (
                f"{stats['completion']:.1f}% complete | "
                f"{stats['remaining']} known upgrades remaining | "
                f"{stats['maxed']}/{known} known units maxed"
            )

        ctk.CTkLabel(
            card,
            text=text
        ).pack(anchor="w", padx=15)

        if known > 0:

            progress = ctk.CTkProgressBar(card)

            progress.pack(
                fill="x",
                padx=15,
                pady=10
            )

            progress.set(
                stats["completion"] / 100
            )

            if (
                stats["completion"] == 100
                and stats["unknown"] == 0
            ):
                progress.configure(
                    progress_color="#22c55e"
                )

        if stats["unknown"] > 0:

            ctk.CTkLabel(
                card,
                text=(
                    f"{stats['unknown']} "
                    "unknown maximum levels"
                ),
                text_color="#f59e0b"
            ).pack(
                anchor="w",
                padx=15,
                pady=(0, 10)
            )

    show_equipment_collection()


# Display individual unit card
def create_unit_card(unit):

    card = ctk.CTkFrame(content)

    card.pack(
        fill="x",
        padx=10,
        pady=5
    )

    name = unit["name"]
    level = unit["level"]
    maximum = unit["max_level"]
    remaining = unit["remaining"]
    owned = unit.get("owned", True)

    header = ctk.CTkFrame(
        card,
        fg_color="transparent"
    )

    header.pack(
        fill="x",
        padx=15,
        pady=(10, 0)
    )

    ctk.CTkLabel(
        header,
        text=name,
        font=("Arial", 17, "bold")
    ).pack(side="left")

    # Equipment rarity and hero
    if unit["category"] == "equipment":

        rarity = unit.get("rarity", "Unknown")
        hero = unit.get("hero", "Unknown")

        ctk.CTkLabel(
            header,
            text=rarity,
            font=("Arial", 14, "bold"),
            text_color=rarity_colors.get(
                rarity,
                "#9ca3af"
            )
        ).pack(side="right")

        ctk.CTkLabel(
            card,
            text=hero,
            text_color="#9ca3af"
        ).pack(anchor="w", padx=15)

    # Unowned equipment
    if not owned:

        ctk.CTkLabel(
            card,
            text="Not owned",
            text_color="#9ca3af",
            font=("Arial", 14, "bold")
        ).pack(
            anchor="w",
            padx=15,
            pady=(5, 12)
        )

        return

    # Owned unit progress
    if maximum is None:

        text = f"Level {level} | Max unknown"

    elif remaining == 0:

        text = f"Level {level}/{maximum} | MAXED"

    else:

        text = (
            f"Level {level}/{maximum} | "
            f"{remaining} upgrades remaining"
        )

    ctk.CTkLabel(
        card,
        text=text,
        text_color=(
            "#22c55e"
            if remaining == 0
            else None
        )
    ).pack(anchor="w", padx=15)

    completion = unit_completion(unit)

    if completion is not None:

        progress = ctk.CTkProgressBar(card)

        progress.pack(
            fill="x",
            padx=15,
            pady=10
        )

        progress.set(completion)

        if remaining == 0:

            progress.configure(
                progress_color="#22c55e"
            )

        elif unit["category"] == "equipment":

            progress.configure(
                progress_color=rarity_colors.get(
                    unit.get("rarity"),
                    "#60a5fa"
                )
            )


# Display selected category
def show_category(category):

    global current_category

    current_category = category

    clear_content()

    category_label.configure(
        text=category.title()
    )

    filter_frame.pack_forget()
    equipment_filter_frame.pack_forget()

    if player is None:
        return

    if category == "overview":

        show_overview()
        return

    # Place filters above content
    content.pack_forget()

    filter_frame.pack(
        fill="x",
        pady=(0, 10)
    )

    if category == "equipment":

        equipment_filter_frame.pack(
            fill="x",
            pady=(0, 10)
        )

    content.pack(
        fill="both",
        expand=True
    )

    # Select category data
    if category == "equipment":

        category_units = equipment

        show_equipment_collection()

    else:

        category_units = [
            unit for unit in upgrades
            if unit["category"] == category
        ]

    selected = filter_units(category_units)

    ctk.CTkLabel(
        content,
        text=(
            f"Showing {len(selected)} "
            f"of {len(category_units)} units"
        ),
        text_color="gray"
    ).pack(anchor="w", padx=15, pady=10)

    if not selected:

        ctk.CTkLabel(
            content,
            text="No matching units."
        ).pack(pady=20)

        return

    # Group equipment by hero in default sorting
    if (
        category == "equipment"
        and sort_var.get() == "Default"
    ):

        for hero in heroes[1:]:

            hero_units = [
                unit for unit in selected
                if unit.get("hero") == hero
            ]

            if not hero_units:
                continue

            ctk.CTkLabel(
                content,
                text=hero,
                font=("Arial", 21, "bold")
            ).pack(
                anchor="w",
                padx=15,
                pady=(20, 5)
            )

            for unit in hero_units:
                create_unit_card(unit)

    else:

        for unit in selected:
            create_unit_card(unit)


# Refresh active category
def refresh_category(*args):

    if current_category != "overview":
        show_category(current_category)


# Navigate between categories
def navigate(category):

    global current_category

    current_category = "overview"

    search_var.set("")
    hero_var.set("All Heroes")
    rarity_var.set("All Rarities")
    ownership_var.set("All Equipment")

    show_category(category)


# Load village data
def load_village():

    global player, upgrades, equipment

    try:

        new_player = get_player(
            player_tag.get()
        )

        new_upgrades = get_upgrades(
            new_player
        )

        new_equipment = get_equipment(
            new_player
        )

        player = new_player
        upgrades = new_upgrades
        equipment = new_equipment

        player_label.configure(
            text=(
                f"{player['name']} | "
                f"Town Hall {player['townHallLevel']}"
            )
        )

        status_label.configure(text="")

        navigate("overview")

    except Exception as error:

        status_label.configure(
            text=str(error)
        )


# Connect search updates
search_var.trace_add(
    "write",
    refresh_category
)

# Load village button
ctk.CTkButton(
    sidebar,
    text="Load Village",
    command=load_village,
    width=180
).pack(pady=10)

player_tag.bind(
    "<Return>",
    lambda event: load_village()
)

# Navigation buttons
for category in categories:

    ctk.CTkButton(
        sidebar,
        text=category.title(),
        width=180,
        height=40,
        command=lambda c=category: navigate(c)
    ).pack(pady=8)

app.mainloop()
