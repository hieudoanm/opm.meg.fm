#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "$script_dir/.." && pwd)"

cd "$repo_root"
uv run --no-sync --project packages/pipeline python -m opm_meg_ai update-registry \
  --output packages/pipeline/configs/catalog/openneuro_meg.yaml \
  "$@"
