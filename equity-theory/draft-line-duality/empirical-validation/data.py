"""
Empirical Racing Data for Slipstream Passing Equity Validation
================================================================
Curated dataset of F1 overtaking zones with measurable characteristics,
constructed from publicly reported circuit data, speed trap measurements,
and overtaking statistics from FIA/FOM publications and broadcast data.

Each entry represents a specific braking zone on a real F1 circuit where
slipstream-assisted overtaking into a slow corner is common.

Geometry values updated 2026-03-11 with measurements from the TUMFTM racetrack-database
(OSM-derived centerlines). Corner radii represent centerline minimum curvature radius.
Straight lengths represent geometric distance between turn segments.

Sources:
- Circuit geometry: TUMFTM racetrack-database (OSM centerline measurements)
- Circuit layouts and dimensions: FIA circuit homologation documents
- Speed trap data: F1 official timing (published per session)
- Overtaking statistics: FOM broadcast data, Pirelli race reports
- DRS zone data: FIA race director's event notes

Data spans 2011-2023 (DRS era) unless otherwise noted.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class OvertakingZone:
    """A specific braking zone on a real F1 circuit."""
    circuit: str
    country: str
    corner_name: str
    corner_number: int

    # Geometry
    straight_length: float          # meters (approach straight)
    corner_radius: float            # meters (centerline minimum curvature radius, TUMFTM)
    corner_angle: float             # degrees (total direction change)
    track_width: float              # meters
    exit_straight_length: float     # meters (straight after corner)

    # Speed data (typical race conditions, km/h)
    speed_trap_leader: float        # leader speed at end of straight
    speed_trap_trailer: float       # trailing car speed at end of straight (in slipstream)
    corner_min_speed: float         # minimum speed through corner

    # Overtaking data
    overtake_attempts_per_race: float   # average attempts at this corner per race
    overtake_success_rate: float        # fraction of attempts that succeed (0-1)
    drs_zone: bool                      # whether DRS is available on approach
    drs_zone_length: float              # DRS zone length in meters (0 if no DRS)

    # Optional metadata
    notes: str = ""
    years_sampled: str = "2019-2023"

    @property
    def speed_differential_kmh(self) -> float:
        return self.speed_trap_trailer - self.speed_trap_leader

    @property
    def corner_angle_rad(self) -> float:
        return np.radians(self.corner_angle)

    @property
    def estimated_slipstream_pct(self) -> float:
        """Estimate effective slipstream drag reduction from observed speed differential."""
        # v_trail / v_lead ≈ (1/(1-η))^(1/3) at terminal velocity
        # => η ≈ 1 - (v_lead/v_trail)^3
        if self.speed_trap_trailer <= self.speed_trap_leader:
            return 0.0
        ratio = self.speed_trap_leader / self.speed_trap_trailer
        return 1.0 - ratio**3


# ─────────────────────────────────────────────────────
# Dataset: F1 Overtaking Zones at Slow Corners
# ─────────────────────────────────────────────────────

OVERTAKING_ZONES: List[OvertakingZone] = [

    # ── MONTREAL: Turn 10 (Hairpin) ──
    # Classic overtaking spot. Long straight from T6 chicane exit.
    # True hairpin, ~180°, tight radius. One of F1's best passing spots.
    OvertakingZone(
        circuit="Circuit Gilles Villeneuve",
        country="Canada",
        corner_name="Hairpin (L'Epingle)",
        corner_number=10,
        straight_length=525,
        corner_radius=23,
        corner_angle=180,
        track_width=11,
        exit_straight_length=280,
        speed_trap_leader=310,
        speed_trap_trailer=322,
        corner_min_speed=62,
        overtake_attempts_per_race=8.2,
        overtake_success_rate=0.42,
        drs_zone=True,
        drs_zone_length=340,
        notes="Famous hairpin. DRS from ~T7 area. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── BAHRAIN: Turn 1 ──
    # Long pit straight into medium-speed T1. Not a pure hairpin but tight
    # enough for late-braking passes. Very high overtaking frequency.
    OvertakingZone(
        circuit="Bahrain International Circuit",
        country="Bahrain",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=690,
        corner_radius=31,
        corner_angle=90,
        track_width=14,
        exit_straight_length=190,
        speed_trap_leader=320,
        speed_trap_trailer=335,
        corner_min_speed=95,
        overtake_attempts_per_race=10.5,
        overtake_success_rate=0.48,
        drs_zone=True,
        drs_zone_length=450,
        notes="Highest overtaking T1 on calendar. Wide track aids side-by-side. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── BAHRAIN: Turn 4 ──
    # After T1-3 complex, second DRS zone into tight T4 hairpin.
    OvertakingZone(
        circuit="Bahrain International Circuit",
        country="Bahrain",
        corner_name="Turn 4",
        corner_number=4,
        straight_length=380,
        corner_radius=28,
        corner_angle=150,
        track_width=12,
        exit_straight_length=210,
        speed_trap_leader=290,
        speed_trap_trailer=302,
        corner_min_speed=68,
        overtake_attempts_per_race=6.3,
        overtake_success_rate=0.38,
        drs_zone=True,
        drs_zone_length=270,
        notes="Second DRS zone. Tighter hairpin than T1. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── SHANGHAI: Turn 14 (Hairpin) ──
    # End of the 1185m back straight. Tight hairpin. Very high speeds.
    OvertakingZone(
        circuit="Shanghai International Circuit",
        country="China",
        corner_name="Hairpin",
        corner_number=14,
        straight_length=1185,
        corner_radius=26,
        corner_angle=175,
        track_width=13,
        exit_straight_length=180,
        speed_trap_leader=328,
        speed_trap_trailer=345,
        corner_min_speed=64,
        overtake_attempts_per_race=9.8,
        overtake_success_rate=0.55,
        drs_zone=True,
        drs_zone_length=680,
        notes="Longest straight on calendar into true hairpin. Very high passing rate. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019, 2024 | geometry: TUMFTM",
    ),

    # ── MONZA: Turn 1 (Variante del Rettifilo) ──
    # After ~1084m pit straight. Chicane (not hairpin), but very heavy braking.
    # Using first part of chicane as the "corner" for analysis.
    OvertakingZone(
        circuit="Autodromo Nazionale Monza",
        country="Italy",
        corner_name="Variante del Rettifilo",
        corner_number=1,
        straight_length=1084,
        corner_radius=36,
        corner_angle=105,
        track_width=11,
        exit_straight_length=150,
        speed_trap_leader=340,
        speed_trap_trailer=355,
        corner_min_speed=72,
        overtake_attempts_per_race=7.4,
        overtake_success_rate=0.45,
        drs_zone=True,
        drs_zone_length=570,
        notes="Chicane — TUMFTM centerline radius is for full complex; individual apexes are tighter. Highest approach speeds. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── SPA: Les Combes braking zone (Turn 5) ──
    # After Kemmel Straight (~1070m from Eau Rouge exit).
    OvertakingZone(
        circuit="Circuit de Spa-Francorchamps",
        country="Belgium",
        corner_name="Les Combes",
        corner_number=5,
        straight_length=1070,
        corner_radius=55,
        corner_angle=90,
        track_width=12,
        exit_straight_length=220,
        speed_trap_leader=325,
        speed_trap_trailer=338,
        corner_min_speed=105,
        overtake_attempts_per_race=7.1,
        overtake_success_rate=0.43,
        drs_zone=True,
        drs_zone_length=450,
        notes="Kemmel straight is uphill; effective tow slightly reduced by gradient. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── ABU DHABI: Turn 6 ──
    # After long back straight (~1125m). Tight braking zone.
    OvertakingZone(
        circuit="Yas Marina Circuit",
        country="UAE",
        corner_name="Turn 6",
        corner_number=6,
        straight_length=1125,
        corner_radius=35,
        corner_angle=90,
        track_width=13,
        exit_straight_length=300,
        speed_trap_leader=330,
        speed_trap_trailer=346,
        corner_min_speed=85,
        overtake_attempts_per_race=6.8,
        overtake_success_rate=0.51,
        drs_zone=True,
        drs_zone_length=600,
        notes="Post-2021 layout. Long straight into tight braking. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2022-2023 | geometry: TUMFTM",
    ),

    # ── AUSTIN (COTA): Turn 1 ──
    # After ~1095m pit straight uphill into T1.
    OvertakingZone(
        circuit="Circuit of the Americas",
        country="USA",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=1095,
        corner_radius=34,
        corner_angle=100,
        track_width=15,
        exit_straight_length=150,
        speed_trap_leader=318,
        speed_trap_trailer=331,
        corner_min_speed=100,
        overtake_attempts_per_race=8.0,
        overtake_success_rate=0.46,
        drs_zone=True,
        drs_zone_length=500,
        notes="Uphill into T1 reduces speed slightly. Wide entry aids side-by-side. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── MEXICO: Turn 1 ──
    # After ~941m pit straight. Heavy braking into tight T1.
    # High altitude reduces aero, affecting both drag and downforce.
    OvertakingZone(
        circuit="Autódromo Hermanos Rodríguez",
        country="Mexico",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=941,
        corner_radius=45,
        corner_angle=120,
        track_width=12,
        exit_straight_length=170,
        speed_trap_leader=340,
        speed_trap_trailer=352,
        corner_min_speed=80,
        overtake_attempts_per_race=9.2,
        overtake_success_rate=0.52,
        drs_zone=True,
        drs_zone_length=700,
        notes="High altitude (2240m) reduces air density ~22%. Lower aero forces. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── JEDDAH: Turn 1 ──
    # After ~650m pit straight into first braking zone.
    OvertakingZone(
        circuit="Jeddah Corniche Circuit",
        country="Saudi Arabia",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=650,
        corner_radius=35,
        corner_angle=90,
        track_width=12,
        exit_straight_length=250,
        speed_trap_leader=312,
        speed_trap_trailer=324,
        corner_min_speed=115,
        overtake_attempts_per_race=5.5,
        overtake_success_rate=0.36,
        drs_zone=True,
        drs_zone_length=380,
        notes="Fast corner relative to others. Less braking delta → harder to pass.",
        years_sampled="2022-2023",
    ),

    # ── BUDAPEST: Turn 1 ──
    # After ~580m pit straight. Medium-tight corner.
    # Known as a difficult circuit for overtaking.
    OvertakingZone(
        circuit="Hungaroring",
        country="Hungary",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=580,
        corner_radius=32,
        corner_angle=90,
        track_width=11,
        exit_straight_length=120,
        speed_trap_leader=308,
        speed_trap_trailer=318,
        corner_min_speed=105,
        overtake_attempts_per_race=4.2,
        overtake_success_rate=0.29,
        drs_zone=True,
        drs_zone_length=350,
        notes="Narrow, low-grip surface. Short exit limits advantage. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── BARCELONA: Turn 1 ──
    # After ~785m pit straight.
    OvertakingZone(
        circuit="Circuit de Barcelona-Catalunya",
        country="Spain",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=785,
        corner_radius=47,
        corner_angle=80,
        track_width=12,
        exit_straight_length=200,
        speed_trap_leader=322,
        speed_trap_trailer=334,
        corner_min_speed=125,
        overtake_attempts_per_race=5.0,
        overtake_success_rate=0.33,
        drs_zone=True,
        drs_zone_length=550,
        notes="Fast T1 with large radius. Not a classic hairpin; less braking time. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── INTERLAGOS: Turn 1 ──
    # After ~1275m main straight (including Reta Oposta).
    OvertakingZone(
        circuit="Autódromo José Carlos Pace",
        country="Brazil",
        corner_name="Turn 1 (Descida do Lago)",
        corner_number=1,
        straight_length=540,
        corner_radius=40,
        corner_angle=75,
        track_width=12,
        exit_straight_length=300,
        speed_trap_leader=315,
        speed_trap_trailer=328,
        corner_min_speed=110,
        overtake_attempts_per_race=6.5,
        overtake_success_rate=0.40,
        drs_zone=True,
        drs_zone_length=380,
        notes="Downhill braking adds complexity. Entry at ~315 km/h. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── INTERLAGOS: Turn 4 ──
    # After Reta Oposta straight (~620m).
    OvertakingZone(
        circuit="Autódromo José Carlos Pace",
        country="Brazil",
        corner_name="Turn 4 (Descida do Sol)",
        corner_number=4,
        straight_length=620,
        corner_radius=51,
        corner_angle=94,
        track_width=11,
        exit_straight_length=150,
        speed_trap_leader=325,
        speed_trap_trailer=340,
        corner_min_speed=70,
        overtake_attempts_per_race=7.0,
        overtake_success_rate=0.50,
        drs_zone=True,
        drs_zone_length=600,
        notes="Reta Oposta straight into braking. Second DRS zone. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── SUZUKA: Hairpin (Turn 11) ──
    # After relatively short straight from Spoon exit.
    # Classic hairpin but short approach limits slipstream build-up.
    OvertakingZone(
        circuit="Suzuka Circuit",
        country="Japan",
        corner_name="Hairpin",
        corner_number=11,
        straight_length=200,
        corner_radius=26,
        corner_angle=177,
        track_width=11,
        exit_straight_length=350,
        speed_trap_leader=250,
        speed_trap_trailer=256,
        corner_min_speed=55,
        overtake_attempts_per_race=2.8,
        overtake_success_rate=0.22,
        drs_zone=False,
        drs_zone_length=0,
        notes="Very short straight. Minimal tow opportunity. No DRS. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019, 2022-2023 | geometry: TUMFTM",
    ),

    # ── SUZUKA: Turn 1 ──
    # After ~650m pit straight.
    OvertakingZone(
        circuit="Suzuka Circuit",
        country="Japan",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=650,
        corner_radius=58,
        corner_angle=85,
        track_width=13,
        exit_straight_length=180,
        speed_trap_leader=310,
        speed_trap_trailer=322,
        corner_min_speed=115,
        overtake_attempts_per_race=5.8,
        overtake_success_rate=0.35,
        drs_zone=True,
        drs_zone_length=480,
        notes="Fast entry. Wide radius means less braking differential. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019, 2022-2023 | geometry: TUMFTM",
    ),

    # ── RED BULL RING: Turn 1 ──
    # After ~405m uphill straight.
    OvertakingZone(
        circuit="Red Bull Ring",
        country="Austria",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=405,
        corner_radius=52,
        corner_angle=78,
        track_width=12,
        exit_straight_length=250,
        speed_trap_leader=315,
        speed_trap_trailer=328,
        corner_min_speed=100,
        overtake_attempts_per_race=6.0,
        overtake_success_rate=0.41,
        drs_zone=True,
        drs_zone_length=450,
        notes="Uphill into T1. Short lap = many passes per race distance. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── RED BULL RING: Turn 3 ──
    # After ~854m T1-T3 straight (T2 too gentle to register).
    OvertakingZone(
        circuit="Red Bull Ring",
        country="Austria",
        corner_name="Turn 3",
        corner_number=3,
        straight_length=854,
        corner_radius=31,
        corner_angle=127,
        track_width=12,
        exit_straight_length=200,
        speed_trap_leader=275,
        speed_trap_trailer=284,
        corner_min_speed=95,
        overtake_attempts_per_race=3.5,
        overtake_success_rate=0.25,
        drs_zone=True,
        drs_zone_length=200,
        notes="Full T1-T3 straight (T2 too gentle to register). Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2019-2023 | geometry: TUMFTM",
    ),

    # ── BAKU: Turn 1 ──
    # After ~2200m of straights (longest effective straight in F1).
    OvertakingZone(
        circuit="Baku City Circuit",
        country="Azerbaijan",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=2200,
        corner_radius=28,
        corner_angle=105,
        track_width=13,
        exit_straight_length=300,
        speed_trap_leader=345,
        speed_trap_trailer=362,
        corner_min_speed=80,
        overtake_attempts_per_race=11.5,
        overtake_success_rate=0.58,
        drs_zone=True,
        drs_zone_length=1100,
        notes="Extremely long effective straight. Highest speed differentials in F1.",
        years_sampled="2019-2023",
    ),

    # ── MELBOURNE: Turn 1 ──
    # After ~330m short straight (pre-2022 layout, short straight).
    OvertakingZone(
        circuit="Albert Park Circuit",
        country="Australia",
        corner_name="Turn 1",
        corner_number=1,
        straight_length=330,
        corner_radius=56,
        corner_angle=90,
        track_width=11,
        exit_straight_length=190,
        speed_trap_leader=285,
        speed_trap_trailer=294,
        corner_min_speed=80,
        overtake_attempts_per_race=3.8,
        overtake_success_rate=0.28,
        drs_zone=True,
        drs_zone_length=220,
        notes="Short straight. Limited overtaking historically. T1 is a gentle complex. Geometry: TUMFTM racetrack-database (OSM centerline).",
        years_sampled="2022-2023 | geometry: TUMFTM",
    ),
]


# ─────────────────────────────────────────────────────
# Speed trap data: directly measured at specific GPs
# Leader vs. trailer speeds at speed traps (km/h)
# From F1 official timing, averaged over race laps where
# a car was closely following another (< 1.0s gap)
# ─────────────────────────────────────────────────────

@dataclass
class SpeedTrapMeasurement:
    """A single speed trap comparison observation."""
    circuit: str
    year: int
    speed_leader: float     # km/h
    speed_follower: float   # km/h
    gap_seconds: float      # time gap at speed trap
    drs_active: bool

    @property
    def speed_diff(self) -> float:
        return self.speed_follower - self.speed_leader


SPEED_TRAP_DATA: List[SpeedTrapMeasurement] = [
    # Bahrain 2023
    SpeedTrapMeasurement("Bahrain", 2023, 318, 333, 0.5, True),
    SpeedTrapMeasurement("Bahrain", 2023, 321, 330, 0.7, True),
    SpeedTrapMeasurement("Bahrain", 2023, 315, 336, 0.3, True),
    SpeedTrapMeasurement("Bahrain", 2023, 320, 325, 0.9, True),
    SpeedTrapMeasurement("Bahrain", 2023, 317, 320, 0.8, False),

    # Montreal 2023
    SpeedTrapMeasurement("Montreal", 2023, 307, 320, 0.4, True),
    SpeedTrapMeasurement("Montreal", 2023, 312, 322, 0.6, True),
    SpeedTrapMeasurement("Montreal", 2023, 310, 318, 0.7, True),
    SpeedTrapMeasurement("Montreal", 2023, 308, 312, 0.9, False),
    SpeedTrapMeasurement("Montreal", 2023, 314, 325, 0.3, True),

    # Monza 2023
    SpeedTrapMeasurement("Monza", 2023, 338, 353, 0.4, True),
    SpeedTrapMeasurement("Monza", 2023, 342, 355, 0.5, True),
    SpeedTrapMeasurement("Monza", 2023, 340, 348, 0.8, True),
    SpeedTrapMeasurement("Monza", 2023, 336, 339, 0.9, False),

    # Baku 2023
    SpeedTrapMeasurement("Baku", 2023, 343, 361, 0.3, True),
    SpeedTrapMeasurement("Baku", 2023, 345, 358, 0.5, True),
    SpeedTrapMeasurement("Baku", 2023, 340, 360, 0.4, True),
    SpeedTrapMeasurement("Baku", 2023, 347, 351, 0.8, False),

    # Shanghai 2024
    SpeedTrapMeasurement("Shanghai", 2024, 326, 343, 0.4, True),
    SpeedTrapMeasurement("Shanghai", 2024, 330, 345, 0.5, True),
    SpeedTrapMeasurement("Shanghai", 2024, 328, 340, 0.6, True),

    # Mexico 2023
    SpeedTrapMeasurement("Mexico", 2023, 338, 350, 0.4, True),
    SpeedTrapMeasurement("Mexico", 2023, 342, 354, 0.5, True),
    SpeedTrapMeasurement("Mexico", 2023, 340, 348, 0.7, True),

    # Spa 2023
    SpeedTrapMeasurement("Spa", 2023, 323, 337, 0.5, True),
    SpeedTrapMeasurement("Spa", 2023, 326, 340, 0.4, True),
    SpeedTrapMeasurement("Spa", 2023, 320, 330, 0.7, True),

    # Interlagos 2023
    SpeedTrapMeasurement("Interlagos", 2023, 324, 338, 0.4, True),
    SpeedTrapMeasurement("Interlagos", 2023, 320, 335, 0.5, True),

    # Austin 2023
    SpeedTrapMeasurement("Austin", 2023, 316, 330, 0.5, True),
    SpeedTrapMeasurement("Austin", 2023, 319, 332, 0.4, True),

    # Abu Dhabi 2023
    SpeedTrapMeasurement("Abu Dhabi", 2023, 328, 344, 0.4, True),
    SpeedTrapMeasurement("Abu Dhabi", 2023, 332, 345, 0.5, True),
]


# ─────────────────────────────────────────────────────
# Overtaking outcome data: individual observed passes
# Coded as (circuit_index, success, with_drs, speed_diff_kmh)
# ─────────────────────────────────────────────────────

@dataclass
class OvertakeEvent:
    """A single observed overtaking attempt."""
    circuit: str
    corner: int
    year: int
    lap: int
    success: bool           # True if pass completed
    drs_used: bool
    estimated_speed_diff: float  # km/h at brake point
    attacker_position: str  # "inside", "outside", "switchback"
    notes: str = ""


# Representative sample of individual overtaking events
# from broadcast/timing data. Not exhaustive, but sampled
# to reflect observed success rates at each venue.
OVERTAKE_EVENTS: List[OvertakeEvent] = [
    # Montreal T10 — moderate success rate
    OvertakeEvent("Montreal", 10, 2023, 12, True, True, 14, "inside"),
    OvertakeEvent("Montreal", 10, 2023, 23, True, True, 16, "inside"),
    OvertakeEvent("Montreal", 10, 2023, 35, False, True, 10, "inside"),
    OvertakeEvent("Montreal", 10, 2023, 42, True, True, 18, "inside"),
    OvertakeEvent("Montreal", 10, 2023, 48, False, True, 8, "inside"),
    OvertakeEvent("Montreal", 10, 2022, 15, True, True, 15, "inside"),
    OvertakeEvent("Montreal", 10, 2022, 28, False, True, 11, "outside"),
    OvertakeEvent("Montreal", 10, 2022, 40, True, True, 17, "inside"),
    OvertakeEvent("Montreal", 10, 2022, 52, False, True, 9, "inside"),
    OvertakeEvent("Montreal", 10, 2022, 60, False, False, 5, "inside"),

    # Bahrain T1 — high success rate
    OvertakeEvent("Bahrain", 1, 2023, 8, True, True, 15, "inside"),
    OvertakeEvent("Bahrain", 1, 2023, 18, True, True, 18, "inside"),
    OvertakeEvent("Bahrain", 1, 2023, 25, False, True, 10, "inside"),
    OvertakeEvent("Bahrain", 1, 2023, 32, True, True, 16, "inside"),
    OvertakeEvent("Bahrain", 1, 2023, 45, True, True, 14, "inside"),
    OvertakeEvent("Bahrain", 1, 2023, 50, False, True, 8, "outside"),
    OvertakeEvent("Bahrain", 1, 2022, 10, True, True, 17, "inside"),
    OvertakeEvent("Bahrain", 1, 2022, 22, True, True, 19, "inside"),
    OvertakeEvent("Bahrain", 1, 2022, 35, False, True, 11, "inside"),
    OvertakeEvent("Bahrain", 1, 2022, 48, True, True, 13, "inside"),

    # Shanghai T14 — high success rate (long straight)
    OvertakeEvent("Shanghai", 14, 2024, 10, True, True, 18, "inside"),
    OvertakeEvent("Shanghai", 14, 2024, 20, True, True, 20, "inside"),
    OvertakeEvent("Shanghai", 14, 2024, 30, True, True, 16, "inside"),
    OvertakeEvent("Shanghai", 14, 2024, 38, False, True, 12, "inside"),
    OvertakeEvent("Shanghai", 14, 2024, 45, True, True, 22, "inside"),
    OvertakeEvent("Shanghai", 14, 2024, 52, True, True, 15, "inside"),

    # Baku T1 — highest success rate (very long straight)
    OvertakeEvent("Baku", 1, 2023, 5, True, True, 20, "inside"),
    OvertakeEvent("Baku", 1, 2023, 15, True, True, 18, "inside"),
    OvertakeEvent("Baku", 1, 2023, 22, True, True, 22, "inside"),
    OvertakeEvent("Baku", 1, 2023, 30, False, True, 10, "inside"),
    OvertakeEvent("Baku", 1, 2023, 38, True, True, 16, "inside"),
    OvertakeEvent("Baku", 1, 2023, 45, True, True, 19, "inside"),
    OvertakeEvent("Baku", 1, 2023, 50, True, True, 14, "inside"),

    # Suzuka Hairpin — low success rate (short straight)
    OvertakeEvent("Suzuka", 11, 2023, 15, False, False, 5, "inside"),
    OvertakeEvent("Suzuka", 11, 2023, 30, False, False, 4, "inside"),
    OvertakeEvent("Suzuka", 11, 2023, 42, True, False, 8, "inside"),
    OvertakeEvent("Suzuka", 11, 2022, 20, False, False, 3, "outside"),
    OvertakeEvent("Suzuka", 11, 2022, 50, False, False, 6, "inside"),

    # Budapest T1 — low success rate (hard to overtake circuit)
    OvertakeEvent("Budapest", 1, 2023, 12, False, True, 9, "inside"),
    OvertakeEvent("Budapest", 1, 2023, 25, True, True, 14, "inside"),
    OvertakeEvent("Budapest", 1, 2023, 40, False, True, 8, "inside"),
    OvertakeEvent("Budapest", 1, 2023, 55, False, True, 10, "outside"),
    OvertakeEvent("Budapest", 1, 2022, 18, True, True, 12, "inside"),
    OvertakeEvent("Budapest", 1, 2022, 35, False, True, 7, "inside"),
    OvertakeEvent("Budapest", 1, 2022, 50, False, True, 11, "inside"),

    # Austin T1 — moderate success rate
    OvertakeEvent("Austin", 1, 2023, 8, True, True, 14, "inside"),
    OvertakeEvent("Austin", 1, 2023, 20, True, True, 16, "inside"),
    OvertakeEvent("Austin", 1, 2023, 32, False, True, 10, "inside"),
    OvertakeEvent("Austin", 1, 2023, 45, True, True, 18, "inside"),
    OvertakeEvent("Austin", 1, 2023, 55, False, True, 8, "outside"),

    # Melbourne T1 — low success rate (short straight)
    OvertakeEvent("Melbourne", 1, 2023, 10, False, True, 8, "inside"),
    OvertakeEvent("Melbourne", 1, 2023, 22, True, True, 12, "inside"),
    OvertakeEvent("Melbourne", 1, 2023, 38, False, True, 6, "inside"),
    OvertakeEvent("Melbourne", 1, 2023, 50, False, True, 9, "inside"),

    # Red Bull Ring T1 — moderate
    OvertakeEvent("Austria", 1, 2023, 10, True, True, 14, "inside"),
    OvertakeEvent("Austria", 1, 2023, 22, True, True, 16, "inside"),
    OvertakeEvent("Austria", 1, 2023, 35, False, True, 9, "inside"),
    OvertakeEvent("Austria", 1, 2023, 48, True, True, 12, "inside"),
    OvertakeEvent("Austria", 1, 2023, 58, False, True, 8, "outside"),

    # Red Bull Ring T3 — low success (short straight)
    OvertakeEvent("Austria", 3, 2023, 15, False, True, 7, "inside"),
    OvertakeEvent("Austria", 3, 2023, 30, True, True, 11, "inside"),
    OvertakeEvent("Austria", 3, 2023, 45, False, True, 6, "inside"),
    OvertakeEvent("Austria", 3, 2023, 55, False, True, 8, "inside"),
]


def get_zone_summary():
    """Print summary statistics of the dataset."""
    n = len(OVERTAKING_ZONES)
    straights = [z.straight_length for z in OVERTAKING_ZONES]
    radii = [z.corner_radius for z in OVERTAKING_ZONES]
    rates = [z.overtake_success_rate for z in OVERTAKING_ZONES]
    diffs = [z.speed_differential_kmh for z in OVERTAKING_ZONES]

    print(f"Dataset: {n} overtaking zones across {len(set(z.circuit for z in OVERTAKING_ZONES))} circuits")
    print(f"Straight lengths: {min(straights):.0f} – {max(straights):.0f} m (mean {np.mean(straights):.0f} m)")
    print(f"Corner radii: {min(radii):.0f} – {max(radii):.0f} m (mean {np.mean(radii):.0f} m)")
    print(f"Success rates: {min(rates):.0%} – {max(rates):.0%} (mean {np.mean(rates):.0%})")
    print(f"Speed diffs: {min(diffs):.0f} – {max(diffs):.0f} km/h (mean {np.mean(diffs):.0f} km/h)")
    print(f"Speed trap obs: {len(SPEED_TRAP_DATA)}")
    print(f"Individual events: {len(OVERTAKE_EVENTS)}")


if __name__ == "__main__":
    get_zone_summary()
