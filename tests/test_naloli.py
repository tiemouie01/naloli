import csv
import json
from collections import Counter, defaultdict

import pytest
from PIL import Image

from naloli import __version__
from naloli.cli import PHOTOS, RECORDS, demo, main, run
from naloli.matching import fingerprint, photo_candidates, record_candidates


def test_demo():
    assert demo()["unique_pairs"] == {"site": 1, "identical_pixels": 1}


def test_matching_respects_kind_and_avoids_blank_identifiers():
    records = {}
    for uid, kind, name, group, phone in [
        ("1", "person", "  Example   Name", "x", "123"),
        ("2", "person", "NAME example", "x", ""),
        ("3", "person", "example name", "y", ""),
        ("4", "site", "Example Name", "x", "123"),
        ("5", "person", "", "", ""),
        ("6", "person", "Another", "", "123"),
    ]:
        records[uid] = {
            "kind": kind,
            "name": name,
            "group_id": group,
            "phone": phone,
            "area_id": "",
        }
    pairs = {tuple(c["subjects"]): c["evidence"] for c in record_candidates(records)}
    assert set(pairs) == {("1", "2"), ("1", "3"), ("1", "6")}
    assert pairs["1", "2"]["name_similarity"] == 100
    assert pairs["1", "3"]["same_group_id"] is False
    assert pairs["1", "6"]["same_phone"]


def test_cross_role_and_coverage(tmp_path):
    Image.new("RGB", (8, 8)).save(tmp_path / "test.png")
    (tmp_path / "bad.png").write_bytes(b"bad data")
    rows = [
        {"event_id": str(i), "subject_id": subject, "path": path, "role": role}
        for i, (subject, path, role) in enumerate(
            [
                ("1", "test.png", "left"),
                ("1", "test.png", "left"),
                ("2", "test.png", "right"),
                ("3", "missing", "left"),
                ("4", "bad.png", "left"),
                ("5", "", "left"),
            ]
        )
    ]
    counts = defaultdict(Counter)
    cases = list(photo_candidates(rows, tmp_path.resolve(), counts))
    assert len(cases) == 2
    assert all(c["subjects"] == ["1", "2"] for c in cases)
    assert counts["left"] == {
        "processed": 2,
        "missing_file": 1,
        "missing_reference": 1,
        "unreadable": 1,
    }


def test_reference_escape(tmp_path):
    root = tmp_path.resolve()
    (root / "link").symlink_to(root.parent)
    for path in ("../hidden", "/etc/passwd", "link/hidden"):
        with pytest.raises(ValueError, match="outside"):
            fingerprint(root, path)


def test_outputs_and_validation(tmp_path):
    with (tmp_path / "records.csv").open("w") as f:
        csv.writer(f).writerows(
            [
                RECORDS,
                ("1", "site", "Sensitive", "a", "b", ""),
                ("2", "site", "Sensitive", "c", "d", ""),
            ]
        )
    photos = tmp_path / "photos.csv"
    with photos.open("w") as f:
        csv.writer(f).writerows([PHOTOS, ("event", "1", "role", "secret.png")])
    result = tmp_path / "result"
    summary = run(tmp_path, result)
    assert summary["photo_coverage"]["role"] == {"unchecked": 1}
    output = (result / "findings.jsonl").read_text()
    assert "Sensitive" not in output and "secret.png" not in output
    assert json.loads(output)["subjects"] == ["1", "2"]
    with pytest.raises(FileExistsError):
        run(tmp_path, result)
    with photos.open("a") as f:
        csv.writer(f).writerow(("extra", "absent", "role", ""))
    with pytest.raises(ValueError, match="unknown subject"):
        run(tmp_path, tmp_path / "other")


def test_exif_orientation_normalization(tmp_path):
    base = Image.new("RGB", (2, 4), "white")
    base.putpixel((0, 0), (200, 40, 20))
    base.save(tmp_path / "upright.png")

    rotated = base.rotate(90, expand=True)
    exif = Image.Exif()
    exif[274] = 6  # EXIF Orientation: Rotate 90 CW to restore upright view
    rotated.save(tmp_path / "rotated.png", exif=exif)

    assert fingerprint(tmp_path, "upright.png") == fingerprint(tmp_path, "rotated.png")


def test_cli_version_and_demo(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert f"naloli {__version__}" in capsys.readouterr().out

    main(["demo"])
    payload = json.loads(capsys.readouterr().out)
    assert payload["version"] == 1
    assert payload["unique_pairs"] == {"site": 1, "identical_pixels": 1}
