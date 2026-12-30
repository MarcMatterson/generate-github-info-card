# generate-github-info-card

[![CI](https://github.com/MarcMatterson/generate-github-info-card/actions/workflows/validate.yml/badge.svg)](https://github.com/MarcMatterson/generate-github-info-card/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)

Makes an ASCII art info card from a photo, for use on a GitHub profile.
It outputs dark and light SVGs, with QR codes for social links because you
can't click links inside an image.

![Dark info card](output/20261230_dark_profile_card.svg)

[Light version](output/20261230_light_profile_card.svg)

## Setup

You'll need [uv](https://docs.astral.sh/uv/).

```
git clone https://github.com/MarcMatterson/generate-github-info-card.git
cd generate-github-info-card
uv sync
```

## Usage

Save a photo as `images/profile.png` (it's gitignored), then run:

```
uv run python main.py
```

The cards are saved in `output/`.

To change the text, edit `dark.svg` and `light.svg` in `ascii_art/templates/`,
then fix the alignment and run `main.py` again:

```
uv run python -m ascii_art.align ascii_art/templates/*.svg
```

The QR code links are in `ascii.toml`. Four fit across the card.

### Editing the portrait

The ASCII art is also saved in `ascii_art/text/`. You can edit it by hand and
rebuild the card with:

```
uv run python main.py --source text
```

Running from the photo again will overwrite your edits.

### Other options

```
--image path.png       use a different photo
--width 45             portrait width in characters
--mode dark            only make one version (dark, light, or both)
--remove-background    cut out the subject first, works best on plain backgrounds
--target standalone    just the ASCII art, no text
```

You can also set defaults in `ascii.toml`.

## Adding it to your profile

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="link to dark card">
  <img alt="Info card" src="link to light card">
</picture>
```

Use the raw GitHub URLs for the two cards. It's worth adding normal links
underneath too, for anyone on their phone.

## License

[MIT](LICENSE)
