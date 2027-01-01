# MotionShelf

[![Desktop checks](https://github.com/Steven-flac/MotionShelf/actions/workflows/desktop.yml/badge.svg)](https://github.com/Steven-flac/MotionShelf/actions/workflows/desktop.yml)

Find motion design references on TikTok and Instagram, or search your own video files. MotionShelf splits videos into scenes, filters out editing tutorials, and ranks the remaining clips by visual similarity to your query and four style references. Video analysis runs locally on your computer.

## Install

Use **64-bit Python 3.12** from [python.org](https://www.python.org/downloads/). Setup creates a virtual environment, installs FFmpeg, and downloads about 228 MB of AI models. Allow a few GB of free disk space for dependencies and your video library.

[Download the ZIP](https://github.com/Steven-flac/MotionShelf/archive/refs/heads/main.zip) and extract it, or clone the project.

```sh
git clone https://github.com/Steven-flac/MotionShelf.git
cd MotionShelf
```

### Windows 11 x64

Double-click **Setup.cmd** once, then **Launch.cmd**. If setup cannot find Python, install Python 3.12 with the Python Launcher or add it to PATH. You can also run the following commands in PowerShell from the project folder.

```powershell
.\Setup.cmd
.\Launch.cmd
```

### macOS 15 or later, Apple Silicon and Intel

Open Terminal in the project folder. Run these commands once. The first command restores executable permissions if you downloaded the ZIP.

```sh
chmod +x Setup.command Launch.command
./Setup.command
./Launch.command
```

For subsequent launches, open **Launch.command**.

## Find a clip

Open [MotionShelf on this computer](http://127.0.0.1:8765/) and keep the terminal open. Try **flower animation** or **referensi motion bunga**. Use **Auto focus** to narrow the search to a specific visual, such as petals unfolding. Select a result and click **Play best match** to see the motion leading into the strongest match.

To exit, select **Local AI → Stop local server**. See the [user guide](GUIDE.md) for imports, exports, and troubleshooting.

## Privacy and storage

- Online search sends your query to search engines. Public posts may be unavailable or require sign-in. MotionShelf does not use your social media accounts or browser cookies. Only download content you have permission to save.
- Setup attempts to fetch four silent reference previews directly from TikTok. To skip this, run `Setup.cmd --no-previews` or `./Setup.command --no-previews`. Missing previews link to the original posts. Style filtering works without them.
- Model downloads are checked against SHA-256 digests. The repository includes a numerical style profile in `models/style.npz`. It excludes downloaded models, cached previews, local videos, search history, and virtual environments.
- New installations store sessions in `Library/`. Existing installations with a `Koleksi/` folder keep using that folder. To move your work, stop the server and copy your library to the new installation. Favorites are stored in your browser.

## Development

See the [AI agent handoff](skills.md) for development commands, the code map, library compatibility notes, and a checklist for changing scene selection. [AGENTS.md](AGENTS.md) is the entry point for coding agents.

### Tests

[GitHub Actions](https://github.com/Steven-flac/MotionShelf/actions) runs installation and functional tests on Windows and both Mac architectures. Tests cover the launcher, local server, model inference, style filtering, scene detection, and silent MP4 export using generated test footage. They do not depend on social media access.

After setup, run `.venv\Scripts\python.exe -m unittest -v` on Windows or `.venv/bin/python -m unittest -v` on macOS.
