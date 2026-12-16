from opm_meg_ai.pipeline.shards import build_shards, select_input_files


def record() -> dict:
    return {
        "dataset_id": "ds000001",
        "snapshot_tag": "1.0.0",
        "name": "example",
        "files": [
            {
                "path": "sub-01/meg/sub-01_task-rest_meg.fif",
                "size": 100,
                "urls": ["https://example/raw"],
                "kind": "raw_meg",
                "entities": {"subject": "01"},
            },
            {
                "path": "sub-01/meg/sub-01_task-rest_channels.tsv",
                "size": 2,
                "urls": ["https://example/channels"],
                "kind": "meg_channels",
                "entities": {"subject": "01"},
            },
            {
                "path": "derivatives/x/sub-01/meg/sub-01_task-rest_desc-preproc_meg.fif",
                "size": 200,
                "urls": ["https://example/preproc"],
                "kind": "preproc_meg",
                "entities": {"subject": "01"},
            },
        ],
    }


def test_select_input_prefers_preproc_and_keeps_sidecars() -> None:
    selected = select_input_files(record())
    kinds = [file["kind"] for file in selected]
    assert "preproc_meg" in kinds
    assert "raw_meg" not in kinds
    assert "meg_channels" in kinds  # sidecars always travel with the shard


def test_raw_fallback() -> None:
    row = record()
    row["files"] = [f for f in row["files"] if f["kind"] != "preproc_meg"]
    selected = select_input_files(row, include_raw_fallback=True)
    kinds = [file["kind"] for file in selected]
    assert "raw_meg" in kinds
    assert "meg_channels" in kinds


def test_no_fallback_when_disabled() -> None:
    row = record()
    row["files"] = [f for f in row["files"] if f["kind"] != "preproc_meg"]
    selected = select_input_files(row, include_raw_fallback=False)
    kinds = [file["kind"] for file in selected]
    assert "raw_meg" not in kinds
    assert "meg_channels" in kinds


def test_build_shards_is_deterministic_and_size_bounded() -> None:
    row = record()
    row["files"] = [f for f in row["files"] if f["kind"] != "preproc_meg"]
    plan = build_shards([row], shard_bytes=50)
    # the 100-byte recording overflows shard 0 alone; the sidecar lands in shard 1
    assert plan["shard_count"] == 2
    assert plan["entry_count"] == 2  # raw recording + channels sidecar
    assert plan["total_bytes"] == 102
    assert plan == build_shards([row], shard_bytes=50)


def test_build_shards_opm_only() -> None:
    opm = record()
    opm["dataset_id"] = "ds_opm"
    opm["likely_opm"] = True
    squid = record()
    squid["dataset_id"] = "ds_sq"
    squid["likely_opm"] = False
    plan = build_shards([opm, squid], shard_bytes=10_000, opm_only=True)
    assert {entry["dataset_id"] for shard in plan["shards"] for entry in shard["entries"]} == {
        "ds_opm"
    }
    plan_all = build_shards([opm, squid], shard_bytes=10_000)
    assert {entry["dataset_id"] for shard in plan_all["shards"] for entry in shard["entries"]} == {
        "ds_opm",
        "ds_sq",
    }
