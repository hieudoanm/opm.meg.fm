import type { Metadata } from 'next';
import type { FC, ReactNode } from 'react';
import {
  PiBrain,
  PiCheckCircle,
  PiCloudArrowDown,
  PiDatabase,
  PiFlowArrow,
  PiGitBranch,
  PiMagnet,
  PiPackage,
} from 'react-icons/pi';
import CTA from '@/components/molecules/CTA';
import Features from '@/components/molecules/Features';
import Hero from '@/components/molecules/Hero';
import OperationsSection from '@/components/molecules/OperationsSection';
import Terminal from '@/components/molecules/Terminal';
import { GITHUB_URL, SITE_DESCRIPTION } from '@/lib/seo';

export const metadata: Metadata = {
  title: 'OPM-MEG foundation model',
  description: SITE_DESCRIPTION,
  alternates: { canonical: '/' },
};

const ACTIONS = `${GITHUB_URL}/actions`;

const InlineCode: FC<{ children: ReactNode }> = ({ children }) => (
  <code className="bg-base-200 rounded px-1 py-0.5 font-mono text-[0.85em]">
    {children}
  </code>
);

const Section: FC<{
  n: string;
  id: string;
  title: string;
  children: ReactNode;
}> = ({ n, id, title, children }) => (
  <section id={id} className="scroll-mt-20 py-16">
    <p className="text-base-content/50 m-0 text-xs font-semibold tracking-wide uppercase">
      {n}
    </p>
    <h2 className="text-base-content m-0 mt-2 text-3xl leading-tight font-bold tracking-normal text-balance">
      {title}
    </h2>
    <div className="text-base-content/70 mt-6 max-w-3xl space-y-4 text-base leading-7">
      {children}
    </div>
  </section>
);

/* signals → tokens flow diagram for the Data section. */
const TokenFlow: FC = () => {
  const steps = [
    ['signals.zarr', 'time × sensors'],
    ['temporal patches', '100 samples'],
    ['+ geometry', 'pos · type · channel'],
    ['tokens', 't × c × d_model'],
  ];
  return (
    <div className="mt-6 flex flex-nowrap items-center gap-x-2 overflow-x-auto pb-1">
      {steps.map(([name, sub], i) => (
        <span key={name} className="flex flex-none items-center gap-2">
          {i > 0 && <span className="text-base-content/40">→</span>}
          <span className="border-base-300 bg-base-200 rounded-box flex-none border px-3 py-2 text-center">
            <span className="block font-mono text-xs font-medium whitespace-nowrap">
              {name}
            </span>
            <span className="text-base-content/50 block font-mono text-[0.65rem] whitespace-nowrap">
              {sub}
            </span>
          </span>
        </span>
      ))}
      <span className="text-base-content/40 flex-none">→</span>
      <span className="border-primary/40 bg-primary/5 text-primary rounded-box flex flex-none border px-3 py-2 font-mono text-xs font-medium whitespace-nowrap">
        transformer encoder
      </span>
    </div>
  );
};

/* OpenNeuro MEG corpus facts — verified against the live catalog scan
   (70 MEG datasets, 2026-12). */
const CORPUS = [
  {
    name: 'ds005107',
    label: 'OPM-FACE (flagship OPM)',
    count: 350,
    note: 'raw FIF recordings · ~29.6 GiB',
  },
  {
    name: 'openneuro MEG',
    label: 'catalogued datasets',
    count: 70,
    note: 'full modality scan, metadata + file trees',
  },
  {
    name: 'likely_opm',
    label: 'datasets flagged OPM',
    count: 1,
    note: 'registry inclusion criterion',
  },
];
const CorpusChart: FC = () => (
  <div className="border-base-300 rounded-box mt-6 border p-5">
    <div className="mb-4 flex flex-wrap gap-x-8 gap-y-2">
      {[
        ['70', 'OpenNeuro MEG datasets scanned'],
        ['1', 'OPM dataset in registry'],
        ['350', 'raw recordings (OPM-FACE)'],
        ['~30 GiB', 'raw download'],
      ].map(([v, l]) => (
        <div key={l}>
          <p className="text-base-content m-0 text-2xl font-bold tabular-nums">
            {v}
          </p>
          <p className="text-base-content/50 m-0 text-xs">{l}</p>
        </div>
      ))}
    </div>
    <div className="space-y-2">
      {CORPUS.map((d) => (
        <div
          key={d.name}
          className="flex flex-nowrap items-center gap-3 whitespace-nowrap">
          <span className="w-40 shrink-0 truncate font-mono text-[0.65rem] sm:w-48">
            {d.name}
          </span>
          <div className="bg-base-300 h-3 min-w-0 flex-1 overflow-hidden rounded-full">
            <div
              className="bg-primary/70 h-full rounded-full"
              style={{
                width: `${Math.min(100, (d.count / 350) * 100)}%`,
              }}
            />
          </div>
          <span className="text-base-content/60 w-56 shrink-0 text-right font-mono text-[0.65rem]">
            {d.label} — {d.note}
          </span>
        </div>
      ))}
    </div>
    <p className="text-base-content/50 m-0 pt-3 text-xs">
      scope is OPM-MEG only; SQUID-MEG datasets are catalogued for
      discovery but excluded from the registry and pipelines
    </p>
  </div>
);

