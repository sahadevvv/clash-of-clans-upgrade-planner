
import re
from pathlib import Path
from functools import lru_cache

from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

ASSET_DIR = Path(__file__).resolve().parent.parent / "assets"

CATEGORY_FOLDERS = {
    "heroes": "heroes",
    "troops": "troops",
    "spells": "spells",
    "pets": "pets",
    "equipment": "equipment",
    "siege machines": "siege_machines",
    "townhalls": "townhalls"
}


# Convert names into consistent filenames
def normalize_name(name):

    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(name).lower()
    ).strip("_")


# Find artwork on disk
def find_asset(category, name):

    folder = CATEGORY_FOLDERS.get(category, category)

    filename = normalize_name(name)

    for extension in [".png", ".webp", ".jpg", ".jpeg"]:

        path = ASSET_DIR / folder / (filename + extension)

        if path.is_file():
            return path

    return None


# Load and cache resized artwork
@lru_cache(maxsize=512)
def load_image(category, name, width=80, height=80):

    path = find_asset(category, name)

    if path is None:
        return QPixmap()

    pixmap = QPixmap(str(path))

    if pixmap.isNull():
        return QPixmap()

    return pixmap.scaled(
        width,
        height,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation
    )


# Load Town Hall artwork
def load_townhall(town_hall, size=120):

    return load_image(
        "townhalls",
        f"town_hall_{town_hall}",
        size,
        size
    )


# Load unit artwork
def load_unit(unit, size=80):

    return load_image(
        unit["category"],
        unit["name"],
        size,
        size
    )


# Clear cached artwork
def clear_cache():

    load_image.cache_clear()
