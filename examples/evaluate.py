"""Evaluate a trained checkpoint with the classical-PSD baseline."""

import subprocess
import sys

subprocess.run([sys.executable, "-m", "opm_meg_ai_bench.run_benchmark", "--help"], check=False)
