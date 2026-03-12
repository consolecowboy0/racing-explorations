import React from 'react';

function fmt(val, digits = 4) {
  if (val === undefined || val === null || isNaN(val)) return 'N/A';
  return val.toFixed(digits);
}

export default function StatsTable({ metrics }) {
  if (!metrics) return null;

  const rows = [
    ['⟨ε⟩', 'Mean bifurcation distance', fmt(metrics.mean_eps)],
    ['σ_ε', 'Standard deviation', fmt(metrics.std_eps)],
    ['P', 'Proximity = 1 - ⟨ε⟩', fmt(metrics.P)],
    ['C', 'Consistency = 1/(1 + σ_ε)', fmt(metrics.C)],
    ['Λ', 'Lyapunov margin', fmt(metrics.lyapunovMargin)],
    ['f(ε<0)', 'Supercritical excursion rate', fmt(metrics.supercriticalFraction)],
    ['⟨τ_lam⟩', 'Mean laminar duration (s)', fmt(metrics.meanLaminar, 3)],
    ['⟨τ_burst⟩', 'Mean burst duration (s)', fmt(metrics.meanBurst, 3)],
    ['r_int', 'Intermittency ratio', fmt(metrics.intermittencyRatio)],
    ['R', 'Recovery factor', fmt(metrics.R)],
    ['A', 'Adaptability factor', fmt(metrics.A)],
    ['DPI', 'P × C × R × A', fmt(metrics.DPI)],
    ['ΔT', `Lap time penalty (${metrics.N_corners} corners, s)`, fmt(metrics.lapTimePenalty, 3)],
    ['α', 'Fitted intermittency exponent', fmt(metrics.fittedExponent, 3)],
  ];

  return (
    <div className="stats-table-container">
      <h3>Summary Statistics</h3>
      <table className="stats-table">
        <thead>
          <tr>
            <th>Symbol</th>
            <th>Description</th>
            <th>Value</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(([sym, desc, val], i) => (
            <tr key={i}>
              <td className="stat-symbol">{sym}</td>
              <td className="stat-desc">{desc}</td>
              <td className="stat-value">{val}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
