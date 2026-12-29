# Contributing to Naloli

Thank you for your interest in contributing to Naloli! Contributions—bug reports, documentation improvements, tests, and detector enhancements—are welcome.

## Data Privacy Rule (Read First)

Naloli is designed for sensitive field-programme data. **Never commit, paste, or upload any real operational data anywhere in this repository**, including in code, tests, examples, issues, or pull requests:

- No real beneficiary, household, staff, or site records
- No real identifiers, phone numbers, or programme exports
- No real photographs or EXIF metadata
- No deployment-specific policies, review decisions, integrations, or credentials

Use **strictly synthetic fixtures** generated in tests or clearly fictional examples in documentation.

## Development Setup

Naloli requires **Python 3.12+** and uses [uv](https://docs.astral.sh/uv/) with the checked-in `uv.lock` file.

```sh
git clone https://github.com/tiemouie01/naloli.git
cd naloli
uv sync --locked --all-groups
```

### Running Checks

Run tests, linting, and a docs build before opening a pull request:

```sh
uv run --locked pytest -q
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked naloli demo
uv run --locked mkdocs build --strict
```

To preview the documentation site locally while editing:

```sh
uv run --locked mkdocs serve
```

## Design Principles

When proposing changes, keep Naloli's core boundaries in mind:

1. **Local-only and read-only**: No database connections, no network calls, and never mutate input files.
2. **Evidence, not verdicts**: Detectors surface deterministic candidates with transparent evidence for human or downstream review; Naloli does not decide which record survives.
3. **Deployment independence**: The CLI and library must run standalone without external programme integrations.
4. **Minimal output surface**: Findings should contain only IDs, schema versions, and comparison evidence—never raw names, phone numbers, or local file paths.
5. **Measured improvements**: New or updated detectors should include clear documentation of their trade-offs and deterministic synthetic test coverage.

## Pull Request Process

1. Fork the repository and create a branch from `main`.
2. Make focused, well-tested changes and update documentation in `docs/` if behavior, CLI flags, or output schemas change.
3. If you add or update dependencies, update `uv.lock` with `uv lock` and verify with `--locked`.
4. Ensure `pytest`, `ruff check`, and `mkdocs build --strict` all pass.
5. Open a pull request describing the motivation, changes, and verification steps.

## Licensing

By contributing to Naloli, you agree that your contributions will be licensed under the [Apache License 2.0](LICENSE).
