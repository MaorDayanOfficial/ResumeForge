'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { motion, AnimatePresence } from 'framer-motion';
import { Plus, Search, FileText, Trash2, Copy, ArrowUpRight } from 'lucide-react';
import { useStore } from '@/lib/store';
import { timeAgo, cn } from '@/lib/utils';

const TPL_NAMES: Record<string, string> = {
  'professional-clean': 'Professional', 'cyber-dark': 'Cyber Dark', 'modern-minimal': 'Minimal',
  'tech-developer': 'Developer', 'executive-premium': 'Executive', 'creative-bold': 'Creative',
};

export default function ResumesPage() {
  const router = useRouter();
  const { resumes, fetchResumes, deleteResume, duplicateResume, loading } = useStore();
  const [q, setQ] = useState('');
  useEffect(() => { fetchResumes(); }, []);

  const list = resumes.filter(r =>
    !q || r.title?.toLowerCase().includes(q.toLowerCase()) || r.target_job_title?.toLowerCase().includes(q.toLowerCase())
  );

  return (
    <div className="h-full overflow-y-auto">
      <div className="max-w-5xl mx-auto px-8 py-8">
        <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} className="flex items-end justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold font-display tracking-tight text-surface-50">Resumes</h1>
            <p className="text-surface-500 text-sm mt-0.5">
              {resumes.length === 0 ? 'Create your first resume' : `${resumes.length} resume${resumes.length !== 1 ? 's' : ''}`}
            </p>
          </div>
          <Link href="/resumes/new" className="btn-primary"><Plus className="w-4 h-4" /> New Resume</Link>
        </motion.div>

        {resumes.length > 2 && (
          <div className="relative mb-6">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-surface-500" />
            <input className="input pl-9" placeholder="Search..." value={q} onChange={e => setQ(e.target.value)} />
          </div>
        )}

        {loading && !resumes.length ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[1, 2, 3].map(i => (
              <div key={i} className="card h-36 animate-pulse">
                <div className="h-4 bg-surface-800 rounded w-2/3 mb-3" />
                <div className="h-3 bg-surface-800 rounded w-1/3" />
              </div>
            ))}
          </div>
        ) : !list.length ? (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-center py-24">
            <div className="w-14 h-14 bg-surface-800/60 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <FileText className="w-6 h-6 text-surface-500" />
            </div>
            <h3 className="font-semibold text-surface-300 mb-1">{q ? 'No results' : 'No resumes yet'}</h3>
            <p className="text-sm text-surface-500 mb-5">{q ? 'Try different terms' : 'Create your first AI-powered resume'}</p>
            {!q && <Link href="/resumes/new" className="btn-primary"><Plus className="w-4 h-4" /> Create Resume</Link>}
          </motion.div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <AnimatePresence mode="popLayout">
              {list.map((r, i) => (
                <motion.div key={r.id} layout
                  initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ delay: i * 0.03 }}
                  className="card hover:ring-surface-700 hover:shadow-elevated transition-all cursor-pointer group relative active:scale-[0.99]"
                  onClick={() => router.push(`/resumes/${r.id}`)}
                >
                  <div className="flex items-start justify-between gap-3 mb-3">
                    <div className="flex-1 min-w-0">
                      <h3 className="font-semibold text-[15px] text-surface-100 truncate group-hover:text-brand-300 transition-colors">
                        {r.title}
                      </h3>
                      <div className="flex items-center gap-2 mt-0.5">
                        <span className="text-[10px] px-1.5 rounded bg-surface-800 text-surface-500 ring-1 ring-surface-700/50">
                          {TPL_NAMES[r.template_id] || r.template_id}
                        </span>
                        {r.target_job_title && (
                          <p className="text-xs text-surface-500 truncate">{r.target_job_title}</p>
                        )}
                      </div>
                    </div>
                    {r.ats_score != null && (
                      <span className={cn(
                        'inline-flex items-center text-xs font-medium px-2 py-0.5 rounded-full ring-1',
                        r.ats_score >= 80 ? 'bg-emerald-500/10 text-emerald-400 ring-emerald-500/20' :
                        r.ats_score >= 60 ? 'bg-amber-500/10 text-amber-400 ring-amber-500/20' :
                        'bg-red-500/10 text-red-400 ring-red-500/20'
                      )}>
                        ATS {r.ats_score}
                      </span>
                    )}
                  </div>

                  <div className="flex items-center justify-between mt-4 pt-3 border-t border-white/[.04]">
                    <span className="text-[11px] text-surface-500">{r.updated_at ? timeAgo(r.updated_at) : ''}</span>
                    <div className="flex gap-0.5 opacity-0 group-hover:opacity-100 transition-opacity" onClick={e => e.stopPropagation()}>
                      <button onClick={() => duplicateResume(r.id)} className="p-1.5 text-surface-400 hover:text-surface-200 hover:bg-surface-800 rounded-lg transition-all" title="Duplicate">
                        <Copy className="w-3.5 h-3.5" />
                      </button>
                      <button onClick={async () => { if (confirm('Delete this resume?')) await deleteResume(r.id); }}
                        className="p-1.5 text-surface-400 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-all" title="Delete">
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                  <ArrowUpRight className="absolute top-4 right-4 w-4 h-4 text-surface-700 opacity-0 group-hover:opacity-100 group-hover:text-brand-400 transition-all" />
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        )}
      </div>
    </div>
  );
}
