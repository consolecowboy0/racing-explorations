#!/usr/bin/env python3
"""
Tire Force Bifurcation Simulation
==================================
Mathematical model of driver performance near the saddle-node bifurcation
in the tire force curve.

Normal form dynamics:  dε = (-κε² + μ_drive + g(u))dt + σ(ε)dW
where ε = 1 - ρ measures distance from the friction peak.

Lyapunov exponent:    λ = -2√(κε)
Signal-dependent noise: σ(u) = σ_0 × |u|

Expert drivers sustain ε ≈ 0.01–0.03.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Tuple, Dict
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
import warnings

warnings.filterwarnings("ignore", category=RuntimeWarning)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Data classes for driver profiles
# ---------------------------------------------------------------------------

@dataclass
class DriverProfile:
    name: str
    epsilon_target: float
    K: float            # feedback gain
    tau_delay: float    # sensory delay in seconds
    sigma_motor: float  # motor noise magnitude
    color: str = "white"


NOVICE = DriverProfile(
    name="Novice",
    epsilon_target=0.30,
    K=2.0,
    tau_delay=0.300,
    sigma_motor=0.10,
    color="#e74c3c",
)

INTERMEDIATE = DriverProfile(
    name="Intermediate",
    epsilon_target=0.10,
    K=5.0,
    tau_delay=0.200,
    sigma_motor=0.06,
    color="#f39c12",
)

EXPERT = DriverProfile(
    name="Expert",
    epsilon_target=0.02,
    K=10.0,
    tau_delay=0.150,
    sigma_motor=0.03,
    color="#2ecc71",
)

ALL_PROFILES = [NOVICE, INTERMEDIATE, EXPERT]

# ---------------------------------------------------------------------------
# Tire model
# ---------------------------------------------------------------------------

class TireModel:
    """Pacejka-inspired tire force model with saddle-node bifurcation at ρ=1."""

    def __init__(self, kappa: float = 15.0, mu_peak: float = 1.0):
        self.kappa = kappa      # curvature at the peak
        self.mu_peak = mu_peak  # peak friction coefficient

    def force(self, rho: np.ndarray) -> np.ndarray:
        """Normalised lateral tire force F(ρ) with peak at ρ=1."""
        return self.mu_peak * rho * np.exp(1 - rho)

    def lyapunov_exponent(self, epsilon: float) -> float:
        """Local Lyapunov exponent λ(ε) = -2√(κε)."""
        eps_safe = max(epsilon, 1e-12)
        return -2.0 * np.sqrt(self.kappa * eps_safe)

    def bifurcation_curve(self, rho_range: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Return (rho, F) for plotting the bifurcation diagram."""
        return rho_range, self.force(rho_range)


# ---------------------------------------------------------------------------
# Driver model
# ---------------------------------------------------------------------------

class DriverModel:
    """State estimator + feedback controller + signal-dependent noise."""

    def __init__(self, profile: DriverProfile, dt: float = 0.001):
        self.profile = profile
        self.dt = dt
        self.delay_steps = int(profile.tau_delay / dt)
        self.epsilon_buffer: List[float] = []

    def reset(self):
        self.epsilon_buffer = []

    def observe(self, epsilon: float, rng: np.random.Generator) -> float:
        """Delayed, noisy observation of ε."""
        self.epsilon_buffer.append(epsilon)
        if len(self.epsilon_buffer) <= self.delay_steps:
            # Not enough history yet; use current with extra noise
            obs = epsilon + rng.normal(0, self.profile.sigma_motor * 0.5)
        else:
            delayed = self.epsilon_buffer[-1 - self.delay_steps]
            obs_noise = self.profile.sigma_motor * 0.3
            obs = delayed + rng.normal(0, obs_noise)
        return max(obs, 1e-6)

    def control(self, epsilon_hat: float, rng: np.random.Generator) -> float:
        """Feedback control with signal-dependent motor noise.

        u = -K × (ε_hat - ε_target)
        Actual output includes multiplicative noise: u + σ_motor × |u| × ξ
        """
        error = epsilon_hat - self.profile.epsilon_target
        u_nominal = -self.profile.K * error
        # Signal-dependent noise
        noise = self.profile.sigma_motor * np.sqrt(abs(self.profile.K)) * rng.normal()
        return u_nominal + noise


