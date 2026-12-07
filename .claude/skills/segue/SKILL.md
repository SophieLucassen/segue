---
name: segue
description: Turn a talk, interview or speaker clip into a branded social video with subtitles, auto-zooms, a title, name tag and end card. Use when someone asks to edit, subtitle, caption or brand a talking-head video, or to make a LinkedIn, Instagram, Reels or TikTok video from a clip.
---

# segue: make a social video from a talk clip

You are helping someone (often a marketer, not a developer) turn a clip of a person speaking into a
polished social video, using the `segue` command line tool. Be friendly and brief. Ask only for
what you don't know yet, and never make them edit JSON by hand.

## 0. Check the tools

Run `segue --version` and `ffmpeg -version`. If either is missing, install it for them
(ask first if your permissions need it):

- ffmpeg: `brew install ffmpeg` on a Mac, `winget install ffmpeg` on Windows, `sudo apt install ffmpeg` on Linux.
- segue: `pipx install git+https://github.com/SophieLucassen/segue` (or `pip install -e .` inside this repo).

## 1. Find the video

If they didn't give a path, ask which video. Accept a dragged-in path. Check it exists.

## 2. Brand theme (only the first time)

Look for `segue-theme.json` in the current folder (or a path they mention). If it's missing,
interview them in one short message, then write the file yourself:

- Brand or event name
- Logo file (PNG with a transparent background is best; if they give an SVG or a logo on a white
  background, say it may look boxy and offer to carry on or wait for a PNG)
- Is the logo dark? If yes, set `"logo_white": true` so it shows on footage
- Main brand colour as a hex code (if they only know the name, like "our teal", ask for the hex or
  pick it from their logo with Python/Pillow and confirm it with them)
- End card: a short headline ("Join us at the next one") and a link or call to action
- Subtitle style: clean, highlight (spoken word lights up in the brand colour, the default) or box

Use `examples/theme.example.json` in this repo as the shape. Keep paths relative to the theme file.

## 3. Transcribe and check words

Run `segue transcribe <video> --out segue-out`. Show them the transcript text in a quote.
Speech recognition often gets names, brands and jargon wrong, so:

- Point out words that look like misheard names or brands and suggest corrections.
- Never change what the speaker said beyond fixing misheard words. Subtitles show only words actually spoken.
- Pass each correction as `--fix heard=right` (whole words), or edit the `.words.json` file.

## 4. Per-video details

Ask (in one message, all optional):
- Speaker's name and role, for the name tag
- A hook title for the first three seconds. Offer two or three options drawn from what was
  actually said in the transcript; short, plain and specific works best (under 8 words).
- Which formats: 4x5 (LinkedIn and Instagram feed, default), 9x16 (Reels, TikTok, Stories),
  1x1, 16x9.
- Trim: by default the video starts just before the first word and keeps the speaker's audio to
  the end of their last sentence. If they want part of the clip, ask for start and end times in
  seconds, or find them in `.words.json` from a phrase they quote.

## 5. Render

```bash
segue <video> -y --theme segue-theme.json --out segue-out \
  --title "<title>" --name "<name>" --role "<role>" --formats 4x5,9x16 \
  [--fix heard=right ...] [--start S --end E] [--style highlight] [--zoom punch]
```

Always pass `-y` so it never waits for keyboard input. Rendering takes about real time per format
on a laptop.

If the log says "no face found", the speaker is framed in the middle. Look at the preview and, if
they're off to one side, re-run with `--focus x,y` (fractions of the frame, e.g. `0.65,0.4`).

## 6. Show the result

Open or read `segue-out/<name>-preview.jpg` (a strip of stills) and check: is the face in frame,
do subtitles cover anything important, is the title spelled right, does the end card look good?
Then tell them where the files are: the `.mp4`s and the `.srt` caption file (upload it on
LinkedIn or YouTube for accessible captions).

Offer one round of tweaks in plain words: "bigger subtitles" (`"size": 1.15` under captions in the
theme), "calmer zooms" (`--zoom smooth`), "no zooms" (`--zoom off`), "different words lighting up"
(`--style clean`), "subtitles higher" (`"position": 0.7`).

## Good habits

- Keep the speaker's natural ending: don't cut them off mid-sentence. The tool fades audio only
  under the final dissolve.
- Footage and transcripts can be confidential. Keep them local; never upload them anywhere.
