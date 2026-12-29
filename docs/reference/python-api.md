# Python API Reference

Naloli exposes its core runner and deterministic matching functions from the top-level `naloli` package.

```python
import naloli
from naloli import (
    __version__,
    fingerprint,
    normalized,
    photo_candidates,
    record_candidates,
    run,
)
```

---

## `naloli.run`

```python
run(source: Path, output: Path, images: Path | None = None) -> dict
```

Validates `source / "records.csv"` and `source / "photos.csv"`, creates `output` (mode `0o700`, failing with `FileExistsError` if it already exists), streams candidate findings into `output / "findings.jsonl"`, writes `output / "summary.json"`, and returns the summary dictionary.

- **Parameters**:
  - `source`: `Path` to the directory containing `records.csv` and `photos.csv`.
  - `output`: `Path` to the new output directory.
  - `images`: Optional `Path` to the image root directory.
- **Returns**: Summary `dict` matching `summary.json`.
- **Raises**: `FileExistsError`, `ValueError`, `OSError`, `csv.Error`, `UnicodeError`.

---

## `naloli.normalized`

```python
normalized(value: str) -> str
```

Applies Unicode `NFKC` normalization, case-folding, and whitespace collapsing to a string.

```python
>>> normalized("  Example   Name\t")
'example name'
```

---

## `naloli.record_candidates`

```python
record_candidates(records: dict[str, dict[str, str]], threshold: float = 88) -> Iterator[dict]
```

Yields deterministic record-match candidate dictionaries (without the `"version"` wrapper added by `run()`).

- **Parameters**:
  - `records`: Mapping from unique record `id` to row dict containing `kind`, `name`, `group_id`, `area_id`, and `phone`.
  - `threshold`: Minimum sorted-token RapidFuzz ratio (`0`–`100`, default `88`) required for within-group fuzzy matches.
- **Yields**: Dicts of shape `{"type": "record", "kind": ..., "subjects": [a, b], "evidence": {...}}` in sorted `(a, b)` order.

---

## `naloli.fingerprint`

```python
fingerprint(root: Path, reference: str) -> bytes
```

Computes the 32-byte SHA-256 digest of an image's EXIF-transposed RGB dimensions and pixel buffer.

- **Parameters**:
  - `root`: Resolved root `Path` that all image references must stay inside.
  - `reference`: Relative path string to the image file.
- **Returns**: 32-byte SHA-256 `bytes` digest.
- **Raises**:
  - `ValueError` if the resolved path escapes `root`.
  - `FileNotFoundError` if the image file does not exist.
  - Pillow / `OSError` exceptions if the file cannot be decoded.

---

## `naloli.photo_candidates`

```python
photo_candidates(
    photos: Iterable[dict[str, str]],
    root: Path | None,
    counts: defaultdict[str, Counter],
    image_set: hashlib._Hash | None = None,
) -> Iterator[dict]
```

Iterates over photo attachment rows, updates per-role status counters in `counts` (and optionally `image_set`), and yields cross-subject identical-pixel candidate dictionaries.

- **Parameters**:
  - `photos`: Iterable of row dicts containing `event_id`, `subject_id`, `role`, and `path`.
  - `root`: Resolved image root `Path`, or `None` to mark non-empty references `unchecked`.
  - `counts`: `defaultdict(Counter)` updated in place with per-role status counts (`processed`, `missing_file`, `missing_reference`, `unreadable`, `unchecked`).
  - `image_set`: Optional `hashlib.sha256()` object updated for each evaluated photo row.
- **Yields**: Dicts of shape `{"type": "identical_pixels", "subjects": [s1, s2], "attachments": [{"event_id": ..., "role": ...}, ...]}`.
