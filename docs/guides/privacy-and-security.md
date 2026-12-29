# Privacy & Security

Field-programme exports commonly contain personal data, phone numbers, location hierarchies, and photographs. Naloli is built to minimize exposure while operating locally.

## Offline, Read-Only Execution

- **Zero network activity**: Naloli makes no outbound connections, telemetry calls, or API requests.
- **No database credentials**: Inputs are plain local CSV files and local image directories.
- **Immutable inputs**: Naloli opens input CSVs and images read-only and never modifies or deletes source files.

## Output Minimization

`findings.jsonl` intentionally excludes raw personal attributes and filesystem details:

- Names and phone numbers are **not** written to `findings.jsonl` or `summary.json`.
- Image file paths are **not** written to `findings.jsonl` or `summary.json`.
- Only schema version, record/event IDs, roles, and structured match evidence are emitted.

!!! warning "Identifiers remain sensitive"
    Record IDs (`subjects`) and event IDs (`event_id`) can be linked back to source systems. Treat both input directories and Naloli output directories as private operational data, stored outside Git repositories.

## Local Filesystem Protections

- **Restrictive permissions**: The CLI sets `os.umask(0o077)` on startup and creates the output directory with mode `0o700` (owner-only access on POSIX systems).
- **Fresh output directories**: `naloli run` fails with `Choose a fresh output directory` if the target output directory already exists, preventing accidental overwrites or mixed runs.
- **Path-escape protection**: `fingerprint()` resolves every image reference relative to `--images` and rejects relative traversals (`../`), absolute paths (`/etc/...`), and symlinks pointing outside the selected image root.
- **Decompression bomb guard**: Pillow's `DecompressionBombError` and corrupt-file errors are caught and recorded under `unreadable` rather than crashing or bypassing size checks.

## Operational Hygiene Recommendations

1. Keep exports, photographs, and Naloli output directories on encrypted local storage outside any Git checkout.
2. Delete temporary exports once review findings have been ingested into your downstream review workflow.
3. Never paste real IDs, CSV rows, or photos into GitHub issues, pull requests, or test fixtures.
4. Report suspected security vulnerabilities privately following [SECURITY.md](https://github.com/tiemouie01/naloli/blob/main/SECURITY.md).
