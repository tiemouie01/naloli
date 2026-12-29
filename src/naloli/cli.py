"""Local-only CSV runner. The output directory must be new."""

import argparse
import csv
import json
import os
from collections import Counter, defaultdict
from collections.abc import Sequence
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, PngImagePlugin

from .matching import photo_candidates, record_candidates

RECORDS = ("id", "kind", "name", "group_id", "area_id", "phone")
PHOTOS = ("event_id", "subject_id", "role", "path")


def _package_version() -> str:
    try:
        return version("naloli")
    except PackageNotFoundError:  # pragma: no cover
        return "0.1.0"


def rows(path, columns, required):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not set(columns).issubset(reader.fieldnames or []):
            raise ValueError(f"Missing columns in {path.name}")
        for number, row in enumerate(reader, 2):
            if None in row or None in row.values() or any(not row[key].strip() for key in required):
                raise ValueError(f"Invalid {path.name} row {number}")
            yield row


def run(source: Path, output: Path, images: Path | None = None):
    if images is not None:
        images = images.resolve()
        if not images.is_dir():
            raise ValueError("Image root is unavailable")
    records = {}
    for row in rows(source / "records.csv", RECORDS, ("id", "kind")):
        if row["id"] in records:
            raise ValueError("Duplicate record ID")
        records[row["id"]] = row

    photos = {}
    for row in rows(source / "photos.csv", PHOTOS, PHOTOS[:3]):
        key = (row["event_id"], row["role"])
        if key in photos or row["subject_id"] not in records:
            raise ValueError("Repeated attachment or unknown subject")
        photos[key] = row
    image_set = sha256() if images else None
    coverage = defaultdict(Counter)
    cases = Counter()
    pairs = defaultdict(set)
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    with (output / "findings.jsonl").open("x", encoding="utf-8") as target:
        for candidates in (
            record_candidates(records),
            photo_candidates(photos.values(), images, coverage, image_set),
        ):
            for case in candidates:
                category = case.get("kind", case["type"])
                cases[category] += 1
                pairs[category].add(tuple(case["subjects"]))
                print(json.dumps({"version": 1, **case}, sort_keys=True), file=target)
    result = {
        "version": 1,
        "records": Counter(r["kind"] for r in records.values()),
        "photo_coverage": coverage,
        "image_set_sha256": image_set.hexdigest() if image_set else None,
        "findings": cases,
        "unique_pairs": {key: len(value) for key, value in pairs.items()},
    }
    (output / "summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def demo():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        with (folder / "records.csv").open("w", newline="") as f:
            csv.writer(f).writerows(
                [
                    RECORDS,
                    ("A", "site", "West Example", "1", "X", ""),
                    ("B", "site", "West Exampel", "1", "Y", ""),
                    ("C", "site", "East Station", "1", "X", ""),
                ]
            )
        with (folder / "photos.csv").open("w", newline="") as f:
            csv.writer(f).writerows(
                [PHOTOS, ("1", "A", "asset", "a.png"), ("2", "C", "asset", "b.png")]
            )
        image = Image.new("RGB", (4, 4), "navy")
        image.putpixel((1, 2), (250, 160, 90))
        for label in ("a", "b"):
            meta = PngImagePlugin.PngInfo()
            meta.add_text("label", label)
            image.save(folder / f"{label}.png", pnginfo=meta)
        return run(folder, folder / "output", folder)


def main(argv: Sequence[str] | None = None):
    os.umask(0o077)
    parser = argparse.ArgumentParser(
        prog="naloli",
        description=(
            "Run local duplicate checks on field records and inspection photos. "
            "Produces review candidates with evidence without modifying source data."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {_package_version()}",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser(
        "demo",
        help="Run a self-contained synthetic demo in a temporary directory",
        description=(
            "Generate three fictional sites and two identical-pixel photos with distinct "
            "metadata in a temporary directory, run duplicate checks, and print the summary."
        ),
    )
    analyze = commands.add_parser(
        "run",
        help="Check a local CSV export directory and write findings to a new output directory",
        description=(
            "Read records.csv and photos.csv from SOURCE, optionally verify referenced images "
            "under --images, and write findings.jsonl and summary.json to a fresh OUTPUT directory."
        ),
    )
    analyze.add_argument(
        "source",
        type=Path,
        help="Directory containing UTF-8 records.csv and photos.csv files",
    )
    analyze.add_argument(
        "output",
        type=Path,
        help="Path to a new output directory (must not already exist)",
    )
    analyze.add_argument(
        "--images",
        type=Path,
        help="Optional root directory for relative image paths referenced in photos.csv",
    )
    args = parser.parse_args(argv)
    try:
        summary = demo() if args.command == "demo" else run(args.source, args.output, args.images)
    except FileExistsError:
        parser.error("Choose a fresh output directory")
    except (csv.Error, UnicodeError, OSError):
        parser.error("Could not read or write local files. Check permissions and CSV encoding")
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
