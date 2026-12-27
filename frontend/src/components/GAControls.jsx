import React from 'react';
import { Dna, Play, ShieldAlert, Zap, SlidersHorizontal, Eye, EyeOff } from 'lucide-react';

export default function GAControls({
  gaParams,
  onChange,
  onRunGA,
  isOptimizing,
  maxNodes,
  topologyLoaded,
  showAttackPaths,
  onToggleAttackPaths,
}) {
  const maxBudget = Math.max(1, Math.min(30, maxNodes ? Math.floor(maxNodes * 0.5) : 10));

  return (
    <div className="glass-panel" style={{ padding: '20px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Dna size={18} color="var(--accent-honeypot)" />
          <h3 style={{ fontSize: '1rem', color: 'var(--text-primary)' }}>Genetic Algorithm</h3>
        </div>
        <span className="badge badge-amber">Optimization Engine</span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
        {/* Budget k slider */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Honeypot Budget (k)</span>
            <span className="mono" style={{ fontSize: '0.85rem', color: 'var(--accent-honeypot)', fontWeight: 700 }}>
              {gaParams.budget} Honeypots
            </span>
          </div>
          <input
            type="range"
            min="1"
            max={maxBudget}
            value={gaParams.budget}
            onChange={(e) => onChange({ ...gaParams, budget: parseInt(e.target.value, 10) })}
            disabled={!topologyLoaded || isOptimizing}
            style={{
              accentColor: 'var(--accent-honeypot)',
            }}
          />
          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '2px', fontSize: '0.65rem', color: 'var(--text-muted)' }}>
            <span>Min: 1</span>
            <span>Max: {maxBudget}</span>
          </div>
        </div>

        {/* Hyperparameters Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
              Population Size
            </label>
            <input
              type="number"
              className="form-input mono"
              min="10"
              max="150"
              value={gaParams.population_size}
              onChange={(e) => onChange({ ...gaParams, population_size: parseInt(e.target.value, 10) || 10 })}
              disabled={!topologyLoaded || isOptimizing}
            />
          </div>
          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
              Generations
            </label>
            <input
              type="number"
              className="form-input mono"
              min="5"
              max="200"
              value={gaParams.generations}
              onChange={(e) => onChange({ ...gaParams, generations: parseInt(e.target.value, 10) || 5 })}
              disabled={!topologyLoaded || isOptimizing}
            />
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
              Mutation Rate
            </label>
            <input
              type="number"
              step="0.01"
              min="0.01"
              max="0.5"
              className="form-input mono"
              value={gaParams.mutation_rate}
              onChange={(e) => onChange({ ...gaParams, mutation_rate: parseFloat(e.target.value) || 0.05 })}
              disabled={!topologyLoaded || isOptimizing}
            />
          </div>
          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
              Crossover Rate
            </label>
            <input
              type="number"
              step="0.05"
              min="0.1"
              max="1.0"
              className="form-input mono"
              value={gaParams.crossover_rate}
              onChange={(e) => onChange({ ...gaParams, crossover_rate: parseFloat(e.target.value) || 0.8 })}
              disabled={!topologyLoaded || isOptimizing}
            />
          </div>
        </div>

        {/* Advanced options */}
        <details style={{ background: 'var(--bg-surface-elevated)', borderRadius: '8px', border: '1px solid var(--border-subtle)', padding: '8px 12px' }}>
          <summary style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', cursor: 'pointer' }}>
            Advanced options
          </summary>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', marginTop: '10px' }}>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'flex', gap: '8px', alignItems: 'center' }}>
              <input
                type="checkbox"
                checked={!!gaParams.local_search}
                onChange={(e) => onChange({ ...gaParams, local_search: e.target.checked })}
                disabled={!topologyLoaded || isOptimizing}
              />
              Local search (swap hill-climbing)
            </label>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'flex', gap: '8px', alignItems: 'center' }}>
              <input
                type="checkbox"
                checked={!!gaParams.seed_with_greedy}
                onChange={(e) => onChange({ ...gaParams, seed_with_greedy: e.target.checked })}
                disabled={!topologyLoaded || isOptimizing}
              />
              Seed population with greedy solution
            </label>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'flex', gap: '8px', alignItems: 'center' }}>
              <input
                type="checkbox"
                checked={!!gaParams.use_cost_mode}
                onChange={(e) => onChange({ ...gaParams, use_cost_mode: e.target.checked })}
                disabled={!topologyLoaded || isOptimizing}
              />
              Cost budget + overlap penalty (replaces k)
            </label>
            {gaParams.use_cost_mode && (
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                    Total cost budget
                  </label>
                  <input
                    type="number"
                    className="form-input mono"
                    min="1"
                    max="500"
                    value={gaParams.cost_budget}
                    onChange={(e) => onChange({ ...gaParams, cost_budget: parseFloat(e.target.value) || 1 })}
                    disabled={!topologyLoaded || isOptimizing}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                    Overlap penalty (0-1)
                  </label>
                  <input
                    type="number"
                    step="0.05"
                    min="0"
                    max="1"
                    className="form-input mono"
                    value={gaParams.overlap_penalty}
                    onChange={(e) => onChange({ ...gaParams, overlap_penalty: Math.min(1, Math.max(0, parseFloat(e.target.value) || 0)) })}
                    disabled={!topologyLoaded || isOptimizing}
                  />
                </div>
              </div>
            )}
          </div>
        </details>

        {/* Attack Paths Toggle */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '8px 12px',
          background: 'var(--bg-surface-elevated)',
          borderRadius: '8px',
          border: '1px solid var(--border-subtle)',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <ShieldAlert size={15} color="var(--accent-danger)" />
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Show Attack Trajectories</span>
          </div>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={onToggleAttackPaths}
            disabled={!topologyLoaded}
            style={{ padding: '4px 8px', fontSize: '0.7rem' }}
          >
            {showAttackPaths ? <EyeOff size={13} /> : <Eye size={13} />}
            <span>{showAttackPaths ? 'Hide' : 'Show'}</span>
          </button>
        </div>

        {/* Execute GA Button */}
        <button
          type="button"
          className="btn btn-amber"
          onClick={onRunGA}
          disabled={!topologyLoaded || isOptimizing}
          style={{ width: '100%', padding: '12px', marginTop: '6px' }}
        >
          {isOptimizing ? (
            <>
              <Zap size={16} className="animate-spin" />
              <span>Evolving Chromosomes...</span>
            </>
          ) : (
            <>
              <Play size={16} />
              <span>Run GA Optimization</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
}
