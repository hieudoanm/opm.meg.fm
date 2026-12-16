"""Build a MEG-centred catalogue of public OpenNeuro datasets."""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from .client import OpenNeuroClient
from .files import OpenNeuroFile, inventory, parse_files

LOGGER = logging.getLogger(__name__)
_OPM_HINT_RE = re.compile(r"opm|optically[- ]pumped", re.IGNORECASE)
_RECORDING_KINDS = ("preproc_meg", "raw_meg", "emptyroom_meg")
_SIDECAR_KINDS = ("meg_channels", "meg_events", "meg_coordsystem", "meg_scans", "meg_metadata")


def _summary_value(summary: Mapping[str, Any] | None, key: str, default: Any = None) -> Any:
    if not summary:
        return default
    return summary.get(key, default)


def _likely_opm(node: Mapping[str, Any], files: Iterable[OpenNeuroFile]) -> bool:
    """Heuristic OPM-MEG flag: dataset name or file paths mention OPM."""
    name = str(node.get("name") or "")
    if _OPM_HINT_RE.search(name):
        return True
    return any(_OPM_HINT_RE.search(file.path) for file in files)


def dataset_record(
    client: OpenNeuroClient,
    node: Mapping[str, Any],
    *,
    include_files: bool = True,
    include_urls: bool = True,
) -> dict[str, Any]:
    """Build one serializable catalogue record from a dataset node.

    File-tree failures are represented in the record instead of stopping the whole corpus scan;
    the summary output exposes them under ``errors`` so they can be retried.
    """
    snapshot = node.get("latestSnapshot") or {}
    summary = snapshot.get("summary") or {}
    dataset_id = str(node.get("id") or "")
    tag = snapshot.get("tag")
    files: list[OpenNeuroFile] = []
    error: str | None = None
    if include_files and dataset_id and tag:
        try:
            files = parse_files(client.snapshot_files(dataset_id, str(tag)))
        except Exception as exc:  # deliberately recorded per-dataset
            error = f"{type(exc).__name__}: {exc}"
            LOGGER.warning("%s@%s: file inventory failed: %s", dataset_id, tag, exc)
    inv = inventory(files)
    subjects = _summary_value(summary, "subjects", []) or []
    has_meg = any(int(inv["counts"].get(kind, 0)) for kind in _RECORDING_KINDS)
    has_preproc = int(inv["counts"].get("preproc_meg", 0)) > 0
    has_sidecars = any(int(inv["counts"].get(kind, 0)) for kind in _SIDECAR_KINDS)
    record = {
        "dataset_id": dataset_id,
        "name": node.get("name"),
        "created": node.get("created"),
        "public": node.get("public"),
        "modalities": (node.get("metadata") or {}).get("modalities")
        or _summary_value(summary, "modalities", [])
        or [],
        "snapshot_tag": tag,
        "snapshot": {
            "subjects": subjects,
            "subject_count": len(subjects),
            "sessions": _summary_value(summary, "sessions", []) or [],
            "tasks": _summary_value(summary, "tasks", []) or [],
            "total_files": _summary_value(summary, "totalFiles"),
            "total_bytes": _summary_value(summary, "size"),
        },
        "meg_inventory": inv,
        "has_meg": has_meg,
        "has_preproc_meg": has_preproc,
        "has_meg_sidecars": has_sidecars,
        "likely_opm": _likely_opm(node, files),
        "files": [file.to_dict(include_urls=include_urls) for file in files],
    }
    if error:
        record["error"] = error
    return record


