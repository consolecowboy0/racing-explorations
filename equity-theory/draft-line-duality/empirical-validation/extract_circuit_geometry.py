"""
Extract straight lengths and turn radii from TUMFTM racetrack-database.

Reads (x, y) centerline CSVs, fits cubic splines, computes curvature,
segments each track into straights and turns, and cross-references
with our existing overtaking zone dataset.

Data source: https://github.com/TUMFTM/racetrack-database
"""

import csv
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Tuple, Optional

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import uniform_filter1d

# ── Paths ──────────────────────────────────────────────

ROOT = Path(__file__).resolve().parent.parent.parent.parent
TRACKS_DIR = ROOT / "racetrack-database" / "tracks"
RACELINES_DIR = ROOT / "racetrack-database" / "racelines"
OUTPUT_DIR = Path(__file__).resolve().parent


# ── Data structures ────────────────────────────────────

@dataclass
class Segment:
    """A track segment: either a straight or a turn."""
    seg_type: str           # "straight" or "turn"
    start_s: float          # arc-length start (m)
    end_s: float            # arc-length end (m)
    length: float           # segment length (m)
    # Turn-specific
    mean_radius: float = 0.0       # mean turn radius (m), 0 for straights
    min_radius: float = 0.0        # tightest radius in segment (m)
    direction: str = ""            # "left" or "right"
    angle_change: float = 0.0      # total heading change (degrees)


@dataclass
class TrackGeometry:
    """Complete geometric decomposition of a circuit."""
    name: str
    total_length: float            # total track length (m)
    segments: List[Segment] = field(default_factory=list)

    @property
    def straights(self) -> List[Segment]:
        return [s for s in self.segments if s.seg_type == "straight"]

    @property
    def turns(self) -> List[Segment]:
        return [s for s in self.segments if s.seg_type == "turn"]

    @property
    def num_turns(self) -> int:
        return len(self.turns)

    @property
    def longest_straight(self) -> float:
        ss = self.straights
        return max(s.length for s in ss) if ss else 0.0

    @property
    def tightest_turn(self) -> float:
        tt = self.turns
        return min(s.min_radius for s in tt) if tt else float('inf')


# ── Spline fitting and curvature ───────────────────────

def load_centerline(track_name: str) -> Tuple[np.ndarray, np.ndarray]:
    """Load (x, y) centerline from CSV."""
    path = TRACKS_DIR / f"{track_name}.csv"
    xs, ys = [], []
    with open(path) as f:
        reader = csv.reader(f)
        for row in reader:
            if row[0].startswith('#'):
                continue
            xs.append(float(row[0]))
            ys.append(float(row[1]))
    return np.array(xs), np.array(ys)


def load_track_widths(track_name: str) -> Tuple[np.ndarray, np.ndarray]:
    """Load track width (right, left) from CSV."""
    path = TRACKS_DIR / f"{track_name}.csv"
    wr, wl = [], []
    with open(path) as f:
        reader = csv.reader(f)
        for row in reader:
            if row[0].startswith('#'):
                continue
            wr.append(float(row[2]))
            wl.append(float(row[3]))
    return np.array(wr), np.array(wl)


