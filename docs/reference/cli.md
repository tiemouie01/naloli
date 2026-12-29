# CLI Reference

Naloli installs a single console entry point: `naloli`.

## Global Options

```sh
naloli [--help] [--version] <command>
```

| Flag | Description |
| --- | --- |
| `-h`, `--help` | Show help message and exit. |
| `--version` | Print installed `naloli` version (e.g. `naloli 0.1.0`) and exit. |

---

## `naloli demo`

Runs a self-contained synthetic check inside a temporary directory and prints the resulting `summary.json` to stdout. All temporary files are removed automatically when the command exits.

```sh
naloli demo
```

The synthetic fixture contains:

- Three fictional `site` records in group `1` (two with a single-character transposition typo in their name, one distinct).
- Two PNG attachments for different subjects that share identical pixels but carry different PNG metadata chunks.

Expected summary totals:

- `records`: `{"site": 3}`
- `findings`: `{"identical_pixels": 1, "site": 1}`
- `unique_pairs`: `{"identical_pixels": 1, "site": 1}`
- `photo_coverage`: `{"asset": {"processed": 2}}`

---

## `naloli run`

Reads `records.csv` and `photos.csv` from `SOURCE`, optionally verifies referenced images under `--images`, writes `findings.jsonl` and `summary.json` into a fresh `OUTPUT` directory, and prints `summary.json` to stdout.

```sh
naloli run <SOURCE> <OUTPUT> [--images <IMAGES>]
```

### Arguments

| Argument | Required | Description |
| --- | --- | --- |
| `SOURCE` | Yes | Directory containing UTF-8 `records.csv` and `photos.csv`. |
| `OUTPUT` | Yes | Path to a new directory to create (`mode 0o700`). Fails if it already exists. |
| `--images IMAGES` | No | Root directory for relative image paths in `photos.csv`. When omitted, non-empty photo references are recorded as `unchecked`. |

### Exit Codes and Error Messages

On success, `naloli` exits with status `0`. On validation or filesystem errors, `naloli` exits with a non-zero status (`2` via `argparse.ArgumentParser.error`) and prints a concise diagnostic to stderr:

| Error message | Cause |
| --- | --- |
| `Choose a fresh output directory` | `OUTPUT` already exists. |
| `Image root is unavailable` | `--images` path does not exist or is not a directory. |
| `Missing columns in records.csv` / `photos.csv` | One or more required headers are missing. |
| `Invalid records.csv row <N>` / `photos.csv row <N>` | Row has missing/extra columns or an empty required field. |
| `Duplicate record ID` | Two rows in `records.csv` share the same `id`. |
| `Repeated attachment or unknown subject` | Duplicate `(event_id, role)` in `photos.csv`, or `subject_id` not present in `records.csv`. |
| `Image reference outside the selected directory` | A photo `path` escapes `--images` (via `..`, absolute path, or symlink). |
| `Could not read or write local files. Check permissions and CSV encoding` | I/O error, CSV parse error, or invalid UTF-8 encoding. |
