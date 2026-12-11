
import json
from pathlib import Path

data_path = Path(__file__).resolve().parent.parent / "data"

with open(data_path / "themes.json", "r") as file:
    themes = json.load(file)


# Select Town Hall theme
def get_theme(town_hall):

    if int(town_hall) <= 8:
        return themes["classic"]

    return themes.get(
        str(town_hall),
        themes["classic"]
    )


def get_available_themes():

    return themes


# Generate adaptive stylesheet
def get_stylesheet(theme):

    bg = theme["background"]
    sidebar = theme["sidebar"]
    surface = theme["surface"]
    border = theme["border"]
    primary = theme["primary"]
    text = theme["text"]
    muted = theme["muted"]

    return f"""

    QWidget {{
        background-color: {bg};
        color: {text};
        font-family: "Helvetica Neue";
    }}

    QMainWindow {{
        background-color: {bg};
    }}

    QFrame#sidebar {{
        background-color: {sidebar};
        border-right: 1px solid {border};
    }}

    QFrame#card {{
        background-color: {surface};
        border: 1px solid {border};
        border-radius: 14px;
    }}

    QLabel {{
        background: transparent;
        border: none;
    }}

    QLabel#heading {{
        font-size: 30px;
        font-weight: 700;
    }}

    QLabel#muted {{
        color: {muted};
    }}

    QLabel#statValue {{
        color: {primary};
        font-size: 30px;
        font-weight: 700;
    }}

    QLabel#sectionHeading {{
        font-size: 20px;
        font-weight: 700;
    }}

    QLabel#unitName {{
        font-size: 15px;
        font-weight: 600;
    }}

    QLabel#unitLevel {{
        font-size: 24px;
        font-weight: 700;
    }}

    QLabel#eyebrow {{
        color: {muted};
        font-size: 11px;
        font-weight: 600;
    }}

    QPushButton {{
        background-color: {surface};
        color: {text};
        border: 1px solid {border};
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 13px;
    }}

    QPushButton:hover {{
        border-color: {primary};
    }}

    QPushButton#primaryButton {{
        background-color: {primary};
        color: {bg};
        font-weight: 700;
        border: none;
    }}

    QPushButton#navButton {{
        background: transparent;
        color: {muted};
        border: none;
        text-align: left;
        padding: 12px 14px;
        font-size: 14px;
        font-weight: 500;
    }}

    QPushButton#navButton:hover {{
        background-color: {surface};
        color: {text};
    }}

    QPushButton#navButton:checked {{
        background-color: {surface};
        color: {primary};
        font-weight: 700;
    }}

    QLineEdit {{
        background-color: {surface};
        border: 1px solid {border};
        border-radius: 8px;
        padding: 10px 12px;
        font-size: 13px;
        color: {text};
        selection-background-color: {border};
    }}

    QLineEdit:focus {{
        border-color: {primary};
    }}

    QComboBox {{
        background-color: {surface};
        border: 1px solid {border};
        border-radius: 8px;
        padding: 9px 28px 9px 12px;
        min-height: 20px;
        font-size: 13px;
        color: {text};
        combobox-popup: 0;
    }}

    QComboBox:hover {{
        border-color: {primary};
    }}

    QComboBox::drop-down {{
        width: 24px;
        border: none;
        background: transparent;
    }}

    QComboBox QAbstractItemView {{
        background-color: {surface};
        color: {text};
        selection-background-color: {border};
        selection-color: {text};
        border: 1px solid {border};
        outline: none;
        padding: 5px;
    }}

    QComboBox QAbstractItemView::item {{
        min-height: 30px;
        padding: 5px 10px;
    }}

    QCheckBox {{
        background: transparent;
        spacing: 7px;
        font-size: 13px;
    }}

    QProgressBar {{
        background-color: {border};
        border: none;
        border-radius: 3px;
        min-height: 6px;
        max-height: 6px;
    }}

    QProgressBar::chunk {{
        background-color: {primary};
        border-radius: 3px;
    }}

    QScrollArea {{
        border: none;
        background: transparent;
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 6px;
        margin: 0px;
    }}

    QScrollBar::handle:vertical {{
        background: {border};
        border-radius: 3px;
        min-height: 30px;
    }}

    QScrollBar::handle:vertical:hover {{
        background: {muted};
    }}

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QScrollBar::add-page:vertical,
    QScrollBar::sub-page:vertical {{
        background: transparent;
    }}

    QToolTip {{
        background-color: {surface};
        color: {text};
        border: 1px solid {border};
        padding: 6px;
    }}

    """
