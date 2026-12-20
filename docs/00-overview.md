# 00 — Overview

Product vision and scope for `opm.meg.fm`.

- **What it is:** data and training infrastructure for an OPM-MEG brain
  foundation model built from public data — it turns the OpenNeuro OPM-MEG
  corpus into preprocessed `signals.zarr` + `meta.json` tensor runs and
  trains masked-reconstruction models on self-hosted GitHub Actions
  runners. Scope is OPM-MEG only; SQUID-MEG datasets are catalogued for
  discovery but excluded from the registry and pipelines.
- **Why it exists:** foundation-model pretraining needs a large,
  consistently preprocessed OPM-MEG corpus; OpenNeuro is public but
  heterogeneous — raw FIF/BTi/CTF recordings, empty-room calibrations,
  and SQUID vs OPM sensor types are mixed, licences vary, and
  corpus-scale MNE preprocessing is infeasible on hosted runners.
- **Surfaces:** `opm-meg-ai` CLI (`packages/pipelines/opm.meg`), five GitHub
  Actions pipeline workflows, `scripts/pipeline/01–05` dispatch
  wrappers, `packages/landing` site, and the checked-in dataset
  registry `configs/catalog/openneuro_meg.yaml`.
- **Companion repos:** `opm.meg.fm` owns the released model package
  and inference; `opm.meg.toolkit` provides sensor-array simulation;
  `opm.meg.fm` produces the tensors it consumes and the training runs
  that produce its checkpoints.
- **Scope boundary:** `opm.meg.fm` trains models but does not publish
  them — checkpoint promotion to `opm.meg.fm` is a separate,
  operator-gated step. It never redistributes dataset derivatives.
