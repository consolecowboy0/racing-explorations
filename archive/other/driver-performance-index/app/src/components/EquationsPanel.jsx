import React, { useState } from 'react';
import 'katex/dist/katex.min.css';
import { BlockMath } from 'react-katex';

export default function EquationsPanel() {
  const [open, setOpen] = useState(false);

  return (
    <div className="equations-panel">
      <button className="equations-toggle" onClick={() => setOpen(!open)}>
        {open ? '▼' : '▶'} Equations
      </button>
      {open && (
        <div className="equations-content">
          <div className="equation-block">
            <span className="equation-label">SDE:</span>
            <BlockMath math={String.raw`d\varepsilon = \left(-\kappa\varepsilon^2 + \mu - K(\varepsilon_{\tau} - \varepsilon_*)\right)dt + \sigma_m \left|K(\varepsilon_{\tau} - \varepsilon_*)\right| \sqrt{dt}\; dW`} />
          </div>
          <div className="equation-block">
            <span className="equation-label">Lyapunov exponent:</span>
            <BlockMath math={String.raw`\lambda(\varepsilon) = -2\sqrt{\kappa\,\varepsilon}`} />
          </div>
          <div className="equation-block">
            <span className="equation-label">Driver Performance Index:</span>
            <BlockMath math={String.raw`\text{DPI} = P \times C \times R \times A = (1-\langle\varepsilon\rangle)\;\frac{1}{1+\sigma_\varepsilon}\;(1-r_{\text{int}})\;e^{-10\sigma_\varepsilon}`} />
          </div>
          <div className="equation-block">
            <span className="equation-label">Tire force (quadratic model):</span>
            <BlockMath math={String.raw`F(\rho) = F_{\max}\left[1 - \kappa(1-\rho)^2\right]`} />
          </div>
          <div className="equation-block">
            <span className="equation-label">Intermittency scaling (Type-I):</span>
            <BlockMath math={String.raw`P(\tau_{\text{lam}}) \sim \tau_{\text{lam}}^{-3/2}`} />
          </div>
        </div>
      )}
    </div>
  );
}
