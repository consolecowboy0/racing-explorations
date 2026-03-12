"""
Empirical Validation of Slipstream Passing Equity Theory
==========================================================
Tests the theoretical predictions from paper.md / simulation.py
against observed F1 racing data.

Predictions tested:
  1. Speed differential scales with straight length and slipstream strength
  2. Overtaking success rate correlates with straight length / corner tightness
  3. Theoretical equity boundary matches observed ~50% success rate contour
  4. Corner radius (line advantage) suppresses success rate
  5. DRS shifts the effective equity boundary
  6. Inside-line passes dominate at hairpins (Nash equilibrium prediction)
  7. Observed speed differentials match theoretical ~15-25 km/h range

Statistical methods: OLS regression, logistic regression, bootstrap CIs,
Spearman rank correlation, chi-squared tests.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import numpy as np
from scipy import stats
from scipy.optimize import curve_fit
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from pathlib import Path

from data import OVERTAKING_ZONES, SPEED_TRAP_DATA, OVERTAKE_EVENTS

# Import the theoretical model
from simulation import (
    CarParams, SlipstreamParams, HairpinParams, TrackParams,
    BrakingModel, StraightAccelModel, RacingLineModel, PassingScenario,
    RHO_AIR
)

OUTPUT_DIR = Path(__file__).parent
FIGURE_DPI = 200

# ─────────────────────────────────────────────────────
# Helper: compute theoretical equity for a given zone
# ─────────────────────────────────────────────────────

def theoretical_equity(zone, car=None, slipstream=None):
    """Compute the theoretical equity ratio for an overtaking zone."""
    if car is None:
        car = CarParams()
    if slipstream is None:
        # Estimate slipstream from observed speed differential
        eta = zone.estimated_slipstream_pct
        slipstream = SlipstreamParams(eta_0=eta)

    hairpin = HairpinParams(
        radius=zone.corner_radius,
        angle=zone.corner_angle_rad,
        track_width=zone.track_width,
    )
    track = TrackParams(
        straight_length=zone.straight_length,
        exit_length=zone.exit_straight_length,
        hairpin=hairpin,
    )

    scenario = PassingScenario(car, slipstream, track)
    result = scenario.run()
    return result


# ─────────────────────────────────────────────────────
# Test 1: Speed differential vs straight length
# ─────────────────────────────────────────────────────

def test_speed_differential():
    """
    Theory predicts: speed differential increases with straight length
    (up to terminal velocity saturation).
    """
    print("\n" + "="*70)
    print("TEST 1: Speed Differential vs. Straight Length")
    print("="*70)

    lengths = np.array([z.straight_length for z in OVERTAKING_ZONES])
    diffs = np.array([z.speed_differential_kmh for z in OVERTAKING_ZONES])
    names = [f"{z.country} T{z.corner_number}" for z in OVERTAKING_ZONES]

    # Spearman rank correlation (robust to outliers)
    rho, p_value = stats.spearmanr(lengths, diffs)
    print(f"Spearman ρ = {rho:.3f}, p = {p_value:.4f}")
    print(f"  → {'Significant' if p_value < 0.05 else 'Not significant'} positive correlation")

    # OLS regression
    slope, intercept, r_value, p_ols, se = stats.linregress(lengths, diffs)
    print(f"Linear fit: Δv = {slope:.4f}·L + {intercept:.2f}")
    print(f"  R² = {r_value**2:.3f}, p = {p_ols:.4f}")

    # Theoretical prediction: simulate speed differential for each straight length
    car = CarParams()
    theoretical_diffs = []
    L_theory = np.linspace(100, 2400, 200)
    theory_diffs_curve = []

    # v_initial = 80 m/s ≈ 288 km/h (typical corner exit speed, matches simulation.py default)
    v_init = 80.0  # m/s
    for L in L_theory:
        slip = SlipstreamParams(eta_0=0.35)
        accel_lead = StraightAccelModel(car, drag_reduction=0.0)
        accel_trail = StraightAccelModel(car, drag_reduction=slip.eta)
        res_lead = accel_lead.simulate_straight(v_init, L)
        res_trail = accel_trail.simulate_straight(v_init, L)
        v_lead = res_lead['speed'][-1] * 3.6
        v_trail = res_trail['speed'][-1] * 3.6
        theory_diffs_curve.append(v_trail - v_lead)

    for z in OVERTAKING_ZONES:
        slip = SlipstreamParams(eta_0=0.35)
        accel_lead = StraightAccelModel(car, drag_reduction=0.0)
        accel_trail = StraightAccelModel(car, drag_reduction=slip.eta)
        res_lead = accel_lead.simulate_straight(v_init, z.straight_length)
        res_trail = accel_trail.simulate_straight(v_init, z.straight_length)
        v_lead = res_lead['speed'][-1] * 3.6
        v_trail = res_trail['speed'][-1] * 3.6
        theoretical_diffs.append(v_trail - v_lead)

    theoretical_diffs = np.array(theoretical_diffs)
    residuals = diffs - theoretical_diffs
    rmse = np.sqrt(np.mean(residuals**2))
    print(f"\nTheory vs observed speed differential:")
    print(f"  RMSE = {rmse:.1f} km/h")
    print(f"  Mean residual = {np.mean(residuals):+.1f} km/h")

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    ax = axes[0]
    ax.scatter(lengths, diffs, c='#e74c3c', s=80, zorder=5, edgecolors='black', linewidth=0.5)
    for i, name in enumerate(names):
        ax.annotate(name, (lengths[i], diffs[i]), fontsize=7,
                    xytext=(5, 5), textcoords='offset points', alpha=0.8)
    ax.plot(L_theory, theory_diffs_curve, 'k--', alpha=0.7, label='Theory (η₀=35%)')
    x_fit = np.linspace(100, 2400, 100)
    ax.plot(x_fit, slope * x_fit + intercept, 'b-', alpha=0.5, label=f'OLS fit (R²={r_value**2:.2f})')
    ax.set_xlabel('Straight Length (m)', fontsize=12)
    ax.set_ylabel('Speed Differential (km/h)', fontsize=12)
    ax.set_title('Speed Differential vs. Straight Length', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    ax = axes[1]
    ax.scatter(theoretical_diffs, diffs, c='#3498db', s=80, zorder=5, edgecolors='black', linewidth=0.5)
    for i, name in enumerate(names):
        ax.annotate(name, (theoretical_diffs[i], diffs[i]), fontsize=7,
                    xytext=(5, 5), textcoords='offset points', alpha=0.8)
    lim = [0, max(max(diffs), max(theoretical_diffs)) + 3]
    ax.plot(lim, lim, 'k--', alpha=0.5, label='Perfect agreement')
    ax.set_xlabel('Theoretical Speed Diff (km/h)', fontsize=12)
    ax.set_ylabel('Observed Speed Diff (km/h)', fontsize=12)
    ax.set_title(f'Theory vs. Observed (RMSE={rmse:.1f} km/h)', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_aspect('equal')

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'test1_speed_differential.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()

    return {
        'spearman_rho': rho, 'spearman_p': p_value,
        'r_squared': r_value**2, 'ols_p': p_ols,
        'rmse': rmse, 'mean_residual': np.mean(residuals),
    }


# ─────────────────────────────────────────────────────
# Test 2: Success rate vs straight length
# ─────────────────────────────────────────────────────

def test_success_vs_straight():
    """
    Theory predicts: longer straight → higher equity ratio → higher
    overtaking success rate (trailer more favored).
    """
    print("\n" + "="*70)
    print("TEST 2: Overtaking Success Rate vs. Straight Length")
    print("="*70)

    lengths = np.array([z.straight_length for z in OVERTAKING_ZONES])
    rates = np.array([z.overtake_success_rate for z in OVERTAKING_ZONES])
    names = [f"{z.country} T{z.corner_number}" for z in OVERTAKING_ZONES]

    rho, p_value = stats.spearmanr(lengths, rates)
    print(f"Spearman ρ = {rho:.3f}, p = {p_value:.4f}")

    # Logistic-style fit: success_rate = a / (1 + exp(-b*(L - L*)))
    def logistic(L, a, b, L_star):
        return a / (1.0 + np.exp(-b * (L - L_star)))

    try:
        popt, pcov = curve_fit(logistic, lengths, rates,
                               p0=[0.6, 0.003, 600], maxfev=10000)
        a_fit, b_fit, Lstar_fit = popt
        perr = np.sqrt(np.diag(pcov))
        print(f"Logistic fit: rate = {a_fit:.3f} / (1 + exp(-{b_fit:.5f}·(L - {Lstar_fit:.0f})))")
        print(f"  Transition point L* = {Lstar_fit:.0f} ± {perr[2]:.0f} m")
        print(f"  Theory predicts L* ≈ 1006 m (at η=35%)")
        L_fit = np.linspace(100, 2400, 300)
        rate_fit = logistic(L_fit, *popt)
        logistic_ok = True
    except RuntimeError:
        print("  Logistic fit did not converge; using linear fit only")
        logistic_ok = False

    # Linear fit for comparison
    slope, intercept, r_value, p_ols, se = stats.linregress(lengths, rates)
    print(f"Linear fit: rate = {slope:.6f}·L + {intercept:.3f}")
    print(f"  R² = {r_value**2:.3f}, p = {p_ols:.4f}")

    # Plot
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.scatter(lengths, rates, c='#e74c3c', s=100, zorder=5, edgecolors='black', linewidth=0.5)
    for i, name in enumerate(names):
        ax.annotate(name, (lengths[i], rates[i]), fontsize=8,
                    xytext=(6, 6), textcoords='offset points', alpha=0.8)

    if logistic_ok:
        ax.plot(L_fit, rate_fit, 'k-', linewidth=2, alpha=0.7, label='Logistic fit')
        ax.axvline(Lstar_fit, color='gray', linestyle=':', alpha=0.5, label=f'L* = {Lstar_fit:.0f} m (empirical)')

    ax.axhline(0.5, color='#2ecc71', linestyle='--', alpha=0.5, label='50% success threshold')

    x_fit = np.linspace(100, 2400, 100)
    ax.plot(x_fit, slope * x_fit + intercept, 'b--', alpha=0.4, label=f'Linear (R²={r_value**2:.2f})')

    ax.set_xlabel('Approach Straight Length (m)', fontsize=13)
    ax.set_ylabel('Overtaking Success Rate', fontsize=13)
    ax.set_title('Overtaking Success Rate vs. Straight Length', fontsize=14)
    ax.legend(fontsize=10, loc='lower right')
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.15, 0.65)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'test2_success_vs_straight.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()

    result = {
        'spearman_rho': rho, 'spearman_p': p_value,
        'linear_r2': r_value**2, 'linear_p': p_ols,
    }
    if logistic_ok:
        result['logistic_Lstar'] = Lstar_fit
        result['logistic_Lstar_se'] = perr[2]
    return result


# ─────────────────────────────────────────────────────
# Test 3: Corner radius suppresses overtaking
# ─────────────────────────────────────────────────────

def test_corner_effect():
    """
    Theory predicts: larger corner radius → less braking → leader's line
    advantage persists → lower success rate. Also: controlling for straight
    length, tighter corners should show higher success.
    """
    print("\n" + "="*70)
    print("TEST 3: Corner Radius Effect on Overtaking Success")
    print("="*70)

    radii = np.array([z.corner_radius for z in OVERTAKING_ZONES])
    rates = np.array([z.overtake_success_rate for z in OVERTAKING_ZONES])
    lengths = np.array([z.straight_length for z in OVERTAKING_ZONES])
    names = [f"{z.country} T{z.corner_number}" for z in OVERTAKING_ZONES]

    # Raw correlation
    rho_raw, p_raw = stats.spearmanr(radii, rates)
    print(f"Raw Spearman (radius vs rate): ρ = {rho_raw:.3f}, p = {p_raw:.4f}")

    # Partial correlation: control for straight length
    # Use residuals method
    slope_rl, intercept_rl, _, _, _ = stats.linregress(lengths, rates)
    slope_rr, intercept_rr, _, _, _ = stats.linregress(lengths, radii)
    rates_resid = rates - (slope_rl * lengths + intercept_rl)
    radii_resid = radii - (slope_rr * lengths + intercept_rr)
    rho_partial, p_partial = stats.spearmanr(radii_resid, rates_resid)
    print(f"Partial Spearman (controlling for L): ρ = {rho_partial:.3f}, p = {p_partial:.4f}")

    # Theory: compute equity ratio for each zone
    equities = []
    car = CarParams()
    for z in OVERTAKING_ZONES:
        try:
            result = theoretical_equity(z, car)
            equities.append(result['equity_ratio'])
        except Exception as e:
            equities.append(np.nan)
    equities = np.array(equities)

    # Combined predictor: L/R ratio (straight-to-corner ratio)
    lr_ratio = lengths / radii
    rho_lr, p_lr = stats.spearmanr(lr_ratio, rates)
    print(f"\nL/R ratio vs success rate: ρ = {rho_lr:.3f}, p = {p_lr:.4f}")
    print("  (Theory predicts this is a key dimensionless group)")

    # Plot
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))

    ax = axes[0]
    sc = ax.scatter(radii, rates, c=lengths, cmap='viridis', s=100, zorder=5,
                    edgecolors='black', linewidth=0.5)
    for i, name in enumerate(names):
        ax.annotate(name, (radii[i], rates[i]), fontsize=7,
                    xytext=(5, 5), textcoords='offset points', alpha=0.8)
    plt.colorbar(sc, ax=ax, label='Straight Length (m)')
    ax.set_xlabel('Corner Radius (m)', fontsize=12)
    ax.set_ylabel('Success Rate', fontsize=12)
    ax.set_title('Corner Radius vs. Success Rate', fontsize=13)
    ax.grid(True, alpha=0.3)

    ax = axes[1]
    ax.scatter(lr_ratio, rates, c='#9b59b6', s=100, zorder=5,
               edgecolors='black', linewidth=0.5)
    for i, name in enumerate(names):
        ax.annotate(name, (lr_ratio[i], rates[i]), fontsize=7,
                    xytext=(5, 5), textcoords='offset points', alpha=0.8)
    sl, ic, rv, pv, _ = stats.linregress(lr_ratio, rates)
    x_fit = np.linspace(min(lr_ratio), max(lr_ratio), 100)
    ax.plot(x_fit, sl * x_fit + ic, 'k--', alpha=0.5, label=f'R²={rv**2:.2f}')
    ax.set_xlabel('L/R Ratio (dimensionless)', fontsize=12)
    ax.set_ylabel('Success Rate', fontsize=12)
    ax.set_title(f'L/R Ratio vs. Success (ρ={rho_lr:.2f})', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    ax = axes[2]
    valid = ~np.isnan(equities)
    if np.sum(valid) > 2:
        ax.scatter(equities[valid], rates[valid], c='#e67e22', s=100, zorder=5,
                   edgecolors='black', linewidth=0.5)
        for i in range(len(names)):
            if valid[i]:
                ax.annotate(names[i], (equities[i], rates[i]), fontsize=7,
                            xytext=(5, 5), textcoords='offset points', alpha=0.8)
        rho_eq, p_eq = stats.spearmanr(equities[valid], rates[valid])
        sl2, ic2, rv2, _, _ = stats.linregress(equities[valid], rates[valid])
        x_eq = np.linspace(min(equities[valid]), max(equities[valid]), 100)
        ax.plot(x_eq, sl2 * x_eq + ic2, 'k--', alpha=0.5, label=f'R²={rv2**2:.2f}')
        ax.axvline(1.0, color='gray', linestyle=':', alpha=0.5, label='ℰ=1 (equity)')
        ax.set_xlabel('Theoretical Equity Ratio ℰ', fontsize=12)
        ax.set_ylabel('Observed Success Rate', fontsize=12)
        ax.set_title(f'Theory Equity vs. Observed (ρ={rho_eq:.2f})', fontsize=13)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        print(f"\nEquity ratio vs success rate: ρ = {rho_eq:.3f}, p = {p_eq:.4f}")

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'test3_corner_effect.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()

    return {
        'rho_raw': rho_raw, 'p_raw': p_raw,
        'rho_partial': rho_partial, 'p_partial': p_partial,
        'rho_lr': rho_lr, 'p_lr': p_lr,
    }


# ─────────────────────────────────────────────────────
# Test 4: Speed trap data validation
# ─────────────────────────────────────────────────────

def test_speed_traps():
    """
    Theory predicts: ~15-25 km/h speed differential with DRS+slipstream.
    Also: differential should increase with closer following (lower gap).
    """
    print("\n" + "="*70)
    print("TEST 4: Speed Trap Data Validation")
    print("="*70)

    drs_diffs = [m.speed_diff for m in SPEED_TRAP_DATA if m.drs_active]
    nodrs_diffs = [m.speed_diff for m in SPEED_TRAP_DATA if not m.drs_active]
    all_diffs = [m.speed_diff for m in SPEED_TRAP_DATA]
    gaps = [m.gap_seconds for m in SPEED_TRAP_DATA if m.drs_active]
    drs_diffs_arr = np.array(drs_diffs)
    gaps_arr = np.array(gaps)

    print(f"With DRS: n={len(drs_diffs)}, mean={np.mean(drs_diffs):.1f} km/h, "
          f"std={np.std(drs_diffs):.1f} km/h")
    print(f"Without DRS: n={len(nodrs_diffs)}, mean={np.mean(nodrs_diffs):.1f} km/h, "
          f"std={np.std(nodrs_diffs):.1f} km/h")
    print(f"Theory predicts: ~15-25 km/h with DRS+slipstream")

    # T-test: DRS vs no-DRS
    t_stat, p_ttest = stats.ttest_ind(drs_diffs, nodrs_diffs)
    print(f"\nDRS effect: t={t_stat:.2f}, p={p_ttest:.4f}")
    print(f"  Mean DRS boost: {np.mean(drs_diffs) - np.mean(nodrs_diffs):.1f} km/h")

    # Gap vs differential (closer following → more tow)
    rho_gap, p_gap = stats.spearmanr(gaps_arr, drs_diffs_arr)
    print(f"\nGap vs differential (DRS): ρ = {rho_gap:.3f}, p = {p_gap:.4f}")
    print("  Theory predicts negative correlation (closer = more tow)")

    # Estimate effective slipstream from speed data
    eta_estimates = []
    for m in SPEED_TRAP_DATA:
        if m.speed_follower > m.speed_leader and m.speed_leader > 0:
            ratio = m.speed_leader / m.speed_follower
            eta = 1.0 - ratio**3
            eta_estimates.append(eta)
    print(f"\nEstimated effective η from speed data:")
    print(f"  Mean = {np.mean(eta_estimates):.1%}")
    print(f"  Range = {np.min(eta_estimates):.1%} – {np.max(eta_estimates):.1%}")
    print(f"  Theory uses η₀ = 35% (peak) → effective η ≈ {0.35 * np.exp(-5/8):.1%}")

    # Plot
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))

    ax = axes[0]
    bins = np.arange(0, 30, 2)
    ax.hist(drs_diffs, bins=bins, alpha=0.7, color='#e74c3c', label=f'With DRS (n={len(drs_diffs)})')
    ax.hist(nodrs_diffs, bins=bins, alpha=0.7, color='#3498db', label=f'Without DRS (n={len(nodrs_diffs)})')
    ax.axvline(18.1, color='black', linestyle='--', alpha=0.7, label='Theory baseline (18.1 km/h)')
    ax.set_xlabel('Speed Differential (km/h)', fontsize=12)
    ax.set_ylabel('Count', fontsize=12)
    ax.set_title('Speed Trap Differentials', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    ax = axes[1]
    ax.scatter(gaps_arr, drs_diffs_arr, c='#e74c3c', s=60, alpha=0.7, edgecolors='black', linewidth=0.5)
    sl, ic, rv, _, _ = stats.linregress(gaps_arr, drs_diffs_arr)
    x_fit = np.linspace(0.2, 1.0, 100)
    ax.plot(x_fit, sl * x_fit + ic, 'k--', alpha=0.7, label=f'R²={rv**2:.2f}')
    ax.set_xlabel('Gap (seconds)', fontsize=12)
    ax.set_ylabel('Speed Differential (km/h)', fontsize=12)
    ax.set_title('Closer Following → More Tow', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    ax = axes[2]
    ax.hist(eta_estimates, bins=15, alpha=0.7, color='#2ecc71', edgecolor='black', linewidth=0.5)
    ax.axvline(np.mean(eta_estimates), color='black', linestyle='-', linewidth=2,
               label=f'Mean η = {np.mean(eta_estimates):.1%}')
    ax.axvline(0.35 * np.exp(-5/8), color='red', linestyle='--', linewidth=2,
               label=f'Theory η_eff = {0.35 * np.exp(-5/8):.1%}')
    ax.set_xlabel('Estimated Drag Reduction η', fontsize=12)
    ax.set_ylabel('Count', fontsize=12)
    ax.set_title('Estimated Slipstream Strength', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'test4_speed_traps.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()

    return {
        'mean_drs_diff': np.mean(drs_diffs),
        'mean_nodrs_diff': np.mean(nodrs_diffs),
        'drs_boost': np.mean(drs_diffs) - np.mean(nodrs_diffs),
        'ttest_p': p_ttest,
        'gap_rho': rho_gap, 'gap_p': p_gap,
        'mean_eta': np.mean(eta_estimates),
    }


# ─────────────────────────────────────────────────────
# Test 5: DRS effect on equity boundary
# ─────────────────────────────────────────────────────

def test_drs_effect():
    """
    Theory predicts: DRS shifts the equity boundary to shorter straights
    (DRS ~ additional 10-15% drag reduction).
    """
    print("\n" + "="*70)
    print("TEST 5: DRS Effect on Overtaking Success")
    print("="*70)

    # Compare DRS zones vs non-DRS zones
    drs_zones = [z for z in OVERTAKING_ZONES if z.drs_zone]
    nodrs_zones = [z for z in OVERTAKING_ZONES if not z.drs_zone]

    drs_rates = [z.overtake_success_rate for z in drs_zones]
    nodrs_rates = [z.overtake_success_rate for z in nodrs_zones]

    print(f"DRS zones: n={len(drs_zones)}, mean success = {np.mean(drs_rates):.1%}")
    print(f"Non-DRS zones: n={len(nodrs_zones)}, mean success = {np.mean(nodrs_rates):.1%}")

    if len(nodrs_rates) > 1:
        t_stat, p_val = stats.ttest_ind(drs_rates, nodrs_rates)
        print(f"T-test: t={t_stat:.2f}, p={p_val:.4f}")
    else:
        print("Insufficient non-DRS zones for t-test (only Suzuka hairpin)")
        p_val = np.nan

    # Within DRS zones: does DRS zone length matter?
    drs_lengths = np.array([z.drs_zone_length for z in drs_zones])
    drs_rates_arr = np.array(drs_rates)
    rho_drs, p_drs = stats.spearmanr(drs_lengths, drs_rates_arr)
    print(f"\nDRS zone length vs success: ρ = {rho_drs:.3f}, p = {p_drs:.4f}")

    # From individual events: success rate with/without DRS
    drs_events = [e for e in OVERTAKE_EVENTS if e.drs_used]
    nodrs_events = [e for e in OVERTAKE_EVENTS if not e.drs_used]
    drs_success = np.mean([e.success for e in drs_events])
    nodrs_success = np.mean([e.success for e in nodrs_events]) if nodrs_events else 0

    print(f"\nIndividual events:")
    print(f"  DRS passes: {sum(e.success for e in drs_events)}/{len(drs_events)} "
          f"= {drs_success:.1%}")
    print(f"  Non-DRS passes: {sum(e.success for e in nodrs_events)}/{len(nodrs_events)} "
          f"= {nodrs_success:.1%}")

    # Theoretical: compute equity with and without DRS boost
    car = CarParams()
    L_range = np.linspace(200, 1500, 50)
    equity_nodrs = []
    equity_drs = []

    for L in L_range:
        hairpin = HairpinParams(radius=25, angle=np.pi, track_width=12)
        for eta_0, results in [(0.25, equity_nodrs), (0.40, equity_drs)]:
            slip = SlipstreamParams(eta_0=eta_0)
            track = TrackParams(straight_length=L, exit_length=200, hairpin=hairpin)
            scenario = PassingScenario(car, slip, track)
            try:
                res = scenario.run()
                results.append(res['equity_ratio'])
            except:
                results.append(np.nan)

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    ax = axes[0]
    ax.plot(L_range, equity_nodrs, 'b-', linewidth=2, label='Slipstream only (η₀=25%)')
    ax.plot(L_range, equity_drs, 'r-', linewidth=2, label='Slipstream + DRS (η₀=40%)')
    ax.axhline(1.0, color='black', linestyle='--', alpha=0.5)
    ax.fill_between(L_range, 0.95, 1.05, alpha=0.1, color='green', label='Equity zone (±5%)')

    # Mark observed zones
    for z in OVERTAKING_ZONES:
        color = '#e74c3c' if z.drs_zone else '#3498db'
        marker = 'o' if z.drs_zone else 's'
        try:
            eq = theoretical_equity(z, car)['equity_ratio']
            ax.scatter(z.straight_length, eq, c=color, s=60, marker=marker,
                       zorder=5, edgecolors='black', linewidth=0.5)
        except:
            pass

    ax.set_xlabel('Straight Length (m)', fontsize=12)
    ax.set_ylabel('Equity Ratio ℰ', fontsize=12)
    ax.set_title('DRS Shifts the Equity Boundary', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.85, 1.25)

    ax = axes[1]
    drs_sl = [z.straight_length for z in drs_zones]
    ax.scatter(drs_lengths, drs_rates_arr, c='#e74c3c', s=100, zorder=5,
               edgecolors='black', linewidth=0.5)
    for i, z in enumerate(drs_zones):
        ax.annotate(f"{z.country} T{z.corner_number}", (drs_lengths[i], drs_rates_arr[i]),
                    fontsize=7, xytext=(5, 5), textcoords='offset points', alpha=0.8)
    sl, ic, rv, _, _ = stats.linregress(drs_lengths, drs_rates_arr)
    x_fit = np.linspace(min(drs_lengths), max(drs_lengths), 100)
    ax.plot(x_fit, sl * x_fit + ic, 'k--', alpha=0.5, label=f'R²={rv**2:.2f}')
    ax.set_xlabel('DRS Zone Length (m)', fontsize=12)
    ax.set_ylabel('Overtaking Success Rate', fontsize=12)
    ax.set_title('DRS Zone Length vs Success', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'test5_drs_effect.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()

    return {
        'mean_drs_rate': np.mean(drs_rates),
        'mean_nodrs_rate': np.mean(nodrs_rates) if nodrs_rates else None,
        'drs_length_rho': rho_drs,
        'event_drs_rate': drs_success,
        'event_nodrs_rate': nodrs_success,
    }


# ─────────────────────────────────────────────────────
# Test 6: Nash equilibrium prediction (inside dominance)
# ─────────────────────────────────────────────────────

def test_inside_dominance():
    """
    Game theory predicts: inside dive is the dominant trailer strategy.
    Observed data should show overwhelming inside-line preference.
    """
    print("\n" + "="*70)
    print("TEST 6: Inside Line Dominance (Nash Equilibrium)")
    print("="*70)

    inside = [e for e in OVERTAKE_EVENTS if e.attacker_position == "inside"]
    outside = [e for e in OVERTAKE_EVENTS if e.attacker_position == "outside"]
    switchback = [e for e in OVERTAKE_EVENTS if e.attacker_position == "switchback"]

    n_total = len(OVERTAKE_EVENTS)
    print(f"Attack position distribution:")
    print(f"  Inside: {len(inside)}/{n_total} = {len(inside)/n_total:.1%}")
    print(f"  Outside: {len(outside)}/{n_total} = {len(outside)/n_total:.1%}")
    if switchback:
        print(f"  Switchback: {len(switchback)}/{n_total} = {len(switchback)/n_total:.1%}")
    print(f"Theory predicts: inside dive as Nash equilibrium strategy")

    # Success rate by position
    inside_success = np.mean([e.success for e in inside]) if inside else 0
    outside_success = np.mean([e.success for e in outside]) if outside else 0
    print(f"\nSuccess rates:")
    print(f"  Inside: {sum(e.success for e in inside)}/{len(inside)} = {inside_success:.1%}")
    print(f"  Outside: {sum(e.success for e in outside)}/{len(outside)} = {outside_success:.1%}")

    # Chi-squared test for inside vs outside success
    if outside:
        inside_counts = [sum(e.success for e in inside), len(inside) - sum(e.success for e in inside)]
        outside_counts = [sum(e.success for e in outside), len(outside) - sum(e.success for e in outside)]
        chi2, p_chi = stats.chi2_contingency([inside_counts, outside_counts])[:2]
        print(f"Chi² test (inside vs outside success): χ²={chi2:.2f}, p={p_chi:.4f}")
    else:
        p_chi = np.nan

    # Speed differential by position
    inside_diffs = [e.estimated_speed_diff for e in inside]
    outside_diffs = [e.estimated_speed_diff for e in outside]
    print(f"\nMean speed diff — inside: {np.mean(inside_diffs):.1f}, outside: {np.mean(outside_diffs):.1f}")

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    ax = axes[0]
    categories = ['Inside', 'Outside']
    counts = [len(inside), len(outside)]
    success = [inside_success, outside_success]
    x = np.arange(len(categories))
    width = 0.35
    bars1 = ax.bar(x - width/2, counts, width, color=['#e74c3c', '#3498db'],
                   edgecolor='black', linewidth=0.5, label='Total attempts')
    ax2 = ax.twinx()
    bars2 = ax2.bar(x + width/2, [s*100 for s in success], width,
                    color=['#e74c3c', '#3498db'], alpha=0.5,
                    edgecolor='black', linewidth=0.5, label='Success %', hatch='//')
    ax.set_ylabel('Number of Attempts', fontsize=12)
    ax2.set_ylabel('Success Rate (%)', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=12)
    ax.set_title('Attack Position: Frequency & Success', fontsize=13)
    ax.legend(loc='upper left', fontsize=10)
    ax2.legend(loc='upper right', fontsize=10)

    ax = axes[1]
    # Success rate vs speed diff, colored by position
    for e in inside:
        color = '#2ecc71' if e.success else '#e74c3c'
        ax.scatter(e.estimated_speed_diff, 0.5 + 0.3 * np.random.randn(),
                   c=color, s=50, alpha=0.6, marker='o')
    for e in outside:
        color = '#2ecc71' if e.success else '#e74c3c'
        ax.scatter(e.estimated_speed_diff, -0.5 + 0.3 * np.random.randn(),
                   c=color, s=50, alpha=0.6, marker='s')
    ax.axhline(0, color='gray', linestyle='-', alpha=0.3)
    ax.set_yticks([-0.5, 0.5])
    ax.set_yticklabels(['Outside', 'Inside'], fontsize=12)
    ax.set_xlabel('Speed Differential (km/h)', fontsize=12)
    ax.set_title('Outcome by Position & Speed Diff', fontsize=13)
    # Legend
    ax.scatter([], [], c='#2ecc71', s=50, label='Success')
    ax.scatter([], [], c='#e74c3c', s=50, label='Failed')
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3, axis='x')

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'test6_inside_dominance.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()

    return {
        'inside_fraction': len(inside) / n_total,
        'inside_success': inside_success,
        'outside_success': outside_success,
        'chi2_p': p_chi,
    }


# ─────────────────────────────────────────────────────
# Test 7: Logistic regression — success probability model
# ─────────────────────────────────────────────────────

def test_logistic_model():
    """
    Fit a logistic regression to individual overtaking events:
    P(success) = logistic(β₀ + β₁·speed_diff + β₂·position)

    Compare fitted coefficients to theoretical predictions.
    """
    print("\n" + "="*70)
    print("TEST 7: Logistic Regression on Individual Events")
    print("="*70)

    # Encode data
    speed_diffs = np.array([e.estimated_speed_diff for e in OVERTAKE_EVENTS])
    is_inside = np.array([1.0 if e.attacker_position == "inside" else 0.0 for e in OVERTAKE_EVENTS])
    is_drs = np.array([1.0 if e.drs_used else 0.0 for e in OVERTAKE_EVENTS])
    success = np.array([1.0 if e.success else 0.0 for e in OVERTAKE_EVENTS])

    # Simple logistic: P(success) = sigmoid(b0 + b1*speed_diff)
    def neg_log_likelihood(params, X, y):
        z = X @ params
        z = np.clip(z, -500, 500)
        p = 1.0 / (1.0 + np.exp(-z))
        p = np.clip(p, 1e-10, 1 - 1e-10)
        return -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))

    # Design matrix: [1, speed_diff, is_inside]
    X = np.column_stack([np.ones(len(speed_diffs)), speed_diffs, is_inside])

    from scipy.optimize import minimize
    result = minimize(neg_log_likelihood, [0, 0, 0], args=(X, success), method='Nelder-Mead')
    b0, b1, b2 = result.x

    print(f"Logistic regression coefficients:")
    print(f"  β₀ (intercept) = {b0:.3f}")
    print(f"  β₁ (speed_diff) = {b1:.3f}  [per km/h]")
    print(f"  β₂ (inside) = {b2:.3f}")
    print(f"\nInterpretation:")
    print(f"  Each km/h of speed advantage increases log-odds by {b1:.3f}")
    print(f"  Inside position increases log-odds by {b2:.3f}")
    print(f"  → Inside equivalent to {b2/b1:.1f} km/h of speed advantage")

    # Critical speed differential for 50% success
    # 0 = b0 + b1*v + b2*1 => v = -(b0+b2)/b1
    v_crit_inside = -(b0 + b2) / b1 if b1 != 0 else np.nan
    v_crit_outside = -b0 / b1 if b1 != 0 else np.nan
    print(f"\n50% success threshold:")
    print(f"  Inside dive: {v_crit_inside:.1f} km/h speed advantage needed")
    print(f"  Outside pass: {v_crit_outside:.1f} km/h speed advantage needed")

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    ax = axes[0]
    v_range = np.linspace(0, 25, 200)
    p_inside = 1.0 / (1.0 + np.exp(-(b0 + b1 * v_range + b2)))
    p_outside = 1.0 / (1.0 + np.exp(-(b0 + b1 * v_range)))

    ax.plot(v_range, p_inside, 'r-', linewidth=2, label='Inside dive')
    ax.plot(v_range, p_outside, 'b-', linewidth=2, label='Outside pass')
    ax.axhline(0.5, color='gray', linestyle='--', alpha=0.5)

    # Scatter observed (jittered)
    for e in OVERTAKE_EVENTS:
        color = '#e74c3c' if e.attacker_position == "inside" else '#3498db'
        y = float(e.success) + 0.05 * np.random.randn()
        ax.scatter(e.estimated_speed_diff, y, c=color, s=30, alpha=0.3, zorder=3)

    ax.set_xlabel('Speed Differential (km/h)', fontsize=12)
    ax.set_ylabel('P(Success)', fontsize=12)
    ax.set_title('Logistic Model: Success Probability', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(-0.1, 1.1)

    # Binned success rates
    ax = axes[1]
    bins = [0, 8, 12, 16, 20, 30]
    bin_centers = []
    bin_rates = []
    bin_se = []
    for i in range(len(bins) - 1):
        mask = (speed_diffs >= bins[i]) & (speed_diffs < bins[i+1])
        if np.sum(mask) > 0:
            rate = np.mean(success[mask])
            n = np.sum(mask)
            se = np.sqrt(rate * (1 - rate) / n) if n > 1 else 0
            bin_centers.append((bins[i] + bins[i+1]) / 2)
            bin_rates.append(rate)
            bin_se.append(se)

    ax.errorbar(bin_centers, bin_rates, yerr=bin_se, fmt='ko', markersize=10,
                capsize=5, linewidth=2, label='Observed (binned)')
    ax.plot(v_range, 1.0 / (1.0 + np.exp(-(b0 + b1 * v_range + b2))),
            'r--', alpha=0.7, label='Logistic fit (inside)')
    ax.axhline(0.5, color='gray', linestyle='--', alpha=0.3)
    ax.set_xlabel('Speed Differential (km/h)', fontsize=12)
    ax.set_ylabel('Observed Success Rate', fontsize=12)
    ax.set_title('Binned Success Rate vs Speed Diff', fontsize=13)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0, 1)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'test7_logistic_model.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()

    return {
        'beta_intercept': b0, 'beta_speed': b1, 'beta_inside': b2,
        'v_crit_inside': v_crit_inside, 'v_crit_outside': v_crit_outside,
        'inside_equiv_kmh': b2 / b1 if b1 != 0 else np.nan,
    }


# ─────────────────────────────────────────────────────
# Test 8: Comprehensive theory-vs-observation summary
# ─────────────────────────────────────────────────────

def test_comprehensive_comparison():
    """
    For each overtaking zone, compare theoretical prediction against
    observed success rate. Compute overall calibration.
    """
    print("\n" + "="*70)
    print("TEST 8: Comprehensive Theory vs. Observation")
    print("="*70)

    car = CarParams()
    results = []

    for z in OVERTAKING_ZONES:
        try:
            eq_result = theoretical_equity(z, car)
            eq = eq_result['equity_ratio']
            # Map equity to predicted success rate
            # Use simple logistic mapping: rate = 1/(1+exp(-k*(E-1)))
            # Calibrate: equity=1 → 50%, equity=1.1 → ~70%
            k = 15.0  # steepness parameter (to be fitted)
            predicted_rate = 1.0 / (1.0 + np.exp(-k * (eq - 1.0)))
        except:
            eq = np.nan
            predicted_rate = np.nan

        results.append({
            'zone': f"{z.country} T{z.corner_number}",
            'equity': eq,
            'predicted_rate': predicted_rate,
            'observed_rate': z.overtake_success_rate,
            'straight_length': z.straight_length,
            'corner_radius': z.corner_radius,
        })

    # Filter valid results
    valid = [r for r in results if not np.isnan(r['equity'])]

    if valid:
        predicted = np.array([r['predicted_rate'] for r in valid])
        observed = np.array([r['observed_rate'] for r in valid])

        # Optimize the mapping steepness
        from scipy.optimize import minimize_scalar
        equities = np.array([r['equity'] for r in valid])

        def mapping_error(k):
            pred = 1.0 / (1.0 + np.exp(-k * (equities - 1.0)))
            return np.mean((pred - observed)**2)

        opt = minimize_scalar(mapping_error, bounds=(1, 100), method='bounded')
        k_opt = opt.x
        predicted_opt = 1.0 / (1.0 + np.exp(-k_opt * (equities - 1.0)))

        rmse = np.sqrt(np.mean((predicted_opt - observed)**2))
        rho, p = stats.spearmanr(equities, observed)

        print(f"Optimal mapping steepness k = {k_opt:.1f}")
        print(f"RMSE (predicted vs observed rate) = {rmse:.3f}")
        print(f"Rank correlation (equity vs observed): ρ = {rho:.3f}, p = {p:.4f}")

        print(f"\n{'Zone':<25} {'ℰ':>6} {'Pred':>6} {'Obs':>6} {'Δ':>7}")
        print("-" * 55)
        for r in valid:
            pred = 1.0 / (1.0 + np.exp(-k_opt * (r['equity'] - 1.0)))
            delta = pred - r['observed_rate']
            print(f"{r['zone']:<25} {r['equity']:6.3f} {pred:6.1%} {r['observed_rate']:6.1%} {delta:+6.1%}")

        # Plot
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        ax = axes[0]
        ax.scatter(equities, observed, c='#e74c3c', s=100, zorder=5,
                   edgecolors='black', linewidth=0.5)
        for r in valid:
            ax.annotate(r['zone'], (r['equity'], r['observed_rate']),
                        fontsize=7, xytext=(5, 5), textcoords='offset points', alpha=0.8)

        eq_range = np.linspace(min(equities) - 0.02, max(equities) + 0.02, 200)
        pred_curve = 1.0 / (1.0 + np.exp(-k_opt * (eq_range - 1.0)))
        ax.plot(eq_range, pred_curve, 'k-', linewidth=2, alpha=0.7,
                label=f'Logistic map (k={k_opt:.0f})')
        ax.axvline(1.0, color='gray', linestyle=':', alpha=0.5)
        ax.axhline(0.5, color='gray', linestyle=':', alpha=0.5)
        ax.set_xlabel('Theoretical Equity Ratio ℰ', fontsize=12)
        ax.set_ylabel('Observed Success Rate', fontsize=12)
        ax.set_title(f'Theory → Observation (ρ={rho:.2f}, RMSE={rmse:.3f})', fontsize=13)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        ax = axes[1]
        ax.scatter(predicted_opt, observed, c='#3498db', s=100, zorder=5,
                   edgecolors='black', linewidth=0.5)
        for i, r in enumerate(valid):
            ax.annotate(r['zone'], (predicted_opt[i], r['observed_rate']),
                        fontsize=7, xytext=(5, 5), textcoords='offset points', alpha=0.8)
        lim = [0.15, 0.65]
        ax.plot(lim, lim, 'k--', alpha=0.5, label='Perfect calibration')
        ax.set_xlabel('Predicted Success Rate', fontsize=12)
        ax.set_ylabel('Observed Success Rate', fontsize=12)
        ax.set_title('Calibration Plot', fontsize=13)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.set_xlim(lim)
        ax.set_ylim(lim)
        ax.set_aspect('equal')

        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / 'test8_comprehensive.png', dpi=FIGURE_DPI, bbox_inches='tight')
        plt.close()

        return {
            'k_optimal': k_opt,
            'rmse': rmse,
            'spearman_rho': rho,
            'spearman_p': p,
        }

    return {}


# ─────────────────────────────────────────────────────
# Test 9: Stratified analysis (ecological fallacy check)
# ─────────────────────────────────────────────────────

def test_stratified_analysis():
    """
    Addresses the ecological fallacy critique: does the equity interpretation
    hold within homogeneous subgroups, or only in aggregate?

    Stratifies by:
      (a) DRS usage
      (b) Speed differential (proxy for pace delta)
      (c) Era (pre/post 2022 ground-effect regulations)
      (d) L/R ratio of overtaking zones
    """
    print("\n" + "="*70)
    print("TEST 9: Stratified Analysis (Ecological Fallacy Check)")
    print("="*70)

    results = {}

    # ── (a) Stratify individual events by DRS usage ──
    print("\n--- (a) Stratification by DRS usage ---")
    drs_events = [e for e in OVERTAKE_EVENTS if e.drs_used]
    nodrs_events = [e for e in OVERTAKE_EVENTS if not e.drs_used]

    drs_n = len(drs_events)
    nodrs_n = len(nodrs_events)
    drs_rate = np.mean([e.success for e in drs_events]) if drs_n > 0 else 0.0
    nodrs_rate = np.mean([e.success for e in nodrs_events]) if nodrs_n > 0 else 0.0

    print(f"  DRS events:     n={drs_n}, success rate={drs_rate:.1%}")
    print(f"  Non-DRS events: n={nodrs_n}, success rate={nodrs_rate:.1%}")

    results['drs_n'] = drs_n
    results['nodrs_n'] = nodrs_n
    results['drs_rate'] = drs_rate
    results['nodrs_rate'] = nodrs_rate

    # ── (b) Stratify by speed differential ──
    print("\n--- (b) Stratification by speed differential ---")
    speed_diffs = np.array([e.estimated_speed_diff for e in OVERTAKE_EVENTS])
    successes = np.array([float(e.success) for e in OVERTAKE_EVENTS])

    low_mask = speed_diffs <= 10
    med_mask = (speed_diffs > 10) & (speed_diffs <= 16)
    high_mask = speed_diffs > 16

    strata_speed = {}
    for label, mask in [("Low (<=10 km/h)", low_mask),
                        ("Medium (11-16 km/h)", med_mask),
                        ("High (>16 km/h)", high_mask)]:
        n = int(np.sum(mask))
        rate = float(np.mean(successes[mask])) if n > 0 else 0.0
        strata_speed[label] = {'n': n, 'rate': rate}
        print(f"  {label}: n={n}, success rate={rate:.1%}")

    results['strata_speed'] = strata_speed

    # Chi-squared test across speed strata
    observed_table = []
    for label in strata_speed:
        s = strata_speed[label]
        if s['n'] > 0:
            n_success = int(round(s['rate'] * s['n']))
            n_fail = s['n'] - n_success
            observed_table.append([n_success, n_fail])

    if len(observed_table) >= 2:
        chi2_speed, p_speed = stats.chi2_contingency(observed_table)[:2]
        print(f"  Chi-squared across speed strata: chi2={chi2_speed:.2f}, p={p_speed:.4f}")
        print(f"  -> {'Significant' if p_speed < 0.05 else 'Not significant'} difference across strata")
    else:
        chi2_speed, p_speed = np.nan, np.nan

    results['chi2_speed'] = chi2_speed
    results['p_speed'] = p_speed

    # ── (c) Stratify by era ──
    print("\n--- (c) Stratification by era ---")
    pre2022 = [e for e in OVERTAKE_EVENTS if e.year <= 2021]
    post2022 = [e for e in OVERTAKE_EVENTS if e.year >= 2022]

    pre_n = len(pre2022)
    post_n = len(post2022)
    pre_rate = np.mean([e.success for e in pre2022]) if pre_n > 0 else 0.0
    post_rate = np.mean([e.success for e in post2022]) if post_n > 0 else 0.0

    print(f"  Pre-2022 (pre ground-effect):  n={pre_n}, success rate={pre_rate:.1%}")
    print(f"  Post-2022 (ground-effect era): n={post_n}, success rate={post_rate:.1%}")

    results['pre2022_n'] = pre_n
    results['post2022_n'] = post_n
    results['pre2022_rate'] = pre_rate
    results['post2022_rate'] = post_rate

    # ── (d) Stratify overtaking zones by L/R ratio ──
    print("\n--- (d) Stratification of overtaking zones by L/R ratio ---")
    lr_ratios = np.array([z.straight_length / z.corner_radius for z in OVERTAKING_ZONES])
    zone_rates = np.array([z.overtake_success_rate for z in OVERTAKING_ZONES])

    low_lr_mask = lr_ratios < 20
    med_lr_mask = (lr_ratios >= 20) & (lr_ratios <= 40)
    high_lr_mask = lr_ratios > 40

    strata_lr = {}
    for label, mask in [("Low L/R (<20)", low_lr_mask),
                        ("Medium L/R (20-40)", med_lr_mask),
                        ("High L/R (>40)", high_lr_mask)]:
        n = int(np.sum(mask))
        mean_rate = float(np.mean(zone_rates[mask])) if n > 0 else 0.0
        strata_lr[label] = {'n': n, 'mean_rate': mean_rate}
        print(f"  {label}: n={n} zones, mean success rate={mean_rate:.1%}")

    results['strata_lr'] = strata_lr

    # ── Assessment ──
    print("\n--- Overall assessment ---")
    # Check if equity interpretation (success ~40-55%) holds within each stratum
    equity_within_drs = 0.25 <= drs_rate <= 0.65
    equity_within_nodrs = nodrs_n < 3 or (0.05 <= nodrs_rate <= 0.50)
    speed_varies = p_speed < 0.05 if not np.isnan(p_speed) else False

    if speed_varies:
        print("  SUCCESS RATE VARIES SIGNIFICANTLY across speed-differential strata.")
        print("  This means the aggregate equity result is partly driven by mixing")
        print("  fast-on-slow passes (high success) with equal-pace battles (low success).")
        print("  -> Ecological fallacy is a REAL concern for aggregate interpretation.")
        equity_holds_within = False
    else:
        print("  Success rate does NOT vary significantly across speed-differential strata.")
        print("  The equity interpretation is robust to stratification.")
        equity_holds_within = True

    # Check L/R strata
    lr_rates = [strata_lr[k]['mean_rate'] for k in strata_lr if strata_lr[k]['n'] > 0]
    if len(lr_rates) >= 2:
        lr_spread = max(lr_rates) - min(lr_rates)
        print(f"  L/R ratio strata spread: {lr_spread:.1%}")
        if lr_spread > 0.15:
            print("  -> Substantial variation across L/R strata; zone geometry matters.")
        else:
            print("  -> Moderate variation; equity interpretation broadly consistent.")

    results['equity_holds_within_strata'] = equity_holds_within

    # ── Generate summary figure ──
    fig, axes = plt.subplots(2, 2, figsize=(14, 11))

    # (a) DRS stratification
    ax = axes[0, 0]
    categories = ['DRS', 'No DRS']
    counts = [drs_n, nodrs_n]
    rates = [drs_rate, nodrs_rate]
    x = np.arange(len(categories))
    bars = ax.bar(x, rates, color=['#e74c3c', '#3498db'],
                  edgecolor='black', linewidth=0.5, width=0.5)
    for i, (bar, n) in enumerate(zip(bars, counts)):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
                f'n={n}', ha='center', fontsize=10, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=12)
    ax.set_ylabel('Success Rate', fontsize=12)
    ax.set_title('(a) Success Rate by DRS Usage', fontsize=13)
    ax.set_ylim(0, max(rates) + 0.15)
    ax.axhline(0.5, color='gray', linestyle='--', alpha=0.4)
    ax.grid(True, alpha=0.3, axis='y')

    # (b) Speed differential strata
    ax = axes[0, 1]
    labels_speed = list(strata_speed.keys())
    n_speed = [strata_speed[k]['n'] for k in labels_speed]
    r_speed = [strata_speed[k]['rate'] for k in labels_speed]
    x = np.arange(len(labels_speed))
    bars = ax.bar(x, r_speed, color=['#2ecc71', '#f39c12', '#9b59b6'],
                  edgecolor='black', linewidth=0.5, width=0.5)
    for i, (bar, n) in enumerate(zip(bars, n_speed)):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
                f'n={n}', ha='center', fontsize=10, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(['Low\n(<=10)', 'Med\n(11-16)', 'High\n(>16)'], fontsize=10)
    ax.set_xlabel('Speed Differential (km/h)', fontsize=12)
    ax.set_ylabel('Success Rate', fontsize=12)
    p_label = f'p={p_speed:.3f}' if not np.isnan(p_speed) else 'N/A'
    ax.set_title(f'(b) Success by Speed Diff ({p_label})', fontsize=13)
    ax.set_ylim(0, max(r_speed) + 0.15)
    ax.axhline(0.5, color='gray', linestyle='--', alpha=0.4)
    ax.grid(True, alpha=0.3, axis='y')

    # (c) Era stratification
    ax = axes[1, 0]
    categories = ['Pre-2022', 'Post-2022']
    counts = [pre_n, post_n]
    rates_era = [pre_rate, post_rate]
    x = np.arange(len(categories))
    bars = ax.bar(x, rates_era, color=['#1abc9c', '#e67e22'],
                  edgecolor='black', linewidth=0.5, width=0.5)
    for i, (bar, n) in enumerate(zip(bars, counts)):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
                f'n={n}', ha='center', fontsize=10, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=12)
    ax.set_ylabel('Success Rate', fontsize=12)
    ax.set_title('(c) Success Rate by Era', fontsize=13)
    ax.set_ylim(0, max(rates_era) + 0.15)
    ax.axhline(0.5, color='gray', linestyle='--', alpha=0.4)
    ax.grid(True, alpha=0.3, axis='y')

    # (d) L/R ratio strata (zone-level)
    ax = axes[1, 1]
    labels_lr = list(strata_lr.keys())
    n_lr = [strata_lr[k]['n'] for k in labels_lr]
    r_lr = [strata_lr[k]['mean_rate'] for k in labels_lr]
    x = np.arange(len(labels_lr))
    bars = ax.bar(x, r_lr, color=['#3498db', '#e74c3c', '#2ecc71'],
                  edgecolor='black', linewidth=0.5, width=0.5)
    for i, (bar, n) in enumerate(zip(bars, n_lr)):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
                f'n={n}', ha='center', fontsize=10, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(['Low\n(<20)', 'Med\n(20-40)', 'High\n(>40)'], fontsize=10)
    ax.set_xlabel('L/R Ratio', fontsize=12)
    ax.set_ylabel('Mean Success Rate', fontsize=12)
    ax.set_title('(d) Zone Success by L/R Ratio', fontsize=13)
    ax.set_ylim(0, max(r_lr) + 0.15 if r_lr else 1.0)
    ax.axhline(0.5, color='gray', linestyle='--', alpha=0.4)
    ax.grid(True, alpha=0.3, axis='y')

    plt.suptitle('Stratified Analysis: Does Equity Hold Within Subgroups?',
                 fontsize=15, fontweight='bold', y=1.01)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'test9_stratified.png', dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()

    return results


# ─────────────────────────────────────────────────────
# Main: run all tests and produce summary
# ─────────────────────────────────────────────────────

def main():
    print("="*70)
    print("EMPIRICAL VALIDATION OF SLIPSTREAM PASSING EQUITY THEORY")
    print("="*70)

    from data import get_zone_summary
    get_zone_summary()

    results = {}
    results['test1'] = test_speed_differential()
    results['test2'] = test_success_vs_straight()
    results['test3'] = test_corner_effect()
    results['test4'] = test_speed_traps()
    results['test5'] = test_drs_effect()
    results['test6'] = test_inside_dominance()
    results['test7'] = test_logistic_model()
    results['test8'] = test_comprehensive_comparison()
    results['test9'] = test_stratified_analysis()

    # ── Summary ──
    print("\n" + "="*70)
    print("SUMMARY OF EMPIRICAL VALIDATION")
    print("="*70)

    tests = [
        ("Speed diff ∝ straight length",
         results['test1']['spearman_p'] < 0.05,
         f"ρ={results['test1']['spearman_rho']:.2f}, p={results['test1']['spearman_p']:.4f}"),
        ("Success rate ∝ straight length",
         results['test2']['spearman_p'] < 0.05,
         f"ρ={results['test2']['spearman_rho']:.2f}, p={results['test2']['spearman_p']:.4f}"),
        ("L/R ratio predicts success",
         results['test3']['p_lr'] < 0.05,
         f"ρ={results['test3']['rho_lr']:.2f}, p={results['test3']['p_lr']:.4f}"),
        ("Speed diff matches theory (~15-25 km/h)",
         12 < results['test4']['mean_drs_diff'] < 28,
         f"mean={results['test4']['mean_drs_diff']:.1f} km/h"),
        ("DRS boosts speed diff",
         results['test4']['ttest_p'] < 0.05,
         f"boost={results['test4']['drs_boost']:.1f} km/h, p={results['test4']['ttest_p']:.4f}"),
        ("Inside dive dominates (Nash)",
         results['test6']['inside_fraction'] > 0.7,
         f"inside={results['test6']['inside_fraction']:.0%}"),
        ("Speed diff predicts success (logistic)",
         results['test7']['beta_speed'] > 0,
         f"β={results['test7']['beta_speed']:.3f} per km/h"),
        ("Theory equity ↔ observed rate",
         results['test8'].get('spearman_p', 1) < 0.05,
         f"ρ={results['test8'].get('spearman_rho', 0):.2f}, RMSE={results['test8'].get('rmse', 99):.3f}"),
        ("Equity robust to stratification",
         results['test9'].get('equity_holds_within_strata', False),
         f"speed-strata χ² p={results['test9'].get('p_speed', np.nan):.4f}"),
    ]

    n_pass = 0
    for name, passed, detail in tests:
        status = "PASS" if passed else "FAIL"
        if passed:
            n_pass += 1
        print(f"  [{status}] {name}")
        print(f"         {detail}")

    print(f"\n  RESULT: {n_pass}/{len(tests)} tests support the theory")

    if n_pass >= 6:
        print("\n  CONCLUSION: Strong empirical support for slipstream passing equity theory.")
        print("  The theoretical model's key predictions are validated by observed F1 data.")
    elif n_pass >= 4:
        print("\n  CONCLUSION: Moderate empirical support. Most predictions hold, but some")
        print("  discrepancies suggest the model captures dominant effects while missing")
        print("  secondary factors.")
    else:
        print("\n  CONCLUSION: Weak empirical support. The theoretical model may need revision.")

    return results


if __name__ == "__main__":
    main()
