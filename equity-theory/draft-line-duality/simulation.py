"""
Slipstream Passing Equity at the Hairpin
=========================================
Core simulation: point-mass vehicle dynamics with aerodynamic drag,
slipstream modeling, braking dynamics, hairpin geometry, racing line
optimization, equity analysis, and game-theoretic framework.

Research March 9 — racing-explorations series
"""

import numpy as np
from dataclasses import dataclass, field
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyArrowPatch
from matplotlib.gridspec import GridSpec
from pathlib import Path
import warnings

OUTPUT_DIR = Path(__file__).parent
FIGURE_DPI = 200

# ─────────────────────────────────────────────────────
# Data classes for parameters
# ─────────────────────────────────────────────────────

@dataclass
class CarParams:
    """Point-mass vehicle parameters."""
    mass: float = 800.0           # kg
    frontal_area: float = 1.5     # m^2
    drag_coeff: float = 1.0       # C_D (includes downforce effects)
    tire_mu: float = 1.5          # peak friction coefficient
    max_power: float = 750e3      # W (engine power)
    brake_force_mult: float = 1.0 # fraction of friction-limited braking

    @property
    def max_brake_decel(self) -> float:
        """Maximum braking deceleration (m/s^2)."""
        return self.tire_mu * 9.81 * self.brake_force_mult

    @property
    def max_brake_force(self) -> float:
        """Maximum braking force (N)."""
        return self.mass * self.max_brake_decel


@dataclass
class SlipstreamParams:
    """Aerodynamic slipstream/draft model."""
    eta_0: float = 0.35           # peak drag reduction fraction
    d_follow: float = 5.0         # following distance (m)
    d_char: float = 8.0           # characteristic decay length (m)

    @property
    def eta(self) -> float:
        """Effective drag reduction at following distance."""
        return self.eta_0 * np.exp(-self.d_follow / self.d_char)


@dataclass
class HairpinParams:
    """Hairpin corner geometry."""
    radius: float = 25.0          # geometric center-line radius (m)
    angle: float = np.pi          # turn angle (radians); pi = 180-degree hairpin
    track_width: float = 12.0     # total track width (m)


@dataclass
class TrackParams:
    """Full track segment: straight + hairpin + exit straight."""
    straight_length: float = 600.0    # approach straight (m)
    exit_length: float = 200.0        # exit straight for speed comparison (m)
    hairpin: HairpinParams = field(default_factory=HairpinParams)


# ─────────────────────────────────────────────────────
# Air density constant
# ─────────────────────────────────────────────────────
RHO_AIR = 1.225  # kg/m^3


# ─────────────────────────────────────────────────────
# Braking dynamics
# ─────────────────────────────────────────────────────

class BrakingModel:
    """Braking from speed v0 to vf with constant brake force + aero drag."""

    def __init__(self, car: CarParams, drag_coeff_eff: float = None):
        self.car = car
        self.C_D = drag_coeff_eff if drag_coeff_eff is not None else car.drag_coeff

    @property
    def k(self) -> float:
        """Aerodynamic drag constant: F_drag = k * v^2."""
        return 0.5 * RHO_AIR * self.C_D * self.car.frontal_area

    def deceleration(self, v: float) -> float:
        """Total deceleration at speed v (positive value)."""
        return self.car.max_brake_decel + self.k * v**2 / self.car.mass

    def braking_distance_numerical(self, v0: float, vf: float, n_points: int = 2000) -> tuple:
        """
        Numerically integrate braking from v0 to vf.
        Returns (distances, speeds, times) arrays.
        """
        if v0 <= vf:
            return np.array([0.0]), np.array([v0]), np.array([0.0])

        def rhs(t, state):
            s, v = state
            if v <= vf:
                return [0.0, 0.0]
            a = self.deceleration(v)
            return [v, -a]

        def event_stop(t, state):
            return state[1] - vf
        event_stop.terminal = True

        sol = solve_ivp(rhs, [0, 100], [0.0, v0], events=event_stop,
                        max_step=0.01, dense_output=True)
        return sol.y[0], sol.y[1], sol.t

    def braking_distance_analytical(self, v0: float, vf: float) -> float:
        """
        Analytical braking distance.
        m*v*dv / (F_b + k*v^2) integrated from vf to v0.
        s = (m / 2k) * ln((F_b + k*v0^2) / (F_b + k*vf^2))
        """
        F_b = self.car.max_brake_force
        k = self.k
        if k < 1e-10:
            # No aero: s = m(v0^2 - vf^2) / (2*F_b)
            return self.car.mass * (v0**2 - vf**2) / (2 * F_b)
        return (self.car.mass / (2 * k)) * np.log((F_b + k * v0**2) / (F_b + k * vf**2))

    def braking_time_analytical(self, v0: float, vf: float) -> float:
        """
        Analytical braking time.
        dt = m * dv / (F_b + k*v^2) integrated from vf to v0.
        t = (m / sqrt(F_b * k)) * [arctan(v0 * sqrt(k/F_b)) - arctan(vf * sqrt(k/F_b))]
        """
        F_b = self.car.max_brake_force
        k = self.k
        if k < 1e-10:
            return self.car.mass * (v0 - vf) / F_b
        sqrt_ratio = np.sqrt(k / F_b)
        return (self.car.mass / np.sqrt(F_b * k)) * (
            np.arctan(v0 * sqrt_ratio) - np.arctan(vf * sqrt_ratio)
        )


# ─────────────────────────────────────────────────────
# Straight-line acceleration with drag
# ─────────────────────────────────────────────────────

class StraightAccelModel:
    """Acceleration along a straight with power-limited drive and aero drag."""

    def __init__(self, car: CarParams, drag_reduction: float = 0.0):
        """
        drag_reduction: fraction of drag removed (0 = full drag, 0.35 = 35% less drag).
        """
        self.car = car
        self.C_D_eff = car.drag_coeff * (1.0 - drag_reduction)

    @property
    def k(self) -> float:
        return 0.5 * RHO_AIR * self.C_D_eff * self.car.frontal_area

    def terminal_velocity(self) -> float:
        """Speed where power = drag: P = k * v^3 => v = (P/k)^(1/3)."""
        return (self.car.max_power / self.k) ** (1.0 / 3.0)

    def simulate_straight(self, v0: float, length: float, dt: float = 0.001) -> dict:
        """
        Simulate acceleration along a straight of given length.
        Returns dict with arrays: distance, speed, time.
        """
        distances = [0.0]
        speeds = [v0]
        times = [0.0]
        v = v0
        s = 0.0
        t = 0.0

        v_term = self.terminal_velocity()

        while s < length:
            # Drive force: min of power-limited and friction-limited
            if v > 1.0:
                F_drive = min(self.car.max_power / v, self.car.tire_mu * self.car.mass * 9.81)
            else:
                F_drive = self.car.tire_mu * self.car.mass * 9.81
            F_drag = self.k * v**2
            a = (F_drive - F_drag) / self.car.mass
            a = max(a, 0.0)  # can't decelerate under power

            v_new = v + a * dt
            v_new = min(v_new, v_term * 1.001)
            ds = 0.5 * (v + v_new) * dt
            s += ds
            t += dt
            v = v_new

            distances.append(s)
            speeds.append(v)
            times.append(t)

        return {
            'distance': np.array(distances),
            'speed': np.array(speeds),
            'time': np.array(times),
            'final_speed': v,
            'total_time': t,
        }


# ─────────────────────────────────────────────────────
# Racing line geometry through a hairpin
# ─────────────────────────────────────────────────────

