'use client';
import { useStore } from '@/lib/store';
import { motion, AnimatePresence } from 'framer-motion';
import { CheckCircle, AlertCircle, Info, X } from 'lucide-react';

const cfg = {
  ok: { Icon: CheckCircle, cls: 'bg-emerald-500/10 text-emerald-400 ring-emerald-500/20' },
  err: { Icon: AlertCircle, cls: 'bg-red-500/10 text-red-400 ring-red-500/20' },
  info: { Icon: Info, cls: 'bg-brand-500/10 text-brand-400 ring-brand-500/20' },
};

export default function Toasts() {
  const { toasts, dismissToast } = useStore();
  return (
    <div className="fixed bottom-5 right-5 z-[100] flex flex-col gap-2 pointer-events-none">
      <AnimatePresence>
        {toasts.map(t => {
          const { Icon, cls } = cfg[t.type];
          return (
            <motion.div key={t.id}
              initial={{ opacity: 0, y: 20, scale: 0.92 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, x: 60 }}
              className={`pointer-events-auto flex items-center gap-2.5 px-4 py-2.5 rounded-xl ring-1 shadow-[0_8px_30px_rgba(0,0,0,.3)] text-sm font-medium ${cls}`}
            >
              <Icon className="w-4 h-4 shrink-0" />
              {t.msg}
              <button onClick={() => dismissToast(t.id)} className="ml-1 opacity-40 hover:opacity-100"><X className="w-3 h-3" /></button>
            </motion.div>
          );
        })}
      </AnimatePresence>
    </div>
  );
}
