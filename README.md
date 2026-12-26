# Naloli

Naloli runs local duplicate checks on field records and inspection photos. It produces candidates with evidence for a reviewer. It has no database connections and never modifies source records.

## Try it

Install [uv](https://docs.astral.sh/uv/), then run these commands from this directory.

```sh
uv sync --locked
uv run --locked naloli demo
uv run --locked pytest -q
uv run --locked ruff check
```

The demo generates three fictional sites and two photos with different metadata. Expect one similar-name pair and one identical-pixel pair. The demo uses a temporary directory and removes its files on exit.

## Local runs

Use a private directory outside this checkout. Provide two UTF-8 CSV files with headers. Empty values are allowed for optional data. Extra columns are ignored.

| File | Required headers | Conventions |
| --- | --- | --- |
| records.csv | `id,kind,name,group_id,area_id,phone` | Unique nonempty ID and kind. Group is the scope for fuzzy comparison. Normalize phones upstream. |
| photos.csv | `event_id,subject_id,role,path` | Subject references a record. Event and role identify one attachment. Use paths relative to the image root. Empty path means missing. A header alone is valid. |

```sh
uv run --locked naloli run /private/input /private/new-run --images /private/photos
```

Omit `--images` to leave referenced attachments unchecked. Use a fresh output directory each time. A run is complete when it exits successfully and writes `summary.json`. Findings in `findings.jsonl` contain the schema version, subject IDs and comparison evidence or attachment references. IDs remain sensitive. Keep all inputs and outputs private.

## Baseline and limits

- Within each record kind, exact normalized names and nonempty phone matches are compared across groups. Within a known group, a sorted-token RapidFuzz ratio of at least 88 adds a candidate. This is an initial heuristic, not a probability.
- The photo check compares orientation-corrected RGB pixels and dimensions across subjects, including different attachment roles. Visual similarity across different shots and recompression are outside this first baseline.
- Counts separate matched attachments from unique subject pairs. Each role reports processed, missing, unreadable or unchecked inputs. Repeated placeholder photos or large groups can produce many pairs. Start with a bounded sample.
- Future detectors should be tested against independently labelled cases. Keep programme-specific decisions in the integration that consumes the findings.

The new code uses the [Apache License 2.0](LICENSE). Review ownership and dependency terms before publication.
