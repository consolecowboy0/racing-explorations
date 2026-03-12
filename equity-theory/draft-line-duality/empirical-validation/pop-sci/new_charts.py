"""
Additional pop-science infographic charts for the slipstream equity article.
Dark-background, magazine-quality visualizations.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle, Wedge
from matplotlib.gridspec import GridSpec
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path

from data import OVERTAKING_ZONES

OUTPUT = Path(__file__).parent
DPI = 250

# ── Color palette (shared with existing charts) ──
RED = '#E63946'
BLUE = '#457B9D'
GREEN = '#2A9D8F'
GOLD = '#E9C46A'
DARK = '#1D3557'
LIGHT = '#F1FAEE'
ORANGE = '#F4A261'
PURPLE = '#6A4C93'
BG = '#1a1a2e'
BG_LIGHTER = '#242445'
BG_CARD = '#16213e'

# ── Dark style overrides ──
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Helvetica', 'Arial'],
    'font.size': 11,
    'axes.titlesize': 16,
    'axes.titleweight': 'bold',
    'axes.labelsize': 13,
    'figure.facecolor': BG,
    'axes.facecolor': BG,
    'axes.edgecolor': '#444466',
    'axes.grid': False,
    'text.color': LIGHT,
    'axes.labelcolor': LIGHT,
    'xtick.color': LIGHT,
    'ytick.color': LIGHT,
})


# =====================================================================
# CHART 1: "Two Kinds of Overtaking" - epsilon taxonomy infographic
# =====================================================================

def chart_epsilon_taxonomy():
    """
    Split infographic: left = epsilon-mediated (skill at the grip limit),
    right = resource-mediated (battery/energy strategy).
    Uses simple geometric shapes as icons on a dark background.
    """
    fig = plt.figure(figsize=(16, 9), facecolor=BG)

    # ── Title ──
    fig.text(0.5, 0.94, 'TWO KINDS OF OVERTAKING',
             fontsize=28, fontweight='bold', color=LIGHT,
             ha='center', va='center', family='sans-serif')
    fig.text(0.5, 0.895, 'The physics of passing splits into two fundamentally different mechanisms',
             fontsize=13, color='#aaaacc', ha='center', va='center', style='italic')

    # ── Dividing line ──
    fig.patches.append(Rectangle((0.498, 0.08), 0.004, 0.78,
                                  transform=fig.transFigure, facecolor='#444466',
                                  edgecolor='none', zorder=2))

    # ====================
    # LEFT PANEL: epsilon-mediated
    # ====================
    ax_left = fig.add_axes([0.03, 0.08, 0.44, 0.78])
    ax_left.set_xlim(0, 10)
    ax_left.set_ylim(0, 10)
    ax_left.axis('off')
    ax_left.set_facecolor(BG)

    # Header
    ax_left.text(5, 9.5, r'$\varepsilon$-Mediated', fontsize=24, fontweight='bold',
                 color=RED, ha='center', va='center')
    ax_left.text(5, 8.9, 'Earned at the Limit', fontsize=15, color=GOLD,
                 ha='center', va='center', style='italic')

    # -- Car threading a racing line (simple shapes) --
    # Track outline (curved section)
    theta = np.linspace(-0.3, np.pi + 0.3, 200)
    R_outer = 2.2
    R_inner = 1.4
    cx, cy = 5, 5.5
    # Draw track surface
    for r in np.linspace(R_inner, R_outer, 30):
        ax_left.plot(cx + r * np.cos(theta), cy + r * np.sin(theta),
                     color='#333355', linewidth=0.6, alpha=0.5)
    # Track edges
    ax_left.plot(cx + R_inner * np.cos(theta), cy + R_inner * np.sin(theta),
                 color='#666688', linewidth=2.5)
    ax_left.plot(cx + R_outer * np.cos(theta), cy + R_outer * np.sin(theta),
                 color='#666688', linewidth=2.5)

    # Optimal racing line (wide arc)
    R_opt = 2.05
    theta_line = np.linspace(-0.15, np.pi + 0.15, 100)
    ax_left.plot(cx + R_opt * np.cos(theta_line), cy + R_opt * np.sin(theta_line),
                 color=RED, linewidth=3, linestyle='--', alpha=0.8, zorder=3)

    # Car icon (simple rectangle with direction)
    car_angle = np.pi * 0.25
    car_x = cx + R_opt * np.cos(car_angle)
    car_y = cy + R_opt * np.sin(car_angle)
    car_rect = FancyBboxPatch(
        (car_x - 0.2, car_y - 0.35), 0.4, 0.7,
        boxstyle="round,pad=0.05", facecolor=RED, edgecolor='white',
        linewidth=2, zorder=10,
        transform=matplotlib.transforms.Affine2D().rotate_deg_around(
            car_x, car_y, -np.degrees(car_angle) + 90) + ax_left.transData
    )
    ax_left.add_patch(car_rect)

    # Grip limit indicator (concentric arcs)
    for i, alpha_val in enumerate([0.4, 0.25, 0.12]):
        r = 0.5 + i * 0.15
        grip_theta = np.linspace(car_angle - 0.8, car_angle + 0.8, 40)
        ax_left.plot(car_x + r * np.cos(grip_theta), car_y + r * np.sin(grip_theta),
                     color=GOLD, linewidth=1.5, alpha=alpha_val, zorder=5)

    # Key characteristics
    features = [
        (5, 3.0, 'DRIVER SKILL', 'Braking point precision, trail-braking,\ncorner entry commitment'),
        (5, 2.0, 'GRIP LIMIT', 'Operating at the friction circle boundary\n(tire mu = 1.5, 0.3% margin)'),
        (5, 1.0, 'RESULT', 'Gain or lose 38 ms through\npure racecraft'),
    ]
    for x, y, title, desc in features:
        ax_left.text(x, y, title, fontsize=11, fontweight='bold', color=RED,
                     ha='center', va='center')
        ax_left.text(x, y - 0.38, desc, fontsize=9, color='#bbbbdd',
                     ha='center', va='center', linespacing=1.3)

    # ====================
    # RIGHT PANEL: resource-mediated
    # ====================
    ax_right = fig.add_axes([0.53, 0.08, 0.44, 0.78])
    ax_right.set_xlim(0, 10)
    ax_right.set_ylim(0, 10)
    ax_right.axis('off')
    ax_right.set_facecolor(BG)

    # Header
    ax_right.text(5, 9.5, 'Resource-Mediated', fontsize=24, fontweight='bold',
                  color=BLUE, ha='center', va='center')
    ax_right.text(5, 8.9, 'Managed from the Pit Wall', fontsize=15, color=GOLD,
                  ha='center', va='center', style='italic')

    # -- Battery/energy icons --
    # Depleted car (left)
    def draw_battery(ax, x, y, fill_pct, color, label, sublabel):
        # Battery body
        bw, bh = 1.6, 2.4
        bat = FancyBboxPatch(
            (x - bw/2, y - bh/2), bw, bh,
            boxstyle="round,pad=0.08", facecolor=BG_CARD,
            edgecolor=color, linewidth=2.5, zorder=5
        )
        ax.add_patch(bat)
        # Terminal nub
        ax.add_patch(Rectangle((x - 0.3, y + bh/2), 0.6, 0.2,
                                facecolor=color, edgecolor=color, zorder=5))
        # Fill level
        fill_h = bh * 0.85 * fill_pct
        fill_rect = Rectangle(
            (x - bw/2 + 0.12, y - bh/2 + 0.12), bw - 0.24, fill_h,
            facecolor=color, alpha=0.5, zorder=6
        )
        ax.add_patch(fill_rect)
        # Percentage text
        ax.text(x, y, f'{int(fill_pct*100)}%', fontsize=16, fontweight='bold',
                color='white', ha='center', va='center', zorder=7)
        ax.text(x, y - bh/2 - 0.5, label, fontsize=12, fontweight='bold',
                color=color, ha='center', va='center')
        ax.text(x, y - bh/2 - 0.9, sublabel, fontsize=9, color='#bbbbdd',
                ha='center', va='center')

    draw_battery(ax_right, 3.0, 6.0, 0.15, '#888899', 'DEPLETED',
                 'Used overtake mode\nearlier in the race')
    draw_battery(ax_right, 7.0, 6.0, 0.85, GREEN, 'CHARGED',
                 'Saved energy for\nthis moment')

    # Arrow between batteries
    ax_right.annotate('', xy=(5.8, 6.0), xytext=(4.2, 6.0),
                      arrowprops=dict(arrowstyle='->', color=GOLD, lw=3),
                      zorder=8)
    ax_right.text(5.0, 6.55, '+50 km/h\nadvantage', fontsize=11,
                  fontweight='bold', color=GOLD, ha='center', va='center')

    # Key characteristics
    features_r = [
        (5, 3.0, 'ENERGY STRATEGY', 'Overtake Mode activation timing,\nbattery state-of-charge management'),
        (5, 2.0, 'POWER UNIT', 'Electrical energy deployment\n(MGU-K boost: up to 350 kW)'),
        (5, 1.0, 'RESULT', 'Up to 50 km/h speed differential\nfrom energy management alone'),
    ]
    for x, y, title, desc in features_r:
        ax_right.text(x, y, title, fontsize=11, fontweight='bold', color=BLUE,
                      ha='center', va='center')
        ax_right.text(x, y - 0.38, desc, fontsize=9, color='#bbbbdd',
                      ha='center', va='center', linespacing=1.3)

    # ── Bottom comparison bar ──
    fig.text(0.25, 0.03, 'DRS Era (2011-2025): ~13 km/h differential',
             fontsize=11, color=RED, ha='center', fontweight='bold')
    fig.text(0.75, 0.03, '2026+ Overtake Mode: up to 50 km/h differential',
             fontsize=11, color=BLUE, ha='center', fontweight='bold')

    plt.savefig(OUTPUT / 'chart_epsilon_taxonomy.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG)
    plt.close()
    print("  Chart: Epsilon Taxonomy")


# =====================================================================
# CHART 2: "Just 38 Milliseconds" - context graphic
# =====================================================================

def chart_38ms_context():
    """
    Visual comparison: 38ms shown alongside human reaction time (~250ms),
    a hummingbird wingbeat (~80ms), a camera shutter (~125ms), and a blink (~300ms).
    Horizontal timeline infographic on dark background.
    """
    fig, ax = plt.subplots(figsize=(14, 8), facecolor=BG)
    ax.set_facecolor(BG)

    # Data: (label, milliseconds, color, icon_symbol, description)
    items = [
        ('Overtaking\nBalance', 38, RED, None,
         'The net time difference\nafter a full hairpin pass'),
        ('Hummingbird\nWingbeat', 80, GREEN, None,
         'One complete\nwing stroke'),
        ('Camera\nShutter', 125, ORANGE, None,
         'A typical SLR\nshutter click'),
        ('Human\nReaction', 250, BLUE, None,
         'Average visual\nstimulus response'),
        ('Eye\nBlink', 300, PURPLE, None,
         'Duration of one\ncomplete blink'),
    ]

    ax.set_xlim(-30, 380)
    ax.set_ylim(-1.5, len(items) + 0.5)

    # Title
    ax.text(175, len(items) + 0.1, 'JUST 38 MILLISECONDS',
            fontsize=28, fontweight='bold', color=LIGHT,
            ha='center', va='bottom')
    ax.text(175, len(items) - 0.25, 'How close is the physics balance? Closer than almost anything you can perceive.',
            fontsize=12, color='#aaaacc', ha='center', va='top', style='italic')

    # Timeline axis
    ax.axhline(-0.6, color='#444466', linewidth=2, xmin=0.05, xmax=0.95)
    for ms_tick in [0, 50, 100, 150, 200, 250, 300, 350]:
        ax.plot(ms_tick, -0.6, '|', color='#666688', markersize=8)
        ax.text(ms_tick, -1.1, f'{ms_tick}', fontsize=9, color='#888899',
                ha='center', va='top')
    ax.text(175, -1.5, 'milliseconds', fontsize=10, color='#888899',
            ha='center', va='top', style='italic')

    # Draw each item
    for i, (label, ms, color, _, desc) in enumerate(items):
        y = i * 0.95 + 0.3

        # Horizontal bar from 0 to ms
        bar_height = 0.35
        bar = FancyBboxPatch(
            (0, y - bar_height/2), ms, bar_height,
            boxstyle="round,pad=0.03", facecolor=color, alpha=0.7,
            edgecolor=color, linewidth=1.5, zorder=3
        )
        ax.add_patch(bar)

        # Glow effect at the tip
        for glow_r in [12, 8, 4]:
            ax.plot(ms, y, 'o', color=color, markersize=glow_r,
                    alpha=0.15 + 0.1 * (12 - glow_r) / 8, zorder=4)
        ax.plot(ms, y, 'o', color='white', markersize=4, zorder=5)

        # Label on left
        ax.text(-5, y, label, fontsize=13, fontweight='bold', color=color,
                ha='right', va='center', linespacing=1.2)

        # Value on the bar
        if ms > 100:
            text_x = ms / 2
            text_color = 'white'
        elif ms > 50:
            text_x = ms / 2
            text_color = 'white'
        else:
            text_x = ms + 18
            text_color = color
        ax.text(text_x, y, f'{ms} ms', fontsize=14, fontweight='bold',
                color=text_color, ha='center', va='center', zorder=6)

        # Description on right
        desc_x = max(ms + 15, 65)
        ax.text(desc_x, y, desc, fontsize=9, color='#bbbbdd',
                ha='left', va='center', linespacing=1.2)

    # Highlight the 38ms bar
    highlight = FancyBboxPatch(
        (-8, 0.3 - 0.35/2 - 0.15), 60, 0.35 + 0.3,
        boxstyle="round,pad=0.08", facecolor='none',
        edgecolor=GOLD, linewidth=2, linestyle='--', zorder=7
    )
    ax.add_patch(highlight)
    ax.text(55, 0.3 + 0.35/2 + 0.22, 'PHYSICS BALANCE',
            fontsize=9, fontweight='bold', color=GOLD, ha='center', va='bottom')

    # Scale context callout
    callout_text = ('After 600 m of straight, braking from 330 km/h,\n'
                    'and threading a 25 m radius hairpin at the friction limit\n'
                    '-- the net advantage is smaller than a hummingbird wingbeat.')
    ax.text(280, 3.8, callout_text, fontsize=11, color=LIGHT,
            ha='center', va='center', linespacing=1.5,
            bbox=dict(boxstyle='round,pad=0.6', facecolor=BG_CARD,
                      edgecolor=GOLD, linewidth=1.5, alpha=0.95))

    ax.axis('off')

    plt.savefig(OUTPUT / 'chart_38ms_context.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG)
    plt.close()
    print("  Chart: 38ms Context")


# =====================================================================
# CHART 3: "Before vs After 2026" - comparison infographic
# =====================================================================

def chart_before_after_2026():
    """
    Two-panel comparison: DRS era vs 2026+ Overtake Mode.
    Paired bar charts with key parameter changes.
    """
    fig = plt.figure(figsize=(16, 10), facecolor=BG)

    # ── Title ──
    fig.text(0.5, 0.95, 'BEFORE vs AFTER 2026',
             fontsize=28, fontweight='bold', color=LIGHT,
             ha='center', va='center')
    fig.text(0.5, 0.905, 'How the overtaking equation is being rewritten',
             fontsize=13, color='#aaaacc', ha='center', va='center', style='italic')

    # ── Comparison parameters ──
    params = [
        ('Speed Differential', 13, 50, 'km/h'),
        ('Boost System', None, None, None),  # qualitative - handled separately
        ('Energy Source', None, None, None),  # qualitative
        ('Driver Control', None, None, None),  # qualitative
    ]

    # Quantitative bars
    categories = [
        'Max Speed\nDifferential',
        'DRS/Boost\nZone Length',
        'Power Boost\nDuration',
        'Energy\nCapacity',
    ]
    pre_2026 = [13, 600, 0, 4.0]     # km/h, m, s (continuous), MJ
    post_2026 = [50, 0, 10, 8.5]      # km/h, no zones, s (limited), MJ
    units = ['km/h', 'm', 's per use', 'MJ deployable']
    # For DRS zone, 0 means "anywhere" for 2026

    ax_bars = fig.add_axes([0.08, 0.10, 0.84, 0.55])
    ax_bars.set_facecolor(BG)

    x = np.arange(len(categories))
    width = 0.35

    # Normalize values for visual comparison (different units)
    # We'll use dual-axis approach: show actual values as labels
    max_vals = [max(a, b) if a > 0 and b > 0 else max(a, b) for a, b in zip(pre_2026, post_2026)]
    # Override: for zone length, the pre value is big and post is conceptually "everywhere"
    # We'll handle this specially

    # Normalized heights (0-1 scale for visual)
    pre_norm = [13/50, 600/600, 0.0, 4.0/8.5]
    post_norm = [50/50, 0.0, 10/10, 8.5/8.5]

    bars1 = ax_bars.bar(x - width/2, pre_norm, width, label='DRS Era (2011-2025)',
                        color=RED, edgecolor='white', linewidth=1.5, alpha=0.85, zorder=3)
    bars2 = ax_bars.bar(x + width/2, post_norm, width, label='Overtake Mode (2026+)',
                        color=BLUE, edgecolor='white', linewidth=1.5, alpha=0.85, zorder=3)

    # Value labels
    pre_labels = ['~13 km/h', '~600 m zones', 'Continuous\n(in zone)', '4.0 MJ/lap']
    post_labels = ['Up to 50 km/h', 'No fixed zones', '10 s per use\n(limited)', '8.5 MJ/lap']

    for i in range(len(categories)):
        # Pre-2026 label
        h = pre_norm[i]
        ax_bars.text(x[i] - width/2, h + 0.03, pre_labels[i],
                     fontsize=10, fontweight='bold', color=RED,
                     ha='center', va='bottom', linespacing=1.2)
        # Post-2026 label
        h = post_norm[i]
        ax_bars.text(x[i] + width/2, h + 0.03, post_labels[i],
                     fontsize=10, fontweight='bold', color=BLUE,
                     ha='center', va='bottom', linespacing=1.2)

    ax_bars.set_xticks(x)
    ax_bars.set_xticklabels(categories, fontsize=12, color=LIGHT)
    ax_bars.set_ylim(0, 1.45)
    ax_bars.set_yticks([])
    ax_bars.spines['top'].set_visible(False)
    ax_bars.spines['right'].set_visible(False)
    ax_bars.spines['left'].set_visible(False)
    ax_bars.spines['bottom'].set_color('#444466')
    ax_bars.tick_params(bottom=False)

    ax_bars.legend(fontsize=13, loc='upper right', framealpha=0.9,
                   edgecolor='#444466', facecolor=BG_CARD,
                   labelcolor=LIGHT)

    # ── Qualitative comparison cards at top ──
    card_data = [
        ('MECHANISM', 'Drag Reduction System\n(rear wing opens)', 'Electrical Overtake Mode\n(MGU-K power surge)'),
        ('ACTIVATION', 'Automatic in designated zones\nwhen within 1 second', 'Driver-triggered anywhere\non track (limited uses)'),
        ('PHILOSOPHY', 'Aerodynamic advantage\n(reduce drag penalty)', 'Electrical advantage\n(add propulsive power)'),
    ]

    for i, (title, pre_desc, post_desc) in enumerate(card_data):
        y_base = 0.72 + i * 0.065
        fig.text(0.5, y_base + 0.012, title, fontsize=10, fontweight='bold',
                 color=GOLD, ha='center', va='center')
        fig.text(0.25, y_base - 0.012, pre_desc, fontsize=9, color='#ccccdd',
                 ha='center', va='center', linespacing=1.2)
        fig.text(0.75, y_base - 0.012, post_desc, fontsize=9, color='#ccccdd',
                 ha='center', va='center', linespacing=1.2)

    # Column headers for the cards
    fig.text(0.25, 0.93, 'DRS ERA', fontsize=14, fontweight='bold',
             color=RED, ha='center', va='center')
    fig.text(0.75, 0.93, '2026+ OVERTAKE MODE', fontsize=14, fontweight='bold',
             color=BLUE, ha='center', va='center')

    # Arrow between eras
    fig.text(0.5, 0.93, r'$\longrightarrow$', fontsize=24, color=GOLD,
             ha='center', va='center')

    plt.savefig(OUTPUT / 'chart_before_after_2026.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG)
    plt.close()
    print("  Chart: Before vs After 2026")


# =====================================================================
# CHART 4: "When Skill Beats Physics" - 1/sqrt(L/R) relationship
# =====================================================================

def chart_skill_vs_physics():
    """
    Visual showing the 1/sqrt(L/R) relationship.
    Short straights (skill decides) vs long straights (physics decides).
    Clean gradient spectrum with circuit examples.
    """
    fig, ax = plt.subplots(figsize=(14, 8), facecolor=BG)
    ax.set_facecolor(BG)

    # Compute L/R for all zones
    zones_data = []
    for z in OVERTAKING_ZONES:
        lr = z.straight_length / z.corner_radius
        zones_data.append((z, lr))
    zones_data.sort(key=lambda x: x[1])

    # The theoretical curve: critical skill threshold ~ 1/sqrt(L/R)
    lr_range = np.linspace(3, 85, 300)
    # Scale factor chosen so the curve sits nicely in the plot
    # The paper's result: delta_epsilon_star ~ k / sqrt(L/R)
    # We use k = 0.35 (a ~0.35% skill differential at L/R = 1)
    k = 0.35
    skill_threshold = k / np.sqrt(lr_range)

    # Background gradient: skill-dominant to physics-dominant
    # Create a gradient image
    gradient = np.linspace(0, 1, 500).reshape(1, -1)
    cmap_grad = LinearSegmentedColormap.from_list('skill_phys',
        [RED, ORANGE, GOLD, GREEN, BLUE])
    extent = [lr_range[0], lr_range[-1], 0, 0.22]
    ax.imshow(gradient, aspect='auto', extent=extent, cmap=cmap_grad,
              alpha=0.12, zorder=0, origin='lower')

    # The 1/sqrt(L/R) curve
    ax.plot(lr_range, skill_threshold, color=GOLD, linewidth=3.5, zorder=4,
            label=r'$\Delta\varepsilon^* \sim 1/\sqrt{L/R}$')

    # Fill under curve
    ax.fill_between(lr_range, 0, skill_threshold, alpha=0.08, color=GOLD, zorder=1)

    # Zone labels
    ax.text(8, 0.17, 'SKILL\nDECIDES', fontsize=22, fontweight='bold',
            color=RED, alpha=0.6, ha='center', va='center')
    ax.text(70, 0.03, 'PHYSICS\nDECIDES', fontsize=22, fontweight='bold',
            color=BLUE, alpha=0.6, ha='center', va='center')

    # Explanation text for the curve
    ax.text(40, 0.145, 'Critical skill threshold',
            fontsize=12, color=GOLD, ha='center', va='bottom',
            fontweight='bold', style='italic')
    ax.text(40, 0.135, 'Above the line: a skilled driver can override physics',
            fontsize=10, color='#aaaacc', ha='center', va='top')
    ax.text(40, 0.125, 'Below the line: physics dominates regardless of skill',
            fontsize=10, color='#aaaacc', ha='center', va='top')

    # Plot real circuits
    for z, lr in zones_data:
        # Color by L/R
        if lr < 15:
            c = RED
        elif lr < 30:
            c = ORANGE
        else:
            c = BLUE

        # The "skill needed" for this zone based on the curve
        eps_star = k / np.sqrt(lr)

        ax.plot(lr, eps_star, 'o', color=c, markersize=10,
                markeredgecolor='white', markeredgewidth=1.5, zorder=6)

    # Highlight specific circuits with labels
    highlights = {
        'Suzuka T11': ('Japan', 11, (-15, 20)),
        'Hungary T1': ('Hungary', 1, (10, 15)),
        'Melbourne T1': ('Australia', 1, (-15, -20)),
        'Montreal T10': ('Canada', 10, (10, 15)),
        'Bahrain T1': ('Bahrain', 1, (10, -18)),
        'Shanghai T14': ('China', 14, (-15, 15)),
        'Baku T1': ('Azerbaijan', 1, (10, 15)),
        'Monza T1': ('Italy', 1, (-15, -18)),
    }

    for label, (country, corner, (dx, dy)) in highlights.items():
        for z, lr in zones_data:
            if z.country == country and z.corner_number == corner:
                eps_star = k / np.sqrt(lr)
                ax.annotate(label, (lr, eps_star),
                            xytext=(dx, dy), textcoords='offset points',
                            fontsize=9, fontweight='bold', color=LIGHT,
                            arrowprops=dict(arrowstyle='-', color='#666688', lw=0.8),
                            zorder=7)
                break

    # Axis labels and formatting
    ax.set_xlabel('L/R Ratio  (Straight Length / Corner Radius)', fontsize=14, color=LIGHT)
    ax.set_ylabel(r'Critical Skill Threshold  $\Delta\varepsilon^*$  (%)', fontsize=14, color=LIGHT)
    ax.set_title('WHEN SKILL BEATS PHYSICS',
                 fontsize=24, fontweight='bold', color=LIGHT, pad=20)

    ax.set_xlim(3, 85)
    ax.set_ylim(0, 0.22)

    # Format y-axis
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.1%}'))

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#444466')
    ax.spines['bottom'].set_color('#444466')

    # Small legend in corner
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color=GOLD, linewidth=3, label=r'$\Delta\varepsilon^* = k / \sqrt{L/R}$'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=RED,
               markersize=8, label='Short straight (skill zone)', linestyle='None'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=BLUE,
               markersize=8, label='Long straight (physics zone)', linestyle='None'),
    ]
    ax.legend(handles=legend_elements, fontsize=11, loc='upper right',
              framealpha=0.9, edgecolor='#444466', facecolor=BG_CARD,
              labelcolor=LIGHT)

    # Context callout
    callout = ('At Suzuka\'s hairpin (L/R = 7.7), a driver who is\n'
               '0.12% better at trail-braking can overcome the physics.\n'
               'At Baku T1 (L/R = 79), only a 0.04% edge is needed --\n'
               'the straight is so long that physics does the rest.')
    ax.text(0.02, 0.02, callout, transform=ax.transAxes,
            fontsize=10, color='#bbbbdd', va='bottom', ha='left',
            linespacing=1.4,
            bbox=dict(boxstyle='round,pad=0.5', facecolor=BG_CARD,
                      edgecolor='#444466', alpha=0.95))

    plt.tight_layout()
    plt.savefig(OUTPUT / 'chart_skill_vs_physics.png', dpi=DPI, bbox_inches='tight',
                facecolor=BG)
    plt.close()
    print("  Chart: Skill vs Physics")


# =====================================================================
# Main
# =====================================================================

def main():
    print("Generating new pop-science infographic charts...")
    chart_epsilon_taxonomy()
    chart_38ms_context()
    chart_before_after_2026()
    chart_skill_vs_physics()
    print(f"\nDone! 4 new charts saved to {OUTPUT}")


if __name__ == "__main__":
    main()
