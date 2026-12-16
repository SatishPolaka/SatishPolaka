
import os, re, io, sys, math
from pathlib import Path
import requests
from PIL import Image, ImageDraw, ImageFilter
import cairosvg

# Premium red contribution-grid animation with a refined lion illustration.
USERNAME = os.getenv("GITHUB_USERNAME", "SatishPolaka")
OUTPUT = Path(os.getenv("OUTPUT_GIF", "dist/lion-contribution.gif"))
CELL, GAP, LEFT, TOP = 12, 4, 64, 105
FRAME_MS, MOVE_FRAMES, BITE_FRAMES = 105, 3, 5
BG = (12, 13, 18)
RED = {0:"#20232a", 1:"#ffb8bd", 2:"#f36b76", 3:"#c72e42", 4:"#761528"}

def get_grid():
    url = f"https://github.com/users/{USERNAME}/contributions"
    response = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=30)
    response.raise_for_status()
    cells = re.findall(
        r'<(?:td|rect)\b(?=[^>]*\bdata-date="([^"]+)")(?=[^>]*\bdata-level="([0-4])")[^>]*>',
        response.text
    )
    if not cells:
        raise RuntimeError("Could not parse GitHub's public contribution calendar.")
    values = [int(level) for _, level in cells]
    cols = math.ceil(len(values) / 7)
    grid = [[0] * cols for _ in range(7)]
    for i, value in enumerate(values):
        col, row = divmod(i, 7)
        grid[row][col] = value
    return grid

def lion_svg(chewing=False):
    mouth = (
        '<path d="M257 117 Q274 103 291 117 Q282 141 265 137Z" fill="#291713"/>'
        '<path d="M265 119 Q276 115 285 120" stroke="#f1d6b2" stroke-width="4" fill="none"/>'
        if chewing else
        '<path d="M260 121 Q276 129 289 120" stroke="#59351f" stroke-width="3" fill="none"/>'
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="430" height="260" viewBox="0 0 430 260">'
        '<defs>'
        '<linearGradient id="mane" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#f1c27a"/><stop offset=".38" stop-color="#a85b2d"/>'
        '<stop offset=".78" stop-color="#51271d"/><stop offset="1" stop-color="#21171a"/>'
        '</linearGradient>'
        '<linearGradient id="fur" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#f3ca88"/><stop offset="1" stop-color="#a96b39"/>'
        '</linearGradient></defs>'
        '<ellipse cx="208" cy="232" rx="155" ry="10" fill="#000" opacity=".45"/>'
        '<path d="M103 154 Q70 149 48 130 Q29 119 21 137 Q27 154 48 147 Q69 174 112 174" '
        'fill="none" stroke="#a96b39" stroke-width="8" stroke-linecap="round"/>'
        '<path d="M98 122 Q145 94 214 109 Q264 116 288 153 Q291 190 260 202 '
        'Q183 218 118 192 Q89 171 98 122Z" fill="url(#fur)" stroke="#59351f" stroke-width="3"/>'
        '<path d="M126 177 Q116 203 111 228 L143 231 L158 190Z" fill="#bd8048" stroke="#694326" stroke-width="3"/>'
        '<path d="M177 184 Q172 207 180 231 L210 232 L207 190Z" fill="#d19a54" stroke="#694326" stroke-width="3"/>'
        '<path d="M245 177 Q251 203 253 230 L283 230 L280 180Z" fill="#d19a54" stroke="#694326" stroke-width="3"/>'
        '<path d="M270 166 Q286 194 298 230 L329 230 L306 171Z" fill="#dca45e" stroke="#694326" stroke-width="3"/>'
        '<path d="M204 39 Q235 18 269 51 Q309 45 319 85 Q342 116 317 150 '
        'Q312 190 277 205 Q246 226 215 203 Q181 218 153 190 Q119 169 137 132 '
        'Q112 100 143 73 Q160 42 184 53Z" fill="url(#mane)" stroke="#3d2119" stroke-width="4"/>'
        '<g fill="none" stroke="#f1c27a" stroke-width="2" opacity=".3">'
        '<path d="M157 71 Q193 100 181 185"/><path d="M183 48 Q211 101 202 199"/>'
        '<path d="M214 40 Q235 100 220 207"/><path d="M245 48 Q258 111 254 196"/>'
        '<path d="M278 65 Q283 119 299 177"/><path d="M140 111 Q175 122 187 160"/>'
        '</g>'
        '<path d="M225 58 Q263 42 293 72 Q316 103 296 132 Q279 157 250 149 '
        'Q220 138 216 108Z" fill="url(#fur)" stroke="#5a351f" stroke-width="3"/>'
        '<path d="M226 76 Q243 66 257 78 M270 77 Q284 68 296 82" '
        'stroke="#704327" stroke-width="5" fill="none" stroke-linecap="round"/>'
        '<path d="M238 94 Q246 89 253 94 M276 94 Q284 89 291 95" '
        'stroke="#211915" stroke-width="5" fill="none" stroke-linecap="round"/>'
        '<path d="M258 111 Q274 103 287 114 Q279 127 264 125Z" fill="#3a211b"/>'
        + mouth +
        '<path d="M224 52 Q215 24 238 29 Q254 35 250 60Z M279 57 Q283 27 304 40 Q312 55 294 70Z" '
        'fill="#bc8048" stroke="#5d351f" stroke-width="3"/>'
        '<g stroke="#f5dfbd" stroke-width="1.5" opacity=".7">'
        '<path d="M250 128 L219 137 M251 132 L226 147 M291 128 L320 138 M290 133 L315 148"/>'
        '</g>'
        '</svg>'
    )

