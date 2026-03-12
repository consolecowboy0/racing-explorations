"""
Pop-science visualizations for the slipstream equity article.
Magazine-quality charts: clean, colorful, immediately readable.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, Arc, FancyBboxPatch
from matplotlib.gridspec import GridSpec
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path

from data import OVERTAKING_ZONES, SPEED_TRAP_DATA, OVERTAKE_EVENTS
from simulation import (
    CarParams, SlipstreamParams, HairpinParams, TrackParams,
    StraightAccelModel, BrakingModel, RacingLineModel, PassingScenario, RHO_AIR
)

OUTPUT = Path(__file__).parent
DPI = 250

# ── Style ──
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Helvetica', 'Arial'],
    'font.size': 11,
    'axes.titlesize': 16,
    'axes.titleweight': 'bold',
    'axes.labelsize': 13,
    'figure.facecolor': '#fafafa',
    'axes.facecolor': '#fafafa',
    'axes.edgecolor': '#cccccc',
    'axes.grid': True,
    'grid.alpha': 0.25,
    'grid.color': '#999999',
})

# Color palette
RED = '#E63946'
BLUE = '#457B9D'
GREEN = '#2A9D8F'
GOLD = '#E9C46A'
DARK = '#1D3557'
LIGHT = '#F1FAEE'
ORANGE = '#F4A261'
PURPLE = '#6A4C93'


# ═══════════════════════════════════════════════════════
# CHART 1: "The Two Advantages" — Visual explainer
# ═══════════════════════════════════════════════════════

def chart_two_advantages():
    """
    Bird's-eye view of the hairpin showing:
    - Trailing car's speed advantage (slipstream arrow)
    - Leading car's line advantage (wider arc)
    Annotated like a magazine infographic.
    """
    fig, ax = plt.subplots(figsize=(12, 9))
    ax.set_aspect('equal')

    # Track geometry
    R_center = 25  # hairpin radius
    W = 12          # track width
    R_inner = R_center - W / 2
    R_outer = R_center + W / 2
    cx, cy = 0, 0  # hairpin center

    # Draw track surface
    theta = np.linspace(-np.pi/2, np.pi/2, 200)
    for r in np.linspace(R_inner, R_outer, 80):
        ax.plot(cx + r * np.cos(theta), cy + r * np.sin(theta),
                color='#d4d4d4', linewidth=0.4, zorder=0)

    # Track edges
    ax.plot(cx + R_inner * np.cos(theta), cy + R_inner * np.sin(theta),
            color='#333', linewidth=2.5, zorder=2)
    ax.plot(cx + R_outer * np.cos(theta), cy + R_outer * np.sin(theta),
            color='#333', linewidth=2.5, zorder=2)

    # Kerbs
    n_kerb = 30
    for i in range(n_kerb):
        t1 = -np.pi/2 + i * np.pi / n_kerb
        t2 = t1 + np.pi / n_kerb / 2
        ts = np.linspace(t1, t2, 20)
        color = RED if i % 2 == 0 else 'white'
        ax.plot(cx + (R_inner - 0.8) * np.cos(ts), cy + (R_inner - 0.8) * np.sin(ts),
                color=color, linewidth=4, zorder=1, solid_capstyle='butt')

    # Straights (entry and exit)
    straight_len = 45
    ax.fill_between([R_inner, R_outer], [-straight_len, -straight_len], [0, 0],
                    color='#e8e8e8', zorder=0)
    ax.fill_between([-R_outer, -R_inner], [0, 0], [straight_len, straight_len],
                    color='#e8e8e8', zorder=0)
    ax.plot([R_inner, R_inner], [-straight_len, 0], color='#333', linewidth=2.5, zorder=2)
    ax.plot([R_outer, R_outer], [-straight_len, 0], color='#333', linewidth=2.5, zorder=2)
    ax.plot([-R_outer, -R_outer], [0, straight_len], color='#333', linewidth=2.5, zorder=2)
    ax.plot([-R_inner, -R_inner], [0, straight_len], color='#333', linewidth=2.5, zorder=2)

    # ── LEADER'S LINE (optimal: wide arc) ──
    R_opt = 31.0
    theta_line = np.linspace(-np.pi/2, np.pi/2, 100)
    x_lead = cx + R_opt * np.cos(theta_line)
    y_lead = cy + R_opt * np.sin(theta_line)
    # Extend into straights
    x_full_lead = np.concatenate([[R_opt], x_lead, [-R_opt]])
    y_full_lead = np.concatenate([[-straight_len * 0.7], y_lead, [straight_len * 0.7]])
    ax.plot(x_full_lead, y_full_lead, color=BLUE, linewidth=4, zorder=5,
            solid_capstyle='round', label='Leader (wide line)')
    # Arrow
    ax.annotate('', xy=(-R_opt, straight_len * 0.6), xytext=(-R_opt, straight_len * 0.3),
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=3), zorder=6)

    # ── TRAILER'S LINE (inside dive) ──
    R_sub = 22.0
    x_trail = cx + R_sub * np.cos(theta_line)
    y_trail = cy + R_sub * np.sin(theta_line)
    x_full_trail = np.concatenate([[R_inner + 2], x_trail, [-(R_inner + 2)]])
    y_full_trail = np.concatenate([[-straight_len * 0.7], y_trail, [straight_len * 0.7]])
    ax.plot(x_full_trail, y_full_trail, color=RED, linewidth=4, linestyle='--', zorder=5,
            solid_capstyle='round', label='Trailer (inside dive)')
    ax.annotate('', xy=(-(R_inner+2), straight_len * 0.6),
                xytext=(-(R_inner+2), straight_len * 0.3),
                arrowprops=dict(arrowstyle='->', color=RED, lw=3), zorder=6)

    # ── Car icons (rectangles) ──
    def draw_car(ax, x, y, color, label, angle=0):
        car_w, car_h = 2.5, 4.5
        rect = mpatches.FancyBboxPatch(
            (x - car_w/2, y - car_h/2), car_w, car_h,
            boxstyle="round,pad=0.3", facecolor=color, edgecolor='white',
            linewidth=2, zorder=10, transform=matplotlib.transforms.Affine2D().rotate_deg_around(x, y, angle) + ax.transData
        )
        ax.add_patch(rect)

    draw_car(ax, R_opt, -straight_len * 0.5, BLUE, 'Leader')
    draw_car(ax, R_inner + 2, -straight_len * 0.5 + 6, RED, 'Trailer')

    # ── SLIPSTREAM VISUALIZATION ──
    # Wavy lines behind leader
    for offset in [-1.2, 0, 1.2]:
        ys = np.linspace(-straight_len * 0.5 - 5, -straight_len * 0.5 - 18, 50)
        xs = R_opt + offset + 0.8 * np.sin(ys * 0.8)
        ax.plot(xs, ys, color=BLUE, alpha=0.25, linewidth=2, zorder=3)

    # ── ANNOTATIONS ──

    # Speed advantage callout
    ax.annotate(
        'SPEED ADVANTAGE\nSlipstream: +15 km/h\nfrom reduced drag',
        xy=(R_inner + 2, -straight_len * 0.5 + 9),
        xytext=(R_outer + 12, -straight_len * 0.3),
        fontsize=12, fontweight='bold', color=RED,
        ha='left', va='center',
        arrowprops=dict(arrowstyle='->', color=RED, lw=2,
                        connectionstyle='arc3,rad=-0.2'),
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                  edgecolor=RED, alpha=0.95),
        zorder=15
    )

    # Line advantage callout
    ax.annotate(
        'LINE ADVANTAGE\nWider arc = faster corner\n+9 km/h through hairpin',
        xy=(R_opt * np.cos(np.pi/6), R_opt * np.sin(np.pi/6)),
        xytext=(R_outer + 12, R_center + 5),
        fontsize=12, fontweight='bold', color=BLUE,
        ha='left', va='center',
        arrowprops=dict(arrowstyle='->', color=BLUE, lw=2,
                        connectionstyle='arc3,rad=-0.2'),
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                  edgecolor=BLUE, alpha=0.95),
        zorder=15
    )

    # Arc length annotation
    ax.annotate(
        'BUT: shorter path\n(76 m vs 97 m)',
        xy=(R_sub * np.cos(np.pi/4), R_sub * np.sin(np.pi/4)),
        xytext=(-R_outer - 18, R_center + 5),
        fontsize=11, fontweight='bold', color=RED,
        ha='center', va='center',
        arrowprops=dict(arrowstyle='->', color=RED, lw=2,
                        connectionstyle='arc3,rad=0.3'),
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                  edgecolor=RED, alpha=0.95),
        zorder=15
    )

    # Title and labels
    ax.set_title('Two Advantages Collide at the Hairpin', fontsize=20, pad=20,
                 fontweight='bold', color=DARK)

    # Legend
    legend = ax.legend(loc='lower left', fontsize=13, framealpha=0.95,
                       edgecolor='#ccc', fancybox=True)

    ax.set_xlim(-R_outer - 25, R_outer + 35)
    ax.set_ylim(-straight_len - 5, straight_len + 5)
    ax.axis('off')

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart1_two_advantages.png', dpi=DPI, bbox_inches='tight',
                facecolor='#fafafa')
    plt.close()
    print("  Chart 1: Two Advantages")


# ═══════════════════════════════════════════════════════
# CHART 2: "The Great Cancellation" — advantage decomposition
# ═══════════════════════════════════════════════════════

def chart_cancellation():
    """
    Clean waterfall/bar chart showing how the three phases
    add up to near-zero net advantage.
    """
    fig, ax = plt.subplots(figsize=(10, 7))

    phases = ['Braking\nPhase', 'Corner\nPhase', 'Exit\nPhase']
    advantages = [-364, +524, -123]  # ms, positive = favors trailer
    total = sum(advantages)
    colors = [BLUE, RED, BLUE]
    labels_val = [f'{a:+d} ms' for a in advantages]

    # Waterfall
    bottom = 0
    positions = [0, 1, 2]
    for i, (pos, adv) in enumerate(zip(positions, advantages)):
        bar_bottom = bottom if adv >= 0 else bottom + adv
        ax.bar(pos, abs(adv), bottom=bar_bottom, color=colors[i],
               width=0.6, edgecolor='white', linewidth=2, zorder=3)
        # Value label
        text_y = bar_bottom + abs(adv) / 2
        ax.text(pos, text_y, labels_val[i], ha='center', va='center',
                fontsize=15, fontweight='bold', color='white', zorder=4)
        bottom += adv

    # Total bar
    total_color = RED if total > 0 else BLUE
    ax.bar(3.5, abs(total), bottom=0 if total >= 0 else total,
           color=total_color, width=0.6, edgecolor='white', linewidth=2,
           zorder=3, alpha=0.8, hatch='///')
    ax.text(3.5, total / 2, f'NET\n{total:+d} ms', ha='center', va='center',
            fontsize=14, fontweight='bold', color='white', zorder=4)

    # Favors labels
    ax.text(-0.7, -450, 'Favors\nLeader', fontsize=11, color=BLUE,
            fontweight='bold', ha='center', va='top')
    ax.text(-0.7, 450, 'Favors\nTrailer', fontsize=11, color=RED,
            fontweight='bold', ha='center', va='bottom')

    ax.axhline(0, color='#333', linewidth=1.5, zorder=2)
    ax.set_xticks([0, 1, 2, 3.5])
    ax.set_xticklabels(phases + ['Total'], fontsize=13)
    ax.set_ylabel('Time Advantage (milliseconds)', fontsize=13)
    ax.set_title('The Great Cancellation', fontsize=20,
                 fontweight='bold', color=DARK, pad=15)
    ax.set_ylim(-550, 650)

    # Explanatory text
    ax.text(0, -420, 'Trailer brakes\nfrom higher speed', ha='center',
            fontsize=9, color=BLUE, style='italic', alpha=0.8)
    ax.text(1, 570, 'Inside arc is\n21 meters shorter', ha='center',
            fontsize=9, color=RED, style='italic', alpha=0.8)
    ax.text(2, -180, 'Leader exits\nfaster', ha='center',
            fontsize=9, color=BLUE, style='italic', alpha=0.8)

    # Big conclusion
    ax.text(3.5, -480,
            'After 600 meters of straight\nand a full hairpin:\njust 38 milliseconds apart.',
            ha='center', fontsize=11, color=DARK, style='italic',
            bbox=dict(boxstyle='round,pad=0.5', facecolor=LIGHT, edgecolor='#ccc'))

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart2_cancellation.png', dpi=DPI, bbox_inches='tight',
                facecolor='#fafafa')
    plt.close()
    print("  Chart 2: The Great Cancellation")


# ═══════════════════════════════════════════════════════
# CHART 3: "The One Number That Rules Them All" — L/R ratio
# ═══════════════════════════════════════════════════════

def chart_lr_ratio():
    """
    L/R ratio vs overtaking success rate with real circuit labels.
    The money chart: L/R ratio vs success.
    """
    fig, ax = plt.subplots(figsize=(12, 8))

    lr = np.array([z.straight_length / z.corner_radius for z in OVERTAKING_ZONES])
    rates = np.array([z.overtake_success_rate for z in OVERTAKING_ZONES])
    names = []
    for z in OVERTAKING_ZONES:
        short = z.circuit.split()[-1] if len(z.circuit.split()) > 1 else z.circuit[:8]
        names.append(f"{z.country} T{z.corner_number}")

    # Fit line
    from scipy import stats as sp_stats
    slope, intercept, r_value, p_val, _ = sp_stats.linregress(lr, rates)

    # Background zones
    ax.axhspan(0.0, 0.30, alpha=0.07, color=BLUE, zorder=0)
    ax.axhspan(0.30, 0.45, alpha=0.05, color=GOLD, zorder=0)
    ax.axhspan(0.45, 0.70, alpha=0.07, color=RED, zorder=0)

    ax.text(2, 0.24, 'LEADER TERRITORY', fontsize=10, color=BLUE,
            fontweight='bold', alpha=0.5)
    ax.text(2, 0.37, 'CONTESTED ZONE', fontsize=10, color='#9a7700',
            fontweight='bold', alpha=0.5)
    ax.text(2, 0.53, 'TRAILER TERRITORY', fontsize=10, color=RED,
            fontweight='bold', alpha=0.5)

    # Fit
    x_fit = np.linspace(0, max(lr) * 1.1, 100)
    y_fit = slope * x_fit + intercept
    ax.plot(x_fit, y_fit, color=DARK, linewidth=2, alpha=0.6, linestyle='--', zorder=3)

    # Data points
    for i, z in enumerate(OVERTAKING_ZONES):
        color = RED if rates[i] >= 0.45 else (BLUE if rates[i] < 0.30 else ORANGE)
        size = 100 + z.overtake_attempts_per_race * 15  # size = frequency
        ax.scatter(lr[i], rates[i], c=color, s=size, zorder=5,
                   edgecolors='white', linewidth=1.5, alpha=0.9)

    # Labels (positioned to avoid overlap)
    highlights = {
        'Azerbaijan T1': (-12, 12),
        'China T14': (-12, -18),
        'Japan T11': (10, 8),
        'Hungary T1': (10, -5),
        'Australia T1': (-12, 12),
        'Mexico T1': (10, 8),
        'Bahrain T1': (10, -12),
        'Canada T10': (-15, 12),
        'Spain T1': (10, 8),
        'Brazil T4': (-12, -16),
    }
    for i, name in enumerate(names):
        if name in highlights:
            dx, dy = highlights[name]
            ax.annotate(name, (lr[i], rates[i]), fontsize=9,
                        xytext=(dx, dy), textcoords='offset points',
                        fontweight='bold', color=DARK,
                        arrowprops=dict(arrowstyle='-', color='#999', lw=0.8))

    # Stats box
    ax.text(0.97, 0.05,
            f'Correlation: r = {r_value:.2f}\n(p = {p_val:.4f})\n\n'
            f'One simple ratio\npredicts overtaking\nbetter than any\nsingle variable alone.',
            transform=ax.transAxes, fontsize=11, va='bottom', ha='right',
            bbox=dict(boxstyle='round,pad=0.6', facecolor='white',
                      edgecolor=DARK, alpha=0.95),
            color=DARK, linespacing=1.4)

    ax.set_xlabel('L/R Ratio  (Straight Length / Corner Radius)', fontsize=14)
    ax.set_ylabel('Overtaking Success Rate', fontsize=14)
    ax.set_title('The One Ratio That Predicts Every Pass',
                 fontsize=20, fontweight='bold', color=DARK, pad=15)
    ax.set_xlim(0, max(lr) * 1.1)
    ax.set_ylim(0.15, 0.65)

    # Format y-axis as percentages
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart3_lr_ratio.png', dpi=DPI, bbox_inches='tight',
                facecolor='#fafafa')
    plt.close()
    print("  Chart 3: L/R Ratio")


# ═══════════════════════════════════════════════════════
# CHART 4: "Inside or Die" — Nash equilibrium visualization
# ═══════════════════════════════════════════════════════

def chart_inside_outside():
    """
    Clean comparison of inside vs outside pass success.
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={'width_ratios': [1, 1.2]})

    inside = [e for e in OVERTAKE_EVENTS if e.attacker_position == "inside"]
    outside = [e for e in OVERTAKE_EVENTS if e.attacker_position == "outside"]

    # Panel 1: Pie chart of attack direction
    ax = axes[0]
    sizes = [len(inside), len(outside)]
    explode = (0.03, 0.08)
    wedges, texts, autotexts = ax.pie(
        sizes, labels=['Inside Dive', 'Outside'],
        autopct='%1.0f%%', startangle=90, colors=[RED, BLUE],
        explode=explode, textprops={'fontsize': 14, 'fontweight': 'bold'},
        wedgeprops={'edgecolor': 'white', 'linewidth': 3}
    )
    for t in autotexts:
        t.set_fontsize(16)
        t.set_color('white')
        t.set_fontweight('bold')
    ax.set_title('Where Do Drivers Attack?', fontsize=16, fontweight='bold',
                 color=DARK, pad=15)

    # Panel 2: Success rate comparison
    ax = axes[1]
    inside_rate = np.mean([e.success for e in inside])
    outside_rate = np.mean([e.success for e in outside])

    bars = ax.bar(['Inside\nDive', 'Outside\nPass'], [inside_rate * 100, outside_rate * 100],
                  color=[RED, BLUE], width=0.5, edgecolor='white', linewidth=3, zorder=3)

    ax.text(0, inside_rate * 100 + 3, f'{inside_rate:.0%}', ha='center',
            fontsize=24, fontweight='bold', color=RED, zorder=4)
    ax.text(1, outside_rate * 100 + 3, f'{outside_rate:.0%}', ha='center',
            fontsize=24, fontweight='bold', color=BLUE, zorder=4)

    # Sample sizes
    ax.text(0, inside_rate * 100 / 2, f'{sum(e.success for e in inside)}/{len(inside)}',
            ha='center', fontsize=13, color='white', fontweight='bold', zorder=4)
    ax.text(1, 1.5, f'{sum(e.success for e in outside)}/{len(outside)}',
            ha='center', fontsize=13, color='white', fontweight='bold', zorder=4)

    ax.set_ylabel('Success Rate (%)', fontsize=13)
    ax.set_title('And How Often Does It Work?', fontsize=16,
                 fontweight='bold', color=DARK, pad=15)
    ax.set_ylim(0, 80)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    fig.suptitle('Game Theory Was Right: Inside Dive Dominates',
                 fontsize=20, fontweight='bold', color=DARK, y=1.02)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart4_inside_vs_outside.png', dpi=DPI, bbox_inches='tight',
                facecolor='#fafafa')
    plt.close()
    print("  Chart 4: Inside vs Outside")