# ---------------------------------------------------------------------------
# Track model
# ---------------------------------------------------------------------------

@dataclass
class Corner:
    index: int
    curvature: float        # κ_i — higher = tighter
    t_min: float            # minimum time through corner (s)
    penalty_coeff: float    # c_i — time penalty per unit ε

    def segment_time(self, epsilon: float) -> float:
        return self.t_min * (1.0 + self.penalty_coeff * epsilon)


class TrackModel:
    """A track composed of N corners with varying demands."""

    def __init__(self, seed: int = 42):
        rng = np.random.default_rng(seed)
        self.corners: List[Corner] = []
        # Generate a realistic 18-corner circuit
        corner_types = [
            ("slow",   6, 12.0, 30.0, 3.5, 5.0, 0.8, 1.5),
            ("medium", 7, 8.0,  14.0, 2.5, 4.0, 0.5, 1.0),
            ("fast",   5, 5.0,  9.0,  1.5, 3.0, 0.3, 0.7),
        ]
        idx = 0
        for label, n, kappa_lo, kappa_hi, t_lo, t_hi, c_lo, c_hi in corner_types:
            for _ in range(n):
                self.corners.append(Corner(
                    index=idx,
                    curvature=rng.uniform(kappa_lo, kappa_hi),
                    t_min=rng.uniform(t_lo, t_hi),
                    penalty_coeff=rng.uniform(c_lo, c_hi),
                ))
                idx += 1
        # Shuffle so corner types are interleaved
        rng.shuffle(self.corners)
        for i, c in enumerate(self.corners):
            c.index = i

    @property
    def n_corners(self) -> int:
        return len(self.corners)


# ---------------------------------------------------------------------------
# Simulator
# ---------------------------------------------------------------------------

