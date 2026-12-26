"use client";

import { useUiStore } from '@/store/uiStore';
import Link from 'next/link';

export default function Toast() {
  const { toast, clearToast } = useUiStore();

  if (!toast) return null;

  return (
    <div className="luxury-toast">
      <div className="toast-content">
        <span className="toast-icon">✓</span>
        <div>
          <p className="toast-title">{toast.title}</p>
          {toast.description && <p className="toast-desc">{toast.description}</p>}
        </div>
      </div>
      <div className="toast-actions">
        <Link href="/cart" className="toast-link" onClick={clearToast}>
          VIEW BAG
        </Link>
        <button className="toast-close" onClick={clearToast} aria-label="Close notification">
          &times;
        </button>
      </div>
    </div>
  );
}
