SHELL := /bin/bash
.DEFAULT_GOAL := help

STEP := $(firstword $(filter 1 2 3 4 5,$(MAKECMDGOALS)))

WATCH ?= 0
DRY_RUN ?= 0
EXTRA_INPUTS ?=

RUN_FLAGS :=
ifneq ($(filter 1 true yes,$(WATCH)),)
RUN_FLAGS += --watch
endif
ifneq ($(filter 1 true yes,$(DRY_RUN)),)
RUN_FLAGS += --dry-run
endif

# Shared workflow inputs. Override on the command line, for example:
# make run 3 DATASET_IDS=ds005107 DRY_RUN=1
REGISTRY_DATASET_IDS := $(shell scripts/openneuro-dataset-ids.sh)
DATASET_IDS ?= $(REGISTRY_DATASET_IDS)
CATALOG_RUN_ID ?=
STORAGE_ROOT ?= /mnt/opm-meg-fm
CONFIG ?= configs/preprocess/meg_baseline.yaml
TRAIN_CONFIG ?= configs/training/openneuro_foundation.yaml

# Step 1: OpenNeuro catalogue
CATALOG_DATASET_IDS ?= $(DATASET_IDS)
CATALOG_MAX_DATASETS ?=
CATALOG_WORKERS ?= 4
CATALOG_SHARD_GB ?= 25

# Step 2: corpus-scale production preprocessing
PRODUCTION_MAX_DATASETS ?=
DATASETS_PER_JOB ?= 1
DOWNLOAD_WORKERS ?= 4
PARTICIPANT_LABEL ?=
SKIP_EXISTING ?= true

# Step 3: targeted MEG preprocessing
TARGETED_SKIP_EXISTING ?= false

# Step 4: shard preprocessing
PREPROCESS_MODE ?= smoke
MAX_FILES_PER_DATASET ?=
PREPROCESS_SHARD_GB ?= 5

# Step 5: model training
TRAIN_MODE ?= smoke
DATA_ROOT ?= $(STORAGE_ROOT)/tensors/meg
OUTPUT_ROOT ?= $(STORAGE_ROOT)/runs
STEPS ?= 20000
NPROC_PER_NODE ?= 1

.PHONY: help run lint test verify 1 2 3 4 5

help:
	@echo 'Usage:'
	@echo '  make run 1    trigger 01-openneuro-meg-catalog.yml'
	@echo '  make run 2    trigger 02-openneuro-production.yml'
	@echo '  make run 3    trigger 03-meg-targeted-preprocess.yml'
	@echo '  make run 4    trigger 04-preprocess-meg.yml'
	@echo '  make run 5    trigger 05-train-foundation.yml'
	@echo ''
	@echo 'Preview without dispatching:'
	@echo '  make run 1 DRY_RUN=1'
	@echo ''
	@echo 'Watch the dispatched run:'
	@echo '  make run 1 WATCH=1'
	@echo ''
	@echo 'Override workflow inputs with make variables or EXTRA_INPUTS:'
	@echo '  make run 3 DATASET_IDS=ds005107 PARTICIPANT_LABEL=23 DRY_RUN=1'
	@echo "  make run 4 PREPROCESS_MODE=production EXTRA_INPUTS='max_files_per_dataset=2'"
	@echo ''
	@echo 'Local checks (no GitHub Actions):'
	@echo '  make lint test verify'

run:
	@if [[ -z "$(STEP)" ]]; then \
		echo "Usage: make run <1|2|3|4|5> [VARIABLE=value ...]" >&2; \
		exit 2; \
	fi; \
	case "$(STEP)" in \
		1) scripts/pipeline/01-openneuro-meg-catalog.sh \
			"max_datasets=$(CATALOG_MAX_DATASETS)" \
			"dataset_ids=$(CATALOG_DATASET_IDS)" \
			"workers=$(CATALOG_WORKERS)" \
			"shard_gb=$(CATALOG_SHARD_GB)" \
			$(EXTRA_INPUTS) $(RUN_FLAGS) ;; \
		2) scripts/pipeline/02-openneuro-production.sh \
			"catalog_run_id=$(CATALOG_RUN_ID)" \
			"dataset_ids=$(DATASET_IDS)" \
			"max_datasets=$(PRODUCTION_MAX_DATASETS)" \
			"datasets_per_job=$(DATASETS_PER_JOB)" \
			"config=$(CONFIG)" \
			"storage_root=$(STORAGE_ROOT)" \
			"download_workers=$(DOWNLOAD_WORKERS)" \
			"participant_label=$(PARTICIPANT_LABEL)" \
			"skip_existing=$(SKIP_EXISTING)" \
			$(EXTRA_INPUTS) $(RUN_FLAGS) ;; \
		3) scripts/pipeline/03-meg-targeted-preprocess.sh \
			"dataset_ids=$(DATASET_IDS)" \
			"participant_label=$(PARTICIPANT_LABEL)" \
			"config=$(CONFIG)" \
			"storage_root=$(STORAGE_ROOT)" \
			"download_workers=$(DOWNLOAD_WORKERS)" \
			"skip_existing=$(TARGETED_SKIP_EXISTING)" \
			$(EXTRA_INPUTS) $(RUN_FLAGS) ;; \
		4) scripts/pipeline/04-preprocess-meg.sh \
			"mode=$(PREPROCESS_MODE)" \
			"dataset_ids=$(DATASET_IDS)" \
			"catalog_run_id=$(CATALOG_RUN_ID)" \
			"max_files_per_dataset=$(MAX_FILES_PER_DATASET)" \
			"shard_gb=$(PREPROCESS_SHARD_GB)" \
			"config=$(CONFIG)" \
			"storage_root=$(STORAGE_ROOT)" \
			$(EXTRA_INPUTS) $(RUN_FLAGS) ;; \
		5) scripts/pipeline/05-train-foundation.sh \
			"mode=$(TRAIN_MODE)" \
			"data_root=$(DATA_ROOT)" \
			"output_root=$(OUTPUT_ROOT)" \
			"steps=$(STEPS)" \
			"nproc_per_node=$(NPROC_PER_NODE)" \
			"config=$(TRAIN_CONFIG)" \
			$(EXTRA_INPUTS) $(RUN_FLAGS) ;; \
	esac

lint:
	uv run --no-sync --project packages/pipelines/opm.meg ruff check packages/pipelines/opm.meg/src packages/pipelines/opm.meg/tests
	uv run --no-sync --project packages/pipelines/opm.meg ruff format --check packages/pipelines/opm.meg/src packages/pipelines/opm.meg/tests

test:
	uv run --no-sync --project packages/pipelines/opm.meg pytest packages/pipelines/opm.meg/tests -q

verify: lint test

1 2 3 4 5:
	@:
