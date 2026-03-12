"""
Driver Skill Component of Slipstream Passing Equity
====================================================
Extends the March 9 equity framework with bifurcation-theoretic
driver skill modeling from March 7-8.

Key extension: effective friction mu_eff = mu * (1 - epsilon)
where epsilon is the bifurcation distance from March 8's DPI framework.
"""

import numpy as np
from dataclasses import dataclass, field
from functools import lru_cache
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent
FIGURE_DPI = 200
RHO_AIR = 1.225  # kg/m^3
G = 9.81


# ─────────────────────────────────────────────────────
# Data classes
# ─────────────────────────────────────────────────────

@dataclass
class CarParams:
    mass: float = 800.0
    frontal_area: float = 1.5
    drag_coeff: float = 1.0
    tire_mu: float = 1.5
    max_power: float = 750e3

    def effective_mu(self, epsilon: float) -> float:
        return self.tire_mu * (1.0 - epsilon)


@dataclass
class DriverProfile:
    name: str
    epsilon_mean: float
    epsilon_std: float
    tau_recovery_ms: float
    sigma_motor: float

    @property
    def proximity(self) -> float:
        return 1.0 - self.epsilon_mean

    @property
    def consistency(self) -> float:
        return 0.03 / max(self.epsilon_std, 1e-6)

    @property
    def recovery(self) -> float:
        return np.exp(-self.tau_recovery_ms / 200.0)

    @property
    def dpi(self) -> float:
        return self.proximity * self.consistency * self.recovery


PROFESSIONAL = DriverProfile("Professional", 0.02, 0.008, 150, 0.03)
ADVANCED = DriverProfile("Advanced", 0.06, 0.025, 200, 0.06)
INTERMEDIATE = DriverProfile("Intermediate", 0.15, 0.060, 280, 0.10)
ALL_PROFILES = [PROFESSIONAL, ADVANCED, INTERMEDIATE]


@dataclass
class SlipstreamParams:
    eta_0: float = 0.35
    d_follow: float = 5.0
    d_char: float = 8.0

    @property
    def eta(self) -> float:
        return self.eta_0 * np.exp(-self.d_follow / self.d_char)


@dataclass
class HairpinParams:
    radius: float = 25.0
    angle: float = np.pi
    track_width: float = 12.0


@dataclass
class TrackParams:
    straight_length: float = 600.0
    exit_length: float = 200.0
    hairpin: HairpinParams = field(default_factory=HairpinParams)


# ─────────────────────────────────────────────────────
# Physics (analytical where possible)
# ─────────────────────────────────────────────────────

def drag_k(C_D: float, A: float) -> float:
    return 0.5 * RHO_AIR * C_D * A


def braking_time_analytical(mass, k, F_b, v0, vf):
    """Closed-form braking time. Vectorized-safe."""
    sqrt_ratio = np.sqrt(k / F_b)
    return (mass / np.sqrt(F_b * k)) * (
        np.arctan(v0 * sqrt_ratio) - np.arctan(vf * sqrt_ratio)
    )


def corner_speed(mu_eff, R_eff):
    return np.sqrt(mu_eff * G * R_eff)


def corner_time(v_corner, R_eff, angle):
    return R_eff * angle / v_corner


def optimal_radius(hp: HairpinParams) -> float:
    if hp.angle < 0.01:
        return hp.radius + hp.track_width / 2
    R_eff = hp.track_width / (1.0 - np.cos(hp.angle / 2.0))
    return max(R_eff, hp.radius + hp.track_width / 2)


def suboptimal_radius(hp: HairpinParams, line_offset: float = 0.7) -> float:
    R_opt = optimal_radius(hp)
    R_inner = hp.radius - hp.track_width / 2
    R_tight = R_inner + 0.2 * hp.track_width
    return R_opt - line_offset * (R_opt - R_tight)


