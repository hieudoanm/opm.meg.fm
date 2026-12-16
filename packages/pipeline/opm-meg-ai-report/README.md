# opm-meg-ai-report

Run reporting — `opm_meg_ai_report`: signal QC checks, event-alignment
checks, an evoked-response probe, and a self-contained HTML + JSON report
for any preprocessed run directory. Inspired by neuroai's `neuralreport`.

```bash
PYTHONPATH=opm-meg-ai-fetch:opm-meg-ai-set:opm-meg-ai-train:opm-meg-ai-bench:opm-meg-ai-report \
  python -m opm_meg_ai_report data/ucl_opm_auditory/preprocessed/run-001 \
  --out report.html --json report.json
```
