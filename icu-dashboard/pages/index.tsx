import type { NextPage } from 'next';
import Head from 'next/head';
import Navbar from '../components/Navbar';
import VitalsCard from '../components/VitalsCard';
import PatientInfo from '../components/PatientInfo';
import LLMPanel from '../components/LLMPanel';

const Home: NextPage = () => {
  return (
    <div className="bg-gray-900 min-h-screen text-white">
      <Head>
        <title>ICU Vitals Dashboard</title>
        <meta name="description" content="Live ICU Vitals Dashboard" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <Navbar />

      <main className="p-4">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
          {/* Left Column */}
          <div className="lg:col-span-1">
            <PatientInfo />
          </div>

          {/* Center Column */}
          <div className="lg:col-span-2 grid grid-cols-2 gap-4">
            <VitalsCard title="Heart Rate" value={110} unit="bpm" />
            <VitalsCard title="Blood Pressure" value="140/90" unit="mmHg" />
            <VitalsCard title="SpO2" value={92} unit="%" />
            <VitalsCard title="Temperature" value={38.5} unit="°C" />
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
