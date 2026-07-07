from pathlib import Path
import re

from rich.console import Console

console = Console()

DOWNLOAD_DIR = Path(r"F:\downloads\all-downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


def sanitize_folder_name(name: str) -> str:
    """Sanitize folder names for Windows."""

    name = re.sub(r'[<>:"/\\|?*]', "", name)
    name = re.sub(r"\s+", " ", name).strip()
    name = name.rstrip(".")

    if not name:
        name = "Playlist"

    return name[:120]
