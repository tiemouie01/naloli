# Input Format

`naloli run <source> <output> [--images <images>]` expects a local directory containing two UTF-8 CSV files (`records.csv` and `photos.csv`), plus an optional root directory for image attachments.

## General CSV Rules

- **Encoding**: UTF-8 (with or without BOM; files are opened with `utf-8-sig`).
- **Headers**: All required headers must be present. Extra columns are allowed and ignored.
- **Row integrity**: Every row must have the exact same number of fields as the header row (no missing or overflowing cells).
- **Empty optional fields**: Empty strings are allowed for optional columns and are ignored during matching rather than matched against each other.

---

## `records.csv`

Each row represents one entity (for example, a `site`, `household`, or `person`) that may be checked against other entities of the same `kind`.

| Column | Required value | Purpose |
| --- | --- | --- |
| `id` | Non-empty, unique | Stable record identifier emitted in `findings.jsonl`. |
| `kind` | Non-empty | Entity type partition. Records with different `kind` values are never compared. |
| `name` | Optional | Display or full name used for exact and fuzzy matching. |
| `group_id` | Optional | Grouping scope (such as a community, cluster, or facility) used to bound fuzzy name comparisons and report `same_group_id`. |
| `area_id` | Optional | Secondary geographic or administrative context reported as `same_area_id` when present on both matched records. |
| `phone` | Optional | Phone identifier used for exact matching within `kind` across groups. **Normalize phone formatting upstream** (e.g., E.164 or stripped digits) before exporting. |

### Validation Errors

- Missing any required header → `Missing columns in records.csv`
- Malformed row, missing field, or blank `id`/`kind` → `Invalid records.csv row <N>`
- Repeated `id` → `Duplicate record ID`

---

## `photos.csv`

Each row links a single photo attachment to an event and a subject record from `records.csv`. A header-only `photos.csv` (zero data rows) is valid when no photos are being checked.

| Column | Required value | Purpose |
| --- | --- | --- |
| `event_id` | Non-empty | Identifier for the visit, submission, or inspection event. |
| `subject_id` | Non-empty, must exist in `records.csv` | Links the attachment to a record `id`. |
| `role` | Non-empty | Attachment slot or category (for example, `asset`, `receipt`, `front`, `id_card`). Used for per-role coverage counts and evidence. |
| `path` | Optional | Relative file path under `--images`. An empty string indicates a missing attachment reference (`missing_reference`). |

### Uniqueness and Referential Rules

- The tuple `(event_id, role)` must be unique across `photos.csv`.
- Every `subject_id` must match an `id` in `records.csv`.
- Violating either rule aborts the run before writing outputs with `Repeated attachment or unknown subject`.

---

## `--images` Directory

When `--images <dir>` is passed:

- `<dir>` must exist and be a directory (otherwise `Image root is unavailable`).
- Every non-empty `path` in `photos.csv` is resolved relative to `<dir>`.
- Any path that resolves outside `<dir>` — including `..` traversal, absolute paths, or symlinks pointing outside the root — immediately aborts the run with `Image reference outside the selected directory`.

When `--images` is omitted:

- Non-empty `path` rows are not opened and are counted under `unchecked` per role.
- Empty `path` rows are still counted under `missing_reference` per role.
