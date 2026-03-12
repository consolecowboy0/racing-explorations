import React, { useMemo } from 'react';
import {
  ResponsiveContainer, ComposedChart, Line, Area, XAxis, YAxis,
  CartesianGrid, Tooltip, ReferenceLine, ReferenceArea,
} from 'recharts';

export default function BifurcationDiagram({ simResult, metrics }) {
  const data = useMemo(() => {
    if (!simResult) return [];
    const { kappa, F_max } = simResult.params;
    const points = [];
    // F(ρ) = F_max * [1 - κ(1-ρ)²] near the peak
    // ρ ranges from 0 to ~1.5 (slip ratio)
    for (let rho = 0.0; rho <= 1.5; rho += 0.005) {
      const F = F_max * (1 - kappa * (1 - rho) * (1 - rho));
      points.push({
        rho: parseFloat(rho.toFixed(4)),
        F: F,
        Fstable: rho <= 1.0 ? F : null,
        Funstable: rho > 1.0 ? F : null,
      });
    }
    return points;
  }, [simResult]);

  if (!simResult || !metrics) return <div className="chart-placeholder">No data</div>;

  // Driver operating region in ρ space: ρ = 1 - ε, so mean ρ = 1 - mean_eps
  const meanRho = 1 - metrics.mean_eps;
  const rhoLow = Math.max(0, 1 - metrics.mean_eps - metrics.std_eps);
  const rhoHigh = Math.min(1.5, 1 - metrics.mean_eps + metrics.std_eps);

  return (
    <div className="chart-panel">
      <h3 className="chart-title">E: Bifurcation Diagram F(ρ)</h3>
      <ResponsiveContainer width="100%" height={250}>
        <ComposedChart data={data} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
          <XAxis
            dataKey="rho" stroke="#888" tick={{ fontSize: 11 }}
            label={{ value: 'ρ (slip ratio)', position: 'insideBottom', offset: -2, fill: '#888', fontSize: 11 }}
          />
          <YAxis
            stroke="#888" tick={{ fontSize: 11 }}
            label={{ value: 'F (N)', angle: -90, position: 'insideLeft', fill: '#888', fontSize: 11 }}
          />
          <Tooltip
            contentStyle={{ backgroundColor: '#222', border: '1px solid #555', fontSize: 11 }}
            formatter={(value, name) => [typeof value === 'number' ? value.toFixed(1) : value, name]}
          />
          <ReferenceArea
            x1={rhoLow} x2={rhoHigh}
            fill="rgba(255,200,0,0.15)"
            label={{ value: 'driver region', fill: '#ffcc00', fontSize: 10 }}
          />
          <ReferenceLine x={1.0} stroke="#ff4444" strokeDasharray="6 3" label={{ value: 'peak (ρ=1)', fill: '#ff6666', fontSize: 10, position: 'top' }} />
          <ReferenceLine x={meanRho} stroke="#ffcc00" strokeDasharray="4 4" />
          <Line dataKey="Fstable" stroke="#44cc66" strokeWidth={2} dot={false} isAnimationActive={false} name="stable" />
          <Line dataKey="Funstable" stroke="#ff6644" strokeWidth={2} strokeDasharray="6 3" dot={false} isAnimationActive={false} name="unstable" />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
