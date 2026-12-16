"""Synthetic preprocessed-run generator for smoke tests and CI."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def write_smoke_recording(
    output_dir: str | Path,
    *,
    n_channels: int = 8,
    seconds: float = 48.0,
    sfreq: float = 200.0,
    seed: int = 0,
) -> Path:
    """Write a minimal ``signals.zarr`` + ``meta.json`` run consumable by pretrain.

    The signal is band-limited noise — enough to exercise tokenization, masking, and the
    optimizer without any real MEG data.
    """
    import zarr

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    n_times = int(seconds * sfreq)
    t = np.arange(n_times) / sfreq
    data = np.stack(
        [
            0.5 * np.sin(2 * np.pi * (2 + i) * t) + 0.2 * rng.standard_normal(n_times)
            for i in range(n_channels)
        ]
    ).astype(np.float32)

    group = zarr.open_group(str(output_dir / "signals.zarr"), mode="w")
    arr = group.create_array("data", data=data, chunks=(min(256, n_channels), 4096))
    arr.attrs["sfreq"] = sfreq

    axes = ["x", "y", "z"]
    meta = {
        "sfreq": sfreq,
        "output_sfreq": sfreq,
        "n_output_channels": n_channels,
        "channels": [
            {"name": f"MEG{i + 1:03d}", "type": "mag", "measurement_axis": axes[i % 3]}
            for i in range(n_channels)
        ],
        "windows": {
            "window_s": 8.0,
            "patch_s": 0.5,
            "samples_per_window": int(8.0 * sfreq),
            "samples_per_patch": int(0.5 * sfreq),
            "n_windows": n_times // int(8.0 * sfreq),
            "n_times": n_times,
        },
        "ids": {"participant_id": "smoke", "session_id": None, "study_id": None, "run_id": None},
        "provenance": [{"step": "smoke", "params": {"seed": seed}}],
        "synthetic": True,
    }
    (output_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return output_dir