class RacingLineModel:
    """
    Compute effective radii for optimal and suboptimal racing lines
    through a constant-radius hairpin.
    """

    def __init__(self, hairpin: HairpinParams):
        self.hp = hairpin

    def optimal_radius(self) -> float:
        """
        Optimal racing line effective radius through the hairpin.
        For a constant-radius corner of geometric radius R, track width W,
        and turn angle theta, the optimal line uses the full track width
        to maximize the effective radius:

        R_opt = R + W/2 * (1 / (1 - cos(theta/2)))  [approximate for hairpin]

        For a 180-degree hairpin (theta=pi):
            R_opt = R + W  (use full width: enter outside, clip inside apex, exit outside)

        More precisely, for a circular arc of angle theta, the optimal line
        that starts and ends at the outer edge and touches the inner edge at apex:
            R_opt = (R + W/2) / cos(theta/4)  [Beckman approximation]

        We use the geometric late-apex optimal line formula.
        """
        R = self.hp.radius
        W = self.hp.track_width
        theta = self.hp.angle

        # Inner and outer wall radii
        R_inner = R - W / 2
        R_outer = R + W / 2

        # Optimal line: enters from outside, clips inner apex, exits outside
        # The effective radius of this arc is larger than the geometric radius.
        # For a hairpin (theta ~ pi), a good approximation:
        # The car traces an arc that spans from the outer wall at entry,
        # to the inner wall at apex, and back to outer wall at exit.
        # Effective radius ≈ R_outer + (R_outer - R_inner) * geometric_factor
        #
        # Classic result for constant-radius turn:
        # R_eff = R_inner + W * (1 + 1/sin(theta/2)) / 2  [for theta > 0]
        #
        # Simplified: use the well-known result that the optimal line through
        # a hairpin of radius R with track width W has effective radius:
        if theta < 0.01:
            return R_outer

        # The apex-clipping line: the driver traces a circular arc of radius R_eff
        # that is tangent to the outer wall at entry/exit and tangent to the inner wall
        # at the apex. Geometry gives:
        # R_eff * (1 - cos(theta/2)) = W
        # => R_eff = W / (1 - cos(theta/2))
        R_eff_geom = W / (1.0 - np.cos(theta / 2.0))

        # But this can't be less than the outer radius
        return max(R_eff_geom, R_outer)

    def suboptimal_radius(self, line_offset_fraction: float = 0.0) -> float:
        """
        Radius for the overtaking car's line.

        line_offset_fraction: 0.0 = car is on the optimal line (impossible if leader is there)
                              1.0 = car is on the tightest possible inside line

        When the leader holds the optimal (inside-apex) line, the overtaking car
        must go around the outside, giving a different effective radius.

        For the outside line (going around the outside of the leader):
        The effective radius is actually LARGER geometrically, but the car must
        travel a longer arc length. However, the key disadvantage is that the
        car cannot clip the apex and must maintain a wider radius throughout,
        meaning it travels MORE distance at a LOWER speed (because it enters
        from outside and can't tighten the line).

        Actually, let's reconsider: the outside line through a hairpin has a
        LARGER radius (wider arc), which means HIGHER cornering speed but
        MORE distance to cover. The inside line has a SMALLER radius but
        LESS distance. The interplay determines which is faster.

        For our overtaking scenario: the overtaking car dives to the INSIDE
        (that's what late braking enables), while the leader is on the
        optimal line (which clips the inside apex).

        If the overtaker dives inside, they're on a TIGHTER line than optimal:
        smaller effective radius, shorter distance, but lower speed.
        """
        R = self.hp.radius
        W = self.hp.track_width
        theta = self.hp.angle
        R_opt = self.optimal_radius()

        # The overtaker dives inside. They're forced to a tighter radius
        # than optimal because they brake later and turn in from a compromised
        # position. Their effective radius interpolates between R_opt and R_inner.
        R_inner = R - W / 2
        R_tight = R_inner + W * 0.2  # aggressive inside line, ~20% from inner wall

        # The offset fraction controls how much tighter than optimal
        R_eff = R_opt - line_offset_fraction * (R_opt - R_tight)
        return max(R_eff, R_inner + 0.5)  # can't be inside the track

    def arc_length(self, R_eff: float) -> float:
        """Arc length for a given effective radius through the turn angle."""
        return R_eff * self.hp.angle

    def cornering_speed(self, R_eff: float, mu: float) -> float:
        """Friction-limited cornering speed for a given radius."""
        return np.sqrt(mu * 9.81 * R_eff)

    def corner_time(self, R_eff: float, mu: float) -> float:
        """
        Time to traverse the corner at friction-limited speed.
        T = arc_length / v_corner = R*theta / sqrt(mu*g*R) = theta * sqrt(R / (mu*g))
        """
        v = self.cornering_speed(R_eff, mu)
        s = self.arc_length(R_eff)
        return s / v

    def get_racing_line_coords(self, R_eff: float, n_points: int = 100) -> tuple:
        """
        Get (x, y) coordinates of a racing line through the hairpin.
        The hairpin center is at the origin, opening to the right.
        """
        # The car traces an arc of radius R_eff
        # For the optimal line: starts at angle -theta/2, ends at +theta/2
        # centered on a circle whose center is offset from the track center
        theta = self.hp.angle
        angles = np.linspace(-theta/2, theta/2, n_points)

        # Simple representation: arc centered at origin
        x = R_eff * np.cos(angles)
        y = R_eff * np.sin(angles)
        return x, y


# ─────────────────────────────────────────────────────
# Complete passing scenario
# ─────────────────────────────────────────────────────

class PassingScenario:
    """
    Full simulation of a slipstream pass attempt at a hairpin.

    Phases:
    1. Approach straight (both cars accelerating, trailer in slipstream)
    2. Braking zone (both cars braking, trailer from higher speed)
    3. Corner traversal (leader on optimal line, trailer on inside dive)
    4. Exit acceleration (both cars accelerating out of corner)

    Returns total time for each car from start of braking to end of exit straight.
    """

    def __init__(self, car: CarParams, slipstream: SlipstreamParams,
                 track: TrackParams, line_offset: float = 0.7):
        self.car = car
        self.slip = slipstream
        self.track = track
        self.line_offset = line_offset  # how compromised the overtaker's line is

        self.racing_line = RacingLineModel(track.hairpin)
        self.R_opt = self.racing_line.optimal_radius()
        self.R_sub = self.racing_line.suboptimal_radius(line_offset)

    def compute_approach_speeds(self, v_initial: float = 80.0) -> tuple:
        """
        Compute speeds at end of approach straight for leader and trailer.
        Returns (v_leader, v_trailer).
        """
        # Leader: full drag
        leader_accel = StraightAccelModel(self.car, drag_reduction=0.0)
        leader_result = leader_accel.simulate_straight(v_initial, self.track.straight_length)

        # Trailer: reduced drag from slipstream
        eta = self.slip.eta
        trailer_accel = StraightAccelModel(self.car, drag_reduction=eta)
        trailer_result = trailer_accel.simulate_straight(v_initial, self.track.straight_length)

        return leader_result['final_speed'], trailer_result['final_speed']

    def compute_cornering_speeds(self) -> tuple:
        """
        Friction-limited cornering speeds for leader (optimal) and trailer (suboptimal).
        """
        v_leader = self.racing_line.cornering_speed(self.R_opt, self.car.tire_mu)
        v_trailer = self.racing_line.cornering_speed(self.R_sub, self.car.tire_mu)
        return v_leader, v_trailer

    def run(self, v_initial: float = 80.0) -> dict:
        """
        Run the complete passing scenario.
        Returns detailed results for both cars.
        """
        # Phase 1: Approach straight
        v_lead_straight, v_trail_straight = self.compute_approach_speeds(v_initial)

        # Phase 2: Target cornering speeds
        v_lead_corner, v_trail_corner = self.compute_cornering_speeds()

        # Phase 3: Braking
        # Leader brakes from approach speed to their cornering speed
        leader_brake = BrakingModel(self.car)
        t_brake_lead = leader_brake.braking_time_analytical(v_lead_straight, v_lead_corner)
        s_brake_lead = leader_brake.braking_distance_analytical(v_lead_straight, v_lead_corner)

        # Trailer brakes from higher speed to their (lower) cornering speed
        # Note: trailer has full drag during braking (slipstream effect ends when pulling alongside)
        trailer_brake = BrakingModel(self.car)
        t_brake_trail = trailer_brake.braking_time_analytical(v_trail_straight, v_trail_corner)
        s_brake_trail = trailer_brake.braking_distance_analytical(v_trail_straight, v_trail_corner)

        # Phase 4: Corner traversal
        t_corner_lead = self.racing_line.corner_time(self.R_opt, self.car.tire_mu)
        t_corner_trail = self.racing_line.corner_time(self.R_sub, self.car.tire_mu)

        # Phase 5: Exit acceleration
        leader_exit = StraightAccelModel(self.car)
        trailer_exit = StraightAccelModel(self.car)

        exit_lead = leader_exit.simulate_straight(v_lead_corner, self.track.exit_length)
        exit_trail = trailer_exit.simulate_straight(v_trail_corner, self.track.exit_length)

        t_exit_lead = exit_lead['total_time']
        t_exit_trail = exit_trail['total_time']

        # Totals (from start of braking zone to end of exit straight)
        T_lead = t_brake_lead + t_corner_lead + t_exit_lead
        T_trail = t_brake_trail + t_corner_trail + t_exit_trail

        # Equity ratio: >1 favors trailer, <1 favors leader
        equity = T_lead / T_trail if T_trail > 0 else float('inf')

        return {
            # Approach
            'v_lead_straight': v_lead_straight,
            'v_trail_straight': v_trail_straight,
            'delta_v_straight': v_trail_straight - v_lead_straight,
            # Braking
            't_brake_lead': t_brake_lead,
            't_brake_trail': t_brake_trail,
            's_brake_lead': s_brake_lead,
            's_brake_trail': s_brake_trail,
            # Cornering
            'v_lead_corner': v_lead_corner,
            'v_trail_corner': v_trail_corner,
            'R_opt': self.R_opt,
            'R_sub': self.R_sub,
            't_corner_lead': t_corner_lead,
            't_corner_trail': t_corner_trail,
            # Exit
            't_exit_lead': t_exit_lead,
            't_exit_trail': t_exit_trail,
            'v_exit_lead': exit_lead['final_speed'],
            'v_exit_trail': exit_trail['final_speed'],
            # Totals
            'T_lead': T_lead,
            'T_trail': T_trail,
            'equity_ratio': equity,
            # Advantage decomposition
            'braking_advantage': t_brake_lead - t_brake_trail,
            'corner_advantage': t_corner_lead - t_corner_trail,
            'exit_advantage': t_exit_lead - t_exit_trail,
        }


