import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Home from '../page';

describe('Home page', () => {
  it('renders the hero with project stats', () => {
    render(<Home />);
    expect(
      screen.getByRole('heading', {
        level: 1,
        name: 'One encoder for magnetoencephalography.',
      })
    ).toBeInTheDocument();
    expect(
      screen.getAllByText('OPM dataset in registry').length
    ).toBeGreaterThanOrEqual(1);
    expect(screen.getByText('benchmark tasks')).toBeInTheDocument();
    expect(screen.getByText('published checkpoints')).toBeInTheDocument();
  });

  it('renders the editorial sections', () => {
    render(<Home />);
    for (const title of [
      'Goal',
      'Data',
      'Model',
      'Inference',
      'Platform',
      'Status',
    ]) {
      expect(
        screen.getAllByRole('heading', { name: title }).length
      ).toBeGreaterThanOrEqual(1);
    }
  });

  it('renders the OpenNeuro pipeline stages', () => {
    render(<Home />);
    for (const title of [
      'Catalog',
      'Production',
      'Targeted',
      'Shards',
      'Train',
    ]) {
      expect(screen.getAllByText(title).length).toBeGreaterThanOrEqual(1);
    }
    expect(
      screen.getByText('From OpenNeuro snapshot to encoder checkpoint')
    ).toBeInTheDocument();
  });

  it('renders the corpus facts and honest status', () => {
    render(<Home />);
    expect(screen.getAllByText('ds005107').length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/v0\.0\.1 scaffold/)).toBeInTheDocument();
    expect(screen.getByText('8 tasks declared.')).toBeInTheDocument();
  });

  it('renders features and the closing CTA', () => {
    render(<Home />);
    expect(
      screen.getByRole('heading', {
        name: 'Built for reuse, not overclaiming',
      })
    ).toBeInTheDocument();
    expect(
      screen.getByRole('heading', {
        name: 'One repo: pipeline in, embeddings out',
      })
    ).toBeInTheDocument();
    expect(
      screen.getByRole('link', { name: 'Read the package README' })
    ).toHaveAttribute(
      'href',
      'https://github.com/hieudoanm/opm.meg.fm/blob/master/packages/libs/model/README.md'
    );
  });
});
