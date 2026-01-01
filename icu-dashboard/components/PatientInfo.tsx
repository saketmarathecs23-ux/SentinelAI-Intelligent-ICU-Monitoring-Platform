import React from 'react';

const PatientInfo = () => {
  return (
    <div className="bg-gray-800 p-4 rounded-lg shadow-lg text-white h-full">
      <h2 className="text-lg font-bold mb-4">Patient Information</h2>
      <div>
        <p><span className="font-semibold">Patient ID:</span> 12345</p>
        <p><span className="font-semibold">Bed No:</span> 7</p>
        <p><span className="font-semibold">Status:</span> <span className="text-yellow-400">Critical</span></p>
      </div>
    </div>
  );
};

export default PatientInfo;
