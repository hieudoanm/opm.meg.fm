const ACTIONS_BASE =
  'https://github.com/hieudoanm/opm.meg.fm/actions/workflows';
const SHIELDS_BASE =
  'https://img.shields.io/github/actions/workflow/status/hieudoanm/opm.meg.fm';
const REGISTRY_HREF =
  'https://github.com/hieudoanm/opm.meg.fm/blob/master/packages/pipelines/opm.meg/configs/catalog/openneuro_meg.yaml';

export interface DatasetUse {
  id: string;
  title: string;
  href: string;
  role: string;
}

export interface WorkflowBadge {
  label: string;
  name: string;
  description: string;
  workflow: string;
  href: string;
  badgeUrl: string;
}

export const DATASET_REGISTRY = {
  datasetCount: 1,
  href: REGISTRY_HREF,
};

export const OPM_DATASETS: DatasetUse[] = [
  {
    id: 'ds005107',
    title: 'OPM-FACE',
    href: 'https://openneuro.org/datasets/ds005107',
    role: 'Flagship public OPM-MEG dataset — ~350 raw FIF recordings, face-processing tasks.',
  },
];

const badge = (
  label: string,
  name: string,
  description: string,
  workflow: string
): WorkflowBadge => ({
  label,
  name,
  description,
  workflow,
  href: `${ACTIONS_BASE}/${workflow}`,
  badgeUrl: `${SHIELDS_BASE}/${workflow}?branch=master&style=flat&label=${encodeURIComponent(label)}`,
});

export const WORKFLOW_BADGES: WorkflowBadge[] = [
  badge(
    '01 catalog',
    'OpenNeuro MEG catalog',
    'Weekly scan of OpenNeuro MEG datasets → JSONL catalog + shard plan.',
    '01-openneuro-meg-catalog.yml'
  ),
  badge(
    '02 production',
    'OpenNeuro production',
    'Self-hosted full-snapshot download + preprocess per dataset.',
    '02-openneuro-production.yml'
  ),
  badge(
    '03 targeted',
    'Targeted MEG preprocess',
    'Dataset/participant/config reruns on self-hosted runners.',
    '03-meg-targeted-preprocess.yml'
  ),
  badge(
    '04 shards',
    'Preprocess MEG shards',
    'Shard download → opm_meg_ai_set → signals.zarr tensors.',
    '04-preprocess-meg.yml'
  ),
  badge(
    '05 train',
    'Train foundation model',
    'Smoke synthetic CPU or production GPU pretraining.',
    '05-train-foundation.yml'
  ),
];
