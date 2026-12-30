# scripts

Helper scripts for `opm.meg.fm`. Run from the repository root unless noted otherwise.

## `ci.sh`

Trigger the `ci.yml` GitHub Actions workflow locally via `trigger-workflow.sh`.

## `openneuro-dataset-ids.sh`

List the OpenNeuro MEG dataset IDs recorded in the catalog config.

## `pipeline/`

Directory — 5 entries: 01-openneuro-meg-catalog.sh, 02-openneuro-production.sh, 03-meg-targeted-preprocess.sh, 04-preprocess-meg.sh, 05-train-foundation.sh.

## `trigger-workflow.sh`

Usage: `trigger-workflow.sh <workflow-file> [key=value ...] [--repo owner/repo] [--ref branch] [--watch] [--dry-run]`.

## `update-openneuro-registry.sh`

Regenerate the OpenNeuro MEG dataset registry (`openneuro_meg.yaml`) via the pipeline package.
