import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import OperationsSection from '../OperationsSection';

describe('OperationsSection', () => {
  it('lists the OPM-MEG dataset registry', () => {
    render(<OperationsSection />);
    expect(
      screen.getByRole('heading', {
        name: 'OPM-MEG datasets in the registry',
      })
    ).toBeInTheDocument();
    expect(screen.getByText('ds005107')).toBeInTheDocument();
    expect(screen.getByText('OPM-FACE')).toBeInTheDocument();
    expect(
      screen.getByText(/1 schema-checked public datasets/)
    ).toBeInTheDocument();
    expect(
      screen.getByRole('link', { name: 'Inspect the full registry' })
    ).toHaveAttribute(
      'href',
      'https://github.com/hieudoanm/opm.meg.fm/blob/master/packages/pipelines/opm.meg/configs/catalog/openneuro_meg.yaml'
    );
  });

  it('shows a flat shield badge for every workflow', () => {
    render(<OperationsSection />);
    const names = [
      'OpenNeuro MEG catalog',
      'OpenNeuro production',
      'Targeted MEG preprocess',
      'Preprocess MEG shards',
      'Train foundation model',
    ];
    for (const name of names) {
      expect(screen.getByText(name)).toBeInTheDocument();
    }
    const badges = screen.getAllByRole('img');
    expect(badges).toHaveLength(names.length);
    for (const badge of badges) {
      expect(badge).toHaveAttribute(
        'src',
        expect.stringContaining('shields.io')
      );
    }
  });
});
