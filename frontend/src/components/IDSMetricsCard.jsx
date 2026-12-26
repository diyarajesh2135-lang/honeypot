import React from 'react';
import { Cpu, CheckCircle2, ShieldCheck, Database, Layers, Activity } from 'lucide-react';

export default function IDSMetricsCard({ modelStatus }) {
  const metrics = modelStatus?.metrics || {
    accuracy: 0.9976,
    precision: 0.9953,
    recall: 0.9949,
    f1_score: 0.9951,
    roc_auc: 0.9998,
    total_training_samples: 150555,
    total_test_samples: 37639,
    features_count: 70,
    confusion_matrix: [
      [28310, 44],
      [47, 9238],
    ],
  };

  const cm = metrics.confusion_matrix || [[28310, 44], [47, 9238]];
  const tn = cm[0][0];
  const fp = cm[0][1];
  const fn = cm[1][0];
  const tp = cm[1][1];

  return (
    <div className="glass-panel" style={{ padding: '24px' }}>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px', flexWrap: 'wrap', gap: '10px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{
            width: '36px',
            height: '36px',
            borderRadius: '8px',
            background: 'rgba(16, 185, 129, 0.15)',
            border: '1px solid rgba(16, 185, 129, 0.3)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}>
            <Cpu size={20} color="#10b981" />
          </div>
          <div>
            <h3 style={{ fontSize: '1.05rem', color: 'var(--text-primary)' }}>
              IDS Machine Learning Classifier Metrics
            </h3>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              Evaluated on 37,639 held-out CICIDS2017 test network flows
            </p>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '8px' }}>
          <span className="badge badge-green">RandomForest (100 Trees)</span>
          <span className="badge badge-blue">70 Flow Features</span>
        </div>
      </div>

      {/* Primary Metrics Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: '12px', marginBottom: '20px' }}>
        <div style={{ background: 'var(--bg-surface-elevated)', padding: '14px', borderRadius: '10px', border: '1px solid var(--border-subtle)' }}>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>Accuracy</span>
          <div className="mono" style={{ fontSize: '1.4rem', fontWeight: 700, color: '#38bdf8', marginTop: '4px' }}>
            {(metrics.accuracy * 100).toFixed(2)}%
          </div>
        </div>

        <div style={{ background: 'var(--bg-surface-elevated)', padding: '14px', borderRadius: '10px', border: '1px solid var(--border-subtle)' }}>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>Precision</span>
          <div className="mono" style={{ fontSize: '1.4rem', fontWeight: 700, color: '#34d399', marginTop: '4px' }}>
            {(metrics.precision * 100).toFixed(2)}%
          </div>
        </div>

        <div style={{ background: 'var(--bg-surface-elevated)', padding: '14px', borderRadius: '10px', border: '1px solid var(--border-subtle)' }}>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>Recall</span>
          <div className="mono" style={{ fontSize: '1.4rem', fontWeight: 700, color: '#a78bfa', marginTop: '4px' }}>
            {(metrics.recall * 100).toFixed(2)}%
          </div>
        </div>

        <div style={{ background: 'var(--bg-surface-elevated)', padding: '14px', borderRadius: '10px', border: '1px solid var(--border-subtle)' }}>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>F1-Score</span>
          <div className="mono" style={{ fontSize: '1.4rem', fontWeight: 700, color: '#fbbf24', marginTop: '4px' }}>
            {(metrics.f1_score * 100).toFixed(2)}%
          </div>
        </div>

        <div style={{ background: 'var(--bg-surface-elevated)', padding: '14px', borderRadius: '10px', border: '1px solid var(--border-subtle)' }}>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>ROC-AUC</span>
          <div className="mono" style={{ fontSize: '1.4rem', fontWeight: 700, color: '#f43f5e', marginTop: '4px' }}>
            {metrics.roc_auc.toFixed(4)}
          </div>
        </div>
      </div>

      {/* Confusion Matrix and Dataset Split Summary */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '16px' }}>
        {/* Confusion Matrix */}
        <div style={{
          background: 'var(--bg-surface-elevated)',
          padding: '16px',
          borderRadius: '10px',
          border: '1px solid var(--border-subtle)',
        }}>
          <h4 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '12px' }}>
            Confusion Matrix (Held-out Test Split)
          </h4>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', textAlign: 'center' }}>
            <div style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.2)', padding: '10px', borderRadius: '8px' }}>
              <div style={{ fontSize: '0.68rem', color: '#34d399' }}>True Negative (TN)</div>
              <div className="mono" style={{ fontSize: '1.1rem', fontWeight: 700, color: '#ffffff' }}>{tn.toLocaleString()}</div>
              <div style={{ fontSize: '0.62rem', color: 'var(--text-muted)' }}>Benign Identified</div>
            </div>
            <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.2)', padding: '10px', borderRadius: '8px' }}>
              <div style={{ fontSize: '0.68rem', color: '#f87171' }}>False Positive (FP)</div>
              <div className="mono" style={{ fontSize: '1.1rem', fontWeight: 700, color: '#ffffff' }}>{fp.toLocaleString()}</div>
              <div style={{ fontSize: '0.62rem', color: 'var(--text-muted)' }}>False Alarms</div>
            </div>
            <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.2)', padding: '10px', borderRadius: '8px' }}>
              <div style={{ fontSize: '0.68rem', color: '#f87171' }}>False Negative (FN)</div>
              <div className="mono" style={{ fontSize: '1.1rem', fontWeight: 700, color: '#ffffff' }}>{fn.toLocaleString()}</div>
              <div style={{ fontSize: '0.62rem', color: 'var(--text-muted)' }}>Missed Attacks</div>
            </div>
            <div style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.2)', padding: '10px', borderRadius: '8px' }}>
              <div style={{ fontSize: '0.68rem', color: '#34d399' }}>True Positive (TP)</div>
              <div className="mono" style={{ fontSize: '1.1rem', fontWeight: 700, color: '#ffffff' }}>{tp.toLocaleString()}</div>
              <div style={{ fontSize: '0.62rem', color: 'var(--text-muted)' }}>Attacks Caught</div>
            </div>
          </div>
        </div>

        {/* Dataset Pipeline Info */}
        <div style={{
          background: 'var(--bg-surface-elevated)',
          padding: '16px',
          borderRadius: '10px',
          border: '1px solid var(--border-subtle)',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
        }}>
          <div>
            <h4 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>
              Real Data Integration Pipeline
            </h4>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', lineHeight: '1.5' }}>
              Instead of assuming fixed or synthetic honeypot detection rates, each network node's detection capability <span className="mono" style={{ color: 'var(--accent-sky)' }}>d_v</span> is empirically derived by evaluating held-out test attack vectors from Canadian Institute for Cybersecurity (CICIDS2017) against our trained Random Forest classifier.
            </p>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', marginTop: '12px', fontSize: '0.72rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Total Pipeline Flows:</span>
              <span className="mono" style={{ color: 'var(--text-primary)' }}>188,194 samples</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Training Split (80%):</span>
              <span className="mono" style={{ color: 'var(--text-primary)' }}>150,555 flows</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Held-Out Test Split (20%):</span>
              <span className="mono" style={{ color: 'var(--text-primary)' }}>37,639 flows</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Represented Attack Classes:</span>
              <span className="mono" style={{ color: 'var(--accent-honeypot)' }}>14 distinct threats</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
