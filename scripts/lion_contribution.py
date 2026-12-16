#!/usr/bin/env python3
"""
Generate a looping lion-eats-contribution-grid GIF for a GitHub profile README.

The script reads the public GitHub contribution calendar for GITHUB_USERNAME,
maps GitHub's green contribution levels to red shades, and animates a lion
moving across the grid. Level 1-2 squares take one bite; level 3-4 squares
are eaten in two half-bites.

Environment:
  GITHUB_USERNAME  GitHub username (required)
  OUTPUT_GIF       Output path (default: dist/lion-contribution.gif)
"""

import os
import re
import sys
from pathlib import Path

import requests
from PIL import Image, ImageDraw

USERNAME = os.environ.get("GITHUB_USERNAME", "SatishPolaka")
OUTPUT = Path(os.environ.get("OUTPUT_GIF", "dist/lion-contribution.gif"))

CELL = 13
GAP = 4
LEFT = 72
TOP = 104
HEADER = 76
FOOTER = 58
BG = "#111318"
TEXT = "#f4f4f5"
MUTED = "#a1a1aa"

# GitHub levels 0..4 -> custom red shades.
RED = {
    0: "#24272d",
    1: "#ffc2c2",
    2: "#ff7777",
    3: "#d92d3a",
    4: "#8f1023",
}

FRAME_MS = 115
BITE_FRAMES = 4
MOVE_FRAMES = 2


def fetch_contributions(username: str):
    """Fetch GitHub's public contribution calendar and parse date/level cells."""
    url = f"https://github.com/users/{username}/contributions"
    response = requests.get(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; ContributionAnimation/1.0)",
            "Accept": "text/html",
        },
        timeout=30,
    )
    response.raise_for_status()
    html = response.text

    # GitHub currently places data-date and data-level on calendar day cells.
    cells = re.findall(
        r'<td\b(?=[^>]*\bdata-date="([^"]+)")(?=[^>]*\bdata-level="([0-4])")[^>]*>',
        html,
    )
    if not cells:
        # Some rendered variants use rect elements instead of td elements.
        cells = re.findall(
            r'<rect\b(?=[^>]*\bdata-date="([^"]+)")(?=[^>]*\bdata-level="([0-4])")[^>]*>',
            html,
        )
    if not cells:
        raise RuntimeError(
            "Could not read contribution levels from GitHub's public calendar. "
            "GitHub may have changed its page markup or rate-limited the request."
        )

    # Calendar cells are returned in chronological order, column-major:
    # 7 weekdays per week. Pad to a complete 7-day column if necessary.
    levels = [int(level) for _, level in cells]
    dates = [date for date, _ in cells]
    rows = 7
    cols = (len(levels) + rows - 1) // rows
    grid = [[0 for _ in range(cols)] for _ in range(rows)]
    date_grid = [[None for _ in range(cols)] for _ in range(rows)]

    for index, (date, level) in enumerate(zip(dates, levels)):
        col, row = divmod(index, rows)
        grid[row][col] = level
        date_grid[row][col] = date

    return grid, date_grid


def draw_lion(draw, x, y, scale=1.0, chewing=False):
    """Draw a simple side-facing cartoon lion at (x,y)."""
    def box(x1, y1, x2, y2):
        return (
            int(x + x1 * scale),
            int(y + y1 * scale),
            int(x + x2 * scale),
            int(y + y2 * scale),
        )

    # Tail, body and legs
    draw.line(
        [(int(x - 34 * scale), int(y + 7 * scale)),
         (int(x - 47 * scale), int(y - 4 * scale)),
         (int(x - 53 * scale), int(y + 4 * scale))],
        fill="#c8873d", width=max(2, int(3 * scale))
    )
    draw.ellipse(box(-34, -13, 23, 18), fill="#d99a4e", outline="#75421f", width=2)
    for lx in (-21, 8):
        draw.rounded_rectangle(box(lx - 4, 9, lx + 4, 34), radius=max(2, int(3*scale)),
                               fill="#c8873d", outline="#75421f")
        draw.ellipse(box(lx - 7, 29, lx + 7, 36), fill="#8b572c")

    # Mane and face
    draw.ellipse(box(3, -32, 51, 22), fill="#8b431f", outline="#4d291c", width=2)
    draw.ellipse(box(11, -26, 45, 15), fill="#b9652c")
    draw.ellipse(box(23, -23, 51, 10), fill="#e8b66f", outline="#8b572c", width=1)
    draw.ellipse(box(22, -29, 32, -18), fill="#e8b66f")
    draw.ellipse(box(42, -29, 52, -18), fill="#e8b66f")
    draw.ellipse(box(31, -13, 35, -9), fill="#211915")
    draw.ellipse(box(43, -13, 47, -9), fill="#211915")
    draw.ellipse(box(35, -4, 45, 4), fill="#3b211a")

    if chewing:
        draw.ellipse(box(34, 3, 47, 16), fill="#30151a")
        draw.ellipse(box(37, 4, 44, 9), fill="#f2d5b5")
    else:
        draw.line(
            [(int(x + 37*scale), int(y + 5*scale)),
             (int(x + 46*scale), int(y + 6*scale))],
            fill="#3b211a", width=max(1, int(2*scale))
        )


