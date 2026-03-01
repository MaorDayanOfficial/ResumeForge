'use client';
import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Key, CheckCircle, XCircle, ArrowLeft, Zap, Database, Globe } from 'lucide-react';
import Link from 'next/link';
import api, { BASE } from '@/lib/api';

export default function SettingsPage() {
  const [health, setHealth] = useState<any>(null);

  useEffect(() => { api.health().then(setHealth); }, []);

  const ai = health?.ai || {};

  return (
    <div className="min-h-screen bg-surface-950">
      <div className="max-w-2xl mx-auto px-8 py-10">
        <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} className="flex items-center gap-3 mb-8">
          <Link href="/resumes" className="btn-ghost p-2"><ArrowLeft className="w-4 h-4" /></Link>
          <h1 className="text-2xl font-bold font-display text-surface-50">Settings</h1>
        </motion.div>

        {/* AI Keys */}
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }} className="card mb-5">
          <h2 className="text-base font-semibold flex items-center gap-2 mb-4">
            <Key className="w-4 h-4 text-brand-400" /> AI API Keys
          </h2>
          <div className="space-y-2.5">
            {[
              { key: 'claude', name: 'Claude (Anthropic)', env: 'CLAUDE_API_KEY', link: 'https://console.anthropic.com/settings/keys' },
              { key: 'gemini', name: 'Gemini (Google)', env: 'GEMINI_API_KEY', link: 'https://aistudio.google.com/apikey' },
            ].map(p => (
              <div key={p.key} className="flex items-center justify-between p-3.5 bg-surface-800/50 rounded-lg ring-1 ring-surface-800">
                <div>
                  <p className="font-medium text-sm text-surface-200">{p.name}</p>
                  <p className="text-[11px] text-surface-500 font-mono">{p.env}</p>
                </div>
                {ai[p.key] ? (
                  <span className="flex items-center gap-1.5 text-xs text-accent-400"><CheckCircle className="w-3.5 h-3.5" /> Active</span>
                ) : (
                  <a href={p.link} target="_blank" rel="noreferrer" className="flex items-center gap-1.5 text-xs text-surface-400 hover:text-brand-400 transition-colors">
                    <XCircle className="w-3.5 h-3.5" /> Get key
                  </a>
                )}
              </div>
            ))}
          </div>
          <div className="mt-4 p-3.5 bg-brand-500/5 rounded-lg ring-1 ring-brand-500/10">
            <p className="text-xs text-surface-300 leading-relaxed">
              Edit the <code className="font-mono text-brand-400 bg-surface-800 px-1.5 py-0.5 rounded text-[11px]">.env</code> file
              in the project root to add or change keys, then restart with{' '}
              <code className="font-mono text-brand-400 bg-surface-800 px-1.5 py-0.5 rounded text-[11px]">python deploy.py</code>
            </p>
          </div>
        </motion.div>

        {/* System */}
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="card">
          <h2 className="text-base font-semibold flex items-center gap-2 mb-4">
            <Zap className="w-4 h-4 text-accent-400" /> System
          </h2>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between py-2 border-b border-surface-800/50">
              <span className="text-surface-400">Version</span>
              <span className="text-surface-200 font-mono text-xs">{health?.version || '...'}</span>
            </div>
            <div className="flex justify-between py-2 border-b border-surface-800/50">
              <span className="text-surface-400">API</span>
              <span className="text-surface-200 font-mono text-xs">{BASE}</span>
            </div>
            <div className="flex justify-between py-2 border-b border-surface-800/50">
              <span className="text-surface-400">Database</span>
              <span className="text-surface-200 text-xs flex items-center gap-1.5"><Database className="w-3 h-3" /> SQLite (local)</span>
            </div>
            <div className="flex justify-between py-2">
              <span className="text-surface-400">Edition</span>
              <span className="badge-accent text-[10px]">Premium — All Unlocked</span>
            </div>
            <div className="flex justify-between py-2 border-t border-surface-800/50">
              <span className="text-surface-400">Created by</span>
              <a href="https://www.linkedin.com/in/maordayan/" target="_blank" rel="noreferrer"
                className="text-surface-200 text-xs hover:text-brand-400 transition-colors">
                Maor Dayan
              </a>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
