from opm_meg_ai.openneuro.catalog import (
    catalog_datasets,
    datasets_needing_preprocessing,
    summarize_records,
)


class FakeClient:
    def dataset(self, dataset_id: str):
        return {
            "id": dataset_id,
            "name": "OPM-FACE example" if dataset_id == "ds000001" else "Example",
            "created": "2020-01-01",
            "public": True,
            "metadata": {"modalities": ["meg"]},
            "latestSnapshot": {
                "tag": "1.0.0",
                "summary": {
                    "modalities": ["meg"],
                    "subjects": ["01"],
                    "sessions": [],
                    "tasks": ["rest"],
                    "totalFiles": 3,
                    "size": 42,
                },
            },
        }

    def snapshot_files(self, dataset_id: str, tag: str):
        return [
            {
                "id": "x",
                "filename": "sub-01/meg/sub-01_task-rest_meg.fif",
                "size": 30,
                "directory": False,
                "annexed": True,
                "urls": ["https://example.invalid/file"],
            },
            {
                "id": "y",
                "filename": "sub-01/meg/sub-01_task-rest_channels.tsv",
                "size": 12,
                "directory": False,
                "annexed": False,
                "urls": ["https://example.invalid/channels"],
            },
        ]


def test_catalog_dataset_with_fake_client() -> None:
    records = catalog_datasets(
        FakeClient(), dataset_ids=["ds000001"], include_files=True, workers=1
    )
    assert len(records) == 1
    assert records[0]["has_meg"] is True
    assert records[0]["meg_inventory"]["counts"]["raw_meg"] == 1
    assert records[0]["likely_opm"] is True
    summary = summarize_records(records)
    assert summary["meg_dataset_count"] == 1
    assert summary["opm_likely_dataset_count"] == 1
    assert summary["subject_count_in_meg_datasets"] == 1


def test_catalog_dataset_ids_respect_max_datasets() -> None:
    records = catalog_datasets(
        FakeClient(),
        dataset_ids=["ds000001", "ds000002"],
        max_datasets=1,
        include_files=True,
        workers=1,
    )
    assert [record["dataset_id"] for record in records] == ["ds000001"]


def test_datasets_needing_preprocessing() -> None:
    records = [
        {
            "dataset_id": "ds_raw",
            "meg_inventory": {"counts": {"raw_meg": 1}},
        },
        {
            "dataset_id": "ds_preproc",
            "meg_inventory": {"counts": {"raw_meg": 1, "preproc_meg": 1}},
        },
        {
            "dataset_id": "ds_emptyroom",
            "meg_inventory": {"counts": {"emptyroom_meg": 2}},
        },
        {
            "dataset_id": "ds_error",
            "error": "x",
            "meg_inventory": {"counts": {"raw_meg": 1}},
        },
    ]
    assert datasets_needing_preprocessing(records) == ["ds_raw"]
    assert datasets_needing_preprocessing(records, include_existing_preproc=True) == [
        "ds_preproc",
        "ds_raw",
    ]


def test_datasets_needing_preprocessing_opm_only() -> None:
    records = [
        {"dataset_id": "ds_opm", "likely_opm": True, "meg_inventory": {"counts": {"raw_meg": 1}}},
        {"dataset_id": "ds_sq", "likely_opm": False, "meg_inventory": {"counts": {"raw_meg": 1}}},
        {"dataset_id": "ds_unflagged", "meg_inventory": {"counts": {"raw_meg": 1}}},
    ]
    assert datasets_needing_preprocessing(records) == ["ds_opm", "ds_sq", "ds_unflagged"]
    assert datasets_needing_preprocessing(records, opm_only=True) == ["ds_opm"]
