# yt_save

A lightweight Python script to archive specific YouTube videos to your PC at the highest available resolution. By default, videos are saved as `.mp4` files in `D:\YouTube`.

## Setup (Windows / PowerShell)

1. Install `yt-dlp` (with its default JS challenge solver):
   ```powershell
   python -m pip install -U "yt-dlp[default]"
   ```

2. Install **FFmpeg** (merges high-resolution video and audio) and **Deno** (JavaScript runtime required by `yt-dlp` for YouTube):
   ```powershell
   winget install Gyan.FFmpeg
   winget install DenoLand.Deno
   ```

3. **Restart PowerShell or VS Code completely** so the new tools are recognized in `PATH`.

4. Verify everything is ready:
   ```powershell
   python -m yt_dlp --version
   ffmpeg -version
   deno --version
   ```

## Usage

Always wrap URLs in double quotes so PowerShell does not misinterpret special characters like `&`.

**Download a single video:**
```powershell
python .\yt_save.py "<youtube-url>"
```

**Download multiple videos in one run:**
```powershell
python .\yt_save.py "<youtube-url-1>" "<youtube-url-2>"
```

**Interactive mode (paste links one by one):**
```powershell
python .\yt_save.py
```
Press `Enter` on an empty line to exit.

## Options

| Flag | Default | Description |
| :--- | :--- | :--- |
| `-o`, `--output` | `D:\YouTube` | Save videos to a different folder. |
| `-N`, `--fragments` | `8` | Number of parallel fragment connections per video (higher can speed up HLS/DASH downloads; lower if fragments drop). |
| `--force` | Off | Re-download a video even if its ID is already logged in `archive.txt`. |

**Examples:**
```powershell
# Save to a subfolder with 12 parallel connections
python .\yt_save.py "<youtube-url>" -o "D:\YouTube\Tech" -N 12

# Force re-download of an already archived video
python .\yt_save.py "<youtube-url>" --force
```

## How It Works

* **Highest quality:** Grabs the best available video and audio streams (including 4K/VP9/AV1) and losslessly remuxes them into `.mp4` via FFmpeg.
* **Filename format:** Files are saved as `Video Title [VideoID].mp4` with Windows-safe characters.
* **Duplicate protection:** Completed video IDs are recorded in `D:\YouTube\archive.txt` so pasting the same link twice skips it automatically.
* **Single-video safety:** If a link includes a playlist parameter (`&list=...`), only the specific video is downloaded.
* **Safe resume:** Press `Ctrl+C` to pause a long download; running the same command later resumes from where it stopped.

## Troubleshooting

* **Downloads suddenly fail or show format errors:** YouTube updates its site frequently. Update `yt-dlp` first:
  ```powershell
  python -m pip install -U "yt-dlp[default]"
  ```
* **`ffmpeg` or `deno` not found after installing:** Close all PowerShell and VS Code windows completely and reopen them.