/**
 * Compute all performance metrics from simulation output.
 */

export function computeMetrics(simResult) {
  const { epsilon, time, params } = simResult;
  const { kappa, epsilon_target } = params;
  const n = epsilon.length;

  // Basic statistics
  const mean_eps = epsilon.reduce((a, b) => a + b, 0) / n;
  const variance = epsilon.reduce((a, b) => a + (b - mean_eps) ** 2, 0) / n;
  const std_eps = Math.sqrt(variance);

  // Sorted for median
  const sorted = [...epsilon].sort((a, b) => a - b);
  const median_eps = n % 2 === 0
    ? (sorted[n / 2 - 1] + sorted[n / 2]) / 2
    : sorted[Math.floor(n / 2)];

  // Proximity P = 1 - <ε>
  const P = 1 - mean_eps;

  // Consistency C = 1 / (1 + σ_ε)
  const C = 1 / (1 + std_eps);

  // Lyapunov margin Λ = -2√κ × <√ε> (only for ε > 0)
  const sqrtEpsPositive = epsilon.filter(e => e > 0).map(e => Math.sqrt(e));
  const meanSqrtEps = sqrtEpsPositive.length > 0
    ? sqrtEpsPositive.reduce((a, b) => a + b, 0) / sqrtEpsPositive.length
    : 0;
  const lyapunovMargin = -2 * Math.sqrt(kappa) * meanSqrtEps;

  // Supercritical fraction
  const supercriticalCount = epsilon.filter(e => e < 0).length;
  const supercriticalFraction = supercriticalCount / n;

  // Laminar and burst phase analysis
  // Laminar: ε > 0 continuously; Burst: ε < 0 continuously
  const { laminarDurations, burstDurations } = computePhaseDurations(epsilon, time);

  const meanLaminar = laminarDurations.length > 0
    ? laminarDurations.reduce((a, b) => a + b, 0) / laminarDurations.length
    : 0;
  const meanBurst = burstDurations.length > 0
    ? burstDurations.reduce((a, b) => a + b, 0) / burstDurations.length
    : 0;

  // Intermittency ratio
  const totalBurstTime = burstDurations.reduce((a, b) => a + b, 0);
  const totalLaminarTime = laminarDurations.reduce((a, b) => a + b, 0);
  const intermittencyRatio = (totalLaminarTime + totalBurstTime) > 0
    ? totalBurstTime / (totalLaminarTime + totalBurstTime)
    : 0;

  // Recovery R (proxy: 1 - intermittency ratio)
  const R = 1 - intermittencyRatio;

  // Adaptability A (proxy: correlation between ε and control response)
  // Simple version: how quickly ε returns to ε_target after perturbation
  const A = Math.exp(-std_eps * 10); // exponential decay with volatility

  // DPI = P × C × R × A
  const DPI = P * C * R * A;

  // Lap time penalty estimate
  const N_corners = 15; // typical circuit
  const c_penalty = 0.05; // seconds per unit ε per corner
  const lapTimePenalty = c_penalty * mean_eps * N_corners;

  // Fit intermittency exponent (log-log slope of laminar duration distribution)
  const fittedExponent = fitIntermittencyExponent(laminarDurations);

  return {
    mean_eps,
    std_eps,
    median_eps,
    P,
    C,
    lyapunovMargin,
    supercriticalFraction,
    meanLaminar,
    meanBurst,
    intermittencyRatio,
    R,
    A,
    DPI,
    lapTimePenalty,
    N_corners,
    laminarDurations,
    burstDurations,
    fittedExponent,
  };
}

