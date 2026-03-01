// ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
// api.ts — Typed API client
// ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

const BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const API = `${BASE}/api/v1`;

async function req<T>(method: string, path: string, body?: any): Promise<T> {
  const opts: RequestInit = { method, headers: { 'Content-Type': 'application/json' } };
  if (body) opts.body = JSON.stringify(body);
  const r = await fetch(`${API}${path}`, opts);
  if (!r.ok) {
    const e = await r.json().catch(() => ({ detail: r.statusText }));
    throw new Error(e.detail || `${r.status}`);
  }
  if (r.status === 204) return {} as T;
  return r.json();
}

const api = {
  get: <T>(p: string) => req<T>('GET', p),
  post: <T>(p: string, b?: any) => req<T>('POST', p, b),
  put: <T>(p: string, b?: any) => req<T>('PUT', p, b),
  del: <T>(p: string) => req<T>('DELETE', p),
  upload: async <T>(path: string, file: File): Promise<T> => {
    const fd = new FormData(); fd.append('file', file);
    const r = await fetch(`${API}${path}`, { method: 'POST', body: fd });
    if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail || 'Upload failed');
    return r.json();
  },
  download: async (path: string, filename: string) => {
    const r = await fetch(`${API}${path}`, { method: 'POST' });
    if (!r.ok) {
      // Read the actual error from backend
      const err = await r.json().catch(() => ({ detail: `Export failed (${r.status})` }));
      throw new Error(err.detail || `Export failed (${r.status})`);
    }
    const blob = await r.blob();
    if (blob.size === 0) throw new Error('Export returned empty file');
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
    a.download = filename; a.click(); URL.revokeObjectURL(a.href);
  },
  health: () => fetch(`${BASE}/api/health`).then(r => r.json()).catch(() => null),
};

export default api;
export { BASE, API };
