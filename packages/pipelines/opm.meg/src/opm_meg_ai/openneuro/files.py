"""BIDS-aware classification of files returned by OpenNeuro snapshot trees."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass, field
from pathlib import PurePosixPath
from typing import Any

_ENTITY_RE = {
    "subject": re.compile(r"(?:^|/)sub-([A-Za-z0-9]+)"),
    "session": re.compile(r"(?:^|/)ses-([A-Za-z0-9]+)"),
    "task": re.compile(r"(?:^|_)task-([A-Za-z0-9]+)"),
    "run": re.compile(r"(?:^|_)run-([A-Za-z0-9]+)"),
    "acquisition": re.compile(r"(?:^|_)acq-([A-Za-z0-9]+)"),
    "space": re.compile(r"(?:^|_)space-([A-Za-z0-9]+)"),
}
_CHANNELS_RE = re.compile(r"_channels\.tsv$")
_EVENTS_RE = re.compile(r"_events\.tsv$")
_COORDSYSTEM_RE = re.compile(r"_coordsystem\.json$")
_SCANS_RE = re.compile(r"_scans\.tsv$")
_HEADSHAPE_RE = re.compile(r"_headshape\.(?:ssd|txt|pos|elc)$")
_ELECTRODES_RE = re.compile(r"_electrodes\.tsv$")
_MEG_SIDECAR_RE = re.compile(r"_meg\.json$")
# File extensions and directory suffixes that mark a MEG container in BIDS.
_MEG_EXTENSIONS = {
    ".fif",
    ".con",
    ".elekta",
    ".ctf",
    ".bti",
    ".pdf",
    ".nirx",
    ".sqd",
    ".yokogawa",
    ".gds",
    ".curry",
    ".db",
    ".art",
    ".artemis123",
    ".ehc",
    ".kit",
    ".mdf",
    ".mef",
    ".nem",
    ".neuromag",
    ".opm",
}
_MEG_CONTAINER_SUFFIXES = {".ds"}


@dataclass(slots=True)
class OpenNeuroFile:
    """A file in a recursive OpenNeuro snapshot tree.

    In recursive listings OpenNeuro uses ``filename`` for the slash-separated path, despite the
    field name. ``path`` is therefore the canonical local representation.
    """

    path: str
    size: int
    annexed: bool = False
    urls: list[str] = field(default_factory=list)
    object_id: str | None = None
    kind: str = "other"
    entities: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_graphql(cls, payload: Mapping[str, Any]) -> OpenNeuroFile:
        path = str(payload.get("filename") or "")
        return cls(
            path=path,
            size=int(payload.get("size") or 0),
            annexed=bool(payload.get("annexed")),
            urls=[str(url) for url in (payload.get("urls") or [])],
            object_id=None if payload.get("id") is None else str(payload.get("id")),
            kind=classify_path(path),
            entities=extract_bids_entities(path),
        )

    @property
    def download_url(self) -> str | None:
        return self.urls[0] if self.urls else None

    def to_dict(self, *, include_urls: bool = True) -> dict[str, Any]:
        data = asdict(self)
        if not include_urls:
            data.pop("urls", None)
        return data


def extract_bids_entities(path: str) -> dict[str, str]:
    """Extract common BIDS entities from a slash-separated path."""
    entities: dict[str, str] = {}
    for key, pattern in _ENTITY_RE.items():
        if match := pattern.search(path):
            entities[key] = match.group(1)
    return entities


def _in_meg_dir(normalized: str) -> bool:
    return "/meg/" in f"/{normalized}" or normalized.startswith("meg/")


def _is_meg_container(normalized: str) -> bool:
    """True when the path is a MEG recording inside a BIDS ``meg/`` directory."""
    if not _in_meg_dir(normalized):
        return False
    parts = PurePosixPath(normalized).parts
    name = parts[-1]
    if PurePosixPath(name).suffix.lower() in _MEG_EXTENSIONS:
        return True
    # Container directories such as ``*_meg.ds`` hold many small files.
    return any(part.lower().endswith(tuple(_MEG_CONTAINER_SUFFIXES)) for part in parts)


def classify_path(path: str) -> str:
    """Classify model-relevant MEG files.

    Sidecars are matched first: they share the ``meg/`` directory with recordings but are tiny
    metadata required to interpret them. Derivative recordings are checked before raw BIDS
    ``meg/`` files so preprocessed FIF derivatives are not mistaken for raw input.
    """
    normalized = path.replace("\\", "/")
    name = PurePosixPath(normalized).name
    if _CHANNELS_RE.search(name):
        return "meg_channels"
    if _EVENTS_RE.search(name):
        return "meg_events"
    if _COORDSYSTEM_RE.search(name):
        return "meg_coordsystem"
    if _SCANS_RE.search(name):
        return "meg_scans"
    if _HEADSHAPE_RE.search(name) or _ELECTRODES_RE.search(name) or _MEG_SIDECAR_RE.search(name):
        return "meg_metadata"
    if not _is_meg_container(normalized):
        return "other"
    if "/derivatives/" in f"/{normalized}" or "desc-" in name:
        return "preproc_meg"
    if "/sub-emptyroom/" in f"/{normalized}":
        return "emptyroom_meg"
    return "raw_meg"


def relevant_file_kinds() -> tuple[str, ...]:
    return (
        "preproc_meg",
        "raw_meg",
        "emptyroom_meg",
        "meg_channels",
        "meg_events",
        "meg_coordsystem",
        "meg_scans",
        "meg_metadata",
    )


def parse_files(payloads: Iterable[Mapping[str, Any]]) -> list[OpenNeuroFile]:
    """Parse and retain model-relevant files from a recursive snapshot tree."""
    parsed = [OpenNeuroFile.from_graphql(payload) for payload in payloads]
    return [
        file
        for file in parsed
        if file.kind in relevant_file_kinds() and not file.path.endswith("/")
    ]


def inventory(files: Iterable[OpenNeuroFile]) -> dict[str, Any]:
    """Aggregate counts and byte sizes by classified file kind."""
    result: dict[str, Any] = {"counts": {}, "bytes": {}, "total_count": 0, "total_bytes": 0}
    for file in files:
        result["counts"][file.kind] = result["counts"].get(file.kind, 0) + 1
        result["bytes"][file.kind] = result["bytes"].get(file.kind, 0) + file.size
        result["total_count"] += 1
        result["total_bytes"] += file.size
    return result
