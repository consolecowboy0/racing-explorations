"""
Pop-science visualizations for the slipstream equity article — V2.
Magazine-quality charts: dark theme, bold typography, dramatic styling.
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
from matplotlib.colors import LinearSegmentedColormap, to_rgba
from matplotlib.collections import LineCollection
import matplotlib.patheffects as path_effects
from pathlib import Path

from data import OVERTAKING_ZONES, SPEED_TRAP_DATA, OVERTAKE_EVENTS
from simulation import (
    CarParams, SlipstreamParams, HairpinParams, TrackParams,
    StraightAccelModel, BrakingModel, RacingLineModel, PassingScenario, RHO_AIR
)

OUTPUT = Path(__file__).parent
DPI = 250

# ── Dark Theme ──
BG_DARK = '#1a1a2e'
BG_AXES = '#16213e'
TEXT_LIGHT = '#e8e8e8'
TEXT_DIM = '#8899aa'
GRID_COLOR = '#2a3a5e'

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Helvetica', 'Arial'],
    'font.size': 11,
    'axes.titlesize': 18,
    'axes.titleweight': 'bold',
    'axes.labelsize': 13,
    'axes.labelcolor': TEXT_LIGHT,
    'figure.facecolor': BG_DARK,
    'axes.facecolor': BG_AXES,
    'axes.edgecolor': '#3a4a6e',
    'axes.grid': True,
    'grid.alpha': 0.18,
    'grid.color': GRID_COLOR,
    'grid.linestyle': '--',
    'grid.linewidth': 0.5,
    'xtick.color': TEXT_DIM,
    'ytick.color': TEXT_DIM,
    'text.color': TEXT_LIGHT,
    'legend.facecolor': BG_AXES,
    'legend.edgecolor': '#3a4a6e',
    'legend.labelcolor': TEXT_LIGHT,
})

# Bright accent palette on dark background
RED = '#FF4D6A'
BLUE = '#4DA6FF'
GREEN = '#2AFFB2'
GOLD = '#FFD700'
DARK = '#e0e8f0'
LIGHT = '#1e2a40'
ORANGE = '#FF9F43'
PURPLE = '#B266FF'
CYAN = '#00E5FF'
TEAL = '#2AFFB2'

ANNOTATION_BOX = dict(boxstyle='round,pad=0.5', facecolor='#0d1b2a',
                      edgecolor='#3a4a6e', alpha=0.92)
ANNOTATION_BOX_RED = dict(boxstyle='round,pad=0.5', facecolor='#1a0a12',
                          edgecolor=RED, alpha=0.92)
ANNOTATION_BOX_BLUE = dict(boxstyle='round,pad=0.5', facecolor='#0a121a',
                           edgecolor=BLUE, alpha=0.92)


def _style_spines(ax, visible_left=True, visible_bottom=True):
    """Apply consistent spine styling across all charts."""
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    if visible_left:
        ax.spines['left'].set_color('#3a4a6e')
    else:
        ax.spines['left'].set_visible(False)
    if visible_bottom:
        ax.spines['bottom'].set_color('#3a4a6e')
    else:
        ax.spines['bottom'].set_visible(False)


def _title_with_glow(ax, text, fontsize=22, color=TEXT_LIGHT, y_pad=15):
    """Create a title with a subtle glow effect."""
    t = ax.set_title(text, fontsize=fontsize, fontweight='bold', color=color, pad=y_pad)
    t.set_path_effects([
        path_effects.withStroke(linewidth=3, foreground='#0d1b2a', alpha=0.5),
    ])
    return t


# ===============================================================
# CHART 1: "The Two Advantages" -- Visual explainer
# ===============================================================

def chart_two_advantages():
    """
    Bird's-eye view of the hairpin showing:
    - Trailing car's speed advantage (slipstream arrow)
    - Leading car's line advantage (wider arc)
    """
    fig, ax = plt.subplots(figsize=(12, 9))
    ax.set_aspect('equal')
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)

    # Track geometry
    R_center = 25
    W = 12
    R_inner = R_center - W / 2
    R_outer = R_center + W / 2
    cx, cy = 0, 0

    theta = np.linspace(-np.pi / 2, np.pi / 2, 200)

    # -- Track surface with gradient shading --
    n_bands = 60
    for idx, r in enumerate(np.linspace(R_inner, R_outer, n_bands)):
        frac = idx / n_bands
        # Dark asphalt gradient: center is slightly lighter
        brightness = 0.18 + 0.06 * (1 - abs(frac - 0.5) * 2)
        color = (brightness, brightness, brightness + 0.02)
        ax.plot(cx + r * np.cos(theta), cy + r * np.sin(theta),
                color=color, linewidth=1.2, zorder=0)

    # Track edges (white lines)
    ax.plot(cx + R_inner * np.cos(theta), cy + R_inner * np.sin(theta),
            color='#cccccc', linewidth=2.5, zorder=2)
    ax.plot(cx + R_outer * np.cos(theta), cy + R_outer * np.sin(theta),
            color='#cccccc', linewidth=2.5, zorder=2)

    # -- Kerbs with more detail --
    n_kerb = 35
    for i in range(n_kerb):
        t1 = -np.pi / 2 + i * np.pi / n_kerb
        t2 = t1 + np.pi / n_kerb / 2
        ts = np.linspace(t1, t2, 20)
        color = RED if i % 2 == 0 else '#ffffff'
        # Inner kerb
        ax.plot(cx + (R_inner - 0.8) * np.cos(ts), cy + (R_inner - 0.8) * np.sin(ts),
                color=color, linewidth=5, zorder=1, solid_capstyle='butt')
        # Outer kerb
        ax.plot(cx + (R_outer + 0.8) * np.cos(ts), cy + (R_outer + 0.8) * np.sin(ts),
                color=color, linewidth=5, zorder=1, solid_capstyle='butt')

    # Straights with gradient asphalt
    straight_len = 45
    for idx, x_pos in enumerate(np.linspace(R_inner, R_outer, 40)):
        frac = idx / 40
        brightness = 0.18 + 0.06 * (1 - abs(frac - 0.5) * 2)
        color = (brightness, brightness, brightness + 0.02)
        ax.plot([x_pos, x_pos], [-straight_len, 0], color=color, linewidth=1.0, zorder=0)
        ax.plot([-x_pos, -x_pos], [0, straight_len], color=color, linewidth=1.0, zorder=0)

    # Straight edges
    ax.plot([R_inner, R_inner], [-straight_len, 0], color='#cccccc', linewidth=2.5, zorder=2)
    ax.plot([R_outer, R_outer], [-straight_len, 0], color='#cccccc', linewidth=2.5, zorder=2)
    ax.plot([-R_outer, -R_outer], [0, straight_len], color='#cccccc', linewidth=2.5, zorder=2)
    ax.plot([-R_inner, -R_inner], [0, straight_len], color='#cccccc', linewidth=2.5, zorder=2)

    # -- LEADER'S LINE --
    R_opt = 31.0
    theta_line = np.linspace(-np.pi / 2, np.pi / 2, 100)
    x_lead = cx + R_opt * np.cos(theta_line)
    y_lead = cy + R_opt * np.sin(theta_line)
    x_full_lead = np.concatenate([[R_opt], x_lead, [-R_opt]])
    y_full_lead = np.concatenate([[-straight_len * 0.7], y_lead, [straight_len * 0.7]])
    ax.plot(x_full_lead, y_full_lead, color=BLUE, linewidth=4, zorder=5,
            solid_capstyle='round', label='Leader (wide line)',
            path_effects=[path_effects.withStroke(linewidth=7, foreground=BG_DARK)])
    ax.annotate('', xy=(-R_opt, straight_len * 0.6), xytext=(-R_opt, straight_len * 0.3),
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=3), zorder=6)

    # -- TRAILER'S LINE --
    R_sub = 22.0
    x_trail = cx + R_sub * np.cos(theta_line)
    y_trail = cy + R_sub * np.sin(theta_line)
    x_full_trail = np.concatenate([[R_inner + 2], x_trail, [-(R_inner + 2)]])
    y_full_trail = np.concatenate([[-straight_len * 0.7], y_trail, [straight_len * 0.7]])
    ax.plot(x_full_trail, y_full_trail, color=RED, linewidth=4, linestyle='--', zorder=5,
            solid_capstyle='round', label='Trailer (inside dive)',
            path_effects=[path_effects.withStroke(linewidth=7, foreground=BG_DARK)])
    ax.annotate('', xy=(-(R_inner + 2), straight_len * 0.6),
                xytext=(-(R_inner + 2), straight_len * 0.3),
                arrowprops=dict(arrowstyle='->', color=RED, lw=3), zorder=6)

    # -- Car icons (rounded rectangles with glow) --
    def draw_car(ax, x, y, color, label, angle=0):
        # Glow
        glow = mpatches.FancyBboxPatch(
            (x - 1.8, y - 2.8), 3.6, 5.6,
            boxstyle="round,pad=0.5", facecolor=color, edgecolor='none',
            linewidth=0, zorder=9, alpha=0.25,
            transform=matplotlib.transforms.Affine2D().rotate_deg_around(x, y, angle) + ax.transData
        )
        ax.add_patch(glow)
        # Car body
        car_w, car_h = 2.5, 4.5
        rect = mpatches.FancyBboxPatch(
            (x - car_w / 2, y - car_h / 2), car_w, car_h,
            boxstyle="round,pad=0.3", facecolor=color, edgecolor='white',
            linewidth=2, zorder=10,
            transform=matplotlib.transforms.Affine2D().rotate_deg_around(x, y, angle) + ax.transData
        )
        ax.add_patch(rect)
        # Label on car
        ax.text(x, y, label[0], ha='center', va='center', fontsize=12,
                fontweight='bold', color='white', zorder=11,
                transform=matplotlib.transforms.Affine2D().rotate_deg_around(x, y, angle) + ax.transData)

    draw_car(ax, R_opt, -straight_len * 0.5, BLUE, 'Leader')
    draw_car(ax, R_inner + 2, -straight_len * 0.5 + 6, RED, 'Trailer')

    # -- SLIPSTREAM VISUALIZATION --
    for offset in [-1.5, -0.5, 0.5, 1.5]:
        ys = np.linspace(-straight_len * 0.5 - 5, -straight_len * 0.5 - 18, 50)
        xs = R_opt + offset + 0.8 * np.sin(ys * 0.8)
        alphas = np.linspace(0.4, 0.05, 50)
        for j in range(len(xs) - 1):
            ax.plot(xs[j:j + 2], ys[j:j + 2], color=BLUE, alpha=alphas[j],
                    linewidth=2.5, zorder=3)

    # -- ANNOTATIONS --
    ax.annotate(
        'SPEED ADVANTAGE\nSlipstream: +15 km/h\nfrom reduced drag',
        xy=(R_inner + 2, -straight_len * 0.5 + 9),
        xytext=(R_outer + 12, -straight_len * 0.3),
        fontsize=12, fontweight='bold', color=RED,
        ha='left', va='center',
        arrowprops=dict(arrowstyle='->', color=RED, lw=2,
                        connectionstyle='arc3,rad=-0.2'),
        bbox=ANNOTATION_BOX_RED,
        zorder=15
    )

    ax.annotate(
        'LINE ADVANTAGE\nWider arc = faster corner\n+9 km/h through hairpin',
        xy=(R_opt * np.cos(np.pi / 6), R_opt * np.sin(np.pi / 6)),
        xytext=(R_outer + 12, R_center + 5),
        fontsize=12, fontweight='bold', color=BLUE,
        ha='left', va='center',
        arrowprops=dict(arrowstyle='->', color=BLUE, lw=2,
                        connectionstyle='arc3,rad=-0.2'),
        bbox=ANNOTATION_BOX_BLUE,
        zorder=15
    )

    ax.annotate(
        'BUT: shorter path\n(76 m vs 97 m)',
        xy=(R_sub * np.cos(np.pi / 4), R_sub * np.sin(np.pi / 4)),
        xytext=(-R_outer - 18, R_center + 5),
        fontsize=11, fontweight='bold', color=RED,
        ha='center', va='center',
        arrowprops=dict(arrowstyle='->', color=RED, lw=2,
                        connectionstyle='arc3,rad=0.3'),
        bbox=ANNOTATION_BOX_RED,
        zorder=15
    )

    _title_with_glow(ax, 'Two Advantages Collide at the Hairpin', fontsize=22)

    legend = ax.legend(loc='lower left', fontsize=13, framealpha=0.9,
                       edgecolor='#3a4a6e', fancybox=True,
                       facecolor=BG_AXES, labelcolor=TEXT_LIGHT)

    ax.set_xlim(-R_outer - 25, R_outer + 35)
    ax.set_ylim(-straight_len - 5, straight_len + 5)
    ax.axis('off')

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart1_two_advantages.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG_DARK)
    plt.close()
    print("  Chart 1: Two Advantages")


# ===============================================================
# CHART 2: "The Great Cancellation" -- advantage decomposition
# ===============================================================

def chart_cancellation():
    """
    Waterfall bar chart showing how three phases add to near-zero net advantage.
    Now with connecting lines between bars to show the cumulative flow.
    """
    fig, ax = plt.subplots(figsize=(10, 7))

    phases = ['Braking\nPhase', 'Corner\nPhase', 'Exit\nPhase']
    advantages = [-364, +524, -123]
    total = sum(advantages)
    colors = [BLUE, RED, BLUE]
    labels_val = [f'{a:+d} ms' for a in advantages]

    # Waterfall with connecting lines
    bottom = 0
    positions = [0, 1, 2]
    bar_tops = []  # track cumulative tops for connector lines

    for i, (pos, adv) in enumerate(zip(positions, advantages)):
        bar_bottom = bottom if adv >= 0 else bottom + adv
        bar_top = bar_bottom + abs(adv)

        # Glow behind bar
        ax.bar(pos, abs(adv) + 20, bottom=bar_bottom - 10, color=colors[i],
               width=0.65, alpha=0.08, zorder=1, edgecolor='none')

        # Main bar
        ax.bar(pos, abs(adv), bottom=bar_bottom, color=colors[i],
               width=0.6, edgecolor=BG_DARK, linewidth=2, zorder=3)

        # Value label
        text_y = bar_bottom + abs(adv) / 2
        ax.text(pos, text_y, labels_val[i], ha='center', va='center',
                fontsize=16, fontweight='bold', color='white', zorder=4,
                path_effects=[path_effects.withStroke(linewidth=2, foreground='#00000066')])

        # Connector line from previous bar top to this bar base
        if i > 0:
            prev_cumulative = sum(advantages[:i])
            ax.plot([positions[i - 1] + 0.3, positions[i] - 0.3],
                    [prev_cumulative, prev_cumulative],
                    color=TEXT_DIM, linewidth=1.5, linestyle=':', zorder=2, alpha=0.7)

        bottom += adv

    # Total bar
    total_color = RED if total > 0 else BLUE
    ax.bar(3.5, abs(total) + 10, bottom=(0 if total >= 0 else total) - 5,
           color=total_color, width=0.65, alpha=0.08, zorder=1, edgecolor='none')
    ax.bar(3.5, abs(total), bottom=0 if total >= 0 else total,
           color=total_color, width=0.6, edgecolor=BG_DARK, linewidth=2,
           zorder=3, alpha=0.85, hatch='///')
    ax.text(3.5, total / 2, f'NET\n{total:+d} ms', ha='center', va='center',
            fontsize=15, fontweight='bold', color='white', zorder=4,
            path_effects=[path_effects.withStroke(linewidth=2, foreground='#00000066')])

    # Connector from last phase to total
    final_cumulative = sum(advantages)
    ax.plot([2 + 0.3, 3.5 - 0.3], [final_cumulative, final_cumulative],
            color=TEXT_DIM, linewidth=1.5, linestyle=':', zorder=2, alpha=0.7)

    # Favors labels
    ax.text(-0.7, -450, 'Favors\nLeader', fontsize=12, color=BLUE,
            fontweight='bold', ha='center', va='top')
    ax.text(-0.7, 450, 'Favors\nTrailer', fontsize=12, color=RED,
            fontweight='bold', ha='center', va='bottom')

    ax.axhline(0, color=TEXT_DIM, linewidth=1.2, zorder=2, alpha=0.5)
    ax.set_xticks([0, 1, 2, 3.5])
    ax.set_xticklabels(phases + ['Total'], fontsize=13, color=TEXT_LIGHT)
    ax.set_ylabel('Time Advantage (milliseconds)', fontsize=13, color=TEXT_LIGHT)
    _title_with_glow(ax, 'The Great Cancellation', fontsize=22)
    ax.set_ylim(-550, 650)

    # Explanatory text
    ax.text(0, -420, 'Trailer brakes\nfrom higher speed', ha='center',
            fontsize=9, color=BLUE, style='italic', alpha=0.8)
    ax.text(1, 570, 'Inside arc is\n21 meters shorter', ha='center',
            fontsize=9, color=RED, style='italic', alpha=0.8)
    ax.text(2, -180, 'Leader exits\nfaster', ha='center',
            fontsize=9, color=BLUE, style='italic', alpha=0.8)

    # Conclusion box
    ax.text(3.5, -480,
            'After 600 meters of straight\nand a full hairpin:\njust 38 milliseconds apart.',
            ha='center', fontsize=11, color=TEXT_LIGHT, style='italic',
            bbox=ANNOTATION_BOX)

    _style_spines(ax)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart2_cancellation.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG_DARK)
    plt.close()
    print("  Chart 2: The Great Cancellation")


# ===============================================================
# CHART 3: "The One Number That Rules Them All" -- L/R ratio
# ===============================================================

def chart_lr_ratio():
    """
    L/R ratio vs overtaking success rate with real circuit labels.
    """
    fig, ax = plt.subplots(figsize=(12, 8))

    lr = np.array([z.straight_length / z.corner_radius for z in OVERTAKING_ZONES])
    rates = np.array([z.overtake_success_rate for z in OVERTAKING_ZONES])
    names = []
    for z in OVERTAKING_ZONES:
        names.append(f"{z.country} T{z.corner_number}")

    from scipy import stats as sp_stats
    slope, intercept, r_value, p_val, _ = sp_stats.linregress(lr, rates)

    # Background zones
    ax.axhspan(0.0, 0.30, alpha=0.05, color=BLUE, zorder=0)
    ax.axhspan(0.30, 0.45, alpha=0.04, color=GOLD, zorder=0)
    ax.axhspan(0.45, 0.70, alpha=0.05, color=RED, zorder=0)

    ax.text(2, 0.24, 'LEADER TERRITORY', fontsize=10, color=BLUE,
            fontweight='bold', alpha=0.6)
    ax.text(2, 0.37, 'CONTESTED ZONE', fontsize=10, color=GOLD,
            fontweight='bold', alpha=0.5)
    ax.text(2, 0.53, 'TRAILER TERRITORY', fontsize=10, color=RED,
            fontweight='bold', alpha=0.6)

    # Fit line
    x_fit = np.linspace(0, max(lr) * 1.1, 100)
    y_fit = slope * x_fit + intercept
    ax.plot(x_fit, y_fit, color=TEXT_DIM, linewidth=2, alpha=0.5, linestyle='--', zorder=3)

    # Data points with glow
    for i, z in enumerate(OVERTAKING_ZONES):
        color = RED if rates[i] >= 0.45 else (BLUE if rates[i] < 0.30 else ORANGE)
        size = 100 + z.overtake_attempts_per_race * 15
        # Glow
        ax.scatter(lr[i], rates[i], c=color, s=size * 1.8, zorder=4,
                   edgecolors='none', alpha=0.15)
        # Point
        ax.scatter(lr[i], rates[i], c=color, s=size, zorder=5,
                   edgecolors='white', linewidth=1.2, alpha=0.95)

    # Labels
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
                        fontweight='bold', color=TEXT_LIGHT,
                        arrowprops=dict(arrowstyle='-', color='#556677', lw=0.8))

    # Stats box
    ax.text(0.97, 0.05,
            f'Correlation: r = {r_value:.2f}\n(p = {p_val:.4f})\n\n'
            f'One simple ratio\npredicts overtaking\nbetter than any\nsingle variable alone.',
            transform=ax.transAxes, fontsize=11, va='bottom', ha='right',
            bbox=ANNOTATION_BOX,
            color=TEXT_LIGHT, linespacing=1.4)

    ax.set_xlabel('L/R Ratio  (Straight Length / Corner Radius)', fontsize=14)
    ax.set_ylabel('Overtaking Success Rate', fontsize=14)
    _title_with_glow(ax, 'The One Ratio That Predicts Every Pass', fontsize=22)
    ax.set_xlim(0, max(lr) * 1.1)
    ax.set_ylim(0.15, 0.65)

    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))

    _style_spines(ax)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart3_lr_ratio.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG_DARK)
    plt.close()
    print("  Chart 3: L/R Ratio")


# ===============================================================
# CHART 4: "Inside or Die" -- Nash equilibrium visualization
# ===============================================================

def chart_inside_outside():
    """
    Comparison of inside vs outside pass success.
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={'width_ratios': [1, 1.2]})

    inside = [e for e in OVERTAKE_EVENTS if e.attacker_position == "inside"]
    outside = [e for e in OVERTAKE_EVENTS if e.attacker_position == "outside"]

    # Panel 1: Donut chart
    ax = axes[0]
    sizes = [len(inside), len(outside)]
    explode = (0.03, 0.08)
    wedges, texts, autotexts = ax.pie(
        sizes, labels=['Inside Dive', 'Outside'],
        autopct='%1.0f%%', startangle=90, colors=[RED, BLUE],
        explode=explode, textprops={'fontsize': 14, 'fontweight': 'bold', 'color': TEXT_LIGHT},
        wedgeprops={'edgecolor': BG_DARK, 'linewidth': 3, 'width': 0.65}
    )
    for t in autotexts:
        t.set_fontsize(16)
        t.set_color('white')
        t.set_fontweight('bold')
    ax.set_title('Where Do Drivers Attack?', fontsize=16, fontweight='bold',
                 color=TEXT_LIGHT, pad=15)

    # Panel 2: Success rate comparison
    ax = axes[1]
    inside_rate = np.mean([e.success for e in inside])
    outside_rate = np.mean([e.success for e in outside])

    # Glow bars
    ax.bar(['Inside\nDive', 'Outside\nPass'], [inside_rate * 100, outside_rate * 100],
           color=[RED, BLUE], width=0.52, alpha=0.12, zorder=1, edgecolor='none')
    bars = ax.bar(['Inside\nDive', 'Outside\nPass'], [inside_rate * 100, outside_rate * 100],
                  color=[RED, BLUE], width=0.5, edgecolor=BG_DARK, linewidth=3, zorder=3)

    ax.text(0, inside_rate * 100 + 3, f'{inside_rate:.0%}', ha='center',
            fontsize=24, fontweight='bold', color=RED, zorder=4)
    ax.text(1, outside_rate * 100 + 3, f'{outside_rate:.0%}', ha='center',
            fontsize=24, fontweight='bold', color=BLUE, zorder=4)

    ax.text(0, inside_rate * 100 / 2, f'{sum(e.success for e in inside)}/{len(inside)}',
            ha='center', fontsize=13, color='white', fontweight='bold', zorder=4)
    ax.text(1, max(outside_rate * 100 / 2, 3), f'{sum(e.success for e in outside)}/{len(outside)}',
            ha='center', fontsize=13, color='white', fontweight='bold', zorder=4)

    ax.set_ylabel('Success Rate (%)', fontsize=13)
    ax.set_title('And How Often Does It Work?', fontsize=16,
                 fontweight='bold', color=TEXT_LIGHT, pad=15)
    ax.set_ylim(0, 80)
    _style_spines(ax)

    fig.suptitle('Game Theory Was Right: Inside Dive Dominates',
                 fontsize=22, fontweight='bold', color=TEXT_LIGHT, y=1.02,
                 path_effects=[path_effects.withStroke(linewidth=3, foreground='#0d1b2a')])

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart4_inside_vs_outside.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG_DARK)
    plt.close()
    print("  Chart 4: Inside vs Outside")


