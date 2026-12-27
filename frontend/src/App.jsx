import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import NetworkConfig from './components/NetworkConfig';
import GAControls from './components/GAControls';
import GraphCanvas from './components/GraphCanvas';
import AnalyticsDashboard from './components/AnalyticsDashboard';
import IDSMetricsCard from './components/IDSMetricsCard';
import ExperimentHistory from './components/ExperimentHistory';
import { api } from './services/api';
import { BarChart3, Cpu, History, AlertCircle, CheckCircle2 } from 'lucide-react';

export default function App() {
  // System & Model Status
  const [backendOnline, setBackendOnline] = useState(false);
  const [modelStatus, setModelStatus] = useState(null);
  const [isTraining, setIsTraining] = useState(false);

  // Network Topology
  const [topoConfig, setTopoConfig] = useState({
    num_nodes: 30,
    seed: 42,
    graph_type: 'barabasi_albert',
    m: 2,
  });
  const [topology, setTopology] = useState(null);
  const [isGeneratingTopo, setIsGeneratingTopo] = useState(false);

  // Attack Simulation
  const [attackPaths, setAttackPaths] = useState([]);
  const [showAttackPaths, setShowAttackPaths] = useState(false);

  // GA Optimization
  const [gaParams, setGaParams] = useState({
    budget: 4,
    population_size: 40,
    generations: 30,
    mutation_rate: 0.05,
    crossover_rate: 0.8,
    seed: 42,
    // Advanced options
    use_cost_mode: false,
    cost_budget: 10,
    overlap_penalty: 0.3,
    local_search: false,
    seed_with_greedy: false,
  });
  const [isOptimizing, setIsOptimizing] = useState(false);
  const [honeypotPlacement, setHoneypotPlacement] = useState([]);
  const [optimizationResult, setOptimizationResult] = useState(null);

  // Navigation Tabs: 'dashboard' | 'metrics' | 'history'
  const [activeTab, setActiveTab] = useState('dashboard');
  const [notification, setNotification] = useState(null);

  const showNotice = (msg, type = 'success') => {
    setNotification({ msg, type });
    setTimeout(() => setNotification(null), 4000);
  };

  // Initial load
  useEffect(() => {
    const initializeApp = async () => {
      try {
        const health = await api.getHealth();
        setBackendOnline(health?.status === 'healthy');

        const mStatus = await api.getModelStatus();
        setModelStatus(mStatus);

        // Generate initial topology
        await generateInitialNetwork(topoConfig);
      } catch (err) {
        console.error('Initialization error:', err);
        setBackendOnline(false);
      }
    };

    initializeApp();
  }, []);

  const generateInitialNetwork = async (config) => {
    try {
      setIsGeneratingTopo(true);
      const topo = await api.generateTopology(config);
      setTopology(topo);
      setHoneypotPlacement([]);
      setOptimizationResult(null);

      // Load attack simulation for topology
      const sim = await api.getAttackSimulation(topo.id, 12, config.seed);
      setAttackPaths(sim.paths || []);
      showNotice(`Generated ${topo.graph_type} topology with ${topo.num_nodes} nodes.`);
    } catch (err) {
      showNotice(`Failed to generate network: ${err.message}`, 'error');
    } finally {
      setIsGeneratingTopo(false);
    }
  };

  const handleGenerateTopology = () => {
    generateInitialNetwork(topoConfig);
  };

  const handleRunGA = async () => {
    if (!topology) return;

    try {
      setIsOptimizing(true);
      const result = await api.runOptimization({
        topology_id: topology.id,
        budget: gaParams.budget,
        population_size: gaParams.population_size,
        generations: gaParams.generations,
        mutation_rate: gaParams.mutation_rate,
        crossover_rate: gaParams.crossover_rate,
        seed: gaParams.seed,
        local_search: gaParams.local_search,
        seed_with_greedy: gaParams.seed_with_greedy,
        ...(gaParams.use_cost_mode
          ? { cost_budget: gaParams.cost_budget, overlap_penalty: gaParams.overlap_penalty }
          : {}),
      });

      setOptimizationResult(result);
      setHoneypotPlacement(result.best_placement || []);
      setActiveTab('dashboard');
      showNotice(`GA optimization completed! Best detection score: ${(result.best_fitness * 100).toFixed(2)}%`);
    } catch (err) {
      showNotice(`Optimization error: ${err.message}`, 'error');
    } finally {
      setIsOptimizing(false);
    }
  };

  const handleTrainModel = async () => {
    try {
      setIsTraining(true);
      const res = await api.trainModel();
      setModelStatus((prev) => ({
        ...prev,
        trained: true,
        metrics: res.metrics,
      }));
      showNotice('IDS Random Forest model trained successfully on CICIDS2017.');
    } catch (err) {
      showNotice(`Model training failed: ${err.message}`, 'error');
    } finally {
      setIsTraining(false);
    }
  };

  const handleLoadExperiment = (expDetail) => {
    setHoneypotPlacement(expDetail.best_placement || []);
    setOptimizationResult({
      best_fitness: expDetail.best_fitness,
      best_placement: expDetail.best_placement,
      fitness_history: expDetail.fitness_history,
      baseline_comparison: expDetail.baseline_comparison,
      budget: expDetail.budget,
    });
    setActiveTab('dashboard');
    showNotice(`Loaded Experiment ${expDetail.id.slice(0, 8)} honeypot placement.`);
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      {/* Toast Notification */}
      {notification && (
        <div style={{
          position: 'fixed',
          top: '20px',
          right: '20px',
          zIndex: 9999,
          background: notification.type === 'error' ? 'rgba(239, 68, 68, 0.95)' : 'rgba(16, 185, 129, 0.95)',
          color: '#ffffff',
          padding: '12px 20px',
          borderRadius: '8px',
          boxShadow: '0 8px 24px rgba(0,0,0,0.4)',
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          fontSize: '0.85rem',
          fontWeight: 600,
          backdropFilter: 'blur(8px)',
        }}>
          {notification.type === 'error' ? <AlertCircle size={18} /> : <CheckCircle2 size={18} />}
          <span>{notification.msg}</span>
        </div>
      )}

      {/* Top Navbar */}
      <Navbar
        modelStatus={modelStatus}
        backendOnline={backendOnline}
        onTrainModel={handleTrainModel}
        isTraining={isTraining}
      />

      {/* Main Container */}
      <main style={{
        flex: 1,
        padding: '0 20px 24px 20px',
        display: 'grid',
        gridTemplateColumns: '320px 1fr',
        gap: '20px',
        alignItems: 'start',
      }}>
        {/* Left Sidebar Controls */}
        <aside style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <NetworkConfig
            config={topoConfig}
            onChange={setTopoConfig}
            onGenerate={handleGenerateTopology}
            isGenerating={isGeneratingTopo}
            disabled={isOptimizing}
          />

          <GAControls
            gaParams={gaParams}
            onChange={setGaParams}
            onRunGA={handleRunGA}
            isOptimizing={isOptimizing}
            maxNodes={topology?.num_nodes}
            topologyLoaded={Boolean(topology)}
            showAttackPaths={showAttackPaths}
            onToggleAttackPaths={() => setShowAttackPaths(!showAttackPaths)}
          />
        </aside>

        {/* Right Main Content Panel */}
        <section style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Cytoscape Graph Canvas */}
          <GraphCanvas
            topology={topology}
            honeypotPlacement={honeypotPlacement}
            attackPaths={attackPaths}
            showAttackPaths={showAttackPaths}
          />

          {/* Tab Navigation */}
          <div style={{
            display: 'flex',
            gap: '8px',
            borderBottom: '1px solid var(--border-subtle)',
            paddingBottom: '12px',
          }}>
            <button
              type="button"
              className={`btn ${activeTab === 'dashboard' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('dashboard')}
              style={{ fontSize: '0.82rem' }}
            >
              <BarChart3 size={15} />
              <span>GA Convergence & Baselines</span>
            </button>

            <button
              type="button"
              className={`btn ${activeTab === 'metrics' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('metrics')}
              style={{ fontSize: '0.82rem' }}
            >
              <Cpu size={15} />
              <span>IDS Model Evaluation (CICIDS2017)</span>
            </button>

            <button
              type="button"
              className={`btn ${activeTab === 'history' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('history')}
              style={{ fontSize: '0.82rem' }}
            >
              <History size={15} />
              <span>Experiment History</span>
            </button>
          </div>

          {/* Active Tab Views */}
          {activeTab === 'dashboard' && (
            <AnalyticsDashboard optimizationResult={optimizationResult} />
          )}

          {activeTab === 'metrics' && (
            <IDSMetricsCard modelStatus={modelStatus} />
          )}

          {activeTab === 'history' && (
            <ExperimentHistory onLoadExperiment={handleLoadExperiment} />
          )}
        </section>
      </main>
    </div>
  );
}
