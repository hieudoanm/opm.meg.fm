import { render, screen } from '@testing-library/react';
import { PiBrain } from 'react-icons/pi';
import { describe, expect, it } from 'vitest';
import Features from '../Features';

const features = [
  { title: 'One', body: 'First body.', icon: PiBrain },
  { title: 'Two', body: 'Second body.', icon: PiBrain },
];

describe('Features', () => {
  it('renders the section heading, description and feature cards', () => {
    render(
      <Features
        title="Why it matters"
        description="Because."
        features={features}
      />
    );
    expect(
      screen.getByRole('heading', { name: 'Why it matters' })
    ).toBeInTheDocument();
    expect(screen.getByText('Because.')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'One' })).toBeInTheDocument();
    expect(screen.getByText('Second body.')).toBeInTheDocument();
  });

  it('renders an empty grid when no features are provided', () => {
    const { container } = render(
      <Features title="T" description="D" features={[]} />
    );
    expect(container.querySelectorAll('article')).toHaveLength(0);
  });
});
