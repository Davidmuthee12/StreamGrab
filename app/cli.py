from rich.prompt import Prompt

from .utils import DOWNLOAD_DIR, console


def prompt_download_options(url=None):
    console.print("\n[bold bright_blue]Universal Video Downloader[/bold bright_blue]\n")

    if not url:
        url = Prompt.ask("Enter video or playlist URL")

    playlist = (
        Prompt.ask(
            "Download entire playlist? (y/n)",
            default="n",
        ).lower()
        == "y"
    )

    playlist_name = None
    if playlist:
        playlist_name = Prompt.ask("Enter a name for the playlist folder")

    mode = Prompt.ask(
        "Choose download type",
        choices=["video", "audio"],
        default="video",
    )

    quality = "best"
    if mode == "video":
        quality = Prompt.ask(
            "Choose quality",
            choices=["best", "1080", "720", "480", "360"],
            default="best",
        )

    return {
        "url": url,
        "mode": mode,
        "quality": quality,
        "playlist": playlist,
        "playlist_name": playlist_name,
    }


def print_download_location():
    console.print(f"\n[bold green]Downloads saved to:[/bold green]\n{DOWNLOAD_DIR}")
