# Output Format

A successful `naloli run` creates a **new** output directory with mode `0o700` containing two UTF-8 files:

1. `findings.jsonl` — One JSON object per candidate finding (schema `version: 1`).
2. `summary.json` — Run totals, photo coverage breakdown, and image-set digest (schema `version: 1`).

`summary.json` is written last. Downstream tooling should treat a run as complete only when the command exits with status `0` and `summary.json` exists.

---

## `findings.jsonl`

All JSON keys are sorted deterministically. Every record includes `"version": 1` and `"type"`.

### Record Candidate (`type: "record"`)

Emitted once per unique ordered subject pair `[a, b]` (`a < b`) that satisfies at least one record-matching signal.

```json
{
  "evidence": {
    "name_similarity": 92.9,
    "same_area_id": false,
    "same_group_id": true,
    "same_name": false,
    "same_phone": false
  },
  "kind": "site",
  "subjects": ["S-001", "S-002"],
  "type": "record",
  "version": 1
}
```

#### Fields

| Field | Type | Description |
| --- | --- | --- |
| `version` | `int` | Output schema version (`1`). |
| `type` | `string` | Always `"record"`. |
| `kind` | `string` | Shared `kind` from `records.csv`. |
| `subjects` | `[string, string]` | Lexicographically sorted pair of record `id`s. |
| `evidence` | `object` | Triggered signals and optional shared-scope indicators (only present keys are emitted). |

#### Possible `evidence` Keys

| Key | Type | Present when |
| --- | --- | --- |
| `same_name` | `true` | Normalized `name` matches exactly (across any groups within `kind`). |
| `same_phone` | `true` | Non-empty `phone` matches exactly (across any groups within `kind`). |
| `name_similarity` | `float` | Both records share a non-empty `group_id` and sorted-token RapidFuzz ratio `>= 88` (rounded to 1 decimal place). |
| `same_group_id` | `bool` | Both records have non-empty `group_id`; indicates whether they are equal. |
| `same_area_id` | `bool` | Both records have non-empty `area_id`; indicates whether they are equal. |

---

### Photo Candidate (`type: "identical_pixels"`)

Emitted for each pair of attachments belonging to **different** subjects whose orientation-corrected RGB pixels and dimensions match identically.

```json
{
  "attachments": [
    {"event_id": "E-10", "role": "asset"},
    {"event_id": "E-11", "role": "asset"}
  ],
  "subjects": ["S-001", "S-003"],
  "type": "identical_pixels",
  "version": 1
}
```

#### Fields

| Field | Type | Description |
| --- | --- | --- |
| `version` | `int` | Output schema version (`1`). |
| `type` | `string` | Always `"identical_pixels"`. |
| `subjects` | `[string, string]` | Subject IDs corresponding to `attachments[0]` and `attachments[1]`, ordered lexicographically by `(subject_id, event_id, role)`. |
| `attachments` | `[object, object]` | The two matched attachments, each with `event_id` and `role`. Note that `role` values may differ if an image was reused across attachment slots. |

!!! note "Multiple attachments per subject pair"
    If subject `A` and subject `B` share identical photos across multiple events or roles, each matching attachment pair emits its own `identical_pixels` line in `findings.jsonl`. `summary.json` reports both total attachment findings (`findings.identical_pixels`) and deduplicated subject pairs (`unique_pairs.identical_pixels`).

---

## `summary.json`

```json
{
  "findings": {
    "identical_pixels": 1,
    "site": 2
  },
  "image_set_sha256": "130feb7573628ad61417ef600b4bcfd9aeddcb91c973421a18ebd99703368ea0",
  "photo_coverage": {
    "asset": {
      "missing_file": 0,
      "missing_reference": 0,
      "processed": 2,
      "unreadable": 0
    }
  },
  "records": {
    "site": 4
  },
  "unique_pairs": {
    "identical_pixels": 1,
    "site": 2
  },
  "version": 1
}
```

*(Zero-count status keys are omitted from `photo_coverage.<role>`.)*

| Field | Type | Description |
| --- | --- | --- |
| `version` | `int` | Output schema version (`1`). |
| `records` | `object[string, int]` | Count of input records by `kind`. |
| `photo_coverage` | `object[string, object[string, int]]` | Per-`role` counts across statuses: `processed`, `missing_file`, `missing_reference`, `unreadable`, `unchecked`. |
| `image_set_sha256` | `string \| null` | SHA-256 fingerprint across all evaluated photo rows when `--images` is supplied, or `null` when `--images` is omitted. Useful for auditing whether two runs inspected the exact same image set. |
| `findings` | `object[string, int]` | Total finding rows emitted per record `kind` and for `identical_pixels`. |
| `unique_pairs` | `object[string, int]` | Number of unique `[subject_a, subject_b]` pairs per record `kind` and for `identical_pixels`. |
