# Naloli

[![CI](https://github.com/tiemouie01/naloli/actions/workflows/ci.yml/badge.svg)](https://github.com/tiemouie01/naloli/actions/workflows/ci.yml)
[![Docs](https://github.com/tiemouie01/naloli/actions/workflows/docs.yml/badge.svg)](https://tiemouie01.github.io/naloli/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](pyproject.toml)

**Naloli** runs local, deterministic duplicate checks on field records and inspection photos. It produces candidate pairs with structured evidence for human or downstream review—without database connections, network calls, or mutating source records.

- **Documentation:** [https://tiemouie01.github.io/naloli/](https://tiemouie01.github.io/naloli/)
- **Source code:** [https://github.com/tiemouie01/naloli](https://github.com/tiemouie01/naloli)

## Why Naloli?

Field programmes often collect household, beneficiary, or site records alongside inspection photographs across offline devices and periodic syncs. Duplicate entries and reused photos undermine reporting quality, yet sensitive operational data should not be uploaded to third-party services or silently auto-merged.

Naloli is designed around four principles:

1. **Local and read-only** — Operates purely on local UTF-8 CSV exports and local image directories.
2. **Evidence, not verdicts** — Emits versioned candidate pairs with transparent match reasons; never decides which record survives.
3. **Privacy-conscious outputs** — Creates fresh `0o700` output directories and omits raw names, phone numbers, and file paths from `findings.jsonl`.
4. **Deployment-independent** — Zero external services or programme-specific business rules baked into the core engine.

## Quickstart

Install [uv](https://docs.astral.sh/uv/) (Python 3.12+), then clone and try the built-in synthetic demo:

```sh
git clone https://github.com/tiemouie01/naloli.git
cd naloli
uv sync --locked
uv run --locked naloli demo
```

The demo generates three fictional sites and two PNG images with identical pixels but distinct metadata inside a temporary directory, runs both detectors, prints `summary.json`, and cleans up on exit. Expect one similar-name candidate pair and one identical-pixel candidate pair.

## Running on Local Exports

Store inputs and outputs in a private directory **outside** this repository. Provide two UTF-8 CSV files with headers (extra columns are ignored; empty optional values are allowed):

| File | Required headers | Notes |
| --- | --- | --- |
| `records.csv` | `id,kind,name,group_id,area_id,phone` | Unique non-empty `id` and `kind`. `group_id` scopes fuzzy name checks. Normalize phone numbers upstream. |
| `photos.csv` | `event_id,subject_id,role,path` | `subject_id` references `records.csv`. `(event_id, role)` uniquely identifies an attachment. `path` is relative to `--images` (empty means missing). Header-only is valid. |

Run Naloli against a fresh output directory:

```sh
uv run --locked naloli run /private/input /private/new-run --images /private/photos
```

Omit `--images` to run record checks only while recording referenced photos as `unchecked`. A run is complete when the command exits with status `0` and writes `findings.jsonl` and `summary.json`.

> **Privacy note:** Record and event IDs remain sensitive. Keep all real inputs and outputs outside version control and in private storage.

## Baseline Detection Scope

- **Record checks**: Within each `kind`, compares exact NFKC-normalized names and non-empty phones across all groups, and computes sorted-token RapidFuzz similarity (`>= 88`) within each non-empty `group_id`.
- **Photo checks**: Decodes orientation-corrected RGB pixels (via EXIF transpose) and hashes dimensions + pixel bytes to detect identical images across different subjects and attachment roles.
- **Out of scope for the v0.1 baseline**: Perceptual similarity across different camera shots or lossy recompression, probabilistic scoring, and automated merge/rejection decisions.

See the [full documentation](https://tiemouie01.github.io/naloli/) for schemas, detector mechanics, privacy & security guarantees, and Python API usage.

## Development

```sh
uv sync --locked --all-groups
uv run --locked pytest -q
uv run --locked ruff check
uv run --locked mkdocs serve
```

## Contributing & Security

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request (strictly synthetic test fixtures only).
- Follow our [Code of Conduct](CODE_OF_CONDUCT.md).
- Report security issues privately via [SECURITY.md](SECURITY.md).

## License

Naloli is licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution details.