# ─────────────────────────────────────────────────────
# Equity analyzer: parameter sweeps and root-finding
# ─────────────────────────────────────────────────────

class EquityAnalyzer:
    """Analyze equity across parameter space."""

    def __init__(self, car: CarParams = None):
        self.car = car or CarParams()

    def equity_vs_params(self, eta_range: np.ndarray, L_range: np.ndarray,
                         hairpin: HairpinParams = None,
                         line_offset: float = 0.7) -> np.ndarray:
        """
        Compute equity ratio over a 2D grid of (slipstream strength, straight length).
        Returns 2D array of equity ratios.
        """
        hairpin = hairpin or HairpinParams()
        equity_grid = np.zeros((len(eta_range), len(L_range)))

        for i, eta in enumerate(eta_range):
            for j, L in enumerate(L_range):
                slip = SlipstreamParams(eta_0=eta)
                track = TrackParams(straight_length=L, hairpin=hairpin)
                scenario = PassingScenario(self.car, slip, track, line_offset)
                result = scenario.run()
                equity_grid[i, j] = result['equity_ratio']

        return equity_grid

    def find_equity_eta(self, straight_length: float, hairpin: HairpinParams = None,
                        line_offset: float = 0.7,
                        eta_bounds: tuple = (0.01, 0.95)) -> float:
        """
        Find the slipstream strength eta* at which equity ratio = 1
        for a given straight length and hairpin.
        """
        hairpin = hairpin or HairpinParams()

        def objective(eta):
            slip = SlipstreamParams(eta_0=eta)
            track = TrackParams(straight_length=straight_length, hairpin=hairpin)
            scenario = PassingScenario(self.car, slip, track, line_offset)
            result = scenario.run()
            return result['equity_ratio'] - 1.0

        # Check if root exists in bounds
        try:
            f_lo = objective(eta_bounds[0])
            f_hi = objective(eta_bounds[1])
            if f_lo * f_hi > 0:
                return np.nan  # no root in this range
            return brentq(objective, eta_bounds[0], eta_bounds[1], xtol=1e-6)
        except ValueError:
            return np.nan

    def find_equity_length(self, eta_0: float, hairpin: HairpinParams = None,
                           line_offset: float = 0.7,
                           L_bounds: tuple = (50, 2000)) -> float:
        """
        Find the critical straight length L* at which equity ratio = 1
        for a given slipstream strength and hairpin.
        """
        hairpin = hairpin or HairpinParams()

        def objective(L):
            slip = SlipstreamParams(eta_0=eta_0)
            track = TrackParams(straight_length=L, hairpin=hairpin)
            scenario = PassingScenario(self.car, slip, track, line_offset)
            result = scenario.run()
            return result['equity_ratio'] - 1.0

        try:
            f_lo = objective(L_bounds[0])
            f_hi = objective(L_bounds[1])
            if f_lo * f_hi > 0:
                return np.nan
            return brentq(objective, L_bounds[0], L_bounds[1], xtol=1.0)
        except ValueError:
            return np.nan

    def sensitivity_analysis(self, base_params: dict = None) -> dict:
        """
        One-at-a-time sensitivity of equity ratio to each parameter.
        Returns dict mapping parameter name to (values, equity_ratios) arrays.
        """
        base = {
            'eta_0': 0.35,
            'straight_length': 600.0,
            'radius': 25.0,
            'track_width': 12.0,
            'angle': np.pi,
            'tire_mu': 1.5,
            'drag_coeff': 1.0,
            'mass': 800.0,
            'line_offset': 0.7,
        }
        if base_params:
            base.update(base_params)

        param_ranges = {
            'eta_0': np.linspace(0.1, 0.5, 40),
            'straight_length': np.linspace(100, 1200, 40),
            'radius': np.linspace(10, 50, 40),
            'track_width': np.linspace(8, 16, 40),
            'angle': np.linspace(np.pi/2, np.pi, 40),
            'tire_mu': np.linspace(1.0, 2.0, 40),
            'drag_coeff': np.linspace(0.5, 1.5, 40),
            'mass': np.linspace(600, 1000, 40),
            'line_offset': np.linspace(0.3, 1.0, 40),
        }

        results = {}
        for param_name, values in param_ranges.items():
            equities = []
            for val in values:
                p = base.copy()
                p[param_name] = val
                car = CarParams(mass=p['mass'], drag_coeff=p['drag_coeff'],
                                tire_mu=p['tire_mu'])
                slip = SlipstreamParams(eta_0=p['eta_0'])
                hairpin = HairpinParams(radius=p['radius'],
                                        track_width=p['track_width'],
                                        angle=p['angle'])
                track = TrackParams(straight_length=p['straight_length'],
                                    hairpin=hairpin)
                scenario = PassingScenario(car, slip, track, p['line_offset'])
                res = scenario.run()
                equities.append(res['equity_ratio'])
            results[param_name] = (values, np.array(equities))

        return results


# ─────────────────────────────────────────────────────
# Monte Carlo equity distribution
# ─────────────────────────────────────────────────────

