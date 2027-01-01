// First, so the styles of each part can build on it
import './globals.css';
import type { Metadata } from 'next';
import localFont from 'next/font/local';
import { Bag } from '@/components/Bag';
import { Banner } from '@/components/Banner';
import { BANNER_SCRIPT } from '@/components/bannerScript';
import { Footer, QuietFooter } from '@/components/Footer';
import { Header } from '@/components/Header';
import { Menu } from '@/components/Menu';
import { PageMotion } from '@/components/PageMotion';
import { ShopOnly } from '@/components/ShopOnly';
import { Status } from '@/components/Status';
import { Waves } from '@/components/Waves';

const jost = localFont({ src: './fonts/Jost.woff2', weight: '100 900', variable: '--font-jost' });

// Jost has no peso sign, so ₱ alone comes from Hanken Grotesk
const peso = localFont({
  src: './fonts/Peso.woff2',
  weight: '100 900',
  variable: '--font-peso',
  adjustFontFallback: false,
  declarations: [{ prop: 'unicode-range', value: 'U+20B1' }],
});

export const metadata: Metadata = {
  // Shared links need the full address of their picture
  metadataBase: new URL('https://karlisle.vercel.app'),
  title: { default: 'Karlisle', template: '%s | Karlisle' },
  description: 'Six perfumes from places and plants in the Philippines, in one glass bottle with a cap carved in waves.',
  openGraph: { type: 'website', siteName: 'Karlisle' },
  twitter: { card: 'summary_large_image' },
};

export default function RootLayout({ children }: LayoutProps<'/'>) {
  return (
    <html
      lang="en"
      className={`${jost.variable} ${peso.variable}`}
      data-scroll-behavior="smooth"
      suppressHydrationWarning
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: BANNER_SCRIPT }} />
      </head>
      <body>
        <a className="skip" href="#main">
          Skip to content
        </a>
        <ShopOnly>
          <Waves />
        </ShopOnly>
        <Banner />
        <Header />
        <main id="main" tabIndex={-1}>
          {children}
        </main>
        <PageMotion />
        <ShopOnly instead={<QuietFooter />}>
          <Footer />
          <Menu />
        </ShopOnly>
        <Bag />
        <Status />
      </body>
    </html>
  );
}
