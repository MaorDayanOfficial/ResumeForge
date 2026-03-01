'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { motion } from 'framer-motion';
import { FileText, PlusCircle, Settings, Zap, Sparkles } from 'lucide-react';

const nav = [
  { href: '/resumes', label: 'Resumes', icon: FileText, exact: true },
  { href: '/resumes/new', label: 'Create New', icon: PlusCircle },
  { href: '/settings', label: 'Settings', icon: Settings },
];

export default function AppLayout({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  return (
    <div className="flex h-screen overflow-hidden">
      <aside className="w-[220px] shrink-0 bg-surface-950 border-r border-white/[.04] flex flex-col">
        {/* Brand */}
        <div className="h-14 px-5 flex items-center gap-2.5 border-b border-white/[.04]">
          <div className="relative">
            <div className="w-7 h-7 bg-gradient-to-br from-brand-500 to-emerald-500 rounded-lg flex items-center justify-center">
              <Zap className="w-3.5 h-3.5 text-white" />
            </div>
            <div className="absolute -top-0.5 -right-0.5 w-2 h-2 bg-emerald-400 rounded-full ring-2 ring-surface-950" />
          </div>
          <div className="leading-none">
            <span className="text-[13px] font-bold font-display text-surface-100 tracking-tight">ResumeForge</span>
            <span className="block text-[9px] text-emerald-400/80 font-semibold tracking-[.15em]">PREMIUM</span>
          </div>
        </div>

        <nav className="flex-1 px-3 py-3 space-y-0.5">
          {nav.map(({ href, label, icon: Icon, exact }) => {
            const active = exact ? path === href : path.startsWith(href);
            return (
              <Link key={href} href={href}
                className={`group relative flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium transition-all ${active ? 'text-brand-300 bg-brand-500/[.06]' : 'text-surface-500 hover:text-surface-300 hover:bg-white/[.03]'}`}
              >
                {active && <motion.div layoutId="sidebar" className="absolute left-0 top-1/2 -translate-y-1/2 w-[3px] h-4 bg-brand-500 rounded-full" transition={{ type: 'spring', stiffness: 500, damping: 30 }} />}
                <Icon className={`w-[16px] h-[16px] ${active ? 'text-brand-400' : 'text-surface-600 group-hover:text-surface-400'}`} />
                {label}
              </Link>
            );
          })}
        </nav>

        <div className="px-4 py-3 border-t border-white/[.04] space-y-1.5">
          <div className="flex items-center gap-1.5 text-[10px] text-emerald-400/70 font-medium px-1">
            <Sparkles className="w-3 h-3" /> All features unlocked
          </div>
          <div className="text-[10px] text-surface-600 px-1">
            v1.2.0 &middot; Local Edition
          </div>
          <a href="https://www.linkedin.com/in/maordayan/" target="_blank" rel="noreferrer"
            className="block text-[10px] text-surface-600 hover:text-brand-400 transition-colors px-1">
            Created by Maor Dayan
          </a>
        </div>
      </aside>
      <main className="flex-1 overflow-hidden">{children}</main>
    </div>
  );
}