def monte_carlo_equity(n_samples: int = 2000, seed: int = 42) -> dict:
    """
    Monte Carlo sampling of equity ratio across realistic parameter distributions.

    Samples from:
        eta_0 ~ Normal(0.35, 0.07), clipped to [0.10, 0.55]
        L     ~ Uniform(300, 1200) meters
        R     ~ Uniform(15, 45) meters
        W     ~ Uniform(10, 15) meters
        mu    ~ Normal(1.5, 0.2), clipped to [1.0, 2.0]
        lambda (line_offset) ~ Uniform(0.5, 0.9)

    Returns dict with summary statistics and full equity ratio array.
    """
    rng = np.random.default_rng(seed)

    # Sample parameter distributions
    eta_samples = np.clip(rng.normal(0.35, 0.07, n_samples), 0.10, 0.55)
    L_samples = rng.uniform(300, 1200, n_samples)
    R_samples = rng.uniform(15, 45, n_samples)
    W_samples = rng.uniform(10, 15, n_samples)
    mu_samples = np.clip(rng.normal(1.5, 0.2, n_samples), 1.0, 2.0)
    lambda_samples = rng.uniform(0.5, 0.9, n_samples)

    equity_ratios = []

    for i in range(n_samples):
        try:
            car = CarParams(tire_mu=mu_samples[i])
            slip = SlipstreamParams(eta_0=eta_samples[i])
            hairpin = HairpinParams(radius=R_samples[i], angle=np.pi,
                                    track_width=W_samples[i])
            track = TrackParams(straight_length=L_samples[i],
                                exit_length=200.0, hairpin=hairpin)
            scenario = PassingScenario(car, slip, track,
                                       line_offset=lambda_samples[i])
            result = scenario.run()
            equity_ratios.append(result['equity_ratio'])
        except Exception:
            continue

    equity_ratios = np.array(equity_ratios)
    n_valid = len(equity_ratios)

    summary = {
        'equity_ratios': equity_ratios,
        'mean': np.mean(equity_ratios),
        'median': np.median(equity_ratios),
        'std': np.std(equity_ratios),
        'p10': np.percentile(equity_ratios, 10),
        'p25': np.percentile(equity_ratios, 25),
        'p75': np.percentile(equity_ratios, 75),
        'p90': np.percentile(equity_ratios, 90),
        'fraction_leader_favored': np.mean(equity_ratios < 1.0),
        'fraction_trailer_favored': np.mean(equity_ratios > 1.0),
        'n_samples': n_valid,
    }

    print(f"\n{'='*60}")
    print(f"Monte Carlo Equity Distribution (N={n_valid} valid samples)")
    print(f"{'='*60}")
    print(f"  Mean equity ratio:    {summary['mean']:.4f}")
    print(f"  Median equity ratio:  {summary['median']:.4f}")
    print(f"  Std deviation:        {summary['std']:.4f}")
    print(f"  10th percentile:      {summary['p10']:.4f}")
    print(f"  25th percentile:      {summary['p25']:.4f}")
    print(f"  75th percentile:      {summary['p75']:.4f}")
    print(f"  90th percentile:      {summary['p90']:.4f}")
    print(f"  Fraction leader-favored  (equity < 1): {summary['fraction_leader_favored']:.3f}")
    print(f"  Fraction trailer-favored (equity > 1): {summary['fraction_trailer_favored']:.3f}")
    print(f"{'='*60}\n")

    return summary


# ─────────────────────────────────────────────────────
# Game-theoretic model
# ─────────────────────────────────────────────────────

class GameTheoryModel:
    """
    Two-player game between leader and trailer.

    Leader strategies:
        - "defensive": block the inside line (forces trailer outside, larger R_sub)
        - "optimal_exit": take the optimal racing line for best exit speed

    Trailer strategies:
        - "inside_dive": dive to the inside with late braking
        - "outside": go around the outside (switchback potential)
    """

    def __init__(self, car: CarParams, slipstream: SlipstreamParams, track: TrackParams):
        self.car = car
        self.slip = slipstream
        self.track = track

    def compute_payoff_matrix(self) -> tuple:
        """
        Compute the 2x2 payoff matrix.
        Payoff = time advantage for trailer (positive = trailer faster).

        Returns (leader_strategies, trailer_strategies, payoff_matrix)
        where payoff[i,j] = T_lead - T_trail for strategy combination (i,j).
        """
        leader_strats = ['defensive', 'optimal_exit']
        trailer_strats = ['inside_dive', 'outside']

        # Line offsets for each strategy combination:
        # (leader_strat, trailer_strat) -> (leader_line_offset_from_optimal, trailer_line_offset)
        configs = {
            ('defensive', 'inside_dive'): {
                # Leader blocks inside, so leader is NOT on optimal line (tighter, defensive)
                # Trailer squeezes through even tighter gap
                'leader_R_factor': 0.7,  # leader on suboptimal defensive line
                'trailer_offset': 0.9,   # trailer very compromised
            },
            ('defensive', 'outside'): {
                # Leader blocks inside, trailer goes outside
                # Leader is on defensive (inside) line, trailer on outside (wide, long arc)
                'leader_R_factor': 0.7,
                'trailer_offset': 0.2,  # outside line is less compromised for speed
            },
            ('optimal_exit', 'inside_dive'): {
                # Leader on optimal line, trailer dives inside
                'leader_R_factor': 1.0,  # optimal line
                'trailer_offset': 0.7,   # standard inside dive
            },
            ('optimal_exit', 'outside'): {
                # Leader on optimal line, trailer goes outside
                'leader_R_factor': 1.0,
                'trailer_offset': 0.3,  # outside is less compromised
            },
        }

        payoff = np.zeros((2, 2))
        rl = RacingLineModel(self.track.hairpin)

        for i, ls in enumerate(leader_strats):
            for j, ts in enumerate(trailer_strats):
                cfg = configs[(ls, ts)]

                # Leader's effective radius
                if cfg['leader_R_factor'] < 1.0:
                    R_lead = rl.optimal_radius() * cfg['leader_R_factor']
                else:
                    R_lead = rl.optimal_radius()

                R_trail = rl.suboptimal_radius(cfg['trailer_offset'])

                # Override the scenario with custom radii
                scenario = PassingScenario(self.car, self.slip, self.track,
                                           cfg['trailer_offset'])
                # Manually adjust leader radius
                result = scenario.run()

                # Recompute with custom leader radius
                v_lead_corner = rl.cornering_speed(R_lead, self.car.tire_mu)
                v_trail_corner = rl.cornering_speed(R_trail, self.car.tire_mu)

                t_corner_lead = rl.corner_time(R_lead, self.car.tire_mu)
                t_corner_trail = rl.corner_time(R_trail, self.car.tire_mu)

                # Braking to different cornering speeds
                brake = BrakingModel(self.car)
                t_brake_lead = brake.braking_time_analytical(
                    result['v_lead_straight'], v_lead_corner)
                t_brake_trail = brake.braking_time_analytical(
                    result['v_trail_straight'], v_trail_corner)

                # Exit
                exit_lead = StraightAccelModel(self.car).simulate_straight(
                    v_lead_corner, self.track.exit_length)
                exit_trail = StraightAccelModel(self.car).simulate_straight(
                    v_trail_corner, self.track.exit_length)

                T_lead = t_brake_lead + t_corner_lead + exit_lead['total_time']
                T_trail = t_brake_trail + t_corner_trail + exit_trail['total_time']

                payoff[i, j] = T_lead - T_trail  # positive favors trailer

        return leader_strats, trailer_strats, payoff

    def find_nash_equilibrium(self) -> dict:
        """
        Find the Nash equilibrium of the 2x2 game.
        Returns mixed strategy probabilities and expected payoff.
        """
        _, _, M = self.compute_payoff_matrix()

        # For a 2x2 zero-sum game (leader minimizes, trailer maximizes the payoff):
        # Leader's mixed strategy: p = prob of 'defensive'
        # Trailer's mixed strategy: q = prob of 'inside_dive'

        # Leader chooses p to make trailer indifferent:
        # p*M[0,0] + (1-p)*M[1,0] = p*M[0,1] + (1-p)*M[1,1]
        denom = M[0,0] - M[0,1] - M[1,0] + M[1,1]
        if abs(denom) < 1e-10:
            p_star = 0.5  # degenerate
        else:
            p_star = (M[1,1] - M[1,0]) / denom
            p_star = np.clip(p_star, 0, 1)

        # Trailer chooses q to make leader indifferent:
        # q*M[0,0] + (1-q)*M[0,1] = q*M[1,0] + (1-q)*M[1,1]
        denom2 = M[0,0] - M[0,1] - M[1,0] + M[1,1]
        if abs(denom2) < 1e-10:
            q_star = 0.5
        else:
            q_star = (M[1,1] - M[0,1]) / denom2
            q_star = np.clip(q_star, 0, 1)

        # Expected payoff at equilibrium
        expected_payoff = (p_star * q_star * M[0,0]
                           + p_star * (1-q_star) * M[0,1]
                           + (1-p_star) * q_star * M[1,0]
                           + (1-p_star) * (1-q_star) * M[1,1])

        return {
            'p_defensive': p_star,
            'p_optimal_exit': 1 - p_star,
            'q_inside_dive': q_star,
            'q_outside': 1 - q_star,
            'expected_payoff': expected_payoff,
            'payoff_matrix': M,
        }


