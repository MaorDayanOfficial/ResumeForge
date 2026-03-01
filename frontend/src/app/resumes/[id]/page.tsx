'use client';
import { useEffect, useRef, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Save, Download, ArrowLeft, Sparkles, User, FileText, Briefcase,
  GraduationCap, Wrench, FolderOpen, Award, Globe, Plus, Trash2,
  ChevronDown, Eye, EyeOff, Loader2, Check, Palette
} from 'lucide-react';
import { useStore, type Resume } from '@/lib/store';
import api from '@/lib/api';
import { cn } from '@/lib/utils';
import ResumePreview from '@/components/ResumePreview';

const SECTIONS = [
  { id: 'personal', label: 'Personal', icon: User },
  { id: 'summary', label: 'Summary', icon: FileText },
  { id: 'experience', label: 'Experience', icon: Briefcase },
  { id: 'education', label: 'Education', icon: GraduationCap },
  { id: 'skills', label: 'Skills', icon: Wrench },
  { id: 'projects', label: 'Projects', icon: FolderOpen },
  { id: 'certifications', label: 'Certs', icon: Award },
  { id: 'languages', label: 'Languages', icon: Globe },
  { id: 'template', label: 'Template', icon: Palette },
];

const TEMPLATES = [
  { id: 'professional-clean', name: 'Professional', desc: 'White, ATS-optimized, single column', color: 'from-indigo-500/20 to-blue-500/10', ring: 'ring-indigo-500' },
  { id: 'cyber-dark', name: 'Cyber Dark', desc: 'Dark theme, cyan sidebar, skill badges', color: 'from-cyan-500/25 to-slate-800/40', ring: 'ring-cyan-500' },
  { id: 'modern-minimal', name: 'Modern Minimal', desc: 'Light, emerald accent bar', color: 'from-emerald-500/20 to-green-500/10', ring: 'ring-emerald-500' },
  { id: 'tech-developer', name: 'Tech Developer', desc: 'Dark header, terminal-style headings', color: 'from-green-500/20 to-slate-800/30', ring: 'ring-green-500' },
  { id: 'executive-premium', name: 'Executive Premium', desc: 'Navy header, gold accents', color: 'from-amber-500/20 to-slate-700/20', ring: 'ring-amber-500' },
  { id: 'creative-bold', name: 'Creative Bold', desc: 'Pink accent stripe, bold heading badges', color: 'from-pink-500/20 to-rose-500/10', ring: 'ring-pink-500' },
];

