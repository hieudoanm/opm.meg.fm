from opm_meg_ai.pipeline.production import meg_recording_paths, process_dataset_meg


class FakeClient:
    def dataset(self, dataset_id):
        return {"latestSnapshot": {"tag": "1.0.0"}}

    def snapshot_files(self, dataset_id, tag):
        return [
            {
                "filename": "sub-01/meg/sub-01_task-rest_meg.fif",
                "size": 10,
                "directory": False,
                "urls": ["https://example/fif"],
            },
            {
                "filename": "sub-01/meg/sub-01_task-rest_channels.tsv",
                "size": 1,
                "directory": False,
                "urls": ["https://example/tsv"],
            },
            {
                "filename": "sub-emptyroom/meg/sub-emptyroom_task-rest_meg.fif",
                "size": 10,
                "directory": False,
                "urls": ["https://example/er"],
            },
        ]


def test_meg_recording_paths_excludes_sidecars_and_emptyroom() -> None:
    paths = meg_recording_paths(FakeClient().snapshot_files("ds000001", "1.0.0"))
    assert paths == ["sub-01/meg/sub-01_task-rest_meg.fif"]


def test_production_dry_run(tmp_path) -> None:
    result = process_dataset_meg(
        FakeClient(),
        "ds000001",
        storage_root=tmp_path,
        dry_run=True,
    )
    assert result["status"] == "planned"
    assert result["snapshot_tag"] == "1.0.0"
    assert result["recordings"] == ["sub-01/meg/sub-01_task-rest_meg.fif"]
    assert (tmp_path / "bids" / "ds000001").name == "ds000001"


def test_production_participant_filter(tmp_path) -> None:
    result = process_dataset_meg(
        FakeClient(),
        "ds000001",
        storage_root=tmp_path,
        participant_label="02",
        dry_run=True,
    )
    assert result["recordings"] == []
