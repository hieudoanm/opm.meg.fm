import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Hero from '../Hero';

const base = {
  title: 'Download the model.',
  description: 'A foundation model for OPM-MEG recordings.',
  primary: {
    label: 'Open releases',
    href: 'https://example.com',
    external: true,
  },
  stats: [
    { value: '91k', label: 'grayordinates' },
    { value: '16', label: 'frames' },
  ],
};

describe('Hero', () => {
  it('renders title, description, stats and the primary CTA', () => {
    render(<Hero {...base} />);
    expect(
      screen.getByRole('heading', { level: 1, name: 'Download the model.' })
    ).toBeInTheDocument();
    expect(
      screen.getByText('A foundation model for OPM-MEG recordings.')
    ).toBeInTheDocument();
    expect(screen.getByText('91k')).toBeInTheDocument();
    expect(screen.getByText('frames')).toBeInTheDocument();
    const link = screen.getByRole('link', { name: 'Open releases' });
    expect(link).toHaveAttribute('href', 'https://example.com');
    expect(link).toHaveAttribute('target', '_blank');
  });

  it('renders the secondary link when provided', () => {
    render(<Hero {...base} secondary={{ label: 'Jump', href: '#download' }} />);
    expect(screen.getByRole('link', { name: 'Jump' })).toHaveAttribute(
      'href',
      '#download'
    );
  });

  it('uses next/link for internal non-hash hrefs', () => {
    render(<Hero {...base} primary={{ label: 'Docs', href: '/docs' }} />);
    expect(screen.getByRole('link', { name: 'Docs' })).toBeInTheDocument();
  });

  it('renders children alongside the copy', () => {
    render(
      <Hero {...base}>
        <div data-testid="panel">panel</div>
      </Hero>
    );
    expect(screen.getByTestId('panel')).toBeInTheDocument();
  });
});