export default function EditorPage() {
  const { id } = useParams();
  const router = useRouter();

  const current    = useStore(s => s.current);
  const dirty      = useStore(s => s.dirty);
  const saving     = useStore(s => s.saving);
  const lastSaved  = useStore(s => s.lastSaved);
  const loadResume = useStore(s => s.loadResume);
  const setField   = useStore(s => s.set);
  const setPi      = useStore(s => s.setPi);
  const save       = useStore(s => s.save);
  const toast      = useStore(s => s.toast);

  const [sec, setSec] = useState('personal');
  const [preview, setPreview] = useState(true);
  const [enhancing, setEnhancing] = useState<string | null>(null);
  const [expMenu, setExpMenu] = useState(false);
  const timerRef = useRef<ReturnType<typeof setTimeout>>();

  useEffect(() => {
    loadResume(id as string).catch(() => router.push('/resumes'));
    return () => { useStore.setState({ current: null, dirty: false }); };
  }, [id]);

  // Auto-save with proper cleanup
  useEffect(() => {
    if (!dirty) return;
    if (timerRef.current) clearTimeout(timerRef.current);
    timerRef.current = setTimeout(() => save(), 2000);
    return () => {
      if (timerRef.current) clearTimeout(timerRef.current);
    };
  }, [dirty, current]);

  // Keyboard
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 's') { e.preventDefault(); save(); }
      if ((e.metaKey || e.ctrlKey) && e.key === 'p') { e.preventDefault(); setPreview(p => !p); }
    };
    window.addEventListener('keydown', h);
    return () => window.removeEventListener('keydown', h);
  }, []);

  const enhance = async (text: string, section: string, idx?: number, field?: string) => {
    const key = idx !== undefined ? `${section}-${idx}` : section;
    setEnhancing(key);
    try {
      const r = await api.post<any>('/ai/enhance', { content: text, section_type: section, job_title: current?.target_job_title });
      if (idx !== undefined && field) {
        const list = [...((current as any)?.[section] || [])];
        list[idx] = { ...list[idx], [field]: r.enhanced };
        setField(section, list);
      } else { setField(section, r.enhanced); }
      toast('Enhanced', 'ok');
    } catch (e: any) { toast(e.message, 'err'); }
    finally { setEnhancing(null); }
  };

  const genSummary = async () => {
    setEnhancing('gen');
    try {
      const r = await api.post<any>(`/ai/generate-summary?resume_id=${id}`);
      setField('summary', r.summary);
      toast('Summary generated', 'ok');
    } catch (e: any) { toast(e.message, 'err'); }
    finally { setEnhancing(null); }
  };

  const doExport = async (fmt: string) => {
    setExpMenu(false);
    try {
      if (dirty) await save();
      const name = (current?.title || 'resume').replace(/\s/g, '_');
      await api.download(`/resumes/${id}/export?format=${fmt}`, `${name}.${fmt}`);
      toast(`Exported ${fmt.toUpperCase()}`, 'ok');
    } catch (e: any) { toast(e.message || 'Export failed', 'err'); }
  };

  const addItem = (f: string, tpl: any) => { setField(f, [...((current as any)?.[f] || []), tpl]); };
  const setItem = (f: string, i: number, k: string, v: any) => {
    const list = [...((current as any)?.[f] || [])]; list[i] = { ...list[i], [k]: v }; setField(f, list);
  };
  const delItem = (f: string, i: number) => { setField(f, ((current as any)?.[f] || []).filter((_: any, j: number) => j !== i)); };

  if (!current) return <div className="flex items-center justify-center h-full"><Loader2 className="w-6 h-6 animate-spin text-surface-500" /></div>;

  const pi = current.personal_info || {};

  return (
    <div className="flex h-full">
      {/* ─── Section sidebar ─── */}
      <div className="w-[170px] shrink-0 border-r border-surface-800/60 bg-surface-950 flex flex-col">
        <div className="p-3 border-b border-surface-800/60">
          <button onClick={() => router.push('/resumes')} className="btn-ghost text-xs w-full justify-start"><ArrowLeft className="w-3.5 h-3.5" /> All Resumes</button>
        </div>
        <div className="flex-1 overflow-y-auto p-2 space-y-0.5">
          {SECTIONS.map(s => (
            <button key={s.id} onClick={() => setSec(s.id)}
              className={cn('flex items-center gap-2.5 w-full px-3 py-2 rounded-lg text-[13px] font-medium transition-all relative',
                sec === s.id ? 'text-brand-300 bg-brand-500/10' : 'text-surface-500 hover:text-surface-300 hover:bg-surface-800/50')}>
              {sec === s.id && <motion.div layoutId="sec-pill" className="absolute left-0 top-1/2 -translate-y-1/2 w-[3px] h-4 bg-brand-500 rounded-full" transition={{ type: 'spring', stiffness: 500, damping: 35 }} />}
              <s.icon className="w-4 h-4" /> {s.label}
            </button>
          ))}
        </div>
      </div>

      {/* ─── Editor + Preview ─── */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Toolbar */}
        <div className="h-14 shrink-0 border-b border-surface-800/60 flex items-center justify-between px-5 bg-surface-900/50 backdrop-blur-sm">
          <div className="flex items-center gap-3">
            <input type="text" value={current.title || ''} onChange={e => setField('title', e.target.value)}
              className="bg-transparent text-base font-semibold font-display focus:outline-none text-surface-100 w-56 truncate" placeholder="Resume Title" />
            <button onClick={() => setSec('template')}
              className="text-[10px] px-2 py-0.5 rounded-full ring-1 ring-surface-700 bg-surface-800/50 text-surface-400 hover:text-surface-200 hover:ring-surface-600 transition-all truncate max-w-[130px]"
              title="Change template">
              {TEMPLATES.find(t => t.id === current.template_id)?.name || current.template_id}
            </button>
          </div>
          <div className="flex items-center gap-2">
            <AnimatePresence mode="wait">
              {saving ? (
                <motion.span key="saving" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="text-xs text-surface-500 flex items-center gap-1.5"><Loader2 className="w-3 h-3 animate-spin" /> Saving</motion.span>
              ) : lastSaved ? (
                <motion.span key="saved" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="text-xs text-accent-400/70 flex items-center gap-1"><Check className="w-3 h-3" /> Saved</motion.span>
              ) : dirty ? (
                <motion.span key="unsaved" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="text-xs text-amber-400/70">Unsaved</motion.span>
              ) : null}
            </AnimatePresence>
            <button onClick={save} disabled={saving || !dirty} className="btn-secondary text-xs"><Save className="w-3.5 h-3.5" /> Save</button>
            <button onClick={() => setPreview(p => !p)} className="btn-ghost text-xs" title="Ctrl+P">{preview ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}</button>
            <div className="relative">
              <button onClick={() => setExpMenu(o => !o)} className="btn-primary text-xs"><Download className="w-3.5 h-3.5" /> Export <ChevronDown className="w-3 h-3" /></button>
              <AnimatePresence>
                {expMenu && (<>
                  <div className="fixed inset-0 z-40" onClick={() => setExpMenu(false)} />
                  <motion.div initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }}
                    className="absolute right-0 top-full mt-1.5 z-50 bg-surface-800 ring-1 ring-surface-700 rounded-xl py-1.5 w-40 shadow-elevated">
                    {['pdf', 'docx', 'json'].map(f => (
                      <button key={f} onClick={() => doExport(f)} className="w-full px-4 py-2 text-sm text-left text-surface-300 hover:bg-surface-700 hover:text-surface-100">Export {f.toUpperCase()}</button>
                    ))}
                  </motion.div>
                </>)}
              </AnimatePresence>
            </div>
          </div>
        </div>

        {/* Content + Preview split */}
        <div className="flex-1 flex overflow-hidden">
          {/* ─── Form ─── */}
          <div className="flex-1 overflow-y-auto p-6">
            <div className="max-w-2xl mx-auto">
              <AnimatePresence mode="wait">
                <motion.div key={sec} initial={{ opacity: 0, x: -8 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 8 }} transition={{ duration: 0.12 }}>

                  {/* ═══ Template Picker ═══ */}
                  {sec === 'template' && (
                    <div className="space-y-5">
                      <h2 className="text-lg font-bold font-display text-surface-100">Choose Template</h2>
                      <p className="text-sm text-surface-500 -mt-2">Select a design for your PDF export. Changes are saved automatically.</p>
                      <div className="grid grid-cols-2 gap-3">
                        {TEMPLATES.map(t => {
                          const active = current.template_id === t.id;
                          return (
                            <button key={t.id}
                              onClick={() => { setField('template_id', t.id); toast(`Template: ${t.name}`, 'ok'); }}
                              className={cn('relative p-4 rounded-xl text-left transition-all duration-200 ring-1',
                                active ? `${t.ring} bg-surface-800/80 shadow-glow` : 'ring-surface-800 hover:ring-surface-700 bg-surface-900')}>
                              {/* Mini visual preview */}
                              <div className={`w-full h-20 rounded-lg bg-gradient-to-br ${t.color} mb-3 p-2 flex overflow-hidden`}>
                                {t.id === 'cyber-dark' && (
                                  <><div className="w-5 bg-cyan-500/15 rounded-sm mr-1.5 flex flex-col gap-0.5 p-0.5">
                                    <div className="h-1 w-full bg-white/15 rounded" /><div className="h-0.5 w-3 bg-cyan-500/30 rounded" />
                                    <div className="h-0.5 w-full bg-white/8 rounded mt-auto" /><div className="h-0.5 w-full bg-white/8 rounded" />
                                  </div><div className="flex-1 space-y-1 py-0.5">
                                    <div className="h-1.5 w-10 bg-white/20 rounded" /><div className="h-0.5 w-8 bg-cyan-500/30 rounded" />
                                    <div className="h-3 w-full bg-white/5 rounded mt-1" /><div className="h-2 w-full bg-white/5 rounded" />
                                  </div></>
                                )}
                                {t.id === 'professional-clean' && (
                                  <div className="w-full space-y-1">
                                    <div className="h-2 w-12 bg-indigo-500/25 rounded mx-auto" /><div className="h-0.5 w-8 bg-white/15 rounded mx-auto" />
                                    <div className="h-px w-full bg-indigo-500/15 mt-1" /><div className="h-1 w-full bg-white/8 rounded" />
                                    <div className="h-1 w-10 bg-white/8 rounded" /><div className="h-px w-full bg-indigo-500/15" />
                                    <div className="h-1 w-full bg-white/8 rounded" />
                                  </div>
                                )}
                                {t.id === 'tech-developer' && (
                                  <div className="w-full"><div className="h-5 bg-slate-800/50 rounded-t flex items-center px-1.5">
                                    <div className="h-1 w-8 bg-green-500/40 rounded" /></div>
                                    <div className="space-y-1 p-1.5"><div className="h-0.5 w-6 bg-green-500/20 rounded" /><div className="h-1 w-full bg-white/8 rounded" /><div className="h-1 w-10 bg-white/8 rounded" /></div>
                                  </div>
                                )}
                                {t.id === 'executive-premium' && (
                                  <div className="w-full"><div className="h-6 bg-slate-700/40 rounded-t flex items-center justify-center">
                                    <div className="h-1.5 w-10 bg-amber-500/25 rounded" /></div><div className="h-0.5 bg-amber-500/30" />
                                    <div className="space-y-1 p-1.5"><div className="h-0.5 w-8 bg-amber-500/15 rounded" /><div className="h-1 w-full bg-white/8 rounded" /></div>
                                  </div>
                                )}
                                {t.id === 'modern-minimal' && (
                                  <div className="w-full"><div className="h-0.5 bg-emerald-500/40 rounded-t" />
                                    <div className="space-y-1 p-1.5"><div className="h-2 w-12 bg-white/15 rounded" /><div className="h-0.5 w-6 bg-emerald-500/25 rounded" />
                                    <div className="h-1 w-full bg-white/8 rounded" /><div className="h-1 w-10 bg-white/8 rounded" /></div>
                                  </div>
                                )}
                                {t.id === 'creative-bold' && (
                                  <><div className="w-1 bg-pink-500/40 rounded-l shrink-0" /><div className="space-y-1 p-1.5 flex-1">
                                    <div className="h-2 w-10 bg-white/15 rounded" /><div className="h-2.5 w-6 bg-pink-500/25 rounded" />
                                    <div className="h-1 w-full bg-white/8 rounded" /><div className="h-1 w-8 bg-white/8 rounded" />
                                  </div></>
                                )}
                              </div>
                              <p className="font-semibold text-sm text-surface-200">{t.name}</p>
                              <p className="text-[11px] text-surface-500 mt-0.5">{t.desc}</p>
                              {active && <motion.div layoutId="tpl-active" className="absolute top-2.5 right-2.5 w-5 h-5 bg-brand-500 rounded-full flex items-center justify-center"><Check className="w-3 h-3 text-white" /></motion.div>}
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Personal */}
                  {sec === 'personal' && (
                    <div className="space-y-4">
                      <h2 className="text-lg font-bold font-display text-surface-100 mb-4">Personal Information</h2>
                      <div className="grid grid-cols-2 gap-3">
                        {([['first_name','First Name'],['last_name','Last Name'],['email','Email'],['phone','Phone'],['location','City, Country'],['title','Professional Title'],['linkedin','LinkedIn URL'],['github','GitHub'],['website','Website'],['portfolio','Portfolio']] as [string,string][]).map(([k,l]) => (
                          <div key={k}><label className="label">{l}</label><input className="input" value={pi[k]||''} onChange={e => setPi(k, e.target.value)} placeholder={l} /></div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Summary */}
                  {sec === 'summary' && (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <h2 className="text-lg font-bold font-display text-surface-100">Summary</h2>
                        <div className="flex gap-2">
                          <button onClick={genSummary} disabled={!!enhancing} className="btn-accent text-xs"><Sparkles className="w-3.5 h-3.5" /> {enhancing === 'gen' ? 'Generating...' : 'AI Generate'}</button>
                          <button onClick={() => current.summary && enhance(current.summary, 'summary')} disabled={!!enhancing || !current.summary} className="btn-accent text-xs"><Sparkles className="w-3.5 h-3.5" /> {enhancing === 'summary' ? 'Enhancing...' : 'AI Enhance'}</button>
                        </div>
                      </div>
                      <textarea className="textarea min-h-[180px]" value={current.summary || ''} onChange={e => setField('summary', e.target.value)} placeholder="A compelling 3-4 sentence professional summary..." />
                    </div>
                  )}

                  {/* Experience */}
                  {sec === 'experience' && (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <h2 className="text-lg font-bold font-display text-surface-100">Experience</h2>
                        <button onClick={() => addItem('experience', { company: '', position: '', start_date: '', end_date: '', location: '', description: '', highlights: [] })} className="btn-secondary text-xs"><Plus className="w-3.5 h-3.5" /> Add</button>
                      </div>
                      {(current.experience || []).map((exp: any, i: number) => (
                        <motion.div key={i} layout initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="card space-y-3 group">
                          <div className="flex justify-between items-start">
                            <div className="grid grid-cols-2 gap-2.5 flex-1">
                              <input className="input" placeholder="Company" value={exp.company||''} onChange={e => setItem('experience',i,'company',e.target.value)} />
                              <input className="input" placeholder="Position" value={exp.position||''} onChange={e => setItem('experience',i,'position',e.target.value)} />
                              <input className="input" placeholder="Start" value={exp.start_date||''} onChange={e => setItem('experience',i,'start_date',e.target.value)} />
                              <input className="input" placeholder="End (or Present)" value={exp.end_date||''} onChange={e => setItem('experience',i,'end_date',e.target.value)} />
                              <input className="input col-span-2" placeholder="Location" value={exp.location||''} onChange={e => setItem('experience',i,'location',e.target.value)} />
                            </div>
                            <button onClick={() => delItem('experience',i)} className="btn-danger ml-2 opacity-0 group-hover:opacity-100"><Trash2 className="w-4 h-4" /></button>
                          </div>
                          <div>
                            <div className="flex items-center justify-between mb-1">
                              <label className="label mb-0">Description</label>
                              <button onClick={() => exp.description && enhance(exp.description,'experience',i,'description')} disabled={!!enhancing||!exp.description}
                                className="text-xs text-accent-400 hover:text-accent-300 flex items-center gap-1 disabled:opacity-30">
                                <Sparkles className="w-3 h-3" /> {enhancing === `experience-${i}` ? 'Enhancing...' : 'AI Enhance'}
                              </button>
                            </div>
                            <textarea className="textarea min-h-[60px]" value={exp.description||''} onChange={e => setItem('experience',i,'description',e.target.value)} placeholder="Brief role description (optional)..." />
                          </div>
                          {/* Highlights / Bullet Points */}
                          <div>
                            <label className="label">Key Achievements</label>
                            <div className="space-y-1.5">
                              {(exp.highlights || []).map((hl: string, j: number) => (
                                <div key={j} className="flex items-start gap-1.5">
                                  <span className="text-brand-400 text-xs mt-2.5 shrink-0">•</span>
                                  <input className="input flex-1 text-sm" value={hl} placeholder="Achievement or responsibility..."
                                    onChange={e => {
                                      const hls = [...(exp.highlights || [])]; hls[j] = e.target.value;
                                      setItem('experience', i, 'highlights', hls);
                                    }} />
                                  <button onClick={() => {
                                    const hls = (exp.highlights || []).filter((_: any, k: number) => k !== j);
                                    setItem('experience', i, 'highlights', hls);
                                  }} className="text-surface-600 hover:text-red-400 mt-2"><Trash2 className="w-3 h-3" /></button>
                                </div>
                              ))}
                            </div>
                            <button onClick={() => {
                              setItem('experience', i, 'highlights', [...(exp.highlights || []), '']);
                            }} className="text-xs text-brand-400 hover:text-brand-300 mt-2 flex items-center gap-1">
                              <Plus className="w-3 h-3" /> Add bullet point
                            </button>
                          </div>
                        </motion.div>
                      ))}
                      {!(current.experience||[]).length && <p className="text-center py-12 text-surface-500 text-sm">No experience entries yet</p>}
                    </div>
                  )}

                  {/* Education */}
                  {sec === 'education' && (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <h2 className="text-lg font-bold font-display text-surface-100">Education</h2>
                        <button onClick={() => addItem('education', { institution:'', degree:'', field_of_study:'', start_date:'', end_date:'', gpa:'' })} className="btn-secondary text-xs"><Plus className="w-3.5 h-3.5" /> Add</button>
                      </div>
                      {(current.education||[]).map((edu: any, i: number) => (
                        <motion.div key={i} layout initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="card group">
                          <div className="flex justify-between items-start">
                            <div className="grid grid-cols-2 gap-2.5 flex-1">
                              <input className="input" placeholder="Institution" value={edu.institution||''} onChange={e => setItem('education',i,'institution',e.target.value)} />
                              <input className="input" placeholder="Degree" value={edu.degree||''} onChange={e => setItem('education',i,'degree',e.target.value)} />
                              <input className="input" placeholder="Field of Study" value={edu.field_of_study||''} onChange={e => setItem('education',i,'field_of_study',e.target.value)} />
                              <input className="input" placeholder="GPA" value={edu.gpa||''} onChange={e => setItem('education',i,'gpa',e.target.value)} />
                              <input className="input" placeholder="Start" value={edu.start_date||''} onChange={e => setItem('education',i,'start_date',e.target.value)} />
                              <input className="input" placeholder="End" value={edu.end_date||''} onChange={e => setItem('education',i,'end_date',e.target.value)} />
                            </div>
                            <button onClick={() => delItem('education',i)} className="btn-danger ml-2 opacity-0 group-hover:opacity-100"><Trash2 className="w-4 h-4" /></button>
                          </div>
                        </motion.div>
                      ))}
                    </div>
                  )}

                  {/* Skills */}
                  {sec === 'skills' && (
                    <div className="space-y-4">
                      <h2 className="text-lg font-bold font-display text-surface-100">Skills</h2>
                      <div className="flex flex-wrap gap-2">
                        {(current.skills||[]).map((s: any, i: number) => (
                          <motion.span key={i} layout initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }}
                            className="flex items-center gap-1.5 bg-surface-800 text-surface-200 pl-3 pr-2 py-1.5 rounded-full text-sm ring-1 ring-surface-700">
                            {typeof s === 'string' ? s : s?.name}
                            <button onClick={() => delItem('skills',i)} className="text-surface-500 hover:text-red-400"><Trash2 className="w-3 h-3" /></button>
                          </motion.span>
                        ))}
                      </div>
                      <div className="flex gap-2">
                        <input id="skill-input" className="input flex-1" placeholder="Type skills, comma separated, press Enter"
                          onKeyDown={e => {
                            if (e.key === 'Enter') { const el = e.target as HTMLInputElement; const names = el.value.split(',').map(s => s.trim()).filter(Boolean);
                              if (names.length) { setField('skills', [...(current.skills||[]), ...names.map(n => ({ name: n, level: 'intermediate' }))]); el.value = ''; }}
                          }} />
                        <button className="btn-secondary" onClick={() => {
                          const el = document.getElementById('skill-input') as HTMLInputElement; const names = el.value.split(',').map(s => s.trim()).filter(Boolean);
                          if (names.length) { setField('skills', [...(current.skills||[]), ...names.map(n => ({ name: n, level: 'intermediate' }))]); el.value = ''; }
                        }}>Add</button>
                      </div>
                    </div>
                  )}

                  {/* Projects */}
                  {sec === 'projects' && (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <h2 className="text-lg font-bold font-display text-surface-100">Projects</h2>
                        <button onClick={() => addItem('projects', { name:'', url:'', description:'' })} className="btn-secondary text-xs"><Plus className="w-3.5 h-3.5" /> Add</button>
                      </div>
                      {(current.projects||[]).map((p: any, i: number) => (
                        <motion.div key={i} layout initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="card space-y-2.5 group">
                          <div className="flex justify-between items-start">
                            <div className="grid grid-cols-2 gap-2.5 flex-1">
                              <input className="input" placeholder="Name" value={p.name||''} onChange={e => setItem('projects',i,'name',e.target.value)} />
                              <input className="input" placeholder="URL" value={p.url||''} onChange={e => setItem('projects',i,'url',e.target.value)} />
                            </div>
                            <button onClick={() => delItem('projects',i)} className="btn-danger ml-2 opacity-0 group-hover:opacity-100"><Trash2 className="w-4 h-4" /></button>
                          </div>
                          <textarea className="textarea min-h-[60px]" placeholder="Description" value={p.description||''} onChange={e => setItem('projects',i,'description',e.target.value)} />
                        </motion.div>
                      ))}
                    </div>
                  )}

                  {/* Certifications */}
                  {sec === 'certifications' && (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <h2 className="text-lg font-bold font-display text-surface-100">Certifications</h2>
                        <button onClick={() => addItem('certifications', { name:'', issuer:'', date:'' })} className="btn-secondary text-xs"><Plus className="w-3.5 h-3.5" /> Add</button>
                      </div>
                      {(current.certifications||[]).map((c: any, i: number) => (
                        <motion.div key={i} layout className="card group">
                          <div className="flex justify-between items-start">
                            <div className="grid grid-cols-3 gap-2.5 flex-1">
                              <input className="input" placeholder="Name" value={c.name||''} onChange={e => setItem('certifications',i,'name',e.target.value)} />
                              <input className="input" placeholder="Issuer" value={c.issuer||''} onChange={e => setItem('certifications',i,'issuer',e.target.value)} />
                              <input className="input" placeholder="Date" value={c.date||''} onChange={e => setItem('certifications',i,'date',e.target.value)} />
                            </div>
                            <button onClick={() => delItem('certifications',i)} className="btn-danger ml-2 opacity-0 group-hover:opacity-100"><Trash2 className="w-4 h-4" /></button>
                          </div>
                        </motion.div>
                      ))}
                    </div>
                  )}

                  {/* Languages */}
                  {sec === 'languages' && (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <h2 className="text-lg font-bold font-display text-surface-100">Languages</h2>
                        <button onClick={() => addItem('languages', { name:'', proficiency:'intermediate' })} className="btn-secondary text-xs"><Plus className="w-3.5 h-3.5" /> Add</button>
                      </div>
                      {(current.languages||[]).map((l: any, i: number) => (
                        <motion.div key={i} layout className="card group">
                          <div className="flex items-center gap-2.5">
                            <input className="input flex-1" placeholder="Language" value={l.name||''} onChange={e => setItem('languages',i,'name',e.target.value)} />
                            <select className="select w-44" value={l.proficiency||'intermediate'} onChange={e => setItem('languages',i,'proficiency',e.target.value)}>
                              {['native','fluent','advanced','intermediate','basic'].map(o => <option key={o} value={o}>{o.charAt(0).toUpperCase()+o.slice(1)}</option>)}
                            </select>
                            <button onClick={() => delItem('languages',i)} className="btn-danger opacity-0 group-hover:opacity-100"><Trash2 className="w-4 h-4" /></button>
                          </div>
                        </motion.div>
                      ))}
                    </div>
                  )}

                </motion.div>
              </AnimatePresence>
            </div>
          </div>

          {/* ─── Live Preview ─── */}
          <AnimatePresence>
            {preview && (
              <motion.div initial={{ width: 0, opacity: 0 }} animate={{ width: 480, opacity: 1 }} exit={{ width: 0, opacity: 0 }}
                transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                className="border-l border-surface-800/60 bg-surface-900/30 overflow-hidden shrink-0">
                <div className="h-full overflow-y-auto p-5">
                  <div className="flex items-center justify-between mb-3 px-1">
                    <span className="text-xs font-medium text-surface-500 uppercase tracking-wider">Live Preview</span>
                    <span className="badge-muted text-[10px]">Real-time</span>
                  </div>
                  <div className="overflow-hidden rounded-lg ring-1 ring-surface-800"><ResumePreview resume={current} /></div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
}
