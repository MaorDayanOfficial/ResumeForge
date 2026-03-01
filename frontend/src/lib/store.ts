import { create } from 'zustand';
import api from './api';

export interface Resume {
  id: string; title: string; slug?: string; status: string;
  template_id: string; target_job_title?: string; target_company?: string;
  personal_info?: Record<string, any>; summary?: string;
  experience?: any[]; education?: any[]; skills?: any[];
  projects?: any[]; certifications?: any[]; languages?: any[];
  awards?: any[]; style_config?: Record<string, any>;
  ats_score?: number; ats_details?: any; version?: number;
  created_at?: string; updated_at?: string;
}

export type ToastT = { id: string; msg: string; type: 'ok' | 'err' | 'info' };

interface S {
  resumes: Resume[]; loading: boolean;
  fetchResumes: () => Promise<void>;
  deleteResume: (id: string) => Promise<void>;
  duplicateResume: (id: string) => Promise<Resume>;

  current: Resume | null; dirty: boolean; saving: boolean; lastSaved: number | null;
  loadResume: (id: string) => Promise<void>;
  set: (field: string, value: any) => void;
  setPi: (field: string, value: string) => void;
  save: () => Promise<void>;

  toasts: ToastT[];
  toast: (msg: string, type?: 'ok' | 'err' | 'info') => void;
  dismissToast: (id: string) => void;
}

export const useStore = create<S>((set, get) => ({
  resumes: [], loading: false,

  fetchResumes: async () => {
    set({ loading: true });
    try { set({ resumes: await api.get<Resume[]>('/resumes'), loading: false }); }
    catch (e: any) { set({ loading: false }); get().toast(e.message, 'err'); }
  },

  deleteResume: async (id) => {
    await api.del(`/resumes/${id}`);
    set(s => ({ resumes: s.resumes.filter(r => r.id !== id) }));
    get().toast('Deleted', 'info');
  },

  duplicateResume: async (id) => {
    const c = await api.post<Resume>(`/resumes/${id}/duplicate`);
    set(s => ({ resumes: [c, ...s.resumes] }));
    get().toast('Duplicated', 'ok');
    return c;
  },

  current: null, dirty: false, saving: false, lastSaved: null,

  loadResume: async (id) => {
    set({ current: await api.get<Resume>(`/resumes/${id}`), dirty: false, lastSaved: null });
  },

  set: (field, value) => set(s => ({
    current: s.current ? { ...s.current, [field]: value } : null, dirty: true,
  })),

  setPi: (field, value) => set(s => ({
    current: s.current ? {
      ...s.current,
      personal_info: { ...(s.current.personal_info || {}), [field]: value },
    } : null,
    dirty: true,
  })),

  save: async () => {
    const c = get().current;
    if (!c) return;
    set({ saving: true });
    try {
      const u = await api.put<Resume>(`/resumes/${c.id}`, c);
      set({ current: u, dirty: false, saving: false, lastSaved: Date.now() });
    } catch (e: any) {
      set({ saving: false }); get().toast('Save failed: ' + e.message, 'err');
    }
  },

  toasts: [],
  toast: (msg, type = 'ok') => {
    const id = crypto.randomUUID();
    set(s => ({ toasts: [...s.toasts, { id, msg, type }] }));
    setTimeout(() => get().dismissToast(id), 3200);
  },
  dismissToast: (id) => set(s => ({ toasts: s.toasts.filter(t => t.id !== id) })),
}));

