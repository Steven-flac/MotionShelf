# MotionShelf user guide

Follow the [installation instructions](README.md) first. Open **Launch.cmd** on Windows or **Launch.command** on macOS. Keep the terminal open while the app is running.

## Explore

1. Review the four **Style references**. MotionShelf favors finished product animations, kinetic typography, UI transitions, and brand films. A card opens the original post if a local preview is unavailable.
2. Enter a phrase such as **AI motion graphics**. Choose TikTok, Instagram, or both, then select **Search**. The default target is 50 videos across both sources combined. The number of matching clips depends on availability and filtering.
3. For a more specific search, enter **flower animation** and set **Auto focus** to **petals opening**. You can also search in Indonesian, for example **referensi motion bunga**.
4. Hover over a card to preview a clip. Click to open the player. **Play best match** starts shortly before the strongest visual match. The bars show relative similarity within the clip. They are not confidence percentages.
5. Pause at a frame you like and select **Save current frame** for a PNG. Select **Download clip** for a silent MP4 or **Source** to open the original post.

Enable reduced motion in your operating system to disable interface animations and hover playback.

## Import and organize

- **Import videos** accepts up to 50 local files or direct public TikTok and Instagram links, one link per line. Supported file types are MP4, MOV, M4V, MKV, and WebM. The duration limit is five minutes per video. Local files can be up to 300 MB each. Online downloads are capped at 200 MB each.
- **Library** shows clips that passed the style filter. Use **Search library** to rank them by a different visual query without downloading them again. The player updates the similarity graph and best match. The original cover image stays the same.
- **Session history** opens earlier sessions. **View progress** returns to an active session after a page refresh. **Stop** preserves completed clips.
- **Favorites** stores bookmarks in the current browser. Clearing site data can remove those bookmarks. The video files remain on disk.
- **Open folder** opens your library or session in Explorer or Finder. Each session contains a results file, clip folders with MP4 and JPG files, and local search indexes. Online clips are silent. Imported source files retain their original audio.
- To archive a session, stop the server and move the session folder out of the library. Unprocessed local imports may remain in the imports folder. Set the environment variable `MOTIONSHELF_LIBRARY` before launching to choose a different storage location.

## Search and filtering

[DDGS](https://pypi.org/project/ddgs/) finds public video links through web search indexes. Results can differ from the platforms’ own search pages. If you set `SERPER_API_KEY`, searches use Serper and may consume your account quota. Leave it unset to use the default search. [yt-dlp](https://github.com/yt-dlp/yt-dlp) and FFmpeg retrieve the visual track.

MotionShelf checks for cuts roughly eight times per second. It divides long takes into shorter clips and compares roughly three frames per second against your request using [CLIP vision](https://huggingface.co/Xenova/clip-vit-base-patch32) and a [multilingual text model](https://huggingface.co/sentence-transformers/clip-ViT-B-32-multilingual-v1). Ranking uses subject similarity, motion intensity, and changes leading up to a visual match.

The app compares frames with the style profile and screens for editing tutorials before choosing scenes. A tutorial may slip through, and an unusual animation may be missed. Camera movement can also trigger the **Shape emerging** label. If results are sparse, try different keywords or import a video directly.

## Troubleshooting

- **Setup failed** — Check that Python 3.12 is available, you have free disk space, and the network can reach PyPI and Hugging Face. Run Setup again. Existing verified model downloads are reused.
- **No local preview** — Try running Setup again if the original TikTok post is accessible. A missing preview does not disable matching.
- **Browser did not open** — Visit [the local app](http://127.0.0.1:8765/) while the terminal remains open. If you changed the port, use the address printed in the terminal.
- **Stop the app** — Choose **Local AI → Stop local server** or press Ctrl+C in the terminal after the active session finishes.