def compute_arc_length(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Cumulative arc length along the centerline."""
    dx = np.diff(x)
    dy = np.diff(y)
    ds = np.sqrt(dx**2 + dy**2)
    s = np.zeros(len(x))
    s[1:] = np.cumsum(ds)
    return s


def compute_curvature(x: np.ndarray, y: np.ndarray, s: np.ndarray,
                      smooth_window: int = 15) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute signed curvature κ(s) via parametric cubic splines.

    κ = (x'y'' - y'x'') / (x'^2 + y'^2)^(3/2)

    Returns (kappa, heading) arrays.
    """
    # Close the loop by appending first points
    # (tracks are closed circuits)
    x_ext = np.concatenate([x, x[:3]])
    y_ext = np.concatenate([y, y[:3]])
    s_ext = np.concatenate([s, s[-1] + compute_arc_length(x[:4], y[:4])[1:]])

    cs_x = CubicSpline(s_ext, x_ext)
    cs_y = CubicSpline(s_ext, y_ext)

    # Derivatives at original s values
    dx = cs_x(s, 1)
    dy = cs_y(s, 1)
    ddx = cs_x(s, 2)
    ddy = cs_y(s, 2)

    # Curvature
    denom = (dx**2 + dy**2)**1.5
    kappa = (dx * ddy - dy * ddx) / np.where(denom > 1e-12, denom, 1e-12)

    # Smooth to remove noise from point discretization
    if smooth_window > 1:
        kappa = uniform_filter1d(kappa, size=smooth_window, mode='wrap')

    # Heading
    heading = np.arctan2(dy, dx)

    return kappa, heading


# ── Track segmentation ─────────────────────────────────

def segment_track(s: np.ndarray, kappa: np.ndarray, heading: np.ndarray,
                  curvature_threshold: float = 0.005,
                  min_straight_length: float = 30.0,
                  min_turn_length: float = 15.0) -> List[Segment]:
    """
    Segment a track into straights and turns based on curvature threshold.

    curvature_threshold: |κ| below this is considered "straight" (1/m)
        0.005 → radius > 200m is "straight"
    min_straight_length: merge short straights into adjacent turns
    min_turn_length: merge short turns into adjacent straights
    """
    n = len(s)
    is_turn = np.abs(kappa) > curvature_threshold

    # Find transitions
    segments = []
    i = 0
    while i < n:
        seg_start = i
        current_is_turn = is_turn[i]

        # Find end of this segment
        while i < n and is_turn[i] == current_is_turn:
            i += 1
        seg_end = i - 1

        # Compute segment properties
        start_s = s[seg_start]
        end_s = s[seg_end] if seg_end < n else s[-1]
        length = end_s - start_s

        if current_is_turn and length > 0:
            seg_kappa = kappa[seg_start:seg_end + 1]
            seg_heading = heading[seg_start:seg_end + 1]

            # Mean signed curvature → direction
            mean_signed_kappa = np.mean(seg_kappa)
            direction = "left" if mean_signed_kappa > 0 else "right"

            # Radii from absolute curvature
            abs_kappa = np.abs(seg_kappa)
            mean_abs_kappa = np.mean(abs_kappa)
            max_abs_kappa = np.max(abs_kappa)

            mean_radius = 1.0 / mean_abs_kappa if mean_abs_kappa > 1e-6 else 9999.0
            min_radius = 1.0 / max_abs_kappa if max_abs_kappa > 1e-6 else 9999.0

            # Heading change
            dh = np.diff(np.unwrap(seg_heading))
            angle_change = abs(np.degrees(np.sum(dh)))

            segments.append(Segment(
                seg_type="turn",
                start_s=start_s, end_s=end_s, length=length,
                mean_radius=mean_radius, min_radius=min_radius,
                direction=direction, angle_change=angle_change,
            ))
        elif length > 0:
            segments.append(Segment(
                seg_type="straight",
                start_s=start_s, end_s=end_s, length=length,
            ))

    # Merge short segments
    merged = _merge_short_segments(segments, min_straight_length, min_turn_length, kappa, s)
    return merged


def _merge_short_segments(segments: List[Segment],
                          min_straight: float,
                          min_turn: float,
                          kappa: np.ndarray,
                          s: np.ndarray) -> List[Segment]:
    """Merge segments that are too short into their neighbors."""
    if not segments:
        return segments

    # First pass: absorb short straights into adjacent turns
    merged = []
    for seg in segments:
        if seg.seg_type == "straight" and seg.length < min_straight and merged:
            # Absorb into previous turn if it exists
            if merged[-1].seg_type == "turn":
                prev = merged[-1]
                prev.end_s = seg.end_s
                prev.length = prev.end_s - prev.start_s
                continue
        merged.append(seg)

    # Second pass: absorb short turns into adjacent straights
    final = []
    for seg in merged:
        if seg.seg_type == "turn" and seg.length < min_turn and final:
            if final[-1].seg_type == "straight":
                prev = final[-1]
                prev.end_s = seg.end_s
                prev.length = prev.end_s - prev.start_s
                continue
        final.append(seg)

    # Third pass: merge consecutive same-type segments
    consolidated = [final[0]] if final else []
    for seg in final[1:]:
        prev = consolidated[-1]
        if seg.seg_type == prev.seg_type:
            prev.end_s = seg.end_s
            prev.length = prev.end_s - prev.start_s
            if seg.seg_type == "turn":
                # Recompute turn stats for merged range
                idx_start = np.searchsorted(s, prev.start_s)
                idx_end = np.searchsorted(s, prev.end_s)
                seg_kappa = kappa[idx_start:idx_end]
                abs_kappa = np.abs(seg_kappa)
                mean_k = np.mean(abs_kappa) if len(abs_kappa) > 0 else 1e-6
                max_k = np.max(abs_kappa) if len(abs_kappa) > 0 else 1e-6
                prev.mean_radius = 1.0 / mean_k if mean_k > 1e-6 else 9999.0
                prev.min_radius = 1.0 / max_k if max_k > 1e-6 else 9999.0
                prev.angle_change += seg.angle_change
        else:
            consolidated.append(seg)

    return consolidated


# ── Main processing ────────────────────────────────────

def process_track(track_name: str) -> TrackGeometry:
    """Full pipeline: load → spline → curvature → segment."""
    x, y = load_centerline(track_name)
    s = compute_arc_length(x, y)
    kappa, heading = compute_curvature(x, y, s)
    segments = segment_track(s, kappa, heading)

    return TrackGeometry(
        name=track_name,
        total_length=s[-1],
        segments=segments,
    )


def process_all_tracks() -> List[TrackGeometry]:
    """Process all tracks in the database."""
    tracks = []
    for csv_file in sorted(TRACKS_DIR.glob("*.csv")):
        name = csv_file.stem
        print(f"  Processing {name}...", end=" ", flush=True)
        try:
            geo = process_track(name)
            print(f"{geo.total_length:.0f}m, {geo.num_turns} turns, "
                  f"longest straight {geo.longest_straight:.0f}m")
            tracks.append(geo)
        except Exception as e:
            print(f"ERROR: {e}")
    return tracks


# ── Cross-reference with overtaking zones ──────────────

# Map from our data.py circuit names to TUMFTM track file names
CIRCUIT_MAP = {
    "Circuit Gilles Villeneuve": "Montreal",
    "Bahrain International Circuit": "Sakhir",
    "Shanghai International Circuit": "Shanghai",
    "Autodromo Nazionale Monza": "Monza",
    "Circuit de Spa-Francorchamps": "Spa",
    "Yas Marina Circuit": "YasMarina",
    "Circuit of the Americas": "Austin",
    "Autódromo Hermanos Rodríguez": "MexicoCity",
    "Hungaroring": "Budapest",
    "Circuit de Barcelona-Catalunya": "Catalunya",
    "Autódromo José Carlos Pace": "SaoPaulo",
    "Suzuka Circuit": "Suzuka",
    "Red Bull Ring": "Spielberg",
    "Albert Park Circuit": "Melbourne",
    # Not in TUMFTM: Baku, Jeddah
}

# Manual corner identification: (tumftm_name, corner_number) -> turn_index
# TUMFTM data starts at start/finish line and goes around the track.
# Turn index = which turn in sequence (0-indexed) in the segmented data.
# Identified by visual inspection of the segment reports.
CORNER_MAP = {
    # Montreal: T10 (L'Epingle hairpin) = turn index 5: 110m R=36m (min 23m) 183°
    # Preceded by 525m straight. (The 1020m straight is AFTER the hairpin.)
    ("Montreal", 10): 5,
    # Sakhir: T1 = first turn (after 690m pit straight)
    ("Sakhir", 1): 0,
    # Sakhir: T4 = tight hairpin, 5th turn (after 255m straight); min R=28m, 152°
    ("Sakhir", 4): 4,
    # Shanghai: T14 hairpin = after the 1185m back straight
    ("Shanghai", 14): "longest_straight",
    # Monza: T1 chicane = after the longest straight (1084m)
    ("Monza", 1): "longest_straight",
    # Spa: T5 Les Combes = after Kemmel straight (1070m, the longest)
    ("Spa", 5): "longest_straight",
    # Yas Marina: T6 = after the 1125m back straight (longest)
    ("YasMarina", 6): "longest_straight",
    # Austin: T1 = after the pit straight (longest, 1095m)
    ("Austin", 1): "longest_straight",
    # Mexico: T1 = after the pit straight (longest, 941m)
    ("MexicoCity", 1): "longest_straight",
    # Budapest: T1 = after the pit straight (longest, 580m)
    ("Budapest", 1): "longest_straight",
    # Catalunya: T1 = after the pit straight (longest, 785m)
    ("Catalunya", 1): "longest_straight",
    # SaoPaulo: T1 (Descida do Lago) = turn index 0: the S do Senna complex
    # after 280m main straight. Our 540m estimate likely includes some exit.
    ("SaoPaulo", 1): 0,
    # SaoPaulo: T4 (Descida do Sol) = turn index 1: after 620m Reta Oposta
    ("SaoPaulo", 4): 1,
    # Suzuka: T11 hairpin = turn index 9: ~177° left turn, min_radius 26m
    ("Suzuka", 11): 9,
    # Suzuka: T1 = turn index 0: after 650m pit straight
    ("Suzuka", 1): 0,
    # Spielberg: T1 = turn index 0: after 405m straight
    ("Spielberg", 1): 0,
    # Spielberg: T3 (Schlossgold) = turn index 1: after 854m straight, min R=31m
    ("Spielberg", 3): 1,
    # Melbourne: T1 = turn index 0: after 330m straight
    ("Melbourne", 1): 0,
}


def find_matching_segment(geo: TrackGeometry, target_corner: int,
                          tumftm_name: str) -> Optional[Tuple[Segment, Segment]]:
    """
    Find the straight→turn pair for a specific corner using CORNER_MAP
    or falling back to sequential corner numbering.
    Returns (preceding_straight, turn_segment) or None.
    """
    key = (tumftm_name, target_corner)
    turns = geo.turns

    if key in CORNER_MAP:
        hint = CORNER_MAP[key]
        if hint == "longest_straight":
            # Find the turn that follows the longest straight
            longest_s = None
            longest_len = 0
            for i, seg in enumerate(geo.segments):
                if seg.seg_type == "straight" and seg.length > longest_len:
                    longest_len = seg.length
                    longest_s = i
            if longest_s is not None:
                next_idx = (longest_s + 1) % len(geo.segments)
                if geo.segments[next_idx].seg_type == "turn":
                    return (geo.segments[longest_s], geo.segments[next_idx])
        elif isinstance(hint, int):
            # Direct turn index
            if hint < len(turns):
                turn = turns[hint]
                # Find the preceding straight
                turn_seg_idx = geo.segments.index(turn)
                prev_idx = (turn_seg_idx - 1) % len(geo.segments)
                prev_seg = geo.segments[prev_idx]
                if prev_seg.seg_type == "straight":
                    return (prev_seg, turn)
                else:
                    # No preceding straight; return a zero-length placeholder
                    dummy = Segment("straight", turn.start_s, turn.start_s, 0.0)
                    return (dummy, turn)

    # Fallback: use corner number as turn index (0-indexed)
    turn_idx = target_corner - 1
    if turn_idx < len(turns):
        turn = turns[turn_idx]
        turn_seg_idx = geo.segments.index(turn)
        prev_idx = (turn_seg_idx - 1) % len(geo.segments)
        prev_seg = geo.segments[prev_idx]
        if prev_seg.seg_type == "straight":
            return (prev_seg, turn)

    return None


def cross_reference():
    """Compare TUMFTM geometry with our overtaking zone estimates."""
    # Import our data
    sys.path.insert(0, str(OUTPUT_DIR))
    from data import OVERTAKING_ZONES

    print("\n" + "=" * 90)
    print("CROSS-REFERENCE: Our estimates vs. TUMFTM measured geometry")
    print("=" * 90)

    results = []

    for zone in OVERTAKING_ZONES:
        tumftm_name = CIRCUIT_MAP.get(zone.circuit)
        if not tumftm_name:
            print(f"\n  {zone.circuit} ({zone.corner_name}): No TUMFTM data available")
            results.append({
                "circuit": zone.circuit,
                "corner": zone.corner_name,
                "our_straight": zone.straight_length,
                "our_radius": zone.corner_radius,
                "our_angle": zone.corner_angle,
                "tumftm_straight": None,
                "tumftm_radius": None,
                "tumftm_angle": None,
                "status": "no_data",
            })
            continue

        geo = process_track(tumftm_name)
        match = find_matching_segment(geo, zone.corner_number, tumftm_name)

        if match:
            straight, turn = match
            straight_diff = straight.length - zone.straight_length
            # Compare our apex radius against TUMFTM min_radius (tightest point)
            radius_diff = turn.min_radius - zone.corner_radius
            angle_diff = turn.angle_change - zone.corner_angle

            print(f"\n  {zone.circuit} — {zone.corner_name}")
            print(f"    Straight:     ours={zone.straight_length:6.0f}m  TUMFTM={straight.length:6.0f}m  "
                  f"(Δ={straight_diff:+.0f}m, {straight_diff/zone.straight_length*100:+.1f}%)")
            print(f"    Apex radius:  ours={zone.corner_radius:6.0f}m  TUMFTM={turn.min_radius:6.0f}m  "
                  f"(Δ={radius_diff:+.0f}m, {radius_diff/zone.corner_radius*100:+.1f}%)  "
                  f"[mean R={turn.mean_radius:.0f}m]")
            print(f"    Angle:        ours={zone.corner_angle:6.0f}°   TUMFTM={turn.angle_change:6.0f}°  "
                  f"(Δ={angle_diff:+.0f}°)  direction: {turn.direction}")

            results.append({
                "circuit": zone.circuit,
                "corner": zone.corner_name,
                "our_straight": zone.straight_length,
                "our_radius": zone.corner_radius,
                "our_angle": zone.corner_angle,
                "tumftm_straight": round(straight.length, 1),
                "tumftm_mean_radius": round(turn.mean_radius, 1),
                "tumftm_min_radius": round(turn.min_radius, 1),
                "tumftm_angle": round(turn.angle_change, 1),
                "tumftm_direction": turn.direction,
                "status": "matched",
            })
        else:
            print(f"\n  {zone.circuit} ({zone.corner_name}): No good match found")
            results.append({
                "circuit": zone.circuit,
                "corner": zone.corner_name,
                "status": "no_match",
            })

    return results


# ── Output ─────────────────────────────────────────────

def print_full_report(tracks: List[TrackGeometry]):
    """Print complete geometry for all tracks."""
    print("\n" + "=" * 90)
    print("FULL CIRCUIT GEOMETRY REPORT")
    print("=" * 90)

    for geo in tracks:
        print(f"\n{'─' * 70}")
        print(f"  {geo.name}  ({geo.total_length:.0f}m total)")
        print(f"  {geo.num_turns} turns, {len(geo.straights)} straights")
        print(f"  Longest straight: {geo.longest_straight:.0f}m")
        print(f"  Tightest turn: {geo.tightest_turn:.0f}m radius")
        print(f"{'─' * 70}")

        for i, seg in enumerate(geo.segments, 1):
            if seg.seg_type == "straight":
                print(f"    {i:2d}. STRAIGHT  {seg.length:6.0f}m")
            else:
                print(f"    {i:2d}. TURN      {seg.length:6.0f}m  "
                      f"R={seg.mean_radius:5.0f}m (min {seg.min_radius:4.0f}m)  "
                      f"{seg.direction:5s}  {seg.angle_change:5.1f}°")


def save_geometry_json(tracks: List[TrackGeometry]):
    """Save extracted geometry as JSON for downstream use."""
    output = {}
    for geo in tracks:
        output[geo.name] = {
            "total_length_m": round(geo.total_length, 1),
            "num_turns": geo.num_turns,
            "longest_straight_m": round(geo.longest_straight, 1),
            "tightest_turn_radius_m": round(geo.tightest_turn, 1),
            "segments": [
                {
                    "type": s.seg_type,
                    "length_m": round(s.length, 1),
                    "start_m": round(s.start_s, 1),
                    "end_m": round(s.end_s, 1),
                    **({"mean_radius_m": round(s.mean_radius, 1),
                        "min_radius_m": round(s.min_radius, 1),
                        "direction": s.direction,
                        "angle_deg": round(s.angle_change, 1)}
                       if s.seg_type == "turn" else {})
                }
                for s in geo.segments
            ],
        }

    out_path = OUTPUT_DIR / "circuit_geometry.json"
    with open(out_path, 'w') as f:
        json.dump(output, f, indent=2)
    print(f"\nSaved geometry to {out_path}")
    return out_path


# ── Main ───────────────────────────────────────────────

if __name__ == "__main__":
    print("Extracting circuit geometry from TUMFTM racetrack-database")
    print(f"Tracks directory: {TRACKS_DIR}")
    print()

    # Process all tracks
    print("Processing all tracks:")
    tracks = process_all_tracks()

    # Full report
    print_full_report(tracks)

    # Save JSON
    save_geometry_json(tracks)

    # Cross-reference with our overtaking zones
    xref = cross_reference()

    # Summary statistics
    matched = [r for r in xref if r["status"] == "matched"]
    if matched:
        print(f"\n{'=' * 90}")
        print(f"SUMMARY: {len(matched)} zones matched out of {len(xref)}")
        straight_diffs = [abs(r["tumftm_straight"] - r["our_straight"]) / r["our_straight"]
                          for r in matched]
        radius_diffs_min = [abs(r["tumftm_min_radius"] - r["our_radius"]) / r["our_radius"]
                            for r in matched]
        radius_diffs_mean = [abs(r["tumftm_mean_radius"] - r["our_radius"]) / r["our_radius"]
                             for r in matched]
        print(f"  Straight length error:      mean {np.mean(straight_diffs)*100:.1f}%, "
              f"median {np.median(straight_diffs)*100:.1f}%")
        print(f"  Apex radius error (min R):  mean {np.mean(radius_diffs_min)*100:.1f}%, "
              f"median {np.median(radius_diffs_min)*100:.1f}%")
        print(f"  Mean radius error:          mean {np.mean(radius_diffs_mean)*100:.1f}%, "
              f"median {np.median(radius_diffs_mean)*100:.1f}%")