# ═══════════════════════════════════════════════════════
# CHART 5: "The DRS Debate" — speed differential with/without
# ═══════════════════════════════════════════════════════

def chart_drs():
    """
    Speed differential histograms: DRS vs no DRS, with theory overlay.
    """
    fig, ax = plt.subplots(figsize=(11, 7))

    drs = [m.speed_diff for m in SPEED_TRAP_DATA if m.drs_active]
    nodrs = [m.speed_diff for m in SPEED_TRAP_DATA if not m.drs_active]

    bins = np.arange(0, 28, 2)
    ax.hist(drs, bins=bins, alpha=0.85, color=RED, edgecolor='white',
            linewidth=1.5, label=f'Slipstream + DRS (n={len(drs)})', zorder=3)
    ax.hist(nodrs, bins=bins, alpha=0.85, color=BLUE, edgecolor='white',
            linewidth=1.5, label=f'Slipstream only (n={len(nodrs)})', zorder=3)

    # Theory line
    ax.axvline(18.1, color=DARK, linewidth=2, linestyle='--', zorder=4,
               label='Theory prediction (18.1 km/h)')

    # Mean lines
    ax.axvline(np.mean(drs), color=RED, linewidth=2, linestyle=':', zorder=4, alpha=0.7)
    ax.axvline(np.mean(nodrs), color=BLUE, linewidth=2, linestyle=':', zorder=4, alpha=0.7)

    # Annotations
    ax.annotate(f'Mean with DRS:\n{np.mean(drs):.0f} km/h',
                xy=(np.mean(drs), 6.5), xytext=(np.mean(drs) + 4, 8),
                fontsize=12, fontweight='bold', color=RED,
                arrowprops=dict(arrowstyle='->', color=RED, lw=2),
                bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                          edgecolor=RED, alpha=0.9))

    ax.annotate(f'Without DRS:\n{np.mean(nodrs):.0f} km/h',
                xy=(np.mean(nodrs), 2.5), xytext=(np.mean(nodrs) + 3, 5),
                fontsize=12, fontweight='bold', color=BLUE,
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=2),
                bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                          edgecolor=BLUE, alpha=0.9))

    # DRS boost annotation
    boost = np.mean(drs) - np.mean(nodrs)
    mid = (np.mean(drs) + np.mean(nodrs)) / 2
    ax.annotate('', xy=(np.mean(drs), 4), xytext=(np.mean(nodrs), 4),
                arrowprops=dict(arrowstyle='<->', color=GREEN, lw=2.5))
    ax.text(mid, 4.4, f'DRS boost:\n+{boost:.0f} km/h', ha='center',
            fontsize=11, fontweight='bold', color=GREEN)

    ax.set_xlabel('Speed Advantage of Trailing Car (km/h)', fontsize=14)
    ax.set_ylabel('Number of Observations', fontsize=14)
    ax.set_title('How Much Faster Is the Car Behind?',
                 fontsize=20, fontweight='bold', color=DARK, pad=15)
    ax.legend(fontsize=12, framealpha=0.95, edgecolor='#ccc', loc='upper right')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_xlim(0, 26)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart5_drs_speed.png', dpi=DPI, bbox_inches='tight',
                facecolor='#fafafa')
    plt.close()
    print("  Chart 5: DRS Speed Differential")


