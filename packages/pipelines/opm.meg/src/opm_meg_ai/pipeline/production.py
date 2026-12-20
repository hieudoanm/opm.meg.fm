"""Production orchestration for complete-BIDS MEG preprocessing.

Downloads each OpenNeuro snapshot in full (recordings + sidecars + derivatives context), then
runs ``opm_meg_ai_set`` on every MEG recording. No external neuroimaging pipeline (à la
fMRIPrep) is required: MNE handles FIF/CTF/BTi/etc. natively.
"""

from __future__ import annotations

import logging
from pathlib import Path, PurePosixPath
from typing import Any

from .download import download_complete_dataset

LOGGER = logging.getLogger(__name__)
# Participant recordings only; empty-room noise calibrations stay in the catalogue for audit.
_PARTICIPANT_KINDS = {"raw_meg", "preproc_meg"}


def latest_snapshot_tag(client: Any, dataset_id: str) -> str:
    """Resolve the latest visible snapshot tag of a dataset."""
    node = client.dataset(dataset_id)
    tag = ((node or {}).get("latestSnapshot") or {}).get("tag")
    if not tag:
        raise ValueError(f"no visible snapshot for {dataset_id}")
    return str(tag)


def meg_recording_paths(payloads: list[dict[str, Any]]) -> list[str]:
    """Classified participant-recording paths (raw + preprocessed) in one snapshot."""
    from ..openneuro.files import classify_path

    paths: list[str] = []
    for payload in payloads:
        if payload.get("directory"):
            continue
        path = str(payload.get("filename") or "")
        if classify_path(path) in _PARTICIPANT_KINDS:
            paths.append(path)
    return sorted(set(paths))


def process_dataset_meg(
    client: Any,
    dataset_id: str,
    *,
    storage_root: str | Path,
    config_path: str | Path | None = None,
    config: Any | None = None,
    download_workers: int = 4,
    participant_label: str | None = None,
    skip_existing: bool = True,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Download, preprocess, and tensorize one dataset.

    This function is intentionally explicit and production-oriented. ``dry_run`` returns the
    paths and planned recordings without downloading data or running MNE.
    """
    from .preprocess import _container_path, preprocess_entry

    root = Path(storage_root)
    tag = latest_snapshot_tag(client, dataset_id)
    bids_dir = root / "bids" / dataset_id
    tensor_dir = root / "tensors" / "meg" / dataset_id
    payloads = client.snapshot_files(dataset_id, tag)
    recordings = meg_recording_paths(payloads)
    if participant_label:
        recordings = [p for p in recordings if f"sub-{participant_label}" in PurePosixPath(p).parts]
    result: dict[str, Any] = {
        "dataset_id": dataset_id,
        "snapshot_tag": tag,
        "bids_dir": str(bids_dir),
        "tensor_dir": str(tensor_dir),
        "recordings": recordings,
        "status": "planned",
    }
    existing = list(tensor_dir.rglob("meta.json")) if tensor_dir.exists() else []
    if (
        skip_existing
        and recordings
        and len(existing) >= len({_container_path(p) for p in recordings})
    ):
        result.update(status="skipped-existing", tensor_runs=len(existing))
        return result
    if dry_run:
        return result

    bids_dir.mkdir(parents=True, exist_ok=True)
    downloaded = download_complete_dataset(
        client, dataset_id, tag, bids_dir, workers=download_workers
    )
    LOGGER.info("%s: downloaded %d files; starting MEG preprocessing", dataset_id, len(downloaded))

    containers = sorted({_container_path(path) for path in recordings})
    outputs: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    for container in containers:
        source = bids_dir / Path(*PurePosixPath(container).parts)
        if not source.exists():
            failures.append({"recording": container, "error": "missing after download"})
            continue
        container_name = PurePosixPath(container).name
        if container_name.endswith(".ds"):
            container_name = container_name[: -len(".ds")]
        destination = tensor_dir / Path(*PurePosixPath(container).parent.parts) / container_name
        try:
            outcome = preprocess_entry(source, destination, config=config, config_path=config_path)
            if outcome is not None:
                outputs.append(outcome)
        except Exception as exc:  # per-recording failure must not stop the dataset
            LOGGER.exception("%s: preprocessing failed for %s", dataset_id, container)
            failures.append({"recording": container, "error": f"{type(exc).__name__}: {exc}"})
    result.update(
        status="completed" if not failures else "partial",
        downloaded_files=len(downloaded),
        tensor_runs=len(outputs),
        failures=failures,
    )
    return result


def process_datasets(
    client: Any,
    dataset_ids: list[str],
    **kwargs: Any,
) -> list[dict[str, Any]]:
    """Process datasets sequentially within one production runner job."""
    results = []
    for dataset_id in dataset_ids:
        try:
            results.append(process_dataset_meg(client, dataset_id, **kwargs))
        except Exception as exc:
            LOGGER.exception("%s: production preprocessing failed", dataset_id)
            results.append(
                {
                    "dataset_id": dataset_id,
                    "status": "failed",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
    return results
