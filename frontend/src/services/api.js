/**
 * API client service for communicating with the FastAPI backend.
 */

const BASE_URL = ''; // Relative URL for Vite proxy

async function handleResponse(res) {
  if (!res.ok) {
    let errorMsg = `HTTP Error ${res.status}`;
    try {
      const errorData = await res.json();
      errorMsg = errorData.detail || errorMsg;
    } catch {
      // Non-JSON error
    }
    throw new Error(errorMsg);
  }
  return res.json();
}

export const api = {
  // Health & System
  async getHealth() {
    const res = await fetch(`${BASE_URL}/health`);
    return handleResponse(res);
  },

  // IDS Classifier Model
  async getModelStatus() {
    const res = await fetch(`${BASE_URL}/api/ids-model/status`);
    return handleResponse(res);
  },

  async trainModel() {
    const res = await fetch(`${BASE_URL}/api/ids-model/train`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    });
    return handleResponse(res);
  },

  // Topology
  async generateTopology(params) {
    const res = await fetch(`${BASE_URL}/api/topology/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params),
    });
    return handleResponse(res);
  },

  async getTopology(topologyId) {
    const res = await fetch(`${BASE_URL}/api/topology/${topologyId}`);
    return handleResponse(res);
  },

  // Attack Simulation
  async getAttackSimulation(topologyId, numPaths = 12, seed = 42) {
    const res = await fetch(
      `${BASE_URL}/api/attack-simulation/${topologyId}?num_paths=${numPaths}&seed=${seed}`
    );
    return handleResponse(res);
  },

  // Genetic Algorithm Optimization
  async runOptimization(params) {
    const res = await fetch(`${BASE_URL}/api/optimize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params),
    });
    return handleResponse(res);
  },

  // Baselines
  async runBaselines(params) {
    const res = await fetch(`${BASE_URL}/api/baselines/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params),
    });
    return handleResponse(res);
  },

  // Experiments History
  async getExperiments() {
    const res = await fetch(`${BASE_URL}/api/experiments`);
    return handleResponse(res);
  },

  async getExperimentDetail(experimentId) {
    const res = await fetch(`${BASE_URL}/api/experiments/${experimentId}`);
    return handleResponse(res);
  },
};
