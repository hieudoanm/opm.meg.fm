#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: trigger-workflow.sh <workflow-file> [key=value ...] [--repo owner/repo] [--ref branch] [--watch] [--dry-run]

Examples:
  trigger-workflow.sh pipeline-mendeley.yml --watch
  trigger-workflow.sh ci.yml
USAGE
}

if [[ $# -lt 1 ]]; then
  usage >&2
  exit 2
fi

workflow="$1"
shift

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "$script_dir/.." && pwd)"
detected_ref="$(git -C "$repo_root" branch --show-current 2>/dev/null || true)"
repo="${OPM_MEG_AI_REPO:-hieudoanm/opm.meg.fm}"
ref="${OPM_MEG_AI_REF:-${detected_ref:-master}}"
watch=false
dry_run=false
fields=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo)
      [[ $# -ge 2 ]] || { echo "--repo requires a value" >&2; exit 2; }
      repo="$2"
      shift 2
      ;;
    --repo=*)
      repo="${1#--repo=}"
      shift
      ;;
    --ref)
      [[ $# -ge 2 ]] || { echo "--ref requires a value" >&2; exit 2; }
      ref="$2"
      shift 2
      ;;
    --ref=*)
      ref="${1#--ref=}"
      shift
      ;;
    --watch)
      watch=true
      shift
      ;;
    --dry-run)
      dry_run=true
      shift
      ;;
    -f|--field)
      [[ $# -ge 2 && "$2" == *=* ]] || { echo "$1 requires a key=value value" >&2; exit 2; }
      fields+=(-f "$2")
      shift 2
      ;;
    *=*)
      fields+=(-f "$1")
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

command -v gh >/dev/null 2>&1 || {
  echo "GitHub CLI (gh) is required. Install it and run: gh auth login" >&2
  exit 127
}

cmd=(gh workflow run "$workflow" --repo "$repo" --ref "$ref")
if [[ ${#fields[@]} -gt 0 ]]; then
  cmd+=("${fields[@]}")
fi

if [[ "$dry_run" == true ]]; then
  printf 'Dry run:'
  printf ' %q' "${cmd[@]}"
  printf '\n'
  exit 0
fi

"${cmd[@]}"
printf 'Triggered %s for %s on ref %s\n' "$workflow" "$repo" "$ref"

if [[ "$watch" == true ]]; then
  sleep 5
  run_id="$(gh run list --repo "$repo" --workflow "$workflow" --branch "$ref" --limit 1 --json databaseId --jq '.[0].databaseId // empty')"
  if [[ -z "$run_id" ]]; then
    echo "Could not find the dispatched run yet; use: gh run list --repo $repo --workflow $workflow" >&2
    exit 1
  fi
  gh run view "$run_id" --repo "$repo" --json url --jq .url
  gh run watch "$run_id" --repo "$repo" --interval 10 --exit-status
fi
