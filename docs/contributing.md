# Contributing

Contributions to Naloli are welcome! Before opening an issue or pull request, please review the full [CONTRIBUTING.md](https://github.com/tiemouie01/naloli/blob/main/CONTRIBUTING.md) and [Code of Conduct](https://github.com/tiemouie01/naloli/blob/main/CODE_OF_CONDUCT.md) in the repository root.

## Core Rules for Contributors

1. **Strictly synthetic data only** — Never commit or upload real field records, personal identifiers, phone numbers, photographs, exports, operational policies, or credentials anywhere in the repository or issue tracker.
2. **Keep Naloli deployment-independent** — The CLI and library must run standalone without programme-specific integrations or databases.
3. **Preserve read-only, evidence-first behavior** — Detectors emit transparent candidates and never modify source records or decide which record survives.

## Local Workflow

```sh
uv sync --locked --all-groups
uv run --locked pytest -q
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked mkdocs build --strict
```

Preview documentation changes locally with hot reload:

```sh
uv run --locked mkdocs serve
```

## License

All contributions are licensed under the [Apache License 2.0](https://github.com/tiemouie01/naloli/blob/main/LICENSE).
