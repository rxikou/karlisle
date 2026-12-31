import { create } from 'zustand';
import type { Slug } from '@/data/perfumes';

export type PanelName = 'menu' | 'bag';

interface UiStore {
  panel: PanelName | null;
  openPanel: (panel: PanelName) => void;
  closePanel: (panel: PanelName) => void;
  /** The perfume shown on the first screen. The menu opens with the same bottle. */
  shown: Slug;
  show: (slug: Slug) => void;
  /** The name pointed at in the menu, until the menu is opened again. */
  pointed: Slug | null;
  point: (slug: Slug) => void;
  /** Read aloud by screen readers. */
  message: string;
  say: (message: string) => void;
}

export const useUi = create<UiStore>((set) => ({
  panel: null,
  openPanel: (panel) => set({ panel, pointed: null }),
  closePanel: (panel) => set((state) => (state.panel === panel ? { panel: null } : state)),
  shown: 'ylang-sunrise',
  show: (shown) => set({ shown }),
  pointed: null,
  point: (pointed) => set({ pointed }),
  message: '',
  say: (message) => set({ message }),
}));
