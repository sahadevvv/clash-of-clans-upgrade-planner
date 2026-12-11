
import sys

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit,
    QFrame, QScrollArea, QProgressBar,
    QComboBox, QCheckBox, QButtonGroup
)

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QFont

from api import get_player

from planner import (
    get_upgrades,
    get_statistics,
    get_equipment,
    get_equipment_statistics
)

from themes import (
    get_theme,
    get_stylesheet,
    get_available_themes
)


CATEGORIES = [
    "overview",
    "heroes",
    "troops",
    "spells",
    "siege machines",
    "pets",
    "equipment"
]

RARITY_COLORS = {
    "Common": "#60A5FA",
    "Epic": "#B78AFF",
    "Legendary": "#EAB308",
    "Unknown": "#9CA3AF"
}


# Circular progress indicator
class ProgressRing(QWidget):

    def __init__(self, value, theme):
        super().__init__()

        self.value = value
        self.theme = theme

        self.setFixedSize(150, 150)

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        rect = QRectF(12, 12, 126, 126)

        pen = QPen(
            QColor(self.theme["border"]),
            10
        )

        pen.setCapStyle(Qt.PenCapStyle.RoundCap)

        painter.setPen(pen)
        painter.drawArc(rect, 0, 360 * 16)

        pen.setColor(
            QColor(self.theme["primary"])
        )

        painter.setPen(pen)

        painter.drawArc(
            rect,
            90 * 16,
            -int(self.value / 100 * 360 * 16)
        )

        painter.setPen(
            QColor(self.theme["text"])
        )

        painter.setFont(
            QFont("Helvetica Neue", 22, QFont.Weight.Bold)
        )

        painter.drawText(
            self.rect(),
            Qt.AlignmentFlag.AlignCenter,
            f"{self.value:.1f}%"
        )


