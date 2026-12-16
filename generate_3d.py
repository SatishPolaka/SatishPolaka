
import os
import math

OUTPUT = "profile-3d-contrib/u-shape.svg"

# U-shaped 3D tile layout
COLS = 19
ROWS = 12

TILE_W = 22
TILE_H = 13
GAP_X = 15
GAP_Y = 8

SVG_W = 1000
SVG_H = 650

def contribution_level(row, col):
    # Deterministic decorative heights
    value = abs(math.sin(row * 12.37 + col * 7.91))
    return 5 + int(value * 25)

def tile_color(height):
    if height < 10:
        return "#0e4429"
    elif height < 16:
        return "#006d32"
    elif height < 23:
        return "#26a641"
    return "#39d353"

def polygon(points, color):
    coords = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{coords}" fill="{color}" />'

def create_svg():
    elements = []

    elements.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{SVG_W}" height="{SVG_H}" '
        f'viewBox="0 0 {SVG_W} {SVG_H}">'
    )

    elements.append("""
    <defs>
      <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#07111f"/>
        <stop offset="100%" stop-color="#101d2d"/>
      </linearGradient>
      <filter id="glow">
        <feGaussianBlur stdDeviation="3" result="blur"/>
        <feMerge>
          <feMergeNode in="blur"/>
          <feMergeNode in="SourceGraphic"/>
        </feMerge>
      </filter>
    </defs>
    """)

    elements.append(
        f'<rect width="{SVG_W}" height="{SVG_H}" fill="url(#bg)"/>'
    )

    elements.append("""
    <text x="500" y="55" text-anchor="middle"
      font-family="Arial" font-size="27" font-weight="bold"
      fill="#e6edf3">3D CONTRIBUTION LANDSCAPE</text>
    <text x="500" y="82" text-anchor="middle"
      font-family="Arial" font-size="13"
      fill="#8b949e">A different perspective on my GitHub profile</text>
    """)

    # Draw from back to front for correct 3D overlap
    tiles = []

    for row in range(ROWS):
        for col in range(COLS):

            # U shape: two vertical sides and one bottom
            if col == 0 or col == COLS - 1 or row == ROWS - 1:
                tiles.append((row, col))

    tiles.sort(key=lambda item: item[0] + item[1])

    for row, col in tiles:
        height = contribution_level(row, col)

        center_x = 500 + (col - row) * GAP_X
        base_y = 145 + (col + row) * GAP_Y

        half_w = TILE_W / 2
        half_h = TILE_H / 2

        top = (center_x, base_y - height)
        right = (center_x + half_w, base_y + half_h - height)
        bottom = (center_x, base_y + TILE_H - height)
        left = (center_x - half_w, base_y + half_h - height)

        # Bottom vertices
        right_base = (right[0], right[1] + height)
        bottom_base = (bottom[0], bottom[1] + height)
        left_base = (left[0], left[1] + height)

        # 3D side faces
        elements.append(
            polygon([right, bottom, bottom_base, right_base], "#14532d")
        )
        elements.append(
            polygon([left, bottom, bottom_base, left_base], "#166534")
        )

        # Top face
        color = tile_color(height)
        elements.append(
            polygon([top, right, bottom, left], color)
        )

    elements.append("""
    <text x="500" y="590" text-anchor="middle"
      font-family="Arial" font-size="13"
      fill="#8b949e">AWS • DEVOPS • CLOUD • AUTOMATION</text>
    <text x="500" y="615" text-anchor="middle"
      font-family="Arial" font-size="11"
      fill="#6e7681">Satish Polaka | GitHub</text>
    </svg>
    """)

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

    with open(OUTPUT, "w", encoding="utf-8") as file:
        file.write("\n".join(elements))

    print(f"Generated: {OUTPUT}")

if __name__ == "__main__":
    create_svg()
