# MotionShelf · AI agent handoff

MotionShelf is a local motion design research tool. The user wants finished work such as product demos, kinetic typography, animated interfaces, and brand films. A search for “referensi motion bunga” should favor the moment petals take shape. A tutorial with a polished opening shot should still be filtered out.

Start with [README.md](README.md) for installation and [GUIDE.md](GUIDE.md) for user-facing behavior. Run `git status --short --branch` and `git log -3 --oneline` to check the current checkout. Inspect existing changes before editing.

## Run a separate development instance

Use Python 3.12. Run Setup once per checkout. The `--no-previews` option skips social media downloads. Model installation still needs network access on the first run. Keep the terminal open and use the printed address. Choose another unused port if 8766 is occupied.

### Windows PowerShell

```powershell
.\Setup.cmd --no-previews
$env:MOTIONSHELF_LIBRARY = Join-Path ([System.IO.Path]::GetTempPath()) ("motionshelf-" + [guid]::NewGuid())
.\.venv\Scripts\python.exe -X utf8 app.py --no-browser --port 8766
```

### macOS Terminal

```sh
chmod +x Setup.command Launch.command
./Setup.command --no-previews
export MOTIONSHELF_LIBRARY="$(mktemp -d)"
.venv/bin/python -X utf8 app.py --no-browser --port 8766
```

Stop your instance with Ctrl+C. The default user instance is usually on port 8765. Check for an active job before restarting it. Importing `app.py` initializes the library and may mark interrupted sessions as stopped, so set the temporary path before importing it in a script.

## Find the code for a task

| Task | Start here | Important behavior |
| --- | --- | --- |
| Search and download | [sources.py](sources.py) | `intent` extracts the topic, `discover` alternates sources, and `canonical` validates public links. The default target is 50 videos total. |
| Filter tutorials | [curate.py](curate.py) | `instructional` checks metadata. `select` rejects whole videos before individual scenes. `has_detail` removes blank covers. |
| Detect and score scenes | [vision.py](vision.py) | `sample` finds cuts and motion. `Clip` embeds frames and text. `rank` computes the peak, motion and similarity curve. `analyse` exports accepted clips. |
| Manage jobs and storage | [app.py](app.py) | A single background worker handles search and import. `search_library` reuses saved embeddings. The HTTP server binds to loopback. |
| Change layout or animation | [web/index.html](web/index.html), [web/app.js](web/app.js), [web/style.css](web/style.css) | Plain HTML, JavaScript, CSS and Canvas. No frontend build step. Keep reduced-motion behavior and keyboard controls. |
| Change installation or models | [install.py](install.py), [runtime.py](runtime.py), [models.py](models.py), [requirements.txt](requirements.txt) | Setup creates a virtual environment, checks model hashes and prepares FFmpeg. Mac Intel uses a separate ONNX Runtime constraint. |

## Preserve the data model

- New sessions live in `Library/<session>/results.json`. Existing `Koleksi/` libraries and `hasil.json` manifests remain readable. An explicit `MOTIONSHELF_LIBRARY` overrides the default.
- Each accepted video has a subfolder containing numbered MP4 clips, JPG covers and `index.npz`. The index holds `times`, `features`, `motion`, and `spans`. Times are seconds in the source video.
- A clip with `number = 4` maps to `003.mp4` and row 3 of the original spans. Filtering can leave gaps. Never derive that index from the clip's current position in a sorted list.
- Re-ranking must preserve the original source, start and end timestamps. Apply the style boost once. Opening a saved session should not rewrite previously exported files.
- Bookmarks are stored in browser local storage. A different host or port has a separate set of favorites.

## Change filtering or ranking

1. Reproduce the issue with a permitted local fixture. Record the query, source duration, selected scene numbers and expected moment.
2. Check which stage removed the clip. Search metadata, video-level rejection, scene selection, and cover detail are separate gates. A rejected video never reaches keyword ranking.
3. Compare before and after on both finished work and tutorials. Check an editor timeline with a finished intro, a minimal UI animation, a blank transition and a multi-scene clip with the subject in the middle.
4. The numeric profile in `models/style.npz` contains normalized 512-dimensional example vectors. The positive groups are Gemini, Opal, Apple-style motion and Gojek. Negative groups are editing and other footage. The wanted and unwanted groups are text embeddings. Preview video downloads do not rebuild this profile.
5. If changing the encoder, check embedding compatibility with the profile and old indexes. Document any required migration. The original profile-building dataset is not in this repository. Use permitted fixtures and keep raw footage out of Git.

## Verify changes

Run the commands for the current platform from the project root.

| Check | Windows PowerShell | macOS Terminal |
| --- | --- | --- |
| Functional tests | `.\.venv\Scripts\python.exe -X utf8 -m unittest -v` | `.venv/bin/python -X utf8 -m unittest -v` |
| Frontend syntax | `node --check web/app.js` | `node --check web/app.js` |
| Review changes | `git diff --check` | `git diff --check` |

[Tests](test_portable.py) cover the launcher, HTTP server, model inference, scene cuts, silent MP4 output, style selection and folder actions. [Desktop checks](.github/workflows/desktop.yml) runs them on Windows x64, Mac Intel and Apple Silicon. Live search quality and visual layout need separate checks.

For interface changes, open the development URL. Check the four reference cards with and without previews, keyboard navigation, reduced motion, video playback, bookmarks, imports, and library re-ranking. Verify that a missing preview opens its source. Test both wide and narrow layouts.

For network changes, keep tests small. Use one accessible link per platform when authorized. Report discovery, download, analysis and accepted clip counts separately. A platform block is different from a style rejection.

## Before handing off

Review `git diff --cached --stat` and `git status --short`. This is a public repository. Keep credentials, the user's library, browser data, downloads, logs and raw media out of commits. Preserve executable mode and LF endings for both Mac launchers.

Summarize the changes, tests run, remaining limitations and the next concrete step if one is needed. Update these instructions when setup, storage, or supported platforms change.
