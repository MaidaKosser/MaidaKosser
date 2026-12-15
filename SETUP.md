# MaidaKosser profile

The adaptive README uses animated GIF cards in two palettes: dark plum/lilac/rose and light ivory/lavender/berry. GitHub chooses each image variant through `picture` media sources. Open `preview.html` to switch themes manually and try all links.

## Publish

Copy `README.md`, the optional fixed-theme `README-dark.md` and `README-light.md`, `profile.json`, `requirements.txt`, `scripts/`, `assets/`, `data/`, and `.github/workflows/profile.yml` into the `MaidaKosser/MaidaKosser` repository. Review competing README generators before enabling the daily workflow. No push has been made by this local update.

## Regenerate

```sh
python -m pip install -r requirements.txt
python scripts/activity.py
python scripts/render.py
python scripts/validate.py
```

The renderer needs Pillow only. Icon PNGs are included. Optional icon refresh uses `pip install resvg-py` then `python scripts/fetch_icons.py`. Sources and brand attribution are recorded in `data/icons.json` and `assets/icons/README.md`.

## Content

CGPA is **3.7 / 4.00**, corrected by Maida. The profile highlights MERN, React Native, SQA, technical documentation, WordPress and InVideo. Prisma and PostgreSQL have been removed.

All six project cards link to the exact repositories in `profile.json`. SolarIQ and 555 Management System use the URLs supplied by Maida. All eight credential cards link to their provider records. Six original certificate images and the Google AI Fundamentals badge appear as small previews. HEC has a link only until its original image is supplied; no imitation certificate is shown.

The saved portrait is 400 by 400 pixels. Its original bytes are preserved and it is shown without cropping. A higher-resolution original is required for a true HD replacement; no face or appearance edits have been made.

Public GitHub stats and UTC streaks refresh daily. The top-repository card ranks authored commits within the latest 100 public commit-search results and states that limit. The snake follows the real public contribution calendar. The quote remains awaiting Maida's choice. Credit reads **Designed by MaidaKosser**.
