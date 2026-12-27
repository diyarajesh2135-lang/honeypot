import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  BarChart,
  Bar,
  Cell,
} from 'recharts';
import { TrendingUp, BarChart2, Award, ArrowUpRight } from 'lucide-react';

export default function AnalyticsDashboard({ optimizationResult }) {
  if (!optimizationResult) {
    return (
      <div className="glass-panel" style={{ padding: '36px', textAlign: 'center' }}>
        <BarChart2 size={36} color="var(--text-dim)" style={{ margin: '0 auto 12px' }} />
        <h4 style={{ fontSize: '0.95rem', color: 'var(--text-muted)' }}>No GA Optimization Executed Yet</h4>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-dim)', maxWidth: '420px', margin: '6px auto 0' }}>
          Configure your network parameters and click "Run GA Optimization" to simulate attacker paths, evolve chromosomes, and inspect fitness convergence.
        </p>
      </div>
    );
  }

  const { best_fitness, fitness_history, baseline_comparison, budget } = optimizationResult;

  // Format convergence history data for LineChart
  const convergenceData = (fitness_history || []).map((item) => ({
    gen: item.generation,
    'Best Fitness': parseFloat((item.best_fitness * 100).toFixed(2)),
    'Avg Fitness': parseFloat((item.avg_fitness * 100).toFixed(2)),
  }));

  // Format baseline comparison for BarChart
  const gaScore = best_fitness * 100;
  const randomMean = baseline_comparison?.random?.mean_fitness
    ? baseline_comparison.random.mean_fitness * 100
    : 0;
  const degreeScore = baseline_comparison?.degree?.fitness
    ? baseline_comparison.degree.fitness * 100
    : 0;

  const comparisonData = [
    { name: 'GA (Bio-Inspired)', score: parseFloat(gaScore.toFixed(2)), color: '#f59e0b' },
    { name: 'Random (100 Trials)', score: parseFloat(randomMean.toFixed(2)), color: '#64748b' },
    { name: 'Degree Centrality', score: parseFloat(degreeScore.toFixed(2)), color: '#38bdf8' },
  ];
  // Newer baselines are only present on runs made after they were added
  const optionalBaselines = [
    ['betweenness', 'Betweenness', '#a78bfa'],
    ['greedy', 'Greedy', '#34d399'],
    ['exact', 'Exact Optimum', '#f472b6'],
  ];
  optionalBaselines.forEach(([key, name, color]) => {
    const fit = baseline_comparison?.[key]?.fitness;
    if (typeof fit === 'number') {
      comparisonData.push({ name, score: parseFloat((fit * 100).toFixed(2)), color });
    }
  });

  // Calculate gains
  const randomGain = randomMean > 0 ? (((gaScore - randomMean) / randomMean) * 100).toFixed(1) : '0';
  const degreeGain = degreeScore > 0 ? (((gaScore - degreeScore) / degreeScore) * 100).toFixed(1) : '0';

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* KPI Cards Row */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '14px' }}>
        {/* GA Detection Score */}
        <div className="glass-panel" style={{ padding: '16px 20px', position: 'relative', overflow: 'hidden' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>GA Interception Rate</span>
            <Award size={18} color="var(--accent-honeypot)" />
          </div>
          <div className="mono" style={{ fontSize: '1.75rem', fontWeight: 800, color: '#fbbf24', marginTop: '6px' }}>
            {gaScore.toFixed(2)}%
          </div>
          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
            Path-Weighted Intrusion Detection
          </span>
          <div style={{
            position: 'absolute',
            bottom: 0,
            left: 0,
            right: 0,
            height: '3px',
            background: 'linear-gradient(90deg, #f59e0b, #fbbf24)',
          }} />
        </div>

        {/* Gain over Random */}
        <div className="glass-panel" style={{ padding: '16px 20px', position: 'relative', overflow: 'hidden' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Gain vs Random Baseline</span>
            <ArrowUpRight size={18} color="#10b981" />
          </div>
          <div className="mono" style={{ fontSize: '1.75rem', fontWeight: 800, color: '#34d399', marginTop: '6px' }}>
            +{randomGain}%
          </div>
          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
            Over 100 Monte Carlo placements
          </span>
          <div style={{
            position: 'absolute',
            bottom: 0,
            left: 0,
            right: 0,
            height: '3px',
            background: 'linear-gradient(90deg, #10b981, #34d399)',
          }} />
        </div>

        {/* Gain over Degree */}
        <div className="glass-panel" style={{ padding: '16px 20px', position: 'relative', overflow: 'hidden' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Gain vs Degree Heuristic</span>
            <TrendingUp size={18} color="var(--accent-sky)" />
          </div>
          <div className="mono" style={{ fontSize: '1.75rem', fontWeight: 800, color: '#38bdf8', marginTop: '6px' }}>
            {parseFloat(degreeGain) >= 0 ? `+${degreeGain}%` : `${degreeGain}%`}
          </div>
          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
            Versus top-degree centrality
          </span>
          <div style={{
            position: 'absolute',
            bottom: 0,
            left: 0,
            right: 0,
            height: '3px',
            background: 'linear-gradient(90deg, #0ea5e9, #38bdf8)',
          }} />
        </div>

        {/* Allocated Honeypots */}
        <div className="glass-panel" style={{ padding: '16px 20px', position: 'relative', overflow: 'hidden' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Deployed Honeypots</span>
            <span className="badge badge-amber" style={{ padding: '2px 6px', fontSize: '0.65rem' }}>k={budget}</span>
          </div>
          <div className="mono" style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--text-primary)', marginTop: '6px' }}>
            {budget} <span style={{ fontSize: '0.9rem', color: 'var(--text-muted)', fontWeight: 400 }}>nodes</span>
          </div>
          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
            Strict budget repair enforced
          </span>
          <div style={{
            position: 'absolute',
            bottom: 0,
            left: 0,
            right: 0,
            height: '3px',
            background: 'linear-gradient(90deg, #6366f1, #a855f7)',
          }} />
        </div>
      </div>

      {/* Charts Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(420px, 1fr))', gap: '20px' }}>
        {/* GA Convergence Curve */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <div>
              <h4 style={{ fontSize: '0.95rem', color: 'var(--text-primary)' }}>Genetic Algorithm Convergence</h4>
              <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Fitness progression across generations</p>
            </div>
            <span className="badge badge-amber">Evolution</span>
          </div>
          <div style={{ width: '100%', height: '260px' }}>
            <ResponsiveContainer>
              <LineChart data={convergenceData} margin={{ top: 10, right: 15, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="gen" stroke="#64748b" fontSize={11} tickLine={false} />
                <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} unit="%" tickLine={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#334155',
                    borderRadius: '8px',
                    fontSize: '12px',
                    color: '#f8fafc',
                  }}
                />
                <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '6px' }} />
                <Line
                  type="monotone"
                  dataKey="Best Fitness"
                  stroke="#f59e0b"
                  strokeWidth={2.5}
                  dot={{ r: 2, fill: '#f59e0b' }}
                  activeDot={{ r: 5 }}
                />
                <Line
                  type="monotone"
                  dataKey="Avg Fitness"
                  stroke="#38bdf8"
                  strokeWidth={1.5}
                  strokeDasharray="4 4"
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Strategy Comparison Bar Chart */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <div>
              <h4 style={{ fontSize: '0.95rem', color: 'var(--text-primary)' }}>Benchmark Strategy Comparison</h4>
              <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Bio-Inspired GA vs Heuristic Baselines</p>
            </div>
            <span className="badge badge-blue">Evaluation</span>
          </div>
          <div style={{ width: '100%', height: '260px' }}>
            <ResponsiveContainer>
              <BarChart data={comparisonData} margin={{ top: 10, right: 15, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} tickLine={false} />
                <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} unit="%" tickLine={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#334155',
                    borderRadius: '8px',
                    fontSize: '12px',
                    color: '#f8fafc',
                  }}
                  formatter={(val) => [`${val}%`, 'Detection Probability']}
                />
                <Bar dataKey="score" radius={[6, 6, 0, 0]}>
                  {comparisonData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
