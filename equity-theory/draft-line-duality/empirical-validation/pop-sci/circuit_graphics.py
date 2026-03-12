"""
Magazine-quality annotated circuit maps for the pop-science article
on F1 overtaking physics (draft-line duality).

Generates:
  1. circuit_monza_annotated.png   — Monza with T1 chicane highlighted
  2. circuit_montreal_annotated.png — Montreal with T10 hairpin highlighted
  3. circuit_comparison_grid.png   — 2x3 grid of 6 circuits spanning the L/R range
  4. circuit_lr_story.png          — 3 circuits side-by-side telling the L/R story
"""

import sys, os
os.environ['MPLCONFIGDIR'] = '/tmp/claude-1000/mpl_config'

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.collections import LineCollection
from matplotlib.patches import FancyArrowPatch, Circle
from pathlib import Path

from data import OVERTAKING_ZONES

# ── Paths ──
TRACK_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / 'racetrack-database' / 'tracks'
RACELINE_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / 'racetrack-database' / 'racelines'
OUTPUT = Path(__file__).parent
DPI = 250

# ── Color palette (matches charts.py) ──
RED    = '#E63946'
BLUE   = '#457B9D'
GREEN  = '#2A9D8F'
GOLD   = '#E9C46A'
DARK   = '#1D3557'
LIGHT  = '#F1FAEE'
ORANGE = '#F4A261'
PURPLE = '#6A4C93'

# Dark infographic background
BG_DARK   = '#1a1a2e'
BG_PANEL  = '#16213e'
TRACK_CLR = '#4a5568'   # muted gray for track outline
TRACK_LIT = '#a0aec0'   # lighter for track edges
HIGHLIGHT_STRAIGHT = '#E9C46A'  # gold for straights
HIGHLIGHT_BRAKE    = '#E63946'  # red for braking zones
HIGHLIGHT_CORNER   = '#2A9D8F' # green/teal for corner


# ── Shared style ──
def set_dark_style():
    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['DejaVu Sans', 'Helvetica', 'Arial'],
        'font.size': 11,
        'text.color': 'white',
        'axes.titlesize': 16,
        'axes.titleweight': 'bold',
        'axes.labelcolor': 'white',
        'figure.facecolor': BG_DARK,
        'axes.facecolor': BG_DARK,
        'axes.edgecolor': 'none',
        'axes.grid': False,
        'xtick.color': 'white',
        'ytick.color': 'white',
    })

set_dark_style()


# ═══════════════════════════════════════════════════════
# Data loading helpers
# ═══════════════════════════════════════════════════════

def load_track(name):
    """Load track centerline + widths. Returns (x, y, wr, wl) arrays."""
    fpath = TRACK_DIR / f'{name}.csv'
    data = np.loadtxt(fpath, delimiter=',', comments='#')
    return data[:, 0], data[:, 1], data[:, 2], data[:, 3]


def load_raceline(name):
    """Load optimized raceline. Returns (x, y) arrays."""
    fpath = RACELINE_DIR / f'{name}.csv'
    data = np.loadtxt(fpath, delimiter=',', comments='#')
    return data[:, 0], data[:, 1]


def track_boundaries(x, y, wr, wl):
    """Compute left and right track edges from centerline + widths."""
    # Compute normals from consecutive points
    dx = np.gradient(x)
    dy = np.gradient(y)
    norm = np.sqrt(dx**2 + dy**2)
    nx = -dy / norm  # normal pointing left
    ny =  dx / norm

    x_right = x + nx * wr
    y_right = y + ny * wr
    x_left  = x - nx * wl
    y_left  = y - ny * wl

    return x_right, y_right, x_left, y_left


def cumulative_distance(x, y):
    """Cumulative arc-length distance along a polyline."""
    dx = np.diff(x)
    dy = np.diff(y)
    ds = np.sqrt(dx**2 + dy**2)
    s = np.zeros(len(x))
    s[1:] = np.cumsum(ds)
    return s


def curvature(x, y, smooth_window=15):
    """Compute signed curvature along the track."""
    dx = np.gradient(x)
    dy = np.gradient(y)
    ddx = np.gradient(dx)
    ddy = np.gradient(dy)
    kappa = (dx * ddy - dy * ddx) / (dx**2 + dy**2)**1.5
    # Smooth
    if smooth_window > 1:
        kernel = np.ones(smooth_window) / smooth_window
        kappa = np.convolve(kappa, kernel, mode='same')
    return kappa


