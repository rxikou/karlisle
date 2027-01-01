import type { Metadata } from 'next';
import type { StaticImageData } from 'next/image';

/** What apps show when someone shares a link. Without a picture, they show the six bottles. */
export const share = (title: string, picture?: StaticImageData, alt?: string): Metadata['openGraph'] => ({
  type: 'website',
  siteName: 'Karlisle',
  title,
  ...(picture && { images: [{ url: picture.src, width: picture.width, height: picture.height, alt }] }),
});
