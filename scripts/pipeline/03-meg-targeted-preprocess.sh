#!/usr/bin/env bash
set -euo pipefail
exec "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../trigger-workflow.sh" 03-meg-targeted-preprocess.yml "$@"
