"""Deterministic candidate generation. Neither detector decides which record survives."""

from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from unicodedata import normalize

from PIL import Image, ImageOps, UnidentifiedImageError
from rapidfuzz.fuzz import ratio


def normalized(value: str) -> str:
    return " ".join(normalize("NFKC", value).casefold().split())


def record_candidates(records, threshold=88):
    """Use exact matches anywhere within a kind and fuzzy matches within a group."""
    exact, phones, groups = defaultdict(list), defaultdict(list), defaultdict(list)
    names = {}
    for uid, row in records.items():
        name = normalized(row["name"])
        kind = row["kind"]
        if name:
            exact[kind, name].append(uid)
            names[uid] = " ".join(sorted(name.split()))
            if row["group_id"]:
                groups[kind, row["group_id"]].append(uid)
        if row["phone"]:
            phones[kind, row["phone"]].append(uid)

    evidence = defaultdict(dict)
    for index, reason in [(exact, "same_name"), (phones, "same_phone")]:
        for ids in index.values():
            for pair in combinations(sorted(ids), 2):
                evidence[pair][reason] = True

    for ids in groups.values():
        for a, b in combinations(sorted(ids), 2):
            score = ratio(names[a], names[b], score_cutoff=threshold)
            if score:
                evidence[a, b]["name_similarity"] = round(score, 1)

    for (a, b), reasons in sorted(evidence.items()):
        left, right = records[a], records[b]
        for column in ("group_id", "area_id"):
            if left[column] and right[column]:
                reasons[f"same_{column}"] = left[column] == right[column]
        yield {"type": "record", "kind": left["kind"], "subjects": [a, b], "evidence": reasons}


def fingerprint(root: Path, reference: str) -> bytes:
    path = (root / reference).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Image reference outside the selected directory")
    with Image.open(path) as image:
        pixels = ImageOps.exif_transpose(image).convert("RGB")
        digest = sha256(f"{pixels.width}x{pixels.height}/RGB/".encode())
        digest.update(pixels.tobytes())
        return digest.digest()


def photo_candidates(photos, root, counts, image_set=None):
    """Index decoded pixels once per reference and compare across subjects and roles."""
    seen = defaultdict(list)
    cache = {}
    for row in photos:
        role, ref = row["role"], row["path"]
        if not ref or root is None:
            counts[role]["missing_reference" if not ref else "unchecked"] += 1
            continue
        if ref not in cache:
            try:
                cache[ref] = (fingerprint(root, ref), "processed")
            except FileNotFoundError:
                cache[ref] = (None, "missing_file")
            except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError):
                cache[ref] = (None, "unreadable")
        digest, status = cache[ref]
        counts[role][status] += 1
        if image_set is not None:
            image_set.update(digest if digest is not None else sha256(status.encode()).digest())
        if digest is None:
            continue
        current = (row["subject_id"], row["event_id"], role)
        for previous in seen[digest]:
            if previous[0] == current[0]:
                continue
            first, second = sorted([previous, current])
            yield {
                "type": "identical_pixels",
                "subjects": [first[0], second[0]],
                "attachments": [{"event_id": item[1], "role": item[2]} for item in (first, second)],
            }
        seen[digest].append(current)
