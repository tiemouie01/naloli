# Installation

Naloli requires **Python 3.12 or later** and has only two runtime dependencies: [Pillow](https://python-pillow.org/) and [RapidFuzz](https://rapidfuzz.github.io/RapidFuzz/).

## Install with `uv` (Recommended)

Naloli ships with a checked-in `uv.lock` file for reproducible installations.

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Clone the repository and sync dependencies from the lockfile:

```sh
git clone https://github.com/tiemouie01/naloli.git
cd naloli
uv sync --locked
```

Verify the installation:

```sh
uv run --locked naloli --version
uv run --locked naloli demo
```

### Including Development and Documentation Tools

To run the test suite, linter, and local documentation server:

```sh
uv sync --locked --all-groups
```

## Install into an Existing Virtual Environment

If you prefer standard `pip` inside a Python 3.12+ virtual environment:

```sh
git clone https://github.com/tiemouie01/naloli.git
cd naloli
python -m venv .venv
source .venv/bin/activate
pip install .
naloli --version
```

## Verify Everything Works

```sh
uv run --locked pytest -q
uv run --locked ruff check
```