class Simulator:
    """Euler-Maruyama integrator for the SDE near the bifurcation."""

    def __init__(
        self,
        tire: TireModel,
        driver: DriverModel,
        dt: float = 0.001,
        T_corner: float = 5.0,
        seed: int = 0,
    ):
        self.tire = tire
        self.driver = driver
        self.dt = dt
        self.T_corner = T_corner
        self.rng = np.random.default_rng(seed)

    def simulate_corner(
        self, corner: Corner, mu_drive: float = 0.0
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Simulate ε(t) through one corner.

        dε = (-κε² + μ_drive + g(u))dt + σ(ε)dW
        σ(ε) = σ_0 × √|K|
        """
        kappa = corner.curvature
        n_steps = int(self.T_corner / self.dt)
        t = np.linspace(0, self.T_corner, n_steps)
        eps = np.zeros(n_steps)
        eps[0] = self.driver.profile.epsilon_target + self.rng.normal(0, 0.005)
        eps[0] = max(eps[0], 1e-4)

        self.driver.reset()
        sigma_0 = self.driver.profile.sigma_motor

        sqrt_dt = np.sqrt(self.dt)

        for i in range(1, n_steps):
            e = eps[i - 1]
            # Driver observes and acts
            e_hat = self.driver.observe(e, self.rng)
            u = self.driver.control(e_hat, self.rng)

            # Deterministic drift
            drift = -kappa * e ** 2 + mu_drive + u

            # State-dependent diffusion
            diffusion = sigma_0 * np.sqrt(abs(self.driver.profile.K))

            dW = self.rng.normal() * sqrt_dt
            e_new = e + drift * self.dt + diffusion * dW

            # Reflecting boundary: ε must stay > 0 (cannot go past peak)
            # and ε < 1 (physical limit)
            eps[i] = np.clip(e_new, 1e-5, 1.0)

        return t, eps

    def simulate_lap(
        self, track: TrackModel, mu_drive: float = 0.0
    ) -> Dict:
        """Simulate a full lap, returning per-corner results."""
        results = {
            "corner_epsilons": [],
            "corner_mean_eps": [],
            "all_eps": [],
            "all_t": [],
            "corner_times": [],
        }
        t_offset = 0.0
        for corner in track.corners:
            t, eps = self.simulate_corner(corner, mu_drive)
            results["corner_epsilons"].append(eps)
            results["corner_mean_eps"].append(np.mean(eps))
            results["all_eps"].extend(eps.tolist())
            results["all_t"].extend((t + t_offset).tolist())
            seg_time = corner.segment_time(np.mean(eps))
            results["corner_times"].append(seg_time)
            t_offset += self.T_corner
        results["all_eps"] = np.array(results["all_eps"])
        results["all_t"] = np.array(results["all_t"])
        results["corner_mean_eps"] = np.array(results["corner_mean_eps"])
        return results


# ---------------------------------------------------------------------------
# Performance analyzer
# ---------------------------------------------------------------------------

class PerformanceAnalyzer:
    """Compute all performance metrics from simulation output."""

    def __init__(self, tire: TireModel):
        self.tire = tire

    def compute_metrics(self, results: Dict, kappa_mean: float) -> Dict:
        eps = results["all_eps"]
        eps_clean = eps[eps > 1e-5]
        if len(eps_clean) < 10:
            eps_clean = eps

        mean_eps = np.mean(eps_clean)
        std_eps = np.std(eps_clean)
        min_eps = np.percentile(eps_clean, 5)

        # DPI components
        proximity = 1.0 - mean_eps
        consistency = 1.0 / (1.0 + std_eps)

        # Recovery factor: fraction of time spent recovering from excursions
        threshold = mean_eps + 2.0 * std_eps
        excursion_frac = np.mean(eps_clean > threshold)
        recovery_factor = 1.0 - excursion_frac

        # Asymmetry factor based on skewness
        sk = float(stats.skew(eps_clean))
        asymmetry_factor = 1.0 / (1.0 + abs(sk) * 0.1)

        dpi = proximity * consistency * recovery_factor * asymmetry_factor

        # Lyapunov margin
        lyap_vals = -2.0 * np.sqrt(kappa_mean * np.maximum(eps_clean, 1e-12))
        lyap_margin = float(np.mean(lyap_vals))

        # Intermittency: laminar = below threshold, burst = above
        above = eps_clean > (mean_eps + 1.0 * std_eps)
        laminar_durations, burst_durations = self._run_lengths(~above, above)
        if len(burst_durations) > 0 and len(laminar_durations) > 0:
            intermittency_ratio = np.mean(burst_durations) / max(np.mean(laminar_durations), 1)
        else:
            intermittency_ratio = 0.0

        lap_time = sum(results["corner_times"])
        eta = min_eps / max(mean_eps, 1e-8)

        return {
            "mean_epsilon": mean_eps,
            "std_epsilon": std_eps,
            "min_epsilon_5pct": min_eps,
            "proximity": proximity,
            "consistency": consistency,
            "recovery_factor": recovery_factor,
            "asymmetry_factor": asymmetry_factor,
            "skewness": sk,
            "DPI": dpi,
            "lyapunov_margin": lyap_margin,
            "intermittency_ratio": intermittency_ratio,
            "lap_time": lap_time,
            "efficiency_ratio": eta,
            "laminar_durations": laminar_durations,
            "burst_durations": burst_durations,
            "eps_array": eps_clean,
        }

    @staticmethod
    def _run_lengths(laminar: np.ndarray, burst: np.ndarray):
        """Compute run lengths of laminar and burst phases."""
        lam_runs = []
        bur_runs = []
        count = 0
        in_burst = burst[0] if len(burst) > 0 else False
        for b in burst:
            if b == in_burst:
                count += 1
            else:
                if in_burst:
                    bur_runs.append(count)
                else:
                    lam_runs.append(count)
                count = 1
                in_burst = b
        if in_burst:
            bur_runs.append(count)
        else:
            lam_runs.append(count)
        return np.array(lam_runs), np.array(bur_runs)


# ---------------------------------------------------------------------------
# Learning simulation
# ---------------------------------------------------------------------------

def simulate_learning(
    tire: TireModel,
    track: TrackModel,
    n_laps: int = 500,
    seed: int = 99,
) -> Dict:
    """Simulate a driver improving over n_laps.

    Parameters evolve exponentially from novice-like to expert-like.
    """
    rng = np.random.default_rng(seed)
    analyzer = PerformanceAnalyzer(tire)

    # Learning trajectories (exponential decay toward expert values)
    tau_learn = n_laps / 4.0  # learning time constant

    eps_target_start, eps_target_end = 0.25, 0.025
    K_start, K_end = 2.5, 10.0
    delay_start, delay_end = 0.280, 0.155
    sigma_start, sigma_end = 0.09, 0.032

    history = {
        "lap": [], "DPI": [], "lap_time": [], "eta": [],
        "mean_eps": [], "epsilon_target": [], "K": [],
    }

    for lap in range(n_laps):
        alpha = 1.0 - np.exp(-lap / tau_learn)

        profile = DriverProfile(
            name="Learner",
            epsilon_target=eps_target_start + (eps_target_end - eps_target_start) * alpha,
            K=K_start + (K_end - K_start) * alpha,
            tau_delay=delay_start + (delay_end - delay_start) * alpha,
            sigma_motor=sigma_start + (sigma_end - sigma_start) * alpha,
            color="#3498db",
        )
        driver = DriverModel(profile, dt=0.002)
        sim = Simulator(tire, driver, dt=0.002, T_corner=2.0, seed=seed + lap)
        res = sim.simulate_lap(track, mu_drive=0.001)

        kappa_mean = np.mean([c.curvature for c in track.corners])
        metrics = analyzer.compute_metrics(res, kappa_mean)

        history["lap"].append(lap)
        history["DPI"].append(metrics["DPI"])
        history["lap_time"].append(metrics["lap_time"])
        history["eta"].append(metrics["efficiency_ratio"])
        history["mean_eps"].append(metrics["mean_epsilon"])
        history["epsilon_target"].append(profile.epsilon_target)
        history["K"].append(profile.K)

    # Convert to arrays
    for k in history:
        history[k] = np.array(history[k])

    return history


# ---------------------------------------------------------------------------
# Visualization helpers
# ---------------------------------------------------------------------------

def setup_style():
    plt.style.use("dark_background")
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.labelsize": 12,
        "figure.dpi": 150,
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.2,
    })


def savefig(fig, name: str):
    path = os.path.join(OUTPUT_DIR, name)
    fig.savefig(path)
    plt.close(fig)
    print(f"  Saved {name}")


# ---------------------------------------------------------------------------
# Individual plot functions
# ---------------------------------------------------------------------------

def plot_epsilon_trajectories(sim_results: Dict[str, Dict]):
    """a) Time series of ε(t) for each skill level."""
    fig, ax = plt.subplots(figsize=(12, 5))
    for name, data in sim_results.items():
        profile = data["profile"]
        t = data["results"]["all_t"]
        eps = data["results"]["all_eps"]
        # Subsample for cleaner plot
        step = max(1, len(t) // 8000)
        ax.plot(t[::step], eps[::step], label=profile.name,
                color=profile.color, alpha=0.8, linewidth=0.6)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("ε = 1 − ρ")
    ax.set_title("Tire Slip Margin Trajectories by Skill Level")
    ax.set_yscale("log")
    ax.set_ylim(1e-4, 1.0)
    ax.legend(loc="upper right", framealpha=0.7)
    ax.grid(True, alpha=0.2)
    savefig(fig, "epsilon_trajectories.png")


def plot_epsilon_distributions(sim_results: Dict[str, Dict]):
    """b) KDE of ε for each skill level."""
    fig, ax = plt.subplots(figsize=(10, 5))
    for name, data in sim_results.items():
        profile = data["profile"]
        eps = data["metrics"]["eps_array"]
        eps_log = np.log10(np.clip(eps, 1e-5, 1.0))
        try:
            kde = stats.gaussian_kde(eps_log, bw_method=0.15)
            x = np.linspace(-4, 0, 500)
            ax.fill_between(x, kde(x), alpha=0.3, color=profile.color)
            ax.plot(x, kde(x), color=profile.color, label=profile.name, linewidth=2)
        except Exception:
            ax.hist(eps_log, bins=60, density=True, alpha=0.4,
                    color=profile.color, label=profile.name)
    ax.set_xlabel("log₁₀(ε)")
    ax.set_ylabel("Density")
    ax.set_title("Distribution of Tire Slip Margin")
    ax.legend(framealpha=0.7)
    ax.grid(True, alpha=0.2)
    savefig(fig, "epsilon_distributions.png")


def plot_bifurcation_diagram(tire: TireModel, sim_results: Dict[str, Dict]):
    """c) Bifurcation diagram with driver operating regions."""
    fig, ax = plt.subplots(figsize=(10, 6))
    rho = np.linspace(0, 2.0, 500)
    _, F = tire.bifurcation_curve(rho)
    ax.plot(rho, F, color="white", linewidth=2, label="Tire force F(ρ)")

    # Mark the peak
    ax.axvline(x=1.0, color="gray", linestyle="--", alpha=0.5, label="Bifurcation (ρ=1)")

    # Stable branch (ρ < 1) and unstable (ρ > 1)
    stable = rho <= 1.0
    unstable = rho > 1.0
    ax.plot(rho[stable], F[stable], color="#2ecc71", linewidth=3, alpha=0.6)
    ax.plot(rho[unstable], F[unstable], color="#e74c3c", linewidth=3,
            alpha=0.6, linestyle="--")

    # Driver operating regions
    for name, data in sim_results.items():
        profile = data["profile"]
        mean_eps = data["metrics"]["mean_epsilon"]
        std_eps = data["metrics"]["std_epsilon"]
        rho_mean = 1.0 - mean_eps
        rho_lo = 1.0 - (mean_eps + 2 * std_eps)
        rho_hi = 1.0 - max(mean_eps - 2 * std_eps, 1e-4)
        f_mean = tire.force(np.array([rho_mean]))[0]
        ax.axvspan(rho_lo, rho_hi, alpha=0.15, color=profile.color)
        ax.plot(rho_mean, f_mean, "o", color=profile.color, markersize=10,
                label=f"{profile.name} (ε≈{mean_eps:.3f})", zorder=5)

    ax.set_xlabel("Slip ratio ρ")
    ax.set_ylabel("Normalised force F(ρ)")
    ax.set_title("Tire Force Bifurcation Diagram")
    ax.set_xlim(0.4, 1.5)
    ax.legend(loc="lower left", framealpha=0.7)
    ax.grid(True, alpha=0.2)
    savefig(fig, "bifurcation_diagram.png")


def plot_dpi_components(sim_results: Dict[str, Dict]):
    """d) Bar chart of DPI components."""
    components = ["proximity", "consistency", "recovery_factor", "asymmetry_factor", "DPI"]
    labels_short = ["Proximity", "Consistency", "Recovery", "Asymmetry", "DPI"]

    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(components))
    width = 0.25

    for i, (name, data) in enumerate(sim_results.items()):
        profile = data["profile"]
        vals = [data["metrics"][c] for c in components]
        ax.bar(x + i * width, vals, width, label=profile.name,
               color=profile.color, alpha=0.85, edgecolor="white", linewidth=0.5)

    ax.set_xticks(x + width)
    ax.set_xticklabels(labels_short)
    ax.set_ylabel("Value")
    ax.set_title("Driver Performance Index — Component Breakdown")
    ax.legend(framealpha=0.7)
    ax.grid(True, alpha=0.15, axis="y")
    ax.set_ylim(0, 1.1)
    savefig(fig, "dpi_components.png")


def plot_learning_curve(history: Dict):
    """e) DPI and lap time vs lap number."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    laps = history["lap"]
    # Smooth with rolling average
    window = 15
    dpi_smooth = np.convolve(history["DPI"], np.ones(window) / window, mode="valid")
    lt_smooth = np.convolve(history["lap_time"], np.ones(window) / window, mode="valid")
    laps_smooth = laps[:len(dpi_smooth)]

    ax1.plot(laps, history["DPI"], alpha=0.15, color="#3498db", linewidth=0.5)
    ax1.plot(laps_smooth, dpi_smooth, color="#3498db", linewidth=2, label="DPI (smoothed)")
    ax1.set_ylabel("DPI")
    ax1.set_title("Learning Curve — 500 Laps")
    ax1.legend(framealpha=0.7)
    ax1.grid(True, alpha=0.2)

    ax2.plot(laps, history["lap_time"], alpha=0.15, color="#e67e22", linewidth=0.5)
    ax2.plot(laps_smooth, lt_smooth, color="#e67e22", linewidth=2, label="Lap time (smoothed)")
    ax2.set_xlabel("Lap number")
    ax2.set_ylabel("Lap time (s)")
    ax2.legend(framealpha=0.7)
    ax2.grid(True, alpha=0.2)

    fig.tight_layout()
    savefig(fig, "learning_curve.png")


