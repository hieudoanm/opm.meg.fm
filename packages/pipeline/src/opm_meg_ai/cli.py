"""Command line interface for catalogue, shard, download, preprocess, and train jobs."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from .openneuro.catalog import (
    catalog_datasets,
    dataset_record,
    datasets_needing_preprocessing,
    read_catalog,
    summarize_records,
    write_catalog,
)
from .openneuro.client import OpenNeuroClient
from .openneuro.registry import write_dataset_registry
from .pipeline.download import download_entries
from .pipeline.production import process_datasets
from .pipeline.shards import build_shards, read_shards, write_shards
from .pipeline.training import train_command

LOGGER = logging.getLogger(__name__)


def _csv(value: str | None) -> list[str] | None:
    if not value:
        return None
    return [part.strip() for part in value.split(",") if part.strip()]


def _client(args: argparse.Namespace) -> OpenNeuroClient:
    return OpenNeuroClient(endpoint=args.endpoint, timeout=args.timeout)


def command_catalog(args: argparse.Namespace) -> int:
    records = catalog_datasets(
        _client(args),
        modality=args.modality,
        page_size=args.page_size,
        max_datasets=args.max_datasets,
        dataset_ids=_csv(args.dataset_ids),
        include_files=args.include_files,
        workers=args.workers,
    )
    output = write_catalog(records, args.output)
    print(json.dumps(summarize_records(records), indent=2, sort_keys=True))
    print(f"catalogue: {output}", file=sys.stderr)
    return 0


def command_update_registry(args: argparse.Namespace) -> int:
    records = catalog_datasets(
        _client(args),
        modality=args.modality,
        page_size=args.page_size,
        max_datasets=args.max_datasets,
        dataset_ids=_csv(args.dataset_ids),
        include_files=True,
        include_urls=False,
        workers=args.workers,
    )
    output, registry_count = write_dataset_registry(
        records,
        args.output,
        endpoint=args.endpoint,
        modality=args.modality,
        page_size=args.page_size,
        workers=args.workers,
    )
    summary = summarize_records(records)
    summary["registry_dataset_count"] = registry_count
    print(json.dumps(summary, indent=2, sort_keys=True))
    print(f"dataset registry: {output}", file=sys.stderr)
    return 0


def command_inspect_dataset(args: argparse.Namespace) -> int:
    client = _client(args)
    node = client.dataset(args.dataset_id)
    if node is None:
        raise SystemExit(f"dataset not found or not visible: {args.dataset_id}")
    record = dataset_record(client, node, include_files=True)
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


def command_summarize(args: argparse.Namespace) -> int:
    print(json.dumps(summarize_records(read_catalog(args.catalog)), indent=2, sort_keys=True))
    return 0


def command_plan(args: argparse.Namespace) -> int:
    records = read_catalog(args.catalog)
    plan = build_shards(
        records,
        shard_bytes=int(args.shard_gb * 1e9),
        prefer=args.prefer,
        include_raw_fallback=args.include_raw_fallback,
        max_files_per_dataset=args.max_files_per_dataset,
        opm_only=args.opm_only,
    )
    output = write_shards(plan, args.output)
    print(
        json.dumps(
            {
                key: plan[key]
                for key in ("shard_count", "entry_count", "total_bytes", "preferred_input")
            },
            indent=2,
            sort_keys=True,
        )
    )
    print(f"shard plan: {output}", file=sys.stderr)
    return 0


def _selected_shard(args: argparse.Namespace) -> list[dict]:
    plan = read_shards(args.shards)
    shards = plan.get("shards") or []
    try:
        return list(shards[args.shard_index].get("entries") or [])
    except IndexError as exc:
        raise SystemExit(f"shard index {args.shard_index} outside {len(shards)} shards") from exc


def command_download(args: argparse.Namespace) -> int:
    entries = _selected_shard(args)
    paths = download_entries(entries, args.output_root, workers=args.workers)
    print(json.dumps({"downloaded": len(paths), "root": str(args.output_root)}, indent=2))
    return 0


def command_preprocess(args: argparse.Namespace) -> int:
    from .pipeline.preprocess import tensorize_entries

    entries = _selected_shard(args)
    results = tensorize_entries(
        entries,
        args.input_root,
        args.output_dir,
        config_path=args.config,
    )
    print(json.dumps({"tensor_runs": len(results), "output_dir": str(args.output_dir)}, indent=2))
    return 0


def command_select_production_datasets(args: argparse.Namespace) -> int:
    records = read_catalog(args.catalog)
    selected = datasets_needing_preprocessing(
        records,
        include_existing_preproc=args.include_existing_preproc,
        opm_only=args.opm_only,
    )
    if args.max_datasets is not None:
        selected = selected[: args.max_datasets]
    output = {"dataset_count": len(selected), "dataset_ids": selected}
    text = json.dumps(output, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


def command_production_preprocess(args: argparse.Namespace) -> int:
    dataset_ids = _csv(args.dataset_ids) or []
    if not dataset_ids:
        raise SystemExit("--dataset-ids is required")
    results = process_datasets(
        _client(args),
        dataset_ids,
        storage_root=args.storage_root,
        config_path=args.config,
        download_workers=args.download_workers,
        participant_label=args.participant_label,
        skip_existing=args.skip_existing,
        dry_run=args.dry_run,
    )
    print(json.dumps({"results": results}, indent=2, sort_keys=True))
    failures = [result for result in results if result.get("status") in {"failed", "partial"}]
    return 1 if failures else 0


def command_tensorize_directory(args: argparse.Namespace) -> int:
    from .pipeline.preprocess import tensorize_directory

    results = tensorize_directory(
        args.input_root,
        args.output_dir,
        config_path=args.config,
        participant_label=args.participant_label,
    )
    print(json.dumps({"tensor_runs": len(results), "output_dir": str(args.output_dir)}, indent=2))
    return 0


def command_build_data_config(args: argparse.Namespace) -> int:
    """Scan a tensor root for preprocessed runs and write a training data config."""
    tensor_root = Path(args.tensor_root)
    recordings = []
    for marker in sorted(tensor_root.rglob("signals.zarr")):
        run_dir = marker.parent
        if not (run_dir / "meta.json").exists():
            continue
        try:
            relative = run_dir.relative_to(tensor_root)
        except ValueError:
            continue
        study_id = relative.parts[0] if relative.parts else "unknown"
        recordings.append(
            {
                "path": str(run_dir),
                "study_id": study_id,
                "weight": 1.0,
            }
        )
    if not recordings:
        raise SystemExit(f"no preprocessed runs (signals.zarr + meta.json) under {tensor_root}")
    payload = {
        "recordings": recordings,
        "split": {"mode": "participant", "val_fraction": 0.2, "seed": 0},
        "sampling": {"strategy": "weighted"},
    }
    import yaml

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(yaml.safe_dump(payload, sort_keys=True), encoding="utf-8")
    print(json.dumps({"recordings": len(recordings), "output": str(output)}, indent=2))
    return 0


def command_make_smoke_recording(args: argparse.Namespace) -> int:
    from .pipeline.smoke import write_smoke_recording

    output = write_smoke_recording(args.output, seconds=args.seconds, seed=args.seed)
    print(json.dumps({"recording": str(output)}, indent=2))
    return 0


def command_train_command(args: argparse.Namespace) -> int:
    print(
        train_command(
            config=args.config,
            data_config=args.data_config,
            recording=args.recording,
            output_root=args.output_root,
            steps=args.steps,
            nproc_per_node=args.nproc_per_node,
            extra_args=args.extra_args,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="opm-meg-ai")
    parser.add_argument("--verbose", action="store_true", help="enable debug logging")
    parser.add_argument(
        "--endpoint",
        default="https://openneuro.org/crn/graphql",
        help="OpenNeuro GraphQL endpoint",
    )
    parser.add_argument("--timeout", type=float, default=60.0, help="network timeout in seconds")
    subparsers = parser.add_subparsers(dest="command", required=True)

    catalog = subparsers.add_parser("catalog", help="scan OpenNeuro and write a JSONL catalogue")
    catalog.add_argument("--output", type=Path, required=True)
    catalog.add_argument("--modality", default="MEG")
    catalog.add_argument("--page-size", type=int, default=25)
    catalog.add_argument("--max-datasets", type=int)
    catalog.add_argument("--dataset-ids", help="comma-separated IDs for a targeted scan")
    catalog.add_argument("--workers", type=int, default=4)
    catalog.add_argument("--include-files", action=argparse.BooleanOptionalAction, default=True)
    catalog.set_defaults(func=command_catalog)

    registry = subparsers.add_parser(
        "update-registry",
        help="scan OpenNeuro metadata and rewrite the fixed OPM-MEG dataset registry",
    )
    registry.add_argument("--output", type=Path, required=True)
    registry.add_argument("--modality", default="MEG")
    registry.add_argument("--page-size", type=int, default=100)
    registry.add_argument("--max-datasets", type=int)
    registry.add_argument("--dataset-ids", help="comma-separated IDs for a targeted refresh")
    registry.add_argument("--workers", type=int, default=8)
    registry.set_defaults(func=command_update_registry)

    inspect = subparsers.add_parser("inspect-dataset", help="print one dataset file inventory")
    inspect.add_argument("dataset_id")
    inspect.set_defaults(func=command_inspect_dataset)

    summarize = subparsers.add_parser("summarize", help="summarize an existing JSONL catalogue")
    summarize.add_argument("catalog", type=Path)
    summarize.set_defaults(func=command_summarize)

    plan = subparsers.add_parser("plan", help="build deterministic size-bounded shards")
    plan.add_argument("catalog", type=Path)
    plan.add_argument("--output", type=Path, required=True)
    plan.add_argument("--shard-gb", type=float, default=25.0)
    plan.add_argument("--prefer", choices=["preproc", "raw"], default="preproc")
    plan.add_argument("--include-raw-fallback", action=argparse.BooleanOptionalAction, default=True)
    plan.add_argument("--max-files-per-dataset", type=int)
    plan.add_argument(
        "--opm-only",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="restrict shard entries to likely_opm datasets (default: on)",
    )
    plan.set_defaults(func=command_plan)

    download = subparsers.add_parser("download", help="download one shard (run in CI only)")
    download.add_argument("shards", type=Path)
    download.add_argument("--shard-index", type=int, required=True)
    download.add_argument("--output-root", type=Path, required=True)
    download.add_argument("--workers", type=int, default=4)
    download.set_defaults(func=command_download)

    preprocess = subparsers.add_parser(
        "preprocess", help="preprocess one downloaded shard (run in CI only)"
    )
    preprocess.add_argument("shards", type=Path)
    preprocess.add_argument("--shard-index", type=int, required=True)
    preprocess.add_argument("--input-root", type=Path, required=True)
    preprocess.add_argument("--output-dir", type=Path, required=True)
    preprocess.add_argument("--config", type=Path, help="opm_meg_ai_set PreprocessConfig YAML")
    preprocess.set_defaults(func=command_preprocess)

    select_production = subparsers.add_parser(
        "select-production-datasets",
        help="select catalogued datasets with raw MEG recordings for production preprocessing",
    )
    select_production.add_argument("catalog", type=Path)
    select_production.add_argument("--output", type=Path)
    select_production.add_argument("--max-datasets", type=int)
    select_production.add_argument("--include-existing-preproc", action="store_true")
    select_production.add_argument(
        "--opm-only",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="restrict selection to likely_opm datasets (default: on)",
    )
    select_production.set_defaults(func=command_select_production_datasets)

    tensorize_dir = subparsers.add_parser(
        "tensorize-directory", help="preprocess MEG recordings below a local directory"
    )
    tensorize_dir.add_argument("input_root", type=Path)
    tensorize_dir.add_argument("--output-dir", type=Path, required=True)
    tensorize_dir.add_argument("--config", type=Path, help="opm_meg_ai_set PreprocessConfig YAML")
    tensorize_dir.add_argument("--participant-label")
    tensorize_dir.set_defaults(func=command_tensorize_directory)

    production = subparsers.add_parser(
        "production-preprocess",
        help="download and preprocess comma-separated datasets on a production runner",
    )
    production.add_argument("--dataset-ids", required=True)
    production.add_argument("--storage-root", type=Path, required=True)
    production.add_argument("--config", type=Path, help="opm_meg_ai_set PreprocessConfig YAML")
    production.add_argument("--download-workers", type=int, default=4)
    production.add_argument("--participant-label")
    production.add_argument("--skip-existing", action=argparse.BooleanOptionalAction, default=True)
    production.add_argument("--dry-run", action="store_true")
    production.set_defaults(func=command_production_preprocess)

    build_data = subparsers.add_parser(
        "build-data-config",
        help="scan a tensor root for preprocessed runs and write a training data config",
    )
    build_data.add_argument("--tensor-root", type=Path, required=True)
    build_data.add_argument("--output", type=Path, required=True)
    build_data.set_defaults(func=command_build_data_config)

    smoke = subparsers.add_parser(
        "make-smoke-recording",
        help="write a synthetic preprocessed run for smoke training",
    )
    smoke.add_argument("--output", type=Path, required=True)
    smoke.add_argument("--seconds", type=float, default=48.0)
    smoke.add_argument("--seed", type=int, default=0)
    smoke.set_defaults(func=command_make_smoke_recording)

    train = subparsers.add_parser("train-command", help="render a torchrun command")
    train.add_argument("--config", type=Path, required=True)
    train.add_argument("--data-config", type=Path)
    train.add_argument("--recording", type=Path)
    train.add_argument("--output-root", type=Path, required=True)
    train.add_argument("--steps", type=int)
    train.add_argument("--nproc-per-node", type=int, default=1)
    train.add_argument("extra_args", nargs=argparse.REMAINDER)
    train.set_defaults(func=command_train_command)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )
    return int(args.func(args))
