import React from 'react';
import { Info } from 'lucide-react';

export const DisclaimerBanner: React.FC = () => {
  return (
    <footer className="w-full bg-slate-100/80 border-t border-slate-200/80 px-4 py-2.5 text-xs text-slate-600 flex flex-col sm:flex-row items-center justify-between gap-2 select-none">
      <div className="flex items-center gap-2">
        <Info className="w-4 h-4 text-slate-400 shrink-0" />
        <span>
          <strong className="font-semibold text-slate-700">Notice:</strong> This system provides AI-based stress-related indicators for workplace monitoring and research purposes. It is not a medical diagnosis.
        </span>
      </div>
      <div className="flex items-center gap-3 text-slate-400 text-[11px]">
        <span>Model: POS-rPPG + RF 16D Fusion</span>
        <span>•</span>
        <span>Privacy Mode: In-Memory Video Only</span>
      </div>
    </footer>
  );
};
