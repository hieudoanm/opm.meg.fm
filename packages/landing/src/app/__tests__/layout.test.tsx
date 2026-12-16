import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import RootLayout from '../layout';

describe('RootLayout', () => {
  it('renders the navbar, children and footer', () => {
    render(
      <RootLayout>
        <main data-testid="page">page content</main>
      </RootLayout>
    );
    expect(screen.getByTestId('page')).toBeInTheDocument();
    expect(
      screen.getByRole('navigation', { name: 'Mobile' })
    ).toBeInTheDocument();
    expect(
      screen.getByRole('navigation', { name: 'Footer' })
    ).toBeInTheDocument();
    expect(
      screen.getByText(/OPM-MEG foundation model/)
    ).toBeInTheDocument();
  });
});