class StackelbergGame:
    """
    Stackelberg (sequential) game extension of the simultaneous game.

    The leader moves first, choosing between 'defensive' and 'optimal_exit'.
    The trailer observes the leader's choice and responds optimally,
    choosing between 'inside_dive' and 'outside'.

    Includes a crash probability that reduces expected payoff when both
    players are aggressive (defensive + inside_dive = crash risk).
    """

    def __init__(self, car: CarParams, slip: SlipstreamParams,
                 track: TrackParams, crash_prob: float = 0.05,
                 crash_penalty_seconds: float = 5.0):
        self.car = car
        self.slip = slip
        self.track = track
        self.crash_prob = crash_prob
        self.crash_penalty = crash_penalty_seconds
        self.base_game = GameTheoryModel(car, slip, track)

    def solve(self) -> dict:
        """
        Solve the Stackelberg game.

        Returns dict with:
            - leader_strategy: optimal leader choice
            - trailer_best_response: dict mapping each leader strategy to
              trailer's best response
            - expected_payoff: payoff at the Stackelberg equilibrium
            - crash_adjusted_payoff_matrix: 2x2 payoff matrix with crash
              adjustment applied to the (Defensive, Inside) cell
            - comparison_with_nash: dict comparing Stackelberg vs Nash results
        """
        leader_strats, trailer_strats, payoff = self.base_game.compute_payoff_matrix()

        # Build crash-adjusted payoff matrix
        adjusted_payoff = payoff.copy()

        # Adjust (Defensive=0, Inside_dive=0): crash risk
        # The crash reduces the effective payoff (time advantage) and adds
        # a penalty cost representing lost time from a collision/incident
        adjusted_payoff[0, 0] = (
            payoff[0, 0] * (1.0 - self.crash_prob)
            - self.crash_penalty * self.crash_prob
        )

        # For each leader strategy, find trailer's best response
        # Trailer maximizes payoff (positive = trailer faster = good for trailer)
        trailer_best_response = {}
        leader_payoffs = {}

        for i, ls in enumerate(leader_strats):
            # Trailer picks the column j that maximizes adjusted_payoff[i, j]
            best_j = np.argmax(adjusted_payoff[i, :])
            trailer_best_response[ls] = trailer_strats[best_j]
            # The leader wants to MINIMIZE the payoff (payoff = T_lead - T_trail;
            # lower is better for leader). So the leader picks the row that
            # minimizes adjusted_payoff[i, best_j].
            leader_payoffs[ls] = adjusted_payoff[i, best_j]

        # Leader picks strategy that minimizes trailer's advantage
        leader_strategy = min(leader_payoffs, key=leader_payoffs.get)
        stackelberg_payoff = leader_payoffs[leader_strategy]

        # Compare with Nash equilibrium from the base (simultaneous) game
        nash = self.base_game.find_nash_equilibrium()

        comparison_with_nash = {
            'nash_expected_payoff': nash['expected_payoff'],
            'stackelberg_expected_payoff': stackelberg_payoff,
            'payoff_difference': stackelberg_payoff - nash['expected_payoff'],
            'nash_leader_mixed_strategy': {
                'p_defensive': nash['p_defensive'],
                'p_optimal_exit': nash['p_optimal_exit'],
            },
            'stackelberg_leader_pure_strategy': leader_strategy,
            'nash_trailer_mixed_strategy': {
                'q_inside_dive': nash['q_inside_dive'],
                'q_outside': nash['q_outside'],
            },
            'stackelberg_trailer_best_response': trailer_best_response[leader_strategy],
            'leader_benefits_from_commitment': (
                stackelberg_payoff < nash['expected_payoff']
            ),
        }

        return {
            'leader_strategy': leader_strategy,
            'trailer_best_response': trailer_best_response,
            'expected_payoff': stackelberg_payoff,
            'crash_adjusted_payoff_matrix': adjusted_payoff,
            'comparison_with_nash': comparison_with_nash,
        }


# ─────────────────────────────────────────────────────
# Plotting / figure generation
# ─────────────────────────────────────────────────────

def plot_braking_dynamics(car: CarParams = None):
    """Figure 1: Braking distance and time vs entry speed for leader/trailer."""
    car = car or CarParams()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    v_range = np.linspace(60, 100, 100)  # m/s (216-360 km/h)
    v_target = 15.0  # typical hairpin speed in m/s (~54 km/h)

    # Leader: full drag
    brake_lead = BrakingModel(car)
    # Trailer in slipstream: same braking drag (slipstream ends)
    # But starts from higher speed
    brake_trail = BrakingModel(car)

    distances_lead = [brake_lead.braking_distance_analytical(v, v_target) for v in v_range]
    times_lead = [brake_lead.braking_time_analytical(v, v_target) for v in v_range]
    distances_trail = distances_lead  # same braking performance
    times_trail = times_lead

    v_kmh = v_range * 3.6

    axes[0].plot(v_kmh, distances_lead, 'b-', linewidth=2, label='Braking distance')
    axes[0].set_xlabel('Entry Speed (km/h)', fontsize=12)
    axes[0].set_ylabel('Braking Distance (m)', fontsize=12)
    axes[0].set_title('Braking Distance vs Entry Speed', fontsize=13)
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(fontsize=11)

    # Annotate typical leader/trailer speeds
    v_lead_typ = 85  # m/s
    v_trail_typ = 92  # m/s
    d_lead = brake_lead.braking_distance_analytical(v_lead_typ, v_target)
    d_trail = brake_trail.braking_distance_analytical(v_trail_typ, v_target)
    axes[0].annotate(f'Leader ({v_lead_typ*3.6:.0f} km/h)',
                     xy=(v_lead_typ*3.6, d_lead), fontsize=10,
                     arrowprops=dict(arrowstyle='->', color='green'),
                     xytext=(v_lead_typ*3.6 - 30, d_lead + 20),
                     color='green', fontweight='bold')
    axes[0].annotate(f'Trailer ({v_trail_typ*3.6:.0f} km/h)',
                     xy=(v_trail_typ*3.6, d_trail), fontsize=10,
                     arrowprops=dict(arrowstyle='->', color='red'),
                     xytext=(v_trail_typ*3.6 - 30, d_trail + 20),
                     color='red', fontweight='bold')

    axes[1].plot(v_kmh, times_lead, 'b-', linewidth=2, label='Braking time')
    axes[1].set_xlabel('Entry Speed (km/h)', fontsize=12)
    axes[1].set_ylabel('Braking Time (s)', fontsize=12)
    axes[1].set_title('Braking Time vs Entry Speed', fontsize=13)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(fontsize=11)

    t_lead = brake_lead.braking_time_analytical(v_lead_typ, v_target)
    t_trail = brake_trail.braking_time_analytical(v_trail_typ, v_target)
    axes[1].annotate(f'Leader ({t_lead:.2f}s)',
                     xy=(v_lead_typ*3.6, t_lead), fontsize=10,
                     arrowprops=dict(arrowstyle='->', color='green'),
                     xytext=(v_lead_typ*3.6 - 30, t_lead + 0.1),
                     color='green', fontweight='bold')
    axes[1].annotate(f'Trailer ({t_trail:.2f}s)',
                     xy=(v_trail_typ*3.6, t_trail), fontsize=10,
                     arrowprops=dict(arrowstyle='->', color='red'),
                     xytext=(v_trail_typ*3.6 - 30, t_trail + 0.1),
                     color='red', fontweight='bold')

    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / 'braking_dynamics.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    print("Saved braking_dynamics.png")


