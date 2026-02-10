import type { NextPage } from 'next';
import Head from 'next/head';
import { useEffect, useState, useRef } from 'react';
import Navbar from '../components/Navbar';
import VitalsCard from '../components/VitalsCard';
import PatientInfo from '../components/PatientInfo';
import LLMPanel from '../components/LLMPanel';
import ScenarioControls from '../components/ScenarioControls';
import CriticalToast from '../components/CriticalToast';
import { getVitals, Vitals } from '../lib/api';

const Home: NextPage = () => {
  const [vitals, setVitals] = useState<Vitals | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showCriticalToast, setShowCriticalToast] = useState(false);
  const lastAlertLevelRef = useRef<string | null>(null);

  useEffect(() => {
    // Fetch vitals immediately on mount
    const fetchVitals = async () => {
      try {
        const data = await getVitals();
        setVitals(data);
        setError(null);
        setLoading(false);
        
        // Trigger toast when transitioning TO critical
        if (data.alert_level === 'CRITICAL' && lastAlertLevelRef.current !== 'CRITICAL') {
          setShowCriticalToast(true);
        }
        lastAlertLevelRef.current = data.alert_level || null;
      } catch (err) {
        setError('Backend offline');
        setLoading(false);
      }
    };

    fetchVitals();

    // Auto-refresh every 3 seconds
    const interval = setInterval(fetchVitals, 3000);

    // Cleanup on unmount
    return () => clearInterval(interval);
  }, []);

  // Loading state
  if (loading) {
    return (
      <div className="min-h-screen text-white flex items-center justify-center">
        <div className="text-center glass-card card-glow p-8 rounded-xl">
          <div className="w-8 h-8 border-2 border-teal-500 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-slate-400">Connecting to ICU server...</p>
        </div>
      </div>
    );
  }

  // Error state
  if (error || !vitals) {
    return (
      <div className="min-h-screen text-white flex items-center justify-center">
        <div className="text-center glass-card card-glow p-8 rounded-xl border border-red-500/30">
          <div className="w-12 h-12 border-2 border-red-500 rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="text-red-500 text-xl">!</span>
          </div>
          <p className="text-red-400 text-lg font-medium">{error || 'Backend offline'}</p>
          <p className="text-slate-500 mt-2 text-sm">Retrying every 3 seconds...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen text-white">
      <Head>
        <title>ICU Vitals Dashboard</title>
        <meta name="description" content="Live ICU Vitals Dashboard" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      {/* Critical Alert Toast */}
      <CriticalToast 
        show={showCriticalToast} 
        onDismiss={() => setShowCriticalToast(false)} 
      />

      <Navbar />

      <main className="p-6">
        {/* Alert Status Panel */}
        {vitals.alert_level && (
          <div className={`
            mb-6 p-5 rounded-xl border
            ${vitals.alert_level === 'CRITICAL' 
              ? 'bg-red-600/15 border-red-500/50 shadow-lg shadow-red-500/10' 
              : ''}
            ${vitals.alert_level === 'WARNING' 
              ? 'bg-amber-500/10 border-amber-500/50 shadow-lg shadow-amber-500/10' 
              : ''}
            ${vitals.alert_level === 'NORMAL' 
              ? 'bg-green-600/15 border-green-600/50 shadow-lg shadow-green-500/10' 
              : ''}
          `}>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                {/* Status Indicator */}
                <div className={`
                  w-3 h-3 rounded-full
                  ${vitals.alert_level === 'CRITICAL' ? 'bg-red-500' : ''}
                  ${vitals.alert_level === 'WARNING' ? 'bg-amber-500' : ''}
                  ${vitals.alert_level === 'NORMAL' ? 'bg-green-500' : ''}
                `} />
                
                <div>
                  <span className={`
                    text-xs uppercase tracking-wider
                    ${vitals.alert_level === 'CRITICAL' ? 'text-red-400' : ''}
                    ${vitals.alert_level === 'WARNING' ? 'text-amber-400' : ''}
                    ${vitals.alert_level === 'NORMAL' ? 'text-green-400' : ''}
                  `}>
                    Patient Status
                  </span>
                  <h2 className={`
                    text-lg
                    ${vitals.alert_level === 'CRITICAL' ? 'text-red-100 font-bold' : ''}
                    ${vitals.alert_level === 'WARNING' ? 'text-amber-100 font-semibold' : ''}
                    ${vitals.alert_level === 'NORMAL' ? 'text-green-100 font-medium' : ''}
                  `}>
                    {vitals.alert_level === 'CRITICAL' && 'CRITICAL — Immediate Attention Required'}
                    {vitals.alert_level === 'WARNING' && 'WARNING — Monitor Closely'}
                    {vitals.alert_level === 'NORMAL' && 'NORMAL — Vitals Stable'}
                  </h2>
                </div>
              </div>

              {/* Alert Reason */}
              {vitals.clinical_alert?.alert_reason && (
                <p className={`
                  text-sm max-w-md text-right
                  ${vitals.alert_level === 'CRITICAL' ? 'text-red-300' : ''}
                  ${vitals.alert_level === 'WARNING' ? 'text-amber-300' : ''}
                  ${vitals.alert_level === 'NORMAL' ? 'text-green-300/70' : ''}
                `}>
                  {vitals.clinical_alert.alert_reason}
                </p>
              )}
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Left Column */}
          <div className="lg:col-span-1">
            <PatientInfo />
          </div>

          {/* Center Column */}
          <div className="lg:col-span-2">
            <ScenarioControls currentScenario={vitals.scenario} />
            <div className="grid grid-cols-2 gap-4">
              <VitalsCard title="Heart Rate" value={Math.round(vitals.HR)} unit="bpm" />
              <VitalsCard title="Blood Pressure" value={`${Math.round(vitals.BP_sys)}/${Math.round(vitals.BP_dia)}`} unit="mmHg" />
              <VitalsCard title="SpO2" value={Math.round(vitals.SpO2)} unit="%" />
              <VitalsCard title="Temperature" value={vitals.Temp.toFixed(1)} unit="°C" />
              <VitalsCard title="Resp Rate" value={Math.round(vitals.RR)} unit="/min" />
              <VitalsCard title="MAP" value={Math.round(vitals.MAP || 0)} unit="mmHg" />
            </div>
          </div>

          {/* Right Column */}
          <div className="lg:col-span-1">
            <LLMPanel />
          </div>
        </div>
      </main>
    </div>
  );
};

export default Home;
