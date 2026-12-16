# Lion GitHub Contribution Animation

This project generates a red contribution-grid GIF and overlays a photorealistic
lion walking from left to right.

## 1. Add the lion animation frames

Put transparent RGBA PNG frames in `assets/lion_frames/`:

```text
assets/lion_frames/
  00.png
  01.png
  02.png
  03.png
  ...
```

Requirements:
- Transparent background (PNG with alpha).
- Same canvas dimensions for every frame.
- Lion faces right and stays in roughly the same position in each frame.
- Use multiple walking/bite poses for smooth movement.
- Do not use a complete contribution-grid screenshot as a lion frame.

The script deliberately does not draw a cartoon lion. It uses your supplied
photorealistic lion frames.

## 2. Add the workflow

Copy `.github/workflows/lion-contribution.yml` into the same path in your
`SatishPolaka/SatishPolaka` profile repository.

## 3. Add the Python script

Keep `scripts/generate_lion.py` in the repository.

## 4. Run it

Open the repository's **Actions** tab, select **Generate Lion Contribution
Animation**, and choose **Run workflow**.

The workflow creates `lion-contribution.gif` on the `output` branch.

## 5. Embed it in your profile README

Add this near the lower part of `README.md`:

```html
<p align="center">
  <img
    src="https://raw.githubusercontent.com/SatishPolaka/SatishPolaka/output/lion-contribution.gif"
    alt="Lion moving across a red GitHub contribution grid"
    width="100%"
  />
</p>
```

## Notes

- The contribution cells are fetched from your public GitHub contribution page.
- The animation is a decorative GIF; it does not change GitHub's native graph.
- If GitHub changes its contribution-page HTML, the scraper may need updating.
- This package includes the animation code and workflow, but not the photorealistic
  lion PNG frames. Those are required before the workflow can produce the final GIF.