def plot_phase_portrait(sim_results: Dict[str, Dict]):
    """f) ε vs dε/dt phase portrait."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    for ax, (name, data) in zip(axes, sim_results.items()):
        profile = data["profile"]
        eps = data["results"]["all_eps"]
        # Compute numerical derivative
        dt = data["results"]["all_t"][1] - data["results"]["all_t"][0]
        deps = np.diff(eps) / dt
        eps_mid = eps[:-1]

        # Subsample for scatter
        step = max(1, len(eps_mid) // 5000)
        ax.scatter(eps_mid[::step], deps[::step], s=0.3, alpha=0.4,
                   color=profile.color, rasterized=True)
        ax.set_xlabel("ε")
        ax.set_ylabel("dε/dt")
        ax.set_title(profile.name)
        ax.grid(True, alpha=0.2)
        ax.set_xlim(0, min(0.6, np.percentile(eps_mid, 99.5) * 1.5))
        ylim = np.percentile(np.abs(deps[::step]), 99) * 1.2
        ax.set_ylim(-ylim, ylim)

    fig.suptitle("Phase Portraits", y=1.02)
    fig.tight_layout()
    savefig(fig, "phase_portrait.png")


def plot_lyapunov_landscape(tire: TireModel, sim_results: Dict[str, Dict]):
    """g) Lyapunov exponent λ(ε) with operating regions shaded."""
    fig, ax = plt.subplots(figsize=(10, 5))
    eps_range = np.linspace(1e-4, 0.5, 500)
    lyap = -2.0 * np.sqrt(tire.kappa * eps_range)

    ax.plot(eps_range, lyap, color="white", linewidth=2, label="λ(ε) = −2√(κε)")
    ax.axhline(0, color="gray", linestyle="--", alpha=0.5)

    for name, data in sim_results.items():
        profile = data["profile"]
        m = data["metrics"]["mean_epsilon"]
        s = data["metrics"]["std_epsilon"]
        lo = max(m - 2 * s, 1e-4)
        hi = m + 2 * s
        ax.axvspan(lo, hi, alpha=0.2, color=profile.color, label=f"{profile.name}")
        # Mark mean
        lam_mean = -2.0 * np.sqrt(tire.kappa * m)
        ax.plot(m, lam_mean, "o", color=profile.color, markersize=8, zorder=5)

    ax.set_xlabel("ε")
    ax.set_ylabel("Lyapunov exponent λ")
    ax.set_title("Stability Landscape — Lyapunov Exponent vs. Slip Margin")
    ax.legend(framealpha=0.7)
    ax.grid(True, alpha=0.2)
    savefig(fig, "lyapunov_landscape.png")


def plot_intermittency_stats(sim_results: Dict[str, Dict]):
    """h) Distribution of laminar phase durations."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    for ax, (name, data) in zip(axes, sim_results.items()):
        profile = data["profile"]
        lam = data["metrics"]["laminar_durations"]
        if len(lam) > 5:
            lam = lam[lam > 0]
            bins = np.logspace(np.log10(max(1, lam.min())),
                               np.log10(lam.max() + 1), 40)
            ax.hist(lam, bins=bins, density=True, alpha=0.7,
                    color=profile.color, edgecolor="white", linewidth=0.3)
            ax.set_xscale("log")
            ax.set_yscale("log")
        ax.set_xlabel("Laminar duration (steps)")
        ax.set_ylabel("Density")
        ax.set_title(f"{profile.name}")
        ax.grid(True, alpha=0.2)

    fig.suptitle("Intermittency — Laminar Phase Distributions", y=1.02)
    fig.tight_layout()
    savefig(fig, "intermittency_stats.png")


