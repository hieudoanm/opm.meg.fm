import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Navbar from '../Navbar';

const base = {
  logoSrc: '/logo.svg',
  links: [
    { label: 'Download', href: '#download' },
    { label: 'Architecture', href: '#architecture' },
  ],
  githubUrl: 'https://github.com/hieudoanm/opm.meg.fm',
};

describe('Navbar', () => {
  it('renders the logo image and GitHub link', () => {
    const { container } = render(<Navbar {...base} />);
    expect(container.querySelector('img')).toHaveAttribute('src', '/logo.svg');
    const github = screen.getAllByRole('link', { name: 'GitHub' })[0];
    expect(github).toHaveAttribute('href', base.githubUrl);
    expect(github).toHaveAttribute('target', '_blank');
  });

  it('renders desktop nav links', () => {
    render(<Navbar {...base} />);
    const links = screen.getAllByRole('link', { name: 'Download' });
    expect(links.length).toBeGreaterThanOrEqual(1);
    expect(links[0]).toHaveAttribute('href', '#download');
    expect(
      screen.getAllByRole('link', { name: 'Architecture' }).length
    ).toBeGreaterThanOrEqual(1);
  });

  it('renders internal links via next/link', () => {
    render(<Navbar {...base} links={[{ label: 'Docs', href: '/docs' }]} />);
    expect(screen.getAllByRole('link', { name: 'Docs' })[0]).toHaveAttribute(
      'href',
      '/docs'
    );
  });

  it('renders without a logo when logoSrc is omitted', () => {
    const { container } = render(<Navbar {...base} logoSrc={undefined} />);
    expect(container.querySelector('img')).toBeNull();
  });

  it('opens and closes a dropdown group', () => {
    render(
      <Navbar
        {...base}
        groups={[
          {
            label: 'Resources',
            items: [{ label: 'Paper', href: '/paper' }],
          },
        ]}
      />
    );
    const toggle = screen.getByRole('button', { name: /Resources/ });
    expect(toggle).toHaveAttribute('aria-expanded', 'false');

    fireEvent.click(toggle);
    expect(toggle).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByRole('link', { name: 'Paper' })).toBeInTheDocument();

    fireEvent.click(toggle);
    expect(
      screen.queryByRole('link', { name: 'Paper' })
    ).not.toBeInTheDocument();
  });

  it('closes the dropdown after navigating to an item', () => {
    render(
      <Navbar
        {...base}
        groups={[
          {
            label: 'Resources',
            items: [{ label: 'Paper', href: '/paper' }],
          },
        ]}
      />
    );
    fireEvent.click(screen.getByRole('button', { name: /Resources/ }));
    fireEvent.click(screen.getByRole('link', { name: 'Paper' }));
    expect(
      screen.queryByRole('link', { name: 'Paper' })
    ).not.toBeInTheDocument();
  });

  it('renders the mobile nav with icon links', () => {
    render(<Navbar {...base} />);
    const mobile = screen.getByRole('navigation', { name: 'Mobile' });
    expect(mobile).toBeInTheDocument();
    const links = mobile.querySelectorAll('a');
    expect(links.length).toBeGreaterThanOrEqual(3); // GitHub + 2 links
    expect(links[0]).toHaveAttribute('aria-label', 'GitHub');
  });
});
