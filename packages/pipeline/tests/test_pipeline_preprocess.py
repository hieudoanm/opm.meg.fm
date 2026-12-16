from pathlib import Path

from opm_meg_ai.pipeline.preprocess import (
    _container_path,
    recording_output_dir,
    tensorize_entries,
)


def _entry(path: str, kind: str = "raw_meg") -> dict:
    return {
        "dataset_id": "ds000001",
        "snapshot_tag": "1.0.0",
        "path": path,
        "size": 10,
        "url": "https://example/file",
        "kind": kind,
        "subject": "01",
    }


def test_container_path_plain_file() -> None:
    assert _container_path("sub-01/meg/sub-01_task-rest_meg.fif") == (
        "sub-01/meg/sub-01_task-rest_meg.fif"
    )


def test_container_path_ctf_ds() -> None:
    assert _container_path("sub-01/meg/sub-01_task-rest_meg.ds/MarkerFile") == (
        "sub-01/meg/sub-01_task-rest_meg.ds"
    )


def test_recording_output_dir_mirrors_bids(tmp_path) -> None:
    out = recording_output_dir(tmp_path, _entry("sub-01/ses-1/meg/run-01_meg.fif"))
    assert out == tmp_path / "ds000001" / "1.0.0" / "sub-01" / "ses-1" / "meg" / "run-01_meg"


def test_tensorize_entries_skips_sidecars_and_emptyroom(tmp_path, monkeypatch) -> None:
    calls = []

    def fake_preprocess(source, destination, **kwargs):
        calls.append((Path(source).name, Path(destination).name))
        return {"source": str(source), "output_dir": str(destination)}

    monkeypatch.setattr("opm_meg_ai.pipeline.preprocess.preprocess_entry", fake_preprocess)
    entries = [
        _entry("sub-01/meg/sub-01_task-rest_meg.fif"),
        _entry("sub-01/meg/sub-01_task-rest_channels.tsv", "meg_channels"),
        _entry("sub-emptyroom/meg/sub-emptyroom_task-rest_meg.fif", "emptyroom_meg"),
        _entry("sub-02/meg/sub-02_task-rest_meg.ds/MarkerFile"),
        _entry("sub-02/meg/sub-02_task-rest_meg.ds/ChannelInfo"),
    ]
    results = tensorize_entries(entries, tmp_path / "raw", tmp_path / "tensors")
    # fif once, .ds container once; sidecar + emptyroom skipped
    assert len(results) == 2
    assert len(calls) == 2
    assert any(source_name.endswith(".ds") for source_name, _ in calls)


def test_tensorize_entries_skip_existing(tmp_path) -> None:
    entry = _entry("sub-01/meg/sub-01_task-rest_meg.fif")
    destination = recording_output_dir(tmp_path / "tensors", entry)
    (destination / "signals.zarr").mkdir(parents=True)
    (destination / "meta.json").write_text("{}")
    # preprocess_entry returns None for complete outputs before touching MNE
    results = tensorize_entries([entry], tmp_path / "raw", tmp_path / "tensors")
    assert results == []
