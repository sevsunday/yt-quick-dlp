import argparse
import shutil
import sys
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    print("Missing dependency: run 'python -m pip install -U \"yt-dlp[default]\"' first.", file=sys.stderr)
    sys.exit(1)

DEFAULT_OUTPUT_DIR = Path(r"D:\YouTube")
DEFAULT_CONCURRENT_FRAGMENTS = 8
HTTP_CHUNK_SIZE_BYTES = 10 * 1024 * 1024  # 10 MiB chunks to reduce single-stream throttling


def build_options(
    output_dir: Path,
    force: bool = False,
    fragments: int = DEFAULT_CONCURRENT_FRAGMENTS,
) -> dict:
    has_ffmpeg = shutil.which("ffmpeg") is not None

    if has_ffmpeg:
        # Always grab the highest resolution video + best audio regardless of source container
        fmt = "bv*+ba/b"
    else:
        print("[Note] FFmpeg not found; falling back to best single-stream format (usually max 720p).")
        fmt = "b"

    opts = {
        "outtmpl": str(output_dir / "%(title)s [%(id)s].%(ext)s"),
        "format": fmt,
        "noplaylist": True,
        "windowsfilenames": True,
        "ignoreerrors": False,
        # Speed & reliability optimizations
        "concurrent_fragment_downloads": max(1, fragments),
        "http_chunk_size": HTTP_CHUNK_SIZE_BYTES,
        "continuedl": True,
        "retries": 10,
        "fragment_retries": 10,
        "file_access_retries": 5,
    }

    if has_ffmpeg:
        # Lossless remux (-c copy) into MP4 without re-encoding
        opts["merge_output_format"] = "mp4"

    if not force:
        opts["download_archive"] = str(output_dir / "archive.txt")

    return opts


def download_videos(
    urls: list[str],
    output_dir: Path,
    force: bool = False,
    fragments: int = DEFAULT_CONCURRENT_FRAGMENTS,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    opts = build_options(output_dir, force=force, fragments=fragments)

    with yt_dlp.YoutubeDL(opts) as ydl:
        for url in urls:
            clean_url = url.strip().strip('"').strip("'")
            if not clean_url:
                continue
            try:
                ydl.download([clean_url])
            except yt_dlp.utils.DownloadError as exc:
                print(f"[Error] Could not download {clean_url}: {exc}", file=sys.stderr)
            except KeyboardInterrupt:
                print("\n[Interrupted] Partial download kept; re-run the same command to resume.")
                sys.exit(130)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download specific YouTube videos at the highest available resolution."
    )
    parser.add_argument(
        "urls",
        nargs="*",
        help="One or more YouTube video URLs (wrapped in double quotes).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Destination folder (default: {DEFAULT_OUTPUT_DIR})",
    )
    parser.add_argument(
        "-N",
        "--fragments",
        type=int,
        default=DEFAULT_CONCURRENT_FRAGMENTS,
        help=f"Parallel fragment connections per video (default: {DEFAULT_CONCURRENT_FRAGMENTS})",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download even if the video ID is already in archive.txt.",
    )
    args = parser.parse_args()

    if args.urls:
        download_videos(args.urls, args.output, force=args.force, fragments=args.fragments)
        return

    print(f"Saving to: {args.output} (max quality, {max(1, args.fragments)} parallel fragments)")
    print("Paste a YouTube URL and press Enter (leave blank to quit):")
    while True:
        try:
            url = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not url:
            break
        download_videos([url], args.output, force=args.force, fragments=args.fragments)


if __name__ == "__main__":
    main()