# ===============================================================
# CHART 5: "The DRS Debate" -- speed differential with/without
# ===============================================================

def chart_drs():
    """
    Speed differential histograms: DRS vs no DRS, with theory overlay.
    """
    fig, ax = plt.subplots(figsize=(11, 7))

    drs = [m.speed_diff for m in SPEED_TRAP_DATA if m.drs_active]
    nodrs = [m.speed_diff for m in SPEED_TRAP_DATA if not m.drs_active]

    bins = np.arange(0, 28, 2)
    ax.hist(drs, bins=bins, alpha=0.8, color=RED, edgecolor=BG_DARK,
            linewidth=1.5, label=f'Slipstream + DRS (n={len(drs)})', zorder=3)
    ax.hist(nodrs, bins=bins, alpha=0.8, color=BLUE, edgecolor=BG_DARK,
            linewidth=1.5, label=f'Slipstream only (n={len(nodrs)})', zorder=3)

    # Theory line
    ax.axvline(18.1, color=GOLD, linewidth=2.5, linestyle='--', zorder=4,
               label='Theory prediction (18.1 km/h)')

    # Mean lines with glow
    for val, c in [(np.mean(drs), RED), (np.mean(nodrs), BLUE)]:
        ax.axvline(val, color=c, linewidth=3, linestyle=':', zorder=4, alpha=0.3)
        ax.axvline(val, color=c, linewidth=1.5, linestyle=':', zorder=4, alpha=0.8)

    # Annotations
    ax.annotate(f'Mean with DRS:\n{np.mean(drs):.0f} km/h',
                xy=(np.mean(drs), 6.5), xytext=(np.mean(drs) + 4, 8),
                fontsize=12, fontweight='bold', color=RED,
                arrowprops=dict(arrowstyle='->', color=RED, lw=2),
                bbox=ANNOTATION_BOX_RED)

    ax.annotate(f'Without DRS:\n{np.mean(nodrs):.0f} km/h',
                xy=(np.mean(nodrs), 2.5), xytext=(np.mean(nodrs) + 3, 5),
                fontsize=12, fontweight='bold', color=BLUE,
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=2),
                bbox=ANNOTATION_BOX_BLUE)

    # DRS boost annotation
    boost = np.mean(drs) - np.mean(nodrs)
    mid = (np.mean(drs) + np.mean(nodrs)) / 2
    ax.annotate('', xy=(np.mean(drs), 4), xytext=(np.mean(nodrs), 4),
                arrowprops=dict(arrowstyle='<->', color=GREEN, lw=2.5))
    ax.text(mid, 4.4, f'DRS boost:\n+{boost:.0f} km/h', ha='center',
            fontsize=11, fontweight='bold', color=GREEN)

    ax.set_xlabel('Speed Advantage of Trailing Car (km/h)', fontsize=14)
    ax.set_ylabel('Number of Observations', fontsize=14)
    _title_with_glow(ax, 'How Much Faster Is the Car Behind?', fontsize=22)
    ax.legend(fontsize=12, framealpha=0.9, edgecolor='#3a4a6e', loc='upper right',
              facecolor=BG_AXES, labelcolor=TEXT_LIGHT)

    _style_spines(ax)
    ax.set_xlim(0, 26)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart5_drs_speed.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG_DARK)
    plt.close()
    print("  Chart 5: DRS Speed Differential")


