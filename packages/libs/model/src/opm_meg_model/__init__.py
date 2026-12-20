"""opm_meg_model — OPM-MEG foundation model inference.

Load checkpoints, encode preprocessed OPM-MEG recordings, extract
embeddings. CPU and GPU. No training dependencies.
"""

from .inference import (
    EmbeddingOutputs,
    ModelInfo,
    OPMModel,
    load_model,
    load_processor,
)

__all__ = [
    "OPMModel",
    "ModelInfo",
    "EmbeddingOutputs",
    "load_model",
    "load_processor",
]
