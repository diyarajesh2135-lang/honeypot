import React from 'react';
import { Network, Sparkles, Sliders, RefreshCw, Hash, Layers } from 'lucide-react';

export default function NetworkConfig({
  config,
  onChange,
  onGenerate,
  isGenerating,
  disabled,
}) {
  const handlePreset = (nodes, graphType, seed, m = 2) => {
    onChange({
      ...config,
      num_nodes: nodes,
      graph_type: graphType,
      seed: seed,
      m: m,
    });
  };

  return (
    <div className="glass-panel" style={{ padding: '20px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Network size={18} color="var(--accent-sky)" />
          <h3 style={{ fontSize: '1rem', color: 'var(--text-primary)' }}>Network Topology</h3>
        </div>
        <span className="badge badge-blue">Graph Generator</span>
      </div>

      {/* Quick Presets */}
      <div style={{ marginBottom: '16px' }}>
        <label style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'block', marginBottom: '6px' }}>
          Topology Presets
        </label>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '6px' }}>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => handlePreset(20, 'barabasi_albert', 42, 2)}
            style={{ fontSize: '0.72rem', padding: '6px 4px' }}
          >
            Small (20)
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => handlePreset(35, 'barabasi_albert', 101, 2)}
            style={{ fontSize: '0.72rem', padding: '6px 4px' }}
          >
            Medium (35)
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => handlePreset(50, 'barabasi_albert', 2024, 2)}
            style={{ fontSize: '0.72rem', padding: '6px 4px' }}
          >
            Large (50)
          </button>
        </div>
      </div>

      {/* Form Controls */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
        {/* Nodes Count */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Node Count (N)</span>
            <span className="mono" style={{ fontSize: '0.85rem', color: 'var(--accent-sky)', fontWeight: 600 }}>
              {config.num_nodes} nodes
            </span>
          </div>
          <input
            type="range"
            min="10"
            max="80"
            step="5"
            value={config.num_nodes}
            onChange={(e) => onChange({ ...config, num_nodes: parseInt(e.target.value, 10) })}
            disabled={disabled || isGenerating}
          />
        </div>

        {/* Graph Model */}
        <div>
          <label style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '6px' }}>
            Graph Topology Model
          </label>
          <select
            className="form-input"
            value={config.graph_type}
            onChange={(e) => onChange({ ...config, graph_type: e.target.value })}
            disabled={disabled || isGenerating}
          >
            <option value="barabasi_albert">Barabási-Albert (Scale-Free Hubs)</option>
            <option value="watts_strogatz">Watts-Strogatz (Small-World)</option>
            <option value="erdos_renyi">Erdős-Rényi (Random Graph)</option>
          </select>
        </div>

        {/* Seed & Attachment Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
              Random Seed
            </label>
            <input
              type="number"
              className="form-input mono"
              value={config.seed}
              onChange={(e) => onChange({ ...config, seed: parseInt(e.target.value, 10) || 0 })}
              disabled={disabled || isGenerating}
            />
          </div>
          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
              Edge Factor (m)
            </label>
            <input
              type="number"
              className="form-input mono"
              min="1"
              max="5"
              value={config.m}
              onChange={(e) => onChange({ ...config, m: parseInt(e.target.value, 10) || 2 })}
              disabled={disabled || isGenerating}
            />
          </div>
        </div>

        {/* Generate Button */}
        <button
          type="button"
          className="btn btn-primary"
          onClick={onGenerate}
          disabled={disabled || isGenerating}
          style={{ width: '100%', marginTop: '4px', padding: '10px' }}
        >
          {isGenerating ? (
            <>
              <RefreshCw size={16} className="animate-spin" />
              <span>Generating Graph...</span>
            </>
          ) : (
            <>
              <Sparkles size={16} />
              <span>Generate Network</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
}
