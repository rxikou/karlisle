"use client";

import { useEffect } from 'react';

export default function ErrorPage({
  error,
  retry,
}: {
  error: unknown;
  retry: () => void;
}) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <main className="cart-empty-state">
      <h1>WE COULD NOT LOAD THIS PAGE</h1>
      <p>The boutique did not answer in time. Please try again in a moment.</p>
      <button type="button" className="browse-catalog-btn" onClick={() => retry()}>
        TRY AGAIN
      </button>
    </main>
  );
}
