import React from 'react';

const LLMPanel = () => {
  return (
    <div className="glass-card card-glow p-5 rounded-xl text-white h-full flex flex-col">
      <h2 className="text-teal-400 text-xs font-semibold uppercase tracking-wider mb-4">AI Clinical Assistant</h2>
      <div className="flex-grow bg-slate-900/50 rounded-lg p-3 mb-4 overflow-y-auto border border-slate-700/30">
        <div className="flex gap-2 items-start">
          <div className="w-6 h-6 rounded-full bg-teal-600 flex items-center justify-center text-xs font-bold flex-shrink-0">AI</div>
          <p className="text-sm text-slate-300 leading-relaxed">Patient vitals appear stable. Continue current monitoring protocol.</p>
        </div>
      </div>
      <div className="flex gap-2">
        <input 
          type="text" 
          className="flex-1 bg-slate-800/50 border border-slate-700/50 rounded-lg px-4 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-teal-500/50 transition-colors" 
          placeholder="Ask about patient status..."
        />
        <button className="bg-teal-600 hover:bg-teal-500 text-white font-medium px-4 rounded-lg transition-colors">
          Send
        </button>
      </div>
    </div>
  );
};

export default LLMPanel;