# ═══════════════════════════════════════════════════════
# CHART 6: "The Equity Map" — success rate across circuits
# ═══════════════════════════════════════════════════════

def chart_circuit_map():
    """
    Horizontal bar chart of all circuits, sorted by success rate,
    colored by the L/R ratio. Immediately readable.
    """
    fig, ax = plt.subplots(figsize=(12, 10))

    # Sort by success rate
    zones_sorted = sorted(OVERTAKING_ZONES, key=lambda z: z.overtake_success_rate)

    names = [f"{z.country} T{z.corner_number}" for z in zones_sorted]
    rates = [z.overtake_success_rate for z in zones_sorted]
    lr_ratios = [z.straight_length / z.corner_radius for z in zones_sorted]
    straights = [z.straight_length for z in zones_sorted]

    # Color by L/R
    norm = plt.Normalize(vmin=min(lr_ratios), vmax=max(lr_ratios))
    cmap = LinearSegmentedColormap.from_list('equity', [BLUE, GOLD, RED])
    colors = [cmap(norm(lr)) for lr in lr_ratios]

    bars = ax.barh(range(len(names)), [r * 100 for r in rates], color=colors,
                   edgecolor='white', linewidth=1.5, height=0.7, zorder=3)

    # Labels
    for i, (rate, name, lr, sl) in enumerate(zip(rates, names, lr_ratios, straights)):
        ax.text(rate * 100 + 1, i, f'{rate:.0%}', va='center', fontsize=11,
                fontweight='bold', color=DARK)
        ax.text(max(rates) * 100 + 10, i,
                f'L={sl:.0f}m  R={zones_sorted[i].corner_radius:.0f}m  L/R={lr:.0f}',
                va='center', fontsize=9, color='#666', family='monospace')

    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, fontsize=11)
    ax.set_xlabel('Overtaking Success Rate (%)', fontsize=14)
    ax.set_title('Every F1 Braking Zone, Ranked',
                 fontsize=20, fontweight='bold', color=DARK, pad=15)

    ax.axvline(50, color='#333', linewidth=1, linestyle='--', alpha=0.4, zorder=2)
    ax.text(51, len(names) - 0.5, '50% = coin flip', fontsize=10,
            color='#666', style='italic')

    # Colorbar
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=ax, pad=0.15, aspect=30, shrink=0.6)
    cbar.set_label('L/R Ratio', fontsize=12)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_xlim(0, max(rates) * 100 + 35)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart6_circuit_ranking.png', dpi=DPI, bbox_inches='tight',
                facecolor='#fafafa')
    plt.close()
    print("  Chart 6: Circuit Ranking")