# Main application
class ClashPlanner(QMainWindow):

    def __init__(self):
        super().__init__()

        self.player = None
        self.upgrades = []
        self.equipment = []

        self.category = "overview"
        self.theme = get_theme(1)

        self.setWindowTitle("Clash Planner")
        self.resize(1250, 850)
        self.setMinimumSize(1000, 700)

        self.build_interface()
        self.apply_theme()
        self.render_page()


    # Build main layout
    def build_interface(self):

        root = QWidget()
        self.setCentralWidget(root)

        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(sidebar)

        sidebar_layout.setContentsMargins(
            18, 25, 18, 20
        )

        sidebar_layout.setSpacing(10)

        brand = QLabel("CLASH")
        brand.setFont(
            QFont("Helvetica Neue", 26, QFont.Weight.Bold)
        )

        sidebar_layout.addWidget(brand)

        subtitle = QLabel("UPGRADE PLANNER")
        subtitle.setObjectName("muted")
        sidebar_layout.addWidget(subtitle)

        sidebar_layout.addSpacing(20)

        self.tag_input = QLineEdit()
        self.tag_input.setPlaceholderText("Player tag")
        self.tag_input.returnPressed.connect(
            self.load_village
        )

        sidebar_layout.addWidget(self.tag_input)

        load_button = QPushButton("Load Village")
        load_button.setObjectName("primaryButton")
        load_button.clicked.connect(self.load_village)

        sidebar_layout.addWidget(load_button)

        sidebar_layout.addSpacing(25)

        navigation_label = QLabel("WORKSPACE")
        navigation_label.setObjectName("muted")

        sidebar_layout.addWidget(navigation_label)

        self.navigation = QButtonGroup(self)
        self.navigation.setExclusive(True)

        self.nav_buttons = {}

        for category in CATEGORIES:

            button = QPushButton(category.title())

            button.setObjectName("navButton")
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, c=category:
                self.navigate(c)
            )

            self.navigation.addButton(button)

            self.nav_buttons[category] = button

            sidebar_layout.addWidget(button)

        self.nav_buttons["overview"].setChecked(True)

        sidebar_layout.addStretch()

        # Theme selector
        theme_label = QLabel("APPEARANCE")
        theme_label.setObjectName("muted")
        sidebar_layout.addWidget(theme_label)

        self.theme_selector = QComboBox()

        self.theme_selector.addItem(
            "Adaptive Theme", "adaptive"
        )

        for key, theme in get_available_themes().items():

            label = (
                "Classic (TH1–8)"
                if key == "classic"
                else f"Town Hall {key}"
            )

            self.theme_selector.addItem(label, key)

        self.theme_selector.currentIndexChanged.connect(
            self.change_theme
        )

        sidebar_layout.addWidget(self.theme_selector)

        self.theme_name = QLabel("")
        self.theme_name.setObjectName("muted")

        sidebar_layout.addWidget(self.theme_name)

        layout.addWidget(sidebar)

        # Main workspace
        workspace = QWidget()
        workspace_layout = QVBoxLayout(workspace)

        workspace_layout.setContentsMargins(
            30, 25, 30, 20
        )

        workspace_layout.setSpacing(18)

        # Player header
        header = QHBoxLayout()

        profile = QVBoxLayout()

        self.player_name = QLabel("Your Village")
        self.player_name.setObjectName("heading")

        self.player_details = QLabel(
            "Load a village to get started"
        )

        self.player_details.setObjectName("muted")

        profile.addWidget(self.player_name)
        profile.addWidget(self.player_details)

        header.addLayout(profile)
        header.addStretch()

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(
            self.load_village
        )

        header.addWidget(self.refresh_button)

        workspace_layout.addLayout(header)

        self.status = QLabel("")
        self.status.setWordWrap(True)
        self.status.hide()

        workspace_layout.addWidget(self.status)

        self.page_title = QLabel("Overview")
        self.page_title.setFont(
            QFont("Helvetica Neue", 21, QFont.Weight.Bold)
        )

        workspace_layout.addWidget(self.page_title)

        # General filters
        self.filters = QWidget()
        filter_layout = QHBoxLayout(self.filters)

        filter_layout.setContentsMargins(0, 0, 0, 0)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search units...")
        self.search.textChanged.connect(self.render_page)

        filter_layout.addWidget(self.search, 1)

        self.sort = QComboBox()

        self.sort.addItems([
            "Default",
            "Alphabetical",
            "Most upgrades remaining",
            "Fewest upgrades remaining",
            "Highest completion",
            "Lowest completion"
        ])

        self.sort.currentIndexChanged.connect(
            self.render_page
        )

        filter_layout.addWidget(self.sort)

        self.hide_maxed = QCheckBox("Hide maxed")

        self.hide_maxed.stateChanged.connect(
            self.render_page
        )

        filter_layout.addWidget(self.hide_maxed)

        workspace_layout.addWidget(self.filters)

        # Equipment filters
        self.equipment_filters = QWidget()

        equipment_layout = QHBoxLayout(
            self.equipment_filters
        )

        equipment_layout.setContentsMargins(0, 0, 0, 0)

        self.hero_filter = QComboBox()
        self.hero_filter.addItem("All Heroes")

        self.rarity_filter = QComboBox()
        self.rarity_filter.addItem("All Rarities")

        self.ownership_filter = QComboBox()

        self.ownership_filter.addItems([
            "All Equipment",
            "Owned",
            "Unowned"
        ])

        for widget in [
            self.hero_filter,
            self.rarity_filter,
            self.ownership_filter
        ]:

            widget.currentIndexChanged.connect(
                self.render_page
            )

            equipment_layout.addWidget(widget)

        equipment_layout.addStretch()

        workspace_layout.addWidget(
            self.equipment_filters
        )

        # Scrollable page
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.content = QWidget()

        self.content_layout = QVBoxLayout(self.content)

        self.content_layout.setContentsMargins(
            0, 0, 8, 0
        )

        self.content_layout.setSpacing(15)

        self.scroll.setWidget(self.content)

        workspace_layout.addWidget(self.scroll, 1)

        layout.addWidget(workspace, 1)


    # Apply current theme
    def apply_theme(self):

        self.setStyleSheet(
            get_stylesheet(self.theme)
        )

        self.theme_name.setText(
            self.theme["name"]
        )


    # Change theme manually or automatically
    def change_theme(self, *args):

        selected = self.theme_selector.currentData()

        if selected == "adaptive":

            town_hall = (
                self.player["townHallLevel"]
                if self.player else 1
            )

        elif selected == "classic":
            town_hall = 1

        else:
            town_hall = int(selected)

        self.theme = get_theme(town_hall)

        self.apply_theme()
        self.render_page()


    # Load player data
    def load_village(self):

        try:

            tag = self.tag_input.text().strip()

            if not tag:
                raise ValueError("Enter a player tag.")

            new_player = get_player(tag)

            new_upgrades = get_upgrades(new_player)
            new_equipment = get_equipment(new_player)

            self.player = new_player
            self.upgrades = new_upgrades
            self.equipment = new_equipment

            self.player_name.setText(
                self.player["name"]
            )

            self.player_details.setText(
                f"Town Hall {self.player['townHallLevel']}"
                f"  •  {self.player.get('tag', tag)}"
            )

            self.status.hide()

            self.update_equipment_filters()

            self.navigate("overview")
            self.change_theme()

        except Exception as error:

            self.status.setText(str(error))
            self.status.show()


    # Populate equipment filters
    def update_equipment_filters(self):

        heroes = sorted({
            unit.get("hero", "Unknown")
            for unit in self.equipment
        })

        rarities = [
            rarity for rarity in [
                "Common", "Epic", "Legendary", "Unknown"
            ]
            if any(
                unit.get("rarity") == rarity
                for unit in self.equipment
            )
        ]

        self.hero_filter.blockSignals(True)
        self.rarity_filter.blockSignals(True)

        self.hero_filter.clear()
        self.hero_filter.addItems(
            ["All Heroes"] + heroes
        )

        self.rarity_filter.clear()
        self.rarity_filter.addItems(
            ["All Rarities"] + rarities
        )

        self.hero_filter.blockSignals(False)
        self.rarity_filter.blockSignals(False)


    # Navigation
    def navigate(self, category):

        self.category = category

        self.nav_buttons[category].setChecked(True)

        self.search.blockSignals(True)
        self.search.clear()
        self.search.blockSignals(False)

        self.render_page()


    # Clear existing page
    def clear_page(self):

        while self.content_layout.count():

            item = self.content_layout.takeAt(0)

            widget = item.widget()

            if widget is not None:
                widget.hide()
                widget.deleteLater()


    # Create styled card
    def make_card(self):

        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            18, 16, 18, 16
        )

        layout.setSpacing(10)

        return card, layout


    # Create label
    def label(self, text, muted=False):

        label = QLabel(str(text))

        if muted:
            label.setObjectName("muted")

        return label


    # Create progress bar
    def progress_bar(self, value, color=None):

        progress = QProgressBar()

        progress.setRange(0, 1000)

        progress.setValue(
            int(max(0, min(value, 100)) * 10)
        )

        progress.setTextVisible(False)

        if color:

            progress.setStyleSheet(
                "QProgressBar::chunk {"
                f"background-color: {color};"
                "border-radius: 4px;"
                "}"
            )

        return progress


    # Calculate unit progress
    def unit_completion(self, unit):

        maximum = unit["max_level"]

        if not unit.get("owned", True):
            return None

        if maximum is None or maximum <= 0:
            return None

        if maximum == 1:
            return 100 if unit["level"] >= 1 else 0

        return max(
            0,
            min(
                (unit["level"] - 1)
                / (maximum - 1) * 100,
                100
            )
        )


    # Small statistics card
    def stat_card(self, title, value):

        card, layout = self.make_card()

        layout.addWidget(
            self.label(title, True)
        )

        number = QLabel(str(value))
        number.setObjectName("statValue")

        layout.addWidget(number)

        return card


    # Overview dashboard
    def show_overview(self):

        stats = get_statistics(self.upgrades)

        card, layout = self.make_card()

        row = QHBoxLayout()

        details = QVBoxLayout()

        details.addWidget(
            self.label("VILLAGE PROGRESSION", True)
        )

        heading = QLabel(
            f"Road to max TH{self.player['townHallLevel']}"
        )

        heading.setFont(
            QFont("Helvetica Neue", 23, QFont.Weight.Bold)
        )

        details.addWidget(heading)

        details.addWidget(
            self.label(
                f"{stats['remaining']} known upgrades remaining",
                True
            )
        )

        row.addLayout(details, 1)

        row.addWidget(
            ProgressRing(
                stats["completion"],
                self.theme
            )
        )

        layout.addLayout(row)

        self.content_layout.addWidget(card)

        # Summary statistics
        summary = QWidget()
        summary_layout = QGridLayout(summary)

        summary_layout.setContentsMargins(0, 0, 0, 0)
        summary_layout.setSpacing(12)

        summary_layout.addWidget(
            self.stat_card(
                "Remaining Upgrades",
                stats["remaining"]
            ),
            0, 0
        )

        summary_layout.addWidget(
            self.stat_card(
                "Maxed Units",
                stats["maxed"]
            ),
            0, 1
        )

        summary_layout.addWidget(
            self.stat_card(
                "Tracked Units",
                stats["total"]
            ),
            0, 2
        )

        self.content_layout.addWidget(summary)

        if stats["unknown"]:

            self.content_layout.addWidget(
                self.label(
                    f"{stats['unknown']} units have unknown caps",
                    True
                )
            )

        self.content_layout.addWidget(
            self.label("CATEGORY PROGRESS", True)
        )

        # Category cards
        grid_widget = QWidget()
        grid = QGridLayout(grid_widget)

        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(12)

        for index, category in enumerate(CATEGORIES[1:]):

            units = [
                unit for unit in self.upgrades
                if unit["category"] == category
            ]

            stats = get_statistics(units)

            card, layout = self.make_card()

            title = QLabel(category.title())

            title.setFont(
                QFont("Helvetica Neue", 17, QFont.Weight.Bold)
            )

            layout.addWidget(title)

            known = stats["total"] - stats["unknown"]

            value = QLabel(
                f"{stats['completion']:.1f}%"
                if known else "N/A"
            )

            value.setObjectName("statValue")
            layout.addWidget(value)

            if known:

                layout.addWidget(
                    self.progress_bar(stats["completion"])
                )

            layout.addWidget(
                self.label(
                    f"{stats['remaining']} upgrades remaining",
                    True
                )
            )

            button = QPushButton("View Category")

            button.clicked.connect(
                lambda checked=False, c=category:
                self.navigate(c)
            )

            layout.addWidget(button)

            grid.addWidget(
                card,
                index // 3,
                index % 3
            )

        self.content_layout.addWidget(grid_widget)

        self.show_collection()


    # Equipment collection summary
    def show_collection(self):

        stats = get_equipment_statistics(self.player)

        card, layout = self.make_card()

        layout.addWidget(
            self.label("EQUIPMENT COLLECTION", True)
        )

        row = QHBoxLayout()

        value = QLabel(
            f"{stats['owned']} / {stats['total']}"
        )

        value.setObjectName("statValue")

        row.addWidget(value)
        row.addStretch()

        row.addWidget(
            self.label(
                f"{stats['completion']:.1f}% collected"
            )
        )

        layout.addLayout(row)

        layout.addWidget(
            self.progress_bar(stats["completion"])
        )

        layout.addWidget(
            self.label(
                f"{stats['unowned']} equipment pieces not owned",
                True
            )
        )

        self.content_layout.addWidget(card)


    # Filter category units
    def filter_units(self, units):

        selected = list(units)

        search = self.search.text().strip().lower()

        if search:

            selected = [
                unit for unit in selected
                if search in unit["name"].lower()
            ]

        if self.hide_maxed.isChecked():

            selected = [
                unit for unit in selected
                if unit["remaining"] != 0
            ]

        if self.category == "equipment":

            hero = self.hero_filter.currentText()
            rarity = self.rarity_filter.currentText()
            ownership = self.ownership_filter.currentText()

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

        sort = self.sort.currentText()

        if sort == "Alphabetical":

            return sorted(
                selected,
                key=lambda unit: unit["name"].lower()
            )

        if sort == "Default":
            return selected

        known = [
            unit for unit in selected
            if self.unit_completion(unit) is not None
        ]

        unknown = [
            unit for unit in selected
            if self.unit_completion(unit) is None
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
                key=self.unit_completion,
                reverse=True
            )

        elif sort == "Lowest completion":

            known.sort(
                key=self.unit_completion
            )

        return known + unknown


    # Individual unit card
    def unit_card(self, unit):

        card, layout = self.make_card()

        title = QLabel(unit["name"])

        title.setWordWrap(True)

        title.setFont(
            QFont("Helvetica Neue", 16, QFont.Weight.Bold)
        )

        layout.addWidget(title)

        if unit["category"] == "equipment":

            rarity = unit.get("rarity", "Unknown")

            rarity_label = QLabel(rarity)

            rarity_label.setStyleSheet(
                f"color: {RARITY_COLORS.get(rarity, '#9CA3AF')};"
                "font-weight: bold;"
            )

            layout.addWidget(rarity_label)

            layout.addWidget(
                self.label(
                    unit.get("hero", "Unknown"),
                    True
                )
            )

        if not unit.get("owned", True):

            layout.addWidget(
                self.label("NOT OWNED", True)
            )

            layout.addStretch()

            return card

        level = unit["level"]
        maximum = unit["max_level"]
        remaining = unit["remaining"]

        value = QLabel(
            f"{level} / {maximum}"
            if maximum is not None
            else f"Level {level}"
        )

        value.setObjectName("statValue")

        layout.addWidget(value)

        completion = self.unit_completion(unit)

        if completion is not None:

            color = None

            if remaining == 0:
                color = "#22C55E"

            elif unit["category"] == "equipment":

                color = RARITY_COLORS.get(
                    unit.get("rarity")
                )

            layout.addWidget(
                self.progress_bar(completion, color)
            )

        if remaining == 0:

            status = QLabel("MAXED")

            status.setStyleSheet(
                "color: #22C55E; font-weight: bold;"
            )

        elif remaining is None:

            status = self.label(
                "Maximum unknown", True
            )

        else:

            status = self.label(
                f"{remaining} upgrades remaining",
                True
            )

        layout.addWidget(status)
        layout.addStretch()

        return card


    # Display grid of units
    def show_unit_grid(self, units):

        container = QWidget()
        grid = QGridLayout(container)

        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(12)

        for column in range(3):
            grid.setColumnStretch(column, 1)

        for index, unit in enumerate(units):

            grid.addWidget(
                self.unit_card(unit),
                index // 3,
                index % 3
            )

        self.content_layout.addWidget(container)


    # Render category page
    def show_category(self):

        if self.category == "equipment":

            units = self.equipment
            self.show_collection()

        else:

            units = [
                unit for unit in self.upgrades
                if unit["category"] == self.category
            ]

        selected = self.filter_units(units)

        self.content_layout.addWidget(
            self.label(
                f"Showing {len(selected)} of {len(units)} units",
                True
            )
        )

        if not selected:

            self.content_layout.addWidget(
                self.label("No matching units.")
            )

            return

        if (
            self.category == "equipment"
            and self.sort.currentText() == "Default"
        ):

            heroes = list(dict.fromkeys(
                unit.get("hero", "Unknown")
                for unit in selected
            ))

            for hero in heroes:

                heading = QLabel(hero)

                heading.setFont(
                    QFont(
                        "Helvetica Neue",
                        19,
                        QFont.Weight.Bold
                    )
                )

                self.content_layout.addWidget(heading)

                hero_units = [
                    unit for unit in selected
                    if unit.get("hero", "Unknown") == hero
                ]

                self.show_unit_grid(hero_units)

        else:

            self.show_unit_grid(selected)


    # Refresh displayed page
    def render_page(self, *args):

        self.clear_page()

        self.page_title.setText(
            self.category.title()
        )

        self.filters.setVisible(
            self.player is not None
            and self.category != "overview"
        )

        self.equipment_filters.setVisible(
            self.player is not None
            and self.category == "equipment"
        )

        if self.player is None:

            card, layout = self.make_card()

            heading = QLabel("Your village. Your progress.")

            heading.setFont(
                QFont(
                    "Helvetica Neue",
                    25,
                    QFont.Weight.Bold
                )
            )

            layout.addWidget(heading)

            layout.addWidget(
                self.label(
                    "Enter your player tag to explore your village.",
                    True
                )
            )

            layout.addWidget(
                self.label(
                    "Your interface adapts to your Town Hall."
                )
            )

            self.content_layout.addWidget(card)

        elif self.category == "overview":

            self.show_overview()

        else:

            self.show_category()

        self.content_layout.addStretch()

        self.scroll.verticalScrollBar().setValue(0)


# Launch application
if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = ClashPlanner()
    window.show()

    sys.exit(app.exec())