# ===============================================================
# CHART 6: "The Equity Map" -- success rate across circuits
# ===============================================================

def chart_circuit_map():
    """
    Horizontal bar chart of all circuits, sorted by success rate,
    colored by the L/R ratio.
    """
    fig, ax = plt.subplots(figsize=(12, 10))

    zones_sorted = sorted(OVERTAKING_ZONES, key=lambda z: z.overtake_success_rate)

    names = [f"{z.country} T{z.corner_number}" for z in zones_sorted]
    rates = [z.overtake_success_rate for z in zones_sorted]
    lr_ratios = [z.straight_length / z.corner_radius for z in zones_sorted]
    straights = [z.straight_length for z in zones_sorted]

    norm = plt.Normalize(vmin=min(lr_ratios), vmax=max(lr_ratios))
    cmap = LinearSegmentedColormap.from_list('equity', [BLUE, GOLD, RED])
    colors = [cmap(norm(lr)) for lr in lr_ratios]

    # Glow bars
    for i, (rate, c) in enumerate(zip(rates, colors)):
        ax.barh(i, rate * 100 + 2, color=c, height=0.75, alpha=0.1, zorder=1, edgecolor='none')

    bars = ax.barh(range(len(names)), [r * 100 for r in rates], color=colors,
                   edgecolor=BG_DARK, linewidth=1.5, height=0.7, zorder=3)

    for i, (rate, name, lr, sl) in enumerate(zip(rates, names, lr_ratios, straights)):
        ax.text(rate * 100 + 1, i, f'{rate:.0%}', va='center', fontsize=11,
                fontweight='bold', color=TEXT_LIGHT)
        ax.text(max(rates) * 100 + 10, i,
                f'L={sl:.0f}m  R={zones_sorted[i].corner_radius:.0f}m  L/R={lr:.0f}',
                va='center', fontsize=9, color=TEXT_DIM, family='monospace')

    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, fontsize=11, color=TEXT_LIGHT)
    ax.set_xlabel('Overtaking Success Rate (%)', fontsize=14)
    _title_with_glow(ax, 'Every F1 Braking Zone, Ranked', fontsize=22)

    ax.axvline(50, color=TEXT_DIM, linewidth=1, linestyle='--', alpha=0.4, zorder=2)
    ax.text(51, len(names) - 0.5, '50% = coin flip', fontsize=10,
            color=TEXT_DIM, style='italic')

    # Colorbar
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=ax, pad=0.15, aspect=30, shrink=0.6)
    cbar.set_label('L/R Ratio', fontsize=12, color=TEXT_LIGHT)
    cbar.ax.yaxis.set_tick_params(color=TEXT_DIM)
    plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color=TEXT_DIM)

    _style_spines(ax)
    ax.set_xlim(0, max(rates) * 100 + 35)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart6_circuit_ranking.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG_DARK)
    plt.close()
    print("  Chart 6: Circuit Ranking")


