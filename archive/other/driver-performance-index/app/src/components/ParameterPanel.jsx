import React from 'react';
import { presets } from '../simulation/presets';

function ParamSlider({ label, value, min, max, step, onChange, unit }) {
  return (
    <div className="param-row">
      <label className="param-label">
        {label}
        {unit && <span className="param-unit"> ({unit})</span>}
      </label>
      <div className="param-controls">
        <input
          type="range"
          min={min}
          max={max}
          step={step}
          value={value}
          onChange={e => onChange(parseFloat(e.target.value))}
          className="param-slider"
        />
        <input
          type="number"
          min={min}
          max={max}
          step={step}
          value={value}
          onChange={e => onChange(parseFloat(e.target.value) || min)}
          className="param-input"
        />
      </div>
    </div>
  );
}

export default function ParameterPanel({ params, setParams }) {
  const update = (key, val) => setParams(p => ({ ...p, [key]: val }));

  const applyPreset = (presetKey) => {
    const preset = presets[presetKey];
    setParams(p => ({
      ...p,
      epsilon_target: preset.epsilon_target,
      K: preset.K,
      tau_delay: preset.tau_delay,
      sigma_motor: preset.sigma_motor,
    }));
  };

  return (
    <div className="parameter-panel">
      <h2>Parameters</h2>

      <div className="preset-buttons">
        <button onClick={() => applyPreset('novice')} className="preset-btn novice">Novice</button>
        <button onClick={() => applyPreset('intermediate')} className="preset-btn intermediate">Intermediate</button>
        <button onClick={() => applyPreset('expert')} className="preset-btn expert">Expert</button>
      </div>

      <h3>Tire Model</h3>
      <ParamSlider label="κ (curvature)" value={params.kappa} min={0.5} max={20} step={0.1} onChange={v => update('kappa', v)} />
      <ParamSlider label="F_max (peak force)" value={params.F_max} min={5000} max={15000} step={100} onChange={v => update('F_max', v)} unit="N" />

      <h3>Driver</h3>
      <ParamSlider label="ε_target" value={params.epsilon_target} min={0.001} max={0.5} step={0.001} onChange={v => update('epsilon_target', v)} />
      <ParamSlider label="K (gain)" value={params.K} min={0.5} max={50} step={0.5} onChange={v => update('K', v)} />
      <ParamSlider label="τ_delay" value={params.tau_delay} min={50} max={500} step={10} onChange={v => update('tau_delay', v)} unit="ms" />
      <ParamSlider label="σ_motor" value={params.sigma_motor} min={0.01} max={0.20} step={0.005} onChange={v => update('sigma_motor', v)} />

      <h3>Simulation</h3>
      <ParamSlider label="dt" value={params.dt} min={0.0001} max={0.01} step={0.0001} onChange={v => update('dt', v)} unit="s" />
      <ParamSlider label="T_total" value={params.T_total} min={10} max={200} step={5} onChange={v => update('T_total', v)} unit="s" />
      <div className="param-row">
        <label className="param-label">Seed</label>
        <div className="param-controls">
          <input
            type="number"
            min={0}
            max={999999}
            step={1}
            value={params.seed}
            onChange={e => update('seed', parseInt(e.target.value) || 0)}
            className="param-input seed-input"
          />
          <button
            className="preset-btn"
            onClick={() => update('seed', Math.floor(Math.random() * 999999))}
            style={{ marginLeft: 4, fontSize: '0.75rem' }}
          >
            Random
          </button>
        </div>
      </div>
    </div>
  );
}
