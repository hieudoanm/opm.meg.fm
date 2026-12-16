export const SITE_NAME = 'opm.meg.fm';
export const SITE_TITLE = 'opm.meg.fm — OPM-MEG foundation model';
export const SITE_URL = 'https://hieudoanm.github.io/opm.meg.fm/';
export const BASE_PATH =
  process.env.NODE_ENV === 'production' ? '/opm.meg.fm' : '';
export const GITHUB_URL = 'https://github.com/hieudoanm/opm.meg.fm';

export const SITE_DESCRIPTION =
  'opm.meg.fm is the OPM-MEG foundation model repo: an OpenNeuro training pipeline that turns public optically-pumped-magnetometer MEG datasets into encoder checkpoints, plus a small inference package for geometry-aware embeddings.';

export const OG_IMAGE = {
  url: `${SITE_URL}og.png`,
  width: 1200,
  height: 630,
  alt: 'opm.meg.fm — OPM-MEG foundation model social card',
};

export const JSON_LD = {
  '@context': 'https://schema.org',
  '@graph': [
    {
      '@type': 'WebSite',
      '@id': `${SITE_URL}#website`,
      name: SITE_NAME,
      url: SITE_URL,
      description: SITE_DESCRIPTION,
      inLanguage: 'en',
    },
    {
      '@type': 'SoftwareApplication',
      '@id': `${SITE_URL}#software`,
      name: SITE_NAME,
      applicationCategory: 'ScientificApplication',
      operatingSystem: 'Any',
      url: SITE_URL,
      description: SITE_DESCRIPTION,
      codeRepository: GITHUB_URL,
      isAccessibleForFree: true,
      offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' },
    },
  ],
};
