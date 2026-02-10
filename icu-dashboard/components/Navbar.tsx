import React from 'react';

const Navbar = () => {
  return (
    <nav className="glass-card border-b border-slate-700/50 text-white px-6 py-4 flex justify-between items-center">
      <div className="flex items-center gap-3">
        <div className="w-2 h-8 bg-teal-500 rounded-full"></div>
        <h1 className="text-xl font-semibold tracking-tight">ICU Vitals Dashboard</h1>
        <div className="flex items-center gap-1.5 ml-3 px-2 py-1 rounded bg-green-950/50 border border-green-700/30">
          <span className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse"></span>
          <span className="text-xs font-medium text-green-400 uppercase tracking-wide">Live</span>
        </div>
      </div>
      <div className="flex gap-2">
        <button className="bg-slate-700/50 hover:bg-slate-600/50 text-slate-300 font-medium py-2 px-4 rounded-lg transition-colors border border-slate-600/50">
          Summary
        </button>
      </div>
    </nav>
  );
};

export default Navbar;
