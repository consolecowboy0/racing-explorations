"""
Animated GIF: Slipstream Passing Equity at the Hairpin
=======================================================
Dual-panel animation:
  Left:  Bird's-eye view of both cars moving through straight → hairpin → exit
  Right: Speed-vs-distance chart with sweeping position indicator

Produces: slipstream_equity.gif
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import FancyArrowPatch
from pathlib import Path

from simulation import (
    CarParams, SlipstreamParams, HairpinParams, TrackParams,
    PassingScenario, StraightAccelModel, BrakingModel,
    RacingLineModel, RHO_AIR
)

OUTPUT_DIR = Path(__file__).parent

# ─────────────────────────────────────────────
# Run simulation and build data arrays
# ─────────────────────────────────────────────

def build_simulation_data():
    """Run the simulation and build per-phase distance/speed arrays."""
    car = CarParams()
    slip = SlipstreamParams(eta_0=0.35)
    track = TrackParams(straight_length=600, exit_length=200)
    scenario = PassingScenario(car, slip, track, line_offset=0.7)
    result = scenario.run()
    rl = RacingLineModel(track.hairpin)

    # Phase 1: Approach straight
    leader_accel = StraightAccelModel(car, drag_reduction=0.0)
    trailer_accel = StraightAccelModel(car, drag_reduction=slip.eta)
    lead_straight = leader_accel.simulate_straight(80.0, track.straight_length)
    trail_straight = trailer_accel.simulate_straight(80.0, track.straight_length)

    # Phase 2: Braking (numerical)
    brake_model = BrakingModel(car)
    lead_brake = brake_model.braking_distance_numerical(
        result['v_lead_straight'], result['v_lead_corner'])
    trail_brake = brake_model.braking_distance_numerical(
        result['v_trail_straight'], result['v_trail_corner'])

    # Phase 3: Corner (constant speed segments)
    corner_len_lead = rl.arc_length(result['R_opt'])
    corner_len_trail = rl.arc_length(result['R_sub'])

    # Phase 4: Exit
    exit_lead = StraightAccelModel(car).simulate_straight(result['v_lead_corner'], track.exit_length)
    exit_trail = StraightAccelModel(car).simulate_straight(result['v_trail_corner'], track.exit_length)

    # Build concatenated arrays for LEADER
    d_offset = 0
    d_lead_parts = []
    v_lead_parts = []

    d_lead_parts.append(lead_straight['distance'])
    v_lead_parts.append(lead_straight['speed'])
    d_offset = lead_straight['distance'][-1]

    d_lead_parts.append(d_offset + lead_brake[0])
    v_lead_parts.append(lead_brake[1])
    d_offset += lead_brake[0][-1]

    n_corner = 50
    d_lead_parts.append(np.linspace(d_offset, d_offset + corner_len_lead, n_corner))
    v_lead_parts.append(np.full(n_corner, result['v_lead_corner']))
    d_offset += corner_len_lead

    d_lead_parts.append(d_offset + exit_lead['distance'])
    v_lead_parts.append(exit_lead['speed'])

    d_lead = np.concatenate(d_lead_parts)
    v_lead = np.concatenate(v_lead_parts)

    # Build concatenated arrays for TRAILER
    d_offset = 0
    d_trail_parts = []
    v_trail_parts = []

    d_trail_parts.append(trail_straight['distance'])
    v_trail_parts.append(trail_straight['speed'])
    d_offset = trail_straight['distance'][-1]

    d_trail_parts.append(d_offset + trail_brake[0])
    v_trail_parts.append(trail_brake[1])
    d_offset += trail_brake[0][-1]

    d_trail_parts.append(np.linspace(d_offset, d_offset + corner_len_trail, n_corner))
    v_trail_parts.append(np.full(n_corner, result['v_trail_corner']))
    d_offset += corner_len_trail

    d_trail_parts.append(d_offset + exit_trail['distance'])
    v_trail_parts.append(exit_trail['speed'])

    d_trail = np.concatenate(d_trail_parts)
    v_trail = np.concatenate(v_trail_parts)

    # Phase boundaries (leader distances)
    phase_bounds = {
        'straight_end': track.straight_length,
        'brake_end': track.straight_length + result['s_brake_lead'],
        'corner_end': track.straight_length + result['s_brake_lead'] + corner_len_lead,
        'total': d_lead[-1],
    }

    return {
        'd_lead': d_lead, 'v_lead': v_lead,
        'd_trail': d_trail, 'v_trail': v_trail,
        'result': result, 'track': track,
        'phase_bounds': phase_bounds,
        'corner_len_lead': corner_len_lead,
        'corner_len_trail': corner_len_trail,
    }


# ─────────────────────────────────────────────
# Track geometry for bird's-eye view
# ─────────────────────────────────────────────

def build_track_paths(data):
    """
    Build (x, y) path arrays for both cars on a visual track layout.

    Layout (compressed for visual clarity):
      - Entry straight runs upward on the right
      - Hairpin at the top (180-degree, opening downward)
      - Exit straight runs downward on the left
    """
    track = data['track']
    result = data['result']
    hp = track.hairpin
    R = hp.radius
    W = hp.track_width
    R_inner = R - W / 2
    R_outer = R + W / 2

    # Visual compression: shrink the straights so the hairpin is prominent
    vis_straight = 120.0   # visual length for approach straight
    vis_brake = 60.0       # visual length for braking zone
    vis_exit = 80.0        # visual length for exit straight

    # Actual distances
    actual_straight = track.straight_length
    actual_brake = result['s_brake_lead']
    actual_corner_lead = data['corner_len_lead']
    actual_corner_trail = data['corner_len_trail']
    actual_exit = track.exit_length

    # Hairpin center at (0, 0), opening downward
    # Entry straight extends down-right, exit straight extends down-left

    def build_path(R_eff, actual_brake_dist, actual_corner_len):
        """Build a path for one car through the full track."""
        pts = []
        dists = []

        total_actual_up = actual_straight + actual_brake_dist
        total_vis_up = vis_straight + vis_brake

        # x position on entry side: offset toward inside for tighter line
        x_entry = R_eff * np.cos(-np.pi / 2)  # where the arc starts
        # For smooth connection, entry straight x = same as arc start x
        arc_start_x = R_eff * np.cos(-np.pi / 2)  # = 0 for -pi/2
        # Actually cos(-pi/2) ≈ 0, so entry goes up at x ≈ R (track center)
        # Let's connect the straight to the arc smoothly:
        # Arc at angle -pi/2: x = R_eff * cos(-pi/2) = 0, y = R_eff * sin(-pi/2) = -R_eff
        # But we want the hairpin opening downward, so flip:
        # Arc from angle -pi/2 to +pi/2, center at origin
        # At -pi/2: (0, -R_eff) — this is the entry point (bottom-right of hairpin)
        # At +pi/2: (0, +R_eff) — wait, that goes up not left.

        # Let me use a cleaner geometry:
        # Hairpin center at (0, R_center) where R_center makes the entry tangent
        # Simpler: arc from 0 to pi, centered at (0, 0), going counterclockwise
        # At angle 0: (R_eff, 0) — entry from right
        # At angle pi: (-R_eff, 0) — exit to left

        # Phase 1+2: Approach + braking (upward on right side to hairpin entry)
        # Hairpin entry point: (R_eff, 0)
        n_up = 300
        for i in range(n_up):
            frac = i / (n_up - 1)
            x = R_eff
            y = -total_vis_up + frac * total_vis_up  # going up to y=0
            pts.append((x, y))
            dists.append(frac * total_actual_up)

        # Phase 3: Hairpin (arc from 0 to pi around origin)
        n_corner = 150
        for i in range(1, n_corner):  # skip i=0 to avoid duplicate with straight end
            frac = i / (n_corner - 1)
            angle = frac * np.pi  # 0 to pi
            x = R_eff * np.cos(angle)
            y = R_eff * np.sin(angle)
            pts.append((x, y))
            dists.append(total_actual_up + frac * actual_corner_len)

        # Phase 4: Exit straight (downward on left side from (-R_eff, 0))
        n_exit = 150
        for i in range(1, n_exit):  # skip i=0 to avoid duplicate
            frac = i / (n_exit - 1)
            x = -R_eff
            y = -frac * vis_exit
            pts.append((x, y))
            dists.append(total_actual_up + actual_corner_len + frac * actual_exit)

        return np.array(pts), np.array(dists)

    # Build paths for each car
    lead_path, lead_cum = build_path(
        result['R_opt'], result['s_brake_lead'], data['corner_len_lead'])
    trail_path, trail_cum = build_path(
        result['R_sub'], result['s_brake_trail'], data['corner_len_trail'])

    # Track walls for drawing — arc from 0 to pi
    n_wall = 200
    angles = np.linspace(0, np.pi, n_wall)

    walls = {
        'inner_x': R_inner * np.cos(angles),
        'inner_y': R_inner * np.sin(angles),
        'outer_x': R_outer * np.cos(angles),
        'outer_y': R_outer * np.sin(angles),
        'vis_straight': vis_straight,
        'vis_brake': vis_brake,
        'vis_exit': vis_exit,
        'R_inner': R_inner,
        'R_outer': R_outer,
    }

    return lead_path, lead_cum, trail_path, trail_cum, walls


def interp_position(path, cum_dist, target_dist):
    """Interpolate (x, y) position for a given distance along the path."""
    x = np.interp(target_dist, cum_dist, path[:, 0])
    y = np.interp(target_dist, cum_dist, path[:, 1])
    return x, y


# ─────────────────────────────────────────────
# Build the animation
# ─────────────────────────────────────────────

def create_animation():
    print("Building simulation data...")
    data = build_simulation_data()
    result = data['result']
    pb = data['phase_bounds']

    print("Building track geometry...")
    lead_path, lead_cum, trail_path, trail_cum, walls = build_track_paths(data)

    # Distance schedule: sweep through the full distance with phase-aware pacing
    total_dist = data['d_lead'][-1]
    n_frames = 200
    n_hold = 30  # hold frames at end
    distances = np.linspace(0, total_dist, n_frames)

    # Speed interpolation functions
    def get_lead_speed(d):
        return np.interp(d, data['d_lead'], data['v_lead'])

    def get_trail_speed(d):
        return np.interp(d, data['d_trail'], data['v_trail'])

    # Cumulative time arrays (integrate dt = ds/v)
    def build_time_array(d_arr, v_arr):
        t = [0.0]
        for i in range(1, len(d_arr)):
            ds = d_arr[i] - d_arr[i - 1]
            v_avg = 0.5 * (v_arr[i] + v_arr[i - 1])
            if v_avg > 0.1:
                t.append(t[-1] + ds / v_avg)
            else:
                t.append(t[-1])
        return np.array(t)

    t_lead_arr = build_time_array(data['d_lead'], data['v_lead'])
    t_trail_arr = build_time_array(data['d_trail'], data['v_trail'])

    def get_lead_time(d):
        return np.interp(d, data['d_lead'], t_lead_arr)

    def get_trail_time(d):
        return np.interp(d, data['d_trail'], t_trail_arr)

    # ── Figure setup ──
    fig, (ax_track, ax_speed) = plt.subplots(1, 2, figsize=(16, 7),
                                              gridspec_kw={'width_ratios': [1, 1.3]})
    fig.patch.set_facecolor('#1a1a2e')

    # ── Left panel: Track view ──
    ax_track.set_facecolor('#1a1a2e')
    ax_track.set_aspect('equal')

    total_vis = walls['vis_straight'] + walls['vis_brake']
    R_in = walls['R_inner']
    R_out = walls['R_outer']

    # Arc from 0 to pi (right to left, passing over the top)
    angles = np.linspace(0, np.pi, 200)
    x_in = R_in * np.cos(angles)
    y_in = R_in * np.sin(angles)
    x_out = R_out * np.cos(angles)
    y_out = R_out * np.sin(angles)

    # Draw track surface
    # Entry straight (right side, going down from (R, 0))
    entry_x = [R_in, R_out, R_out, R_in]
    entry_y = [-total_vis, -total_vis, 0, 0]
    ax_track.fill(entry_x, entry_y, color='#2d2d44', zorder=0)

    # Exit straight (left side, going down from (-R, 0))
    exit_x = [-R_out, -R_in, -R_in, -R_out]
    exit_y = [-walls['vis_exit'], -walls['vis_exit'], 0, 0]
    ax_track.fill(exit_x, exit_y, color='#2d2d44', zorder=0)

    # Hairpin surface
    x_fill = np.concatenate([x_in, x_out[::-1]])
    y_fill = np.concatenate([y_in, y_out[::-1]])
    ax_track.fill(x_fill, y_fill, color='#2d2d44', zorder=0)

    # Track walls
    ax_track.plot(x_in, y_in, color='white', linewidth=2, zorder=2)
    ax_track.plot(x_out, y_out, color='white', linewidth=2, zorder=2)
    # Entry walls (right side)
    ax_track.plot([R_in, R_in], [-total_vis, 0], color='white', linewidth=2, zorder=2)
    ax_track.plot([R_out, R_out], [-total_vis, 0], color='white', linewidth=2, zorder=2)
    # Exit walls (left side)
    ax_track.plot([-R_in, -R_in], [-walls['vis_exit'], 0], color='white', linewidth=2, zorder=2)
    ax_track.plot([-R_out, -R_out], [-walls['vis_exit'], 0], color='white', linewidth=2, zorder=2)

    # Racing line guides (faint) — arc from 0 to pi
    R_opt = result['R_opt']
    R_sub = result['R_sub']
    x_opt = R_opt * np.cos(angles)
    y_opt = R_opt * np.sin(angles)
    x_sub = R_sub * np.cos(angles)
    y_sub = R_sub * np.sin(angles)
    ax_track.plot(x_opt, y_opt, color='#00cc66', linewidth=1.5, alpha=0.25, zorder=1, linestyle='--')
    ax_track.plot(x_sub, y_sub, color='#ff4444', linewidth=1.5, alpha=0.25, zorder=1, linestyle='--')

    # Car markers (will be updated)
    lead_marker, = ax_track.plot([], [], 'o', color='#00cc66', markersize=14,
                                  markeredgecolor='white', markeredgewidth=1.5, zorder=10)
    trail_marker, = ax_track.plot([], [], 'o', color='#ff4444', markersize=14,
                                   markeredgecolor='white', markeredgewidth=1.5, zorder=10)

    # Car trails
    trail_len = 12
    lead_trail_x, lead_trail_y = [], []
    trail_trail_x, trail_trail_y = [], []
    lead_trail_line, = ax_track.plot([], [], '-', color='#00cc66', linewidth=2, alpha=0.4, zorder=5)
    trail_trail_line, = ax_track.plot([], [], '-', color='#ff4444', linewidth=2, alpha=0.4, zorder=5)

    # Speed labels
    lead_speed_text = ax_track.text(0, 0, '', color='#00cc66', fontsize=10,
                                     fontweight='bold', ha='left', va='center', zorder=11)
    trail_speed_text = ax_track.text(0, 0, '', color='#ff4444', fontsize=10,
                                      fontweight='bold', ha='left', va='center', zorder=11)

    # Phase label
    phase_text = ax_track.text(0, R_out + 8, '', color='white', fontsize=14,
                                fontweight='bold', ha='center', va='bottom', zorder=11,
                                bbox=dict(boxstyle='round,pad=0.3', facecolor='#333355',
                                          edgecolor='white', alpha=0.9))

    # Legend labels
    ax_track.text(R_out + 3, -total_vis + 5, 'LEADER', color='#00cc66',
                  fontsize=10, fontweight='bold', va='bottom')
    ax_track.text(R_out + 3, -total_vis + 15, 'TRAILER', color='#ff4444',
                  fontsize=10, fontweight='bold', va='bottom')

    ax_track.set_xlim(-R_out - 15, R_out + 25)
    ax_track.set_ylim(-total_vis - 10, R_out + 18)
    ax_track.set_xticks([])
    ax_track.set_yticks([])
    for spine in ax_track.spines.values():
        spine.set_visible(False)

    # ── Right panel: Speed vs distance ──
    ax_speed.set_facecolor('#1a1a2e')

    # Pre-draw full speed profiles (faint)
    ax_speed.plot(data['d_lead'], data['v_lead'] * 3.6, color='#00cc66',
                  linewidth=1.5, alpha=0.25, zorder=1)
    ax_speed.plot(data['d_trail'], data['v_trail'] * 3.6, color='#ff4444',
                  linewidth=1.5, alpha=0.25, zorder=1)

    # Phase shading
    ax_speed.axvspan(0, pb['straight_end'], alpha=0.06, color='#4488ff', zorder=0)
    ax_speed.axvspan(pb['straight_end'], pb['brake_end'], alpha=0.06, color='#ffaa44', zorder=0)
    ax_speed.axvspan(pb['brake_end'], pb['corner_end'], alpha=0.06, color='#ff4444', zorder=0)
    ax_speed.axvspan(pb['corner_end'], pb['total'], alpha=0.06, color='#44ff88', zorder=0)

    # Phase labels at top
    label_y = max(data['v_lead'].max(), data['v_trail'].max()) * 3.6 + 15
    ax_speed.text(pb['straight_end'] / 2, label_y, 'STRAIGHT', color='#6699cc',
                  fontsize=8, ha='center', va='bottom', alpha=0.6)
    ax_speed.text((pb['straight_end'] + pb['brake_end']) / 2, label_y, 'BRAKE',
                  color='#cc8844', fontsize=8, ha='center', va='bottom', alpha=0.6)
    ax_speed.text((pb['brake_end'] + pb['corner_end']) / 2, label_y, 'CORNER',
                  color='#cc4444', fontsize=8, ha='center', va='bottom', alpha=0.6)
    ax_speed.text((pb['corner_end'] + pb['total']) / 2, label_y, 'EXIT',
                  color='#44cc88', fontsize=8, ha='center', va='bottom', alpha=0.6)

    # Animated elements on speed chart
    lead_speed_line, = ax_speed.plot([], [], color='#00cc66', linewidth=2.5, zorder=3,
                                      label='Leader')
    trail_speed_line, = ax_speed.plot([], [], color='#ff4444', linewidth=2.5, zorder=3,
                                       label='Trailer')
    lead_dot, = ax_speed.plot([], [], 'o', color='#00cc66', markersize=10,
                               markeredgecolor='white', markeredgewidth=1.5, zorder=5)
    trail_dot, = ax_speed.plot([], [], 'o', color='#ff4444', markersize=10,
                                markeredgecolor='white', markeredgewidth=1.5, zorder=5)
    sweep_line = ax_speed.axvline(x=0, color='white', linewidth=1, alpha=0.5, linestyle='--', zorder=2)

    ax_speed.set_xlabel('Distance (m)', fontsize=12, color='white')
    ax_speed.set_ylabel('Speed (km/h)', fontsize=12, color='white')
    ax_speed.set_xlim(0, total_dist * 1.02)
    ax_speed.set_ylim(0, label_y + 20)
    ax_speed.tick_params(colors='white')
    ax_speed.legend(loc='upper left', fontsize=10, facecolor='#2d2d44',
                    edgecolor='white', labelcolor='white')
    for spine in ax_speed.spines.values():
        spine.set_color('#555577')

    # Advantage bar below speed chart
    ax_bar = fig.add_axes([0.55, 0.04, 0.38, 0.03])  # [left, bottom, width, height]
    ax_bar.set_facecolor('#1a1a2e')
    ax_bar.set_xlim(-500, 500)
    ax_bar.set_ylim(0, 1)
    ax_bar.set_xticks([])
    ax_bar.set_yticks([])
    for spine in ax_bar.spines.values():
        spine.set_color('#555577')
    ax_bar.axvline(x=0, color='white', linewidth=1, alpha=0.4)
    bar_fill = ax_bar.barh(0.5, 0, height=0.8, color='#ff4444', zorder=2)
    bar_text = ax_bar.text(0, 0.5, '', color='white', fontsize=9,
                            fontweight='bold', ha='center', va='center', zorder=3)
    ax_bar.text(-480, 0.5, '← Leader', color='#00cc66', fontsize=8, va='center', alpha=0.7)
    ax_bar.text(480, 0.5, 'Trailer →', color='#ff4444', fontsize=8, va='center',
                ha='right', alpha=0.7)

    # Title
    fig.suptitle('Slipstream Passing Equity at the Hairpin', color='white',
                 fontsize=16, fontweight='bold', y=0.97)

    # Equity result text (hidden until end)
    equity_text = fig.text(0.5, 0.5, '', color='white', fontsize=22,
                           fontweight='bold', ha='center', va='center',
                           transform=fig.transFigure, zorder=100,
                           bbox=dict(boxstyle='round,pad=0.5', facecolor='#1a1a2e',
                                     edgecolor='#00cc66', alpha=0.95, linewidth=2),
                           visible=False)

    plt.subplots_adjust(left=0.03, right=0.97, top=0.92, bottom=0.10, wspace=0.15)

    # ── Animation update function ──
    def get_phase(d):
        if d < pb['straight_end']:
            return 'APPROACH STRAIGHT'
        elif d < pb['brake_end']:
            return 'BRAKING ZONE'
        elif d < pb['corner_end']:
            return 'HAIRPIN CORNER'
        else:
            return 'EXIT ACCELERATION'

    phase_colors = {
        'APPROACH STRAIGHT': '#4488ff',
        'BRAKING ZONE': '#ffaa44',
        'HAIRPIN CORNER': '#ff6666',
        'EXIT ACCELERATION': '#44ff88',
    }

    def update(frame):
        if frame < n_frames:
            d = distances[frame]
        else:
            d = distances[-1]  # hold

        # Current speeds
        v_lead = get_lead_speed(d)
        v_trail = get_trail_speed(d)

        # Current times
        t_lead = get_lead_time(d)
        t_trail = get_trail_time(d)
        delta_t_ms = (t_lead - t_trail) * 1000  # positive = trailer advantage

        # Current phase
        phase = get_phase(d)

        # ── Update track view ──
        lx, ly = interp_position(lead_path, lead_cum, d)
        tx, ty = interp_position(trail_path, trail_cum, d)

        lead_marker.set_data([lx], [ly])
        trail_marker.set_data([tx], [ty])

        # Update trails
        lead_trail_x.append(lx)
        lead_trail_y.append(ly)
        trail_trail_x.append(tx)
        trail_trail_y.append(ty)
        if len(lead_trail_x) > trail_len:
            lead_trail_x.pop(0)
            lead_trail_y.pop(0)
            trail_trail_x.pop(0)
            trail_trail_y.pop(0)
        lead_trail_line.set_data(lead_trail_x, lead_trail_y)
        trail_trail_line.set_data(trail_trail_x, trail_trail_y)

        # Speed labels
        lead_speed_text.set_text(f'{v_lead * 3.6:.0f} km/h')
        lead_speed_text.set_position((lx + 4, ly))
        trail_speed_text.set_text(f'{v_trail * 3.6:.0f} km/h')
        trail_speed_text.set_position((tx + 4, ty - 5))

        # Phase label
        phase_text.set_text(phase)
        phase_text.get_bbox_patch().set_facecolor(phase_colors.get(phase, '#333355'))

        # ── Update speed chart ──
        # Draw filled speed lines up to current distance
        mask_lead = data['d_lead'] <= d
        mask_trail = data['d_trail'] <= d
        lead_speed_line.set_data(data['d_lead'][mask_lead], data['v_lead'][mask_lead] * 3.6)
        trail_speed_line.set_data(data['d_trail'][mask_trail], data['v_trail'][mask_trail] * 3.6)

        # Dots at current position
        lead_dot.set_data([d], [v_lead * 3.6])
        trail_dot.set_data([d], [v_trail * 3.6])

        # Sweep line
        sweep_line.set_xdata([d, d])

        # ── Update advantage bar ──
        bar_fill[0].set_width(delta_t_ms)
        bar_color = '#ff4444' if delta_t_ms > 0 else '#00cc66'
        bar_fill[0].set_color(bar_color)
        sign = '+' if delta_t_ms > 0 else ''
        bar_text.set_text(f'{sign}{delta_t_ms:.0f} ms')
        bar_text.set_position((np.clip(delta_t_ms, -400, 400), 0.5))

        # ── Final hold: show equity result ──
        if frame >= n_frames + n_hold // 2:
            equity_text.set_visible(True)
            equity_text.set_text(
                f'EQUITY RATIO: {result["equity_ratio"]:.4f}\n'
                f'Difference: {(result["T_lead"] - result["T_trail"])*1000:.0f} ms\n'
                f'APPROXIMATELY EQUAL'
            )
        else:
            equity_text.set_visible(False)

        return (lead_marker, trail_marker, lead_trail_line, trail_trail_line,
                lead_speed_text, trail_speed_text, phase_text,
                lead_speed_line, trail_speed_line, lead_dot, trail_dot,
                sweep_line, bar_text, equity_text)

    total_frames = n_frames + n_hold
    print(f"Creating animation ({total_frames} frames)...")

    anim = FuncAnimation(fig, update, frames=total_frames, interval=50, blit=False)

    output_path = OUTPUT_DIR / 'slipstream_equity.gif'
    print(f"Saving to {output_path}...")
    anim.save(str(output_path), writer=PillowWriter(fps=20), dpi=100)
    plt.close(fig)
    print(f"Done! Saved {output_path}")
    print(f"File size: {output_path.stat().st_size / 1024 / 1024:.1f} MB")


if __name__ == '__main__':
    create_animation()
