import React from 'react';

const PatientInfo = () => {
  return (
    <div className="glass-card card-glow p-5 rounded-xl text-white h-full">
      <h2 className="text-teal-400 text-xs font-semibold uppercase tracking-wider mb-4">Patient Information</h2>
      <div className="space-y-3">
        <div className="flex justify-between items-center py-2 border-b border-slate-700/50">
          <span className="text-slate-400 text-sm">Patient ID</span>
          <span className="font-semibold text-slate-200">12345</span>
        </div>
        <div className="flex justify-between items-center py-2 border-b border-slate-700/50">
          <span className="text-slate-400 text-sm">Bed No</span>
          <span className="font-semibold text-slate-200">7</span>
        </div>
        <div className="flex justify-between items-center py-2">
          <span className="text-slate-400 text-sm">Admission</span>
          <span className="font-semibold text-slate-200">ICU-A</span>
        </div>
      </div>
    </div>
  );
};

export default PatientInfo;
