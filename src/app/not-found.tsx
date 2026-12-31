import type { Metadata } from 'next';
import Link from 'next/link';

export const metadata: Metadata = { title: 'Page not found' };

export default function NotFound() {
  return (
    <section className="message paper">
      <h1 className="flat">This page isn’t here</h1>
      <p className="flat">The link may be old, or the address may have a typing mistake.</p>
      <Link className="btn" href="/">
        See the six perfumes
      </Link>
    </section>
  );
}
