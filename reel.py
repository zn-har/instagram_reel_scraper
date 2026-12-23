#!/usr/bin/env python3
import argparse
import re
import sys
from pathlib import Path

import imageio_ffmpeg
import yt_dlp

REEL_URL = re.compile(
    r"^https?://(?:www\.)?instagram\.com/(?:[\w.]+/)?(?:reels?|p|tv)/([\w-]+)"
)


def clean_url(url):
    """Drop tracking parameters; return None if this is not a reel/post URL."""
    match = REEL_URL.match(url.strip())
    return f"https://www.instagram.com/reel/{match.group(1)}/" if match else None


def save_caption(info, url, out):
    """Write the post caption to <reel id>.txt."""
    caption = info.get("description")
    if not caption:
        print(f"No caption: {url}")
        return
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{REEL_URL.match(url).group(1)}.txt"
    path.write_text(caption + "\n", encoding="utf-8")
    print(f"Caption saved: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="*", help="reel URLs")
    parser.add_argument("-f", "--file", type=Path, help="text file, one URL per line")
    parser.add_argument("-o", "--out", type=Path, default=Path("downloads"))
    parser.add_argument(
        "--compat",
        action="store_true",
        help="ready-made MP4 (lower resolution, plays on more devices)",
    )
    parser.add_argument(
        "--caption", action="store_true", help="also save the post caption as .txt"
    )
    parser.add_argument(
        "--caption-only", action="store_true", help="save the caption, skip the video"
    )
    parser.add_argument(
        "--cookies-from-browser",
        metavar="BROWSER",
        help="use login from e.g. firefox, only if Instagram demands it",
    )
    args = parser.parse_args()

    raw = list(args.urls)
    if args.file:
        lines = (line.strip() for line in args.file.read_text().splitlines())
        raw += [line for line in lines if line and not line.startswith("#")]
    if not raw:
        parser.error("give at least one URL or --file")

    failed = []
    urls = []
    for item in raw:
        url = clean_url(item)
        if url is None:
            failed.append(item)
            print(f"Not a reel URL: {item}", file=sys.stderr)
        elif url not in urls:
            urls.append(url)

    options = {
        # "b" = single file with audio and video; "bv*+ba" = best streams, merged.
        "format": "b" if args.compat else "bv*+ba/b",
        "merge_output_format": "mp4",
        "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
        "outtmpl": str(
            args.out / ("%(id)s_compat.%(ext)s" if args.compat else "%(id)s.%(ext)s")
        ),
        "sleep_interval_requests": 1,
    }
    if args.cookies_from_browser:
        options["cookiesfrombrowser"] = (args.cookies_from_browser,)

    with yt_dlp.YoutubeDL(options) as ydl:
        for url in urls:
            try:
                info = ydl.extract_info(url, download=not args.caption_only)
            except yt_dlp.utils.DownloadError:
                failed.append(url)  
                continue
            if args.caption or args.caption_only:
                save_caption(info, url, args.out)

    if failed:
        print("\nFailed:", *failed, sep="\n  ", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
