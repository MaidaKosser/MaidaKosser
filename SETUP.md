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

The original unedited 400×400 WebP photo supplied by Maida is saved at assets/photo-original/image.webp. Both themed hero SVGs embed its exact bytes, without filters, cropping or GIF color conversion. The earlier watermarked copy is not displayed.

Public GitHub stats and UTC streaks refresh daily. The top-repository card ranks authored commits within the latest 100 public commit-search results and states that limit. The snake follows the real public contribution calendar. The quote remains awaiting Maida's choice. Credit reads **Designed by MaidaKosser**.

## Moonlit Bloom update

The compact layout uses original flower/orbit motifs, six project-specific illustrations, credential tickets with real small previews, an 18-icon featured toolkit, flame/trophy streak icons, a contribution constellation graph from the last 84 calendar days, and one row of four linked social icons. Full skill and repository lists are expandable. Credit only: Designed by MaidaKosser. No additional license was added.

The HTML preview has working Light/Dark toggle buttons. The README adapts image colors to GitHub theme and includes manual links to the fixed-theme variants. GitHub does not run arbitrary JavaScript toggle controls within a README.

Streamlit and Vercel are both included in the featured icon shelf. All three internship tiles open LinkedIn company pages (U Devs uses the exact supplied URL). Project cards keep concise descriptions; expandable project notes retain the fuller descriptions. The POS preview uses an original repository class diagram; other cards use original illustrations when no suitable repository screenshot is available.

The preview uses one shared sticky header with section anchors and Light/Dark buttons. Switching theme updates images in place and never navigates to a repository. Social links use large labelled buttons (four across on wide screens and two across on smaller screens). The README follows the GitHub theme automatically; file-navigation theme links have been removed.