def simulate_straight_once(car: CarParams, v0: float, length: float,
                           drag_reduction: float = 0.0) -> dict:
    """Step-by-step straight simulation. Call sparingly (cache results)."""
    C_D_eff = car.drag_coeff * (1.0 - drag_reduction)
    k = drag_k(C_D_eff, car.frontal_area)
    v_term = (car.max_power / k) ** (1.0 / 3.0)
    v, s, t = v0, 0.0, 0.0
    dt = 0.002  # slightly coarser for speed
    while s < length:
        if v > 1.0:
            F_drive = min(car.max_power / v, car.tire_mu * car.mass * G)
        else:
            F_drive = car.tire_mu * car.mass * G
        F_drag = k * v**2
        a = max((F_drive - F_drag) / car.mass, 0.0)
        v_new = min(v + a * dt, v_term * 1.001)
        s += 0.5 * (v + v_new) * dt
        t += dt
        v = v_new
    return {'final_speed': v, 'total_time': t}


# ─────────────────────────────────────────────────────
# Cached scenario builder
# ─────────────────────────────────────────────────────

class ScenarioCache:
    """
    Pre-computes the parts of the scenario that don't depend on driver skill
    (approach speeds, exit time lookup) to avoid re-running simulate_straight
    in the Monte Carlo loop.
    """

    def __init__(self, car: CarParams, track: TrackParams,
                 slipstream: SlipstreamParams):
        self.car = car
        self.track = track
        self.slipstream = slipstream
        self.k = drag_k(car.drag_coeff, car.frontal_area)
        self.hp = track.hairpin
        self.R_lead = optimal_radius(self.hp)
        self.R_trail = suboptimal_radius(self.hp)

        # Pre-compute approach speeds (don't depend on epsilon)
        lead_s = simulate_straight_once(car, 80.0, track.straight_length, 0.0)
        trail_s = simulate_straight_once(car, 80.0, track.straight_length,
                                         slipstream.eta)
        self.v_approach_lead = lead_s['final_speed']
        self.v_approach_trail = trail_s['final_speed']

        # Build exit time interpolation table
        v_exits = np.linspace(30, 120, 200)  # m/s
        self._exit_v = v_exits
        self._exit_t = np.array([
            simulate_straight_once(car, v, track.exit_length, 0.0)['total_time']
            for v in v_exits
        ])

    def exit_time(self, v_corner: float) -> float:
        """Interpolated exit time from precomputed table."""
        return np.interp(v_corner, self._exit_v, self._exit_t)

    def compute(self, epsilon_lead: float, epsilon_trail: float) -> dict:
        """Fast scenario computation using cached approach speeds."""
        mu_L = self.car.effective_mu(epsilon_lead)
        mu_T = self.car.effective_mu(epsilon_trail)

        v_c_L = corner_speed(mu_L, self.R_lead)
        v_c_T = corner_speed(mu_T, self.R_trail)

        F_b_L = mu_L * self.car.mass * G
        F_b_T = mu_T * self.car.mass * G

        t_brake_L = braking_time_analytical(
            self.car.mass, self.k, F_b_L,
            self.v_approach_lead, v_c_L)
        t_brake_T = braking_time_analytical(
            self.car.mass, self.k, F_b_T,
            self.v_approach_trail, v_c_T)

        t_corner_L = corner_time(v_c_L, self.R_lead, self.hp.angle)
        t_corner_T = corner_time(v_c_T, self.R_trail, self.hp.angle)

        t_exit_L = self.exit_time(v_c_L)
        t_exit_T = self.exit_time(v_c_T)

        T_L = t_brake_L + t_corner_L + t_exit_L
        T_T = t_brake_T + t_corner_T + t_exit_T
        equity = T_L / T_T if T_T > 0 else 0.0

        return {
            'v_approach_lead': self.v_approach_lead,
            'v_approach_trail': self.v_approach_trail,
            'v_corner_lead': v_c_L, 'v_corner_trail': v_c_T,
            'R_lead': self.R_lead, 'R_trail': self.R_trail,
            't_brake_lead': t_brake_L, 't_brake_trail': t_brake_T,
            't_corner_lead': t_corner_L, 't_corner_trail': t_corner_T,
            't_exit_lead': t_exit_L, 't_exit_trail': t_exit_T,
            'T_lead': T_L, 'T_trail': T_T,
            'equity': equity,
            'mu_lead': mu_L, 'mu_trail': mu_T,
        }


