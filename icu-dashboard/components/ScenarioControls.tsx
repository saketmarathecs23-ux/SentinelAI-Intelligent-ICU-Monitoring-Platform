import React, { useState } from 'react';
import { setScenario } from '../lib/api';

interface ScenarioControlsProps {
  currentScenario: string;
}

const SCENARIOS = [
  { id: 'stable', label: 'Stable', color: 'bg-green-600 hover:bg-green-700' },
  { id: 'tachycardia', label: 'Tachycardia', color: 'bg-yellow-500 hover:bg-yellow-600' },
  { id: 'hypotension', label: 'Hypotension', color: 'bg-orange-500 hover:bg-orange-600' },
  { id: 'sepsis', label: 'Sepsis', color: 'bg-red-600 hover:bg-red-700' },
];

const ScenarioControls: React.FC<ScenarioControlsProps> = ({ currentScenario }) => {
  const [loadingScenario, setLoadingScenario] = useState<string | null>(null);

  const handleScenarioChange = async (scenario: string) => {
    if (loadingScenario) return; // Prevent double-clicks
    
    setLoadingScenario(scenario);
    try {
      await setScenario(scenario);
    } catch (err) {
      console.error('Failed to set scenario:', err);
    } finally {
      setLoadingScenario(null);
    }
  };

  return (
    <div className="glass-card card-glow p-5 rounded-xl mb-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-teal-400 text-xs font-semibold uppercase tracking-wider">Simulation Controls</h2>
        <span className="text-xs text-slate-500">
          Current: <span className="text-teal-400 font-semibold capitalize">{currentScenario}</span>
        </span>
      </div>
      
      <div className="flex flex-wrap gap-3">
        {SCENARIOS.map((scenario) => (
          <button
            key={scenario.id}
            onClick={() => handleScenarioChange(scenario.id)}
            disabled={loadingScenario !== null}
            className={`
              ${scenario.color}
              px-5 py-2.5 rounded-lg font-medium text-white text-sm
              transition-all duration-200 shadow-lg
              disabled:opacity-50 disabled:cursor-not-allowed
              ${currentScenario === scenario.id ? 'ring-2 ring-white/50 scale-105' : 'hover:scale-105'}
            `}
          >
            {loadingScenario === scenario.id ? (
              <span className="flex items-center gap-2">
                <span className="animate-spin">⟳</span>
                Loading...
              </span>
            ) : (
              scenario.label
            )}
          </button>
        ))}
      </div>
    </div>
  );
};

export default ScenarioControls;
