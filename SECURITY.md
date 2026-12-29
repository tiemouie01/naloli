# Security Policy

## Supported Versions

Security fixes are applied to the latest minor release on the `main` branch.

| Version | Supported |
| --- | --- |
| `0.1.x` | Yes |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities through public GitHub issues.

Instead, use GitHub's private vulnerability reporting for this repository:

- [Report a vulnerability via GitHub Security Advisories](https://github.com/tiemouie01/naloli/security/advisories/new)

Include as much of the following as you can (using synthetic examples only—never attach real field data):

- Description of the issue and potential impact
- Steps to reproduce or a minimal synthetic test case
- Affected Naloli and Python versions

We aim to acknowledge reports within 5 business days and coordinate a fix and disclosure timeline with you.

## Security Model and Scope

Naloli is designed to run locally on sensitive exports. Key security properties we actively maintain include:

- **Offline execution**: Naloli performs no network requests and connects to no external services.
- **Path traversal prevention**: All image references in `photos.csv` are resolved and verified to stay within the configured `--images` root directory, including across symlinks.
- **Restrictive local permissions**: The CLI sets `umask(0o077)` and creates fresh output directories with mode `0o700` to avoid overwriting prior runs or exposing outputs to other local users.
- **Minimized finding payloads**: `findings.jsonl` omits raw names, phone numbers, and filesystem paths, emitting only record/event IDs, schema versions, and comparison evidence. (Record IDs themselves remain sensitive and should be stored privately.)
- **Safe image decoding**: Unreadable, corrupt, or decompression-bomb images are caught and counted rather than crashing the run.
