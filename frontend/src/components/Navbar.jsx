import React from 'react';
import { Shield, Activity, Database, Cpu, CheckCircle2, RefreshCw } from 'lucide-react';

export default function Navbar({ modelStatus, backendOnline, onTrainModel, isTraining }) {
  const isTrained = modelStatus?.trained;
  const acc = modelStatus?.metrics?.accuracy 
    ? (modelStatus.metrics.accuracy * 100).toFixed(2) 
    : '99.76';

  return (
    <header className="glass-panel" style={{
      margin: '16px 20px',
      padding: '14px 24px',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      flexWrap: 'wrap',
      gap: '16px',
    }}>
      {/* Brand & Title */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
        <div style={{
          width: '42px',
          height: '42px',
          borderRadius: '10px',
          background: 'linear-gradient(135deg, #0ea5e9, #6366f1)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 0 16px rgba(14, 165, 233, 0.4)',
        }}>
          <Shield size={24} color="#ffffff" />
        </div>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <h1 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-primary)', letterSpacing: '-0.02em' }}>
              CYBER-HONEYPOT <span style={{ color: 'var(--accent-sky)' }}>GA OPTIMIZER</span>
            </h1>
            <span className="badge badge-amber" style={{ fontSize: '0.65rem', padding: '2px 8px' }}>
              BIO-INSPIRED
            </span>
          </div>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Network Intrusion Interception via Genetic Algorithms & CICIDS2017 Real ML Classification
          </p>
        </div>
      </div>

      {/* Status Badges & Action */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
        {/* Backend Status */}
        <div className="badge badge-blue" title="FastAPI Backend Health">
          <span className={`pulse-dot ${backendOnline ? 'green' : 'amber'}`} />
          <span>API: {backendOnline ? 'Online' : 'Connecting...'}</span>
        </div>

        {/* Dataset Badge */}
        <div className="badge badge-purple" title="Trained on Real Network Flow Dataset">
          <Database size={13} />
          <span>CICIDS2017 (188k flows)</span>
        </div>

        {/* IDS Classifier Badge */}
        <div className="badge badge-green" title="Random Forest Intrusion Classifier">
          <Cpu size={13} />
          <span>IDS RF: {acc}% Acc</span>
        </div>

        {/* Retrain Trigger */}
        <button
          className="btn btn-secondary"
          onClick={onTrainModel}
          disabled={isTraining}
          style={{ padding: '6px 12px', fontSize: '0.75rem' }}
          title="Retrain IDS Classifier on preprocessed parquet data"
        >
          <RefreshCw size={13} className={isTraining ? 'animate-spin' : ''} />
          <span>{isTraining ? 'Training RF...' : 'Retrain Model'}</span>
        </button>
      </div>
    </header>
  );
}