def catalog_datasets(
    client: OpenNeuroClient | None = None,
    *,
    modality: str = "MEG",
    page_size: int = 25,
    max_datasets: int | None = None,
    dataset_ids: Sequence[str] | None = None,
    include_files: bool = True,
    include_urls: bool = True,
    workers: int = 4,
) -> list[dict[str, Any]]:
    """Catalogue all requested datasets.

    ``dataset_ids`` bypasses pagination and is useful for workflow smoke tests. Otherwise every
    dataset exposed by the modality query is scanned. File-tree retrieval is concurrent; the API
    itself remains the rate-limiting dependency, so the default worker count is intentionally low.
    """
    client = client or OpenNeuroClient()
    if dataset_ids:
        nodes = [node for dataset_id in dataset_ids if (node := client.dataset(dataset_id))]
        if max_datasets is not None:
            nodes = nodes[:max_datasets]
    else:
        nodes = list(
            client.datasets(modality=modality, page_size=page_size, max_datasets=max_datasets)
        )
    LOGGER.info("cataloguing %d dataset nodes", len(nodes))
    records: list[dict[str, Any]] = []
    if workers <= 1 or len(nodes) <= 1:
        return [
            dataset_record(client, node, include_files=include_files, include_urls=include_urls)
            for node in nodes
        ]
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(
                dataset_record,
                client,
                node,
                include_files=include_files,
                include_urls=include_urls,
            ): str(node.get("id") or index)
            for index, node in enumerate(nodes)
        }
        for future in as_completed(futures):
            try:
                records.append(future.result())
            except Exception as exc:
                dataset = futures[future]
                LOGGER.exception("dataset %s failed", dataset)
                records.append({"dataset_id": dataset, "error": f"{type(exc).__name__}: {exc}"})
    records.sort(key=lambda record: str(record.get("dataset_id") or ""))
    return records


def write_catalog(records: Iterable[Mapping[str, Any]], output: str | Path) -> Path:
    """Write newline-delimited JSON and a companion aggregate summary."""
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(records)
    with path.open("w", encoding="utf-8") as stream:
        for record in rows:
            stream.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
    summary = summarize_records(rows)
    summary_path = path.with_suffix(path.suffix + ".summary.json")
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def read_catalog(path: str | Path) -> list[dict[str, Any]]:
    """Read a newline-delimited JSON catalogue."""
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def summarize_records(records: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Aggregate dataset, participant, input-file, and byte counts."""
    rows = list(records)
    meg = [row for row in rows if row.get("has_meg")]
    opm = [row for row in meg if row.get("likely_opm")]
    errors = [row for row in rows if row.get("error")]
    total_subjects = sum(
        int(((row.get("snapshot") or {}).get("subject_count")) or 0) for row in meg
    )
    inventory_counts: dict[str, int] = {}
    inventory_bytes: dict[str, int] = {}
    for row in meg:
        inv = row.get("meg_inventory") or {}
        for kind, count in (inv.get("counts") or {}).items():
            inventory_counts[kind] = inventory_counts.get(kind, 0) + int(count)
        for kind, size in (inv.get("bytes") or {}).items():
            inventory_bytes[kind] = inventory_bytes.get(kind, 0) + int(size)
    return {
        "dataset_count": len(rows),
        "meg_dataset_count": len(meg),
        "opm_likely_dataset_count": len(opm),
        "subject_count_in_meg_datasets": total_subjects,
        "meg_file_counts": inventory_counts,
        "meg_file_bytes": inventory_bytes,
        "error_count": len(errors),
        "errors": [
            {"dataset_id": row.get("dataset_id"), "error": row.get("error")} for row in errors
        ],
    }


def datasets_needing_preprocessing(
    records: Iterable[Mapping[str, Any]],
    *,
    include_existing_preproc: bool = False,
    opm_only: bool = False,
) -> list[str]:
    """Dataset IDs with raw/empty-room MEG recordings.

    These are the datasets that flow through the production preprocessing path
    (``opm_meg_ai_set``). Datasets with catalogue errors are excluded so they can be rescanned
    instead of silently pretraining from an incomplete inventory. ``opm_only``
    restricts selection to records flagged ``likely_opm``.
    """
    selected: list[str] = []
    for record in records:
        if record.get("error"):
            continue
        if opm_only and not record.get("likely_opm"):
            continue
        inv = record.get("meg_inventory") or {}
        counts = inv.get("counts") or {}
        has_raw = int(counts.get("raw_meg") or 0) > 0
        has_preproc = int(counts.get("preproc_meg") or 0) > 0
        if has_raw and (include_existing_preproc or not has_preproc):
            selected.append(str(record.get("dataset_id")))
    return sorted(dataset_id for dataset_id in selected if dataset_id and dataset_id != "None")