def plot_hairpin_geometry(hairpin: HairpinParams = None):
    """Figure 2: Bird's-eye view of hairpin with racing lines."""
    hairpin = hairpin or HairpinParams()
    rl = RacingLineModel(hairpin)
    R_opt = rl.optimal_radius()
    R_sub = rl.suboptimal_radius(0.7)
    R = hairpin.radius
    W = hairpin.track_width

    fig, ax = plt.subplots(1, 1, figsize=(10, 8))

    # Draw track boundaries
    theta_range = np.linspace(-hairpin.angle/2, hairpin.angle/2, 200)
    R_inner = R - W/2
    R_outer = R + W/2

    # Inner wall
    x_in = R_inner * np.cos(theta_range)
    y_in = R_inner * np.sin(theta_range)

    # Outer wall
    x_out = R_outer * np.cos(theta_range)
    y_out = R_outer * np.sin(theta_range)

    # Track surface (filled)
    ax.fill_between(theta_range, R_inner, R_outer,
                    alpha=0.15, color='gray',
                    transform=ax.transData)

    # For track surface, we need to fill between inner and outer arcs
    theta_fill = np.linspace(-hairpin.angle/2, hairpin.angle/2, 200)
    x_inner = R_inner * np.cos(theta_fill)
    y_inner = R_inner * np.sin(theta_fill)
    x_outer = R_outer * np.cos(theta_fill)
    y_outer = R_outer * np.sin(theta_fill)

    # Fill track surface
    x_track = np.concatenate([x_inner, x_outer[::-1]])
    y_track = np.concatenate([y_inner, y_outer[::-1]])
    ax.fill(x_track, y_track, color='#E8E8E8', zorder=0)

    # Track walls
    ax.plot(x_inner, y_inner, 'k-', linewidth=2.5, label='Track boundary')
    ax.plot(x_outer, y_outer, 'k-', linewidth=2.5)

    # Add entry/exit straights
    straight_len = 40
    entry_angle = -hairpin.angle/2
    exit_angle = hairpin.angle/2

    # Entry straight (extends from outer/inner at entry_angle)
    for r in [R_inner, R_outer]:
        x_start = r * np.cos(entry_angle)
        y_start = r * np.sin(entry_angle)
        dx = np.cos(entry_angle + np.pi/2) * straight_len
        dy = np.sin(entry_angle + np.pi/2) * straight_len
        ax.plot([x_start, x_start + dx], [y_start, y_start + dy], 'k-', linewidth=2.5)

    # Exit straight
    for r in [R_inner, R_outer]:
        x_start = r * np.cos(exit_angle)
        y_start = r * np.sin(exit_angle)
        dx = np.cos(exit_angle - np.pi/2) * straight_len
        dy = np.sin(exit_angle - np.pi/2) * straight_len
        ax.plot([x_start, x_start + dx], [y_start, y_start + dy], 'k-', linewidth=2.5)

    # Racing lines
    # Optimal line (leader)
    x_opt, y_opt = rl.get_racing_line_coords(R_opt, 200)
    ax.plot(x_opt, y_opt, 'g-', linewidth=3, label=f'Leader (optimal): R={R_opt:.1f}m',
            zorder=5)

    # Suboptimal line (trailer inside dive)
    x_sub, y_sub = rl.get_racing_line_coords(R_sub, 200)
    ax.plot(x_sub, y_sub, 'r--', linewidth=3, label=f'Trailer (inside): R={R_sub:.1f}m',
            zorder=5)

    # Center line
    x_cen = R * np.cos(theta_range)
    y_cen = R * np.sin(theta_range)
    ax.plot(x_cen, y_cen, 'k:', linewidth=1, alpha=0.4, label='Center line')

    # Direction arrows
    mid_idx = len(theta_range) // 4
    for line_x, line_y, color in [(x_opt, y_opt, 'green'), (x_sub, y_sub, 'red')]:
        idx = len(line_x) // 4
        ax.annotate('', xy=(line_x[idx+5], line_y[idx+5]),
                     xytext=(line_x[idx], line_y[idx]),
                     arrowprops=dict(arrowstyle='->', color=color, lw=2.5))

    # Speed annotations
    v_opt = rl.cornering_speed(R_opt, 1.5)
    v_sub = rl.cornering_speed(R_sub, 1.5)
    ax.text(0, R * 0.3, f'v_opt = {v_opt*3.6:.0f} km/h\nv_sub = {v_sub*3.6:.0f} km/h',
            fontsize=11, ha='center', va='center',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    ax.set_aspect('equal')
    ax.set_title('Hairpin Racing Lines: Leader vs Trailer', fontsize=14)
    ax.legend(loc='upper right', fontsize=11)
    ax.grid(True, alpha=0.2)
    ax.set_xlabel('x (m)', fontsize=12)
    ax.set_ylabel('y (m)', fontsize=12)

    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / 'hairpin_geometry.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    print("Saved hairpin_geometry.png")


def plot_speed_profiles():
    """Figure 3: Speed vs distance profiles for both cars through the full maneuver."""
    car = CarParams()
    slip = SlipstreamParams(eta_0=0.35)
    track = TrackParams(straight_length=600, exit_length=200)
    scenario = PassingScenario(car, slip, track, line_offset=0.7)
    result = scenario.run()
    rl = RacingLineModel(track.hairpin)

    fig, ax = plt.subplots(1, 1, figsize=(14, 6))

    # Build distance-speed profiles for each car
    # Phase 1: Approach straight
    leader_accel = StraightAccelModel(car, drag_reduction=0.0)
    trailer_accel = StraightAccelModel(car, drag_reduction=slip.eta)
    lead_straight = leader_accel.simulate_straight(80.0, track.straight_length)
    trail_straight = trailer_accel.simulate_straight(80.0, track.straight_length)

    # Phase 2: Braking (numerical for smooth curves)
    brake_model = BrakingModel(car)
    lead_brake = brake_model.braking_distance_numerical(
        result['v_lead_straight'], result['v_lead_corner'])
    trail_brake = brake_model.braking_distance_numerical(
        result['v_trail_straight'], result['v_trail_corner'])

    # Phase 3: Corner (constant speed)
    corner_len_lead = rl.arc_length(result['R_opt'])
    corner_len_trail = rl.arc_length(result['R_sub'])

    # Phase 4: Exit acceleration
    exit_lead = StraightAccelModel(car).simulate_straight(result['v_lead_corner'], track.exit_length)
    exit_trail = StraightAccelModel(car).simulate_straight(result['v_trail_corner'], track.exit_length)

    # Concatenate distance profiles
    d_offset = 0
    # Leader
    d_lead = [lead_straight['distance']]
    v_lead = [lead_straight['speed']]

    d_offset = lead_straight['distance'][-1]
    d_lead.append(d_offset + lead_brake[0])
    v_lead.append(lead_brake[1])

    d_offset += lead_brake[0][-1]
    d_lead.append(np.array([d_offset, d_offset + corner_len_lead]))
    v_lead.append(np.array([result['v_lead_corner'], result['v_lead_corner']]))

    d_offset += corner_len_lead
    d_lead.append(d_offset + exit_lead['distance'])
    v_lead.append(exit_lead['speed'])

    d_lead_all = np.concatenate(d_lead)
    v_lead_all = np.concatenate(v_lead) * 3.6  # to km/h

    # Trailer
    d_offset = 0
    d_trail = [trail_straight['distance']]
    v_trail = [trail_straight['speed']]

    d_offset = trail_straight['distance'][-1]
    d_trail.append(d_offset + trail_brake[0])
    v_trail.append(trail_brake[1])

    d_offset += trail_brake[0][-1]
    d_trail.append(np.array([d_offset, d_offset + corner_len_trail]))
    v_trail.append(np.array([result['v_trail_corner'], result['v_trail_corner']]))

    d_offset += corner_len_trail
    d_trail.append(d_offset + exit_trail['distance'])
    v_trail.append(exit_trail['speed'])

    d_trail_all = np.concatenate(d_trail)
    v_trail_all = np.concatenate(v_trail) * 3.6

    ax.plot(d_lead_all, v_lead_all, 'g-', linewidth=2.5, label='Leader (optimal line)')
    ax.plot(d_trail_all, v_trail_all, 'r--', linewidth=2.5, label='Trailer (slipstream + inside)')

    # Shade phases
    straight_end = track.straight_length
    brake_end_lead = straight_end + result['s_brake_lead']
    corner_end_lead = brake_end_lead + corner_len_lead

    ax.axvspan(0, straight_end, alpha=0.08, color='blue', label='Approach straight')
    ax.axvspan(straight_end, max(straight_end + result['s_brake_lead'],
                                   straight_end + result['s_brake_trail']),
               alpha=0.08, color='orange', label='Braking zone')
    ax.axvspan(brake_end_lead, corner_end_lead,
               alpha=0.08, color='red', label='Hairpin')

    ax.set_xlabel('Distance (m)', fontsize=12)
    ax.set_ylabel('Speed (km/h)', fontsize=12)
    ax.set_title('Speed Profiles: Leader vs Trailing Car Through Complete Maneuver', fontsize=14)
    ax.legend(loc='upper right', fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(bottom=0)

    # Annotate speed difference
    ax.annotate(f'Slipstream: +{result["delta_v_straight"]*3.6:.1f} km/h',
                xy=(straight_end - 50, (result['v_trail_straight'] + result['v_lead_straight'])/2 * 3.6),
                fontsize=11, ha='right',
                bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))

    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / 'speed_profiles.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    print("Saved speed_profiles.png")


def plot_equity_surface():
    """Figure 4: Equity ratio as function of slipstream strength and straight length."""
    analyzer = EquityAnalyzer()
    eta_range = np.linspace(0.05, 0.55, 50)
    L_range = np.linspace(100, 1200, 50)
    equity_grid = analyzer.equity_vs_params(eta_range, L_range)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Heatmap
    im = axes[0].contourf(L_range, eta_range * 100, equity_grid,
                           levels=np.linspace(0.9, 1.1, 21), cmap='RdBu_r',
                           extend='both')
    # Equity = 1 contour
    axes[0].contour(L_range, eta_range * 100, equity_grid,
                    levels=[1.0], colors='black', linewidths=2.5)
    axes[0].set_xlabel('Straight Length (m)', fontsize=12)
    axes[0].set_ylabel('Slipstream Drag Reduction (%)', fontsize=12)
    axes[0].set_title('Equity Ratio $\\mathcal{E}(\\eta, L)$', fontsize=14)
    cbar = plt.colorbar(im, ax=axes[0])
    cbar.set_label('Equity Ratio $\\mathcal{E}$', fontsize=11)

    # Add annotations
    axes[0].text(200, 45, '$\\mathcal{E} < 1$\nLeader\nadvantage',
                 fontsize=10, ha='center', color='blue', fontweight='bold')
    axes[0].text(1000, 45, '$\\mathcal{E} > 1$\nTrailer\nadvantage',
                 fontsize=10, ha='center', color='red', fontweight='bold')

    # Equity boundary for different hairpin radii
    for R in [15, 25, 35, 45]:
        hp = HairpinParams(radius=R)
        L_star = []
        eta_for_plot = np.linspace(0.1, 0.5, 30)
        for eta in eta_for_plot:
            L_eq = analyzer.find_equity_length(eta, hp)
            L_star.append(L_eq)
        L_star = np.array(L_star)
        valid = ~np.isnan(L_star)
        if np.any(valid):
            axes[1].plot(L_star[valid], eta_for_plot[valid] * 100,
                         linewidth=2, label=f'R = {R}m')

    axes[1].set_xlabel('Critical Straight Length $L^*$ (m)', fontsize=12)
    axes[1].set_ylabel('Slipstream Drag Reduction (%)', fontsize=12)
    axes[1].set_title('Equity Boundary ($\\mathcal{E} = 1$) by Hairpin Radius', fontsize=14)
    axes[1].legend(fontsize=11)
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / 'equity_surface.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    print("Saved equity_surface.png")


def plot_sensitivity():
    """Figure 5: Sensitivity of equity ratio to each parameter."""
    analyzer = EquityAnalyzer()
    results = analyzer.sensitivity_analysis()

    param_labels = {
        'eta_0': 'Slipstream Strength $\\eta_0$',
        'straight_length': 'Straight Length (m)',
        'radius': 'Hairpin Radius (m)',
        'track_width': 'Track Width (m)',
        'angle': 'Turn Angle (rad)',
        'tire_mu': 'Tire Friction $\\mu$',
        'drag_coeff': 'Drag Coefficient $C_D$',
        'mass': 'Car Mass (kg)',
        'line_offset': 'Line Compromise',
    }

    fig, axes = plt.subplots(3, 3, figsize=(15, 12))
    axes = axes.flatten()

    for idx, (param, (values, equities)) in enumerate(results.items()):
        ax = axes[idx]
        ax.plot(values, equities, 'b-', linewidth=2)
        ax.axhline(y=1.0, color='k', linestyle='--', alpha=0.5, linewidth=1)
        ax.fill_between(values, 1.0, equities,
                         where=equities > 1.0, alpha=0.2, color='red',
                         label='Trailer advantage')
        ax.fill_between(values, equities, 1.0,
                         where=equities < 1.0, alpha=0.2, color='blue',
                         label='Leader advantage')
        ax.set_xlabel(param_labels.get(param, param), fontsize=10)
        ax.set_ylabel('$\\mathcal{E}$', fontsize=11)
        ax.grid(True, alpha=0.2)

        # Find crossing point
        crossings = np.where(np.diff(np.sign(equities - 1.0)))[0]
        for c in crossings:
            # Linear interpolation
            x_cross = values[c] + (1.0 - equities[c]) / (equities[c+1] - equities[c]) * (values[c+1] - values[c])
            ax.axvline(x=x_cross, color='green', linestyle=':', alpha=0.7)
            ax.annotate(f'{x_cross:.1f}', xy=(x_cross, 1.0),
                         fontsize=8, color='green', ha='center', va='bottom')

    fig.suptitle('Sensitivity of Equity Ratio to Each Parameter', fontsize=15, y=1.01)
    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / 'sensitivity_analysis.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    print("Saved sensitivity_analysis.png")


def plot_game_theory():
    """Figure 6: Game-theoretic analysis visualization."""
    car = CarParams()
    slip = SlipstreamParams(eta_0=0.35)
    track = TrackParams(straight_length=600)

    game = GameTheoryModel(car, slip, track)
    leader_strats, trailer_strats, payoff = game.compute_payoff_matrix()
    nash = game.find_nash_equilibrium()

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Payoff matrix heatmap
    im = axes[0].imshow(payoff * 1000, cmap='RdBu_r', aspect='auto',
                         vmin=-max(abs(payoff.min()), abs(payoff.max())) * 1000,
                         vmax=max(abs(payoff.min()), abs(payoff.max())) * 1000)
    axes[0].set_xticks([0, 1])
    axes[0].set_xticklabels(['Inside Dive', 'Outside'], fontsize=11)
    axes[0].set_yticks([0, 1])
    axes[0].set_yticklabels(['Defensive', 'Optimal Exit'], fontsize=11)
    axes[0].set_xlabel('Trailer Strategy', fontsize=12)
    axes[0].set_ylabel('Leader Strategy', fontsize=12)
    axes[0].set_title('Payoff Matrix (ms, +ve favors trailer)', fontsize=13)

    for i in range(2):
        for j in range(2):
            axes[0].text(j, i, f'{payoff[i,j]*1000:.0f} ms',
                         ha='center', va='center', fontsize=14, fontweight='bold',
                         color='white' if abs(payoff[i,j]) > 0.5 * payoff.max() else 'black')

    plt.colorbar(im, ax=axes[0], label='Time advantage (ms)')

    # Nash equilibrium visualization
    # Vary slipstream strength and show how Nash strategies change
    eta_range = np.linspace(0.1, 0.5, 30)
    p_defensive = []
    q_inside = []
    expected_payoffs = []

    for eta in eta_range:
        slip_i = SlipstreamParams(eta_0=eta)
        game_i = GameTheoryModel(car, slip_i, track)
        nash_i = game_i.find_nash_equilibrium()
        p_defensive.append(nash_i['p_defensive'])
        q_inside.append(nash_i['q_inside_dive'])
        expected_payoffs.append(nash_i['expected_payoff'] * 1000)

    ax2 = axes[1]
    ax2.plot(eta_range * 100, p_defensive, 'b-', linewidth=2,
             label='Leader: P(defensive)')
    ax2.plot(eta_range * 100, q_inside, 'r-', linewidth=2,
             label='Trailer: P(inside dive)')
    ax2.set_xlabel('Slipstream Strength (%)', fontsize=12)
    ax2.set_ylabel('Probability', fontsize=12)
    ax2.set_title('Nash Equilibrium Strategies vs Slipstream', fontsize=13)
    ax2.legend(fontsize=11, loc='center right')
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(-0.05, 1.05)

    ax3 = ax2.twinx()
    ax3.plot(eta_range * 100, expected_payoffs, 'g--', linewidth=2,
             label='Expected payoff')
    ax3.set_ylabel('Expected Payoff (ms)', fontsize=12, color='green')
    ax3.tick_params(axis='y', labelcolor='green')
    ax3.axhline(y=0, color='gray', linestyle=':', alpha=0.5)

    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / 'game_theory.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    print("Saved game_theory.png")


def plot_advantage_decomposition():
    """Figure 7: Decomposition of time advantages across phases."""
    car = CarParams()
    track = TrackParams(straight_length=600)

    eta_range = np.linspace(0.05, 0.5, 50)
    brake_adv = []
    corner_adv = []
    exit_adv = []
    total_adv = []

    for eta in eta_range:
        slip = SlipstreamParams(eta_0=eta)
        scenario = PassingScenario(car, slip, track, line_offset=0.7)
        result = scenario.run()
        brake_adv.append(result['braking_advantage'] * 1000)
        corner_adv.append(result['corner_advantage'] * 1000)
        exit_adv.append(result['exit_advantage'] * 1000)
        total_adv.append((result['T_lead'] - result['T_trail']) * 1000)

    fig, ax = plt.subplots(1, 1, figsize=(12, 6))

    ax.plot(eta_range * 100, brake_adv, 'b-', linewidth=2, label='Braking phase')
    ax.plot(eta_range * 100, corner_adv, 'r-', linewidth=2, label='Corner phase')
    ax.plot(eta_range * 100, exit_adv, 'g-', linewidth=2, label='Exit phase')
    ax.plot(eta_range * 100, total_adv, 'k-', linewidth=3, label='TOTAL')
    ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)

    ax.fill_between(eta_range * 100, 0, total_adv,
                     where=np.array(total_adv) > 0, alpha=0.15, color='red',
                     label='Net: trailer advantage')
    ax.fill_between(eta_range * 100, total_adv, 0,
                     where=np.array(total_adv) < 0, alpha=0.15, color='blue',
                     label='Net: leader advantage')

    ax.set_xlabel('Slipstream Drag Reduction (%)', fontsize=12)
    ax.set_ylabel('Time Advantage for Trailer (ms)', fontsize=12)
    ax.set_title('Decomposition of Passing Advantage by Phase', fontsize=14)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)

    # Find equity crossing
    total_arr = np.array(total_adv)
    crossings = np.where(np.diff(np.sign(total_arr)))[0]
    for c in crossings:
        x_cross = eta_range[c] * 100 + (0 - total_arr[c]) / (total_arr[c+1] - total_arr[c]) * (eta_range[c+1] - eta_range[c]) * 100
        ax.axvline(x=x_cross, color='purple', linestyle=':', linewidth=2)
        ax.annotate(f'Equity: $\\eta^*$ = {x_cross:.1f}%',
                     xy=(x_cross, 0), fontsize=12, color='purple',
                     fontweight='bold', ha='left', va='bottom',
                     xytext=(x_cross + 2, max(total_adv) * 0.3),
                     arrowprops=dict(arrowstyle='->', color='purple'))

    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / 'advantage_decomposition.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    print("Saved advantage_decomposition.png")


