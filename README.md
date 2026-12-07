# yt_save

Download YouTube videos at the highest available resolution and save them as `.mp4` files in `D:\YouTube`.

## Setup

1. Install `yt-dlp` with its default JavaScript solver:
   ```
   python -m pip install -U "yt-dlp[default]"
   ```

2. Install `ffmpeg` and `deno` using your package manager (`winget`, `brew`, or `apt`), then add both to your `PATH`.
   - `ffmpeg` merges separate high-res video and audio streams into `.mp4`. Without it, the script falls back to the best single-stream format (usually 720p max).
   - `deno` solves the JavaScript challenges YouTube requires.

3. Restart your terminal and check all three tools:
   ```
   python -m yt_dlp --version
   ffmpeg -version
   deno --version
   ```

## Usage

Wrap URLs in double quotes so your shell ignores characters like `&`.

One video:
```
python yt_save.py "<youtube-url>"
```

Multiple videos:
```
python yt_save.py "<youtube-url-1>" "<youtube-url-2>"
```

Interactive mode (paste one link per line, then press Enter on a blank line or `Ctrl+C` to quit):
```
python yt_save.py
```

## Options

| Flag | Default | What it does |
| :--- | :--- | :--- |
| `-o`, `--output` | `D:\YouTube` | Change the destination folder. |
| `-N`, `--fragments` | `8` | Parallel fragment connections per video (minimum `1`). |
| `--force` | Off | Re-download even if the video ID is in `archive.txt`. |

Examples:
```
# Save to a custom folder with 12 parallel connections
python yt_save.py "<youtube-url>" -o "D:\YouTube\Tech" -N 12

# Re-download an archived video
python yt_save.py "<youtube-url>" --force
```

## Speed and parallelism

- **8 parallel fragments per video.** For HLS and DASH streams, `yt_save.py` pulls 8 fragments at once instead of one at a time. Raise `-N` on fast connections, or lower it if fragments drop.
- **One video at a time.** When you pass multiple URLs, the script downloads them in order while parallelizing each video's fragments. This fills your connection without scrambling terminal output or tripping rate limits.
- **10 MiB HTTP chunks.** The script requests non-fragmented streams in 10 MiB chunks to reduce single-stream throttling.
- **Retries and resume.** Retries failed downloads 10 times, dropped fragments 10 times, and file-access errors 5 times. Hit `Ctrl+C` to pause. Re-run the same command to pick up where you left off.

## Behavior

- **Max quality:** Pulls `bv*+ba/b` regardless of source container and remuxes to `.mp4` without re-encoding.
- **Filenames:** Saves as `Video Title [VideoID].mp4` using Windows-safe characters.
- **Skip duplicates:** Writes finished video IDs to `archive.txt` in the destination folder and skips them on repeat runs.
- **Single video only:** Ig