
import customtkinter as ctk
from api import get_player
from planner import get_upgrades, get_statistics

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Clash of Clans Upgrade Planner")
app.geometry("1100x700")

player = None
upgrades = []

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


# Create a statistics card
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

    # Warn about unknown maximum levels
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

    # Display progress for each category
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

    clear_content()
    category_label.configure(text=category.title())

    if player is None:
        return

    # Display overview dashboard
    if category == "overview":
        show_overview()
        return

    # Filter units by category
    selected = [
        unit for unit in upgrades
        if unit["category"] == category
    ]

    if not selected:
        ctk.CTkLabel(
            content,
            text="No units available in this category."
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
        new_player = get_player(player_tag.get())
        new_upgrades = get_upgrades(new_player)

        player = new_player
        upgrades = new_upgrades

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
