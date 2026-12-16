import type { MetadataRoute } from 'next';
import { BASE_PATH, SITE_DESCRIPTION, SITE_NAME, SITE_TITLE } from '@/lib/seo';

export const dynamic = 'force-static';

const manifest = (): MetadataRoute.Manifest => ({
  name: SITE_TITLE,
  short_name: SITE_NAME,
  description: SITE_DESCRIPTION,
  start_url: `${BASE_PATH}/`,
  scope: `${BASE_PATH}/`,
  display: 'standalone',
  background_color: '#FAFAFA',
  theme_color: '#181818',
  icons: [
    { src: `${BASE_PATH}/favicon.ico`, sizes: 'any', type: 'image/x-icon' },
    { src: `${BASE_PATH}/logo.svg`, sizes: 'any', type: 'image/svg+xml' },
    { src: `${BASE_PATH}/logo.png`, sizes: '2048x2048', type: 'image/png' },
  ],
});

export default manifest;
