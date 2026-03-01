'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { motion } from 'framer-motion';
import { Upload, Sparkles, Check, Linkedin, FileText, Loader2 } from 'lucide-react';
import api from '@/lib/api';
import { useStore } from '@/lib/store';

const templates = [
  { id: 'professional-clean', name: 'Professional', desc: 'Clean ATS-optimized', color: 'from-blue-500/20 to-indigo-500/20' },
  { id: 'modern-minimal', name: 'Minimal', desc: 'Sleek & modern', color: 'from-surface-700/40 to-surface-800/40' },
  { id: 'tech-developer', name: 'Developer', desc: 'For engineers', color: 'from-emerald-500/20 to-teal-500/20' },
  { id: 'executive-premium', name: 'Executive', desc: 'Senior leadership', color: 'from-amber-500/20 to-orange-500/20' },
  { id: 'creative-bold', name: 'Creative', desc: 'Stand out', color: 'from-pink-500/20 to-rose-500/20' },
  { id: 'cyber-dark', name: 'Cyber', desc: 'Dark tech theme', color: 'from-brand-500/20 to-violet-500/20' },
];

export default function NewResume() {
  const router = useRouter();
  const { toast } = useStore();
  const [title, setTitle] = useState('');
  const [job, setJob] = useState('');
  const [tpl, setTpl] = useState('professional-clean');
  const [busy, setBusy] = useState(false);
  const [importing, setImporting] = useState<string | null>(null);

  // ── Create from scratch ──
  const create = async () => {
    setBusy(true);
    try {
      const r = await api.post<any>('/resumes', {
        title: title || 'Untitled Resume',
        template_id: tpl,
        target_job_title: job || undefined,
      });
      toast('Resume created', 'ok');
      router.push(`/resumes/${r.id}`);
    } catch (e: any) {
      toast(e.message, 'err');
      setBusy(false);
    }
  };

  // ── Import PDF (resume or LinkedIn) ──
  const importPdf = async (e: React.ChangeEvent<HTMLInputElement>, source: 'resume' | 'linkedin') => {
    const file = e.target.files?.[0];
    if (!file) return;

    setImporting(source);
    try {
      // Step 1: Parse the PDF
      const endpoint = source === 'linkedin' ? '/import/linkedin-pdf' : '/import/resume-pdf';
      const parsed = await api.upload<any>(endpoint, file);
      const data = parsed.data || {};

      // Step 2: Create resume with ALL parsed data
      const resume = await api.post<any>('/resumes', {
        title: data.personal_info?.first_name
          ? `${data.personal_info.first_name} ${data.personal_info.last_name || ''}`.trim()
          : file.name.replace(/\.pdf$/i, ''),
        template_id: tpl,
        personal_info: data.personal_info || undefined,
        summary: data.summary || undefined,
        experience: data.experience?.length ? data.experience : undefined,
        education: data.education?.length ? data.education : undefined,
        skills: data.skills?.length ? data.skills : undefined,
        projects: data.projects?.length ? data.projects : undefined,
        certifications: data.certifications?.length ? data.certifications : undefined,
        languages: data.languages?.length ? data.languages : undefined,
      });

      // Count what was imported
      const counts = [];
      if (data.personal_info?.email) counts.push('contact info');
      if (data.summary) counts.push('summary');
      if (data.experience?.length) counts.push(`${data.experience.length} experience(s)`);
      if (data.education?.length) counts.push(`${data.education.length} education(s)`);
      if (data.skills?.length) counts.push(`${data.skills.length} skills`);
      if (data.certifications?.length) counts.push('certifications');
      if (data.languages?.length) counts.push('languages');

      toast(counts.length > 0
        ? `Imported: ${counts.join(', ')}`
        : 'Resume created (no sections detected — try filling manually)',
        counts.length > 0 ? 'ok' : 'info'
      );

      router.push(`/resumes/${resume.id}`);
    } catch (err: any) {
      toast(err.message || 'Import failed', 'err');
    } finally {
      setImporting(null);
      // Reset file input so same file can be re-selected
      e.target.value = '';
    }
  };

  return (
    <div className="h-full overflow-y-auto">
      <div className="max-w-2xl mx-auto px-8 py-10">
        <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="text-3xl font-bold font-display tracking-tight text-surface-50 mb-1">New Resume</h1>
          <p className="text-surface-500 text-sm mb-8">Import from PDF or start fresh</p>
        </motion.div>

        {/* ── Import options ── */}
        <div className="grid grid-cols-2 gap-3 mb-8">
          {/* Resume PDF */}
          <motion.label initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}
            className="card hover:ring-surface-700 hover:shadow-elevated transition-all flex flex-col items-center gap-3 p-6 cursor-pointer text-center"
          >
            {importing === 'resume' ? (
              <Loader2 className="w-8 h-8 text-brand-400 animate-spin" />
            ) : (
              <div className="w-12 h-12 bg-brand-500/10 rounded-xl flex items-center justify-center">
                <FileText className="w-6 h-6 text-brand-400" />
              </div>
            )}
            <div>
              <p className="font-semibold text-surface-200 text-sm">Import Resume PDF</p>
              <p className="text-[11px] text-surface-500 mt-0.5">Any resume in PDF format</p>
            </div>
            <input type="file" accept=".pdf" onChange={e => importPdf(e, 'resume')} className="hidden" disabled={!!importing} />
          </motion.label>

          {/* LinkedIn PDF */}
          <motion.label initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
            className="card hover:ring-surface-700 hover:shadow-elevated transition-all flex flex-col items-center gap-3 p-6 cursor-pointer text-center"
          >
            {importing === 'linkedin' ? (
              <Loader2 className="w-8 h-8 text-blue-400 animate-spin" />
            ) : (
              <div className="w-12 h-12 bg-blue-500/10 rounded-xl flex items-center justify-center">
                <Linkedin className="w-6 h-6 text-blue-400" />
              </div>
            )}
            <div>
              <p className="font-semibold text-surface-200 text-sm">Import LinkedIn PDF</p>
              <p className="text-[11px] text-surface-500 mt-0.5">
                Export from LinkedIn &rarr; Save as PDF
              </p>
            </div>
            <input type="file" accept=".pdf" onChange={e => importPdf(e, 'linkedin')} className="hidden" disabled={!!importing} />
          </motion.label>
        </div>

        {/* LinkedIn instructions */}
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.15 }}
          className="mb-8 p-4 bg-blue-500/5 rounded-xl ring-1 ring-blue-500/10"
        >
          <p className="text-xs text-surface-300 leading-relaxed">
            <strong className="text-blue-400">LinkedIn PDF:</strong> Go to your LinkedIn profile &rarr;
            click <span className="font-mono bg-surface-800 px-1 rounded text-[11px]">More</span> &rarr;
            <span className="font-mono bg-surface-800 px-1 rounded text-[11px]">Save to PDF</span> &rarr;
            upload the downloaded file here.
          </p>
        </motion.div>

        {/* ── Or create manually ── */}
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
          <div className="flex items-center gap-3 mb-5">
            <div className="flex-1 h-px bg-surface-800" />
            <span className="text-xs text-surface-500 uppercase tracking-wider font-medium">or create manually</span>
            <div className="flex-1 h-px bg-surface-800" />
          </div>

          <div className="space-y-4">
            <div>
              <label className="label">Title</label>
              <input className="input" placeholder="e.g. Senior Engineer Resume" value={title} onChange={e => setTitle(e.target.value)} />
            </div>
            <div>
              <label className="label">Target Role</label>
              <input className="input" placeholder="e.g. Full Stack Developer at Google" value={job} onChange={e => setJob(e.target.value)} />
            </div>
            <div>
              <label className="label">Template</label>
              <div className="grid grid-cols-3 gap-2.5 mt-1">
                {templates.map(t => (
                  <button key={t.id} onClick={() => setTpl(t.id)}
                    className={`relative p-3.5 rounded-xl text-left transition-all duration-200 ring-1 ${
                      tpl === t.id ? 'ring-brand-500 bg-brand-500/5 shadow-glow' : 'ring-surface-800 hover:ring-surface-700 bg-surface-900'
                    }`}
                  >
                    <div className={`w-full h-7 rounded-md bg-gradient-to-br ${t.color} mb-2.5`} />
                    <p className="text-sm font-semibold text-surface-200">{t.name}</p>
                    <p className="text-[10px] text-surface-500">{t.desc}</p>
                    {tpl === t.id && (
                      <motion.div layoutId="tpl-check" className="absolute top-2 right-2 w-5 h-5 bg-brand-500 rounded-full flex items-center justify-center">
                        <Check className="w-3 h-3 text-white" />
                      </motion.div>
                    )}
                  </button>
                ))}
              </div>
            </div>
            <button onClick={create} disabled={busy} className="btn-primary w-full justify-center py-3 text-base mt-2">
              <Sparkles className="w-4 h-4" /> {busy ? 'Creating...' : 'Create Resume'}
            </button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
