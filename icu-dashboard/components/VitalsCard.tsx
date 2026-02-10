import React from 'react';

interface VitalsCardProps {
  title: string;
  value: string | number;
  unit: string;
}

const VitalsCard: React.FC<VitalsCardProps> = ({ title, value, unit }) => {
  return (
    <div className="glass-card card-glow p-5 rounded-xl text-white transition-all duration-300 hover:scale-[1.02]">
      <h2 className="text-teal-400 text-xs font-semibold uppercase tracking-wider">{title}</h2>
      <p className="text-4xl font-bold mt-3 vitals-value">
        {value}
        <span className="text-xl font-medium text-slate-400 ml-2">{unit}</span>
      </p>
    </div>
  );
};

export default VitalsCard;
