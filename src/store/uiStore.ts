import { create } from 'zustand';

interface ToastMessage {
  id: string;
  title: string;
  description?: string;
}

interface UiStore {
  isNewsletterModalOpen: boolean;
  openNewsletterModal: () => void;
  closeNewsletterModal: () => void;
  isMobileMenuOpen: boolean;
  toggleMobileMenu: () => void;
  closeMobileMenu: () => void;
  toast: ToastMessage | null;
  showToast: (title: string, description?: string) => void;
  clearToast: () => void;
}

export const useUiStore = create<UiStore>((set) => ({
  isNewsletterModalOpen: false,
  openNewsletterModal: () => set({ isNewsletterModalOpen: true }),
  closeNewsletterModal: () => set({ isNewsletterModalOpen: false }),
  isMobileMenuOpen: false,
  toggleMobileMenu: () => set((s) => ({ isMobileMenuOpen: !s.isMobileMenuOpen })),
  closeMobileMenu: () => set({ isMobileMenuOpen: false }),
  toast: null,
  showToast: (title: string, description?: string) => {
    const id = Math.random().toString();
    set({ toast: { id, title, description } });
    setTimeout(() => {
      set((state) => (state.toast?.id === id ? { toast: null } : state));
    }, 3500);
  },
  clearToast: () => set({ toast: null }),
}));
