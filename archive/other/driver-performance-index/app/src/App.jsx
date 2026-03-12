import React, { useState, useEffect, useMemo, useRef, useCallback } from 'react';
import ParameterPanel from './components/ParameterPanel';
import EquationsPanel from './components/EquationsPanel';
import TimeSeriesChart from './components/TimeSeriesChart';
import PhasePortrait from './components/PhasePortrait';
import DistributionChart from './components/DistributionChart';
import LyapunovLandscape from './components/LyapunovLandscape';
import BifurcationDiagram from './components/BifurcationDiagram';
import IntermittencyChart from './components/IntermittencyChart';
import StatsTable from './components/StatsTable';
import { runSimulation } from './simulation/engine';
import { computeMetrics } from './simulation/metrics';

const defaultParams = {
  kappa: 5.0,
  F_max: 10000,
  epsilon_target: 0.03,
  K: 10.0,
  tau_delay: 150,
  sigma_motor: 0.03,
  dt: 0.001,
  T_total: 90,
  seed: 42,
};

function App() {
  const [params, setParams] = useState(defaultParams);
  const [simResult, setSimResult] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [computing, setComputing] = useState(false);
  const timerRef = useRef(null);

  const runSim = useCallback((p) => {
    setComputing(true);
    // Use setTimeout to allow UI to update before heavy computation
    setTimeout(() => {
      try {
        const result = runSimulation(p);
        const m = computeMetrics(result);
        setSimResult(result);
        setMetrics(m);
      } catch (err) {
        console.error('Simulation error:', err);
      }
      setComputing(false);
    }, 10);
  }, []);

  // Debounced simulation run
  useEffect(() => {
    if (timerRef.current) clearTimeout(timerRef.current);
    timerRef.current = setTimeout(() => runSim(params), 300);
    return () => { if (timerRef.current) clearTimeout(timerRef.current); };
  }, [params, runSim]);

  return (
    <div className="app">
      <header className="app-header">
        <h1>Driver-Vehicle Bifurcation Dynamics</h1>
        <span className="header-sub">Interactive SDE Simulation</span>
        {computing && <span className="computing-badge">Computing...</span>}
      </header>

      <EquationsPanel />

      <div className="app-body">
        <aside className="sidebar">
          <ParameterPanel params={params} setParams={setParams} />
        </aside>

        <main className="charts-grid">
          <TimeSeriesChart simResult={simResult} />
          <PhasePortrait simResult={simResult} />
          <DistributionChart simResult={simResult} metrics={metrics} />
          <LyapunovLandscape simResult={simResult} metrics={metrics} />
          <BifurcationDiagram simResult={simResult} metrics={metrics} />
          <IntermittencyChart metrics={metrics} />
        </main>
      </div>

      <footer className="app-footer">
        <StatsTable metrics={metrics} />
      </footer>
    </div>
  );
}

export default App;
