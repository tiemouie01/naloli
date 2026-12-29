"""Local duplicate record and photo checks for field programmes."""

from importlib.metadata import PackageNotFoundError, version

from .cli import run
from .matching import fingerprint, normalized, photo_candidates, record_candidates

try:
    __version__ = version("naloli")
except PackageNotFoundError:  # pragma: no cover
    __version__ = "0.1.0"

__all__ = [
    "__version__",
    "fingerprint",
    "normalized",
    "photo_candidates",
    "record_candidates",
    "run",
]