function computePhaseDurations(epsilon, time) {
  const laminarDurations = [];
  const burstDurations = [];

  let phaseStart = 0;
  let inBurst = epsilon[0] < 0;

  for (let i = 1; i < epsilon.length; i++) {
    const nowBurst = epsilon[i] < 0;
    if (nowBurst !== inBurst) {
      const duration = time[i] - time[phaseStart];
      if (inBurst) {
        burstDurations.push(duration);
      } else {
        laminarDurations.push(duration);
      }
      phaseStart = i;
      inBurst = nowBurst;
    }
  }
  // Final phase
  const finalDuration = time[time.length - 1] - time[phaseStart];
  if (finalDuration > 0) {
    if (inBurst) burstDurations.push(finalDuration);
    else laminarDurations.push(finalDuration);
  }

  return { laminarDurations, burstDurations };
}

function fitIntermittencyExponent(durations) {
  if (durations.length < 5) return NaN;

  // Log-log linear regression
  const logD = durations.filter(d => d > 0).map(d => Math.log(d));
  if (logD.length < 5) return NaN;

  // Build histogram in log space
  const nBins = Math.min(20, Math.floor(logD.length / 3));
  if (nBins < 3) return NaN;

  const minLog = Math.min(...logD);
  const maxLog = Math.max(...logD);
  if (maxLog - minLog < 0.1) return NaN;

  const binWidth = (maxLog - minLog) / nBins;
  const counts = new Array(nBins).fill(0);
  for (const ld of logD) {
    const bin = Math.min(nBins - 1, Math.floor((ld - minLog) / binWidth));
    counts[bin]++;
  }

  // Log-log regression on non-zero bins
  const xs = [];
  const ys = [];
  for (let i = 0; i < nBins; i++) {
    if (counts[i] > 0) {
      xs.push(minLog + (i + 0.5) * binWidth);
      ys.push(Math.log(counts[i]));
    }
  }

  if (xs.length < 3) return NaN;

  const mx = xs.reduce((a, b) => a + b, 0) / xs.length;
  const my = ys.reduce((a, b) => a + b, 0) / ys.length;
  let num = 0, den = 0;
  for (let i = 0; i < xs.length; i++) {
    num += (xs[i] - mx) * (ys[i] - my);
    den += (xs[i] - mx) ** 2;
  }

  return den > 0 ? num / den : NaN;
}

/**
 * Build histogram data for ε distribution.
 */
export function buildHistogram(values, nBins = 50) {
  const min = Math.min(...values);
  const max = Math.max(...values);
  const range = max - min || 1;
  const binWidth = range / nBins;
  const bins = [];

  for (let i = 0; i < nBins; i++) {
    bins.push({
      x: min + (i + 0.5) * binWidth,
      xMin: min + i * binWidth,
      xMax: min + (i + 1) * binWidth,
      count: 0,
      density: 0,
    });
  }

  for (const v of values) {
    const idx = Math.min(nBins - 1, Math.max(0, Math.floor((v - min) / binWidth)));
    bins[idx].count++;
  }

  const total = values.length;
  for (const bin of bins) {
    bin.density = bin.count / (total * binWidth);
  }

  return bins;
}

/**
 * Build log-log histogram for intermittency analysis.
 */
export function buildLogLogHistogram(durations, nBins = 15) {
  if (durations.length === 0) return [];

  const positive = durations.filter(d => d > 0);
  if (positive.length === 0) return [];

  const logMin = Math.log10(Math.min(...positive));
  const logMax = Math.log10(Math.max(...positive));
  const range = logMax - logMin || 1;
  const binWidth = range / nBins;
  const bins = [];

  for (let i = 0; i < nBins; i++) {
    const logCenter = logMin + (i + 0.5) * binWidth;
    bins.push({
      logDuration: logCenter,
      duration: Math.pow(10, logCenter),
      count: 0,
      logCount: 0,
    });
  }

  for (const d of positive) {
    const idx = Math.min(nBins - 1, Math.max(0, Math.floor((Math.log10(d) - logMin) / binWidth)));
    bins[idx].count++;
  }

  for (const bin of bins) {
    bin.logCount = bin.count > 0 ? Math.log10(bin.count) : null;
  }

  return bins;
}
