# Quickstart

This guide walks through creating a small synthetic dataset outside the repository, running Naloli, and reading the generated outputs.

!!! warning "Keep real data outside the repository"
    Always store real exports, photographs, and Naloli run outputs in a private directory outside the `naloli` checkout.

## 1. Prepare a Synthetic Input Directory

Create an input directory with `records.csv`, `photos.csv`, and an `images/` folder:

```sh
mkdir -p /tmp/naloli-quickstart/input /tmp/naloli-quickstart/images
```

Write `/tmp/naloli-quickstart/input/records.csv`:

```csv
id,kind,name,group_id,area_id,phone
S-001,site,North Borehole,G-1,A-1,+000111222
S-002,site,North Borehoel,G-1,A-2,
S-003,site,South Clinic,G-1,A-1,
S-004,site,East School,G-2,A-3,+000111222
```

Write `/tmp/naloli-quickstart/input/photos.csv`:

```csv
event_id,subject_id,role,path
E-10,S-001,asset,photo-a.png
E-11,S-003,asset,photo-b.png
```

Generate two tiny identical-pixel PNGs with different metadata:

```sh
uv run --locked python -c '
from pathlib import Path
from PIL import Image, PngImagePlugin

root = Path("/tmp/naloli-quickstart/images")
img = Image.new("RGB", (8, 8), "teal")
img.putpixel((2, 3), (240, 180, 60))
for name in ("photo-a.png", "photo-b.png"):
    meta = PngImagePlugin.PngInfo()
    meta.add_text("source", name)
    img.save(root / name, pnginfo=meta)
'
```

## 2. Run Naloli

Point `naloli run` at the input directory, a **new** output directory, and the image root:

```sh
uv run --locked naloli run \
  /tmp/naloli-quickstart/input \
  /tmp/naloli-quickstart/run-01 \
  --images /tmp/naloli-quickstart/images
```

Naloli prints `summary.json` to stdout and writes both `findings.jsonl` and `summary.json` into `/tmp/naloli-quickstart/run-01`.

## 3. Inspect the Outputs

### `summary.json`

```json
{
  "findings": {
    "identical_pixels": 1,
    "site": 2
  },
  "image_set_sha256": "...",
  "photo_coverage": {
    "asset": {
      "processed": 2
    }
  },
  "records": {
    "site": 4
  },
  "unique_pairs": {
    "identical_pixels": 1,
    "site": 2
  },
  "version": 1
}
```

### `findings.jsonl`

Each line is a self-contained JSON object:

```json
{"evidence": {"name_similarity": 92.9, "same_area_id": false, "same_group_id": true}, "kind": "site", "subjects": ["S-001", "S-002"], "type": "record", "version": 1}
{"evidence": {"same_area_id": false, "same_group_id": false, "same_phone": true}, "kind": "site", "subjects": ["S-001", "S-004"], "type": "record", "version": 1}
{"attachments": [{"event_id": "E-10", "role": "asset"}, {"event_id": "E-11", "role": "asset"}], "subjects": ["S-001", "S-003"], "type": "identical_pixels", "version": 1}
```

Notice that raw names, phone numbers, and local file paths do not appear anywhere in `findings.jsonl`.

## 4. Running Without Images

If you only want to run record checks, omit `--images`:

```sh
uv run --locked naloli run \
  /tmp/naloli-quickstart/input \
  /tmp/naloli-quickstart/run-02
```

Referenced rows in `photos.csv` are counted under `photo_coverage.<role>.unchecked` and `image_set_sha256` is `null`.

## 5. Clean Up

```sh
rm -rf /tmp/naloli-quickstart
```
