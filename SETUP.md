# GitHub Lion Contribution Animation

This package is intended for your special profile repository:
`SatishPolaka/SatishPolaka`.

## Add these files to the repository

Copy the files while preserving this structure:

```text
SatishPolaka/
├── .github/
│   └── workflows/
│       └── lion-contribution.yml
└── scripts/
    └── lion_contribution.py
```

1. Open `https://github.com/SatishPolaka/SatishPolaka`.
2. Add `.github/workflows/lion-contribution.yml` and
   `scripts/lion_contribution.py` to the `main` branch.
3. In GitHub, open **Actions** and select **Generate Lion Contribution Animation**.
4. Choose **Run workflow** once. The workflow will fetch the public
   contribution calendar, create `lion-contribution.gif`, and publish it
   to a branch named `output`.
5. Add the contents of `README-SNIPPET.md` to your profile README.
6. The workflow refreshes once per day automatically.

## Notes

- The workflow uses the public contribution calendar for `SatishPolaka`.
- GitHub's contribution intensity levels are recoloured red.
- Light/medium cells take one bite; dark/deep cells are eaten in two
  half-bites.
- The GIF loops continuously. It is a generated animation displayed in
  the README, not an animation inside GitHub's native contribution widget.
- GitHub may change its contribution-page HTML. If the workflow reports
  that it cannot parse the calendar, the parser in the Python script will
  need updating.
- If GitHub blocks the unauthenticated public calendar request, a workflow
  token or alternate contribution-data source will be needed.
