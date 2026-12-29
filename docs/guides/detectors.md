# Detectors & Limits

Naloli v0.1 provides two deterministic baseline detectors: **record matching** and **identical-pixel photo matching**. Both are intentionally transparent heuristics designed to surface reviewable evidence rather than opaque probability scores.

---

## Record Detector

Records are partitioned strictly by `kind` (for example, `person` records are never compared against `site` records).

### Normalization

Names are normalized via `naloli.matching.normalized`:

1. Unicode compatibility decomposition/composition (`NFKC`).
2. Case-folding (`.casefold()`).
3. Collapsing consecutive whitespace into single spaces and stripping leading/trailing whitespace.

Blank or whitespace-only values are ignored—they never match other blank values.

### Matching Rules

Within each `kind`:

1. **Exact normalized name (cross-group)**: Any two records sharing the exact same non-empty normalized `name` emit `same_name: true`, regardless of `group_id`.
2. **Exact phone (cross-group)**: Any two records sharing the exact same non-empty `phone` string emit `same_phone: true`, regardless of `group_id`. Phone numbers are compared verbatim—normalize formatting (country code, spacing, punctuation) upstream before exporting.
3. **Fuzzy name similarity (within-group)**: For records with both a non-empty `name` and a non-empty `group_id`, tokens in the normalized name are sorted alphabetically (`" ".join(sorted(name.split()))`) and compared pairwise within `(kind, group_id)` using `rapidfuzz.fuzz.ratio` with a default threshold of `88`. Matches emit `name_similarity` rounded to one decimal place.
   - Sorting tokens makes matching insensitive to word order (e.g., `"Jane Doe"` and `"Doe Jane"` score `100.0`).
   - Scoping fuzzy comparison to `(kind, group_id)` avoids quadratic blow-up across large multi-region exports.

For every candidate pair, Naloli attaches `same_group_id` and `same_area_id` booleans whenever both records provide non-empty values for those columns.

### Baseline Limits (Records)

- `name_similarity` is a string-edit heuristic, **not** a calibrated probability of duplication.
- Very large groups (`group_id` containing thousands of records) perform pairwise comparisons (`O(n²)` within each group). Start with a bounded sample when profiling a new dataset.
- Cross-group spelling variations (typos across different `group_id` values) are not detected by the v0.1 baseline.
- Phone formatting differences (`+1 555-0100` vs `15550100`) will not match unless normalized upstream.

---

## Photo Detector

The photo detector identifies exact pixel reuse across **different subjects**, even when file metadata differs or the image was saved with a different EXIF orientation tag or attachment `role`.

### Fingerprinting Pipeline

For each distinct non-empty relative `path` in `photos.csv`:

1. Resolve `(images_root / path).resolve()` and reject any path outside `images_root`.
2. Open the image with Pillow.
3. Apply `ImageOps.exif_transpose(image)` so rotated camera images with EXIF orientation tags normalize to their displayed pixel layout.
4. Convert pixels to `RGB`.
5. Compute `SHA-256(f"{width}x{height}/RGB/" + pixels.tobytes())`.

Each unique `path` string is decoded and hashed at most once per run.

### Matching & Coverage Rules

- Attachments are compared across **different** `subject_id` values only. Re-uploading the same photo for the same subject does not emit a candidate.
- Comparisons run **across attachment roles** (for example, an image submitted as `front` for subject `A` and `back` for subject `B` is detected).
- Each row in `photos.csv` increments one status counter under `photo_coverage[role]`:
  - `processed` — Decoded and fingerprinted successfully.
  - `missing_reference` — `path` was empty in `photos.csv`.
  - `unchecked` — `path` was non-empty, but `--images` was not passed.
  - `missing_file` — File did not exist at the resolved path.
  - `unreadable` — Pillow could not decode the file (`UnidentifiedImageError`, `OSError`, `DecompressionBombError`, or `SyntaxError`).

### Baseline Limits (Photos)

- **Exact decoded pixels only**: Recompressed JPEGs, resized thumbnails, cropped shots, or two separate camera photos of the same object will have different RGB bytes and are **outside** the v0.1 baseline.
- **Placeholder images**: If a field app inserts a default placeholder image (e.g. "no photo available") across many subjects, every cross-subject pair will match and can produce `O(k²)` findings. Filter known placeholders upstream or inspect `findings` vs `unique_pairs` on a bounded sample first.

---

## Evaluating Future Detectors

Any future detector (such as perceptual image hashing or cross-group blocking) should be benchmarked against independently labelled cases outside this repository before changing defaults, while keeping programme-specific disposition rules in the consuming integration.