# ─────────────────────────────────────────────────────
# Monte Carlo stochastic equity
# ─────────────────────────────────────────────────────

def sample_epsilon(driver: DriverProfile, n: int, rng) -> np.ndarray:
    """Sample bifurcation distances from gamma distribution."""
    mean = driver.epsilon_mean
    var = driver.epsilon_std**2
    if var < 1e-12:
        return np.full(n, mean)
    shape = mean**2 / var
    scale = var / mean
    samples = rng.gamma(shape, scale, size=n)
    noise = rng.normal(0, driver.sigma_motor * 0.1, size=n)
    return np.clip(samples + noise, -0.05, 0.99)


def monte_carlo_equity(cache: ScenarioCache,
                       driver_lead: DriverProfile,
                       driver_trail: DriverProfile,
                       n_samples: int = 10000,
                       seed: int = 42) -> dict:
    """Monte Carlo with cached scenario for speed."""
    rng = np.random.default_rng(seed)
    eps_L = sample_epsilon(driver_lead, n_samples, rng)
    eps_T = sample_epsilon(driver_trail, n_samples, rng)

    equities = np.zeros(n_samples)
    n_clean = n_contested = n_failed = n_incident = 0

    for i in range(n_samples):
        eL, eT = eps_L[i], eps_T[i]
        lead_exc = eL < 0
        trail_exc = eT < 0
        eL_p = max(eL, 0.001)
        eT_p = max(eT, 0.001)

        r = cache.compute(eL_p, eT_p)
        eq = r['equity']

        if lead_exc:
            eq *= (1.0 + driver_lead.tau_recovery_ms / 1000.0 * 0.3)
        if trail_exc:
            eq *= (1.0 - driver_trail.tau_recovery_ms / 1000.0 * 0.15)

        equities[i] = eq

        if lead_exc or trail_exc:
            if trail_exc and not lead_exc:
                n_incident += 1
            elif lead_exc and not trail_exc:
                n_clean += 1
            else:
                n_incident += 1
        elif eq > 1.0:
            n_clean += 1
        elif eq > 0.998:
            n_contested += 1
        else:
            n_failed += 1

    n_pass = n_clean + n_contested
    return {
        'equities': equities,
        'P_pass': n_pass / n_samples,
        'P_clean': n_clean / n_samples,
        'P_contested': n_contested / n_samples,
        'P_failed': n_failed / n_samples,
        'P_incident': n_incident / n_samples,
        'equity_mean': np.mean(equities),
        'equity_std': np.std(equities),
        'driver_lead': driver_lead.name,
        'driver_trail': driver_trail.name,
    }


# ─────────────────────────────────────────────────────
# Analyses
# ─────────────────────────────────────────────────────

def equal_skill_sweep(cache: ScenarioCache) -> dict:
    epsilons = np.linspace(0, 0.30, 60)
    equities = np.array([cache.compute(e, e)['equity'] for e in epsilons])
    return {'epsilons': epsilons, 'equities': equities}


def cross_skill_matrix(cache: ScenarioCache, profiles=None) -> dict:
    if profiles is None:
        profiles = ALL_PROFILES
    n = len(profiles)
    matrix = np.zeros((n, n))
    for i, lead in enumerate(profiles):
        for j, trail in enumerate(profiles):
            matrix[i, j] = cache.compute(
                lead.epsilon_mean, trail.epsilon_mean)['equity']
    return {'matrix': matrix, 'names': [p.name for p in profiles]}


def critical_skill_differential(car, track, slipstream, eps_lead=0.02):
    """Find trailer epsilon where equity = 1."""
    cache = ScenarioCache(car, track, slipstream)
    def f(eps_T):
        return cache.compute(eps_lead, eps_T)['equity'] - 1.0
    lo, hi = f(0.001), f(0.50)
    if lo * hi > 0:
        return 0.50 if lo < 0 else 0.001
    return brentq(f, 0.001, 0.50, xtol=1e-6)