/* Benchmark task registry — statuses verbatim from opm-meg-ai-bench
   tasks.py; blocked tasks emit no scores by design. */
const TASKS = [
  ['auditory_evoked', 'cls/reg', 'blocked', 'no stimulus-class labels'],
  ['somatosensory', 'cls', 'blocked', 'no labelled trials'],
  ['motor', 'reg', 'blocked', 'kinematics unvalidated'],
  ['oscillatory', 'reg/cls', 'blocked', 'no ground truth'],
  ['evoked_response', 'reg', 'runnable', 'stimulus-locked averages'],
  ['movement_kinematics', 'reg', 'runnable', 'OptiTrack trajectories'],
  ['spatial_representation', 'retrieval', 'blocked', 'no spatial labels'],
  ['cross_device_transfer', 'all', 'blocked', 'paired data not downloaded'],
] as const;
const TaskBoard: FC = () => (
  <div className="border-base-300 rounded-box mt-6 border p-5">
    <div className="mb-3 flex items-baseline gap-3">
      <p className="text-base-content m-0 text-2xl font-bold tabular-nums">
        8 tasks declared.
      </p>
      <p className="text-base-content/50 m-0 text-xs">
        2 runnable · 6 blocked pending labels or validation
      </p>
    </div>
    <div className="space-y-1.5">
      {TASKS.map(([name, kind, status, note]) => (
        <div
          key={name}
          className="flex items-center gap-3 text-xs"
          title={note}>
          <span className="w-44 truncate font-mono sm:w-56">{name}</span>
          <span className="text-base-content/40 w-16 font-mono">{kind}</span>
          <span
            className={`rounded-full border px-2 py-0.5 font-mono text-[0.65rem] ${
              status === 'runnable'
                ? 'border-success/40 text-success'
                : 'border-base-300 text-base-content/50'
            }`}>
            {status}
          </span>
          <span className="text-base-content/40 hidden truncate sm:inline">
            {note}
          </span>
        </div>
      ))}
    </div>
    <p className="text-base-content/50 m-0 pt-3 text-xs">
      registry lives in opm-meg-ai-bench; blocked tasks refuse to emit scores
      rather than fabricate numbers
    </p>
  </div>
);

/* Preset size comparison — dims verified against models/configuration.py. */
const PRESETS = [
  { name: 'xtiny', dim: 128, depth: 6, heads: 2 },
  { name: 'tiny', dim: 192, depth: 12, heads: 3 },
  { name: 'small', dim: 384, depth: 12, heads: 6 },
  { name: 'base', dim: 768, depth: 12, heads: 12 },
];
const PresetChart: FC = () => (
  <div className="border-base-300 rounded-box mt-6 space-y-2 border p-4">
    {PRESETS.map((p) => (
      <div key={p.name} className="flex items-center gap-3">
        <span className="w-14 font-mono text-xs font-medium">{p.name}</span>
        <div className="bg-base-300 h-4 flex-1 overflow-hidden rounded-full">
          <div
            className="bg-primary h-full rounded-full"
            style={{ width: `${(p.dim / 768) * 100}%` }}
          />
        </div>
        <span className="text-base-content/60 w-36 text-right font-mono text-[0.65rem]">
          d={p.dim} · L={p.depth} · H={p.heads}
        </span>
      </div>
    ))}
    <p className="text-base-content/50 m-0 pt-1 text-xs">
      encoder width (d_model), bar scaled to base = 768
    </p>
  </div>
);

