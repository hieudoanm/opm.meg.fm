"""Deterministic size-bounded shard plans for GitHub Actions matrix jobs."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

# MEG sidecars are tiny and required to interpret recordings; they always travel with the shard.
SIDECAR_KINDS = ("meg_channels", "meg_events", "meg_coordsystem", "meg_scans", "meg_metadata")
PREFERENCE_GROUPS = {
    "preproc": ("preproc_meg",),
    "raw": ("raw_meg", "emptyroom_meg"),
}


def select_input_files(
    record: Mapping[str, Any],
    *,
    prefer: str = "preproc",
    include_raw_fallback: bool = True,
    max_files_per_dataset: int | None = None,
) -> list[dict[str, Any]]:
    """Select model-input files from one catalogue record.

    Preprocessed MEG derivatives are preferred over raw recordings. Raw BIDS MEG is selected
    only when no derivative exists and ``include_raw_fallback`` is true. Sidecars are always
    included so downloaded shards remain valid BIDS-MEG inputs.
    """
    if prefer not in PREFERENCE_GROUPS:
        raise ValueError(f"prefer must be one of {sorted(PREFERENCE_GROUPS)}, got {prefer!r}")
    files = [dict(file) for file in (record.get("files") or [])]
    sidecars = [file for file in files if file.get("kind") in SIDECAR_KINDS]
    preferred_kinds = set(PREFERENCE_GROUPS[prefer])
    selected = [file for file in files if file.get("kind") in preferred_kinds]
    if not selected:
        fallback_kinds = {"preproc": ("raw_meg", "emptyroom_meg"), "raw": ()}[prefer]
        if include_raw_fallback or prefer == "raw":
            selected = [
                file
                for file in files
                if file.get("kind") in (fallback_kinds or ("raw_meg", "emptyroom_meg"))
            ]
    selected = selected + [file for file in sidecars if file not in selected]
    selected.sort(key=lambda file: str(file.get("path") or ""))
    if max_files_per_dataset is not None:
        selected = selected[:max_files_per_dataset]
    return selected


def iter_input_entries(
    records: Iterable[Mapping[str, Any]],
    *,
    prefer: str = "preproc",
    include_raw_fallback: bool = True,
    max_files_per_dataset: int | None = None,
    opm_only: bool = False,
) -> Iterable[dict[str, Any]]:
    """Yield normalized input entries with dataset provenance.

    ``opm_only`` restricts entries to records flagged ``likely_opm`` — the
    project scope is OPM-MEG only.
    """
    for record in records:
        if opm_only and not record.get("likely_opm"):
            continue
        for file in select_input_files(
            record,
            prefer=prefer,
            include_raw_fallback=include_raw_fallback,
            max_files_per_dataset=max_files_per_dataset,
        ):
            entities = dict(file.get("entities") or {})
            yield {
                "dataset_id": record.get("dataset_id"),
                "snapshot_tag": record.get("snapshot_tag"),
                "dataset_name": record.get("name"),
                "path": file.get("path"),
                "size": int(file.get("size") or 0),
                "url": (file.get("urls") or [None])[0],
                "kind": file.get("kind"),
                "subject": entities.get("subject"),
                "session": entities.get("session"),
                "task": entities.get("task"),
                "run": entities.get("run"),
                "space": entities.get("space"),
            }


def build_shards(
    records: Iterable[Mapping[str, Any]],
    *,
    shard_bytes: int,
    prefer: str = "preproc",
    include_raw_fallback: bool = True,
    max_files_per_dataset: int | None = None,
    opm_only: bool = False,
) -> dict[str, Any]:
    """Greedily pack input entries into deterministic size-bounded shards."""
    if shard_bytes <= 0:
        raise ValueError("shard_bytes must be positive")
    entries = list(
        iter_input_entries(
            records,
            prefer=prefer,
            include_raw_fallback=include_raw_fallback,
            max_files_per_dataset=max_files_per_dataset,
            opm_only=opm_only,
        )
    )
    entries.sort(
        key=lambda entry: (
            str(entry.get("dataset_id") or ""),
            str(entry.get("path") or ""),
        )
    )
    shards: list[list[dict[str, Any]]] = [[]]
    sizes = [0]
    for entry in entries:
        if not entry.get("url"):
            continue
        size = int(entry.get("size") or 0)
        current = len(shards) - 1
        if shards[current] and sizes[current] + size > shard_bytes:
            shards.append([])
            sizes.append(0)
            current += 1
        shards[current].append(entry)
        sizes[current] += size
    if not shards[0]:
        shards = []
        sizes = []
    return {
        "version": 1,
        "shard_bytes": shard_bytes,
        "preferred_input": prefer,
        "include_raw_fallback": include_raw_fallback,
        "shard_count": len(shards),
        "entry_count": sum(len(shard) for shard in shards),
        "total_bytes": sum(sizes),
        "shards": [
            {"index": index, "bytes": sizes[index], "entries": shard}
            for index, shard in enumerate(shards)
        ],
    }


def write_shards(plan: Mapping[str, Any], output: str | Path) -> Path:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def read_shards(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))
