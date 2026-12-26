"use client";

import { useEffect } from 'react';
import { useUiStore } from '@/store/uiStore';

export default function NewsletterModal() {
  const { isNewsletterModalOpen, openNewsletterModal, closeNewsletterModal } = useUiStore();

  useEffect(() => {
    // Show modal after 2 seconds initially, only if it hasn't been shown before
    // We can use a simple sessionStorage check so it doesn't pop up on every page load
    const hasSeenModal = sessionStorage.getItem('hasSeenNewsletterModal');
    
    if (!hasSeenModal) {
      const timer = setTimeout(() => {
        openNewsletterModal();
        sessionStorage.setItem('hasSeenNewsletterModal', 'true');
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, [openNewsletterModal]);

  if (!isNewsletterModalOpen) return null;

  return (
    <div id="popupModal" className="popup" style={{ display: 'flex' }}>
        <div className="popup-content">
            <span className="close-btn" onClick={closeNewsletterModal}>&times;</span>
            <h2>Get 10% off your first order when you sign up to receive our newsletters!</h2>
            <form id="subscriptionForm" onSubmit={(e) => { e.preventDefault(); closeNewsletterModal(); }}>
                <label htmlFor="email">Enter your email:</label>
                <input type="email" id="email" name="email" placeholder="Your email..." required />
                <button type="submit">SUBSCRIBE</button>
            </form>
        </div>
    </div>
  );
}
