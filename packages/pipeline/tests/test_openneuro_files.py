from opm_meg_ai.openneuro.files import classify_path, extract_bids_entities, parse_files


def test_classify_meg_sidecars() -> None:
    base = "sub-01/ses-1/meg/sub-01_ses-1_task-rest_run-01"
    assert classify_path(f"{base}_channels.tsv") == "meg_channels"
    assert classify_path(f"{base}_events.tsv") == "meg_events"
    assert classify_path(f"{base}_coordsystem.json") == "meg_coordsystem"
    assert classify_path(f"{base}_scans.tsv") == "meg_scans"


def test_classify_raw_meg_fif() -> None:
    path = "sub-01/ses-1/meg/sub-01_ses-1_task-rest_run-01_meg.fif"
    assert classify_path(path) == "raw_meg"


def test_classify_raw_meg_ctf_container() -> None:
    path = "sub-01/meg/sub-01_task-rest_meg.ds/MarkerFile"
    assert classify_path(path) == "raw_meg"


def test_classify_derivative_meg() -> None:
    path = "derivatives/mne/sub-01/meg/sub-01_task-rest_desc-preproc_meg.fif"
    assert classify_path(path) == "preproc_meg"


def test_classify_emptyroom() -> None:
    path = "sub-emptyroom/ses-1/meg/sub-emptyroom_ses-1_task-rest_run-01_meg.fif"
    assert classify_path(path) == "emptyroom_meg"


def test_classify_ignores_non_meg_and_eeg() -> None:
    assert classify_path("sub-01/eeg/sub-01_task-rest_eeg.fif") == "other"
    assert classify_path("README") == "other"
    assert classify_path("sub-01/anat/sub-01_T1w.nii.gz") == "other"


def test_extract_entities() -> None:
    path = "sub-02/ses-post/meg/sub-02_ses-post_task-motor_run-2_meg.fif"
    assert extract_bids_entities(path) == {
        "subject": "02",
        "session": "post",
        "task": "motor",
        "run": "2",
    }


def test_parse_files_keeps_only_relevant_files() -> None:
    payloads = [
        {"filename": "README", "size": 1, "directory": False},
        {
            "filename": "sub-01/meg/sub-01_task-rest_meg.fif",
            "size": 10,
            "urls": ["u"],
        },
        {
            "filename": "sub-01/meg/sub-01_task-rest_channels.tsv",
            "size": 2,
            "urls": ["u2"],
        },
        {
            "filename": "derivatives/x/sub-01/meg/sub-01_task-rest_desc-preproc_meg.fif",
            "size": 20,
            "urls": ["u3"],
        },
    ]
    files = parse_files(payloads)
    assert [file.kind for file in files] == ["raw_meg", "meg_channels", "preproc_meg"]