# ─────────────────────────────────────────────────────
# Visualization
# ─────────────────────────────────────────────────────

def plot_equal_skill_shift(cache):
    """Fig 1: Equity ratio vs equal skill level."""
    data = equal_skill_sweep(cache)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(data['epsilons'], data['equities'], 'b-', linewidth=2)
    ax.axhline(1.0, color='gray', linestyle='--', alpha=0.7, label='Equity = 1')

    colors = ['#2ca02c', '#ff7f0e', '#d62728']
    for prof, c in zip(ALL_PROFILES, colors):
        eq = cache.compute(prof.epsilon_mean, prof.epsilon_mean)['equity']
        ax.plot(prof.epsilon_mean, eq, 'o', color=c, markersize=10,
                label=f'{prof.name} (e={prof.epsilon_mean})')

    ax.set_xlabel('Bifurcation Distance e (equal for both drivers)', fontsize=12)
    ax.set_ylabel('Equity Ratio E', fontsize=12)
    ax.set_title('Equal-Skill Equity Shift: Lower Skill Favors the Defender',
                 fontsize=13)
    ax.legend(fontsize=10)
    ax.set_xlim(0, 0.30)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / 'equal_skill_shift.png', dpi=FIGURE_DPI)
    plt.close(fig)
    print("  Saved equal_skill_shift.png")


def plot_cross_skill_heatmap(cache):
    """Fig 2: Equity heatmap."""
    eps_range = np.linspace(0.005, 0.25, 50)
    grid = np.zeros((len(eps_range), len(eps_range)))
    for i, eL in enumerate(eps_range):
        for j, eT in enumerate(eps_range):
            grid[j, i] = cache.compute(eL, eT)['equity']

    fig, ax = plt.subplots(figsize=(8, 7))
    im = ax.imshow(grid, origin='lower', aspect='auto',
                   extent=[eps_range[0], eps_range[-1],
                           eps_range[0], eps_range[-1]],
                   cmap='RdBu_r', vmin=0.85, vmax=1.15)
    ax.contour(eps_range, eps_range, grid, levels=[1.0],
               colors='black', linewidths=2)

    colors = ['#2ca02c', '#ff7f0e', '#d62728']
    for prof, c in zip(ALL_PROFILES, colors):
        ax.axhline(prof.epsilon_mean, color=c, linestyle=':', alpha=0.5)
        ax.axvline(prof.epsilon_mean, color=c, linestyle=':', alpha=0.5)
        ax.plot(prof.epsilon_mean, prof.epsilon_mean, 's', color=c, markersize=8)

    ax.plot([eps_range[0], eps_range[-1]], [eps_range[0], eps_range[-1]],
            'k--', alpha=0.5, label='Equal skill')
    fig.colorbar(im, ax=ax, label='Equity Ratio E')
    ax.set_xlabel('Leader e (higher = less skilled)', fontsize=12)
    ax.set_ylabel('Trailer e (higher = less skilled)', fontsize=12)
    ax.set_title('Skill-Dependent Equity: Red=Trailer Favored, Blue=Leader Favored',
                 fontsize=12)
    ax.legend(loc='upper left', fontsize=10)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / 'cross_skill_heatmap.png', dpi=FIGURE_DPI)
    plt.close(fig)
    print("  Saved cross_skill_heatmap.png")


