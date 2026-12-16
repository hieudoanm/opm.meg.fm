import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import CTA from '../CTA';

const base = {
  title: 'Ready to download?',
  description: 'Pick an artifact.',
  primary: { label: 'Get started', href: '/download' },
};

describe('CTA', () => {
  it('renders title, description and the primary link', () => {
    render(<CTA {...base} />);
    expect(
      screen.getByRole('heading', { name: 'Ready to download?' })
    ).toBeInTheDocument();
    expect(screen.getByText('Pick an artifact.')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Get started' })).toHaveAttribute(
      'href',
      '/download'
    );
  });

  it('renders an external primary link with target _blank and noreferrer', () => {
    render(
      <CTA
        {...base}
        primary={{
          label: 'GitHub',
          href: 'https://github.com/x',
          external: true,
        }}
      />
    );
    const link = screen.getByRole('link', { name: 'GitHub' });
    expect(link).toHaveAttribute('target', '_blank');
    expect(link).toHaveAttribute('rel', 'noreferrer');
  });

  it('renders a plain anchor for hash hrefs', () => {
    render(<CTA {...base} primary={{ label: 'Jump', href: '#top' }} />);
    expect(screen.getByRole('link', { name: 'Jump' })).toHaveAttribute(
      'href',
      '#top'
    );
  });

  it('renders the secondary link when provided', () => {
    render(
      <CTA
        {...base}
        secondary={{ label: 'Docs', href: '/docs/', external: false }}
      />
    );
    expect(screen.getByRole('link', { name: 'Docs' })).toBeInTheDocument();
  });

  it('omits the secondary button when not provided', () => {
    render(<CTA {...base} />);
    expect(screen.getAllByRole('link')).toHaveLength(1);
  });

  it('renders a ReactNode description', () => {
    render(
      <CTA
        {...base}
        description={<span data-testid="rich">rich description</span>}
      />
    );
    expect(screen.getByTestId('rich')).toBeInTheDocument();
  });
});