def canvas_size(grid):
    rows = len(grid)
    cols = max(len(row) for row in grid)
    width = LEFT * 2 + cols * (CELL + GAP) - GAP
    height = TOP + rows * (CELL + GAP) - GAP + FOOTER
    return max(width, 900), max(height, 260)


def render(grid, current=None, phase=0, eaten=0, total=0):
    width, height = canvas_size(grid)
    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)

    draw.text((LEFT, 27), "SATISH POLAKA  |  LION CONTRIBUTION RUN", fill=TEXT)
    draw.text((LEFT, 51), "The lion is clearing the red contribution field", fill=MUTED)

    rows = len(grid)
    cols = max(len(row) for row in grid)
    for r in range(rows):
        for c in range(cols):
            level = grid[r][c] if c < len(grid[r]) else 0
            px = LEFT + c * (CELL + GAP)
            py = TOP + r * (CELL + GAP)
            draw.rounded_rectangle(
                (px, py, px + CELL, py + CELL),
                radius=3,
                fill=RED[level],
            )

    lion_x = LEFT - 54
    lion_y = TOP + (rows * (CELL + GAP)) // 2
    if current is not None:
        r, c = current
        px = LEFT + c * (CELL + GAP)
        py = TOP + r * (CELL + GAP)
        lion_x = px + CELL // 2 - 2
        lion_y = py + CELL // 2 + 2
        level = grid[r][c]

        # Dark levels (3/4) lose one half on the first bite,
        # then the remaining half on the second bite.
        if level >= 3 and phase == 1:
            draw.rectangle((px + CELL // 2, py, px + CELL, py + CELL), fill=BG)
        elif level > 0 and phase >= 2:
            draw.rectangle((px, py, px + CELL, py + CELL), fill=BG)

    draw_lion(draw, lion_x, lion_y, scale=0.82, chewing=phase > 0)
    draw.text((LEFT, height - 42), f"Squares eaten: {eaten} / {total}", fill=TEXT)
    draw.text((LEFT + 210, height - 42),
              "Light/medium: one bite   |   Dark/deep: two half-bites", fill=MUTED)
    return image


def main():
    grid, _ = fetch_contributions(USERNAME)
    # Work on a mutable copy; GitHub calendar is ordered column-major.
    grid = [row[:] for row in grid]
    total = sum(1 for row in grid for value in row if value > 0)
    frames = [render(grid, total=total)]
    path = []

    # Traverse each week from top to bottom, alternating direction by week.
    cols = max(len(row) for row in grid)
    for c in range(cols):
        row_order = range(len(grid)) if c % 2 == 0 else range(len(grid)-1, -1, -1)
        for r in row_order:
            if c < len(grid[r]) and grid[r][c] > 0:
                path.append((r, c))

    eaten = 0
    for r, c in path:
        level = grid[r][c]
        bites = 1 if level <= 2 else 2

        # Small movement/approach beat before chewing each contribution cell.
        for step in range(MOVE_FRAMES):
            frames.append(render(grid, (r, c), 0, eaten, total))

        for bite in range(1, bites + 1):
            for frame_index in range(BITE_FRAMES):
                # Keep the first half visibly missing during the second bite.
                # The final frame of bite two removes the remaining half.
                if bites == 2 and bite == 1:
                    phase = 1 if frame_index >= BITE_FRAMES // 2 else 0
                elif bites == 2 and bite == 2:
                    phase = 2 if frame_index == BITE_FRAMES - 1 else 1
                else:
                    phase = 1 if frame_index >= BITE_FRAMES // 2 else 0
                frames.append(render(grid, (r, c), phase, eaten, total))

        grid[r][c] = 0
        eaten += 1
        frames.append(render(grid, (r, c), 2, eaten, total))

    for _ in range(10):
        frames.append(render(grid, total=total, eaten=eaten))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        OUTPUT,
        save_all=True,
        append_images=frames[1:],
        duration=FRAME_MS,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"Created {OUTPUT} with {len(frames)} frames; {total} active squares.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
