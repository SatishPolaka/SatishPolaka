#!/usr/bin/env python3
"""Generate a red GitHub contribution calendar GIF with a photorealistic lion overlay.

Required assets:
  assets/lion_frames/00.png, 01.png, ... (transparent RGBA PNGs)
All frames should show the same lion at slightly different walking/bite poses,
facing right, with transparent backgrounds and consistent canvas dimensions.
"""
from __future__ import annotations

import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont

USERNAME = os.getenv("GITHUB_USERNAME", "SatishPolaka")
OUTPUT = Path(os.getenv("OUTPUT_GIF", "dist/lion-contribution.gif"))
ASSET_DIR = Path("assets/lion_frames")

# Canvas and calendar layout
W, H = 1200, 330
LEFT, TOP = 72, 74
CELL, GAP = 13, 5
STEP = CELL + GAP
GRID_WEEKS = 53
GRID_H = 7
BG = (10, 12, 16)
TEXT = (205, 209, 216)
MUTED = (126, 132, 143)
RED = {
    0: (34, 22, 25),       # no contributions
    1: (104, 29, 35),      # light red
    2: (164, 31, 40),      # medium red
    3: (211, 35, 45),      # dark red
    4: (255, 48, 58),      # deep red
}

def load_font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()

def fetch_contributions(username: str):
    end = date.today()
    # Align to Sunday and include 53 full columns, matching GitHub's weekly grid.
    start = end - timedelta(days=370)
    start -= timedelta(days=(start.weekday() + 1) % 7)
    url = f"https://github.com/users/{username}/contributions"
    response = requests.get(
        url, params={"from": start.isoformat(), "to": end.isoformat()},
        headers={"User-Agent": "Mozilla/5.0 GitHubContributionAnimation/1.0"},
        timeout=30,
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    values = {}
    for node in soup.select("[data-date][data-level]"):
        try:
            d = date.fromisoformat(node.get("data-date"))
            level = int(node.get("data-level", "0"))
            values[d] = max(0, min(4, level))
        except (TypeError, ValueError):
            continue
    if not values:
        raise RuntimeError(
            "Could not read contribution cells from GitHub. "
            "GitHub may have changed its page markup or blocked this request."
        )
    return start, end, values

def load_lion_frames():
    paths = sorted(ASSET_DIR.glob("*.png"))
    if len(paths) < 2:
        raise RuntimeError(
            f"Add at least 2 transparent lion PNG frames to {ASSET_DIR}/ "
            "(for example 00.png, 01.png, ...)."
        )
    frames = [Image.open(p).convert("RGBA") for p in paths]
    size = frames[0].size
    if any(frame.size != size for frame in frames):
        raise RuntimeError("All lion PNG frames must have identical dimensions.")
    return frames

def calendar_position(d: date, start: date):
    days = (d - start).days
    return days // 7, (d.weekday() + 1) % 7  # Sunday=0

def draw_base(start, end, values, cleared_before_week=None):
    im = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(im)
    month_font = load_font(14)
    day_font = load_font(12)
    small_font = load_font(11)

    # Month labels
    seen = set()
    for offset in range((end - start).days + 1):
        d = start + timedelta(days=offset)
        week, _ = calendar_position(d, start)
        if d.day == 1 and d.month not in seen:
            seen.add(d.month)
            draw.text((LEFT + week * STEP, 34), d.strftime("%b"),
                      font=month_font, fill=TEXT)

    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        draw.text((18, TOP + row * STEP - 1), label, font=day_font, fill=MUTED)

    for offset in range((end - start).days + 1):
        d = start + timedelta(days=offset)
        week, row = calendar_position(d, start)
        if week >= GRID_WEEKS:
            continue
        level = values.get(d, 0)
        if cleared_before_week is not None and week < cleared_before_week:
            level = 0
        x, y = LEFT + week * STEP, TOP + row * STEP
        draw.rounded_rectangle((x, y, x + CELL, y + CELL), radius=3,
                               fill=RED[level])

    draw.text((LEFT, 206), f"{start.year} – {end.year}",
              font=small_font, fill=MUTED)
    return im

def fit_lion(frame: Image.Image, max_width=245, max_height=170):
    ratio = min(max_width / frame.width, max_height / frame.height, 1.0)
    size = (max(1, int(frame.width * ratio)), max(1, int(frame.height * ratio)))
    return frame.resize(size, Image.Resampling.LANCZOS)

def generate():
    start, end, values = fetch_contributions(USERNAME)
    lion_frames = [fit_lion(f) for f in load_lion_frames()]

    # Place the lion along the lower edge of the calendar. It travels across
    # the grid while cells behind it are progressively cleared.
    frames = []
    total_frames = 72
    duration = 110
    grid_right = LEFT + (GRID_WEEKS - 1) * STEP
    lion_y = 142

    for i in range(total_frames):
        progress = i / (total_frames - 1)
        cleared_week = int(progress * GRID_WEEKS)
        base = draw_base(start, end, values, cleared_before_week=cleared_week)
        lion_index = int(i * len(lion_frames) / total_frames) % len(lion_frames)
        lion = lion_frames[lion_index]
        x = int(-lion.width + progress * (grid_right + lion.width - LEFT))
        # Slight vertical bob gives the walk a little life.
        y = lion_y + (2 if (i // 3) % 2 else 0)
        base_rgba = base.convert("RGBA")
        base_rgba.alpha_composite(lion, (x, y))
        frames.append(base_rgba.convert("P", palette=Image.Palette.ADAPTIVE))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        OUTPUT, save_all=True, append_images=frames[1:],
        duration=duration, loop=0, optimize=True, disposal=2,
    )
    print(f"Created {OUTPUT}")

if __name__ == "__main__":
    try:
        generate()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
