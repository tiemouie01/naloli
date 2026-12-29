# Naloli

**Local, deterministic duplicate record and inspection photo checks for field programmes.**

Naloli reads local UTF-8 CSV exports and optional local photo directories, detects potential duplicate records and reused photographs, and writes structured review evidence to a fresh local output directory. It never connects to a database, makes zero network calls, and never modifies source data.

---

## Core Design Principles

- **Offline and read-only** — Runs entirely on local files with no external APIs, cloud uploads, or database writes.
- **Evidence, not verdicts** — Emits deterministic candidate pairs and explicit match reasons so reviewers or downstream workflows make programme decisions.
- **Privacy-conscious defaults** — Restricts output directory permissions (`0o700`) and omits raw names, phone numbers, and filesystem paths from `findings.jsonl`.
- **Deployment-independent** — Keeps programme-specific schemas, normalization rules, and review workflows outside the core CLI.

## Try It in 30 Seconds

Install [uv](https://docs.astral.sh/uv/) (Python 3.12+), clone the repository, and run the built-in synthetic demo:

```sh
git clone https://github.com/tiemouie01/naloli.git
cd naloli
uv sync --locked
uv run --locked naloli demo
```

The demo generates three fictional sites and two identical-pixel PNGs with different metadata inside a temporary directory, runs both detectors, prints `summary.json`, and deletes all temporary files on exit.

## Where to Go Next

| Topic | Description |
| --- | --- |
| [Installation](getting-started/installation.md) | Set up Naloli with `uv` or standard Python tooling. |
| [Quickstart](getting-started/quickstart.md) | Run a full local check on synthetic CSVs and inspect `findings.jsonl` and `summary.json`. |
| [Input Format](guides/input-format.md) | Required columns, conventions, and validation rules for `records.csv` and `photos.csv`. |
| [Output Format](guides/output-format.md) | Schema `version: 1` specification for `findings.jsonl` and `summary.json`. |
| [Detectors & Limits](guides/detectors.md) | How record matching and EXIF-aware pixel fingerprinting work today, and known baseline limits. |
| [Privacy & Security](guides/privacy-and-security.md) | Threat model, path-escape guards, file permissions, and handling sensitive IDs. |
| [CLI Reference](reference/cli.md) | Complete command, option, and error reference. |
| [Python API](reference/python-api.md) | Embed Naloli's candidate generators directly in Python scripts. |
