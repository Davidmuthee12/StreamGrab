from rich.progress import (
    Progress,
    TextColumn,
    BarColumn,
    DownloadColumn,
    TransferSpeedColumn,
    TimeRemainingColumn,
)

import yt_dlp

from .utils import DOWNLOAD_DIR, console, sanitize_folder_name


class VideoDownloader:
    def __init__(self, download_dir=DOWNLOAD_DIR):
        self.download_dir = download_dir
        self.progress = None
        self.task = None

    def progress_hook(self, d):
        status = d.get("status")

        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 100

            downloaded = d.get("downloaded_bytes", 0)

            if self.task is None:
                self.task = self.progress.add_task(
                    "Downloading",
                    total=total,
                )

            self.progress.update(
                self.task,
                completed=downloaded,
                total=total,
            )

        elif status == "finished":
            if self.task is not None:
                self.progress.update(
                    self.task,
                    completed=self.progress.tasks[0].total,
                )

            console.print("[green]✔ Download finished. Processing...[/green]")

    def detect_site(self, url: str):

        opts = {
            "quiet": True,
            "skip_download": True,
        }

        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)

        extractor = info.get("extractor", "").lower().replace(":", "")

        return extractor

    def get_format(self, mode, quality, extractor):

        if mode == "audio":
            return "bestaudio/best"

        compatible_mp4 = "[format_id!*=bytevc1][ext=mp4][vcodec!=none][acodec!=none]"
        has_video_and_audio = "[vcodec!=none][acodec!=none]"
        merged_video_audio = "bestvideo*+bestaudio/bestvideo+bestaudio"

        #
        # Social platforms often expose both silent high-res video streams and
        # lower-res MP4s with embedded audio. Prefer a muxed video with audio
        # first so TikTok does not pick a silent bytevc1 stream as "best".
        #
        if any(
            site in extractor
            for site in (
                "tiktok",
                "instagram",
                "facebook",
                "twitter",
                "x",
                "reddit",
                "threads",
            )
        ):
            return (
                f"best{compatible_mp4}/"
                f"best[ext=mp4]{has_video_and_audio}/"
                f"best{has_video_and_audio}/"
                f"{merged_video_audio}"
            )

        #
        # YouTube / Vimeo / others
        #

        quality_map = {
            "360": f"bestvideo[height<=360]+bestaudio/best[height<=360]{has_video_and_audio}",
            "480": f"bestvideo[height<=480]+bestaudio/best[height<=480]{has_video_and_audio}",
            "720": f"bestvideo[height<=720]+bestaudio/best[height<=720]{has_video_and_audio}",
            "1080": f"bestvideo[height<=1080]+bestaudio/best[height<=1080]{has_video_and_audio}",
        }

        return quality_map.get(
            quality,
            f"{merged_video_audio}/best{has_video_and_audio}",
        )

    def download(
        self,
        url: str,
        mode="video",
        quality="best",
        playlist=False,
        playlist_name=None,
    ):

        extractor = self.detect_site(url)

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
                "format": self.get_format(
                    mode,
                    quality,
                    extractor,
                ),
                "outtmpl": output_template,
                "merge_output_format": "mp4",
                "noplaylist": not playlist,
                "continuedl": True,
                "overwrites": False,
                "ignoreerrors": True,
                "retries": 10,
                "fragment_retries": 10,
                "extractor_retries": 5,
                "file_access_retries": 5,
                "socket_timeout": 30,
                "concurrent_fragment_downloads": 4,
                "windowsfilenames": True,
                "restrictfilenames": False,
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
