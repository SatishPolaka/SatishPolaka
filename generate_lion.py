#!/usr/bin/env python3
"""Build an animated red contribution calendar with a photorealistic lion PNG."""
import os, sys
from pathlib import Path
from datetime import date, timedelta
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont

USERNAME = os.getenv("GITHUB_USERNAME", "SatishPolaka")
OUTPUT = Path(os.getenv("OUTPUT_GIF", "dist/lion-contribution.gif"))
LION_PATH = Path("assets/lion.png")

WIDTH, HEIGHT = 1200, 300
LEFT, TOP = 72, 64
CELL, GAP = 13, 5
STEP = CELL + GAP
COLS = 53
BG = (10, 12, 16)
PALETTE = {
    0: (35, 23, 26),
    1: (112, 29, 37),
    2: (163, 30, 40),
    3: (211, 35, 45),
    4: (255, 49, 59),
}

def font(size, bold=False):
    options = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in options:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def fetch_calendar():
    end = date.today()
    start = end - timedelta(days=370)
    start -= timedelta(days=(start.weekday() + 1) % 7)
    url = f"https://github.com/users/{USERNAME}/contributions"
    r = requests.get(url, params={"from": start.isoformat(), "to": end.isoformat()},
                     headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    data = {}
    for node in soup.select("[data-date][data-level]"):
        try:
            data[date.fromisoformat(node["data-date"])] = max(0, min(4, int(node["data-level"])))
        except (ValueError, KeyError):
            pass
    if not data:
        raise RuntimeError("GitHub did not return contribution cells. Check public profile access.")
    return start, end, data

def week_row(day, start):
    return (day-start).days // 7, (day.weekday()+1) % 7

def draw_calendar(start, end, data, progress):
    im = Image.new("RGB", (WIDTH, HEIGHT), BG)
    d = ImageDraw.Draw(im)
    # Month labels
    seen = set()
    for n in range((end-start).days+1):
        day = start + timedelta(days=n)
        col, _ = week_row(day, start)
        if day.day == 1 and day.month not in seen:
            seen.add(day.month)
            d.text((LEFT+col*STEP, 27), day.strftime("%b"), font=font(14), fill=(218,220,225))
    for label, row in (("Mon",1),("Wed",3),("Fri",5)):
        d.text((18, TOP+row*STEP-1), label, font=font(12), fill=(130,135,145))

    # Smoothly clear cells as the lion moves across the calendar.
    clear_col = progress * COLS
    for n in range((end-start).days+1):
        day = start + timedelta(days=n)
        col, row = week_row(day, start)
        if col >= COLS:
            continue
        level = data.get(day, 0)
        if level == 0:
            continue
        x, y = LEFT+col*STEP, TOP+row*STEP
        # Cells behind the lion are eaten; the current column fades during the bite.
        remaining = col - clear_col
        if remaining < -0.25:
            continue
        color = PALETTE[level]
        if -0.25 <= remaining < 0.85:
            factor = max(0.08, min(1.0, (0.85-remaining)/1.1))
            color = tuple(int(c*factor + BG[i]*(1-factor)) for i,c in enumerate(color))
        d.rounded_rectangle((x,y,x+CELL,y+CELL), radius=3, fill=color)
    return im

def main():
    if not LION_PATH.exists():
        raise RuntimeError("assets/lion.png is missing from the repository.")
    start, end, data = fetch_calendar()
    lion = Image.open(LION_PATH).convert("RGBA")
    max_w, max_h = 255, 165
    scale = min(max_w/lion.width, max_h/lion.height)
    lion = lion.resize((int(lion.width*scale), int(lion.height*scale)), Image.Resampling.LANCZOS)

    frames = []
    frame_count = 72
    for i in range(frame_count):
        p = i/(frame_count-1)
        im = draw_calendar(start, end, data, p)
        x = int(-lion.width + p*(WIDTH + lion.width - LEFT))
        # Gentle vertical bob creates a subtle walking motion while the PNG remains realistic.
        y = 132 + (2 if (i//3)%2 else 0)
        im = im.convert("RGBA")
        im.alpha_composite(lion, (x,y))
        frames.append(im.convert("P", palette=Image.Palette.ADAPTIVE))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:],
                   duration=100, loop=0, optimize=True, disposal=2)
    print(f"GIF generated: {OUTPUT}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
