from opm_meg_ai.pipeline.training import train_command


def test_train_command_renders_data_config() -> None:
    command = train_command(
        config="configs/training/openneuro_foundation.yaml",
        data_config="configs/data/openneuro_meg.yaml",
        output_root="/mnt/opm-meg-fm/runs",
        steps=100,
        nproc_per_node=2,
    )
    assert "torchrun --standalone --nproc_per_node=2" in command
    assert "-m opm_meg_ai_train.training.pretrain" in command
    assert "--data-config configs/data/openneuro_meg.yaml" in command
    assert "--out /mnt/opm-meg-fm/runs" in command
    assert "--steps 100" in command


def test_train_command_single_recording() -> None:
    command = train_command(
        config="cfg.yaml",
        recording="runs/smoke/rec-001",
        output_root="runs/smoke",
    )
    assert "--recording runs/smoke/rec-001" in command
    assert "--data-config" not in command
