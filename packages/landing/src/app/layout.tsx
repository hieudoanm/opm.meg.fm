import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import type { FC, ReactNode } from 'react';
import Footer from '@/components/molecules/Footer';
import Navbar from '@/components/molecules/Navbar';
import {
  BASE_PATH,
  GITHUB_URL,
  JSON_LD,
  OG_IMAGE,
  SITE_DESCRIPTION,
  SITE_NAME,
  SITE_TITLE,
  SITE_URL,
} from '@/lib/seo';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

const LOGO = `${BASE_PATH}/logo.svg`;

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  applicationName: SITE_NAME,
  title: {
    default: SITE_TITLE,
    template: `%s — ${SITE_NAME}`,
  },
  description: SITE_DESCRIPTION,
  keywords: [
    'MEG',
    'OPM-MEG',
    'optically pumped magnetometers',
    'magnetoencephalography',
    'neuroscience',
    'foundation model',
    'brain recordings',
    'embeddings',
    'transformer',
    'PyTorch',
    'OpenNeuro',
    'GitHub Actions',
  ],
  authors: [{ name: 'hieudoanm', url: GITHUB_URL }],
  creator: 'hieudoanm',
  publisher: 'hieudoanm',
  category: 'science',
  alternates: { canonical: SITE_URL },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  formatDetection: { email: false, telephone: false, address: false },
  openGraph: {
    siteName: SITE_NAME,
    type: 'website',
    locale: 'en_US',
    title: SITE_TITLE,
    description: SITE_DESCRIPTION,
    url: SITE_URL,
    images: [OG_IMAGE],
  },
  twitter: {
    card: 'summary_large_image',
    title: SITE_TITLE,
    description: SITE_DESCRIPTION,
    images: [OG_IMAGE.url],
  },
  icons: {
    icon: [
      { url: `${BASE_PATH}/favicon.svg`, type: 'image/svg+xml' },
      { url: `${BASE_PATH}/favicon.ico`, sizes: 'any' },
    ],
    apple: `${BASE_PATH}/logo.png`,
  },
  manifest: `${BASE_PATH}/manifest.webmanifest`,
};

const NAV_LINKS = [
  { label: 'Data', href: '#data' },
  { label: 'Pipeline', href: '#pipeline' },
  { label: 'Model', href: '#model' },
  { label: 'Inference', href: '#inference' },
  { label: 'Status', href: '#status' },
];

interface RootLayoutProps {
  children: ReactNode;
}

const RootLayout: FC<RootLayoutProps> = ({ children }) => (
  <html lang="en" suppressHydrationWarning className={inter.className}>
    <body className="bg-base-100 text-base-content m-0 leading-relaxed">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(JSON_LD) }}
      />
      <Navbar logoSrc={LOGO} links={NAV_LINKS} githubUrl={GITHUB_URL} />
      {children}
      <Footer
        name="opm.meg.fm"
        tagline="OPM-MEG foundation model"
        githubUrl={GITHUB_URL}
      />
    </body>
  </html>
);

export default RootLayout;
