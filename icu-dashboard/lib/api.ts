/**
 * API helper for fetching live vitals from FastAPI backend.
 */

const API_BASE_URL = "http://127.0.0.1:8000";

/**
 * Vitals data structure from the backend.
 */
export interface Vitals {
  HR: number;
  BP_sys: number;
  BP_dia: number;
  SpO2: number;
  RR: number;
  Temp: number;
  scenario: string;
  timestamp: string;
  MAP?: number;
  alert_level?: "NORMAL" | "WARNING" | "CRITICAL";
  risk_assessment?: {
    mews_score: number;
    risk_level: string;
    clinical_risk_score: number;
    risk_factors: string[];
  };
  clinical_alert?: {
    alert_level: string;
    alert_reason: string;
    priority_score: number;
  };
}

/**
 * Fetch current vitals snapshot from the ICU server.
 */
export async function getVitals(): Promise<Vitals> {
  const response = await fetch(`${API_BASE_URL}/snapshot`);
  
  if (!response.ok) {
    throw new Error(`Failed to fetch vitals: ${response.status}`);
  }
  
  return response.json();
}

/**
 * Set the simulation scenario on the backend.
 */
export async function setScenario(scenario: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/set_scenario`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ scenario }),
  });

  if (!response.ok) {
    throw new Error(`Failed to set scenario: ${response.status}`);
  }
}