const PIPELINE_STAGES = [
  {
    step: '01',
    title: 'Catalog',
    body: 'Scan the OpenNeuro MEG modality, classify BIDS-MEG files, and emit a JSONL catalogue plus a checked-in OPM-only dataset registry.',
    icon: PiCloudArrowDown,
  },
  {
    step: '02',
    title: 'Production',
    body: 'Self-hosted runners download full BIDS snapshots and preprocess every recording with opm_meg_ai_set into signals.zarr runs.',
    icon: PiDatabase,
  },
  {
    step: '03',
    title: 'Targeted',
    body: 'Rerun explicit dataset/participant/config combinations without rescanning the corpus.',
    icon: PiGitBranch,
  },
  {
    step: '04',
    title: 'Shards',
    body: 'Deterministic size-bounded shard plans drive download → preprocess matrix jobs on GPU runners.',
    icon: PiFlowArrow,
  },
  {
    step: '05',
    title: 'Train',
    body: 'Masked-reconstruction pretraining via torchrun — smoke on hosted runners, production on self-hosted GPUs.',
    icon: PiBrain,
  },
];

const PipelineSection: FC = () => (
  <section id="pipeline" className="bg-base-200 py-16">
    <div className="mx-auto w-full max-w-6xl px-5">
      <p className="text-base-content/50 m-0 text-xs font-semibold tracking-wide uppercase">
        Pipeline
      </p>
      <h2 className="text-base-content m-0 mt-2 text-3xl leading-tight font-bold tracking-normal text-balance">
        From OpenNeuro snapshot to encoder checkpoint
      </h2>
      <div className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        {PIPELINE_STAGES.map((stage) => (
          <article
            key={stage.step}
            className="card border-base-300 bg-base-100 border p-5">
            <div className="mb-4 flex items-start justify-between gap-3">
              <div className="bg-primary/10 text-primary flex h-10 w-10 items-center justify-center rounded-xl">
                <stage.icon className="h-5 w-5" aria-hidden="true" />
              </div>
              <span className="text-base-content/30 text-2xl font-bold tabular-nums">
                {stage.step}
              </span>
            </div>
            <h3 className="text-base-content m-0 text-lg font-bold">
              {stage.title}
            </h3>
            <p className="text-base-content/60 mt-2 mb-0 text-sm leading-6">
              {stage.body}
            </p>
          </article>
        ))}
      </div>
      <div className="mt-8">
        <Terminal
          lines={[
            '$ make run 1 DRY_RUN=1',
            '$ make run 4 mode=smoke dataset_ids=ds005107',
            '$ make run 5 mode=smoke',
          ]}
        />
      </div>
    </div>
  </section>
);

