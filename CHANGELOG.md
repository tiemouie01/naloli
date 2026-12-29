# Changelog

All notable changes to Naloli will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Documentation site built with MkDocs Material under `docs/` and GitHub Pages deployment workflow.
- Open-source community and governance files (`CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `NOTICE`, issue/PR templates, and GitHub Actions CI).
- `--version` CLI flag, expanded CLI `--help` descriptions, and public package exports in `naloli`.

## [0.1.0] - 2026-12-26

### Added

- Initial local-only CLI (`naloli demo` and `naloli run`) for duplicate record and inspection photo checks.
- Deterministic record candidate generation using NFKC case-folded exact names, exact non-empty phones across groups, and RapidFuzz sorted-token similarity (`>= 88`) within groups.
- Deterministic identical-pixel photo fingerprinting using EXIF-transposed RGB SHA-256 digests with path-escape protection and per-role coverage accounting.
- Versioned `findings.jsonl` and `summary.json` output formats (`version: 1`) written to fresh `0o700` directories.
- Synthetic test suite with `pytest` and `ruff` configuration.

[Unreleased]: https://github.com/tiemouie01/naloli/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/tiemouie01/naloli/releases/tag/v0.1.0