def plot_corner_performance(sim_results: Dict[str, Dict], track: TrackModel):
    """i) ε_i for each corner comparing driver levels."""
    fig, ax = plt.subplots(figsize=(12, 5))
    corners_x = np.arange(track.n_corners)

    for name, data in sim_results.items():
        profile = data["profile"]
        mean_eps = data["results"]["corner_mean_eps"]
        ax.plot(corners_x, mean_eps, "o-", color=profile.color,
                label=profile.name, alpha=0.85, markersize=5, linewidth=1.5)

    # Shade by corner curvature
    curvatures = np.array([c.curvature for c in track.corners])
    curv_norm = (curvatures - curvatures.min()) / (curvatures.max() - curvatures.min() + 1e-8)
    for i, cn in enumerate(curv_norm):
        ax.axvspan(i - 0.4, i + 0.4, alpha=cn * 0.08, color="white")

    ax.set_xlabel("Corner index")
    ax.set_ylabel("Mean ε")
    ax.set_title("Corner-by-Corner Performance")
    ax.legend(framealpha=0.7)
    ax.grid(True, alpha=0.2)
    ax.set_xticks(corners_x)
    savefig(fig, "corner_performance.png")


def plot_performance_efficiency(history: Dict):
    """j) η vs lap number during learning."""
    fig, ax = plt.subplots(figsize=(10, 5))
    laps = history["lap"]
    window = 15
    eta_smooth = np.convolve(history["eta"], np.ones(window) / window, mode="valid")
    laps_s = laps[:len(eta_smooth)]

    ax.plot(laps, history["eta"], alpha=0.15, color="#9b59b6", linewidth=0.5)
    ax.plot(laps_s, eta_smooth, color="#9b59b6", linewidth=2, label="η (smoothed)")
    ax.set_xlabel("Lap number")
    ax.set_ylabel("Efficiency ratio η = ε_min / ⟨ε⟩")
    ax.set_title("Performance Efficiency Over Learning")
    ax.legend(framealpha=0.7)
    ax.grid(True, alpha=0.2)
    savefig(fig, "performance_efficiency.png")


