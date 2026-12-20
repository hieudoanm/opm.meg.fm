"""Utilities for reproducible training launches."""

from __future__ import annotations

import shlex
from pathlib import Path


def train_command(
    *,
    config: str | Path,
    data_config: str | Path | None = None,
    recording: str | Path | None = None,
    output_root: str | Path,
    steps: int | None = None,
    nproc_per_node: int = 1,
    extra_args: list[str] | None = None,
) -> str:
    """Render the torchrun command used by the production training workflow."""
    args = [
        "torchrun",
        "--standalone",
        f"--nproc_per_node={nproc_per_node}",
        "-m",
        "opm_meg_ai_train.training.pretrain",
        "--config",
        str(config),
        "--out",
        str(Path(output_root)),
    ]
    if data_config is not None:
        args += ["--data-config", str(data_config)]
    if recording is not None:
        args += ["--recording", str(recording)]
    if steps is not None:
        args += ["--steps", str(steps)]
    args += list(extra_args or [])
    return " ".join(shlex.quote(arg) for arg in args)
