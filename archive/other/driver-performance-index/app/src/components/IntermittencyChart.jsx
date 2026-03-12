import React, { useMemo } from 'react';
import {
  ResponsiveContainer, ComposedChart, Bar, Line, XAxis, YAxis,
  CartesianGrid, Tooltip,
} from 'recharts';
import { buildLogLogHistogram } from '../simulation/metrics';

export default function IntermittencyChart({ metrics }) {
  const data = useMemo(() => {
    if (!metrics || !metrics.laminarDurations || metrics.laminarDurations.length < 3) return [];
    return buildLogLogHistogram(metrics.laminarDurations, 15);
  }, [metrics]);

  // Reference line with slope -3/2 in log-log space
  const refLine = useMemo(() => {
    if (data.length < 2) return [];
    const validData = data.filter(d => d.logCount !== null);
    if (validData.length < 2) return [];
    // Anchor at the first non-null point
    const anchor = validData[0];
    return data.map(d => ({
      logDuration: d.logDuration,
      refLogCount: anchor.logCount - 1.5 * (d.logDuration - anchor.logDuration),
    }));
  }, [data]);

  if (!metrics || data.length === 0) {
    return (
      <div className="chart-panel">
        <h3 className="chart-title">F: Intermittency Analysis</h3>
        <div className="chart-placeholder">Insufficient data for intermittency analysis</div>
      </div>
    );
  }

  // Merge reference line into data
  const mergedData = data.map((d, i) => ({
    ...d,
    refLogCount: refLine[i]?.refLogCount ?? null,
  }));

  return (
    <div className="chart-panel">
      <h3 className="chart-title">F: Intermittency Analysis</h3>
      <ResponsiveContainer width="100%" height={250}>
        <ComposedChart data={mergedData} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
          <XAxis
            dataKey="logDuration" stroke="#888" tick={{ fontSize: 11 }}
            label={{ value: 'log₁₀(τ_lam)', position: 'insideBottom', offset: -2, fill: '#888', fontSize: 11 }}
          />
          <YAxis
            stroke="#888" tick={{ fontSize: 11 }}
            label={{ value: 'log₁₀(count)', angle: -90, position: 'insideLeft', fill: '#888', fontSize: 11 }}
          />
          <Tooltip
            contentStyle={{ backgroundColor: '#222', border: '1px solid #555', fontSize: 11 }}
            formatter={(value, name) => [typeof value === 'number' ? value.toFixed(3) : value, name]}
          />
          <Bar dataKey="logCount" fill="#4488aa" opacity={0.7} isAnimationActive={false} name="log₁₀(count)" />
          <Line
            dataKey="refLogCount" stroke="#ff8844" strokeWidth={2}
            strokeDasharray="6 3" dot={false} isAnimationActive={false}
            name="slope -3/2 ref"
          />
        </ComposedChart>
      </ResponsiveContainer>
      <div className="chart-legend-text">
        Fitted exponent: {isNaN(metrics.fittedExponent) ? 'N/A' : metrics.fittedExponent.toFixed(3)}
        {' | '}Theoretical: -1.500
      </div>
    </div>
  );
}