# ===============================================================
# CHART 7: "The Equity Surface" -- simplified heatmap
# ===============================================================

def chart_equity_surface():
    """
    Equity surface: who has the advantage as a function of
    straight length and slipstream strength?
    Dramatic colormap with glowing equity line.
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
            except Exception:
                equity[i, j] = np.nan

    # Dramatic diverging colormap
    cmap = LinearSegmentedColormap.from_list('equity_dark', [
        '#0033aa', '#1155cc', '#3377dd', '#6699ee',
        '#1a1a2e',
        '#ee6644', '#dd4433', '#cc2211', '#aa0000',
    ])

    im = ax.pcolormesh(L_range, eta_range * 100, equity,
                       cmap=cmap, vmin=0.95, vmax=1.05, shading='gouraud', zorder=1)

    # Equity contour -- multiple passes for glow effect
    for lw, alpha in [(8, 0.15), (5, 0.3), (3, 0.6), (1.5, 1.0)]:
        cs = ax.contour(L_range, eta_range * 100, equity, levels=[1.0],
                        colors=[GOLD], linewidths=[lw], zorder=3, alpha=alpha)
    # Label
    ax.clabel(cs, fmt='EQUITY LINE', fontsize=12, manual=[(800, 38)],
              colors=[GOLD])

    # Real circuits
    for z in OVERTAKING_ZONES:
        eta_eff = z.estimated_slipstream_pct * 100
        if z.straight_length <= 1500 and 10 <= eta_eff <= 50:
            ax.plot(z.straight_length, eta_eff, 'o', color=TEXT_LIGHT,
                    markersize=8, zorder=5, markeredgecolor=BG_DARK, markeredgewidth=1.5)
            ax.annotate(f"{z.country[:3]}",
                        (z.straight_length, eta_eff),
                        fontsize=7, fontweight='bold', color=TEXT_LIGHT,
                        xytext=(3, 3), textcoords='offset points',
                        bbox=dict(boxstyle='round,pad=0.15', facecolor=BG_DARK, alpha=0.8,
                                  edgecolor='#3a4a6e'))

    # Labels
    ax.text(350, 15, 'LEADER\nFAVORED', fontsize=16, fontweight='bold',
            color=BLUE, alpha=0.7, ha='center')
    ax.text(1300, 45, 'TRAILER\nFAVORED', fontsize=16, fontweight='bold',
            color=RED, alpha=0.7, ha='center')

    cbar = plt.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cbar.set_label('Equity Ratio  (>1 = trailer advantage)', fontsize=12, color=TEXT_LIGHT)
    cbar.ax.yaxis.set_tick_params(color=TEXT_DIM)
    plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color=TEXT_DIM)

    ax.set_xlabel('Approach Straight Length (meters)', fontsize=14)
    ax.set_ylabel('Slipstream Drag Reduction (%)', fontsize=14)
    _title_with_glow(ax, 'The Equity Map: Who Has the Advantage?', fontsize=22)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart7_equity_surface.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG_DARK)
    plt.close()
    print("  Chart 7: Equity Surface")


# ===============================================================
# CHART 8: "The Speed Story" -- speed profiles through maneuver
# ===============================================================

def chart_speed_story():
    """
    Speed-vs-distance telemetry through the full overtaking maneuver.
    Dark theme with phase-transition markers and dramatic speed annotations.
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

    traces = {}

    for role, drag_red, v_apex, R_corner, color, label in [
        ('leader', 0.0, v_apex_lead, R_opt, BLUE, 'Leader (wide line)'),
        ('trailer', slip.eta, v_apex_trail, R_sub, RED, 'Trailer (inside dive)'),
    ]:
        # Phase 1: Approach straight (600 m)
        accel = StraightAccelModel(car, drag_reduction=drag_red)
        res = accel.simulate_straight(80.0, 600)
        v_end = res['final_speed']

        # Phase 2: Braking
        v_corner_entry = v_apex * 1.15
        brake = BrakingModel(car)
        s_brake = brake.braking_distance_analytical(v_end, v_corner_entry)

        n_brake = 200
        d_brake = np.linspace(0, s_brake, n_brake)
        k = brake.k
        Fb = car.max_brake_force
        v_brake = np.sqrt(np.maximum(
            (Fb + k * v_end ** 2) * np.exp(-2 * k * d_brake / car.mass) / k - Fb / k,
            v_corner_entry ** 2
        ))

        # Phase 3: Corner arc
        arc_length = R_corner * np.pi
        n_corner = 120
        d_corner = np.linspace(0, arc_length, n_corner)
        frac = d_corner / arc_length

        apex_pos = 0.42
        v_entry = v_corner_entry
        v_exit_corner = v_apex * 1.10

        v_corner_arr = np.empty(n_corner)
        for i, f in enumerate(frac):
            if f <= apex_pos:
                t = f / apex_pos
                blend = 0.5 * (1.0 - np.cos(np.pi * t))
                v_corner_arr[i] = v_entry * (1.0 - blend) + v_apex * blend
            else:
                t = (f - apex_pos) / (1.0 - apex_pos)
                blend = 0.5 * (1.0 - np.cos(np.pi * t))
                v_corner_arr[i] = v_apex * (1.0 - blend) + v_exit_corner * blend

        # Phase 4: Exit straight (200 m)
        exit_length = 200.0
        ramp_dist = 40.0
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

        # Build single continuous trace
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

        # Line glow effect
        ax.plot(all_d, all_v_kmh, color=color, linewidth=6, zorder=3, alpha=0.2)
        ax.plot(all_d, all_v_kmh, color=color, linewidth=3, zorder=4, label=label)

        traces[role] = {
            'v_end': v_end, 'v_apex': v_apex,
            'offset_brake': offset_brake, 'offset_corner': offset_corner,
            'offset_exit': offset_exit, 's_brake': s_brake,
            'arc_length': arc_length, 'total_end': offset_exit + 200,
            'apex_pos': apex_pos,
        }

    # Phase backgrounds
    tl = traces['leader']
    phase_defs = [
        (0, 600, '#0a2010', 'APPROACH\nSTRAIGHT'),
        (600, tl['offset_corner'], '#200a10', 'BRAKING &\nTURN-IN'),
        (tl['offset_corner'], tl['offset_exit'], '#0a1020', 'HAIRPIN'),
        (tl['offset_exit'], tl['total_end'], '#1a1a10', 'EXIT'),
    ]
    for x1, x2, bg_color, phase_label in phase_defs:
        ax.axvspan(x1, x2, alpha=0.4, color=bg_color, zorder=0)
        ax.text((x1 + x2) / 2, 370, phase_label, ha='center', fontsize=10,
                fontweight='bold', color=TEXT_DIM, alpha=0.8)

    # Phase transition markers (vertical dashed lines at boundaries)
    for boundary, phase_name in [(600, 'BRAKE'), (tl['offset_corner'], 'TURN-IN'),
                                  (tl['offset_exit'], 'EXIT')]:
        ax.axvline(boundary, color=GOLD, linewidth=1.2, linestyle=':', alpha=0.5, zorder=2)
        # Small diamond marker at top
        ax.plot(boundary, 380, marker='D', color=GOLD, markersize=5, zorder=5, alpha=0.7)

    # Speed annotations at straight end
    v_lead_kmh = traces['leader']['v_end'] * 3.6
    v_trail_kmh = traces['trailer']['v_end'] * 3.6
    ax.annotate(f'{v_lead_kmh:.0f} km/h',
                xy=(595, v_lead_kmh), xytext=(480, v_lead_kmh + 20),
                fontsize=11, fontweight='bold', color=BLUE,
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=1.5),
                bbox=ANNOTATION_BOX_BLUE)
    ax.annotate(f'{v_trail_kmh:.0f} km/h',
                xy=(595, v_trail_kmh), xytext=(480, v_trail_kmh - 28),
                fontsize=11, fontweight='bold', color=RED,
                arrowprops=dict(arrowstyle='->', color=RED, lw=1.5),
                bbox=ANNOTATION_BOX_RED)

    # Speed gap with dramatic styling
    mid_y = (v_lead_kmh + v_trail_kmh) / 2
    gap = v_trail_kmh - v_lead_kmh
    ax.annotate('', xy=(615, v_trail_kmh), xytext=(615, v_lead_kmh),
                arrowprops=dict(arrowstyle='<->', color=GREEN, lw=2.5))
    ax.text(630, mid_y, f'+{gap:.0f}\nkm/h', fontsize=12, fontweight='bold',
            color=GREEN, va='center',
            path_effects=[path_effects.withStroke(linewidth=2, foreground=BG_DARK)])

    # Apex speed annotations
    for role, c in [('leader', BLUE), ('trailer', RED)]:
        tr = traces[role]
        apex_d = tr['offset_corner'] + tr['arc_length'] * tr['apex_pos']
        apex_v = tr['v_apex'] * 3.6
        offset_y = 28 if role == 'leader' else -22
        ax.annotate(f'{apex_v:.0f} km/h',
                    xy=(apex_d, apex_v),
                    xytext=(apex_d + 20, apex_v + offset_y),
                    fontsize=10, fontweight='bold', color=c, alpha=0.9,
                    arrowprops=dict(arrowstyle='->', color=c, lw=1, alpha=0.6))

    ax.set_xlabel('Distance (meters)', fontsize=14)
    ax.set_ylabel('Speed (km/h)', fontsize=14)
    _title_with_glow(ax, 'Anatomy of an Overtake: Speed Through Every Phase', fontsize=22)
    ax.legend(fontsize=13, loc='center right', framealpha=0.9, edgecolor='#3a4a6e',
              facecolor=BG_AXES, labelcolor=TEXT_LIGHT)
    ax.set_ylim(50, 395)

    _style_spines(ax)

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart8_speed_story.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG_DARK)
    plt.close()
    print("  Chart 8: Speed Story")


# ===============================================================
# Main
# ===============================================================

def main():
    print("Generating pop-science charts (v2 dark theme)...")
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
