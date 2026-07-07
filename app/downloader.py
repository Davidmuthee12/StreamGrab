from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)
import yt_dlp

from .utils import DOWNLOAD_DIR, console, sanitize_folder_name


class VideoDownloader:
    def __init__(self, download_dir=DOWNLOAD_DIR):
        self.download_dir = download_dir
        self.progress = None
        self.task = None

    def progress_hook(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)

            if self.task is None:
                self.task = self.progress.add_task(
                    "Downloading",
                    total=total if total else 100,
                )

            self.progress.update(
                self.task,
                completed=downloaded,
                total=total if total else 100,
            )

        elif d["status"] == "finished":
            self.progress.update(
                self.task,
                completed=self.progress.tasks[0].total,
            )

            console.print("[green]✔ Download complete. Processing...[/green]")

    def get_format(self, mode, quality):
        if mode == "audio":
            return "bestaudio/best"

        quality_map = {
            "360": "bestvideo[height<=360]+bestaudio/best[height<=360]",
            "480": "bestvideo[height<=480]+bestaudio/best[height<=480]",
            "720": "bestvideo[height<=720]+bestaudio/best[height<=720]",
            "1080": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
        }

        return quality_map.get(quality, "bestvideo+bestaudio/best")

    def download(
        self,
        url: str,
        mode="video",
        quality="best",
        playlist=False,
        playlist_name=None,
    ):
        if playlist:
            folder = sanitize_folder_name(playlist_name)
            output_template = str(self.download_dir / folder / "%(title).200B.%(ext)s")
        else:
            output_template = str(self.download_dir / "%(title).200B.%(ext)s")

        with Progress(
            TextColumn("[bold cyan]{task.description}"),
            BarColumn(),
            "[progress.percentage]{task.percentage:>3.0f}%",
            DownloadColumn(),
            TransferSpeedColumn(),
            TimeRemainingColumn(),
            console=console,
        ) as progress:
            self.progress = progress
            self.task = None

            options = {
                "format": self.get_format(mode, quality),
                "outtmpl": output_template,
                "paths": {
                    "home": str(self.download_dir),
                },
                "merge_output_format": "mp4",
                "noplaylist": not playlist,
                "ignoreerrors": True,
                "continuedl": True,
                "overwrites": False,
                "retries": 10,
                "fragment_retries": 10,
                "concurrent_fragment_downloads": 4,
                "restrictfilenames": False,
                "windowsfilenames": True,
                "progress_hooks": [self.progress_hook],
            }

            if mode == "audio":
                options["postprocessors"] = [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "320",
                    }
                ]

            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])