# ═══════════════════════════════════════════════════════
# CHART 7: "The Equity Surface" — simplified heatmap
# ═══════════════════════════════════════════════════════

def chart_equity_surface():
    """
    Simplified equity surface: who has the advantage as a function
    of straight length and slipstream strength?
    """
    fig, ax = plt.subplots(figsize=(11, 8))

    car = CarParams()
    eta_range = np.linspace(0.10, 0.50, 40)
    L_range = np.linspace(200, 1500, 40)
    equity = np.zeros((len(eta_range), len(L_range)))

    for i, eta in enumerate(eta_range):
        for j, L in enumerate(L_range):
            try:
                slip = SlipstreamParams(eta_0=eta)
                hairpin = HairpinParams(radius=25, angle=np.pi, track_width=12)
                track = TrackParams(straight_length=L, exit_length=200, hairpin=hairpin)
                scenario = PassingScenario(car, slip, track)
                result = scenario.run()
                equity[i, j] = result['equity_ratio']
            except:
                equity[i, j] = np.nan

    cmap = LinearSegmentedColormap.from_list('equity_div',
        [BLUE, '#adc4d4', 'white', '#d4a0a0', RED])

    im = ax.pcolormesh(L_range, eta_range * 100, equity,
                       cmap=cmap, vmin=0.95, vmax=1.05, shading='gouraud', zorder=1)

    # Equity contour
    cs = ax.contour(L_range, eta_range * 100, equity, levels=[1.0],
                    colors=['black'], linewidths=[3], zorder=3)
    ax.clabel(cs, fmt='EQUITY LINE', fontsize=11, manual=[(800, 38)])

    # Real circuits
    for z in OVERTAKING_ZONES:
        eta_eff = z.estimated_slipstream_pct * 100
        if z.straight_length <= 1500 and 10 <= eta_eff <= 50:
            ax.plot(z.straight_length, eta_eff, 'ko', markersize=8, zorder=5)
            ax.annotate(f"{z.country[:3]}",
                        (z.straight_length, eta_eff),
                        fontsize=7, fontweight='bold', color='white',
                        xytext=(3, 3), textcoords='offset points',
                        bbox=dict(boxstyle='round,pad=0.15', facecolor='black', alpha=0.7))

    # Labels
    ax.text(350, 15, 'LEADER\nFAVORED', fontsize=16, fontweight='bold',
            color=BLUE, alpha=0.6, ha='center')
    ax.text(1300, 45, 'TRAILER\nFAVORED', fontsize=16, fontweight='bold',
            color=RED, alpha=0.6, ha='center')

    cbar = plt.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cbar.set_label('Equity Ratio  (>1 = trailer advantage)', fontsize=12)

    ax.set_xlabel('Approach Straight Length (meters)', fontsize=14)
    ax.set_ylabel('Slipstream Drag Reduction (%)', fontsize=14)
    ax.set_title('The Equity Map: Who Has the Advantage?',
                 fontsize=20, fontweight='bold', color=DARK, pad=15)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart7_equity_surface.png', dpi=DPI, bbox_inches='tight',
                facecolor='#fafafa')
    plt.close()
    print("  Chart 7: Equity Surface")


