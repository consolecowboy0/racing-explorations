/**
 * Euler-Maruyama SDE integrator for driver-vehicle bifurcation dynamics.
 *
 * dε = (-κε² + μ_drive - K(ε_delayed - ε_target))dt + σ_motor × |K(ε_delayed - ε_target)| × √dt × N(0,1)
 *
 * Uses a ring buffer for the sensory delay τ_delay.
 */

// Seeded PRNG (xoshiro128**)
function makeRng(seed) {
  let s = [seed >>> 0, (seed * 1664525 + 1013904223) >>> 0, (seed * 214013 + 2531011) >>> 0, (seed * 16807 + 12345) >>> 0];
  function rotl(x, k) { return ((x << k) | (x >>> (32 - k))) >>> 0; }
  function next() {
    const result = (rotl((s[1] * 5) >>> 0, 7) * 9) >>> 0;
    const t = (s[1] << 9) >>> 0;
    s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3];
    s[2] ^= t;
    s[3] = rotl(s[3], 11);
    return result;
  }
  // Box-Muller for N(0,1)
  let spare = null;
  function randn() {
    if (spare !== null) { const v = spare; spare = null; return v; }
    let u, v, s2;
    do {
      u = (next() >>> 0) / 4294967296 * 2 - 1;
      v = (next() >>> 0) / 4294967296 * 2 - 1;
      s2 = u * u + v * v;
    } while (s2 >= 1 || s2 === 0);
    const mul = Math.sqrt(-2 * Math.log(s2) / s2);
    spare = v * mul;
    return u * mul;
  }
  return { randn };
}

export function runSimulation(params) {
  const {
    kappa = 5.0,
    F_max = 10000,
    epsilon_target = 0.03,
    K = 10.0,
    tau_delay = 150,    // ms
    sigma_motor = 0.03,
    dt = 0.001,
    T_total = 90,
    seed = 42,
  } = params;

  const mu_drive = 0.005; // small positive constant pushing toward the edge
  const delaySteps = Math.max(1, Math.round((tau_delay / 1000) / dt));
  const nSteps = Math.round(T_total / dt);
  const sqrtDt = Math.sqrt(dt);

  const rng = makeRng(seed);

  // Ring buffer for delay
  const bufSize = delaySteps + 1;
  const ringBuf = new Float64Array(bufSize);
  let bufIdx = 0;

  // Initial condition: start at ε_target
  let eps = epsilon_target;
  ringBuf.fill(eps);

  // We'll downsample the output for plotting (keep ~5000 points max)
  const downsample = Math.max(1, Math.floor(nSteps / 5000));

  const timeArr = [];
  const epsArr = [];
  const depsArr = [];

  for (let i = 0; i < nSteps; i++) {
    // Store in ring buffer
    ringBuf[bufIdx % bufSize] = eps;

    // Delayed ε
    const delayedIdx = ((bufIdx - delaySteps) % bufSize + bufSize) % bufSize;
    const eps_delayed = ringBuf[delayedIdx];

    // Control signal
    const controlError = eps_delayed - epsilon_target;
    const controlSignal = K * controlError;

    // Drift
    const drift = -kappa * eps * eps + mu_drive - controlSignal;

    // Diffusion (signal-dependent noise)
    const diffusion = sigma_motor * Math.abs(controlSignal) * sqrtDt * rng.randn();

    const deps = drift * dt + diffusion;
    eps += deps;

    // Boundary conditions
    if (eps < -0.5) eps = -0.5 + Math.abs(eps + 0.5); // reflect
    if (eps > 1.0) eps = 1.0; // clamp

    bufIdx++;

    // Downsample for output
    if (i % downsample === 0) {
      timeArr.push(i * dt);
      epsArr.push(eps);
      depsArr.push(deps / dt); // approximate dε/dt
    }
  }

  return {
    time: timeArr,
    epsilon: epsArr,
    depsdt: depsArr,
    params: { kappa, F_max, epsilon_target, K, tau_delay, sigma_motor, dt, T_total, seed, mu_drive },
  };
}
