# Any Download

A small interactive command-line downloader for video and audio URLs supported by [yt-dlp](https://github.com/yt-dlp/yt-dlp). It can download a single item or a playlist, and saves downloads under `F:\downloads\all-downloads`.

## Requirements

- Windows
- Python 3.10 or later
- FFmpeg available on `PATH` for merging separate video/audio streams and converting audio to MP3

## Setup

Open PowerShell in the project directory and create the virtual environment and install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The included `any_download.cmd` launcher uses this project-local `.venv`. Keep the launcher, `main.py`, and `.venv` together in the project directory.

## Run the downloader

From the project directory, start the app and enter a URL when prompted:

```powershell
py main.py
```

Or provide the URL directly:

```powershell
py main.py "https://example.com/video"
```

The app asks whether to download a playlist, then asks for video or audio. For video, choose `best`, `1080`, `720`, `480`, or `360`. Audio is extracted as MP3 at 320 kbps. Downloads go to `F:\downloads\all-downloads`; playlists are placed in a named subfolder.

## Use `any_download` from any terminal directory

Add the project directory to your **user PATH**. In PowerShell, run:

```powershell
$project = 'F:\python_projects\any_download'
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if (($userPath -split ';') -notcontains $project) {
    [Environment]::SetEnvironmentVariable('Path', (($userPath.TrimEnd(';') + ';' + $project).Trim(';')), 'User')
}
```

Close and reopen the terminal so it loads the updated PATH. Then run:

```powershell
any_download "https://example.com/video"
```

The URL is passed to `main.py`; the app will prompt for the remaining download options. The command works in PowerShell and Command Prompt once the project directory is on PATH. To make it available to every Windows user, add the project directory to the system PATH instead (this requires administrator access).

## Project files

- `main.py` — command-line entry point.
- `app/cli.py` — interactive prompts and download-location message.
- `app/downloader.py` — yt-dlp configuration, format selection, and download progress.
- `app/utils.py` — shared console, download directory, and playlist-folder name handling.
- `any_download.cmd` — Windows launcher for using the app as `any_download`.
- `requirements.txt` — Python dependencies.
