# Integration Patterns

Naloli is deliberately decoupled from any specific database, form platform, or case-management tool. A typical deployment wraps Naloli in a thin, private integration script that lives **outside** the Naloli repository.

## Recommended Pipeline

```text
Source System  ──(1. Export & Normalize)──▶  Private Input Dir (records.csv, photos.csv, images/)
                                                    │
                                             (2. naloli run)
                                                    ▼
Review Queue   ◀──(3. Join & Triage)──────   Fresh Output Dir (findings.jsonl, summary.json)
```

### 1. Export & Normalize Upstream

Before invoking Naloli, your private exporter should:

- Map your domain entities into `records.csv` (`id,kind,name,group_id,area_id,phone`).
- Normalize phone numbers consistently (for example, digits-only or E.164) and clear invalid sentinel values (such as `"000000"` or `"N/A"`) so they do not produce false matches.
- Exclude known system placeholder images (such as blank camera stubs) from `photos.csv` or map them to an empty `path`.
- Verify that every `subject_id` in `photos.csv` exists in `records.csv` and that `(event_id, role)` pairs are unique.

### 2. Run Naloli Deterministically

Invoke Naloli with a fresh, timestamped or UUID-named output directory:

```sh
RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)"
uv run --locked naloli run \
  "/private/exports/${RUN_ID}/input" \
  "/private/runs/${RUN_ID}" \
  --images "/private/exports/${RUN_ID}/images"
```

Check both:

- Exit code is `0`.
- `/private/runs/${RUN_ID}/summary.json` exists and reports expected `records` and `photo_coverage` counts.

### 3. Consume Findings Downstream

Your private review tool can read `findings.jsonl` line-by-line:

- Filter on `version == 1` to guard against future schema evolutions.
- Join `subjects` and `attachments` back against your operational database to display context to human reviewers.
- Store review decisions (e.g., confirmed duplicate, false positive, merged, deferred) in your own system—not in Naloli—so re-running Naloli on a newer export remains stateless and reproducible.
- Use `image_set_sha256` from `summary.json` to detect whether the underlying photo set changed between runs.

## Starting Safely on Large Exports

Because fuzzy record checks scale quadratically within each `group_id` and repeated placeholder photos can generate large cross-subject clusters:

1. Start with a bounded sample (e.g., one region or recent time window).
2. Inspect `summary.json` for unexpected `unreadable` / `missing_file` rates or spikes in `findings` vs `unique_pairs`.
3. Refine upstream normalization and placeholder filtering before scaling to full historical exports.
