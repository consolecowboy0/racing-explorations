import React, { useMemo } from 'react';
import {
  ResponsiveContainer, ScatterChart, Scatter, XAxis, YAxis,
  CartesianGrid, Tooltip, ReferenceLine, ZAxis,
} from 'recharts';

export default function PhasePortrait({ simResult }) {
  const data = useMemo(() => {
    if (!simResult) return [];
    const { time, epsilon, depsdt } = simResult;
    const step = Math.max(1, Math.floor(time.length / 1500));
    const out = [];
    for (let i = 0; i < time.length; i += step) {
      out.push({
        eps: parseFloat(epsilon[i].toFixed(5)),
        depsdt: parseFloat(depsdt[i].toFixed(5)),
        t: parseFloat(time[i].toFixed(2)),
        // Color by time: map to 0-1
        tNorm: time[i] / time[time.length - 1],
      });
    }
    return out;
  }, [simResult]);

  if (!simResult) return <div className="chart-placeholder">No data</div>;

  // Color scale: blue(0) -> cyan(0.33) -> yellow(0.67) -> orange(1)
  const colorScale = (tNorm) => {
    const r = Math.round(tNorm * 255);
    const g = Math.round((1 - Math.abs(tNorm - 0.5) * 2) * 200 + 55);
    const b = Math.round((1 - tNorm) * 255);
    return `rgb(${r},${g},${b})`;
  };

  return (
    <div className="chart-panel">
      <h3 className="chart-title">B: Phase Portrait (ε, dε/dt)</h3>
      <ResponsiveContainer width="100%" height={250}>
        <ScatterChart margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
          <XAxis
            dataKey="eps" type="number" name="ε" stroke="#888"
            tick={{ fontSize: 11 }}
            label={{ value: 'ε', position: 'insideBottom', offset: -2, fill: '#888', fontSize: 11 }}
          />
          <YAxis
            dataKey="depsdt" type="number" name="dε/dt" stroke="#888"
            tick={{ fontSize: 11 }}
            label={{ value: 'dε/dt', angle: -90, position: 'insideLeft', fill: '#888', fontSize: 11 }}
          />
          <ZAxis dataKey="t" range={[8, 8]} name="t" />
          <Tooltip
            contentStyle={{ backgroundColor: '#222', border: '1px solid #555', fontSize: 11 }}
            formatter={(value, name) => [value.toFixed(4), name]}
          />
          <ReferenceLine y={0} stroke="#ff4444" strokeDasharray="4 4" />
          <Scatter
            data={data}
            fill="#44aaff"
            opacity={0.5}
            isAnimationActive={false}
          />
        </ScatterChart>
      </ResponsiveContainer>
      <div className="chart-legend-text">Color: blue (early) → yellow (late)</div>
    </div>
  );
}
