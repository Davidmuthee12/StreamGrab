import argparse

from rich.console import Console

from app.cli import print_download_location, prompt_download_options
from app.downloader import VideoDownloader

console = Console()


def main():
    parser = argparse.ArgumentParser(description="Download video or audio from a URL.")
    parser.add_argument("url", nargs="?", help="Video or audio URL")
    args = parser.parse_args()

    options = prompt_download_options(url=args.url)
    downloader = VideoDownloader()

    try:
        downloader.download(
            url=options["url"],
            mode=options["mode"],
            quality=options["quality"],
            playlist=options["playlist"],
            playlist_name=options["playlist_name"],
        )

        print_download_location()
    except KeyboardInterrupt:
        console.print("\n[yellow]Download cancelled.[/yellow]")
    except Exception as e:
        console.print(f"\n[bold red]{e}[/bold red]")


if __name__ == "__main__":
    main()
