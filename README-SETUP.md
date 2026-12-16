# Lion Contribution Animation

This package already includes `assets/lion.png`; you do not need to upload separate
numbered lion frames.

## Copy these files into your profile repository

```text
SatishPolaka/
├── assets/
│   └── lion.png
├── scripts/
│   └── generate_lion.py
└── .github/
    └── workflows/
        └── lion-contribution.yml
```

## Run

1. Commit and push the files to the `main` branch of `SatishPolaka/SatishPolaka`.
2. Open **Actions** in the repository.
3. Select **Generate Lion Contribution Animation**.
4. Click **Run workflow**.
5. When it succeeds, the GIF is published to the `output` branch.

## Add to profile README

Place this near the lower part of your `README.md`:

```html
<p align="center">
  <img
    src="https://raw.githubusercontent.com/SatishPolaka/SatishPolaka/output/lion-contribution.gif"
    alt="Lion moving across a red GitHub contribution calendar"
    width="100%"
  />
</p>
```

## Notes

- The workflow uses the public contribution calendar for `SatishPolaka`.
- The lion is one supplied photorealistic PNG. The script animates its movement
  across the grid and clears contribution cells as it passes.
- The lion image itself does not have a full set of independent leg/jaw poses,
  so this is a smooth travelling overlay, not a frame-by-frame natural gait.
- The GIF is decorative and does not change GitHub's native contribution calendar.
