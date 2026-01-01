import React from 'react';

interface VitalsCardProps {
  title: string;
  value: string | number;
  unit: string;
}

const VitalsCard: React.FC<VitalsCardProps> = ({ title, value, unit }) => {
  return (
    <div className="bg-gray-800 p-4 rounded-lg shadow-lg text-white">
      <h2 className="text-gray-400 text-sm font-bold">{title}</h2>
      <p className="text-4xl font-bold mt-2">{value}<span className="text-2xl font-semibold ml-1">{unit}</span></p>
    </div>
  );
};

export default VitalsCard;
