import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import SectionHead from '../SectionHead';

describe('SectionHead', () => {
  it('renders the title and description', () => {
    render(<SectionHead title="Choose an artifact" description="Pick one." />);
    expect(
      screen.getByRole('heading', { name: 'Choose an artifact' })
    ).toBeInTheDocument();
    expect(screen.getByText('Pick one.')).toBeInTheDocument();
  });

  it('renders a ReactNode description', () => {
    render(
      <SectionHead
        title="T"
        description={<span data-testid="desc">rich text</span>}
      />
    );
    expect(screen.getByTestId('desc')).toBeInTheDocument();
  });
});