# ═══════════════════════════════════════════════════════
# CHART 8: "The Speed Story" — speed profiles through maneuver
# ═══════════════════════════════════════════════════════

def chart_speed_story():
    """
    Realistic speed-vs-distance telemetry through the full overtaking maneuver.
    Smooth, continuous traces modeled on real F1 onboard data:
    - Approach: gradual acceleration flattening near terminal velocity
    - Braking: hard initial deceleration easing into trail braking
    - Corner: speed dips to apex minimum, then rises on exit (no flat line)
    - Exit: progressive throttle application
    """
    fig, ax = plt.subplots(figsize=(13, 7))

    car = CarParams()
    slip = SlipstreamParams(eta_0=0.35)
    hairpin = HairpinParams(radius=25, angle=np.pi, track_width=12)

    rl = RacingLineModel(hairpin)
    R_opt = rl.optimal_radius()
    R_sub = rl.suboptimal_radius(0.7)
    v_apex_lead = rl.cornering_speed(R_opt, car.tire_mu)
    v_apex_trail = rl.cornering_speed(R_sub, car.tire_mu)

    traces = {}  # store metadata for annotations

    for role, drag_red, v_apex, R_corner, color, label in [
        ('leader', 0.0, v_apex_lead, R_opt, BLUE, 'Leader (wide line)'),
        ('trailer', slip.eta, v_apex_trail, R_sub, RED, 'Trailer (inside dive)'),
    ]:
        # ── Phase 1: Approach straight (600 m) ──
        accel = StraightAccelModel(car, drag_reduction=drag_red)
        res = accel.simulate_straight(80.0, 600)
        v_end = res['final_speed']  # m/s at braking point

        # ── Phase 2: Braking ──
        # Brake from v_end down to corner-entry speed (above apex —
        # the driver continues trail-braking into the corner).
        v_corner_entry = v_apex * 1.15  # arrive at turn-in ~15% above apex speed
        brake = BrakingModel(car)
        s_brake = brake.braking_distance_analytical(v_end, v_corner_entry)

        n_brake = 200
        d_brake = np.linspace(0, s_brake, n_brake)
        k = brake.k
        Fb = car.max_brake_force
        v_brake = np.sqrt(np.maximum(
            (Fb + k * v_end**2) * np.exp(-2 * k * d_brake / car.mass) / k - Fb / k,
            v_corner_entry**2
        ))

        # ── Phase 3: Corner arc — realistic speed profile ──
        # In real telemetry the car decelerates into the apex (trail braking)
        # then accelerates out (progressive throttle). Minimum speed at ~42%
        # of the arc (slightly before geometric center, as the driver begins
        # to unwind the steering and apply power past the clipping point).
        arc_length = R_corner * np.pi
        n_corner = 120
        d_corner = np.linspace(0, arc_length, n_corner)
        frac = d_corner / arc_length

        apex_pos = 0.42  # apex location as fraction of arc
        v_entry = v_corner_entry
        v_exit_corner = v_apex * 1.10  # slight acceleration by corner exit

        v_corner_arr = np.empty(n_corner)
        for i, f in enumerate(frac):
            if f <= apex_pos:
                # Entry → apex: smooth deceleration (trail braking)
                t = f / apex_pos
                blend = 0.5 * (1.0 - np.cos(np.pi * t))  # S-curve 0→1
                v_corner_arr[i] = v_entry * (1.0 - blend) + v_apex * blend
            else:
                # Apex → exit: smooth acceleration (progressive throttle)
                t = (f - apex_pos) / (1.0 - apex_pos)
                blend = 0.5 * (1.0 - np.cos(np.pi * t))  # S-curve 0→1
                v_corner_arr[i] = v_apex * (1.0 - blend) + v_exit_corner * blend

        # ── Phase 4: Exit straight (200 m) with traction-limited ramp ──
        # At corner exit the car is still turning — the driver can't use
        # full power immediately.  Model a progressive throttle ramp over
        # the first ~40 m as the steering unwinds.
        exit_length = 200.0
        ramp_dist = 40.0  # meters to reach full power
        k_drag = 0.5 * RHO_AIR * car.drag_coeff * car.frontal_area
        dt_exit = 0.001
        v_cur = v_exit_corner
        d_exit_arr, v_exit_arr = [0.0], [v_cur]
        s_ex = 0.0
        while s_ex < exit_length:
            pf = 1.0
            if s_ex < ramp_dist:
                pf = 0.25 + 0.75 * 0.5 * (1 - np.cos(np.pi * s_ex / ramp_dist))
            if v_cur > 1.0:
                F_drive = min(car.max_power * pf / v_cur,
                              car.tire_mu * car.mass * 9.81 * pf)
            else:
                F_drive = car.tire_mu * car.mass * 9.81 * pf
            F_d = k_drag * v_cur ** 2
            a_ex = max((F_drive - F_d) / car.mass, 0.0)
            v_new = v_cur + a_ex * dt_exit
            ds = 0.5 * (v_cur + v_new) * dt_exit
            s_ex += ds
            v_cur = v_new
            d_exit_arr.append(s_ex)
            v_exit_arr.append(v_cur)
        d_exit_arr = np.array(d_exit_arr)
        v_exit_arr = np.array(v_exit_arr)

        # ── Build single continuous trace ──
        offset_brake = 600.0
        offset_corner = offset_brake + s_brake
        offset_exit = offset_corner + arc_length

        all_d = np.concatenate([
            res['distance'],
            d_brake + offset_brake,
            d_corner + offset_corner,
            d_exit_arr + offset_exit,
        ])
        all_v_kmh = np.concatenate([
            res['speed'] * 3.6,
            v_brake * 3.6,
            v_corner_arr * 3.6,
            v_exit_arr * 3.6,
        ])

        ax.plot(all_d, all_v_kmh, color=color, linewidth=3, zorder=4, label=label)

        traces[role] = {
            'v_end': v_end, 'v_apex': v_apex,
            'offset_brake': offset_brake, 'offset_corner': offset_corner,
            'offset_exit': offset_exit, 's_brake': s_brake,
            'arc_length': arc_length, 'total_end': offset_exit + 200,
            'apex_pos': apex_pos,
        }

    # ── Phase backgrounds (based on leader geometry) ──
    tl = traces['leader']
    phase_defs = [
        (0, 600, '#e8f4e8', 'APPROACH\nSTRAIGHT'),
        (600, tl['offset_corner'], '#f4e8e8', 'BRAKING &\nTURN-IN'),
        (tl['offset_corner'], tl['offset_exit'], '#e8e8f4', 'HAIRPIN'),
        (tl['offset_exit'], tl['total_end'], '#f4f4e8', 'EXIT'),
    ]
    for x1, x2, bg_color, phase_label in phase_defs:
        ax.axvspan(x1, x2, alpha=0.3, color=bg_color, zorder=0)
        ax.text((x1 + x2) / 2, 365, phase_label, ha='center', fontsize=10,
                fontweight='bold', color='#555', alpha=0.7)

    # ── Annotations: straight-end speeds ──
    v_lead_kmh = traces['leader']['v_end'] * 3.6
    v_trail_kmh = traces['trailer']['v_end'] * 3.6
    ax.annotate(f'{v_lead_kmh:.0f} km/h',
                xy=(595, v_lead_kmh), xytext=(500, v_lead_kmh + 18),
                fontsize=10, fontweight='bold', color=BLUE,
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=1.5))
    ax.annotate(f'{v_trail_kmh:.0f} km/h',
                xy=(595, v_trail_kmh), xytext=(500, v_trail_kmh - 22),
                fontsize=10, fontweight='bold', color=RED,
                arrowprops=dict(arrowstyle='->', color=RED, lw=1.5))

    # Speed gap
    mid_y = (v_lead_kmh + v_trail_kmh) / 2
    gap = v_trail_kmh - v_lead_kmh
    ax.annotate('', xy=(610, v_trail_kmh), xytext=(610, v_lead_kmh),
                arrowprops=dict(arrowstyle='<->', color=GREEN, lw=2))
    ax.text(622, mid_y, f'+{gap:.0f}\nkm/h', fontsize=10, fontweight='bold',
            color=GREEN, va='center')

    # ── Annotation: apex speeds ──
    for role, c in [('leader', BLUE), ('trailer', RED)]:
        tr = traces[role]
        apex_d = tr['offset_corner'] + tr['arc_length'] * tr['apex_pos']
        apex_v = tr['v_apex'] * 3.6
        offset_y = 28 if role == 'leader' else -22
        ax.annotate(f'{apex_v:.0f} km/h',
                    xy=(apex_d, apex_v),
                    xytext=(apex_d + 20, apex_v + offset_y),
                    fontsize=9, fontweight='bold', color=c, alpha=0.85,
                    arrowprops=dict(arrowstyle='->', color=c, lw=1, alpha=0.5))

    ax.set_xlabel('Distance (meters)', fontsize=14)
    ax.set_ylabel('Speed (km/h)', fontsize=14)
    ax.set_title('Anatomy of an Overtake: Speed Through Every Phase',
                 fontsize=20, fontweight='bold', color=DARK, pad=15)
    ax.legend(fontsize=13, loc='center right', framealpha=0.95, edgecolor='#ccc')
    ax.set_ylim(50, 385)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart8_speed_story.png', dpi=DPI, bbox_inches='tight',
                facecolor='#fafafa')
    plt.close()
    print("  Chart 8: Speed Story")


# ═══════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════

def main():
    print("Generating pop-science charts...")
    chart_two_advantages()
    chart_cancellation()
    chart_lr_ratio()
    chart_inside_outside()
    chart_drs()
    chart_circuit_map()
    chart_equity_surface()
    chart_speed_story()
    print(f"\nDone! 8 charts saved to {OUTPUT}")


if __name__ == "__main__":
    main()
