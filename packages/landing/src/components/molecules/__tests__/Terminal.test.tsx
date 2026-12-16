import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Terminal from '../Terminal';

describe('Terminal', () => {
  it('renders each line inside a pre/code block', () => {
    const { container } = render(<Terminal lines={['hello', 'world']} />);
    const pres = container.querySelectorAll('pre');
    expect(pres).toHaveLength(2);
    expect(pres[0]).toHaveTextContent('hello');
    expect(pres[1]).toHaveTextContent('world');
  });

  it('marks shell prompts with data-prefix and tokenizes the command', () => {
    const { container } = render(<Terminal lines={['$ uv sync']} />);
    const pre = container.querySelector('pre');
    expect(pre).toHaveAttribute('data-prefix', '$');
    expect(pre).toHaveTextContent('uv');
    expect(pre).toHaveTextContent('sync');
  });

  it('supports > and # prompt characters', () => {
    const { container } = render(
      <Terminal lines={['> python train.py', '# root command']} />
    );
    const pres = container.querySelectorAll('pre');
    expect(pres[0]).toHaveAttribute('data-prefix', '>');
    expect(pres[1]).toHaveAttribute('data-prefix', '#');
  });

  it('highlights flags, strings, keys and urls', () => {
    const { container } = render(
      <Terminal
        lines={[
          '$ run --epochs 3 --name "my run" https://example.com',
          'TOKEN=abc123',
        ]}
      />
    );
    const spans = container.querySelectorAll('span');
    const classes = Array.from(spans).map((s) => s.className);
    expect(classes.some((c) => c.includes('text-gray-400'))).toBe(true); // flag
    expect(classes.some((c) => c.includes('text-gray-300'))).toBe(true); // str/key
    expect(screen.getByText('https://example.com')).toBeInTheDocument();
  });

  it('highlights error keywords in red', () => {
    const { container } = render(
      <Terminal lines={['fatal: something failed']} />
    );
    const err = container.querySelector('.text-red-400');
    expect(err).toHaveTextContent('fatal');
  });

  it('renders bracket punctuation as dim tokens', () => {
    const { container } = render(<Terminal lines={['call foo(bar)']} />);
    expect(container.querySelector('.text-base-content\\/50')).not.toBeNull();
  });

  it('applies a custom className', () => {
    const { container } = render(
      <Terminal lines={['x']} className="extra-class" />
    );
    expect(container.querySelector('.mockup-code')).toHaveClass('extra-class');
  });

  it('handles lines that start with a prompt but no command word', () => {
    const { container } = render(<Terminal lines={['$ --flag only']} />);
    const pre = container.querySelector('pre');
    expect(pre).toHaveAttribute('data-prefix', '$');
    expect(pre).toHaveTextContent('--flag');
  });
});
