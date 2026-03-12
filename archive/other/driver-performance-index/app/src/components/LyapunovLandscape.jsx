import React, { useMemo } from 'react';
import {
  ResponsiveContainer, ComposedChart, Line, Area, XAxis, YAxis,
  CartesianGrid, Tooltip, ReferenceLine,
} from 'recharts';
import { buildHistogram } from '../simulation/metrics';

export default function LyapunovLandscape({ simResult, metrics }) {
  const data = useMemo(() => {
    if (!simResult) return [];
    const { kappa } = simResult.params;
    const points = [];
    // Build λ(ε) = -2√(κε) for ε > 0
    for (let eps = 0.001; eps <= 0.5; eps += 0.002) {
      points.push({
        eps: parseFloat(eps.toFixed(4)),
        lambda: -2 * Math.sqrt(kappa * eps),
        lambdaPositive: null, // λ is always negative for ε > 0
      });
    }
    return points;
  }, [simResult]);

  const densityData = useMemo(() => {
    if (!simResult) return [];
    const positiveEps = simResult.epsilon.filter(e => e > 0 && e < 0.5);
    if (positiveEps.length < 10) return [];
    const hist = buildHistogram(positiveEps, 40);
    // Scale density to fit on the λ axis
    const maxDensity = Math.max(...hist.map(h => h.density));
    const { kappa } = simResult.params;
    const lambdaRange = 2 * Math.sqrt(kappa * 0.5);
    return hist.map(h => ({
      eps: h.x,
      densityScaled: -(h.density / maxDensity) * lambdaRange * 0.3,
    }));
  }, [simResult]);

  if (!simResult || !metrics) return <div className="chart-placeholder">No data</div>;

  return (
    <div className="chart-panel">
      <h3 className="chart-title">D: Lyapunov Landscape λ(ε)</h3>
      <ResponsiveContainer width="100%" height={250}>
        <ComposedChart data={data} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
          <XAxis
            dataKey="eps" stroke="#888" tick={{ fontSize: 11 }}
            label={{ value: 'ε', position: 'insideBottom', offset: -2, fill: '#888', fontSize: 11 }}
          />
          <YAxis
            stroke="#888" tick={{ fontSize: 11 }}
            label={{ value: 'λ(ε)', angle: -90, position: 'insideLeft', fill: '#888', fontSize: 11 }}
          />
          <Tooltip
            contentStyle={{ backgroundColor: '#222', border: '1px solid #555', fontSize: 11 }}
            formatter={(value, name) => [typeof value === 'number' ? value.toFixed(4) : value, name]}
          />
          <ReferenceLine y={0} stroke="#ff4444" strokeDasharray="6 3" label={{ value: 'λ=0 (unstable)', fill: '#ff6666', fontSize: 10 }} />
          <ReferenceLine x={metrics.mean_eps > 0 ? metrics.mean_eps : 0.01} stroke="#ffcc00" strokeDasharray="4 4" label={{ value: '⟨ε⟩', fill: '#ffcc00', fontSize: 10, position: 'top' }} />
          <Line dataKey="lambda" stroke="#44cc88" strokeWidth={2} dot={false} isAnimationActive={false} name="λ(ε)" />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
