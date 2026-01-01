import React from 'react';

const LLMPanel = () => {
  return (
    <div className="bg-gray-800 p-4 rounded-lg shadow-lg text-white h-full flex flex-col">
      <h2 className="text-lg font-bold mb-4">LLM Analysis</h2>
      <div className="flex-grow bg-gray-900 rounded p-2 mb-4 overflow-y-auto">
        {/* Chat messages will go here */}
        <p className="text-sm text-gray-400">LLM: Patient shows signs of tachycardia. Recommend monitoring HR closely.</p>
      </div>
      <div className="flex">
        <textarea className="w-full bg-gray-700 rounded-l p-2 text-white" placeholder="Ask a question..."></textarea>
        <button className="bg-blue-500 hover:bg-blue-600 text-white font-bold py-2 px-4 rounded-r">
          Send
        </button>
      </div>
    </div>
  );
};

export default LLMPanel;