def plot_monte_carlo_distributions(cache):
    """Fig 3: Stochastic equity distributions."""
    matchups = [
        (PROFESSIONAL, PROFESSIONAL),
        (ADVANCED, ADVANCED),
        (INTERMEDIATE, INTERMEDIATE),
        (PROFESSIONAL, ADVANCED),
        (ADVANCED, PROFESSIONAL),
        (INTERMEDIATE, PROFESSIONAL),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(15, 9))
    axes = axes.flatten()

    for idx, (lead, trail) in enumerate(matchups):
        mc = monte_carlo_equity(cache, lead, trail,
                                n_samples=10000, seed=42 + idx)
        ax = axes[idx]
        ax.hist(mc['equities'], bins=60, density=True, alpha=0.7,
                color='steelblue', edgecolor='white', linewidth=0.5)
        ax.axvline(1.0, color='red', linestyle='--', linewidth=1.5)
        ax.axvline(mc['equity_mean'], color='black', linestyle='-', linewidth=1.5)

        title = f"Lead: {lead.name} vs Trail: {trail.name}"
        stats = (f"P(pass)={mc['P_pass']:.1%}  "
                 f"E={mc['equity_mean']:.3f}+/-{mc['equity_std']:.3f}")
        ax.set_title(title, fontsize=10, fontweight='bold')
        ax.text(0.02, 0.95, stats, transform=ax.transAxes, fontsize=8,
                verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        ax.set_xlabel('Equity Ratio', fontsize=9)
        ax.set_ylabel('Density', fontsize=9)
        ax.grid(True, alpha=0.3)

    fig.suptitle('Stochastic Equity Distributions: Monte Carlo (N=10,000)',
                 fontsize=14, fontweight='bold')
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / 'monte_carlo_distributions.png', dpi=FIGURE_DPI)
    plt.close(fig)
    print("  Saved monte_carlo_distributions.png")


def plot_outcome_bars(cache):
    """Fig 4: Outcome classification bar chart."""
    profiles = ALL_PROFILES
    n = len(profiles)
    labels, p_c, p_co, p_f, p_i = [], [], [], [], []

    for i, lead in enumerate(profiles):
        for j, trail in enumerate(profiles):
            mc = monte_carlo_equity(cache, lead, trail,
                                    n_samples=10000, seed=100+i*n+j)
            labels.append(f"{lead.name[:3]} v {trail.name[:3]}")
            p_c.append(mc['P_clean'])
            p_co.append(mc['P_contested'])
            p_f.append(mc['P_failed'])
            p_i.append(mc['P_incident'])

    fig, ax = plt.subplots(figsize=(14, 6))
    x = np.arange(len(labels))
    w = 0.7
    ax.bar(x, p_c, w, label='Clean Pass', color='#2ca02c')
    ax.bar(x, p_co, w, bottom=p_c, label='Contested', color='#ff7f0e')
    b2 = np.array(p_c) + np.array(p_co)
    ax.bar(x, p_f, w, bottom=b2, label='Failed', color='#1f77b4')
    b3 = b2 + np.array(p_f)
    ax.bar(x, p_i, w, bottom=b3, label='Incident', color='#d62728')

    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('Probability', fontsize=12)
    ax.set_title('Passing Outcome Classification by Skill Matchup (Leader v Trailer)',
                 fontsize=13)
    ax.legend(loc='upper right', fontsize=10)
    ax.set_ylim(0, 1.05)
    ax.grid(True, alpha=0.3, axis='y')
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / 'outcome_classification.png', dpi=FIGURE_DPI)
    plt.close(fig)
    print("  Saved outcome_classification.png")


def plot_critical_differential(car, slipstream):
    """Fig 5: Critical skill differential vs circuit params."""
    lengths = np.linspace(200, 1200, 25)
    radii = [15, 25, 35]
    colors = ['#2ca02c', '#1f77b4', '#d62728']

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

    for R, color in zip(radii, colors):
        deltas = []
        for L in lengths:
            track = TrackParams(straight_length=L,
                                hairpin=HairpinParams(radius=R))
            eps_star = critical_skill_differential(car, track, slipstream)
            deltas.append(eps_star - 0.02)
        ax1.plot(lengths, deltas, '-', color=color, linewidth=2,
                 label=f'R = {R} m')

    ax1.axhline(0.04, color='gray', linestyle=':', alpha=0.5)
    ax1.text(210, 0.042, 'Pro-Adv gap', fontsize=8, color='gray')
    ax1.axhline(0.09, color='gray', linestyle=':', alpha=0.5)
    ax1.text(210, 0.092, 'Adv-Int gap', fontsize=8, color='gray')
    ax1.set_xlabel('Straight Length L (m)', fontsize=12)
    ax1.set_ylabel('Critical Skill Differential De*', fontsize=12)
    ax1.set_title('Skill Differential to Overcome\nPositional Advantage', fontsize=12)
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)

    L_over_R = np.linspace(5, 50, 30)
    for eta in [0.25, 0.35, 0.45]:
        slip = SlipstreamParams(eta_0=eta)
        deltas = []
        for lr in L_over_R:
            track = TrackParams(straight_length=lr*25,
                                hairpin=HairpinParams(radius=25))
            eps_star = critical_skill_differential(car, track, slip)
            deltas.append(eps_star - 0.02)
        ax2.plot(L_over_R, deltas, '-', linewidth=2, label=f'eta0 = {eta}')

    ax2.set_xlabel('L/R (dimensionless)', fontsize=12)
    ax2.set_ylabel('Critical Skill Differential De*', fontsize=12)
    ax2.set_title('Scaling: De* ~ eta * sqrt(L/R)', fontsize=12)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / 'critical_skill_differential.png', dpi=FIGURE_DPI)
    plt.close(fig)
    print("  Saved critical_skill_differential.png")


