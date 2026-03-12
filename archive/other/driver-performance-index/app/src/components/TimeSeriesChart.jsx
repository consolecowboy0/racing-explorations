import React, { useMemo } from 'react';
import {
  ResponsiveContainer, ComposedChart, Line, Area, XAxis, YAxis,
  CartesianGrid, Tooltip, ReferenceLine,
} from 'recharts';

export default function TimeSeriesChart({ simResult }) {
  const data = useMemo(() => {
    if (!simResult) return [];
    // Downsample further for rendering if needed
    const { time, epsilon } = simResult;
    const step = Math.max(1, Math.floor(time.length / 2000));
    const out = [];
    for (let i = 0; i < time.length; i += step) {
      out.push({
        t: parseFloat(time[i].toFixed(3)),
        eps: epsilon[i],
        epsNeg: epsilon[i] < 0 ? epsilon[i] : null,
      });
    }
    return out;
  }, [simResult]);

  if (!simResult) return <div className="chart-placeholder">No data</div>;

  const epsilonTarget = simResult.params.epsilon_target;

  return (
    <div className="chart-panel">
      <h3 className="chart-title">A: ε(t) Time Series</h3>
      <ResponsiveContainer width="100%" height={250}>
        <ComposedChart data={data} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
          <XAxis dataKey="t" stroke="#888" tick={{ fontSize: 11 }} label={{ value: 't (s)', position: 'insideBottom', offset: -2, fill: '#888', fontSize: 11 }} />
          <YAxis stroke="#888" tick={{ fontSize: 11 }} label={{ value: 'ε', angle: -90, position: 'insideLeft', fill: '#888', fontSize: 11 }} />
          <Tooltip
            contentStyle={{ backgroundColor: '#222', border: '1px solid #555', fontSize: 11 }}
            labelStyle={{ color: '#aaa' }}
          />
          <ReferenceLine y={0} stroke="#ff4444" strokeDasharray="6 3" strokeWidth={1.5} label={{ value: 'bifurcation', fill: '#ff6666', fontSize: 10 }} />
          <ReferenceLine y={epsilonTarget} stroke="#44aaff" strokeDasharray="4 4" strokeWidth={1} label={{ value: 'ε*', fill: '#44aaff', fontSize: 10 }} />
          <Area
            dataKey="epsNeg"
            fill="rgba(255,50,50,0.15)"
            stroke="none"
            baseLine={0}
            isAnimationActive={false}
          />
          <Line
            dataKey="eps"
            stroke="#44cc66"
            strokeWidth={1}
            dot={false}
            isAnimationActive={false}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