const Home: FC = () => (
  <main>
    <Hero
      title="One encoder for magnetoencephalography."
      description="opm.meg.fm is the OPM-MEG foundation model repo: an OpenNeuro training pipeline that turns public optically-pumped-magnetometer MEG datasets into encoder checkpoints, plus a small inference package — with an honest release status."
      primary={{
        label: 'Open GitHub repository',
        href: GITHUB_URL,
        external: true,
      }}
      secondary={{ label: 'How it works', href: '#data' }}
      stats={[
        { value: '1', label: 'OPM dataset in registry' },
        { value: '8', label: 'benchmark tasks' },
        { value: '0', label: 'published checkpoints' },
      ]}>
      <Terminal
        lines={[
          '$ git clone git@github.com:hieudoanm/opm.meg.fm.git',
          '$ cd opm.meg.fm/packages/libs/model',
          '$ uv sync',
          '$ uv run pytest -q    # 14 tests, no data needed',
        ]}
      />
    </Hero>

    <OperationsSection />

    <div className="mx-auto w-full max-w-6xl px-5">
      <Section n="01" id="goal" title="Goal">
        <p>
          Optically pumped magnetometers (OPM-MEG) measure the brain&rsquo;s
          magnetic field with sensor arrays that are lighter, closer to the
          scalp, and denser than conventional MEG. That density is only useful
          if something can read it — this project trains a single encoder to
          turn OPM-MEG recordings into reusable representations for downstream
          neuroscience and clinical tasks.
        </p>
        <p>
          One repository holds both halves: the OpenNeuro training pipeline in{' '}
          <InlineCode>packages/pipelines/opm.meg</InlineCode> and the inference package
          in <InlineCode>packages/libs/model</InlineCode>.
        </p>
      </Section>

      <Section n="02" id="data" title="Data">
        <p>
          Training data comes exclusively from <strong>OpenNeuro</strong>. The
          pipeline catalogues the public MEG modality (70 datasets scanned),
          flags OPM corpora, and keeps only <InlineCode>likely_opm</InlineCode>{' '}
          datasets in the checked-in registry — currently{' '}
          <InlineCode>ds005107</InlineCode> (OPM-FACE), the only public
          OpenNeuro dataset flagged OPM.
        </p>
        <p>
          Recordings are preprocessed with MNE into{' '}
          <InlineCode>signals.zarr</InlineCode> + <InlineCode>meta.json</InlineCode>{' '}
          runs — the input format the inference package consumes.
        </p>
        <TokenFlow />
        <CorpusChart />
      </Section>

      <PipelineSection />

      <Section n="03" id="model" title="Model">
        <p>
          An encoder-only transformer over time–sensor tokens, pretrained with a
          masked-prediction objective; the decoder exists only for pretraining
          and is discarded afterwards. Checkpoints come in four presets —{' '}
          <InlineCode>xtiny</InlineCode>, <InlineCode>tiny</InlineCode>,{' '}
          <InlineCode>small</InlineCode>, <InlineCode>base</InlineCode> —
          trading embedding dimension and depth for footprint.
        </p>
        <PresetChart />
        <p>
          The inference package is deliberately small: PyTorch, NumPy and Zarr
          are the only hard dependencies. CPU and GPU both work; no training
          code is required to load a checkpoint and encode a run.
        </p>
      </Section>

      <Section n="04" id="inference" title="Inference">
        <p>
          Load a checkpoint, point it at a preprocessed run directory, and get
          embeddings at three granularities:
        </p>
        <Terminal
          lines={[
            'from opm_meg_model import load_model',
            '',
            'model = load_model("checkpoints/opm-xtiny.pt",',
            '                   recording_meta=meta_json)',
            'out = model.encode("path/to/preprocessed/run")',
            '',
            'out.per_window   # (n_windows, d_model)',
            'out.per_sensor   # (n_windows, n_channels, d_model)',
            'out.per_token    # (n_tokens_total, d_model)',
          ]}
        />
        <p className="text-base-content/60 pt-2 text-sm">
          Install with <InlineCode>uv sync</InlineCode> inside{' '}
          <InlineCode>packages/libs/model</InlineCode>, or{' '}
          <InlineCode>pip install torch numpy zarr</InlineCode> plus this
          package.
        </p>
      </Section>

      <Section n="05" id="platform" title="Platform">
        <p>
          Downstream platforms don&rsquo;t import the internals — they consume
          the <InlineCode>opm_meg_model.adapters.universal_brain</InlineCode>{' '}
          adapter, a stable interface exposing a model card, encode methods and
          device requirements. It is the integration point for Universal Brain
          Extensions and any other platform that wants to host this checkpoint.
        </p>
      </Section>

      <Section n="06" id="status" title="Status">
        <p>
          <strong>v0.0.1 scaffold.</strong> The package API, tokenizers, model
          code, OpenNeuro pipeline and tests are in place; no release
          checkpoint is published yet. The first tagged release ships the
          inference package as a source tarball via CI.
        </p>
        <TaskBoard />
      </Section>
    </div>

    <Features
      title="Built for reuse, not overclaiming"
      description="OPM-MEG is a young field. The repo exposes honest seams — geometry, validity masks, preset sizes, blocked-task refusals — instead of benchmark numbers it cannot support yet."
      features={[
        {
          title: 'Geometry-aware tokenizers',
          body: 'Tokens carry sensor position, type and channel identity alongside the signal, so the encoder attends to where and when activity happens.',
          icon: PiMagnet,
        },
        {
          title: 'Masked-pretrained encoder',
          body: 'An encoder-only transformer learns reusable representations from masked reconstruction; the decoder is discarded after pretraining.',
          icon: PiBrain,
        },
        {
          title: 'OpenNeuro-only pipeline',
          body: 'Catalog → production → targeted → shard → train workflows run on GitHub Actions with resumable downloads and idempotent preprocessing.',
          icon: PiCloudArrowDown,
        },
        {
          title: 'Small inference package',
          body: 'PyTorch, NumPy and Zarr are the only hard dependencies. Encode a preprocessed run on CPU or GPU — no training stack required.',
          icon: PiPackage,
        },
        {
          title: 'Stable platform adapter',
          body: 'opm_meg_model.adapters.universal_brain exposes a model card and encode API for Universal Brain Extensions and other hosts.',
          icon: PiGitBranch,
        },
        {
          title: 'Honest benchmark registry',
          body: 'Tasks without labels or validation refuse to emit scores. Runnable tasks produce real, reproducible numbers only.',
          icon: PiCheckCircle,
        },
      ]}
    />

    <CTA
      title="One repo: pipeline in, embeddings out"
      description="The training pipeline produces the preprocessed runs and checkpoints the inference package consumes. Both are MIT-licensed and open."
      primary={{
        label: 'Open GitHub Actions',
        href: ACTIONS,
        external: true,
      }}
      secondary={{
        label: 'Read the package README',
        href: `${GITHUB_URL}/blob/master/packages/libs/model/README.md`,
        external: true,
      }}
    />
  </main>
);

export default Home;
