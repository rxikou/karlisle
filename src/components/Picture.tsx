import { getImageProps, type StaticImageData } from 'next/image';

interface Props {
  alt: string;
  wide: StaticImageData;
  wideSizes: string;
  /** Used on phones instead. */
  tall: StaticImageData;
  tallSizes: string;
  /** The first picture of a page, so it loads before everything else. */
  first?: boolean;
}

export function Picture({ alt, wide, wideSizes, tall, tallSizes, first }: Props) {
  const shared = { alt, loading: first ? 'eager' : 'lazy', fetchPriority: first ? 'high' : 'auto' } as const;
  const { props: phone } = getImageProps({ ...shared, src: tall, sizes: tallSizes });
  const { props: computer } = getImageProps({ ...shared, src: wide, sizes: wideSizes });
  return (
    <picture>
      <source
        media="(max-width: 900px)"
        srcSet={phone.srcSet}
        sizes={phone.sizes}
        width={phone.width}
        height={phone.height}
      />
      <img {...computer} alt={alt} />
    </picture>
  );
}