def lion_image(chewing):
    raw = cairosvg.svg2png(bytestring=lion_svg(chewing).encode())
    return Image.open(io.BytesIO(raw)).convert("RGBA").resize((245, 148), Image.Resampling.LANCZOS)

def render(grid, current=None, phase=0, eaten=0, total=0):
    rows, cols = len(grid), max(map(len, grid))
    width = LEFT*2 + cols*(CELL+GAP)
    height = TOP + rows*(CELL+GAP) + 54
    im = Image.new("RGB", (width, height), BG)
    # Soft red atmospheric glow.
    glow = Image.new("RGBA", im.size, (0,0,0,0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((LEFT-30, TOP-35, width-LEFT+30, TOP+150), fill=(125, 8, 30, 34))
    glow = glow.filter(ImageFilter.GaussianBlur(38))
    im = Image.alpha_composite(im.convert("RGBA"), glow)
    d = ImageDraw.Draw(im)
    d.text((LEFT, 25), "CONTRIBUTION ACTIVITY", fill="#eeeeF2")
    d.text((LEFT, 49), "A slow, cinematic clearing of the red field", fill="#898d99")

    for r in range(rows):
        for c in range(cols):
            level = grid[r][c] if c < len(grid[r]) else 0
            x, y = LEFT+c*(CELL+GAP), TOP+r*(CELL+GAP)
            d.rounded_rectangle((x, y, x+CELL, y+CELL), radius=2, fill=RED[level])

    lx, ly, chewing = LEFT-260, TOP-50, False
    if current is not None:
        r, c = current
        x, y = LEFT+c*(CELL+GAP), TOP+r*(CELL+GAP)
        lx, ly = x-245, y-67
        chewing = phase > 0
        level = grid[r][c]
        if level >= 3 and phase == 1:
            d.rectangle((x+CELL//2, y, x+CELL, y+CELL), fill=BG)
        elif level > 0 and phase >= 2:
            d.rectangle((x, y, x+CELL, y+CELL), fill=BG)

    im.alpha_composite(lion_image(chewing), (int(lx), int(ly)))
    d = ImageDraw.Draw(im)
    d.text((LEFT, height-31), f"CELLS CLEARED  {eaten:03d} / {total:03d}", fill="#eeeeF2")
    d.text((LEFT+205, height-31), "LIGHT / MEDIUM: ONE BITE    DARK: TWO BITES", fill="#898d99")
    return im.convert("RGB")

def main():
    grid = get_grid()
    grid = [row[:] for row in grid]
    total = sum(v > 0 for row in grid for v in row)
    frames = [render(grid, total=total)]
    path = []
    cols = max(map(len, grid))
    for c in range(cols):
        order = range(7) if c % 2 == 0 else range(6, -1, -1)
        for r in order:
            if c < len(grid[r]) and grid[r][c] > 0:
                path.append((r,c))

    eaten = 0
    for r,c in path:
        level = grid[r][c]
        bites = 1 if level <= 2 else 2
        for _ in range(MOVE_FRAMES):
            frames.append(render(grid, (r,c), 0, eaten, total))
        for bite in range(1, bites+1):
            for f in range(BITE_FRAMES):
                if bites == 2 and bite == 1:
                    phase = 1 if f >= BITE_FRAMES//2 else 0
                elif bites == 2 and bite == 2:
                    phase = 2 if f == BITE_FRAMES-1 else 1
                else:
                    phase = 1 if f >= BITE_FRAMES//2 else 0
                frames.append(render(grid, (r,c), phase, eaten, total))
        grid[r][c] = 0
        eaten += 1
        frames.append(render(grid, (r,c), 2, eaten, total))

    for _ in range(12):
        frames.append(render(grid, eaten=eaten, total=total))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:],
                   duration=FRAME_MS, loop=0, optimize=True, disposal=2)
    print(f"Created {OUTPUT} with {len(frames)} frames.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