# ─────────────────────────────────────────────────────
# Main: run everything
# ─────────────────────────────────────────────────────

def print_baseline_results():
    """Print baseline scenario results."""
    car = CarParams()
    slip = SlipstreamParams(eta_0=0.35)
    track = TrackParams(straight_length=600, exit_length=200)
    scenario = PassingScenario(car, slip, track, line_offset=0.7)
    result = scenario.run()

    print("\n" + "="*70)
    print("BASELINE SCENARIO RESULTS")
    print("="*70)
    print(f"\nCar: {car.mass}kg, C_D={car.drag_coeff}, mu={car.tire_mu}, P={car.max_power/1e3:.0f}kW")
    print(f"Slipstream: eta_0={slip.eta_0}, effective eta={slip.eta:.3f}")
    print(f"Track: L={track.straight_length}m straight, "
          f"R={track.hairpin.radius}m hairpin, W={track.hairpin.track_width}m wide")

    print(f"\n--- Approach Straight ---")
    print(f"  Leader end speed:  {result['v_lead_straight']*3.6:.1f} km/h")
    print(f"  Trailer end speed: {result['v_trail_straight']*3.6:.1f} km/h")
    print(f"  Speed advantage:   +{result['delta_v_straight']*3.6:.1f} km/h for trailer")

    print(f"\n--- Racing Lines ---")
    print(f"  Optimal radius (leader):     {result['R_opt']:.1f} m")
    print(f"  Suboptimal radius (trailer): {result['R_sub']:.1f} m")
    print(f"  Cornering speed (leader):    {result['v_lead_corner']*3.6:.1f} km/h")
    print(f"  Cornering speed (trailer):   {result['v_trail_corner']*3.6:.1f} km/h")

    print(f"\n--- Phase Times ---")
    print(f"  Braking:   Leader {result['t_brake_lead']:.3f}s  |  Trailer {result['t_brake_trail']:.3f}s  |  Adv: {result['braking_advantage']*1000:.1f}ms")
    print(f"  Corner:    Leader {result['t_corner_lead']:.3f}s  |  Trailer {result['t_corner_trail']:.3f}s  |  Adv: {result['corner_advantage']*1000:.1f}ms")
    print(f"  Exit:      Leader {result['t_exit_lead']:.3f}s  |  Trailer {result['t_exit_trail']:.3f}s  |  Adv: {result['exit_advantage']*1000:.1f}ms")

    print(f"\n--- Totals ---")
    print(f"  Leader total: {result['T_lead']:.3f}s")
    print(f"  Trailer total: {result['T_trail']:.3f}s")
    print(f"  EQUITY RATIO: {result['equity_ratio']:.4f}")
    if result['equity_ratio'] > 1.0:
        print(f"  => TRAILER ADVANTAGE ({(result['equity_ratio']-1)*100:.2f}%)")
    else:
        print(f"  => LEADER ADVANTAGE ({(1-result['equity_ratio'])*100:.2f}%)")

    # Find equity points
    print(f"\n--- Equity Analysis ---")
    analyzer = EquityAnalyzer()
    eta_star = analyzer.find_equity_eta(600)
    print(f"  Critical slipstream for L=600m: eta* = {eta_star:.3f} ({eta_star*100:.1f}%)")

    L_star = analyzer.find_equity_length(0.35)
    print(f"  Critical straight for eta=35%:  L* = {L_star:.0f} m")

    # Game theory
    game = GameTheoryModel(car, slip, track)
    nash = game.find_nash_equilibrium()
    print(f"\n--- Game Theory (Nash Equilibrium) ---")
    print(f"  Leader: P(defensive) = {nash['p_defensive']:.2f}, P(optimal exit) = {nash['p_optimal_exit']:.2f}")
    print(f"  Trailer: P(inside dive) = {nash['q_inside_dive']:.2f}, P(outside) = {nash['q_outside']:.2f}")
    print(f"  Expected payoff: {nash['expected_payoff']*1000:.1f} ms (+ favors trailer)")
    print("="*70)

    return result


def main():
    """Generate all results and figures."""
    print("Slipstream Passing Equity — Simulation")
    print("="*50)

    # Print baseline results
    result = print_baseline_results()

    # Generate all figures
    print("\nGenerating figures...")
    plot_braking_dynamics()
    plot_hairpin_geometry()
    plot_speed_profiles()
    plot_equity_surface()
    plot_sensitivity()
    plot_game_theory()
    plot_advantage_decomposition()

    print("\nAll figures generated successfully.")
    return result


if __name__ == '__main__':
    main()
