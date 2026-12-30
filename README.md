# YTD — YouTube Downloader

A small desktop YouTube downloader. Paste a link and save it as **MP4** (video)
or **MP3** (audio only). `yt-dlp` under the hood, `ffmpeg` bundled.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)

---

## Features

- One-field UI — paste a YouTube URL, press Enter, done. Batch mode takes one URL per line.
- MP4 with the best available video + audio, or MP3 (192 kbps) with the title in the tags.
- Light and dark themes; English and Portuguese.
- Live progress bar with download speed.
- Configurable download folder — set once on first launch, change anytime
  with the **Change...** button.
- Files are named after the video title (sanitized).
- Keeps `yt-dlp` up to date by itself, so a YouTube change does not require
  reinstalling the app.
- Bundled `ffmpeg` in the released packages — no extra installs.
- Installers for **Windows**, **macOS** and **Linux**, on Intel/AMD and ARM.

## Where the config lives

The download folder, language, theme and format are persisted across sessions in:

- **Linux:** `~/.config/ytd/config.json` (or `$XDG_CONFIG_HOME/ytd/`)
- **macOS:** `~/Library/Application Support/ytd/config.json`
- **Windows:** `%APPDATA%\ytd\config.json`

## How yt-dlp updates itself

YouTube changes often and an old `yt-dlp` stops working. The installed app
checks PyPI every 12 hours while open, and again when a download fails (then
it retries the download). A new version is checked against its SHA-256 and
loaded in a separate process first; if anything goes wrong, the current one
stays in use. The version in use is shown at the bottom of the window.

The copies live in `~/.local/share/ytd/engine` (Linux),
`~/Library/Application Support/ytd/engine` (macOS) or
`%LOCALAPPDATA%\ytd\engine` (Windows). Deleting that folder returns to the
bundled version.

## Why a desktop app

YouTube actively blocks downloads from datacenter IPs (cloud hosts / VPS).
Running on your own machine uses your residential IP, which is what
`yt-dlp` is designed for. The previous Streamlit version was migrated to
a native desktop app for this reason.

## Install

Grab the file for your system from the
[Releases page](https://github.com/helio-nogueira-cardoso/ytd/releases).
No Python or `ffmpeg` install needed.

| System | File |
|---|---|
| Windows 10/11 (most PCs) | `YTD-*-windows-x64-setup.exe` |
| Windows 11 on ARM | `YTD-*-windows-arm64-setup.exe` |
| Windows, no install | `YTD-*-windows-*-portable.zip` |
| macOS, Apple Silicon (M1 or newer) | `YTD-*-macos-apple-silicon.dmg` |
| macOS, Intel | `YTD-*-macos-intel.dmg` |
| Debian 12+, Ubuntu 22.04+, Mint 21+ | `ytd_*_amd64.deb` (ARM: `arm64`) |
| Fedora, openSUSE Tumbleweed | `ytd-*.x86_64.rpm` (ARM: `aarch64`) |
| Arch and other distros (glibc 2.35+) | `YTD-*-x86_64.AppImage` or `.tar.gz` |

- **Linux:** `sudo apt install ./ytd_*_amd64.deb` or
  `sudo dnf install ./ytd-*.x86_64.rpm`. For the AppImage:
  `chmod +x YTD-*.AppImage`, then double-click it.
- **macOS:** open the `.dmg` and drag YTD to Applications. The app is not
  notarized by Apple, so the first launch is blocked: go to System Settings →
  Privacy & Security and click **Open Anyway**.
- **Windows:** the installer is not signed. If SmartScreen appears, click
  **More info → Run anyway**.

## Install — from source

```bash
git clone https://github.com/helio-nogueira-cardoso/ytd.git
cd ytd
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Requires Python 3.10+. On Linux you may need `python3-tk` (Debian/Ubuntu:
`sudo apt install python3-tk`).

## Releasing

`.github/workflows/build.yml` builds every package, installs it on clean
systems, opens the app (`ytd --self-test`), runs a real `yt-dlp` update
(`ytd --update-test`) and only then publishes. Bump
`__version__` in `main.py`, then:

```bash
git tag v2.1.0
git push origin v2.1.0
```

To test without publishing, run the workflow by hand under the "Actions" tab.

## Project structure

```
.
├── main.py                       # CustomTkinter app + downloads
├── engine.py                     # loads and updates yt-dlp
├── packaging/                    # icons, .deb/.rpm/AppImage and Windows installer
├── requirements.txt              # yt-dlp, curl-cffi, imageio-ffmpeg, customtkinter
├── .github/workflows/build.yml   # cross-platform release builds
├── .gitignore
└── README.md
```

## Troubleshooting

- **"Sign in to confirm you're not a bot"** — your IP is being challenged
  by YouTube. Usually only happens on cloud/VPS IPs; residential
  connections rarely hit this. Try again or switch network.
- **`yt-dlp` errors after a YouTube change** — HTTP 403 on every video is the
  usual sign. Installed apps (2.1.0 or newer) update `yt-dlp` by themselves;
  from source, run `pip install --upgrade yt-dlp`.
- **Linux: `ModuleNotFoundError: No module named 'tkinter'`** — install
  the Tk binding for Python: `sudo apt install python3-tk`.

## Disclaimer

For personal and educational use only. Downloading YouTube videos may
violate [YouTube's Terms of Service](https://www.youtube.com/t/terms)
unless the content is offered for offline download (e.g. via YouTube
Premium) or is in the public domain / under a permissive license. The
author is not responsible for how this tool is used.

## Author

**Hélio Nogueira Cardoso**
GitHub: [@helio-nogueira-cardoso](https://github.com/helio-nogueira-cardoso)
