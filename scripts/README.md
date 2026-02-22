# Image Generation Script

This project uses `scripts/illustrate.py` to generate story illustrations from `art-direction.md`.

Default image model: `gemini-3-pro-image-preview`

> **Note:** Manually running the `illustrate` tool is not necessary, but can be useful if you want to re-create references or specific images.

## Prerequisites

1. Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey).
2. Copy `.env.example` to `.env` and add your key:

```bash
cp .env.example .env
# Edit .env and paste your Gemini API key
```

## Quick Start

Validate prompt parsing, lint CHARACTER_LOCKS, and check for missing reference images — all without API calls:

```bash
python3 scripts/illustrate.py --dry-run
```

Generate all scenes and references into `images/`:

```bash
python3 scripts/illustrate.py --overwrite
```

## Other Workflow Commands

Generate only new scene files for the current night:

```bash
python3 scripts/illustrate.py --only scene05.png --only scene06.png
```

Regenerate existing scene files while keeping approved references:

```bash
python3 scripts/illustrate.py --overwrite-scenes --only scene05.png
```

Regenerate all references (for redesigned characters):

```bash
python3 scripts/illustrate.py --overwrite-references
```

Regenerate a single character reference:

```bash
python3 scripts/illustrate.py --overwrite-references --only hero.png
```

Note: Missing reference images are automatically generated even without `--overwrite-references`. Existing approved references are only regenerated when `--overwrite-references` is explicitly set.

## QA Controls

QA now compares generated scenes against both the Character Sheet text **and** character reference images for stronger consistency checking.

Use stricter QA:

```bash
python3 scripts/illustrate.py --only scene05.png --min-qa-score 90 --max-retries 4
```

Skip QA (faster, not recommended for final art):

```bash
python3 scripts/illustrate.py --only scene05.png --skip-qa
```

## Model Overrides

To permanently change the default models, set them in `.env`:

```bash
GEMINI_IMAGE_MODEL=gemini-2.5-flash-image
GEMINI_QA_MODEL=gemini-2.5-flash
```

Or override per-run with CLI flags:

```bash
python3 scripts/illustrate.py --model gemini-2.5-flash-image --only scene05.png
python3 scripts/illustrate.py --qa-model gemini-2.5-flash --only scene05.png
```

## Compare Output Folders

Generate into a compare folder instead of production `images/`:

```bash
python3 scripts/illustrate.py \
  --output-dir images-compare \
  --refs-dir images-compare/references \
  --manifest-out images-compare/.manifest.json \
  --qa-out images-compare/.qa.json \
  --overwrite
```

## Outputs

- Scene images: `images/*.png` (or your `--output-dir`)
- Reference images: `images/references/*.png` (or your `--refs-dir`)
- Run manifest JSON: `images/.manifest.json`
- QA report JSON: `images/.qa.json`
