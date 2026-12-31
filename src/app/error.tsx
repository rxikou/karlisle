'use client';

import { useEffect } from 'react';

export default function ErrorPage({ error, retry }: { error: unknown; retry: () => void }) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <section className="message paper">
      <h1 className="flat">This page didn’t load</h1>
      <p className="flat">Something went wrong on our side. Your bag is safe. Please try again.</p>
      <button type="button" className="btn" onClick={() => retry()}>
        Try again
      </button>
    </section>
  );
}
