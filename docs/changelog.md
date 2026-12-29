# Changelog

All notable changes to Naloli are documented here and in [CHANGELOG.md](https://github.com/tiemouie01/naloli/blob/main/CHANGELOG.md).

This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) and follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Unreleased

### Added

- Structured MkDocs Material documentation site under `docs/` and GitHub Pages deployment workflow.
- Open-source governance and community files (`CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `NOTICE`, issue/PR templates, and GitHub Actions CI).
- `--version` CLI flag, expanded CLI `--help` descriptions, and public package exports in `naloli`.

## 0.1.0 — 2026-12-26

### Added

- Initial local-only CLI (`naloli demo` and `naloli run`) for duplicate record and inspection photo checks.
- Deterministic record candidate generation using NFKC case-folded exact names, exact non-empty phones across groups, and RapidFuzz sorted-token similarity (`>= 88`) within groups.
- Deterministic identical-pixel photo fingerprinting using EXIF-transposed RGB SHA-256 digests with path-escape protection and per-role coverage accounting.
- Versioned `findings.jsonl` and `summary.json` output formats (`version: 1`) written to fresh `0o700` directories.
- Synthetic test suite with `pytest` and `ruff` configuration.