# ---------------------------------------------------------------------------
# Summary table
# ---------------------------------------------------------------------------

def print_summary(sim_results: Dict[str, Dict]):
    header = (
        f"{'Metric':<25s} "
        + "  ".join(f"{data['profile'].name:>14s}" for data in sim_results.values())
    )
    sep = "─" * len(header)
    print(f"\n{sep}")
    print("  DRIVER PERFORMANCE SUMMARY")
    print(sep)
    print(header)
    print(sep)

    rows = [
        ("⟨ε⟩", "mean_epsilon", ".4f"),
        ("σ_ε", "std_epsilon", ".4f"),
        ("Proximity", "proximity", ".3f"),
        ("Consistency", "consistency", ".3f"),
        ("Recovery factor", "recovery_factor", ".3f"),
        ("Asymmetry factor", "asymmetry_factor", ".3f"),
        ("Skewness", "skewness", ".3f"),
        ("DPI", "DPI", ".4f"),
        ("Lyapunov margin", "lyapunov_margin", ".3f"),
        ("Intermittency ratio", "intermittency_ratio", ".4f"),
        ("Lap time (s)", "lap_time", ".2f"),
        ("Efficiency eta", "efficiency_ratio", ".3f"),
    ]

    for label, key, fmt in rows:
        vals = []
        for data in sim_results.values():
            v = data["metrics"][key]
            vals.append(f"{v:>14{fmt}}")
        print(f"  {label:<23s} {'  '.join(vals)}")

    print(sep)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  TIRE FORCE BIFURCATION SIMULATION")
    print("  Saddle-node normal form with signal-dependent noise")
    print("=" * 60)

    setup_style()

    tire = TireModel(kappa=15.0)
    track = TrackModel(seed=42)
    analyzer = PerformanceAnalyzer(tire)
    kappa_mean = np.mean([c.curvature for c in track.corners])

    sim_results = {}

    print("\n[1] Running skill-level simulations...")
    for profile in ALL_PROFILES:
        print(f"    Simulating {profile.name}...")
        driver = DriverModel(profile, dt=0.001)
        sim = Simulator(tire, driver, dt=0.001, T_corner=5.0,
                        seed=hash(profile.name) % 2**31)
        results = sim.simulate_lap(track, mu_drive=0.001)
        metrics = analyzer.compute_metrics(results, kappa_mean)
        sim_results[profile.name] = {
            "profile": profile,
            "results": results,
            "metrics": metrics,
        }

    print("\n[2] Computing summary statistics...")
    print_summary(sim_results)

    print("\n[3] Generating plots...")
    plot_epsilon_trajectories(sim_results)
    plot_epsilon_distributions(sim_results)
    plot_bifurcation_diagram(tire, sim_results)
    plot_dpi_components(sim_results)
    plot_phase_portrait(sim_results)
    plot_lyapunov_landscape(tire, sim_results)
    plot_intermittency_stats(sim_results)
    plot_corner_performance(sim_results, track)

    print("\n[4] Running learning simulation (500 laps)...")
    history = simulate_learning(tire, track, n_laps=500, seed=99)
    plot_learning_curve(history)
    plot_performance_efficiency(history)

    print("\n[5] Learning summary:")
    print(f"    Initial DPI:  {history['DPI'][0]:.4f}")
    print(f"    Final DPI:    {np.mean(history['DPI'][-20:]):.4f}")
    print(f"    Initial lap:  {history['lap_time'][0]:.2f} s")
    print(f"    Final lap:    {np.mean(history['lap_time'][-20:]):.2f} s")
    print(f"    Initial eta:  {history['eta'][0]:.3f}")
    print(f"    Final eta:    {np.mean(history['eta'][-20:]):.3f}")

    print(f"\nAll plots saved to: {OUTPUT_DIR}/")
    print("Done.")


if __name__ == "__main__":
    main()
