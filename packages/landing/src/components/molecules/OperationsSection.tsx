import type { FC } from 'react';
import { PiArrowSquareOut, PiDatabase, PiPulse } from 'react-icons/pi';
import {
  DATASET_REGISTRY,
  OPM_DATASETS,
  WORKFLOW_BADGES,
} from '@/lib/pipeline-status';

const DatasetPanel: FC = () => (
  <article className="card border-base-300 bg-base-100 border p-5">
    <div className="mb-4 flex items-center gap-3">
      <div className="bg-primary/10 text-primary flex h-10 w-10 items-center justify-center rounded-xl">
        <PiDatabase className="h-5 w-5" aria-hidden="true" />
      </div>
      <div>
        <h3 className="text-base-content m-0 text-lg font-bold">
          OPM-MEG datasets in the registry
        </h3>
        <p className="text-base-content/50 m-0 text-sm">
          {DATASET_REGISTRY.datasetCount} schema-checked public datasets
        </p>
      </div>
    </div>
    <div className="flex flex-col gap-3">
      {OPM_DATASETS.map((dataset) => (
        <div key={dataset.id} className="border-base-300 border-t pt-3">
          <a
            href={dataset.href}
            target="_blank"
            rel="noreferrer"
            className="text-base-content hover:text-primary inline-flex items-center gap-1.5 font-semibold">
            {dataset.id}
            <PiArrowSquareOut className="h-3.5 w-3.5" aria-hidden="true" />
          </a>
          <p className="text-base-content/70 m-0 mt-1 text-sm">
            {dataset.title}
          </p>
          <p className="text-base-content/50 m-0 mt-1 text-xs leading-5">
            {dataset.role}
          </p>
        </div>
      ))}
    </div>
    <p className="text-base-content/50 border-base-300 m-0 mt-4 border-t pt-3 text-xs leading-5">
      Every entry is validated against its source API and carries an honest
      readiness status.{' '}
      <a
        href={DATASET_REGISTRY.href}
        target="_blank"
        rel="noreferrer"
        className="text-base-content hover:text-primary font-semibold underline underline-offset-2">
        Inspect the full registry
      </a>
      .
    </p>
  </article>
);

const BadgePanel: FC = () => (
  <article className="card border-base-300 bg-base-100 border p-5">
    <div className="mb-4 flex items-center gap-3">
      <div className="bg-primary/10 text-primary flex h-10 w-10 items-center justify-center rounded-xl">
        <PiPulse className="h-5 w-5" aria-hidden="true" />
      </div>
      <div>
        <h3 className="text-base-content m-0 text-lg font-bold">
          Pipeline workflow status
        </h3>
        <p className="text-base-content/50 m-0 text-sm">
          Flat shields for the five OpenNeuro pipeline workflows.
        </p>
      </div>
    </div>
    <div className="overflow-x-auto">
      <table className="table-xs table">
        <thead>
          <tr>
            <th>No.</th>
            <th>Name</th>
            <th>Description</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {WORKFLOW_BADGES.map((badge) => (
            <tr key={badge.workflow}>
              <td className="font-mono font-semibold">
                {badge.label.split(' ')[0]}
              </td>
              <td className="min-w-40 font-semibold">{badge.name}</td>
              <td className="text-base-content/60 min-w-64">
                {badge.description}
              </td>
              <td>
                <a
                  href={badge.href}
                  target="_blank"
                  rel="noreferrer"
                  aria-label={`${badge.label} workflow runs`}
                  className="focus-visible:outline-base-content inline-flex rounded-sm focus-visible:outline-2 focus-visible:outline-offset-2">
                  <img
                    src={badge.badgeUrl}
                    alt={`${badge.label} workflow status`}
                    className="h-5 w-auto"
                    loading="lazy"
                  />
                </a>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </article>
);

const OperationsSection: FC = () => (
  <section id="status" className="border-base-300 border-b py-12">
    <div className="mx-auto grid w-full max-w-6xl gap-5 px-5 xl:grid-cols-[0.8fr_1.2fr]">
      <DatasetPanel />
      <BadgePanel />
    </div>
  </section>
);

export default OperationsSection;