def plot_phase_decomposition(cache):
    """Fig 6: Phase-by-phase time decomposition."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.5))

    for idx, trail_profile in enumerate(ALL_PROFILES):
        ax = axes[idx]
        eps_leads = np.linspace(0.005, 0.25, 40)
        db, dc, de = [], [], []

        for eL in eps_leads:
            r = cache.compute(eL, trail_profile.epsilon_mean)
            db.append((r['t_brake_lead'] - r['t_brake_trail']) * 1000)
            dc.append((r['t_corner_lead'] - r['t_corner_trail']) * 1000)
            de.append((r['t_exit_lead'] - r['t_exit_trail']) * 1000)

        ax.fill_between(eps_leads, 0, db, alpha=0.6, label='Braking', color='#1f77b4')
        ax.fill_between(eps_leads, 0, dc, alpha=0.6, label='Corner', color='#ff7f0e')
        ax.fill_between(eps_leads, 0, de, alpha=0.6, label='Exit', color='#2ca02c')
        total = np.array(db) + np.array(dc) + np.array(de)
        ax.plot(eps_leads, total, 'k-', linewidth=2, label='Total DT')
        ax.axhline(0, color='gray', linestyle='--', alpha=0.7)
        ax.set_xlabel('Leader e', fontsize=11)
        ax.set_ylabel('DT = T_lead - T_trail (ms)', fontsize=11)
        ax.set_title(f'Trailer: {trail_profile.name}\n(e = {trail_profile.epsilon_mean})',
                     fontsize=11)
        ax.legend(fontsize=8, loc='upper left')
        ax.grid(True, alpha=0.3)

    fig.suptitle('Phase Decomposition: Positive = Trailer Advantage',
                 fontsize=13, fontweight='bold')
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / 'phase_decomposition.png', dpi=FIGURE_DPI)
    plt.close(fig)
    print("  Saved phase_decomposition.png")


def plot_dpi_dimensions(cache):
    """Fig 7: How each DPI dimension affects passing probability."""
    base = DriverProfile("base", 0.06, 0.025, 200, 0.06)
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    # Proximity
    ax = axes[0, 0]
    eps_means = np.linspace(0.01, 0.25, 15)
    pp = []
    for em in eps_means:
        d = DriverProfile("t", em, 0.025, 200, 0.06)
        mc = monte_carlo_equity(cache, base, d, n_samples=3000, seed=200)
        pp.append(mc['P_pass'])
    ax.plot(1 - eps_means, pp, 'o-', color='#1f77b4', linewidth=2)
    ax.set_xlabel('Trailer Proximity P = 1 - <e>', fontsize=11)
    ax.set_ylabel('P(pass)', fontsize=11)
    ax.set_title('Proximity: Closeness to Bifurcation', fontsize=12)
    ax.grid(True, alpha=0.3)

    # Consistency
    ax = axes[0, 1]
    eps_stds = np.linspace(0.005, 0.10, 15)
    pp = []
    for es in eps_stds:
        d = DriverProfile("t", 0.06, es, 200, 0.06)
        mc = monte_carlo_equity(cache, base, d, n_samples=3000, seed=300)
        pp.append(mc['P_pass'])
    ax.plot(0.03 / eps_stds, pp, 'o-', color='#ff7f0e', linewidth=2)
    ax.set_xlabel('Trailer Consistency C = e_ref / sigma_e', fontsize=11)
    ax.set_ylabel('P(pass)', fontsize=11)
    ax.set_title('Consistency: Fluctuation Control', fontsize=12)
    ax.grid(True, alpha=0.3)

    # Recovery
    ax = axes[1, 0]
    taus = np.linspace(100, 400, 15)
    pp = []
    for tau in taus:
        d = DriverProfile("t", 0.06, 0.025, tau, 0.06)
        mc = monte_carlo_equity(cache, base, d, n_samples=3000, seed=400)
        pp.append(mc['P_pass'])
    ax.plot(np.exp(-taus / 200), pp, 'o-', color='#2ca02c', linewidth=2)
    ax.set_xlabel('Trailer Recovery R = exp(-tau/tau_ref)', fontsize=11)
    ax.set_ylabel('P(pass)', fontsize=11)
    ax.set_title('Recovery: Speed of Return from Excursions', fontsize=12)
    ax.grid(True, alpha=0.3)

    # Motor noise
    ax = axes[1, 1]
    sigmas = np.linspace(0.01, 0.15, 15)
    pp = []
    for sm in sigmas:
        d = DriverProfile("t", 0.06, 0.025, 200, sm)
        mc = monte_carlo_equity(cache, base, d, n_samples=3000, seed=500)
        pp.append(mc['P_pass'])
    ax.plot(sigmas, pp, 'o-', color='#d62728', linewidth=2)
    ax.set_xlabel('Trailer Motor Noise sigma_motor', fontsize=11)
    ax.set_ylabel('P(pass)', fontsize=11)
    ax.set_title('Motor Noise: Signal-Dependent Control Noise', fontsize=12)
    ax.grid(True, alpha=0.3)

    fig.suptitle('Impact of Each DPI Dimension on Passing Probability',
                 fontsize=14, fontweight='bold')
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / 'dpi_dimensions.png', dpi=FIGURE_DPI)
    plt.close(fig)
    print("  Saved dpi_dimensions.png")


# ─────────────────────────────────────────────────────
# Results printer
# ─────────────────────────────────────────────────────

def print_results(cache, car, slipstream):
    print("\n" + "=" * 70)
    print("DRIVER SKILL COMPONENT: NUMERICAL RESULTS")
    print("=" * 70)

    # Driver profiles
    print("\n--- Driver Profiles ---")
    print(f"{'Profile':<15} {'e_mean':>8} {'e_std':>8} {'tau_rec':>8} "
          f"{'sig_mot':>8} {'P':>6} {'C':>6} {'R':>6} {'DPI':>8}")
    print("-" * 80)
    for p in ALL_PROFILES:
        print(f"{p.name:<15} {p.epsilon_mean:>8.3f} {p.epsilon_std:>8.3f} "
              f"{p.tau_recovery_ms:>8.0f} {p.sigma_motor:>8.3f} "
              f"{p.proximity:>6.3f} {p.consistency:>6.2f} {p.recovery:>6.3f} "
              f"{p.dpi:>8.3f}")

    # Equal-skill shift
    print("\n--- Equal-Skill Equity Shift ---")
    r0 = cache.compute(0, 0)
    print(f"{'Skill Level':<20} {'e':>8} {'E':>8} {'Shift':>10}")
    print("-" * 50)
    for eps, label in [(0.0, "Optimal"), (0.02, "Professional"),
                       (0.06, "Advanced"), (0.15, "Intermediate")]:
        r = cache.compute(eps, eps)
        print(f"{label:<20} {eps:>8.3f} {r['equity']:>8.4f} "
              f"{r['equity'] - r0['equity']:>+10.4f}")

    # Cross-skill matrix
    print("\n--- Cross-Skill Equity Matrix ---")
    cs = cross_skill_matrix(cache)
    lt = 'Lead \\ Trail'
    header = f"{lt:<15}" + "".join(f"{n:>14}" for n in cs['names'])
    print(header)
    print("-" * (15 + 14 * len(cs['names'])))
    for i, name in enumerate(cs['names']):
        row = f"{name:<15}" + "".join(f"{cs['matrix'][i,j]:>14.4f}"
                                       for j in range(len(cs['names'])))
        print(row)

    # Baseline scenario details
    print("\n--- Baseline Scenario Details (Pro vs Pro) ---")
    r = cache.compute(0.02, 0.02)
    print(f"  Leader approach speed: {r['v_approach_lead']*3.6:.1f} km/h")
    print(f"  Trailer approach speed: {r['v_approach_trail']*3.6:.1f} km/h")
    print(f"  Speed advantage: +{(r['v_approach_trail']-r['v_approach_lead'])*3.6:.1f} km/h")
    print(f"  Leader corner speed (mu_eff={r['mu_lead']:.3f}): "
          f"{r['v_corner_lead']*3.6:.1f} km/h")
    print(f"  Trailer corner speed (mu_eff={r['mu_trail']:.3f}): "
          f"{r['v_corner_trail']*3.6:.1f} km/h")
    print(f"  Braking DT: {(r['t_brake_lead']-r['t_brake_trail'])*1000:+.1f} ms")
    print(f"  Corner DT: {(r['t_corner_lead']-r['t_corner_trail'])*1000:+.1f} ms")
    print(f"  Exit DT: {(r['t_exit_lead']-r['t_exit_trail'])*1000:+.1f} ms")
    print(f"  Total DT: {(r['T_lead']-r['T_trail'])*1000:+.1f} ms")
    print(f"  Equity ratio: {r['equity']:.4f}")

    # Monte Carlo outcomes
    print("\n--- Monte Carlo Outcomes (N=10,000) ---")
    print(f"{'Leader':<15} {'Trailer':<15} {'P(pass)':>8} {'P(clean)':>9} "
          f"{'P(contest)':>10} {'P(incid)':>9}")
    print("-" * 70)
    for lead in ALL_PROFILES:
        for trail in ALL_PROFILES:
            mc = monte_carlo_equity(cache, lead, trail, n_samples=10000)
            print(f"{lead.name:<15} {trail.name:<15} "
                  f"{mc['P_pass']:>8.1%} {mc['P_clean']:>9.1%} "
                  f"{mc['P_contested']:>10.1%} {mc['P_incident']:>9.1%}")

    # Critical skill differential
    print("\n--- Critical Skill Differential (vs Pro leader, e_L=0.02) ---")
    circuits = [("Short/tight (300m, R=15)", 300, 15),
                ("Medium/baseline (600m, R=25)", 600, 25),
                ("Long/open (1000m, R=35)", 1000, 35),
                ("Very long (1200m, R=40)", 1200, 40)]
    print(f"{'Circuit':<35} {'L/R':>6} {'e*_trail':>9} {'De*':>8}")
    print("-" * 62)
    for name, L, R in circuits:
        track = TrackParams(straight_length=L, hairpin=HairpinParams(radius=R))
        eps_star = critical_skill_differential(car, track, slipstream)
        print(f"{name:<35} {L/R:>6.1f} {eps_star:>9.4f} "
              f"{eps_star - 0.02:>8.4f}")


# ─────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────

def main():
    car = CarParams()
    track = TrackParams()
    slipstream = SlipstreamParams()

    print("Building scenario cache...")
    cache = ScenarioCache(car, track, slipstream)
    print("Cache built.\n")

    print_results(cache, car, slipstream)

    print("\n\nGenerating figures...")
    plot_equal_skill_shift(cache)
    plot_cross_skill_heatmap(cache)
    plot_monte_carlo_distributions(cache)
    plot_outcome_bars(cache)
    plot_critical_differential(car, slipstream)
    plot_phase_decomposition(cache)
    plot_dpi_dimensions(cache)
    print("\nAll figures generated.")


if __name__ == '__main__':
    main()