def find_overtaking_zone_indices(x, y, zone_data, track_name):
    """
    Heuristically find the indices of the approach straight and braking zone
    for a known overtaking zone. Uses curvature analysis.

    Returns: (straight_start, straight_end, corner_start, corner_end)
    as index ranges into the x,y arrays.
    """
    s = cumulative_distance(x, y)
    total_length = s[-1]
    kappa = curvature(x, y)
    abs_kappa = np.abs(kappa)

    # Find high-curvature sections (corners)
    threshold = np.percentile(abs_kappa, 75)
    is_corner = abs_kappa > threshold

    # Find corner segments
    corner_segments = []
    in_seg = False
    seg_start = 0
    for i in range(len(is_corner)):
        if is_corner[i] and not in_seg:
            seg_start = i
            in_seg = True
        elif not is_corner[i] and in_seg:
            if i - seg_start > 5:  # minimum segment length
                corner_segments.append((seg_start, i))
            in_seg = False
    if in_seg and len(x) - seg_start > 5:
        corner_segments.append((seg_start, len(x) - 1))

    # Find straight segments (low curvature)
    straight_threshold = np.percentile(abs_kappa, 30)
    is_straight = abs_kappa < straight_threshold

    straight_segments = []
    in_seg = False
    for i in range(len(is_straight)):
        if is_straight[i] and not in_seg:
            seg_start = i
            in_seg = True
        elif not is_straight[i] and in_seg:
            seg_length = s[i] - s[seg_start]
            if seg_length > 100:  # at least 100m straight
                straight_segments.append((seg_start, i, seg_length))
            in_seg = False

    # Sort straights by length (longest first)
    straight_segments.sort(key=lambda t: t[2], reverse=True)

    if not straight_segments:
        # Fallback: use first 25% of track
        n = len(x)
        return 0, n // 4, n // 4, n // 3

    # For the primary overtaking zone, find the longest straight
    # and the corner immediately after it
    best_straight = straight_segments[0]
    s_start, s_end = best_straight[0], best_straight[1]

    # Corner is the section right after the straight end
    c_start = s_end
    c_end = min(c_start + int(0.05 * len(x)), len(x) - 1)

    # Extend corner to where curvature drops again
    for i in range(c_start, min(c_start + len(x) // 4, len(x))):
        if abs_kappa[i] < straight_threshold and i > c_start + 10:
            c_end = i
            break

    return s_start, s_end, c_start, c_end


# ═══════════════════════════════════════════════════════
# Drawing helpers
# ═══════════════════════════════════════════════════════

def draw_track(ax, x, y, wr, wl, color=TRACK_CLR, edge_color=TRACK_LIT,
               linewidth=1.0, alpha=0.6, fill_alpha=0.15):
    """Draw the track as a filled polygon with edge lines."""
    xr, yr, xl, yl = track_boundaries(x, y, wr, wl)

    # Fill between boundaries
    # Create closed polygon: right edge forward, then left edge backward
    poly_x = np.concatenate([xr, xl[::-1], [xr[0]]])
    poly_y = np.concatenate([yr, yl[::-1], [yr[0]]])
    ax.fill(poly_x, poly_y, color=color, alpha=fill_alpha, zorder=1)

    # Draw edges
    ax.plot(xr, yr, color=edge_color, linewidth=linewidth, alpha=alpha, zorder=2)
    ax.plot(xl, yl, color=edge_color, linewidth=linewidth, alpha=alpha, zorder=2)

    # Draw centerline (thin, subtle)
    ax.plot(x, y, color=edge_color, linewidth=0.3, alpha=0.3, zorder=2)


def draw_highlighted_section(ax, x, y, wr, wl, idx_start, idx_end,
                              color=GOLD, alpha=0.5, edge_lw=2.5):
    """Highlight a section of track with bright color."""
    # Ensure minimum segment length for gradient computation
    if idx_end <= idx_start:
        idx_end = min(idx_start + 20, len(x) - 1)
    if idx_end - idx_start < 3:
        return  # too small to draw

    sl = slice(idx_start, idx_end + 1)
    xs, ys = x[sl], y[sl]
    wrs, wls = wr[sl], wl[sl]

    xr, yr, xl, yl = track_boundaries(xs, ys, wrs, wls)

    poly_x = np.concatenate([xr, xl[::-1]])
    poly_y = np.concatenate([yr, yl[::-1]])
    ax.fill(poly_x, poly_y, color=color, alpha=alpha, zorder=3)
    ax.plot(xr, yr, color=color, linewidth=edge_lw, alpha=0.9, zorder=4)
    ax.plot(xl, yl, color=color, linewidth=edge_lw, alpha=0.9, zorder=4)


def draw_raceline(ax, rx, ry, color='white', linewidth=1.2, alpha=0.4):
    """Draw the racing line as a thin dashed line."""
    ax.plot(rx, ry, color=color, linewidth=linewidth, alpha=alpha,
            linestyle='--', zorder=5)


def add_annotation(ax, text, xy, fontsize=10, color='white', weight='normal',
                   ha='center', va='center', bbox_color=None):
    """Add a text annotation with optional background box."""
    bbox_props = None
    if bbox_color:
        bbox_props = dict(boxstyle='round,pad=0.3', facecolor=bbox_color,
                          alpha=0.85, edgecolor='none')
    ax.text(xy[0], xy[1], text, fontsize=fontsize, color=color,
            fontweight=weight, ha=ha, va=va, bbox=bbox_props, zorder=10)


def clean_axes(ax):
    """Remove all axes decorations for infographic style."""
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect('equal')
    for spine in ax.spines.values():
        spine.set_visible(False)


def get_zone_data(circuit_name, corner_number=None):
    """Look up overtaking zone data by circuit name substring."""
    for z in OVERTAKING_ZONES:
        if circuit_name.lower() in z.circuit.lower():
            if corner_number is None or z.corner_number == corner_number:
                return z
    return None


def lr_ratio(zone):
    """Compute L/R ratio for an overtaking zone."""
    return zone.straight_length / zone.corner_radius


# ═══════════════════════════════════════════════════════
# Custom zone identification for specific circuits
# ═══════════════════════════════════════════════════════

def find_monza_t1(x, y):
    """Find Monza T1 (Variante del Rettifilo) - the first chicane after
    the main straight. The main straight is the longest segment going
    roughly north (positive y direction). The chicane is at the end."""
    s = cumulative_distance(x, y)
    kappa = curvature(x, y, smooth_window=20)
    abs_kappa = np.abs(kappa)

    # Monza's defining feature: very long straight.
    # Find the longest low-curvature segment.
    threshold = np.percentile(abs_kappa, 40)

    # Find all low-curvature runs
    runs = []
    in_run = False
    run_start = 0
    for i in range(len(abs_kappa)):
        if abs_kappa[i] < threshold and not in_run:
            run_start = i
            in_run = True
        elif abs_kappa[i] >= threshold and in_run:
            length = s[i] - s[run_start]
            runs.append((run_start, i, length))
            in_run = False
    if in_run:
        runs.append((run_start, len(x) - 1, s[-1] - s[run_start]))

    runs.sort(key=lambda r: r[2], reverse=True)

    if runs:
        straight_start, straight_end, _ = runs[0]
    else:
        straight_start, straight_end = 0, len(x) // 5

    # The corner (chicane) starts right after the straight
    corner_start = straight_end
    # Extend for ~150m worth of track
    corner_end = corner_start
    target_dist = s[corner_start] + 200
    for i in range(corner_start, len(x)):
        if s[i] > target_dist:
            corner_end = i
            break
    if corner_end == corner_start:
        corner_end = min(corner_start + 50, len(x) - 1)

    # Trim straight to show last ~800m approaching the chicane
    approach_dist = 800
    trim_start = straight_start
    for i in range(straight_start, straight_end):
        if s[straight_end] - s[i] < approach_dist:
            trim_start = i
            break

    return trim_start, straight_end, corner_start, corner_end


def find_montreal_t10(x, y):
    """Find Montreal Turn 10 (L'Epingle hairpin).
    It's the tightest corner on the circuit - look for maximum curvature."""
    s = cumulative_distance(x, y)
    kappa = curvature(x, y, smooth_window=20)
    abs_kappa = np.abs(kappa)

    # Find the tightest corner (highest curvature)
    # Use a rolling window to find the peak region
    window = 30
    rolling_kappa = np.convolve(abs_kappa, np.ones(window)/window, mode='same')
    peak_idx = np.argmax(rolling_kappa)

    # Find extent of the corner
    corner_threshold = 0.5 * rolling_kappa[peak_idx]
    corner_start = peak_idx
    corner_end = peak_idx
    for i in range(peak_idx, 0, -1):
        if rolling_kappa[i] < corner_threshold:
            corner_start = i
            break
    for i in range(peak_idx, len(rolling_kappa)):
        if rolling_kappa[i] < corner_threshold:
            corner_end = i
            break

    # The approach straight is before the corner
    # Look back ~500m from corner_start
    straight_end = corner_start
    target_dist = s[corner_start] - 500
    straight_start = 0
    for i in range(corner_start, 0, -1):
        if s[i] < target_dist:
            straight_start = i
            break

    return straight_start, straight_end, corner_start, corner_end


def find_primary_overtaking_zone(x, y, track_name):
    """Generic: find the primary overtaking zone (longest straight + following corner)."""
    s = cumulative_distance(x, y)
    kappa = curvature(x, y, smooth_window=20)
    abs_kappa = np.abs(kappa)

    # Find straight segments
    threshold = np.percentile(abs_kappa, 35)
    runs = []
    in_run = False
    run_start = 0
    for i in range(len(abs_kappa)):
        if abs_kappa[i] < threshold and not in_run:
            run_start = i
            in_run = True
        elif abs_kappa[i] >= threshold and in_run:
            length = s[i] - s[run_start]
            if length > 80:
                runs.append((run_start, i, length))
            in_run = False
    if in_run:
        length = s[-1] - s[run_start]
        if length > 80:
            runs.append((run_start, len(x)-1, length))

    runs.sort(key=lambda r: r[2], reverse=True)

    if not runs:
        n = len(x)
        return 0, n//5, n//5, n//4

    straight_start, straight_end, _ = runs[0]

    # Corner after straight
    corner_start = straight_end
    corner_end = corner_start
    target_dist = s[min(corner_start, len(s)-1)] + 150
    for i in range(corner_start, min(corner_start + len(x)//4, len(x))):
        if s[i] > target_dist:
            corner_end = i
            break
    if corner_end <= corner_start:
        corner_end = min(corner_start + 40, len(x) - 1)
    # Ensure minimum corner segment
    if corner_end - corner_start < 5:
        corner_end = min(corner_start + 30, len(x) - 1)

    # Show approach portion of straight (last 600m or full straight if shorter)
    approach_dist = 600
    trim_start = straight_start
    for i in range(straight_start, straight_end):
        if s[straight_end] - s[i] < approach_dist:
            trim_start = i
            break

    # Ensure straight segment is valid
    if straight_end <= trim_start:
        trim_start = max(0, straight_end - 50)

    return trim_start, straight_end, corner_start, corner_end


# ═══════════════════════════════════════════════════════
# Figure 1: Monza annotated
# ═══════════════════════════════════════════════════════

def circuit_monza_annotated():
    """Monza with its famous long straight into T1 chicane highlighted."""
    print("Generating circuit_monza_annotated.png ...")

    x, y, wr, wl = load_track('Monza')
    rx, ry = load_raceline('Monza')
    zone = get_zone_data('Monza', 1)

    ss, se, cs, ce = find_monza_t1(x, y)

    fig, ax = plt.subplots(figsize=(14, 10), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)

    # Draw full track
    draw_track(ax, x, y, wr, wl)

    # Draw raceline
    draw_raceline(ax, rx, ry)

    # Highlight the approach straight (gold)
    draw_highlighted_section(ax, x, y, wr, wl, ss, se,
                              color=HIGHLIGHT_STRAIGHT, alpha=0.45, edge_lw=2.0)

    # Highlight the braking/corner zone (red)
    draw_highlighted_section(ax, x, y, wr, wl, cs, ce,
                              color=HIGHLIGHT_BRAKE, alpha=0.5, edge_lw=2.5)

    # Annotations
    # Circuit name (top)
    ratio = lr_ratio(zone)
    rate = zone.overtake_success_rate

    ax.text(0.5, 0.97,
            'AUTODROMO NAZIONALE MONZA',
            transform=ax.transAxes, fontsize=22, fontweight='bold',
            color='white', ha='center', va='top', zorder=20)

    ax.text(0.5, 0.925,
            'Variante del Rettifilo  |  Turn 1 Chicane',
            transform=ax.transAxes, fontsize=14, fontweight='normal',
            color=GOLD, ha='center', va='top', zorder=20)

    # L/R ratio badge
    badge_text = f'L/R = {ratio:.1f}'
    ax.text(0.5, 0.88,
            badge_text,
            transform=ax.transAxes, fontsize=18, fontweight='bold',
            color='white', ha='center', va='top',
            bbox=dict(boxstyle='round,pad=0.4', facecolor=RED, alpha=0.9,
                      edgecolor='none'),
            zorder=20)

    # Success rate
    ax.text(0.5, 0.82,
            f'Pass success rate: {rate:.0%}',
            transform=ax.transAxes, fontsize=13,
            color='#cccccc', ha='center', va='top', zorder=20)

    # Label the straight
    mid_s = (ss + se) // 2
    # Place text offset from track
    sx, sy = x[mid_s], y[mid_s]
    dx_t = np.gradient(x)[mid_s]
    dy_t = np.gradient(y)[mid_s]
    norm_t = np.sqrt(dx_t**2 + dy_t**2)
    offset = 60
    label_x = sx - dy_t / norm_t * offset
    label_y = sy + dx_t / norm_t * offset
    add_annotation(ax, f'{zone.straight_length}m straight\n{zone.speed_trap_trailer} km/h',
                   (label_x, label_y), fontsize=11, color=GOLD, weight='bold',
                   bbox_color=BG_PANEL)

    # Label the corner
    mid_c = (cs + ce) // 2
    cx_pt, cy_pt = x[mid_c], y[mid_c]
    dx_t = np.gradient(x)[mid_c]
    dy_t = np.gradient(y)[mid_c]
    norm_t = np.sqrt(dx_t**2 + dy_t**2)
    offset = 70
    label_x = cx_pt - dy_t / norm_t * offset
    label_y = cy_pt + dx_t / norm_t * offset
    add_annotation(ax, f'R = {zone.corner_radius}m\n{zone.corner_min_speed} km/h',
                   (label_x, label_y), fontsize=11, color=RED, weight='bold',
                   bbox_color=BG_PANEL)

    # Legend
    legend_elements = [
        mpatches.Patch(color=HIGHLIGHT_STRAIGHT, alpha=0.7, label='Approach straight (slipstream zone)'),
        mpatches.Patch(color=HIGHLIGHT_BRAKE, alpha=0.7, label='Braking / corner zone'),
    ]
    leg = ax.legend(handles=legend_elements, loc='lower right',
                    fontsize=10, facecolor=BG_PANEL, edgecolor='none',
                    labelcolor='white', framealpha=0.9)
    leg.get_frame().set_linewidth(0)

    clean_axes(ax)
    ax.set_xlim(x.min() - 80, x.max() + 80)
    ax.set_ylim(y.min() - 80, y.max() + 80)

    fig.tight_layout(pad=1.0)
    fig.savefig(OUTPUT / 'circuit_monza_annotated.png', dpi=DPI,
                facecolor=BG_DARK, bbox_inches='tight')
    plt.close(fig)
    print("  -> Saved circuit_monza_annotated.png")


# ═══════════════════════════════════════════════════════
# Figure 2: Montreal annotated
# ═══════════════════════════════════════════════════════

def circuit_montreal_annotated():
    """Montreal with the hairpin (Turn 10) highlighted."""
    print("Generating circuit_montreal_annotated.png ...")

    x, y, wr, wl = load_track('Montreal')
    rx, ry = load_raceline('Montreal')
    zone = get_zone_data('Gilles Villeneuve', 10)

    ss, se, cs, ce = find_montreal_t10(x, y)

    fig, ax = plt.subplots(figsize=(14, 10), facecolor=BG_DARK)
    ax.set_facecolor(BG_DARK)

    draw_track(ax, x, y, wr, wl)
    draw_raceline(ax, rx, ry)

    # Highlight straight
    draw_highlighted_section(ax, x, y, wr, wl, ss, se,
                              color=HIGHLIGHT_STRAIGHT, alpha=0.45, edge_lw=2.0)

    # Highlight hairpin
    draw_highlighted_section(ax, x, y, wr, wl, cs, ce,
                              color=HIGHLIGHT_BRAKE, alpha=0.5, edge_lw=2.5)

    ratio = lr_ratio(zone)
    rate = zone.overtake_success_rate

    # Place title/header in the lower-left area to avoid the track
    ax.text(0.03, 0.03,
            'CIRCUIT GILLES VILLENEUVE',
            transform=ax.transAxes, fontsize=22, fontweight='bold',
            color='white', ha='left', va='bottom', zorder=20)

    ax.text(0.03, 0.08,
            "L'Epingle  |  Turn 10 Hairpin",
            transform=ax.transAxes, fontsize=14,
            color=GOLD, ha='left', va='bottom', zorder=20)

    badge_text = f'L/R = {ratio:.1f}'
    ax.text(0.03, 0.175,
            badge_text,
            transform=ax.transAxes, fontsize=18, fontweight='bold',
            color='white', ha='left', va='bottom',
            bbox=dict(boxstyle='round,pad=0.4', facecolor=RED, alpha=0.9,
                      edgecolor='none'),
            zorder=20)

    ax.text(0.03, 0.22,
            f'Pass success rate: {rate:.0%}',
            transform=ax.transAxes, fontsize=13,
            color='#cccccc', ha='left', va='bottom', zorder=20)

    # Label straight - offset away from track to avoid overlap
    mid_s = (ss + se) // 2
    sx, sy = x[mid_s], y[mid_s]
    dx_t = np.gradient(x)[mid_s]
    dy_t = np.gradient(y)[mid_s]
    norm_t = np.sqrt(dx_t**2 + dy_t**2)
    offset = 65
    label_x = sx + dy_t / norm_t * offset
    label_y = sy - dx_t / norm_t * offset
    add_annotation(ax, f'{zone.straight_length}m straight\n{zone.speed_trap_trailer} km/h',
                   (label_x, label_y), fontsize=11, color=GOLD, weight='bold',
                   bbox_color=BG_PANEL)

    # Label hairpin - offset away from track
    mid_c = (cs + ce) // 2
    cx_pt, cy_pt = x[mid_c], y[mid_c]
    dx_t = np.gradient(x)[mid_c]
    dy_t = np.gradient(y)[mid_c]
    norm_t = np.sqrt(dx_t**2 + dy_t**2)
    offset = 65
    label_x = cx_pt + dy_t / norm_t * offset
    label_y = cy_pt - dx_t / norm_t * offset
    add_annotation(ax, f'R = {zone.corner_radius}m\n180° hairpin',
                   (label_x, label_y), fontsize=11, color=RED, weight='bold',
                   bbox_color=BG_PANEL)

    legend_elements = [
        mpatches.Patch(color=HIGHLIGHT_STRAIGHT, alpha=0.7, label='Approach straight (DRS + slipstream)'),
        mpatches.Patch(color=HIGHLIGHT_BRAKE, alpha=0.7, label='Hairpin braking zone'),
    ]
    leg = ax.legend(handles=legend_elements, loc='upper right',
                    fontsize=10, facecolor=BG_PANEL, edgecolor='none',
                    labelcolor='white', framealpha=0.9)
    leg.set_zorder(25)

    clean_axes(ax)
    ax.set_xlim(x.min() - 60, x.max() + 60)
    ax.set_ylim(y.min() - 80, y.max() + 60)

    fig.tight_layout(pad=1.0)
    fig.savefig(OUTPUT / 'circuit_montreal_annotated.png', dpi=DPI,
                facecolor=BG_DARK, bbox_inches='tight')
    plt.close(fig)
    print("  -> Saved circuit_montreal_annotated.png")


# ═══════════════════════════════════════════════════════
# Figure 3: Comparison grid (6 circuits)
# ═══════════════════════════════════════════════════════

# Since Baku is not in the racetrack database (street circuit),
# we substitute with Spa (Les Combes) which has the next highest L/R.
GRID_CIRCUITS = [
    # (track_file, zone_circuit_name, corner_number, display_name, short_name)
    ('Shanghai',  'Shanghai',         14, 'SHANGHAI\nT14 Hairpin',    'Shanghai'),
    ('Spa',       'Spa-Francorchamps', 5, 'SPA\nLes Combes (T5)',    'Spa'),
    ('Sakhir',    'Bahrain',           1, 'BAHRAIN\nTurn 1',         'Bahrain'),
    ('Catalunya', 'Barcelona',         1, 'SPAIN\nTurn 1',           'Spain'),
    ('Melbourne', 'Albert Park',       1, 'MELBOURNE\nTurn 1',       'Melbourne'),
    ('Suzuka',    'Suzuka',           11, 'SUZUKA\nHairpin (T11)',   'Suzuka'),
]


def circuit_comparison_grid():
    """2x3 grid comparing 6 circuits with their primary overtaking zones."""
    print("Generating circuit_comparison_grid.png ...")

    fig, axes = plt.subplots(2, 3, figsize=(20, 14), facecolor=BG_DARK)

    # Title
    fig.text(0.5, 0.98,
             'OVERTAKING ZONES ACROSS THE CALENDAR',
             fontsize=26, fontweight='bold', color='white',
             ha='center', va='top')
    fig.text(0.5, 0.945,
             'Primary passing opportunity at each circuit  |  L/R = straight length / corner radius',
             fontsize=14, color='#aaaaaa', ha='center', va='top')

    for idx, (track_file, zone_name, corner_num, display_name, short_name) in enumerate(GRID_CIRCUITS):
        row, col = divmod(idx, 3)
        ax = axes[row, col]
        ax.set_facecolor(BG_PANEL)

        # Load data
        x, y, wr, wl = load_track(track_file)
        zone = get_zone_data(zone_name, corner_num)

        # Find overtaking zone
        if track_file == 'Suzuka':
            # Suzuka hairpin: use tightest corner method (like Montreal)
            ss, se, cs, ce = find_montreal_t10(x, y)
        elif track_file == 'Shanghai':
            # Shanghai: look for the back straight (longest) into hairpin
            ss, se, cs, ce = find_primary_overtaking_zone(x, y, track_file)
        else:
            ss, se, cs, ce = find_primary_overtaking_zone(x, y, track_file)

        # Draw track
        draw_track(ax, x, y, wr, wl, linewidth=0.8, alpha=0.5, fill_alpha=0.10)

        # Highlight zones
        draw_highlighted_section(ax, x, y, wr, wl, ss, se,
                                  color=HIGHLIGHT_STRAIGHT, alpha=0.4, edge_lw=1.5)
        draw_highlighted_section(ax, x, y, wr, wl, cs, ce,
                                  color=HIGHLIGHT_BRAKE, alpha=0.45, edge_lw=1.8)

        # Compute L/R and rate
        if zone:
            ratio = lr_ratio(zone)
            rate = zone.overtake_success_rate
            ratio_str = f'L/R = {ratio:.1f}'
            rate_str = f'{rate:.0%} success'
        else:
            ratio_str = 'N/A'
            rate_str = ''

        # Circuit name
        ax.text(0.5, 0.97, display_name,
                transform=ax.transAxes, fontsize=13, fontweight='bold',
                color='white', ha='center', va='top', zorder=20,
                linespacing=1.3)

        # L/R ratio badge
        # Color-code the badge: green for high L/R (easy), red for low (hard)
        if zone:
            ratio_val = ratio
            if ratio_val > 30:
                badge_color = GREEN
            elif ratio_val > 15:
                badge_color = GOLD
            else:
                badge_color = RED
        else:
            badge_color = DARK

        ax.text(0.5, 0.12, ratio_str,
                transform=ax.transAxes, fontsize=16, fontweight='bold',
                color='white', ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.3', facecolor=badge_color,
                          alpha=0.9, edgecolor='none'),
                zorder=20)

        ax.text(0.5, 0.04, rate_str,
                transform=ax.transAxes, fontsize=11,
                color='#bbbbbb', ha='center', va='center', zorder=20)

        clean_axes(ax)
        margin = max(x.max() - x.min(), y.max() - y.min()) * 0.12
        ax.set_xlim(x.min() - margin, x.max() + margin)
        ax.set_ylim(y.min() - margin, y.max() + margin)

        # Panel border
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_color('#2a2a4a')
            spine.set_linewidth(1.5)

    # Color legend at bottom
    legend_elements = [
        mpatches.Patch(color=HIGHLIGHT_STRAIGHT, alpha=0.7, label='Approach straight'),
        mpatches.Patch(color=HIGHLIGHT_BRAKE, alpha=0.7, label='Braking zone'),
        mpatches.Patch(color=GREEN, alpha=0.9, label='High L/R (easy pass)'),
        mpatches.Patch(color=GOLD, alpha=0.9, label='Medium L/R'),
        mpatches.Patch(color=RED, alpha=0.9, label='Low L/R (hard pass)'),
    ]
    fig.legend(handles=legend_elements, loc='lower center', ncol=5,
               fontsize=12, facecolor=BG_DARK, edgecolor='none',
               labelcolor='white', framealpha=0.9,
               bbox_to_anchor=(0.5, 0.005))

    fig.subplots_adjust(hspace=0.15, wspace=0.08, top=0.92, bottom=0.06,
                        left=0.02, right=0.98)
    fig.savefig(OUTPUT / 'circuit_comparison_grid.png', dpi=DPI,
                facecolor=BG_DARK, bbox_inches='tight')
    plt.close(fig)
    print("  -> Saved circuit_comparison_grid.png")


# ═══════════════════════════════════════════════════════
# Figure 4: L/R Story — 3 circuits side-by-side
# ═══════════════════════════════════════════════════════

STORY_CIRCUITS = [
    # Easy pass: Shanghai (L/R ~ 45.6, 55% success) — long straight, tight hairpin
    ('Shanghai', 'Shanghai', 14, 'SHANGHAI', 'Long straight into tight hairpin'),
    # Medium: Sakhir (L/R ~ 22.3, 48% success)
    ('Sakhir', 'Bahrain', 1, 'BAHRAIN', 'Medium straight, moderate corner'),
    # Hard pass: Melbourne (L/R ~ 5.9, 28% success) — short straight, sweeping bend
    ('Melbourne', 'Albert Park', 1, 'MELBOURNE', 'Short straight into gentle bend'),
]


def circuit_lr_story():
    """Three circuits side-by-side telling the L/R story:
    easy pass (high L/R) -> medium -> hard pass (low L/R)."""
    print("Generating circuit_lr_story.png ...")

    fig, axes = plt.subplots(1, 3, figsize=(22, 9), facecolor=BG_DARK)

    # Overall title
    fig.text(0.5, 0.99,
             'THE L/R RATIO: WHY SOME CIRCUITS CREATE MORE OVERTAKING',
             fontsize=24, fontweight='bold', color='white',
             ha='center', va='top')
    fig.text(0.5, 0.945,
             'L/R = straight length / corner radius  —  Higher ratio = easier to pass',
             fontsize=14, color='#aaaaaa', ha='center', va='top')

    difficulty_labels = ['EASY PASS', 'MEDIUM', 'HARD PASS']
    difficulty_colors = [GREEN, GOLD, RED]
    arrow_labels = [
        'Long straight builds\nhuge speed advantage',
        'Moderate straight gives\ndecent slipstream',
        'Short straight = minimal\nspeed advantage'
    ]

    for idx, (track_file, zone_name, corner_num, display_name, subtitle) in enumerate(STORY_CIRCUITS):
        ax = axes[idx]
        ax.set_facecolor(BG_PANEL)

        x, y, wr, wl = load_track(track_file)
        zone = get_zone_data(zone_name, corner_num)

        # Find zone
        if track_file == 'Shanghai':
            ss, se, cs, ce = find_primary_overtaking_zone(x, y, track_file)
        else:
            ss, se, cs, ce = find_primary_overtaking_zone(x, y, track_file)

        # Draw track
        draw_track(ax, x, y, wr, wl, linewidth=0.7, alpha=0.5, fill_alpha=0.10)

        # Highlight zones
        draw_highlighted_section(ax, x, y, wr, wl, ss, se,
                                  color=HIGHLIGHT_STRAIGHT, alpha=0.4, edge_lw=1.8)
        draw_highlighted_section(ax, x, y, wr, wl, cs, ce,
                                  color=HIGHLIGHT_BRAKE, alpha=0.45, edge_lw=2.0)

        ratio = lr_ratio(zone)
        rate = zone.overtake_success_rate

        # Difficulty label at very top
        ax.text(0.5, 0.99, difficulty_labels[idx],
                transform=ax.transAxes, fontsize=14, fontweight='bold',
                color=difficulty_colors[idx], ha='center', va='top',
                bbox=dict(boxstyle='round,pad=0.3', facecolor=BG_DARK,
                          alpha=0.8, edgecolor=difficulty_colors[idx],
                          linewidth=2),
                zorder=20)

        # Circuit name
        ax.text(0.5, 0.90, display_name,
                transform=ax.transAxes, fontsize=18, fontweight='bold',
                color='white', ha='center', va='top', zorder=20)

        ax.text(0.5, 0.84, subtitle,
                transform=ax.transAxes, fontsize=10,
                color='#aaaaaa', ha='center', va='top', zorder=20,
                style='italic')

        # Stats at bottom
        ax.text(0.5, 0.14, f'L/R = {ratio:.1f}',
                transform=ax.transAxes, fontsize=20, fontweight='bold',
                color='white', ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.3',
                          facecolor=difficulty_colors[idx], alpha=0.9,
                          edgecolor='none'),
                zorder=20)

        ax.text(0.5, 0.06,
                f'L = {zone.straight_length}m  |  R = {zone.corner_radius}m  |  Success: {rate:.0%}',
                transform=ax.transAxes, fontsize=11,
                color='#cccccc', ha='center', va='center', zorder=20)

        clean_axes(ax)
        margin = max(x.max() - x.min(), y.max() - y.min()) * 0.12
        ax.set_xlim(x.min() - margin, x.max() + margin)
        ax.set_ylim(y.min() - margin, y.max() + margin)

        # Panel border
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_color(difficulty_colors[idx])
            spine.set_linewidth(2)
            spine.set_alpha(0.5)

    # Arrow between panels: Easy -> Medium -> Hard (left to right)
    fig.text(0.355, 0.50, '\u25B6', fontsize=30, color='#666666',
             ha='center', va='center', fontweight='bold')
    fig.text(0.355, 0.44, 'Harder to\novertake \u25B6', fontsize=9, color='#888888',
             ha='center', va='top')

    fig.text(0.665, 0.50, '\u25B6', fontsize=30, color='#666666',
             ha='center', va='center', fontweight='bold')
    fig.text(0.665, 0.44, 'Harder to\novertake \u25B6', fontsize=9, color='#888888',
             ha='center', va='top')

    fig.subplots_adjust(wspace=0.12, top=0.90, bottom=0.04, left=0.02, right=0.98)
    fig.savefig(OUTPUT / 'circuit_lr_story.png', dpi=DPI,
                facecolor=BG_DARK, bbox_inches='tight')
    plt.close(fig)
    print("  -> Saved circuit_lr_story.png")


# ═══════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════

if __name__ == '__main__':
    print(f"Track directory: {TRACK_DIR}")
    print(f"Output directory: {OUTPUT}")
    print()

    circuit_monza_annotated()
    circuit_montreal_annotated()
    circuit_comparison_grid()
    circuit_lr_story()

    print()
    print("All circuit graphics generated!")
