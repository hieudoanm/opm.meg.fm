"""Prepare MEG recordings into ``signals.zarr`` + ``meta.json`` training tensors.

Preprocessing itself is delegated to ``opm_meg_ai_set.pipeline.run_pipeline`` (MNE-based:
ingest, QC, optional denoising, filter/notch/resample, robust scaling). This module only
handles shard bookkeeping, output layout, and provenance.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from pathlib import Path, PurePosixPath
from typing import Any

LOGGER = logging.getLogger(__name__)

RECORDING_KINDS = ("raw_meg", "preproc_meg")
SKIP_KINDS = ("emptyroom_meg",)  # noise calibrations are audit data, not participant signals


def preprocess_entry(
    source: str | Path,
    output_dir: str | Path,
    *,
    config: Any | None = None,
    config_path: str | Path | None = None,
) -> dict[str, Any] | None:
    """Run the opm_meg_ai_set pipeline on one recording.

    Returns a small result dict, or None when the output already exists and is complete.
    """
    from opm_meg_ai_set.config import PreprocessConfig
    from opm_meg_ai_set.pipeline import run_pipeline

    output_dir = Path(output_dir)
    marker = output_dir / "signals.zarr"
    if marker.exists() and (output_dir / "meta.json").exists():
        LOGGER.info("skipping %s: tensors already exist", output_dir)
        return None
    if config is None:
        config = PreprocessConfig.from_yaml(config_path) if config_path else PreprocessConfig()
    result = run_pipeline(source, output_dir, config)
    return {"source": str(source), "output_dir": str(output_dir), **result}


def recording_output_dir(
    output_root: str | Path,
    entry: Mapping[str, Any],
    *,
    mirror_bids: bool = True,
) -> Path:
    """Deterministic tensor directory for one shard entry.

    With ``mirror_bids`` the BIDS parent path (``sub-*/ses-*/meg/run-*``) is preserved under
    ``<output_root>/<dataset_id>/<snapshot_tag>/`` so recordings cannot collide.
    """
    root = Path(output_root) / str(entry.get("dataset_id") or "unknown")
    tag = str(entry.get("snapshot_tag") or "unknown")
    rel_parent = PurePosixPath(str(entry.get("path") or ".")).parent
    if mirror_bids:
        return root / tag / Path(*rel_parent.parts) / _stem(entry)
    return root / tag / _stem(entry)


def _stem(entry: Mapping[str, Any]) -> str:
    name = PurePosixPath(str(entry.get("path") or "recording")).name
    for suffix in (".fif", ".con", ".dat", ".bdf", ".vhdr", ".bin", ".fdt", ".set", ".ds"):
        if name.lower().endswith(suffix):
            name = name[: -len(suffix)]
            break
    return name or "recording"


def _container_path(path: str) -> str:
    """Return the recording path to open: the file itself, or its ``*.ds`` container dir."""
    parts = PurePosixPath(path).parts
    for index, part in enumerate(parts):
        if part.lower().endswith(".ds"):
            return str(PurePosixPath(*parts[: index + 1]))
    return path


def tensorize_entries(
    entries: list[Mapping[str, Any]],
    input_root: str | Path,
    output_dir: str | Path,
    *,
    config: Any | None = None,
    config_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Preprocess already-downloaded shard entries into tensor directories.

    Entries that share a container (e.g. files inside a CTF ``*_meg.ds`` directory) are
    preprocessed once, using the container path as the MNE input.
    """
    from .download import safe_destination

    results: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()
    for entry in entries:
        kind = str(entry.get("kind") or "")
        if kind in SKIP_KINDS:
            LOGGER.info(
                "skipping %s %s: empty-room noise calibration",
                entry.get("dataset_id"),
                entry.get("path"),
            )
            continue
        if kind and kind not in RECORDING_KINDS:
            continue  # sidecars are context for read_raw_bids, not recordings
        dataset_id = str(entry.get("dataset_id"))
        snapshot_tag = None if entry.get("snapshot_tag") is None else str(entry.get("snapshot_tag"))
        container = _container_path(str(entry.get("path") or ""))
        key = (dataset_id, snapshot_tag or "", container)
        if key in seen:
            continue
        seen.add(key)
        source = safe_destination(input_root, dataset_id, snapshot_tag, container)
        fake_entry = {**entry, "path": container}
        destination = recording_output_dir(output_dir, fake_entry)
        provenance = {
            key_: entry.get(key_)
            for key_ in (
                "dataset_id",
                "snapshot_tag",
                "dataset_name",
                "subject",
                "session",
                "task",
                "run",
                "kind",
            )
        }
        result = preprocess_entry(source, destination, config=config, config_path=config_path)
        if result is not None:
            result["provenance"] = provenance
            results.append(result)
    return results


def tensorize_directory(
    input_root: str | Path,
    output_dir: str | Path,
    *,
    config: Any | None = None,
    config_path: str | Path | None = None,
    participant_label: str | None = None,
) -> list[dict[str, Any]]:
    """Preprocess every MEG recording below a local directory.

    Relative parent directories are preserved under ``output_dir``. Intended for local dataset
    trees (e.g. production downloads) rather than OpenNeuro snapshot shards.
    """
    from ..openneuro.files import classify_path

    input_root = Path(input_root)
    output_dir = Path(output_dir)
    results: list[dict[str, Any]] = []
    seen: set[str] = set()
    for source in sorted(input_root.rglob("*")):
        relative = source.relative_to(input_root)
        kind = classify_path(str(relative))
        if kind not in RECORDING_KINDS:
            continue
        if participant_label and f"sub-{participant_label}" not in relative.parts:
            continue
        container = _container_path(str(relative))
        container_path = input_root / Path(*PurePosixPath(container).parts)
        if container in seen or not container_path.exists():
            continue
        seen.add(container)
        destination = (
            output_dir / Path(*PurePosixPath(container).parent.parts) / _stem({"path": container})
        )
        result = preprocess_entry(
            container_path, destination, config=config, config_path=config_path
        )
        if result is not None:
            result["local_relative_path"] = container
            results.append(result)
    return results
