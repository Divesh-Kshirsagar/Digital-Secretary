import { create } from "zustand";
import { persist } from "zustand/middleware";

interface OrgStore {
  activeOrgId: string | null;
  setActiveOrgId: (id: string | null) => void;
}

export const useOrgStore = create<OrgStore>()(
  persist(
    (set) => ({
      activeOrgId: null,
      setActiveOrgId: (id) => set({ activeOrgId: id }),
    }),
    { name: "ds-active-org" }
  )
);
