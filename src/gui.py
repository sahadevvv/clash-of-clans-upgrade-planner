
import customtkinter as ctk
from api import get_player
from planner import get_upgrades, get_statistics

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Clash of Clans Upgrade Planner")
app.geometry("1100x700")
app.minsize(900, 650)

player = None
upgrades = []
current_category = "overview"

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

# Sorting options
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

# Filter toolbar
filter_frame = ctk.CTkFrame(
    main_frame,
    fg_color="transparent"
)

search_entry = ctk.CTkEntry(
    filter_frame,
    placeholder_text="Search units...",
    textvariable=search_var
)
search_entry.pack(side="left", fill="x", expand=True, padx=5)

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

# Scrollable content
content = ctk.CTkScrollableFrame(main_frame)
content.pack(fill="both", expand=True)


# Clear previous content
def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


# Calculate unit completion
def unit_completion(unit):

    maximum = unit["max_level"]

    if maximum is None or maximum <= 0:
        return None

    if maximum == 1:
        return 1.0 if unit["level"] >= 1 else 0.0

    return max(
        0,
        min((unit["level"] - 1) / (maximum - 1), 1)
    )


# Filter and sort units
def filter_units(units):

    selected = list(units)

    # Search by unit name
    search = search_var.get().strip().lower()

    if search:
        selected = [
            unit for unit in selected
            if search in unit["name"].lower()
        ]

    # Hide maxed units
    if hide_maxed_var.get():
        selected = [
            unit for unit in selected
            if unit["remaining"] != 0
        ]

    sort = sort_var.get()

    # Alphabetical sorting
    if sort == "Alphabetical":
        return sorted(
            selected,
            key=lambda unit: unit["name"].lower()
        )

    if sort == "Default":
        return selected

    # Keep unknown maximum levels at the bottom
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
        known.sort(
            key=unit_completion
        )

    return known + unknown


# Create statistics card
def create_stat_card(parent, label, value, row, column):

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
        text_color="#60a5fa"
    ).pack(pady=(5, 15))


# Display overview dashboard
def show_overview():

    stats = get_statistics(upgrades)

    stats_frame = ctk.CTkFrame(
        content,
        fg_color="transparent"
    )
    stats_frame.pack(fill="x", padx=10, pady=10)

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
        0, 0
    )

    create_stat_card(
        stats_frame,
        "Known Remaining Upgrades",
        str(stats["remaining"]),
        0, 1
    )

    create_stat_card(
        stats_frame,
        "Maxed Units",
        str(stats["maxed"]),
        1, 0
    )

    create_stat_card(
        stats_frame,
        "Tracked Units",
        str(stats["total"]),
        1, 1
    )

    # Unknown maximum level warning
    if stats["unknown"] > 0:
        ctk.CTkLabel(
            content,
            text=f"{stats['unknown']} units have unknown maximum levels",
            text_color="#f59e0b"
        ).pack(pady=5)

    ctk.CTkLabel(
        content,
        text="Category Progress",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", padx=20, pady=15)

    # Display category statistics
    for category in categories[1:]:

        selected = [
            unit for unit in upgrades
            if unit["category"] == category
        ]

        if not selected:
            continue

        stats = get_statistics(selected)

        card = ctk.CTkFrame(content)
        card.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            card,
            text=category.title(),
            font=("Arial", 17, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 0))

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

        # Category progress bar
        if known > 0:

            progress = ctk.CTkProgressBar(card)
            progress.pack(fill="x", padx=15, pady=10)
            progress.set(stats["completion"] / 100)

            if stats["completion"] == 100 and stats["unknown"] == 0:
                progress.configure(progress_color="#22c55e")

        if stats["unknown"] > 0:
            ctk.CTkLabel(
                card,
                text=f"{stats['unknown']} unknown maximum levels",
                text_color="#f59e0b"
            ).pack(anchor="w", padx=15, pady=(0, 10))


# Display selected category
def show_category(category):

    global current_category

    current_category = category

    clear_content()
    category_label.configure(text=category.title())

    # Hide toolbar on overview
    filter_frame.pack_forget()

    if player is None:
        return

    if category == "overview":
        show_overview()
        return

    # Place toolbar above scrollable content
    content.pack_forget()

    filter_frame.pack(
        fill="x",
        pady=(0, 10)
    )

    content.pack(fill="both", expand=True)

    # Retrieve category units
    category_units = [
        unit for unit in upgrades
        if unit["category"] == category
    ]

    selected = filter_units(category_units)

    # Display result count
    ctk.CTkLabel(
        content,
        text=f"Showing {len(selected)} of {len(category_units)} units",
        text_color="gray"
    ).pack(anchor="w", padx=15, pady=5)

    if not selected:
        ctk.CTkLabel(
            content,
            text="No matching units."
        ).pack(pady=20)
        return

    # Create individual upgrade cards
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

        ctk.CTkLabel(
            card,
            text=text
        ).pack(anchor="w", padx=15)

        # Individual progress bar
        completion = unit_completion(unit)

        if completion is not None:

            progress = ctk.CTkProgressBar(card)
            progress.pack(fill="x", padx=15, pady=10)
            progress.set(completion)

            if remaining == 0:
                progress.configure(progress_color="#22c55e")


# Refresh currently selected category
def refresh_category(*args):

    if current_category != "overview":
        show_category(current_category)


# Navigate between categories
def navigate(category):

    global current_category

    current_category = "overview"

    # Clear search when switching tabs
    search_var.set("")

    show_category(category)


# Retrieve player data
def load_village():

    global player, upgrades

    try:
        new_player = get_player(player_tag.get())
        new_upgrades = get_upgrades(new_player)

        player = new_player
        upgrades = new_upgrades

        player_label.configure(
            text=f"{player['name']} | Town Hall {player['townHallLevel']}"
        )

        status_label.configure(text="")
        navigate("overview")

    except Exception as error:
        status_label.configure(text=str(error))


# Refresh results when typing
search_var.trace_add("write", refresh_category)

# Load button
ctk.CTkButton(
    sidebar,
    text="Load Village",
    command=load_village,
    width=180
).pack(pady=10)

# Allow Enter to load village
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
