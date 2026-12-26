import React, { useEffect, useState } from 'react';
import { History, Download, Eye, RefreshCw, CheckCircle, Database } from 'lucide-react';
import { api } from '../services/api';

export default function ExperimentHistory({ onLoadExperiment }) {
  const [experiments, setExperiments] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedId, setSelectedId] = useState(null);

  const fetchExperiments = async () => {
    try {
      setIsLoading(true);
      const data = await api.getExperiments();
      setExperiments(data);
    } catch (err) {
      console.error('Failed to load experiments history:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchExperiments();
  }, []);

  const handleExportJSON = async (expId) => {
    try {
      const detail = await api.getExperimentDetail(expId);
      const dataStr = 'data:text/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(detail, null, 2));
      const downloadAnchor = document.createElement('a');
      downloadAnchor.setAttribute('href', dataStr);
      downloadAnchor.setAttribute('download', `honeypot_experiment_${expId.slice(0, 8)}.json`);
      document.body.appendChild(downloadAnchor);
      downloadAnchor.click();
      downloadAnchor.remove();
    } catch (err) {
      alert(`Export failed: ${err.message}`);
    }
  };

  const handleLoad = async (expId) => {
    setSelectedId(expId);
    try {
      const detail = await api.getExperimentDetail(expId);
      if (onLoadExperiment) {
        onLoadExperiment(detail);
      }
    } catch (err) {
      alert(`Failed to load experiment: ${err.message}`);
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '24px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <History size={20} color="var(--accent-sky)" />
          <h3 style={{ fontSize: '1.05rem', color: 'var(--text-primary)' }}>
            Experiment History & Audit Trail
          </h3>
        </div>

        <button
          type="button"
          className="btn btn-secondary"
          onClick={fetchExperiments}
          disabled={isLoading}
          style={{ padding: '6px 12px', fontSize: '0.75rem' }}
        >
          <RefreshCw size={13} className={isLoading ? 'animate-spin' : ''} />
          <span>Refresh History</span>
        </button>
      </div>

      {experiments.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '30px 0', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
          No optimization runs recorded yet. Execute a GA run above to save experiments into SQLite database.
        </div>
      ) : (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem', textAlign: 'left' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-subtle)', color: 'var(--text-muted)' }}>
                <th style={{ padding: '10px 12px' }}>Experiment ID</th>
                <th style={{ padding: '10px 12px' }}>Algorithm</th>
                <th style={{ padding: '10px 12px' }}>Budget (k)</th>
                <th style={{ padding: '10px 12px' }}>Interception Score</th>
                <th style={{ padding: '10px 12px' }}>Timestamp</th>
                <th style={{ padding: '10px 12px', textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {experiments.map((exp) => {
                const date = new Date(exp.created_at).toLocaleString();
                const isCurrent = selectedId === exp.id;
                return (
                  <tr
                    key={exp.id}
                    style={{
                      borderBottom: '1px solid var(--border-subtle)',
                      backgroundColor: isCurrent ? 'rgba(56, 189, 248, 0.08)' : 'transparent',
                      transition: 'background-color 0.15s ease',
                    }}
                  >
                    <td className="mono" style={{ padding: '10px 12px', color: 'var(--text-secondary)' }}>
                      {exp.id.slice(0, 8)}...
                    </td>
                    <td style={{ padding: '10px 12px' }}>
                      <span className="badge badge-amber" style={{ fontSize: '0.68rem', padding: '2px 6px' }}>
                        {exp.algorithm}
                      </span>
                    </td>
                    <td className="mono" style={{ padding: '10px 12px', color: 'var(--text-primary)' }}>
                      {exp.budget} nodes
                    </td>
                    <td className="mono" style={{ padding: '10px 12px', color: '#fbbf24', fontWeight: 700 }}>
                      {(exp.best_fitness * 100).toFixed(2)}%
                    </td>
                    <td style={{ padding: '10px 12px', color: 'var(--text-muted)', fontSize: '0.75rem' }}>
                      {date}
                    </td>
                    <td style={{ padding: '10px 12px', textAlign: 'right' }}>
                      <div style={{ display: 'inline-flex', gap: '8px' }}>
                        <button
                          type="button"
                          className="btn btn-secondary"
                          onClick={() => handleLoad(exp.id)}
                          style={{ padding: '4px 8px', fontSize: '0.72rem' }}
                          title="Load honeypot placement onto graph"
                        >
                          <Eye size={12} />
                          <span>View</span>
                        </button>
                        <button
                          type="button"
                          className="btn btn-secondary"
                          onClick={() => handleExportJSON(exp.id)}
                          style={{ padding: '4px 8px', fontSize: '0.72rem' }}
                          title="Download complete telemetry JSON"
                        >
                          <Download size={12} />
                          <span>JSON</span>
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
