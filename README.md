# reel scraper

downloads instagram reels. yt-dlp does all the work, i just wrapped it.

## setup

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
```

ffmpeg comes with it. you're welcome.

## use

```bash
python3 reel.py "URL"                  # best quality
python3 reel.py --compat "URL"         # won't play? use this
python3 reel.py --caption "URL"        # video + description
python3 reel.py --caption-only "URL"   # just the description
python3 reel.py -f links.txt           # one link per line
```

stuff lands in `downloads/`. don't like it? `-o somewhere_else`.

## it broke

probably instagram changed something. update and try again:

```bash
uv pip install -U --python .venv/bin/python -r requirements.txt
```

still broken? maybe it wants a login:

```bash
.venv/bin/python reel.py --cookies-from-browser firefox "URL"
```

haven't tested that one. use a spare account.

## notes

- public reels don't need a login
- over requests will get rate limit 

## todo

- tests (lol)
