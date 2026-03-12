import React, { useMemo } from 'react';
import {
  ResponsiveContainer, ComposedChart, Bar, Line, XAxis, YAxis,
  CartesianGrid, Tooltip, ReferenceLine,
} from 'recharts';
import { buildHistogram } from '../simulation/metrics';

export default function DistributionChart({ simResult, metrics }) {
  const data = useMemo(() => {
    if (!simResult) return [];
    return buildHistogram(simResult.epsilon, 60);
  }, [simResult]);

  if (!simResult || !metrics) return <div className="chart-placeholder">No data</div>;

  return (
    <div className="chart-panel">
      <h3 className="chart-title">C: ε Distribution</h3>
      <ResponsiveContainer width="100%" height={250}>
        <ComposedChart data={data} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
          <XAxis
            dataKey="x" stroke="#888" tick={{ fontSize: 11 }}
            label={{ value: 'ε', position: 'insideBottom', offset: -2, fill: '#888', fontSize: 11 }}
          />
          <YAxis
            stroke="#888" tick={{ fontSize: 11 }}
            label={{ value: 'density', angle: -90, position: 'insideLeft', fill: '#888', fontSize: 11 }}
          />
          <Tooltip
            contentStyle={{ backgroundColor: '#222', border: '1px solid #555', fontSize: 11 }}
            formatter={(value, name) => [typeof value === 'number' ? value.toFixed(4) : value, name]}
          />
          <Bar dataKey="density" fill="#4488aa" opacity={0.7} isAnimationActive={false} />
          <ReferenceLine x={metrics.mean_eps} stroke="#ffcc00" strokeWidth={2} label={{ value: 'mean', fill: '#ffcc00', fontSize: 10, position: 'top' }} />
          <ReferenceLine x={metrics.median_eps} stroke="#ff8800" strokeDasharray="4 4" label={{ value: 'median', fill: '#ff8800', fontSize: 10, position: 'top' }} />
          <ReferenceLine x={simResult.params.epsilon_target} stroke="#44aaff" strokeDasharray="4 4" label={{ value: 'ε*', fill: '#44aaff', fontSize: 10, position: 'top' }} />
          <ReferenceLine x={0} stroke="#ff4444" strokeDasharray="6 3" />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
