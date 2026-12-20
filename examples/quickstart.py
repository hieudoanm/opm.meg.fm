"""Minimal end-to-end: fetch UCL -> preprocess -> train (xtiny, few steps)."""

import subprocess
import sys


def run(*args):
    print("+", " ".join(args), flush=True)
    subprocess.run([sys.executable, *args], check=True)


run("-m", "opm_meg_ai_fetch.cli", "fetch", "ucl_opm_auditory", "--yes")
run(
    "-m",
    "opm_meg_ai_set",
    "data/ucl_opm_auditory/extracted/auditory_OPM_stationary/sub-002/ses-001/meg",
    "data/ucl_opm_auditory/preprocessed/run-001",
    "--config",
    "packages/pipelines/opm.meg/opm-meg-ai-set/opm_meg_ai_set/configs/ucl_baseline.yaml",
)
run(
    "-m",
    "opm_meg_ai_train.training.pretrain",
    "--config",
    "packages/pipelines/opm.meg/configs/training/masked_reconstruction.yaml",
    "--recording",
    "data/ucl_opm_auditory/preprocessed/run-001",
    "--out",
    "runs/exp-quickstart",
)
