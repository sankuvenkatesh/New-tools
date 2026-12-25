bl_info = {
    "name": "Slot Symbol Animation Generator",
    "author": "Venkatesh Sanku",
    "version": (11, 8, 0),
    "blender": (5, 2, 0),
    "location": "View3D > Sidebar > Slot Symbol",
    "description": "50 slot-symbol styles as separate Idle and Win Actions on selected Objects or Pose Bones: "
                   "adjustable clip lengths, Preview / Apply / Restore, cascade or sync timing",
    "category": "Animation",
}

import json
import math
import traceback
import uuid
from types import SimpleNamespace

import bpy
from bpy.app.handlers import persistent
from bpy_extras import anim_utils
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty, PointerProperty, StringProperty
from bpy.types import Operator, Panel, PropertyGroup
from mathutils import Euler, Matrix, Quaternion, Vector

ADDON_VERSION = "v%d.%d.%d" % bl_info["version"]

# ---------------------------------------------------------------------------
# Production Frame Architecture
# ---------------------------------------------------------------------------
FPS = 30
# The motion is authored on one 151-frame timeline (idle cycle 1..51, win 51..151). Each clip is
# that section, re-timed to the number of frames chosen in the panel.
IDLE_PERIOD = 50                                   # authored idle cycle
WIN_DURATION = 100                                 # authored win
TOTAL_FRAMES = IDLE_PERIOD + WIN_DURATION + 1      # 151
WIN_START = IDLE_PERIOD + 1                        # 51
_CLIPS = ("IDLE", "WIN")
MIN_IDLE_FRAMES, MIN_WIN_FRAMES = 12, 24           # keeps every rotation step well under 180 degrees

# Win timeline (fractions of WIN_DURATION). 100 frames -> 1 unit = 1 frame * 0.01
WIN_IMPACT_T = 0.14   # pop reaches the camera (Win_Impact marker)
WIN_RETURN_T = 0.85   # return travel begins (Win_Return marker)


IDLE_STYLES = (
    "FloatingSpin", "HoverDance", "JumpingIdle", "Lean",
    "Orbit", "PulsingIdle", "Rocking", "Shake",
    "SideHop", "SpinningIdle", "SpringBounce", "SquashStretchIdle",
    "TiltingIdle", "Tumble", "Twist", "WobbleIdle",
    "Cartwheel", "ClickWheel", "DepthLunge", "FigureEightDepth",
    "GyroPrecess", "Heartbeat", "HeavyStomp", "JelloWave",
    "Pendulum", "ShiverBurst", "SnapLook", "SwaggerStrut",
    "VictoryNod", "ZeroGDrift",
    # v10: Slot Specials
    "CoinFlip", "ReelRoll", "BellRing", "ElasticPop", "TadaFlourish",
    "ChargeRelease", "RubberBand", "GlintTilt", "StampPunch", "ReelLand",
    # v11.4: New Moves (appended, so saved files keep their selected style)
    "WaddleWalk", "DominoTip", "PancakeFlip", "CoinSettle", "BalloonPuff",
    "GlitchStutter", "DashSkid", "PopcornHops", "VortexSwirl", "WingFlutter",
)

# Dropdown grouping (also the Prev/Next browse order)
_STYLE_CATEGORIES = (
    ("Slot Specials", (
        "CoinFlip", "ReelRoll", "BellRing", "ElasticPop", "TadaFlourish",
        "ChargeRelease", "RubberBand", "GlintTilt", "StampPunch", "ReelLand",
    )),
    ("Spins", (
        "FloatingSpin", "SpinningIdle", "Tumble", "Cartwheel", "ClickWheel", "GyroPrecess",
    )),
    ("Bounce & Squash", (
        "JumpingIdle", "SideHop", "SpringBounce", "SquashStretchIdle", "PulsingIdle",
        "Heartbeat", "HeavyStomp", "JelloWave", "ShiverBurst",
    )),
    ("Sway & Tilt", (
        "HoverDance", "Lean", "Orbit", "Rocking", "Shake", "TiltingIdle", "Twist", "WobbleIdle",
        "DepthLunge", "FigureEightDepth", "Pendulum", "SnapLook", "SwaggerStrut", "VictoryNod", "ZeroGDrift",
    )),
    ("New Moves", (
        "WaddleWalk", "DominoTip", "PancakeFlip", "CoinSettle", "BalloonPuff",
        "GlitchStutter", "DashSkid", "PopcornHops", "VortexSwirl", "WingFlutter",
    )),
)
STYLE_ORDER = tuple(s for _cat, styles in _STYLE_CATEGORIES for s in styles)
assert sorted(STYLE_ORDER) == sorted(IDLE_STYLES), "Every style must be in exactly one category"

_STYLE_TIPS = {
    # Core motion styles
    "FloatingSpin": "Gentle vertical float while continuously spinning around two axes",
    "HoverDance": "Light side-to-side hover with a rhythmic tilt and soft scale dance",
    "JumpingIdle": "Repeated buoyant hops with squash on the downbeat and stretch on lift",
    "Lean": "Slowly leans sideways and forward, then eases back to neutral",
    "Orbit": "Sweeps laterally and vertically in a loose orbital path with a counter-tilt",
    "PulsingIdle": "Breathing-style expansion and lift with a smooth repeating pulse",
    "Rocking": "Steady forward-and-back rocking with a subtle vertical response",
    "Shake": "Quick side vibration paired with a faster rotational shake",
    "SideHop": "Alternating lateral hops with a small turning motion",
    "SpinningIdle": "Continuous upright 360-degree spin with a gentle speed variation",
    "SpringBounce": "Spring-like vertical bounce with damped coil oscillation and squash-stretch",
    "SquashStretchIdle": "Rhythmic horizontal expansion and vertical compression, then reversal",
    "TiltingIdle": "Alternating 3D side tilt with a small matching drift",
    "Tumble": "Continuous forward-axis 360-degree tumble with a soft wobble",
    "Twist": "Short wind-up twist followed by a damped rotational flourish",
    "WobbleIdle": "Continuous two-axis rocking with offset timing between axes",
    # Additional motion styles
    "Cartwheel": "Continuous cartwheel rotation with a gentle lateral and vertical drift",
    "ClickWheel": "Continuous wheel spin with four crisp click-like scale accents per cycle",
    "DepthLunge": "Repeated forward-and-back depth lunge with a coordinated tilt and scale shift",
    "FigureEightDepth": "Loops through a figure-eight path in depth with a coordinated turning sway",
    "GyroPrecess": "Continuous spin with a slow precessing tilt and circular drift",
    "Heartbeat": "Two quick pulse beats per cycle, echoed by a compact scale expansion",
    "HeavyStomp": "Heavy lift-and-stomp rhythm with a strong impact tilt and squash",
    "JelloWave": "Soft jelly-like deformation with independently phased axis scaling",
    "Pendulum": "Broad pendulum swing with a smaller secondary oscillation and tilt",
    "ShiverBurst": "Brief high-energy shiver burst surrounded by stillness",
    "SnapLook": "Sharp alternating look-like turns with a small lateral head-style shift",
    "SwaggerStrut": "Confident rhythmic sway with a buoyant step and subtle body roll",
    "VictoryNod": "Two compact celebratory nods with a slight lift and forward accent",
    "ZeroGDrift": "Slow weightless drift through three dimensions with a gentle multi-axis roll",
    # Slot-special styles
    "CoinFlip": "Crouch, hop and a snappy 360 coin spin, squash on landing",
    "ReelRoll": "Four 90-degree reel ticks with overshoot settle",
    "BellRing": "Struck bell: damped swing from a pivot above the symbol",
    "ElasticPop": "Anticipation squeeze, elastic scale pop with a twist",
    "TadaFlourish": "Shrink, grow and a rapid celebratory wiggle",
    "ChargeRelease": "Escalating tremble, then release hop and landing squash",
    "RubberBand": "Damped alternating horizontal/vertical elastic stretch",
    "GlintTilt": "Quick 3D tilt sweep that catches the light, flash pop at center",
    "StampPunch": "Wind-up, punch toward camera, flatten on impact, recoil",
    "ReelLand": "Rises, drops into place and bounces like a stopping reel",
    # New moves
    "WaddleWalk": "Waddles in place, rocking from one bottom corner to the other",
    "DominoTip": "Tips back on its base edge, teeters, drops forward and settles",
    "PancakeFlip": "Tossed into a forward somersault, lands flat with a big squash",
    "CoinSettle": "Small toss, then a coin-like rattle that speeds up as it dies down",
    "BalloonPuff": "Inflates and floats up, then fizzes down in a zig-zag",
    "GlitchStutter": "Two digital glitch bursts of snapping jumps and width stutter",
    "DashSkid": "Dashes side to side and skids to a stop with a momentum lean",
    "PopcornHops": "Three hops, each higher than the last, squashing on every landing",
    "VortexSwirl": "Spirals and shrinks through a full roll, then bursts back",
    "WingFlutter": "Beats its width like wings while rising, then glides down",
}


def _build_enum_items():
    items = []
    for cat, styles in _STYLE_CATEGORIES:
        if items:
            items.append(None)
        items.append(("", cat, ""))
        for s in styles:
            items.append((s, s, _STYLE_TIPS.get(s, f"Preview {s}")))
    return items


_STYLE_ENUM_ITEMS = _build_enum_items()

# Styles with unidirectional 360-deg SO(3) spin loops: (bone axis, revs/idle, revs/total)
_CONTINUOUS_SPIN_META = {
    "FloatingSpin": ("XY", 1, 3),
    "SpinningIdle": ("Y", 1, 3),
    "Tumble": ("X", 1, 3),
    "Cartwheel": ("Z", 1, 3),
    "ClickWheel": ("Y", 1, 3),
    "GyroPrecess": ("Y", 1, 3),
    "CoinFlip": ("Y", 1, 3),
    "ReelRoll": ("X", 1, 3),
    "PancakeFlip": ("X", 1, 3),
    "VortexSwirl": ("Z", 1, 3),
}

_PRESETS = {
    "SUBTLE":   dict(win_travel_y=0.60, idle_intensity=0.70, win_intensity=1.00, squash_intensity=0.60),
    "BALANCED": dict(win_travel_y=0.80, idle_intensity=1.00, win_intensity=1.30, squash_intensity=1.00),
    "JUICY":    dict(win_travel_y=1.00, idle_intensity=1.20, win_intensity=1.70, squash_intensity=1.60),
}

_LN2 = math.log(2.0)
_TAU = 2.0 * math.pi
_LAG_PROP_SCALE = {"loc": 0.8, "rot": 1.0, "scale": 1.2}
_IS_LIVE_UPDATING = False


def _is_class_registered(cls):
    if hasattr(bpy.utils, "is_registered_class"):
        return bool(bpy.utils.is_registered_class(cls))
    return bool(getattr(cls, "is_registered", False))


# ---------------------------------------------------------------------------
# C2 Mathematical Primitives
# ---------------------------------------------------------------------------
def safe_val(v, default=0.0):
    """Return the default value when the input is NaN or infinite."""
    if math.isnan(v) or math.isinf(v):
        return default
    return v


def smooth_step(edge0, edge1, x):
    """Quintic Smootherstep: C2 (0 velocity & 0 acceleration at edges)."""
    if edge1 == edge0:
        return 0.0 if x < edge0 else 1.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * t * (t * (6.0 * t - 15.0) + 10.0)


def _bell_c2(u):
    """C2 bell on [0, 1], peak 1.0 at u=0.5, 0 pos/vel/acc at both ends."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    inv = 1.0 - u
    return 64.0 * (u * u * u) * (inv * inv * inv)


def _pulse(u, a, b):
    """C2 bump supported on [a, b], peak 1.0 at the midpoint."""
    return _bell_c2((u - a) / (b - a))


def _ring(u, a, b, half_cycles, attack=0.15):
    """C2 damped oscillation on [a, b]: sin * quintic attack * (1-r)^3 decay. Starts upward."""
    if u <= a or u >= b:
        return 0.0
    r = (u - a) / (b - a)
    inv = 1.0 - r
    return math.sin(math.pi * half_cycles * r) * smooth_step(0.0, attack, r) * inv * inv * inv


def _hop(u, a, b, power=2.4):
    """Ballistic-looking arc on [a, b] (sin^p, p > 2 keeps it C2 at take-off and landing)."""
    if u <= a or u >= b:
        return 0.0
    return math.sin(math.pi * (u - a) / (b - a)) ** power


def _cyc(t, lag_rad=0.0):
    """Cycle phase in [0, 1) with an optional follow-through delay given in radians of the idle cycle."""
    return (t - lag_rad / _TAU) % 1.0


def _anticipation_ramp_c2(q):
    """C2 0->1 ramp with a small pull-back (kept for compatibility)."""
    if q <= 0.0:
        return 0.0
    if q >= 1.0:
        return 1.0
    q3 = q * q * q
    inv = 1.0 - q
    inv2 = inv * inv
    return q3 * (q * (6.0 * q - 15.0) + 10.0) - 45.0 * q3 * (inv2 * inv2)


def _soft_floor(v, floor, width=0.10):
    knee = floor + width
    if v >= knee:
        return v
    return floor + width * math.exp((v - knee) / width)


def _soft_ceil(v, ceil, width=0.50):
    knee = ceil - width
    if v <= knee:
        return v
    return ceil - width * math.exp(-(v - knee) / width)


def _soft_clamp(v, lo, hi):
    return _soft_ceil(_soft_floor(v, lo), hi)


# ---------------------------------------------------------------------------
# Win Envelope v10: anticipation -> fast pop -> overshoot settle -> hold -> eased return
# (all terms are compact-support C2 functions, so the sum is C2 everywhere)
# ---------------------------------------------------------------------------
def get_travel_envelope(t_win):
    """Forward-pop amount (1.0 = full travel). Frames given for the default 100-frame win."""
    if t_win <= 0.0 or t_win >= 1.0:
        return 0.0
    antic = -0.10 * _pulse(t_win, 0.00, 0.10)                      # f51-61: pull back
    pop = smooth_step(0.05, WIN_IMPACT_T, t_win)                     # f56-65: 9-frame launch
    over = 0.17 * _ring(t_win, 0.09, 0.42, 3, attack=0.12)           # f60-93: ~8% overshoot, damped
    hold = 0.025 * _pulse(t_win, 0.40, 0.84)                         # slow breathe-in during hold
    push = 0.04 * _pulse(t_win, WIN_RETURN_T - 0.01, 0.93)           # f135-144: pre-return push
    back = smooth_step(WIN_RETURN_T + 0.01, 1.0, t_win)              # f137-151: eased return
    return antic + pop * (1.0 - back) + over + hold + push


def get_squash_stretch(t_win, squash_intensity=1.0):
    """(x, depth, z) scale multipliers, timed to the travel envelope above."""
    if t_win <= 0.0 or t_win >= 1.0 or squash_intensity <= 0.0:
        return (1.0, 1.0, 1.0)
    k = squash_intensity
    crouch = _pulse(t_win, 0.00, 0.10)             # compress along travel axis while pulling back
    launch = _pulse(t_win, 0.06, 0.15)             # stretch along travel axis while accelerating
    impact = _pulse(t_win, 0.12, 0.24)             # flatten on deceleration (impact)
    jiggle = _ring(t_win, 0.20, 0.46, 3)           # ~8-frame half-period settle
    ret = _pulse(t_win, 0.87, 0.99)                # stretch while travelling back
    d_depth = (-0.10 * crouch + 0.28 * launch - 0.20 * impact - 0.08 * jiggle + 0.12 * ret) * k
    d_side = (0.05 * crouch - 0.10 * launch + 0.10 * impact + 0.05 * jiggle - 0.05 * ret) * k
    return (
        _soft_floor(1.0 + d_side, 0.15),
        _soft_floor(1.0 + d_depth, 0.15),
        _soft_floor(1.0 + d_side, 0.15),
    )


def _win_blend(t_win):
    if t_win <= 0.0 or t_win >= 1.0:
        return 0.0
    return smooth_step(0.0, 0.12, t_win) * (1.0 - smooth_step(0.84, 1.0, t_win))


# ---------------------------------------------------------------------------
# Logarithmic Follow-Through Lag
# ---------------------------------------------------------------------------
def _lag(base_offset, intensity, prop_type="rot"):
    """I=0.1 -> ~1.32x | I=1.0 -> 1.00x | I=5.0 -> ~0.69x (snappier when stronger)."""
    safe_i = max(0.0, intensity)
    factor = 0.72 + 0.28 * (math.log1p(safe_i) / _LN2)
    return (base_offset * _LAG_PROP_SCALE.get(prop_type, 1.0)) / factor


# ---------------------------------------------------------------------------
# Style Library (world-ish frame: x right, y toward camera, z up)
# ---------------------------------------------------------------------------
def _idle_base(style, t, variant, intensity=1.0, squash_intensity=1.0):
    p = _TAU * t
    wave = math.sin(p)
    wave2 = math.sin(2.0 * p)
    I = intensity
    S = squash_intensity

    wx = wy = wz = 0.0
    wrx = wry = wrz = 0.0
    wsx = wsy = wsz = 1.0

    if style == "FloatingSpin":
        wz = (0.18 * math.sin(p - _lag(0.25, I, "loc"))) * I
        wrx = t * _TAU
        wrz = t * _TAU
    elif style == "HoverDance":
        wx = (0.16 * wave2) * I
        wz = (0.11 * (wave2 * wave2)) * I
        wry = (0.22 * math.sin(2.0 * p - _lag(0.20, I, "rot"))) * I
        wrz = (0.24 * math.sin(p - _lag(0.30, I, "rot"))) * I
        s_dance = math.sin(2.0 * p - _lag(0.15, I, "scale"))
        ds = 0.08 * (s_dance * s_dance) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 - 1.3 * ds
    elif style == "JumpingIdle":
        hop = max(0.0, wave)
        wz = (0.25 * (hop * hop * hop)) * I
        dsx = 0.1 * math.sin(2.0 * p + math.pi - _lag(0.25, I, "scale")) * I * S
        dsz = -0.15 * math.sin(2.0 * p + math.pi - _lag(0.25, I, "scale")) * I * S
        wsx, wsy, wsz = 1.0 + dsx, 1.0 + dsx, 1.0 + dsz
    elif style == "Lean":
        hold = smooth_step(0.05, 0.80, 0.5 * (1.0 - math.cos(p)))
        hold_r = smooth_step(0.05, 0.80, 0.5 * (1.0 - math.cos(p - _lag(0.25, I, "rot"))))
        wx = (0.14 * hold) * I
        wy = (-0.09 * hold) * I
        wrx = (-0.26 * hold_r) * I
        wry = (-0.28 * hold_r) * I
    elif style == "Orbit":
        wx = (0.22 * wave) * I
        wz = (0.16 * (1.0 - math.cos(p))) * I
        wry = (-0.22 * math.sin(p - _lag(0.20, I, "rot"))) * I
    elif style == "PulsingIdle":
        breath = smooth_step(0.05, 0.85, 0.5 * (1.0 - math.cos(p)))
        breath_s = smooth_step(0.05, 0.85, 0.5 * (1.0 - math.cos(p - _lag(0.20, I, "scale"))))
        wz = (0.05 * breath) * I
        ds = 0.22 * breath_s * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 + ds
    elif style == "Rocking":
        wrx = (0.35 * wave) * I
        wz = (0.05 * math.sin(2.0 * p - _lag(0.6, I, "loc"))) * I
    elif style == "Shake":
        wx = (0.08 * math.sin(4.0 * p)) * I
        wrz = (0.15 * math.sin(5.0 * p - _lag(0.15, I, "rot"))) * I
    elif style == "SideHop":
        wx = (0.20 * wave) * I
        hop2 = max(0.0, wave2)
        wz = (0.15 * (hop2 * hop2 * hop2)) * I
        wrz = (0.20 * math.sin(p - _lag(0.35, I, "rot"))) * I
    elif style == "SpinningIdle":
        wrz = t * _TAU - (0.15 * math.sin(p))
    elif style == "SpringBounce":
        u = t % 1.0
        env_sp = smooth_step(0.0, 0.12, u) * ((1.0 - u) ** 3)
        coil = -math.sin(u * math.pi * 6.0) * env_sp
        coil_s = -math.sin(u * math.pi * 6.0 - _lag(0.25, I, "scale")) * env_sp
        wz = (0.34 * coil) * I
        dsx = -0.18 * coil_s * I * S
        dsz = 0.28 * coil_s * I * S
        wsx, wsy, wsz = 1.0 + dsx, 1.0 + dsx, 1.0 + dsz
    elif style == "SquashStretchIdle":
        ds = 0.20 * math.sin(p - _lag(0.15, I, "scale")) * I * S
        dsz = -0.25 * math.sin(p - _lag(0.15, I, "scale")) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 + dsz
    elif style == "TiltingIdle":
        tilt = math.tanh(2.6 * wave)
        tilt_r = math.tanh(2.6 * math.sin(p - _lag(0.20, I, "rot")))
        wx = (-0.06 * tilt) * I
        wz = (0.05 * (tilt * tilt)) * I
        wry = (0.38 * tilt_r) * I
    elif style == "Tumble":
        wrx = t * _TAU + (0.08 * math.sin(2.0 * p))
    elif style == "Twist":
        u = t % 1.0
        wind = -0.60 * _bell_c2(u / 0.50) if u < 0.50 else 0.0
        if u > 0.35:
            r = (u - 0.35) / 0.65
            # v10: 1.55 -> 1.25 rad ring (peak spin was 24 deg/frame at win intensity: read as a pop)
            ring = 1.25 * math.sin(r * math.pi * 3.0) * smooth_step(0.0, 0.22, r) * ((1.0 - r) ** 3)
        else:
            ring = 0.0
        twist_ang = wind + ring
        wz = (0.08 * twist_ang) * I
        wrz = twist_ang * I
        ds = 0.09 * wind * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 - 1.2 * ds
    elif style == "WobbleIdle":
        wrx = (0.25 * wave) * I
        wry = (0.25 * math.sin(p + 1.5 - _lag(0.5, I, "rot"))) * I
    elif style == "Cartwheel":
        wx = (0.14 * wave) * I
        wz = (0.06 * math.sin(2.0 * p - _lag(0.25, I, "loc"))) * I
        wry = t * _TAU + (0.06 * math.sin(2.0 * p))
    elif style == "ClickWheel":
        wrz = t * _TAU - (0.22 * math.sin(4.0 * p))
        click = 0.05 * math.sin(4.0 * p - _lag(0.15, I, "scale")) * I * S
        wsx, wsy, wsz = 1.0 + click, 1.0 + click, 1.0 - click
    elif style == "DepthLunge":
        wy = (0.16 * wave - 0.04 * wave2) * I
        wrx = (0.18 * math.sin(p - _lag(0.30, I, "rot"))) * I
        ds = 0.09 * math.sin(p - _lag(0.20, I, "scale")) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 - ds * 1.4, 1.0 + ds
    elif style == "FigureEightDepth":
        wx = (0.22 * wave) * I
        wy = (0.14 * wave2) * I
        wrz = (0.28 * math.sin(2.0 * p - _lag(0.30, I, "rot"))) * I
        wry = (-0.20 * math.sin(p - _lag(0.25, I, "rot"))) * I
    elif style == "GyroPrecess":
        wx = (0.05 * wave) * I
        wy = (0.05 * math.cos(p)) * I
        wrx = (0.16 * (1.0 - math.cos(p - _lag(0.20, I, "rot")))) * I
        wrz = t * _TAU
    elif style == "Heartbeat":
        lag_s = _lag(0.15, I, "scale")
        b1 = max(0.0, (math.cos(p - 1.3) - 0.75) / 0.25) ** 3
        b2 = max(0.0, (math.cos(p - 2.6) - 0.75) / 0.25) ** 3
        b1_s = max(0.0, (math.cos(p - 1.3 - lag_s) - 0.75) / 0.25) ** 3
        b2_s = max(0.0, (math.cos(p - 2.6 - lag_s) - 0.75) / 0.25) ** 3
        wy = (0.09 * b1 + 0.06 * b2) * I
        ds = (0.16 * b1_s + 0.11 * b2_s) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 + ds
    elif style == "HeavyStomp":
        theta = p - 0.75 * (1.0 - math.cos(p))
        s_th = math.sin(theta)
        lift = max(0.0, s_th) ** 3
        slam = max(0.0, -s_th) ** 3
        wz = (0.24 * lift) * I
        wrx = (0.16 * slam) * I
        dsx = 0.16 * slam * I * S
        dsz = -0.22 * slam * I * S
        wsx, wsy, wsz = 1.0 + dsx, 1.0 + dsx, 1.0 + dsz
    elif style == "JelloWave":
        s_amp = 0.16 * I * S
        j2 = math.sin(2.0 * p)
        j3 = math.sin(3.0 * p)
        wsx = 1.0 + s_amp * j2
        wsy = 1.0 + s_amp * j3
        wsz = 1.0 - s_amp * (0.65 * j2 + 0.65 * j3)
        wrx = (0.10 * math.sin(2.0 * p - _lag(0.25, I, "rot"))) * I
        wry = (0.12 * math.sin(3.0 * p - _lag(0.25, I, "rot"))) * I
    elif style == "Pendulum":
        swing = wave + 0.09 * math.sin(3.0 * p)
        p_r = p - _lag(0.25, I, "rot")
        swing_r = math.sin(p_r) + 0.09 * math.sin(3.0 * p_r)
        wx = (0.30 * swing) * I
        wz = (0.15 * (swing * swing)) * I
        wry = (0.45 * swing_r) * I
    elif style == "ShiverBurst":
        u = t % 1.0
        if 0.55 < u < 0.90:
            s = (u - 0.55) / 0.35
            zap_env = _bell_c2(s)
            # v10: 6 -> 4 half-cycles (old 2.5-frame half-period strobed at 30 fps)
            zap_w = math.sin(s * math.pi * 4.0)
            wz = (0.09 * zap_env) * I
            wrx = (0.20 * zap_w * zap_env) * I
            wry = (0.22 * math.cos(s * math.pi * 3.0) * zap_env) * I
            ds = 0.10 * zap_w * zap_env * I * S
            wsx, wsy, wsz = 1.0 + ds, 1.0 - ds, 1.0 + 0.5 * ds
    elif style == "SnapLook":
        glance = math.tanh(2.4 * wave)
        wx = (0.08 * glance) * I
        wrz = (0.42 * glance) * I
        wry = (0.14 * math.tanh(2.4 * math.sin(p - _lag(0.25, I, "rot")))) * I
    elif style == "SwaggerStrut":
        wz = (0.12 * (wave * wave)) * I
        wy = (0.08 * wave2) * I
        wrx = (0.10 * (wave * wave)) * I
        wry = (-0.22 * math.sin(p - _lag(0.15, I, "rot"))) * I
        wrz = (0.26 * math.sin(p - _lag(0.35, I, "rot"))) * I
        s_step = math.sin(p - _lag(0.20, I, "scale"))
        ds = 0.09 * (s_step * s_step) * I * S
        wsx, wsy, wsz = 1.0 - 0.7 * ds, 1.0 - 0.7 * ds, 1.0 + 1.2 * ds
    elif style == "VictoryNod":
        lag_r = _lag(0.12, I, "rot")
        n1 = max(0.0, (math.cos(p - 1.2) - 0.72) / 0.28) ** 3
        n2 = max(0.0, (math.cos(p - 2.5) - 0.72) / 0.28) ** 3
        n1_r = max(0.0, (math.cos(p - 1.2 - lag_r) - 0.72) / 0.28) ** 3
        n2_r = max(0.0, (math.cos(p - 2.5 - lag_r) - 0.72) / 0.28) ** 3
        wz = (-0.06 * n1 - 0.045 * n2) * I
        wy = (0.05 * n1 + 0.035 * n2) * I
        wrx = (0.34 * n1_r + 0.26 * n2_r) * I
    elif style == "ZeroGDrift":
        wx = (0.09 * math.sin(p + 0.4)) * I
        wy = (0.08 * math.sin(p + 2.1)) * I
        wz = (0.10 * math.sin(p - _lag(0.35, I, "loc"))) * I
        wrx = (0.14 * math.sin(p + 1.1 - _lag(0.25, I, "rot"))) * I
        wry = (0.14 * math.sin(p + 3.2 - _lag(0.35, I, "rot"))) * I
        wrz = (0.16 * math.sin(p + 5.0 - _lag(0.45, I, "rot"))) * I

    # ------------------------------------------------------------------
    # v10 Slot Specials (u = idle-cycle phase; 1.0 = 50 frames)
    # ------------------------------------------------------------------
    elif style == "CoinFlip":
        u = _cyc(t)
        us = _cyc(t, _lag(0.25, I, "scale"))
        hop = _hop(u, 0.10, 0.64)                                   # f5-32 airtime
        wz = (-0.035 * _pulse(u, 0.00, 0.16) + 0.30 * hop
              - 0.030 * _pulse(u, 0.58, 0.76) + 0.012 * _ring(u, 0.66, 0.98, 3)) * I
        # exact 360 per cycle (not intensity-scaled), quintic snap inside the airtime
        wrz = _TAU * (math.floor(t) + smooth_step(0.11, 0.66, u))
        wry = (0.06 * _ring(_cyc(t, _lag(0.20, I, "rot")), 0.60, 0.95, 3)) * I
        dsz = (-0.14 * _pulse(us, 0.00, 0.16) + 0.12 * _pulse(us, 0.10, 0.30)
               + 0.08 * _pulse(us, 0.44, 0.62) - 0.16 * _pulse(us, 0.58, 0.76)) * I * S
        dsx = -0.5 * dsz
        wsx, wsy, wsz = 1.0 + dsx, 1.0 + dsx, 1.0 + dsz
    elif style == "ReelRoll":
        q = (t % 1.0) * 4.0
        k = math.floor(q)
        s = q - k
        # C2 ease-out-back: quintic-in, single clean overshoot (~4 deg at I=1), monotonic launch
        kb = 1.1 * min(2.0, max(0.0, I))
        x = smooth_step(0.0, 0.92, s) - 1.0
        step = 1.0 + (kb + 1.0) * x * x * x + kb * x * x
        wrx = (math.pi * 0.5) * (4.0 * math.floor(t) + k + step)
        s_l = ((t - _lag(0.10, I, "scale") / _TAU) * 4.0) % 1.0
        tick = _pulse(s_l, 0.35, 0.75)
        wz = (-0.015 * tick) * I
        ds = -0.04 * tick * I * S            # uniform click: local axes swap every 90 deg tick
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 + ds
    elif style == "BellRing":
        L = 0.42                                                   # pivot height above center
        u = _cyc(t)
        theta = 0.50 * _ring(u, 0.03, 0.82, 7, attack=0.06) * I
        wry = theta
        wrx = 0.10 * _ring(_cyc(t, _lag(0.30, I, "rot")), 0.03, 0.82, 7, attack=0.06) * I
        ds = 0.06 * _pulse(_cyc(t, _lag(0.10, I, "scale")), 0.02, 0.14) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 + ds
        # Keep the pivot P = (0, L, 0) [bone space] fixed: loc = P - Rz*Ry*Rx * S * P  (Euler XYZ)
        a = L * wsz
        al, ga = wrx, wry                         # bone X, bone Z (bone Y twist is 0 here)
        px = -a * math.cos(al) * math.sin(ga)
        py = a * math.cos(al) * math.cos(ga)
        pz = a * math.sin(al)
        wx, wz, wy = -px, L - py, -pz
    elif style == "ElasticPop":
        u = _cyc(t)
        us = _cyc(t, _lag(0.10, I, "scale"))
        ds = (-0.07 * _pulse(us, 0.02, 0.16) + 0.26 * _ring(us, 0.10, 0.78, 5, attack=0.10)) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 + 1.12 * ds
        wrz = 0.14 * _ring(_cyc(t, _lag(0.25, I, "rot")), 0.10, 0.78, 4, attack=0.10) * I
        wz = 0.025 * _pulse(u, 0.10, 0.40) * I
    elif style == "TadaFlourish":
        u = _cyc(t)
        us = _cyc(t, _lag(0.12, I, "scale"))
        ur = _cyc(t, _lag(0.15, I, "rot"))
        grow_s = smooth_step(0.12, 0.24, us) * (1.0 - smooth_step(0.60, 0.76, us))
        ds = (-0.10 * _pulse(us, 0.02, 0.20) + 0.13 * grow_s) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 + ds
        window = smooth_step(0.15, 0.24, ur) * (1.0 - smooth_step(0.60, 0.70, ur))
        wiggle = math.sin(math.pi * 6.0 * (ur - 0.15) / 0.55)
        wry = (0.13 * wiggle * window - 0.06 * _pulse(ur, 0.02, 0.20)) * I
        wz = 0.035 * smooth_step(0.12, 0.24, u) * (1.0 - smooth_step(0.60, 0.76, u)) * I
    elif style == "ChargeRelease":
        u = _cyc(t)
        us = _cyc(t, _lag(0.15, I, "scale"))
        charge = smooth_step(0.04, 0.48, u) * (1.0 - smooth_step(0.47, 0.54, u))
        shake = smooth_step(0.06, 0.48, u) ** 2 * (1.0 - smooth_step(0.42, 0.52, u))
        wx = 0.022 * math.sin(_TAU * 7.0 * u) * shake * I              # ~7-frame period
        wry = 0.07 * math.sin(_TAU * 7.0 * u + 1.4) * shake * I
        wz = (-0.03 * charge + 0.24 * _hop(u, 0.50, 0.80) + 0.010 * _ring(u, 0.82, 0.99, 2)) * I
        chg_s = smooth_step(0.04, 0.48, us) * (1.0 - smooth_step(0.47, 0.54, us))
        stretch = _pulse(us, 0.49, 0.63)
        land = _pulse(us, 0.76, 0.90)
        pop = _pulse(us, 0.50, 0.64)
        dsz = (-0.12 * chg_s + 0.16 * stretch - 0.15 * land + 0.05 * pop) * I * S
        dsx = (0.06 * chg_s - 0.06 * stretch + 0.08 * land + 0.05 * pop) * I * S
        wsx, wsy, wsz = 1.0 + dsx, 1.0 + dsx, 1.0 + dsz
    elif style == "RubberBand":
        A = 0.26 * I * S
        rx = _ring(_cyc(t), 0.04, 0.72, 5, attack=0.10)
        rz = _ring(_cyc(t, _lag(0.20, I, "scale")), 0.04, 0.72, 5, attack=0.10)
        wsx = 1.0 + A * rx
        wsy = 1.0 + 0.4 * A * rx
        wsz = 1.0 - A * rz
        wry = 0.04 * _ring(_cyc(t, _lag(0.30, I, "rot")), 0.04, 0.72, 4) * I
    elif style == "GlintTilt":
        def _glint(uu):
            return (smooth_step(0.04, 0.18, uu) - 2.0 * smooth_step(0.30, 0.46, uu)
                    + smooth_step(0.58, 0.72, uu) + 0.18 * _ring(uu, 0.66, 0.96, 3))
        u = _cyc(t)
        a = _glint(u)
        wrz = 0.30 * a * I
        wrx = -0.16 * _glint(_cyc(t, _lag(0.25, I, "rot"))) * I
        wx = -0.025 * a * I
        flash = _pulse(_cyc(t, _lag(0.10, I, "scale")), 0.32, 0.46)
        wz = 0.015 * flash * I
        ds = 0.06 * flash * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 + ds
    elif style == "StampPunch":
        u = _cyc(t)
        us = _cyc(t, _lag(0.10, I, "scale"))
        ur = _cyc(t, _lag(0.20, I, "rot"))
        punch = smooth_step(0.14, 0.26, u) - smooth_step(0.40, 0.62, u)
        wy = (-0.05 * _pulse(u, 0.02, 0.20) + 0.18 * punch - 0.05 * _ring(u, 0.52, 0.92, 3)) * I
        impact = _pulse(us, 0.21, 0.36)
        stretch = _pulse(us, 0.13, 0.24)
        dsy = (-0.26 * impact + 0.14 * stretch - 0.06 * _pulse(us, 0.02, 0.17)) * I * S
        dsx = (0.12 * impact - 0.05 * stretch) * I * S
        wsx, wsy, wsz = 1.0 + dsx, 1.0 + dsy, 1.0 + dsx
        wrx = (0.10 * _pulse(ur, 0.20, 0.40) - 0.04 * _pulse(ur, 0.02, 0.20)) * I
    elif style == "ReelLand":
        u = _cyc(t)
        us = _cyc(t, _lag(0.12, I, "scale"))
        rise = smooth_step(0.02, 0.30, u)
        drop = smooth_step(0.36, 0.46, u)
        wz = (0.16 * (rise - drop) - 0.06 * _ring(u, 0.41, 0.88, 5, attack=0.08)) * I
        dsz = (0.12 * _pulse(us, 0.34, 0.46) - 0.18 * _pulse(us, 0.43, 0.56)
               - 0.05 * _ring(us, 0.50, 0.90, 3)) * I * S
        dsx = -0.55 * dsz
        wsx, wsy, wsz = 1.0 + dsx, 1.0 + dsx, 1.0 + dsz
        wry = 0.04 * _ring(_cyc(t, _lag(0.25, I, "rot")), 0.44, 0.86, 3) * I

    # ------------------------------------------------------------------
    # v11.4 New Moves (u = idle-cycle phase; 1.0 = 50 frames)
    # ------------------------------------------------------------------
    elif style == "WaddleWalk":
        H = 0.29                                                     # pivot half size (a 0.58 symbol)
        tilt = 0.24 * math.sin(2.0 * p) * I                          # four footfalls per cycle
        side = tilt / math.sqrt(tilt * tilt + 0.03 ** 2)             # smooth sign: which corner is planted
        thud = _pulse((_cyc(t, _lag(0.10, I, "scale")) * 4.0) % 1.0, 0.0, 0.32)
        dsz = -0.07 * thud * I * S
        wsx, wsy, wsz = 1.0 - 0.55 * dsz, 1.0 - 0.55 * dsz, 1.0 + dsz
        # Keep the planted bottom corner P still while rolling: loc = P - R * S * P
        px, py = -side * H, -H
        a, b = px * wsx, py * wsz
        wx = px - (a * math.cos(tilt) - b * math.sin(tilt))
        wz = py - (a * math.sin(tilt) + b * math.cos(tilt))
        wry = tilt
    elif style == "DominoTip":
        H = 0.29
        u = _cyc(t)
        back = smooth_step(0.05, 0.34, u) - smooth_step(0.44, 0.56, u)     # slow lean back, quick drop
        pitch = (-0.50 * back + 0.045 * _ring(u, 0.30, 0.46, 3)
                 + 0.13 * _pulse(u, 0.52, 0.66) - 0.05 * _ring(u, 0.66, 0.94, 3)) * I
        dsz = -0.10 * _pulse(_cyc(t, _lag(0.10, I, "scale")), 0.54, 0.68) * I * S
        wsx, wsy, wsz = 1.0 - 0.55 * dsz, 1.0 - 0.55 * dsz, 1.0 + dsz
        # Pivot on the back edge while leaning back, on the front edge when it rocks forward
        py_low, pz = -H, H * pitch / math.sqrt(pitch * pitch + 0.03 ** 2)
        a, c = py_low * wsz, pz * wsy
        wz = py_low - (a * math.cos(pitch) - c * math.sin(pitch))
        wy = pz - (a * math.sin(pitch) + c * math.cos(pitch))
        wrx = pitch
    elif style == "PancakeFlip":
        u = _cyc(t)
        us = _cyc(t, _lag(0.10, I, "scale"))
        wz = (-0.04 * _pulse(u, 0.01, 0.17) + 0.38 * _hop(u, 0.12, 0.66)
              - 0.035 * _pulse(u, 0.62, 0.78) + 0.015 * _ring(u, 0.72, 0.96, 3)) * I
        wrx = _TAU * (math.floor(t) + smooth_step(0.14, 0.64, u))          # one forward somersault
        dsz = (-0.14 * _pulse(us, 0.01, 0.17) + 0.12 * _pulse(us, 0.11, 0.30)
               - 0.24 * _pulse(us, 0.61, 0.78) + 0.08 * _ring(us, 0.72, 0.95, 3)) * I * S
        wsx, wsy, wsz = 1.0 - 0.55 * dsz, 1.0 - 0.55 * dsz, 1.0 + dsz
    elif style == "CoinSettle":
        u = _cyc(t)
        v = max(0.0, min(1.0, (u - 0.04) / 0.88))
        rattle = smooth_step(0.04, 0.16, u) * (1.0 - smooth_step(0.24, 0.92, u))
        phase = _TAU * (1.2 * v + 2.6 * v * v)                       # the wobble speeds up as it settles
        wrx = 0.42 * rattle * math.sin(phase) * I
        wry = 0.42 * rattle * math.cos(phase) * I
        wz = (0.13 * _hop(u, 0.01, 0.17) - 0.03 * _pulse(u, 0.14, 0.40)) * I
        dsz = -0.09 * _pulse(_cyc(t, _lag(0.10, I, "scale")), 0.15, 0.27) * I * S
        wsx, wsy, wsz = 1.0 - 0.55 * dsz, 1.0 - 0.55 * dsz, 1.0 + dsz
    elif style == "BalloonPuff":
        u = _cyc(t)
        us = _cyc(t, _lag(0.15, I, "scale"))
        lift = smooth_step(0.03, 0.46, u) * (1.0 - smooth_step(0.54, 0.90, u))
        air = smooth_step(0.03, 0.46, us) * (1.0 - smooth_step(0.54, 0.86, us))
        fizz = smooth_step(0.52, 0.60, u) * (1.0 - smooth_step(0.78, 0.92, u))
        zig = _TAU * 3.0 * (u - 0.52) / 0.40
        wx = 0.09 * math.sin(zig) * fizz * I
        wz = 0.24 * lift * I
        wry = (-0.24 * math.sin(zig + 0.6) * fizz + 0.07 * wave * lift) * I
        ds = 0.21 * air * I * S
        land = -0.09 * _pulse(us, 0.84, 0.96) * I * S
        wsx, wsy, wsz = 1.0 + ds - 0.55 * land, 1.0 + ds - 0.55 * land, 1.0 + ds + land
    elif style == "GlitchStutter":
        def _steps(uu, levels):
            times = (0.12, 0.16, 0.20, 0.25, 0.30, 0.62, 0.66, 0.71, 0.76)
            return sum((now - before) * smooth_step(at - 0.015, at + 0.015, uu)
                       for at, now, before in zip(times, levels, (0.0,) + levels[:-1]))
        u = _cyc(t)
        wx = _steps(u, (0.13, -0.09, 0.07, -0.04, 0.0, -0.12, 0.10, -0.05, 0.0)) * I
        wz = _steps(u, (0.0, 0.035, -0.02, 0.02, 0.0, 0.0, -0.035, 0.02, 0.0)) * I
        wry = _steps(u, (-0.07, 0.10, 0.0, -0.05, 0.0, 0.09, -0.08, 0.04, 0.0)) * I
        ds = _steps(_cyc(t, _lag(0.08, I, "scale")),
                    (0.22, -0.14, 0.0, 0.14, 0.0, -0.18, 0.20, -0.06, 0.0)) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0, 1.0 - 0.5 * ds
    elif style == "DashSkid":
        u = _cyc(t)
        us = _cyc(t, _lag(0.10, I, "scale"))
        wx = 0.34 * (smooth_step(0.07, 0.21, u) - 2.0 * smooth_step(0.38, 0.56, u)
                     + smooth_step(0.73, 0.89, u)) * I
        # the top lags when it takes off and carries on when it brakes
        wry = (0.20 * _pulse(u, 0.04, 0.16) - 0.26 * _pulse(u, 0.17, 0.33)
               - 0.20 * _pulse(u, 0.35, 0.49) + 0.26 * _pulse(u, 0.52, 0.68)
               + 0.14 * _pulse(u, 0.70, 0.82) - 0.17 * _pulse(u, 0.84, 0.97)) * I
        run = _pulse(us, 0.07, 0.21) + _pulse(us, 0.38, 0.56) + _pulse(us, 0.73, 0.89)
        brake = _pulse(us, 0.18, 0.30) + _pulse(us, 0.53, 0.65) + _pulse(us, 0.85, 0.96)
        ds = (0.18 * run - 0.12 * brake) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0, 1.0 - 0.6 * ds
    elif style == "PopcornHops":
        u = _cyc(t)
        us = _cyc(t, _lag(0.10, I, "scale"))
        wz = (0.11 * _hop(u, 0.07, 0.24) + 0.21 * _hop(u, 0.32, 0.55) + 0.35 * _hop(u, 0.62, 0.89)) * I
        wry = 0.11 * _ring(u, 0.64, 0.90, 2) * I
        stretch = (0.08 * _pulse(us, 0.06, 0.17) + 0.11 * _pulse(us, 0.31, 0.43)
                   + 0.15 * _pulse(us, 0.61, 0.73))
        squat = (0.09 * _pulse(us, 0.01, 0.09) + 0.13 * _pulse(us, 0.22, 0.34)
                 + 0.18 * _pulse(us, 0.53, 0.65) + 0.24 * _pulse(us, 0.86, 0.96))
        dsz = (stretch - squat) * I * S
        wsx, wsy, wsz = 1.0 - 0.55 * dsz, 1.0 - 0.55 * dsz, 1.0 + dsz
    elif style == "VortexSwirl":
        u = _cyc(t)
        pull = smooth_step(0.06, 0.30, u) * (1.0 - smooth_step(0.48, 0.74, u))
        orbit = _TAU * 2.0 * smooth_step(0.06, 0.74, u)              # two loops while spiralling
        wx = 0.24 * pull * math.cos(orbit) * I
        wz = 0.24 * pull * math.sin(orbit) * I
        wry = _TAU * (math.floor(t) + smooth_step(0.14, 0.72, u))    # one full roll
        us = _cyc(t, _lag(0.12, I, "scale"))
        ds = (-0.26 * _pulse(us, 0.14, 0.76) + 0.16 * _ring(us, 0.70, 0.95, 3)) * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 + ds, 1.0 + ds
    elif style == "WingFlutter":
        u = _cyc(t)
        us = _cyc(t, _lag(0.10, I, "scale"))
        beat = _TAU * 5.0 * (us - 0.02) / 0.82                       # five wing beats
        flap = ((0.5 - 0.5 * math.cos(beat))
                * smooth_step(0.02, 0.14, us) * (1.0 - smooth_step(0.66, 0.84, us)))
        rise = smooth_step(0.03, 0.50, u) * (1.0 - smooth_step(0.58, 0.96, u))
        bob = (math.sin(_TAU * 5.0 * (u - 0.02) / 0.82)
               * smooth_step(0.02, 0.14, u) * (1.0 - smooth_step(0.66, 0.84, u)))
        wz = (0.24 * rise + 0.03 * bob) * I
        wrx = 0.18 * rise * I
        wry = 0.07 * wave * rise * I
        ds = -0.28 * flap * I * S
        wsx, wsy, wsz = 1.0 + ds, 1.0 - 0.5 * ds, 1.0 - 0.3 * ds

    return wx, wy, wz, wrx, wry, wrz, wsx, wsy, wsz


def world_to_bone_space(wx, wy, wz, wrx, wry, wrz, wsx, wsy, wsz):
    return (wx, wz, wy), (wrx, wrz, wry), (wsx, wsz, wsy)


# ---------------------------------------------------------------------------
# Master Evaluator
# ---------------------------------------------------------------------------
def _evaluate_frame(style, variant, frame, travel_y, idle_intensity, win_intensity, squash_intensity=1.0):
    t_continuous = (frame - 1) / float(IDLE_PERIOD)

    t_win = 0.0
    if frame > WIN_START:
        t_win = max(0.0, min(1.0, (frame - WIN_START) / float(WIN_DURATION)))

    env = get_travel_envelope(t_win)
    current_intensity = idle_intensity + (win_intensity - idle_intensity) * _win_blend(t_win)

    bx, by, bz, brx, bry, brz, bsx, bsy, bsz = _idle_base(
        style, t_continuous, variant, current_intensity, squash_intensity
    )
    b0x, b0y, b0z, b0rx, b0ry, b0rz, b0sx, b0sy, b0sz = _idle_base(
        style, 0.0, variant, current_intensity, squash_intensity
    )

    wx = bx - b0x
    wy = by - b0y
    wz = bz - b0z
    wrx = brx - b0rx
    wry = bry - b0ry
    wrz = brz - b0rz

    wsx = _soft_floor(1.0 + (bsx - b0sx), 0.15)
    wsy = _soft_floor(1.0 + (bsy - b0sy), 0.15)
    wsz = _soft_floor(1.0 + (bsz - b0sz), 0.15)

    wy += travel_y * env

    ssx, ssy, ssz = get_squash_stretch(t_win, squash_intensity)
    spin_meta = _CONTINUOUS_SPIN_META.get(style)
    if spin_meta is not None and spin_meta[0] != "Z":
        # Scale lives in bone-local space, i.e. AFTER the spin: a depth-axis stretch would end up vertical
        # or sideways as the symbol turns. Use the rotation-invariant uniform part of the punch instead.
        ssx = ssy = ssz = 1.0 + 0.5 * (ssy - 1.0)
    wsx *= ssx
    wsy *= ssy
    wsz *= ssz

    # Impact nod + weight settle, locked to the pop impact (C2, bounded at any intensity)
    if 0.10 < t_win < 0.48:
        punch_power = math.log1p(max(0.0, current_intensity)) / _LN2
        nod = 0.10 * _pulse(t_win, 0.11, 0.25) + 0.035 * _ring(t_win, 0.20, 0.48, 3)
        dip = -0.020 * _pulse(t_win, 0.12, 0.24) + 0.010 * _ring(t_win, 0.20, 0.48, 3)
        wrx += nod * punch_power
        wz += dip * punch_power

    wsx = _soft_clamp(safe_val(wsx, 1.0), 0.1, 4.0)
    wsy = _soft_clamp(safe_val(wsy, 1.0), 0.1, 4.0)
    wsz = _soft_clamp(safe_val(wsz, 1.0), 0.1, 4.0)

    return world_to_bone_space(
        safe_val(wx), safe_val(wy), safe_val(wz),
        safe_val(wrx), safe_val(wry), safe_val(wrz),
        wsx, wsy, wsz,
    )


def _flat_pose(style, variant, frame, args):
    loc, rot, scl = _evaluate_frame(style, variant, frame, *args)
    return (*loc, *rot, *scl)


# ---------------------------------------------------------------------------
# Preview binding
# ---------------------------------------------------------------------------
def _is_preview_action(action):
    """True only for a temporary preview Action, not an Action committed by Apply."""
    return bool(action is not None and action.get("is_slot_symbol") and
                not action.get("is_slot_symbol_applied"))


def _bind_preview_action(owner, action, slot=None):
    if owner is None or action is None:
        return
    ad = owner.animation_data or owner.animation_data_create()
    previous = ad.action
    if (previous is not None and previous != action and
            not _is_preview_action(previous) and getattr(previous, "library", None) is None):
        previous.use_fake_user = True          # keep original/applied Action alive for Restore
    if ad.action != action:
        ad.action = action
    target_slot = slot or (action.slots[0] if action.slots else None)
    if target_slot is not None and ad.action_slot != target_slot:
        ad.action_slot = target_slot
    owner.update_tag(refresh={"DATA"})


# ---------------------------------------------------------------------------
# Action metadata
# ---------------------------------------------------------------------------
_CLIP_MARKERS = ("Idle_Loop", "Win_Trigger", "Win_Impact", "Win_Return", "Action_End")


def _setup_action_metadata(action, style_name, clip, length, offset, last):
    action["is_slot_symbol"] = True
    if "is_slot_symbol_applied" in action:
        del action["is_slot_symbol_applied"]
    action["style_name"] = style_name
    action["generator_version"] = ADDON_VERSION
    action["clip"] = clip
    action["clip_frames"] = int(length)
    action["cascade_offset"] = int(offset)
    for stale_key in ("spin_axis", "spin_cycles", "spin_cycles_idle", "spin_cycles_total"):
        if stale_key in action:
            del action[stale_key]
    if style_name in _CONTINUOUS_SPIN_META:
        axis_name, idle_revs, total_revs = _CONTINUOUS_SPIN_META[style_name]
        action["loop_type"] = "CONTINUOUS_SPIN_SO3"
        action["spin_axis"] = axis_name
        action["spin_cycles"] = idle_revs if clip == "IDLE" else total_revs - idle_revs
    else:
        action["loop_type"] = "EXACT_EULER_C2"

    if clip == "IDLE":
        wanted = (("Idle_Loop", 1), ("Action_End", last))
    else:
        start = 1 + offset
        wanted = (("Win_Trigger", start), ("Win_Impact", start + round(WIN_IMPACT_T * length)),
                  ("Win_Return", start + round(WIN_RETURN_T * length)), ("Action_End", last))
    for marker in [m for m in action.pose_markers if m.name in _CLIP_MARKERS]:
        action.pose_markers.remove(marker)
    for name, frame in wanted:
        action.pose_markers.new(name).frame = int(frame)


# ---------------------------------------------------------------------------
# Blender 5.2 LTS Action API: Slots, Channelbags, derivative-matched Bezier baking
# ---------------------------------------------------------------------------
_KEY_ENUM = bpy.types.Keyframe.bl_rna.properties
_BEZIER = _KEY_ENUM["interpolation"].enum_items["BEZIER"].value
_ALIGNED = _KEY_ENUM["handle_left_type"].enum_items["ALIGNED"].value
_HANDLE_DT = 1.0 / 3.0
_SAMPLE_H = 1e-3


def _ensure_slot_and_channelbag(owner, action, prefer_name=None):
    """Finds (or creates) the slot for `owner` and its channelbag. `prefer_name` keeps a copied user slot."""
    slot = None
    if prefer_name:
        slot = next((s for s in action.slots
                     if s.name_display == prefer_name and
                     s.target_id_type in {"OBJECT", "UNSPECIFIED"}), None)
    if slot is None:
        slot = next(
            (s for s in action.slots
             if s.target_id_type in {"OBJECT", "UNSPECIFIED"} and s.name_display == owner.name),
            None,
        )
    if slot is None:
        slot = action.slots.new(id_type="OBJECT", name=owner.name)
    if hasattr(anim_utils, "action_ensure_channelbag_for_slot"):
        channelbag = anim_utils.action_ensure_channelbag_for_slot(action, slot)
    else:
        layer = action.layers[0] if len(action.layers) > 0 else action.layers.new(name="Base")
        strip = layer.strips[0] if len(layer.strips) > 0 else layer.strips.new(type="KEYFRAME")
        channelbag = strip.channelbag(slot, ensure=True)
    return slot, channelbag


def _write_fcurve(channelbag, data_path, index, group_name, frames, values, vels):
    """One F-curve, one key per frame, ALIGNED handles from the numerical per-frame velocity (cubic Hermite)."""
    if hasattr(channelbag.fcurves, "ensure"):
        fc = channelbag.fcurves.ensure(data_path, index=index, group_name=group_name)
    else:
        fc = channelbag.fcurves.find(data_path, index=index)
        if fc is None:
            fc = channelbag.fcurves.new(data_path, index=index, group_name=group_name)
    if hasattr(fc, "auto_smoothing"):
        fc.auto_smoothing = "NONE"
    fc.extrapolation = "CONSTANT"

    n = len(frames)
    co = [0.0] * (2 * n)
    hl = [0.0] * (2 * n)
    hr = [0.0] * (2 * n)
    for i in range(n):
        frame = float(frames[i])
        y = values[i]
        dy = vels[i] * _HANDLE_DT
        co[2 * i] = frame
        co[2 * i + 1] = y
        hl[2 * i] = frame - _HANDLE_DT
        hl[2 * i + 1] = y - dy
        hr[2 * i] = frame + _HANDLE_DT
        hr[2 * i + 1] = y + dy

    kps = fc.keyframe_points
    if len(kps) != n:
        if len(kps) > 0:
            kps.clear()
        kps.add(n)
    kps.foreach_set("co", co)
    kps.foreach_set("interpolation", [_BEZIER] * n)
    kps.foreach_set("handle_left_type", [_ALIGNED] * n)
    kps.foreach_set("handle_right_type", [_ALIGNED] * n)
    kps.foreach_set("handle_left", hl)
    kps.foreach_set("handle_right", hr)
    fc.update()


# ---------------------------------------------------------------------------
# v11: Generic targets (Objects / Pose Bones)
# ---------------------------------------------------------------------------
# The style library is authored in "bone space" of an upright Root bone: bone Y = up, bone Z = toward camera.
#  * Pose bones use that frame directly (every bone's own Y axis acts as "up").
#  * Objects use world-ish axes (Z up, -Y toward camera), so we rotate the whole delta by B:
#        bone (x, y, z)  ->  object (x, -z, y)
_B_MATRIX = Matrix(((1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0)))
_QB = _B_MATRIX.to_quaternion()
_QB_INV = _QB.inverted()

_OBJECT_GROUP = "Object Transforms"
_PROP_REST = "slotsym_rest"           # Object: transform before first Preview
_PROP_BONE_REST = "slotsym_bone_rest"  # Armature object: {bone: rest transform}
_PROP_ORIG = "slotsym_orig"           # Object: original action/slot/fake-user state before first Preview
_PROP_UID = "slotsym_owner_uid"        # Stable owner identity; survives object renames
_PROP_ACTION_UID = "_slotsym_restore_uid" # Temporary stable identity for original Actions
_PROP_SCENE_ORIG = "slotsym_scene_orig"  # JSON snapshot of scene settings and owned markers
_PROP_STAGED_NAME = "_slotsym_staged_desired_name"  # Temporary final name during staged replacement
_PROP_OWNER_NAME = "slotsym_owner_name"  # Tells an original apart from its duplicates (they share the id)
_PROP_TARGETS = "slotsym_targets"        # Action: {bone or "": start delay, parent space}
_PROP_BONE_ID = "slotsym_bone_id"      # Data bone: identity that survives renaming
_PROP_CLIPS = "slotsym_clips"            # Owner: {"IDLE": Action, "WIN": Action}
_PROP_ORIG_CLIPS = "slotsym_orig_clips"  # Owner: the clips it had before an un-applied preview
_PROP_ACTION_NAME = "slotsym_name"       # Action: its intended name, so re-applying does not pile up .001 copies
_ROT_PROPS = ("rotation_euler", "rotation_quaternion", "rotation_axis_angle")


def _as_dict(value):
    """Convert Blender IDPropertyGroup / nested ID properties into ordinary Python data."""
    if hasattr(value, "to_dict"):
        value = value.to_dict()
    elif hasattr(value, "to_list"):
        value = value.to_list()
    if isinstance(value, dict):
        return {str(k): _as_dict(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_as_dict(v) for v in value]
    return value


def _build_owner_uid_index():
    """Build one UID index per operation instead of rescanning every Object per target."""
    index = {}
    for ob in bpy.data.objects:
        uid = str(ob.get(_PROP_UID, ""))
        if uid:
            index.setdefault(uid, []).append(ob)
    return index


def _ensure_owner_uid(owner, uid_index=None):
    """Assign a unique persistent ID, correcting accidental IDs copied by object duplication."""
    uid = str(owner.get(_PROP_UID, ""))
    if uid_index is None:
        duplicates = [ob for ob in bpy.data.objects
                      if ob is not owner and str(ob.get(_PROP_UID, "")) == uid and uid]
    else:
        duplicates = [ob for ob in uid_index.get(uid, ()) if ob is not owner] if uid else []
    if (duplicates and str(owner.get(_PROP_OWNER_NAME, "")) == owner.name
            and not any(str(ob.get(_PROP_OWNER_NAME, "")) == ob.name for ob in duplicates)):
        duplicates = []                      # this is the original: its copies get their own id
    if not uid or duplicates:
        if uid_index is not None and uid:
            remaining = [ob for ob in uid_index.get(uid, ()) if ob is not owner]
            if remaining:
                uid_index[uid] = remaining
            else:
                uid_index.pop(uid, None)
        uid = uuid.uuid4().hex
        owner[_PROP_UID] = uid
    owner[_PROP_OWNER_NAME] = owner.name
    if uid_index is not None:
        bucket = uid_index.setdefault(uid, [])
        if not any(ob is owner for ob in bucket):
            bucket.append(owner)
    return uid


def _find_owner_by_uid(uid, uid_index=None, preferred_name=""):
    if not uid:
        return None
    if uid_index is not None:
        matches = uid_index.get(uid, ())
        if preferred_name:
            named = next((ob for ob in matches if ob.name == preferred_name), None)
            if named is not None:
                return named
        return matches[0] if matches else None
    for ob in bpy.data.objects:
        if str(ob.get(_PROP_UID, "")) == uid:
            return ob
    return None


def _owner_prop_snapshot(owner):
    result = {}
    for key in (_PROP_REST, _PROP_BONE_REST, _PROP_ORIG, _PROP_CLIPS, _PROP_ORIG_CLIPS):
        value = _as_dict(owner[key]) if key in owner else None
        if key in (_PROP_CLIPS, _PROP_ORIG_CLIPS) and value is not None:
            value = {clip: action for clip, action in value.items() if action is not None} or None
        result[key] = value
    return result


def _restore_owner_prop_snapshot(owner, snapshot):
    for key, value in snapshot.items():
        if value is None:
            if key in owner:
                del owner[key]
        else:
            owner[key] = value




def _find_original_action(original):
    if not original:
        return None
    # Prefer the stable UID so an unrelated Action renamed to the old name is never mistaken for it.
    uid = original.get("action_uid", "")
    if uid:
        for candidate in bpy.data.actions:
            if str(candidate.get(_PROP_ACTION_UID, "")) == uid:
                return candidate
    action_name = original.get("action", "")
    return bpy.data.actions.get(action_name) if action_name else None


def _restore_original_fake_user(owner, original):
    """Keep a shared original Action alive while any other preview owner still needs Restore."""
    action = _find_original_action(original)
    if action is None or getattr(action, "library", None) is not None:
        return
    action_uid = original.get("action_uid", "")
    action_name = original.get("action", "")
    still_referenced = False
    for other in bpy.data.objects:
        if other is owner or _PROP_ORIG not in other:
            continue
        other_original = _as_dict(other[_PROP_ORIG])
        if ((action_uid and other_original.get("action_uid", "") == action_uid) or
                (action_name and other_original.get("action", "") == action_name)):
            still_referenced = True
            break
    action.use_fake_user = bool(still_referenced or original.get("fake_user", False))


def _cleanup_action_restore_uid(original):
    """Remove only the temporary UID this add-on added, after the last owner releases it."""
    if not original or not original.get("action_uid_created"):
        return
    uid = original.get("action_uid", "")
    if not uid:
        return
    for other in bpy.data.objects:
        if _PROP_ORIG not in other:
            continue
        other_original = _as_dict(other[_PROP_ORIG])
        if other_original.get("action_uid", "") == uid:
            return
    action = _find_original_action(original)
    if action is not None and str(action.get(_PROP_ACTION_UID, "")) == uid:
        del action[_PROP_ACTION_UID]


def _choose_staged_action_name(requested_name, previous):
    """Stable final name: reuse the preview being replaced, never overwrite another Action."""
    if previous is not None and previous.name.startswith(requested_name):
        return previous.name
    if bpy.data.actions.get(requested_name) is None:
        return requested_name
    base = f"{requested_name}_SlotSymbol"
    candidate, index = base, 1
    while bpy.data.actions.get(candidate) is not None:
        candidate = f"{base}.{index:03d}"
        index += 1
    return candidate


def _build_staged_action(name, base, previous):
    """Build on a private Action copy so a failed preview never corrupts an existing Action."""
    desired = _choose_staged_action_name(name, previous)
    staged = base.copy() if base is not None else bpy.data.actions.new(desired)
    # Restore UIDs identify the user's source Action, never its temporary staged copy.
    if _PROP_ACTION_UID in staged:
        del staged[_PROP_ACTION_UID]
    if staged.name != desired:
        staged.name = desired
    staged[_PROP_STAGED_NAME] = desired
    staged.use_fake_user = False
    return staged


def _remove_staged_action(action):
    if action is not None and action.name in bpy.data.actions and action.users == 0 and not action.use_fake_user:
        bpy.data.actions.remove(action)


def _scene_marker_snapshot(scene):
    return [{"name": m.name, "frame": int(m.frame),
             "camera": m.camera.name if getattr(m, "camera", None) else ""}
            for m in scene.timeline_markers if m.name in _LEGACY_MARKERS]


_LEGACY_MARKERS = ("Idle_Start", "Win_Trigger", "Win_Impact", "Win_Return", "Loop_End")


def _remove_legacy_markers(scene):
    """The combined 1-151 timeline markers of v11.4 and earlier no longer describe anything."""
    old = {("Idle_Start", 1), ("Win_Trigger", 51), ("Win_Impact", 65), ("Win_Return", 136)}
    for marker in [m for m in scene.timeline_markers
                   if (m.name, m.frame) in old or
                   (m.name == "Loop_End" and m.frame >= TOTAL_FRAMES and (m.frame - 1) % IDLE_PERIOD == 0)]:
        scene.timeline_markers.remove(marker)


def _set_timeline(scene, actions, clip):
    """Frame range = the shown clip. Idle ends one frame early, so Play loops it without a hitch."""
    end = max((int(round(action.frame_end)) for action in actions), default=0)
    if not end:
        return
    if clip == "IDLE":
        end -= 1
    _remove_legacy_markers(scene)
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.use_preview_range = False
    scene.frame_start = 1
    scene.frame_end = end
    if not 1 <= scene.frame_current <= end:
        scene.frame_set(1)


def _clip_owners(context, settings):
    """Previewed targets, or else selected targets that carry Idle/Win clips."""
    loaded = _load_targets(settings)
    if loaded is not None:
        items = loaded[1] if loaded[0] == "OBJECT" else [arm for arm, _bone in loaded[1]]
    elif settings.target_mode == "OBJECTS":
        items = context.selected_objects
    else:
        items = [arm for arm, _bone in _selected_pose_bones(context)] or [context.active_object]
    owners = []
    for owner in items:
        if owner is not None and owner not in owners and _owner_clips(owner):
            owners.append(owner)
    return owners


def _lengths_differ(context, settings):
    """True when selected targets have clips of other lengths and no preview is running."""
    if settings.target_ids:
        return False
    if settings.target_mode == "OBJECTS":
        owners = list(context.selected_objects)
    else:
        owners = [arm for arm, _bone in _selected_pose_bones(context)]
    wanted = {"IDLE": settings.idle_frames, "WIN": settings.win_frames}
    return any(action.get("clip_frames", wanted[clip]) != wanted[clip]
               for owner in owners for clip, action in _owner_clips(owner).items())


def _show_clip(context, settings):
    """Switch every target to its Idle or Win Action and fit the timeline to it (all, or none)."""
    _sync_all_bones()
    plan = []
    for owner in _clip_owners(context, settings):
        clips = _owner_clips(owner)
        ad = owner.animation_data
        action = clips.get(settings.clip)
        if action is None or ad is None or ad.action not in clips.values():
            continue                      # the user put another Action there: leave it alone
        plan.append((owner, action))
    _require_editable(owner for owner, action in plan if owner.animation_data.action != action)

    switched = []
    try:
        for owner, action in plan:
            ad = owner.animation_data
            if ad.action == action:
                continue
            switched.append((owner, ad.action, ad.action_slot))
            wanted = ad.action_slot.name_display if ad.action_slot else owner.name
            slot = (next((s for s in action.slots if s.name_display == wanted), None)
                    or next((s for s in action.slots if s.name_display == owner.name), None))
            _bind_preview_action(owner, action, slot)
    except Exception:
        for owner, action, slot in reversed(switched):
            owner.animation_data.action = action
            if slot is not None:
                owner.animation_data.action_slot = slot
        raise

    if plan:
        if _get_dirty_uids(settings) or settings.target_ids:
            _capture_scene_original(context.scene)
        _set_timeline(context.scene, [action for _owner, action in plan], settings.clip)
        context.scene.frame_set(1)
        _refresh_view(context, context.scene)
    return len(plan)


def _scene_state(scene):
    """Scene timing plus the add-on's old timeline markers, as plain data."""
    return {
        "fps": int(scene.render.fps),
        "fps_base": float(scene.render.fps_base),
        "frame_start": int(scene.frame_start),
        "frame_end": int(scene.frame_end),
        "use_preview_range": bool(scene.use_preview_range),
        "frame_preview_start": int(scene.frame_preview_start),
        "frame_preview_end": int(scene.frame_preview_end),
        "frame_current": int(scene.frame_current),
        "markers": _scene_marker_snapshot(scene),
    }


def _capture_scene_original(scene):
    """Remember the scene settings from before the first un-applied preview."""
    if _PROP_SCENE_ORIG not in scene:
        scene[_PROP_SCENE_ORIG] = json.dumps(_scene_state(scene), separators=(",", ":"))


def _apply_scene_state(scene, snap):
    """Restore exact marker names/frames and scene timing; leave all unrelated markers untouched."""
    scene.render.fps = int(snap.get("fps", scene.render.fps))
    scene.render.fps_base = float(snap.get("fps_base", scene.render.fps_base))
    scene.frame_start = int(snap.get("frame_start", scene.frame_start))
    scene.frame_end = int(snap.get("frame_end", scene.frame_end))
    scene.use_preview_range = bool(snap.get("use_preview_range", scene.use_preview_range))
    scene.frame_preview_start = int(snap.get("frame_preview_start", scene.frame_preview_start))
    scene.frame_preview_end = int(snap.get("frame_preview_end", scene.frame_preview_end))

    for marker in [m for m in scene.timeline_markers if m.name in _LEGACY_MARKERS]:
        scene.timeline_markers.remove(marker)
    for entry in snap.get("markers", []):
        marker = scene.timeline_markers.new(str(entry.get("name", "Slot Symbol")),
                                            frame=int(entry.get("frame", 1)))
        camera_name = entry.get("camera", "")
        if camera_name and camera_name in bpy.data.objects:
            marker.camera = bpy.data.objects[camera_name]
    scene.frame_set(int(snap.get("frame_current", scene.frame_current)))


def _restore_scene_original(scene):
    if _PROP_SCENE_ORIG not in scene:
        return False
    try:
        snap = json.loads(str(scene[_PROP_SCENE_ORIG]))
    except Exception:
        del scene[_PROP_SCENE_ORIG]
        return False
    del scene[_PROP_SCENE_ORIG]
    _apply_scene_state(scene, snap)
    return True


def _read_rest(holder, world_x=0.0):
    return {
        "loc": [float(v) for v in holder.location],
        "mode": str(holder.rotation_mode),
        "euler": [float(v) for v in holder.rotation_euler],
        "quat": [float(v) for v in holder.rotation_quaternion],
        "aa": [float(v) for v in holder.rotation_axis_angle],
        "scale": [float(v) for v in holder.scale],
        "world_x": float(world_x),
    }


def _apply_rest(holder, rest):
    holder.rotation_mode = rest["mode"]
    holder.location = rest["loc"]
    holder.rotation_euler = rest["euler"]
    holder.rotation_quaternion = rest["quat"]
    holder.rotation_axis_angle = rest["aa"]
    holder.scale = rest["scale"]


def _rest_quat(rest):
    mode = rest["mode"]
    if mode == "QUATERNION":
        q = Quaternion(rest["quat"])
        return q.normalized() if q.magnitude > 1e-12 else Quaternion((1.0, 0.0, 0.0, 0.0))
    if mode == "AXIS_ANGLE":
        angle, ax, ay, az = rest["aa"]
        axis = (ax, ay, az)
        if abs(angle) < 1e-12 or (ax * ax + ay * ay + az * az) < 1e-12:
            return Quaternion((1.0, 0.0, 0.0, 0.0))
        return Quaternion(axis, angle)
    return Euler(rest["euler"], mode).to_quaternion()


def _scale_weights(q):
    """How much each local axis of a rotated symbol points along each animation axis (None = aligned)."""
    m = q.to_matrix()
    weights = [[m[j][i] ** 2 for j in range(3)] for i in range(3)]
    if all(weights[i][i] > 1.0 - 1e-6 for i in range(3)):
        return None
    return weights


def _target_basis(kind, rest, rest_q):
    """(world->channel location matrix, parent rotation, squash axis weights, unit scale) for one target."""
    loc_m = parent_q = None
    space = rest.get("space")
    if kind == "OBJECT" and space:
        matrix = Matrix((space[0:3], space[3:6], space[6:9]))
        inverse = matrix.inverted_safe()
        loc_m = [[float(inverse[r][c]) for c in range(3)] for r in range(3)]
        parent_q = matrix.to_4x4().decompose()[1]     # proper rotation, also for mirrored parents
    weights = _scale_weights(parent_q @ rest_q if parent_q is not None else rest_q)
    unit = rest.get("unit", 1.0)                  # a plain factor in previews saved by v11.6 and older
    if isinstance(unit, (list, tuple)):
        loc_m, unit = [list(unit[0:3]), list(unit[3:6]), list(unit[6:9])], 1.0
    return loc_m, parent_q, weights, float(unit)


def _target_pose(kind, rest, rest_q, mode, raw_rot, pose, ref, basis):
    """Bone-space delta (9 floats) -> final channel values (loc3, rot3|4, scale3) on top of the rest transform."""
    lx, ly, lz, rx, ry, rz, sx, sy, sz = pose
    loc_m, parent_q, weights, unit = basis
    if kind == "OBJECT":
        dl = (lx, -lz, ly)
        ds = (sx, sz, sy)
    else:
        dl = (lx, ly, lz)
        ds = (sx, sy, sz)
    if loc_m is not None:          # parented: express the world-space move in the parent's space
        dl = tuple(sum(loc_m[r][c] * dl[c] for c in range(3)) for r in range(3))
    if unit != 1.0:                # scaled armature (e.g. FBX 0.01): keep distances in scene units
        dl = tuple(v * unit for v in dl)
    if weights is not None:        # rotated symbol: squash "height" must stay on the axis that is really up
        ds = tuple(sum(w * s for w, s in zip(row, ds)) for row in weights)
    loc = (rest["loc"][0] + dl[0], rest["loc"][1] + dl[1], rest["loc"][2] + dl[2])
    scale = (rest["scale"][0] * ds[0], rest["scale"][1] * ds[1], rest["scale"][2] * ds[2])

    if raw_rot:
        rot = (rx, ry, rz)                 # exact v10 Euler path (identity rest, XYZ)
    else:
        qd = Euler((rx, ry, rz), "XYZ").to_quaternion()
        if kind == "OBJECT":
            qd = _QB @ qd @ _QB_INV
            if parent_q is not None:
                qd = parent_q.inverted() @ qd @ parent_q
        q = qd @ rest_q                    # delta is applied in the rest frame, on top of the rest rotation
        if mode == "QUATERNION":
            if ref is not None and q.dot(ref) < 0.0:
                q.negate()
            rot = (q.w, q.x, q.y, q.z)
        else:
            e = q.to_euler(mode, ref) if ref is not None else q.to_euler(mode)
            rot = (e.x, e.y, e.z)
    return loc, rot, scale


def _bone_prefix(name):
    return f'pose.bones["{bpy.utils.escape_identifier(name)}"].'


def _owner_clips(owner):
    """{"IDLE": Action, "WIN": Action} built by this add-on (ID pointers, so renames are fine)."""
    if owner is None or _PROP_CLIPS not in owner:
        return {}
    value = owner[_PROP_CLIPS]
    value = value.to_dict() if hasattr(value, "to_dict") else {}
    return {clip: action for clip, action in value.items() if action is not None}


def _clip_sources(owner):
    """(Action each new clip is copied from, this add-on's preview Actions the new clips replace)."""
    ad = owner.animation_data
    current = ad.action if ad is not None else None
    clips = _owner_clips(owner)
    ours = current is not None and current in clips.values()
    bases = {clip: clips.get(clip, current) if ours else current for clip in _CLIPS}
    replaced = []
    for action in [current, *clips.values()]:
        if _is_preview_action(action) and action not in replaced:
            replaced.append(action)
    return bases, replaced


def _action_info(action):
    """Per-target records on an Action: {bone or "": offset, rest_at, end, space, parent}."""
    try:
        info = json.loads(str(action.get(_PROP_TARGETS, "{}")))
    except ValueError:
        return {}
    return info if isinstance(info, dict) else {}


def _bone_frame(arm, pb):
    """Armature-space frame a pose bone's location is measured in, at rest."""
    frame, parent = pb.bone.matrix_local, pb.parent
    if parent is not None and _own_curves(arm, _bone_prefix(parent.name)) is None:
        frame = parent.matrix @ parent.bone.matrix_local.inverted() @ frame   # keep the user's parent pose
    return frame


def _armature_scale_fix(arm, pb):
    """3x3 (flat list) that cancels the armature object's scale on a bone's location, axis by axis."""
    scale = [abs(v) for v in arm.matrix_world.to_scale()]
    if min(scale) < 1e-9 or all(abs(v - 1.0) < 1e-6 for v in scale):
        return None
    axes = _bone_frame(arm, pb).to_3x3().normalized()
    matrix = axes.transposed() @ Matrix.Diagonal([1.0 / v for v in scale]) @ axes
    return [float(matrix[r][c]) for r in range(3) for c in range(3)]


def _all_clips(owner):
    """Both clips the owner plays now, plus the ones it had before an un-applied preview."""
    actions = list(_owner_clips(owner).values())
    if _PROP_ORIG_CLIPS in owner:
        actions += [a for a in owner[_PROP_ORIG_CLIPS].to_dict().values() if a is not None]
    return [a for i, a in enumerate(actions) if a.library is None and a not in actions[:i]]


def _sync_bone_names(arm):
    """Follow bone renames. Blender only renames the paths of the Action in use, so the other clip,
    this add-on's per-bone records and the preview bookkeeping are updated here."""
    ids = {}
    for bone in arm.data.bones:
        if bone.get(_PROP_BONE_ID):
            ids.setdefault(bone[_PROP_BONE_ID], []).append(bone.name)
    ad = arm.animation_data
    renamed_by_blender = set()
    if ad is not None:
        renamed_by_blender = {ad.action} | {s.action for t in ad.nla_tracks for s in t.strips}
    every_rename = {}
    for action in _all_clips(arm):
        info = _action_info(action)
        renames = {}
        for name, record in info.items():
            names = ids.get(record.get("id")) if name else None
            if names and name not in names:
                renames[name] = names[0]
        if not renames:
            continue
        every_rename.update(renames)
        if action not in renamed_by_blender:
            moves = []
            for layer in action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for old, new in renames.items():
                                prefix = _bone_prefix(old)
                                if fc.data_path.startswith(prefix):
                                    moves.append((fc, _bone_prefix(new) + fc.data_path[len(prefix):]))
            for fc, path in moves:
                fc.data_path = path
        action[_PROP_TARGETS] = json.dumps({renames.get(k, k): v for k, v in info.items()},
                                           separators=(",", ":"))
    if not every_rename:
        return
    if _PROP_BONE_REST in arm:
        rest = _as_dict(arm[_PROP_BONE_REST])
        arm[_PROP_BONE_REST] = {every_rename.get(k, k): v for k, v in rest.items()}
    uid = str(arm.get(_PROP_UID, ""))
    for scene in bpy.data.scenes:
        settings = getattr(scene, "slot_symbol_settings", None)
        try:
            data = json.loads(settings.target_ids)
            if data.get("kind") != "BONE":
                continue
        except (ValueError, AttributeError):
            continue
        for item in data["items"]:
            if (item.get("uid") or item.get("arm_uid")) == uid or item.get("arm") == arm.name:
                item["bone"] = every_rename.get(item["bone"], item["bone"])
        settings.target_ids = json.dumps(data, separators=(",", ":"))


def _tag_bones(arm):
    """Give every animated bone an identity and note it in the clip records, so renames can be followed."""
    if arm.data.library is not None:
        return
    for action in _all_clips(arm):
        info = _action_info(action)
        changed = False
        for name, record in info.items():
            bone = arm.data.bones.get(name) if name else None
            if bone is None or record.get("id"):
                continue
            if not bone.get(_PROP_BONE_ID):
                bone[_PROP_BONE_ID] = uuid.uuid4().hex
            record["id"] = bone[_PROP_BONE_ID]
            changed = True
        if changed:
            action[_PROP_TARGETS] = json.dumps(info, separators=(",", ":"))


def _animated_armatures():
    return [ob for ob in bpy.data.objects
            if ob.type == "ARMATURE" and ob.library is None and _PROP_CLIPS in ob]


def _sync_all_bones(tag=False):
    for arm in _animated_armatures():
        try:
            _sync_bone_names(arm)
            if tag:
                _tag_bones(arm)
        except Exception:
            traceback.print_exc()


def _prune_missing_bones(owner, channelbag, info):
    """Remove the curves and records this add-on made for bones that no longer exist."""
    if owner.type != "ARMATURE":
        return
    for name in [n for n in info if n and n not in owner.pose.bones]:
        prefix = _bone_prefix(name)
        for fc in [f for f in channelbag.fcurves if f.data_path.startswith(prefix)]:
            channelbag.fcurves.remove(fc)
        del info[name]


def _rest_world_x(owner, holder, key, rest):
    """World X of the rest pose, so Left-to-Right order never depends on the frame on screen."""
    location = Vector(rest["loc"])
    if key:
        return float((owner.matrix_world @ _bone_frame(owner, holder) @ location).x)
    location += holder.delta_location
    if holder.parent is None:
        return float(location.x)
    return float((_rest_space(holder) @ location).x)


def _own_curves(owner, prefix):
    """This add-on's transform curves for one target in the owner's active Action, or None."""
    ad = owner.animation_data
    action = ad.action if ad is not None else None
    slot = getattr(ad, "action_slot", None) if ad is not None else None
    if action is None or slot is None or not action.get("is_slot_symbol"):
        return None
    channelbag = anim_utils.action_get_channelbag_for_slot(action, slot)
    if channelbag is None:
        return None
    curves = {}
    for prop, count in (("location", 3), ("scale", 3), ("rotation_euler", 3), ("rotation_quaternion", 4)):
        found = [channelbag.fcurves.find(prefix + prop, index=i) for i in range(count)]
        if all(fc is not None and len(fc.keyframe_points) for fc in found):
            curves[prop] = found
    return curves if "location" in curves and "scale" in curves else None


def _own_target_info(owner, key):
    action = owner.animation_data.action
    fallback = {"offset": int(action.get("cascade_offset", 0))} if not key else {}
    return _action_info(action).get(key, fallback)


def _moving(ob):
    """True when this object or one of its parents is playing this add-on's animation."""
    while ob is not None:
        ad = ob.animation_data
        if ad is not None and ad.action is not None and ad.action.get("is_slot_symbol"):
            return True
        ob = ob.parent
    return False


def _rest_world(ob):
    """matrix_world with this add-on's animation taken out of the object and its parents."""
    if not _moving(ob):
        return ob.matrix_world.copy()
    rest = (_resolve_rest(ob, ob, "", "", 0.0) if _own_curves(ob, "") is not None else _read_rest(ob))
    local = Matrix.LocRotScale(Vector(rest["loc"]) + ob.delta_location, _rest_quat(rest), Vector(rest["scale"]))
    return _rest_space(ob) @ local


def _rest_space(ob):
    """World matrix of the space the object's location, rotation and scale live in, at rest."""
    parent = ob.parent
    if parent is None:
        return Matrix.Identity(4)
    if _moving(parent):
        if ob.parent_type == "OBJECT":
            return _rest_world(parent) @ ob.matrix_parent_inverse
        bone = parent.pose.bones.get(ob.parent_bone) if ob.parent_type == "BONE" else None
        if bone is not None:
            frame = (bone.bone.matrix_local if _own_curves(parent, _bone_prefix(bone.name)) is not None
                     else bone.matrix)
            return (_rest_world(parent) @ frame @ Matrix.Translation((0.0, bone.bone.length, 0.0))
                    @ ob.matrix_parent_inverse)
    if ob.parent_type == "OBJECT":
        return parent.matrix_world @ ob.matrix_parent_inverse
    return ob.matrix_world @ ob.matrix_basis.inverted_safe()     # bone / vertex parents


def _parent_space(ob):
    """3x3 (flat list) of the space an object's channels live in, or None when it is world aligned."""
    if ob.parent is None:
        return None
    matrix = _rest_space(ob).to_3x3()
    values = [float(matrix[r][c]) for r in range(3) for c in range(3)]
    if all(abs(v - (1.0 if i % 4 == 0 else 0.0)) < 1e-6 for i, v in enumerate(values)):
        return None
    return values


def _resolve_rest(owner, holder, key, prefix, world_x):
    """Rest transform of a target that has no preview running.

    If the target already carries our animation (applied earlier), its first local frame IS the rest
    pose, so read it from there instead of from whatever frame the timeline is on.
    """
    curves = _own_curves(owner, prefix)
    rest = _read_rest(holder, world_x)
    info = {}
    if curves is not None:
        info = _own_target_info(owner, key)
        rest_at = info.get("rest_at", 1 + info.get("offset", 0))    # older files stored only the delay
        start = curves["location"][0].keyframe_points[0].co[0] + rest_at - 1
        rest["loc"] = [fc.evaluate(start) for fc in curves["location"]]
        rest["scale"] = [fc.evaluate(start) for fc in curves["scale"]]
        if "rotation_quaternion" in curves:
            rest["mode"] = "QUATERNION"
            rest["quat"] = [fc.evaluate(start) for fc in curves["rotation_quaternion"]]
        elif "rotation_euler" in curves:
            if rest["mode"] in {"QUATERNION", "AXIS_ANGLE"}:
                rest["mode"] = "XYZ"
            rest["euler"] = [fc.evaluate(start) for fc in curves["rotation_euler"]]
    if key:
        fix = _armature_scale_fix(owner, holder)
        if fix:
            rest["unit"] = fix
    else:
        space = _parent_space(owner)
        if space:
            rest["space"] = space
    if curves is not None:        # the current frame may be mid-swing: order by the rest position
        rest["world_x"] = _rest_world_x(owner, holder, key, rest)
    return rest


def _add_user_offset(rest, holder, curves, frame):
    """Shift the rest of a duplicate by however the user moved, turned or scaled it."""
    for key, prop in (("loc", "location"), ("scale", "scale")):
        for i, (now, fc) in enumerate(zip(getattr(holder, prop), curves[prop])):
            animated = fc.evaluate(frame)
            if abs(now - animated) <= 1e-5:
                continue
            if key == "loc":
                rest[key][i] += now - animated
            elif abs(animated) > 1e-6:
                rest[key][i] *= now / animated
    mode = holder.rotation_mode
    if mode == "QUATERNION" and "rotation_quaternion" in curves:
        animated_q = Quaternion([fc.evaluate(frame) for fc in curves["rotation_quaternion"]]).normalized()
    elif mode not in {"QUATERNION", "AXIS_ANGLE"} and "rotation_euler" in curves:
        animated_q = Euler([fc.evaluate(frame) for fc in curves["rotation_euler"]], mode).to_quaternion()
    else:
        return
    turn = animated_q.inverted() @ _rest_quat(_read_rest(holder))
    if abs(turn.w) > math.cos(5e-4):           # under 0.06 degrees: not a user rotation
        return
    q = _rest_quat(rest) @ turn
    if rest["mode"] == "QUATERNION":
        rest["quat"] = list(q)
    else:
        if rest["mode"] == "AXIS_ANGLE":
            rest["mode"] = "XYZ"
        rest["euler"] = list(q.to_euler(rest["mode"], Euler(rest["euler"], rest["mode"])))


def _duplicated_owners():
    """Objects carrying another object's id: duplicates of a previewed or applied symbol."""
    groups = {}
    for ob in bpy.data.objects:
        uid = str(ob.get(_PROP_UID, ""))
        if uid:
            groups.setdefault(uid, []).append(ob)
    copies = []
    for group in groups.values():
        if len(group) > 1:
            original = (next((o for o in group if str(o.get(_PROP_OWNER_NAME, "")) == o.name), None)
                        or min(group, key=lambda o: o.session_uid))
            copies.extend(o for o in group if o != original)
    return copies


def _copy_rests(context):
    """[(owner, bone name or "", rest)] for duplicates.

    Must run before anything re-evaluates animation: a move made on a duplicate is not keyframed yet.
    """
    frame = context.scene.frame_float
    result = []
    for ob in _duplicated_owners():
        if ob.library is not None or ob.name not in context.view_layer.objects:
            continue
        holders = [("", ob, "")]
        if ob.type == "ARMATURE":
            holders += [(pb.name, pb, _bone_prefix(pb.name)) for pb in ob.pose.bones]
        for key, holder, prefix in holders:
            curves = _own_curves(ob, prefix)
            if curves is None:
                continue
            world = ob.matrix_world @ holder.head if key else ob.matrix_world.translation
            rest = _resolve_rest(ob, holder, key, prefix, float(world.x))
            if ob.visible_get(view_layer=context.view_layer):
                _add_user_offset(rest, holder, curves, frame)
            rest["world_x"] = _rest_world_x(ob, holder, key, rest)
            result.append((ob, key, rest))
    return result


def _store_rest(owner, key, rest):
    if not key:
        owner[_PROP_REST] = rest
        return
    if _PROP_BONE_REST not in owner:
        owner[_PROP_BONE_REST] = {}
    owner[_PROP_BONE_REST][key] = rest


def _require_editable(owners):
    for owner in owners:
        ad = owner.animation_data
        if ad is not None and ad.use_tweak_mode:
            raise RuntimeError(f"Exit NLA Tweak Mode first ('{owner.name}', Tab in the NLA editor)")


def _compute_channels(kind, rest, style, evals, force_quat=False):
    """Compute channels without changing Blender data; fall back to Quaternion near Euler singularities."""
    rest_q = _rest_quat(rest)
    base_mode = rest["mode"] if rest["mode"] != "AXIS_ANGLE" else "XYZ"
    is_continuous_spin = style in _CONTINUOUS_SPIN_META
    use_quat = (force_quat or base_mode == "QUATERNION" or
                (is_continuous_spin and
                 (kind == "OBJECT" or base_mode != "XYZ" or rest_q.angle >= 1e-9)))
    mode = "QUATERNION" if use_quat else base_mode
    raw_rot = (not use_quat and kind != "OBJECT" and mode == "XYZ" and
               rest["mode"] == "XYZ" and rest_q.angle < 1e-9)
    rot_n = 4 if use_quat else 3
    n_ch = 3 + rot_n + 3
    n = len(evals)
    values = [[0.0] * n for _ in range(n_ch)]
    vels = [[0.0] * n for _ in range(n_ch)]

    if use_quat:
        ref = rest_q.copy()
    elif rest["mode"] == mode:
        ref = Euler(rest["euler"], mode)
    else:
        ref = rest_q.to_euler(mode)

    basis = _target_basis(kind, rest, rest_q)
    inv = 1.0 / (2.0 * _SAMPLE_H)
    for i, (pose, pose_a, pose_b) in enumerate(evals):
        loc, rot, scl = _target_pose(kind, rest, rest_q, mode, raw_rot, pose, ref, basis)
        ref = Quaternion(rot) if use_quat else Euler(rot, mode)
        loc_a, rot_a, scl_a = _target_pose(kind, rest, rest_q, mode, raw_rot, pose_a, ref, basis)
        loc_b, rot_b, scl_b = _target_pose(kind, rest, rest_q, mode, raw_rot, pose_b, ref, basis)

        if not use_quat and not raw_rot and max(abs(rot_b[j] - rot_a[j]) for j in range(3)) > 0.2:
            return _compute_channels(kind, rest, style, evals, force_quat=True)

        flat = loc + rot + scl
        flat_a = loc_a + rot_a + scl_a
        flat_b = loc_b + rot_b + scl_b
        for channel in range(n_ch):
            values[channel][i] = flat[channel]
            vels[channel][i] = (flat_b[channel] - flat_a[channel]) * inv

    if raw_rot:                  # whole turns at the first key are the same pose: start clips near zero
        for j in range(3):
            turn = math.tau * round(values[3 + j][0] / math.tau)
            if turn:
                values[3 + j] = [v - turn for v in values[3 + j]]

    rot_prop = "rotation_quaternion" if use_quat else "rotation_euler"
    return values, vels, rot_prop, rot_n, mode


def _compute_clips(kind, rest, style, series):
    """Channels for both clips in one rotation mode (a target only has one rotation_mode)."""
    result = {clip: _compute_channels(kind, rest, style, series[clip]) for clip in _CLIPS}
    if len({channels[4] for channels in result.values()}) > 1:
        result = {clip: _compute_channels(kind, rest, style, series[clip], force_quat=True)
                  for clip in _CLIPS}
    return result


def _design_frame(clip, local, length):
    """Clip frame (1-based, after the target's own delay) -> frame of the authored 151-frame timeline."""
    if clip == "IDLE":
        return 1.0 + (local - 1.0) * IDLE_PERIOD / length      # one idle cycle spread over the clip
    return WIN_START + (local - 1.0) * WIN_DURATION / length   # the whole win spread over the clip


def _clip_series(style, args, clip, length, offset, max_off):
    """Per-frame (pose, pose-h, pose+h) of one clip for one start delay.

    Idle: the delay is a phase shift, so every delayed target still loops seamlessly.
    Win: a delayed target holds the start pose until its turn and the end pose after it,
    with flat tangents while holding, so nothing overshoots.
    """
    variant = IDLE_STYLES.index(style) + 1
    h = _SAMPLE_H

    def pose_at(local):
        return _flat_pose(style, variant, _design_frame(clip, local, length), args)

    out = []
    last = length + 1 + (max_off if clip == "WIN" else 0)
    for frame in range(1, last + 1):
        local = float(frame - offset)
        if clip == "IDLE":
            out.append((pose_at(local), pose_at(local - h), pose_at(local + h)))
            continue
        pose = pose_at(min(max(local, 1.0), length + 1.0))
        holding = (local < 1.0 or local > length + 1.0
                   or (local == 1.0 and offset > 0) or (local == length + 1.0 and offset < max_off))
        out.append((pose, pose, pose) if holding else (pose, pose_at(local - h), pose_at(local + h)))
    return out


def _write_target_channels(channelbag, path_prefix, group, frames, channels):
    values, vels, rot_name, rot_n, _mode = channels
    names = (("location", 3), (rot_name, rot_n), ("scale", 3))
    channel = 0
    for prop, count in names:
        for axis in range(count):
            _write_fcurve(channelbag, f"{path_prefix}{prop}", axis, group,
                          frames, values[channel], vels[channel])
            channel += 1


def _remove_conflicting_rot_fcurves(channelbag, active_rot_prop, prefix=""):
    """Remove stale rotation representations; preserve modifiers on the active curves."""
    stale = {f"{prefix}{prop}" for prop in _ROT_PROPS if prop != active_rot_prop}
    for fc in list(channelbag.fcurves):
        if fc.data_path in stale:
            channelbag.fcurves.remove(fc)


def _capture_original(owner):
    """Remember the user's original Action, slot, fake-user state and stable identity once."""
    if _PROP_ORIG in owner:
        return
    ad = owner.animation_data
    action = ad.action if ad is not None else None
    slot = getattr(ad, "action_slot", None) if ad is not None else None
    is_user_action = action is not None and not _is_preview_action(action)
    action_uid = ""
    action_uid_created = False
    if is_user_action and getattr(action, "library", None) is None:
        action_uid = str(action.get(_PROP_ACTION_UID, ""))
        # Action.copy() duplicates custom properties. Never let two distinct source
        # Actions share the restore identity used by _find_original_action().
        if action_uid:
            duplicate_uid = any(
                candidate is not action and
                str(candidate.get(_PROP_ACTION_UID, "")) == action_uid
                for candidate in bpy.data.actions
            )
        else:
            duplicate_uid = False
        if not action_uid or duplicate_uid:
            action_uid = uuid.uuid4().hex
            action[_PROP_ACTION_UID] = action_uid
            action_uid_created = True
    fake_user = bool(action.use_fake_user) if is_user_action else False
    if is_user_action:
        for other in bpy.data.objects:       # another preview already noted the flag before we raised it
            if other != owner and _PROP_ORIG in other and other[_PROP_ORIG].get("action") == action.name:
                fake_user = bool(other[_PROP_ORIG].get("fake_user", False))
                break
    owner[_PROP_ORIG] = {
        "action": action.name if is_user_action else "",
        "slot": slot.name_display if (is_user_action and slot is not None) else "",
        "fake_user": fake_user,
        "action_uid": action_uid,
        "action_uid_created": action_uid_created,
    }
    clips = _owner_clips(owner)
    if clips and _PROP_ORIG_CLIPS not in owner:
        owner[_PROP_ORIG_CLIPS] = clips


def _depth(item):
    depth = 0
    parent = getattr(item, "parent", None)
    while parent is not None:
        depth += 1
        parent = getattr(parent, "parent", None)
    return depth


def _order_entries(entries, order, reverse):
    if order == "NAME":
        key = lambda entry: entry["name"]
    elif order == "HIERARCHY":
        key = lambda entry: (_depth(entry["item"]), entry["name"])
    else:
        key = lambda entry: (entry["world_x"], entry["name"])
    return sorted(entries, key=key, reverse=reverse)


def _timing(settings, count):
    step = settings.cascade_frames if settings.timing == "CASCADE" else 0
    return step, step * max(0, count - 1)


def _anim_args(settings):
    return (settings.win_travel_y, settings.idle_intensity,
            settings.win_intensity, settings.squash_intensity)


def _finish_action(action, style, clip, length, offset, last_frame):
    """Finalize metadata and Action range once, after the staged curves have been written."""
    _setup_action_metadata(action, style, clip, length, offset, last_frame)
    if hasattr(action, "use_frame_range"):
        action.use_frame_range = True
        action.frame_start = 1.0
        action.frame_end = float(last_frame)


def _build_owner_stage(owner, style, clip, name, base, length, channel_plans, offset, targets):
    """Create and fully bake a private Action copy for one clip. Owner data is not modified here."""
    ad = owner.animation_data
    current_slot = getattr(ad, "action_slot", None) if ad is not None else None
    prefer = current_slot.name_display if current_slot is not None else None
    action = _build_staged_action(name, base, base if _is_preview_action(base) else None)
    try:
        slot, channelbag = _ensure_slot_and_channelbag(owner, action, prefer)
        frames = list(range(1, len(channel_plans[0][2][0][0]) + 1))
        for path_prefix, group_name, channels in channel_plans:
            _remove_conflicting_rot_fcurves(channelbag, channels[2], path_prefix)
            _write_target_channels(channelbag, path_prefix, group_name, frames, channels)
        info = _action_info(action)
        _prune_missing_bones(owner, channelbag, info)
        info.update(targets)
        last = max(entry.get("end", frames[-1]) for entry in info.values())
        _finish_action(action, style, clip, length, offset, last)
        action[_PROP_TARGETS] = json.dumps(info, separators=(",", ":"))
        action[_PROP_ACTION_NAME] = name
        return action, slot
    except Exception:
        _remove_staged_action(action)
        raise


def _discard_stages(stages):
    for stage in stages:
        for action, _slot in stage[1].values():
            _remove_staged_action(action)


def _commit_staged_owner(owner, built, show, replaced, rest_updates=None,
                         bone_modes=None, owner_mode=None, object_rest=False):
    """Commit both clips of one owner; return a complete rollback record."""
    ad = owner.animation_data
    old_action = ad.action if ad is not None else None
    old_slot = getattr(ad, "action_slot", None) if ad is not None else None
    record = {
        "owner": owner,
        "old_action": old_action,
        "old_slot": old_slot,
        "old_fake_user": bool(old_action.use_fake_user) if old_action is not None else False,
        "old_owner_mode": getattr(owner, "rotation_mode", None),
        "props": _owner_prop_snapshot(owner),
        "old_modes": [(pb, pb.rotation_mode) for pb, _mode in bone_modes] if bone_modes else [],
        "stages": [action for action, _slot in built.values()],
        "replaced": replaced,
    }
    try:
        _capture_original(owner)
        if rest_updates is not None and object_rest:
            if _PROP_REST not in owner:
                owner[_PROP_REST] = rest_updates
            elif "world_x" not in owner[_PROP_REST]:
                owner[_PROP_REST]["world_x"] = float(rest_updates.get("world_x", 0.0))
        elif rest_updates is not None:
            if _PROP_BONE_REST not in owner:
                owner[_PROP_BONE_REST] = {}
            store = owner[_PROP_BONE_REST]
            for bone_name, rest in rest_updates.items():
                if bone_name not in store:
                    store[bone_name] = rest
                elif "world_x" not in store[bone_name]:
                    store[bone_name]["world_x"] = float(rest.get("world_x", 0.0))
        if owner_mode is not None:
            owner.rotation_mode = owner_mode
        if bone_modes:
            for pose_bone, new_mode in bone_modes:
                pose_bone.rotation_mode = new_mode
        owner[_PROP_CLIPS] = {clip: action for clip, (action, _slot) in built.items()}
        action, slot = built[show]
        _bind_preview_action(owner, action, slot)
        return record
    except Exception:
        _rollback_owner_commit(record)
        raise


def _rollback_owner_commit(record):
    owner = record["owner"]
    old = record["old_action"]
    try:
        ad = owner.animation_data
        if ad is not None and ad.action != old:
            ad.action = old
            if old is not None and record["old_slot"] is not None:
                ad.action_slot = record["old_slot"]
        if old is not None and getattr(old, "library", None) is None:
            old.use_fake_user = record["old_fake_user"]
    except Exception:
        traceback.print_exc()
    try:
        old_owner_mode = record.get("old_owner_mode")
        if old_owner_mode is not None and hasattr(owner, "rotation_mode"):
            owner.rotation_mode = old_owner_mode
        for pose_bone, old_mode in record["old_modes"]:
            pose_bone.rotation_mode = old_mode
        original_snapshot = _as_dict(owner[_PROP_ORIG]) if _PROP_ORIG in owner else None
        _restore_owner_prop_snapshot(owner, record["props"])
        _cleanup_action_restore_uid(original_snapshot)
        owner.update_tag(refresh={"DATA"})
    except Exception:
        traceback.print_exc()


def _finish_committed_stages(records):
    # Release replaced preview datablocks first so their canonical names become available.
    replaced = []
    for record in records:
        for old in record["replaced"]:
            if old not in record["stages"] and old not in replaced:
                replaced.append(old)
    for old in replaced:
        _remove_staged_action(old)

    # Then restore the intended stable names. If a genuine user datablock still owns one,
    # Blender safely keeps a unique suffix rather than renaming or overwriting that datablock.
    for record in records:
        for stage in record["stages"]:
            desired = str(stage.get(_PROP_STAGED_NAME, ""))
            if desired and stage.name != desired and bpy.data.actions.get(desired) is None:
                stage.name = desired
            if _PROP_STAGED_NAME in stage:
                del stage[_PROP_STAGED_NAME]


def _rest_at(clip, offset, lengths):
    """Frame (counting from the first key) at which this target shows its rest pose."""
    return 1 + offset % lengths["IDLE"] if clip == "IDLE" else 1


def _offset_series(cache, style, args, lengths, offset, max_off):
    series = cache.get(offset)
    if series is None:
        series = cache[offset] = {clip: _clip_series(style, args, clip, lengths[clip], offset, max_off)
                                  for clip in _CLIPS}
    return series


def _bake_objects(settings, objs, rest_overrides=None):
    """Evaluate everything, stage an Idle and a Win Action per object, then commit all or nothing."""
    style = settings.preview_style
    args = _anim_args(settings)
    lengths = {"IDLE": settings.idle_frames, "WIN": settings.win_frames}
    overrides = rest_overrides or {}
    entries = []
    seen = set()
    uid_index = _build_owner_uid_index()
    _require_editable(ob for ob in objs if ob is not None)
    for ob in objs:
        if ob is None or ob.library is not None:
            continue
        uid = _ensure_owner_uid(ob, uid_index)
        if uid in seen:
            continue
        seen.add(uid)
        world_x = float(ob.matrix_world.translation.x)
        override = overrides.get((ob.session_uid, ""))
        rest = (dict(override) if override is not None else
                _as_dict(ob[_PROP_REST]) if _PROP_REST in ob else
                _resolve_rest(ob, ob, "", "", world_x))
        rest.setdefault("world_x", world_x)
        entries.append({"item": ob, "name": ob.name, "uid": uid, "world_x": rest["world_x"], "rest": rest})
    ordered = _order_entries(entries, settings.cascade_order, settings.cascade_reverse)
    if not ordered:
        return 0, 0

    step, max_off = _timing(settings, len(ordered))
    cache = {}
    plans = []
    for index, entry in enumerate(ordered):              # pure evaluation: nothing in bpy.data changes
        offset = index * step
        series = _offset_series(cache, style, args, lengths, offset, max_off)
        plans.append((entry, offset, _compute_clips("OBJECT", entry["rest"], style, series)))

    stages = []                                          # private Action copies
    try:
        for entry, offset, clips in plans:
            ob = entry["item"]
            bases, replaced = _clip_sources(ob)
            built = {}
            stages.append((entry, built, replaced, clips))
            for clip in _CLIPS:
                channels = clips[clip]
                info = {"": {"offset": offset, "rest_at": _rest_at(clip, offset, lengths), "style": style,
                             "end": len(channels[0][0]), "space": entry["rest"].get("space"),
                             "parent": ob.parent.name if ob.parent else ""}}
                built[clip] = _build_owner_stage(
                    ob, style, clip, f"Anim_{style}_{ob.name}_{clip.title()}", bases[clip], lengths[clip],
                    [("", _OBJECT_GROUP, channels)], offset, info)
    except Exception:
        _discard_stages(stages)
        raise

    committed = []                                       # all owners or none
    try:
        for entry, built, replaced, clips in stages:
            committed.append(_commit_staged_owner(
                entry["item"], built, settings.clip, replaced,
                rest_updates=entry["rest"], owner_mode=clips["IDLE"][4], object_rest=True))
    except Exception:
        for record in reversed(committed):
            _rollback_owner_commit(record)
        _discard_stages(stages)
        raise

    _finish_committed_stages(committed)
    _mark_dirty(settings, [entry["item"] for entry, _built, _replaced, _clips in stages])
    return len(ordered), max_off


def _retimed_bones(arm, baking, args, lengths, max_off):
    """Bones animated earlier with another Idle length, re-baked with their own style and delay so the
    armature's single Idle Action still loops as one."""
    base = _clip_sources(arm)[0]["IDLE"]
    if base is None or not base.get("is_slot_symbol"):
        return []
    stored = _as_dict(arm[_PROP_BONE_REST]) if _PROP_BONE_REST in arm else {}
    plans = []
    for name, record in _action_info(base).items():
        pb = arm.pose.bones.get(name) if name else None
        style = record.get("style", base.get("style_name"))
        if (pb is None or name in baking or style not in IDLE_STYLES
                or record.get("end") == lengths["IDLE"] + 1):
            continue
        rest = stored.get(name) or _resolve_rest(arm, pb, name, _bone_prefix(name),
                                                 float((arm.matrix_world @ pb.head).x))
        offset = int(record.get("offset", 0))
        series = _offset_series({}, style, args, lengths, offset, max(max_off, offset))
        plans.append(({"bone_name": name, "item": pb, "rest": rest, "style": style}, offset,
                      _compute_clips("BONE", rest, style, series)))
    return plans


def _bake_bones(settings, pairs, rest_overrides=None):
    """Like _bake_objects for pose bones: one Idle and one Win Action per armature."""
    style = settings.preview_style
    args = _anim_args(settings)
    lengths = {"IDLE": settings.idle_frames, "WIN": settings.win_frames}
    overrides = rest_overrides or {}
    entries = []
    seen = set()
    uid_index = _build_owner_uid_index()
    _require_editable(arm for arm, _bone in pairs if arm is not None)
    for arm, bone_name in pairs:
        if arm is None or arm.type != "ARMATURE" or arm.library is not None:
            continue
        pb = arm.pose.bones.get(bone_name)
        if pb is None:
            continue
        owner_uid = _ensure_owner_uid(arm, uid_index)
        if (owner_uid, bone_name) in seen:
            continue
        seen.add((owner_uid, bone_name))
        world_x = float((arm.matrix_world @ pb.head).x)
        stored = _as_dict(arm[_PROP_BONE_REST]) if _PROP_BONE_REST in arm else {}
        override = overrides.get((arm.session_uid, bone_name))
        rest = (dict(override) if override is not None else
                stored[bone_name] if bone_name in stored else
                _resolve_rest(arm, pb, bone_name, _bone_prefix(bone_name), world_x))
        rest.setdefault("world_x", world_x)
        entries.append({"arm": arm, "item": pb, "bone_name": bone_name, "name": f"{arm.name}:{bone_name}",
                        "world_x": rest["world_x"], "rest": rest})
    ordered = _order_entries(entries, settings.cascade_order, settings.cascade_reverse)
    if not ordered:
        return 0, 0

    step, max_off = _timing(settings, len(ordered))
    cache = {}
    by_arm = {}
    for index, entry in enumerate(ordered):
        offset = index * step
        series = _offset_series(cache, style, args, lengths, offset, max_off)
        by_arm.setdefault(entry["arm"], []).append(
            (entry, offset, _compute_clips("BONE", entry["rest"], style, series)))

    for arm, plans in by_arm.items():
        plans.extend(_retimed_bones(arm, {entry["bone_name"] for entry, _o, _c in plans}, args, lengths, max_off))

    stages = []
    try:
        for arm, plans in by_arm.items():
            bases, replaced = _clip_sources(arm)
            built = {}
            stages.append((arm, built, replaced, plans))
            for clip in _CLIPS:
                channel_plans, targets = [], {}
                for entry, offset, clips in plans:
                    name = entry["bone_name"]
                    channel_plans.append((_bone_prefix(name), name, clips[clip]))
                    targets[name] = {"offset": offset, "rest_at": _rest_at(clip, offset, lengths),
                                     "style": entry.get("style", style),
                                     "end": len(clips[clip][0][0])}
                built[clip] = _build_owner_stage(
                    arm, style, clip, f"Anim_{style}_{arm.name}_Bones_{clip.title()}",
                    bases[clip], lengths[clip], channel_plans, 0, targets)
    except Exception:
        _discard_stages(stages)
        raise

    committed = []
    try:
        for arm, built, replaced, plans in stages:
            committed.append(_commit_staged_owner(
                arm, built, settings.clip, replaced,
                rest_updates={entry["bone_name"]: entry["rest"] for entry, _o, _c in plans},
                bone_modes=[(entry["item"], clips["IDLE"][4]) for entry, _o, clips in plans]))
    except Exception:
        for record in reversed(committed):
            _rollback_owner_commit(record)
        _discard_stages(stages)
        raise

    _finish_committed_stages(committed)
    _mark_dirty(settings, [stage[0] for stage in stages])
    return len(ordered), max_off


def _selected_pose_bones(context):
    """Return (armature object, bone name) pairs from all selected Pose Mode armatures."""
    if getattr(context, "mode", "") != "POSE":
        return []
    selected = getattr(context, "selected_pose_bones", None)
    if selected is None:
        selected = getattr(context, "selected_pose_bones_from_active_object", None) or []
    candidate_arms = list(getattr(context, "objects_in_mode", []) or [])
    if not candidate_arms:
        candidate_arms = list(getattr(context, "selected_objects", []) or [])
    pairs = []
    seen = set()
    for pose_bone in selected:
        arm = getattr(pose_bone, "id_data", None)
        if getattr(arm, "type", None) != "ARMATURE":
            arm = next((candidate for candidate in candidate_arms
                        if candidate.type == "ARMATURE" and
                        candidate.pose.bones.get(pose_bone.name) == pose_bone), None)
        if arm is None or getattr(arm, "type", None) != "ARMATURE" or arm.library is not None:
            continue
        key = (arm.as_pointer(), pose_bone.name)
        if key not in seen:
            seen.add(key)
            pairs.append((arm, pose_bone.name))
    return pairs


def _selected_targets(context, settings):
    if settings.target_mode == "OBJECTS":
        objects = [ob for ob in context.selected_objects if ob.library is None]
        uid_index = _build_owner_uid_index()
        return {"kind": "OBJECT", "items": [
            {"uid": _ensure_owner_uid(ob, uid_index), "name": ob.name} for ob in objects]} if objects else None
    if settings.target_mode == "BONES":
        pairs = _selected_pose_bones(context)
        if not pairs:
            return None
        uid_index = _build_owner_uid_index()
        return {"kind": "BONE", "items": [
            {"uid": _ensure_owner_uid(arm, uid_index), "arm": arm.name, "bone": bone_name}
            for arm, bone_name in pairs]}
    return None


def _store_targets(settings, target):
    settings.target_ids = json.dumps(target, separators=(",", ":"))


def _load_targets(settings):
    if not settings.target_ids:
        return None
    raw = settings.target_ids
    try:
        data = json.loads(raw)
    except Exception:
        # Upgrade legacy v11.0 newline-based target storage.
        lines = raw.splitlines()
        if not lines:
            return None
        kind, names = lines[0], lines[1:]
        if kind == "OBJECT":
            objects = [bpy.data.objects.get(name) for name in names]
            objects = [ob for ob in objects if ob is not None]
            return ("OBJECT", objects) if objects else None
        if kind == "BONE" and names:
            arm = bpy.data.objects.get(names[0])
            if arm is not None and arm.type == "ARMATURE":
                return ("BONE", [(arm, name) for name in names[1:] if name in arm.pose.bones])
        return None

    kind = data.get("kind")
    uid_index = _build_owner_uid_index()
    if kind == "OBJECT":
        objects = []
        for entry in data.get("items", []):
            ob = (_find_owner_by_uid(entry.get("uid", ""), uid_index,
                                     preferred_name=entry.get("name", ""))
                  or bpy.data.objects.get(entry.get("name", "")))
            if ob is not None and ob.library is None:
                objects.append(ob)
        return ("OBJECT", objects) if objects else None
    if kind == "BONE":
        pairs = []
        for entry in data.get("items", []):
            arm = (_find_owner_by_uid(entry.get("uid") or entry.get("arm_uid", ""), uid_index,
                                      preferred_name=entry.get("arm", ""))
                   or bpy.data.objects.get(entry.get("arm", "")))
            bone_name = entry.get("bone", "")
            if arm is not None and arm.type == "ARMATURE" and bone_name in arm.pose.bones:
                pairs.append((arm, bone_name))
        return ("BONE", pairs) if pairs else None
    return None


def _get_dirty_uids(settings):
    raw = getattr(settings, "dirty_targets", "")
    if not raw:
        return set()
    try:
        value = json.loads(raw)
        if isinstance(value, list):
            return {str(uid) for uid in value if uid}
    except Exception:
        pass
    # Legacy name-based tracking.
    result = set()
    uid_index = _build_owner_uid_index()
    for name in raw.splitlines():
        ob = bpy.data.objects.get(name)
        if ob is not None:
            result.add(_ensure_owner_uid(ob, uid_index))
    return result


def _set_dirty_uids(settings, uids):
    settings.dirty_targets = json.dumps(sorted(set(uids)), separators=(",", ":"))


def _mark_dirty(settings, owners):
    dirty = _get_dirty_uids(settings)
    uid_index = _build_owner_uid_index()
    dirty.update(_ensure_owner_uid(owner, uid_index) for owner in owners)
    _set_dirty_uids(settings, dirty)


def _unmark_dirty(settings, owners):
    dirty = _get_dirty_uids(settings)
    for owner in owners:
        uid = str(owner.get(_PROP_UID, ""))
        if uid:
            dirty.discard(uid)
    _set_dirty_uids(settings, dirty)


def _touched_owners(context, settings):
    """Every object a Preview or Apply may write to."""
    owners = {ob for ob in bpy.data.objects
              if _PROP_ORIG in ob or _PROP_REST in ob or _PROP_BONE_REST in ob}
    owners.update(context.selected_objects)
    owners.update(arm for arm, _bone in _selected_pose_bones(context))
    loaded = _load_targets(settings)
    if loaded is not None:
        owners.update(loaded[1] if loaded[0] == "OBJECT" else [arm for arm, _bone in loaded[1]])
    return [ob for ob in owners if ob is not None and ob.library is None]


class _Transaction:
    """Snapshot of everything Preview / Apply can change, so they finish completely or not at all.

    With hold=True the preview Actions about to be replaced are renamed and protected until the new
    preview is fully in place, so a failed Preview brings the old one back untouched.
    """

    KEYS = (_PROP_REST, _PROP_BONE_REST, _PROP_ORIG, _PROP_CLIPS, _PROP_ORIG_CLIPS,
            _PROP_UID, _PROP_OWNER_NAME)

    def __init__(self, context, settings, hold):
        self.context, self.settings, self.scene = context, settings, context.scene
        self.scene_state = _scene_state(self.scene)
        self.scene_prop = self.scene.get(_PROP_SCENE_ORIG)
        self.setting_values = (settings.target_ids, settings.dirty_targets, settings.extra_frames,
                               settings.status)
        self.actions = [(a, a.name, a.use_fake_user, "is_slot_symbol_applied" in a, a.get(_PROP_ACTION_UID))
                        for a in bpy.data.actions]
        self.known = {a.session_uid for a in bpy.data.actions}
        self.owners = [self._owner_state(owner) for owner in _touched_owners(context, settings)]
        self.held = []
        if hold:
            for state in self.owners:
                for action in [state["action"], *_owner_clips(state["owner"]).values()]:
                    if _is_preview_action(action) and action not in self.held:
                        self.held.append(action)
            for action in self.held:
                action.name = f"_slotsym_hold_{action.session_uid}"
                action.use_fake_user = True

    def _owner_state(self, owner):
        ad = owner.animation_data
        props = {key: _as_dict(owner[key]) if key in owner else None for key in self.KEYS}
        for key in (_PROP_CLIPS, _PROP_ORIG_CLIPS):
            if props[key] is not None:
                props[key] = {c: a for c, a in props[key].items() if a is not None} or None
        holders = [owner, *owner.pose.bones] if owner.type == "ARMATURE" else [owner]
        return {
            "owner": owner,
            "action": ad.action if ad else None,
            "slot": getattr(ad, "action_slot", None) if ad else None,
            "props": props,
            "transforms": [(holder, _read_rest(holder)) for holder in holders],
        }

    def rollback(self, keep_status=False):
        for state in self.owners:                       # bindings and properties first
            owner = state["owner"]
            try:
                ad = owner.animation_data
                if ad is None and state["action"] is not None:
                    ad = owner.animation_data_create()
                if ad is not None and ad.action != state["action"]:
                    ad.action = state["action"]
                if (ad is not None and state["action"] is not None and state["slot"] is not None
                        and ad.action_slot != state["slot"]):
                    ad.action_slot = state["slot"]
                _restore_owner_prop_snapshot(owner, state["props"])
            except Exception:
                traceback.print_exc()
        for action in [a for a in bpy.data.actions if a.session_uid not in self.known]:
            bpy.data.actions.remove(action)             # anything the attempt created
        for action, name, fake, applied, uid in self.actions:
            try:
                if action.library is not None:
                    continue                            # linked data is read-only and was never changed
                if action.name != name:
                    action.name = name
                action.use_fake_user = fake
                if applied:
                    action["is_slot_symbol_applied"] = True
                elif "is_slot_symbol_applied" in action:
                    del action["is_slot_symbol_applied"]
                if uid is not None:
                    action[_PROP_ACTION_UID] = uid
                elif _PROP_ACTION_UID in action:
                    del action[_PROP_ACTION_UID]
            except Exception:
                traceback.print_exc()

        settings = self.settings
        settings.target_ids, settings.dirty_targets, settings.extra_frames = self.setting_values[:3]
        if not keep_status:
            settings.status = self.setting_values[3]
        _apply_scene_state(self.scene, self.scene_state)
        if self.scene_prop is not None:
            self.scene[_PROP_SCENE_ORIG] = self.scene_prop
        elif _PROP_SCENE_ORIG in self.scene:
            del self.scene[_PROP_SCENE_ORIG]
        for state in self.owners:
            for holder, transform in state["transforms"]:
                try:
                    _apply_rest(holder, transform)
                except Exception:
                    traceback.print_exc()
        self.context.view_layer.update()

    def commit(self):
        """Drop the held preview Actions that nothing uses any more."""
        names = {action: name for action, name, *_rest in self.actions}
        for action in self.held:
            try:
                action.use_fake_user = False
                if action.users == 0:
                    bpy.data.actions.remove(action)
                else:
                    name = names[action]
                    action.name = name if bpy.data.actions.get(name) is None else f"{name}_old"
            except Exception:
                traceback.print_exc()


def _tracked_elsewhere(owner, scene):
    """True when another scene also has an un-applied preview on this same object."""
    uid = str(owner.get(_PROP_UID, ""))
    return bool(uid) and any(
        other != scene and other.objects.get(owner.name) == owner
        and uid in _get_dirty_uids(other.slot_symbol_settings)
        for other in bpy.data.scenes)


def _tracked_owners(settings):
    dirty = _get_dirty_uids(settings)
    return [ob for ob in bpy.data.objects if _PROP_ORIG in ob and str(ob.get(_PROP_UID, "")) in dirty]


def _drop_targets(settings, uids):
    try:
        data = json.loads(settings.target_ids)
        items = [i for i in data["items"] if str(i.get("uid") or i.get("arm_uid", "")) not in uids]
    except (ValueError, KeyError, TypeError, AttributeError):
        settings.target_ids = ""
        return
    settings.target_ids = json.dumps({**data, "items": items}, separators=(",", ":")) if items else ""


def _release_elsewhere(owners, scene):
    """Objects can be shared by scenes but preview tracking is per scene. Once this scene has
    previewed, applied or restored an object, other scenes stop tracking it (and get their own
    timeline back when nothing of theirs is left in preview)."""
    try:
        for other in bpy.data.scenes:
            if other == scene or other.library is not None:
                continue
            settings = other.slot_symbol_settings
            dirty = _get_dirty_uids(settings)
            shared = {str(o.get(_PROP_UID, "")) for o in owners if other.objects.get(o.name) == o} & dirty
            if not shared:
                continue
            _set_dirty_uids(settings, dirty - shared)
            _drop_targets(settings, shared)
            if not dirty - shared:
                _restore_scene_original(other)
                settings.extra_frames = 0
            settings.status = f"Preview taken over by scene '{scene.name}'"
    except Exception:
        traceback.print_exc()          # tidying only: the operation itself has succeeded


def _restore_previews(context, settings):
    """Restore as one step: if anything fails, every preview stays exactly as it was."""
    _sync_all_bones()
    previewed = [ob for ob in bpy.data.objects if _PROP_ORIG in ob]
    transaction = _Transaction(context, settings, hold=True)
    try:
        restored = _restore_all(context, settings)
    except Exception:
        transaction.rollback()
        raise
    transaction.commit()
    _release_elsewhere([ob for ob in previewed if _PROP_ORIG not in ob], context.scene)
    return restored


def _preview_direct(context, settings, fresh):
    """Preview the selected or remembered targets. All or nothing: a failed or empty Preview leaves
    the scene, the targets and any earlier un-applied preview exactly as they were."""
    _sync_all_bones()
    transaction = _Transaction(context, settings, hold=True)
    try:
        done = _preview_targets(context, settings, fresh)
    except Exception:
        transaction.rollback()
        raise
    if done:
        transaction.commit()
        _release_elsewhere(_tracked_owners(settings), context.scene)
        _sync_all_bones(tag=True)
    else:
        transaction.rollback(keep_status=True)
    return done


def _preview_targets(context, settings, fresh):
    """The body of one Preview; _preview_direct rolls it back if anything goes wrong."""
    scene = context.scene
    copies = []
    if fresh:
        copies = _copy_rests(context)        # before ids are reassigned or anything is re-evaluated
        for owner, key, rest in copies:
            if _PROP_ORIG in owner:          # duplicated during a preview: restore it where it is now
                _store_rest(owner, key, rest)
        _require_editable(context.selected_objects if settings.target_mode == "OBJECTS"
                          else [arm for arm, _bone in _selected_pose_bones(context)])
        # Validate first: clicking Preview with an empty selection must not erase a valid preview.
        target = _selected_targets(context, settings)
        if target is None:
            settings.status = ("Select one or more objects first" if settings.target_mode == "OBJECTS"
                               else "Enter Pose Mode and select bones first")
            return False
        if _get_dirty_uids(settings) or settings.target_ids:
            _restore_all(context, settings)
        _store_targets(settings, target)

    loaded = _load_targets(settings)
    if loaded is None:
        settings.status = "Targets not found - press Preview again"
        settings.target_ids = ""
        return False

    if fresh:        # an object still previewed by another scene starts again from its original
        owners = set(loaded[1]) if loaded[0] == "OBJECT" else {arm for arm, _bone in loaded[1]}
        discarded = []
        for owner in owners:
            if _PROP_ORIG in owner and _tracked_elsewhere(owner, scene):
                _restore_owner(owner, discarded)
        for action in discarded:
            _remove_staged_action(action)

    overrides = {(owner.session_uid, key): rest for owner, key, rest in copies}
    bake = _bake_objects if loaded[0] == "OBJECT" else _bake_bones
    count, max_off = bake(settings, loaded[1], overrides)
    if count == 0:
        settings.status = "No valid targets"
        return False

    if loaded[0] == "OBJECT":
        owners = list(loaded[1])
        _store_targets(settings, {"kind": "OBJECT", "items": [
            {"uid": _ensure_owner_uid(ob), "name": ob.name} for ob in owners]})
        noun = "object" if count == 1 else "objects"
    else:
        owners = []
        for arm, _bone in loaded[1]:
            if arm not in owners:
                owners.append(arm)
        _store_targets(settings, {"kind": "BONE", "items": [
            {"uid": _ensure_owner_uid(arm), "arm": arm.name, "bone": bone_name}
            for arm, bone_name in loaded[1]]})
        noun = "bone" if count == 1 else "bones"
    settings.extra_frames = max_off

    # Scene timing is touched only after a successful bake; Restore puts it back.
    _capture_scene_original(scene)
    _set_timeline(scene, [ob.animation_data.action for ob in owners
                          if ob.animation_data and ob.animation_data.action], settings.clip)
    _refresh_view(context, scene)
    delay = f" · cascade +{max_off}f" if max_off else ""
    settings.status = f"Previewing {settings.preview_style} ({settings.clip.title()}) on {count} {noun}{delay}"
    return True


def _replace_superseded(action):
    """Re-applying a style takes over the older, now unused, Action of the same style and clip."""
    name = str(action.get(_PROP_ACTION_NAME, ""))
    old = bpy.data.actions.get(name) if name else None
    if old is None or old == action or old.library is not None:
        return
    if not old.get("is_slot_symbol_applied") or old.get("style_name") != action.get("style_name"):
        return
    if old.users - int(old.use_fake_user) > 0:
        return                                   # still used by another object or an NLA strip
    if any(_PROP_ORIG in ob and ob[_PROP_ORIG].get("action") == name for ob in bpy.data.objects):
        return                                   # another preview still needs it for Restore
    bpy.data.actions.remove(old)
    action.name = name


def _apply_targets(context, settings, loaded):
    """Flag both clips of every previewed owner as applied and drop the preview bookkeeping."""
    if loaded[0] == "OBJECT":
        owners = list(loaded[1])
    else:
        owners_by_uid = {}
        uid_index = _build_owner_uid_index()
        for arm, _bone in loaded[1]:
            owners_by_uid[_ensure_owner_uid(arm, uid_index)] = arm
        owners = list(owners_by_uid.values())
    owners = [owner for owner in owners if _PROP_ORIG in owner]
    count = len(owners) if loaded[0] == "OBJECT" else sum(arm in owners for arm, _bone in loaded[1])
    if not owners:                                 # tracking with nothing left to apply
        settings.target_ids = ""
        _set_dirty_uids(settings, set())
        return [], 0
    applied = []
    for owner in owners:
        ad = owner.animation_data
        active = ad.action if ad is not None else None
        mine = [a for a in _owner_clips(owner).values() if _is_preview_action(a)]
        if _is_preview_action(active) and active not in mine:
            mine.append(active)
        for action in mine:
            action["is_slot_symbol_applied"] = True
            action.use_fake_user = True          # both clips must survive saving the file
            if action not in applied:
                applied.append(action)
        original = _as_dict(owner[_PROP_ORIG]) if _PROP_ORIG in owner else None
        replaced = _find_original_action(original)
        if original is not None:
            _restore_original_fake_user(owner, original)
        for key in (_PROP_REST, _PROP_BONE_REST, _PROP_ORIG, _PROP_ORIG_CLIPS):
            if key in owner:
                del owner[key]
        _cleanup_action_restore_uid(original)
        if (replaced is not None and replaced not in mine and replaced.library is None
                and not replaced.get("is_slot_symbol")):
            replaced.use_fake_user = True        # the user's own animation must survive Apply + Save
    _unmark_dirty(settings, owners)
    settings.target_ids = ""
    if not _get_dirty_uids(settings):
        if _PROP_SCENE_ORIG in context.scene:
            del context.scene[_PROP_SCENE_ORIG]
    settings.extra_frames = 0
    context.scene.use_preview_range = False        # also clears one left on by v11.4 previews
    return applied, count


def _adopt_duplicates(context, settings):
    """Objects duplicated during a preview join it (like Restore treats them): each is re-baked at
    its own place, so Apply leaves no half-previewed copy behind."""
    loaded = _load_targets(settings)
    if loaded is None:
        return
    targets = set(loaded[1]) if loaded[0] == "OBJECT" else {arm for arm, _bone in loaded[1]}
    extra = [ob for ob in context.scene.objects
             if _PROP_ORIG in ob and ob not in targets and ob.library is None
             and not _tracked_elsewhere(ob, context.scene)]
    if not extra:
        return
    for owner, key, rest in _copy_rests(context):     # before anything re-evaluates the moved copies
        if owner in extra:
            _store_rest(owner, key, rest)
    uid_index = _build_owner_uid_index()
    if loaded[0] == "OBJECT":
        items = [(ob, "") for ob in loaded[1]] + [(ob, "") for ob in extra if _PROP_REST in ob]
        _store_targets(settings, {"kind": "OBJECT", "items": [
            {"uid": _ensure_owner_uid(ob, uid_index), "name": ob.name} for ob, _key in items]})
    else:
        items = list(loaded[1]) + [(ob, name) for ob in extra if _PROP_BONE_REST in ob
                                   for name in ob[_PROP_BONE_REST].keys() if name in ob.pose.bones]
        _store_targets(settings, {"kind": "BONE", "items": [
            {"uid": _ensure_owner_uid(arm, uid_index), "arm": arm.name, "bone": bone}
            for arm, bone in items]})
    _mark_dirty(settings, [owner for owner, _key in items])
    _preview_direct(context, settings, fresh=False)


def _finalize_targets(context, settings):
    """Apply commits both clips on every previewed owner: all of them, or none."""
    _sync_all_bones()
    _adopt_duplicates(context, settings)
    loaded = _load_targets(settings)
    if loaded is None:
        settings.target_ids = ""
        return 0
    previewed = [ob for ob in bpy.data.objects if _PROP_ORIG in ob]
    transaction = _Transaction(context, settings, hold=False)
    try:
        applied, count = _apply_targets(context, settings, loaded)
    except Exception:
        transaction.rollback()
        raise
    for action in applied:                   # tidying only: Apply has already succeeded
        try:
            _replace_superseded(action)
        except Exception:
            traceback.print_exc()
    _release_elsewhere([ob for ob in previewed if _PROP_ORIG not in ob], context.scene)
    return count


def _restore_owner(owner, discarded):
    """Put one previewed owner back to its original Action and pose. Preview Actions it releases are
    added to `discarded`. Returns False when the owner has no preview."""
    has_obj = _PROP_REST in owner
    has_bones = _PROP_BONE_REST in owner
    has_orig = _PROP_ORIG in owner
    if not (has_obj or has_bones or has_orig):
        return False

    ad = owner.animation_data
    current_action = ad.action if ad is not None else None
    current_is_ours = _is_preview_action(current_action)
    previews = [a for a in _owner_clips(owner).values() if _is_preview_action(a)]
    if current_is_ours:
        previews.append(current_action)
    original = _as_dict(owner[_PROP_ORIG]) if has_orig else {}
    original_action = _find_original_action(original)
    if current_is_ours and ad is not None:
        ad.action = original_action
        if original_action is not None:
            original_slot_name = original.get("slot", "")
            if original_slot_name:
                original_slot = next((slot for slot in original_action.slots
                                      if slot.name_display == original_slot_name), None)
                if original_slot is not None:
                    ad.action_slot = original_slot
    if original_action is not None:
        _restore_original_fake_user(owner, original)
    if has_orig:                             # the clips the owner had before this preview
        clips = _as_dict(owner[_PROP_ORIG_CLIPS]) if _PROP_ORIG_CLIPS in owner else {}
        clips = {clip: action for clip, action in clips.items() if action is not None}
        if clips:
            owner[_PROP_CLIPS] = clips
        elif _PROP_CLIPS in owner:
            del owner[_PROP_CLIPS]

    if has_obj:
        _apply_rest(owner, _as_dict(owner[_PROP_REST]))
    if has_bones and owner.type == "ARMATURE":
        for bone_name, rest in _as_dict(owner[_PROP_BONE_REST]).items():
            pose_bone = owner.pose.bones.get(bone_name)
            if pose_bone is not None:
                _apply_rest(pose_bone, _as_dict(rest))

    original_snapshot = original if has_orig else None
    for key in (_PROP_REST, _PROP_BONE_REST, _PROP_ORIG, _PROP_ORIG_CLIPS):
        if key in owner:
            del owner[key]
    _cleanup_action_restore_uid(original_snapshot)
    for action in previews:
        if action != original_action and action not in discarded:
            discarded.append(action)
    owner.update_tag(refresh={"DATA"})
    return True


def _restore_all(context, settings):
    """Restore only owners touched by un-applied previews; Applied owners remain untouched."""
    for owner, key, rest in _copy_rests(context):
        if _PROP_ORIG in owner:
            _store_rest(owner, key, rest)
    candidate_uids = _get_dirty_uids(settings)
    uid_index = _build_owner_uid_index()
    loaded = _load_targets(settings)
    if loaded is not None:
        if loaded[0] == "OBJECT":
            candidate_uids.update(_ensure_owner_uid(ob, uid_index) for ob in loaded[1])
        else:
            candidate_uids.update(_ensure_owner_uid(arm, uid_index) for arm, _bone in loaded[1])

    owners = [_find_owner_by_uid(uid, uid_index) for uid in sorted(candidate_uids)]
    owners += [ob for ob in context.scene.objects           # duplicates made during this preview
               if _PROP_ORIG in ob and not _tracked_elsewhere(ob, context.scene)]
    restored = 0
    seen = set()
    discarded = []
    for owner in owners:
        if owner is None or owner.library is not None or owner in seen:
            continue
        seen.add(owner)
        restored += _restore_owner(owner, discarded)

    for action in discarded:                     # after every owner has let go of them
        _remove_staged_action(action)
    settings.target_ids = ""
    settings.extra_frames = 0
    _set_dirty_uids(settings, set())
    _restore_scene_original(context.scene)
    _refresh_view(context, context.scene)
    return restored


# ---------------------------------------------------------------------------
# Scene helpers
# ---------------------------------------------------------------------------
def _refresh_view(context, scene):
    if context is not None and getattr(context, "view_layer", None):
        context.view_layer.update()
    playing = bool(context and getattr(context, "screen", None) and context.screen.is_animation_playing)
    if not playing and scene is not None:
        scene.frame_set(scene.frame_current)


# ---------------------------------------------------------------------------
# Property callbacks
# ---------------------------------------------------------------------------
def _run_guarded(fn):
    global _IS_LIVE_UPDATING
    if _IS_LIVE_UPDATING:
        return
    _IS_LIVE_UPDATING = True
    try:
        fn()
    finally:
        _IS_LIVE_UPDATING = False


def _on_mode_changed(self, context):
    status = "Ready"
    try:
        if context and context.scene and (_get_dirty_uids(self) or self.target_ids):
            if _restore_previews(context, self):
                status = "Preview restored (target changed)"
        self.target_ids = ""
    except Exception as exc:
        traceback.print_exc()
        status = f"ERROR: {exc}"       # rolled back: the preview and its Restore button stay
    self.status = status


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
def _reporting_errors(settings, task):
    def run():
        try:
            task()
        except Exception as exc:
            traceback.print_exc()
            settings.status = f"ERROR: {exc}"
    _run_guarded(run)


def _on_setting_changed(self, context):
    """Style, frames, timing and sliders all update the running preview."""
    if self.target_ids:
        _reporting_errors(self, lambda: _preview_direct(context, self, fresh=False))


def _on_clip_changed(self, context):
    def show():
        try:
            if _show_clip(context, self):
                self.status = f"Showing the {self.clip.title()} clip"
        except Exception:
            self.clip = "IDLE" if self.clip == "WIN" else "WIN"    # nothing switched: keep the toggle true
            raise
    _reporting_errors(self, show)


class SlotSymbolSettings(PropertyGroup):
    target_mode: EnumProperty(
        name="Target", description="What gets animated",
        items=(
            ("OBJECTS", "Objects", "Animate the selected objects", "OBJECT_DATA", 0),
            ("BONES", "Bones", "Animate the selected pose bones (Pose Mode)", "BONE_DATA", 1),
        ),
        default="OBJECTS", update=_on_mode_changed,
    )
    preview_style: EnumProperty(
        name="Style", description="Animation style", items=_STYLE_ENUM_ITEMS,
        default="CoinFlip", update=_on_setting_changed,
    )
    clip: EnumProperty(
        name="Clip", description="Which of the two Actions the targets show",
        items=(
            ("IDLE", "Idle", "The looping Idle Action"),
            ("WIN", "Win", "The one-shot Win Action"),
        ),
        default="IDLE", update=_on_clip_changed,
    )
    idle_frames: IntProperty(
        name="Idle Frames", description="Frames in one Idle loop; the motion speeds up or slows down to fit",
        default=IDLE_PERIOD, min=MIN_IDLE_FRAMES, max=1000, soft_max=200, update=_on_setting_changed,
    )
    win_frames: IntProperty(
        name="Win Frames",
        description="Frames of the Win (cascade delays come on top); the motion speeds up or slows down to fit",
        default=WIN_DURATION, min=MIN_WIN_FRAMES, max=2000, soft_max=300, update=_on_setting_changed,
    )
    timing: EnumProperty(
        name="Timing", description="How several targets are timed",
        items=(
            ("SYNC", "Sync", "All targets play at the same time"),
            ("CASCADE", "Cascade", "Each target starts a few frames after the previous one"),
        ),
        default="SYNC", update=_on_setting_changed,
    )
    cascade_frames: IntProperty(
        name="Delay", description="Frames between neighbouring targets",
        default=4, min=1, max=60, soft_max=20, update=_on_setting_changed,
    )
    cascade_order: EnumProperty(
        name="Order", description="Which target starts first",
        items=(
            ("LEFT_RIGHT", "Left to Right", "By world X position"),
            ("NAME", "Name", "Alphabetical"),
            ("HIERARCHY", "Hierarchy", "Parents before children"),
        ),
        default="LEFT_RIGHT", update=_on_setting_changed,
    )
    cascade_reverse: BoolProperty(
        name="Reverse", description="Start from the last target instead of the first",
        default=False, update=_on_setting_changed,
    )
    win_travel_y: FloatProperty(
        name="Pop Distance", description="How far the symbol pops toward the camera on a win",
        default=0.80, min=0.01, max=5.0, soft_max=2.0, unit="LENGTH", update=_on_setting_changed,
    )
    idle_intensity: FloatProperty(
        name="Idle Strength", description="Idle motion strength",
        default=1.0, min=0.1, max=5.0, soft_max=2.5, update=_on_setting_changed,
    )
    win_intensity: FloatProperty(
        name="Win Strength", description="Motion strength while celebrating",
        default=1.3, min=0.1, max=5.0, soft_max=2.5, update=_on_setting_changed,
    )
    squash_intensity: FloatProperty(
        name="Juice", description="Squash & stretch (0 = rigid, 1 = balanced, 2+ = cartoony)",
        default=1.0, min=0.0, max=3.0, soft_max=2.5, update=_on_setting_changed,
    )
    target_ids: StringProperty(default="", options={"HIDDEN"})
    dirty_targets: StringProperty(default="", options={"HIDDEN"})
    extra_frames: IntProperty(default=0, options={"HIDDEN"})
    status: StringProperty(default="Ready")


# ---------------------------------------------------------------------------
# Operators
# ---------------------------------------------------------------------------
class SLOTSYMBOL_OT_preview(Operator):
    bl_idname = "slotsymbol.preview"
    bl_label = "Preview"
    bl_description = "Bake the selected style onto the current targets and show it (Restore undoes it)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        try:
            if not _preview_direct(context, settings, fresh=True):
                self.report({"WARNING"}, settings.status)
                return {"CANCELLED"}
        except Exception as exc:
            traceback.print_exc()
            settings.status = f"ERROR: {exc}"
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


class SLOTSYMBOL_OT_apply(Operator):
    bl_idname = "slotsymbol.apply"
    bl_label = "Apply"
    bl_description = "Save the preview as an Idle and a Win Action on every target (Restore no longer undoes it)"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        settings = getattr(context.scene, "slot_symbol_settings", None) if context.scene else None
        return bool(settings)

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        try:
            if not settings.target_ids and not _preview_direct(context, settings, fresh=True):
                self.report({"WARNING"}, settings.status)
                return {"CANCELLED"}
            count = _finalize_targets(context, settings)
            if not count:
                settings.status = "Nothing to apply - press Preview first"
                self.report({"WARNING"}, settings.status)
                return {"CANCELLED"}
        except Exception as exc:
            traceback.print_exc()
            settings.status = f"ERROR: {exc}"
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        settings.status = f"Applied {settings.preview_style}: Idle + Win Actions saved on {count} target(s)"
        self.report({"INFO"}, settings.status)
        return {"FINISHED"}


class SLOTSYMBOL_OT_restore(Operator):
    bl_idname = "slotsymbol.restore"
    bl_label = "Restore"
    bl_description = "Restore only un-applied preview targets to their original animation and transforms"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        scene = getattr(context, "scene", None)
        settings = getattr(scene, "slot_symbol_settings", None) if scene else None
        dirty_raw = str(getattr(settings, "dirty_targets", "") or "").strip() if settings else ""
        has_dirty = dirty_raw not in ("", "[]", "null")
        return bool(settings and (bool(settings.target_ids) or has_dirty))

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        try:
            n = _restore_previews(context, settings)
        except Exception as exc:
            traceback.print_exc()
            settings.status = f"ERROR: {exc}"
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        settings.status = f"Restored {n} owner(s)" if n else "Nothing to restore"
        return {"FINISHED"}


class SLOTSYMBOL_OT_step_style(Operator):
    bl_idname = "slotsymbol.step_style"
    bl_label = "Next / Previous Style"
    bl_description = "Browse styles (previews instantly)"
    bl_options = {"REGISTER", "UNDO"}

    direction: bpy.props.IntProperty(default=1)

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        idx = STYLE_ORDER.index(settings.preview_style) if settings.preview_style in STYLE_ORDER else 0
        settings.preview_style = STYLE_ORDER[(idx + self.direction) % len(STYLE_ORDER)]
        return {"FINISHED"}


class SLOTSYMBOL_OT_apply_preset(Operator):
    bl_idname = "slotsymbol.apply_preset"
    bl_label = "Apply Feel Preset"
    bl_description = "Set Pop / Idle / Win / Juice in one click"
    bl_options = {"REGISTER", "UNDO"}

    preset: EnumProperty(items=(("SUBTLE", "Subtle", ""), ("BALANCED", "Balanced", ""), ("JUICY", "Juicy", "")))

    def execute(self, context):
        global _IS_LIVE_UPDATING
        settings = context.scene.slot_symbol_settings
        _IS_LIVE_UPDATING = True
        try:
            for key, value in _PRESETS[self.preset].items():
                setattr(settings, key, value)
        finally:
            _IS_LIVE_UPDATING = False
        if settings.target_ids:
            try:
                _preview_direct(context, settings, fresh=False)
            except Exception as exc:
                traceback.print_exc()
                settings.status = f"ERROR: {exc}"
                return {"FINISHED"}
        settings.status = f"{self.preset.title()} feel"
        return {"FINISHED"}


class SLOTSYMBOL_OT_reset_settings(Operator):
    bl_idname = "slotsymbol.reset_settings"
    bl_label = "Reset Sliders"
    bl_description = "Restore the Balanced defaults"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        return bpy.ops.slotsymbol.apply_preset(preset="BALANCED")


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------
def _selected_bone_count(context):
    pairs = _selected_pose_bones(context)
    if getattr(context, "mode", "") != "POSE":
        return None
    return len(pairs)


class SLOTSYMBOL_PT_main(Panel):
    bl_label = "Slot Symbol"
    bl_idname = "SLOTSYMBOL_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Slot Symbol"

    def draw_header_preset(self, context):
        self.layout.label(text=ADDON_VERSION)

    def draw(self, context):
        layout = self.layout
        settings = context.scene.slot_symbol_settings

        # What to animate
        layout.row().prop(settings, "target_mode", expand=True)
        if settings.target_mode == "BONES":
            n = _selected_bone_count(context)
            text = ("Select an armature and enter Pose Mode" if n is None else
                    f"{n} bone(s) selected" if n else "Select one or more bones")
            layout.label(text=text, icon="BONE_DATA" if n else "INFO")
        else:
            n = len([o for o in context.selected_objects if o.library is None])
            layout.label(text=f"{n} object(s) selected" if n else "Select one or more objects",
                         icon="OBJECT_DATA" if n else "INFO")

        # Style
        row = layout.row(align=True)
        row.operator("slotsymbol.step_style", text="", icon="TRIA_LEFT").direction = -1
        row.prop(settings, "preview_style", text="")
        row.operator("slotsymbol.step_style", text="", icon="TRIA_RIGHT").direction = 1
        tip = _STYLE_TIPS.get(settings.preview_style)
        if tip:
            sub = layout.row()
            sub.enabled = False
            sub.label(text=tip)

        # Clip: Idle or Win, and how long each one is
        box = layout.box()
        row = box.row(align=True)
        row.scale_y = 1.3
        row.prop(settings, "clip", expand=True)
        playing = bool(context.screen and context.screen.is_animation_playing)
        row.operator("screen.animation_play", text="", icon="PAUSE" if playing else "PLAY")
        col = box.column(align=True)
        col.prop(settings, "idle_frames")
        col.prop(settings, "win_frames")
        sub = box.row()
        sub.enabled = False
        sub.label(text=f"Idle {settings.idle_frames / FPS:.1f} s loop  ·  Win {settings.win_frames / FPS:.1f} s")
        if _lengths_differ(context, settings):
            box.label(text="Press Preview to use these lengths", icon="INFO")

        # Timing between several targets
        box = layout.box()
        box.row(align=True).prop(settings, "timing", expand=True)
        if settings.timing == "CASCADE":
            col = box.column(align=True)
            col.prop(settings, "cascade_frames", text="Delay (frames)")
            col.prop(settings, "cascade_order", text="Order")
            col.prop(settings, "cascade_reverse")
            if settings.extra_frames:
                sub = box.row()
                sub.enabled = False
                sub.label(text=f"Win clip with delays: {settings.win_frames + settings.extra_frames} frames")

        col = layout.column(align=True)
        col.scale_y = 1.4
        col.operator("slotsymbol.preview", text="Preview", icon="HIDE_OFF")
        row = col.row(align=True)
        row.operator("slotsymbol.apply", text="Apply", icon="CHECKMARK")
        row.operator("slotsymbol.restore", text="Restore", icon="LOOP_BACK")

        if settings.status:
            row = layout.row()
            row.alert = settings.status.startswith("ERROR")
            warning = settings.status.startswith(("Select", "Enter", "Targets", "No valid", "Nothing"))
            row.label(text=settings.status, icon="ERROR" if row.alert else "INFO" if warning else "CHECKMARK")


class SLOTSYMBOL_PT_strength(Panel):
    bl_label = "Motion Strength"
    bl_idname = "SLOTSYMBOL_PT_strength"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Slot Symbol"
    bl_parent_id = "SLOTSYMBOL_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context):
        layout = self.layout
        settings = context.scene.slot_symbol_settings
        row = layout.row(align=True)
        for preset_id, label in (("SUBTLE", "Subtle"), ("BALANCED", "Balanced"), ("JUICY", "Juicy")):
            row.operator("slotsymbol.apply_preset", text=label).preset = preset_id
        col = layout.column(align=True)
        col.prop(settings, "win_travel_y", slider=True)
        col.prop(settings, "idle_intensity", slider=True)
        col.prop(settings, "win_intensity", slider=True)
        col.prop(settings, "squash_intensity", slider=True)
        layout.operator("slotsymbol.reset_settings", icon="LOOP_BACK")


_CLASSES = (
    SlotSymbolSettings,
    SLOTSYMBOL_OT_preview,
    SLOTSYMBOL_OT_apply,
    SLOTSYMBOL_OT_restore,
    SLOTSYMBOL_OT_step_style,
    SLOTSYMBOL_OT_apply_preset,
    SLOTSYMBOL_OT_reset_settings,
    SLOTSYMBOL_PT_main,
    SLOTSYMBOL_PT_strength,
)


@persistent
def _migrate_settings(_unused=None):
    """Files saved with the removed Symbol Rig target fall back to Objects."""
    for scene in bpy.data.scenes:
        settings = getattr(scene, "slot_symbol_settings", None)
        if settings is not None and settings.target_mode not in {"OBJECTS", "BONES"}:
            settings.target_mode = "OBJECTS"
    _sync_all_bones(tag=True)


@persistent
def _before_save(_unused=None):
    _sync_all_bones()


def register():
    for cls in _CLASSES:
        if not _is_class_registered(cls):
            bpy.utils.register_class(cls)
    # Always (re)point at this version's class: an older copy of the add-on may still be enabled.
    bpy.types.Scene.slot_symbol_settings = PointerProperty(type=SlotSymbolSettings)
    if _migrate_settings not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(_migrate_settings)
    if _before_save not in bpy.app.handlers.save_pre:
        bpy.app.handlers.save_pre.append(_before_save)
    try:
        _migrate_settings()
    except AttributeError:
        pass                          # bpy.data is not available while Blender is starting


def _owns_scene_settings():
    prop = bpy.types.Scene.bl_rna.properties.get("slot_symbol_settings")
    return prop is not None and prop.fixed_type == SlotSymbolSettings.bl_rna


def unregister():
    if _migrate_settings in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(_migrate_settings)
    if _before_save in bpy.app.handlers.save_pre:
        bpy.app.handlers.save_pre.remove(_before_save)
    if _owns_scene_settings():
        for scene in list(bpy.data.scenes) if hasattr(bpy.data, "scenes") else []:
            try:
                settings = scene.slot_symbol_settings
                if _get_dirty_uids(settings) or settings.target_ids:
                    _restore_previews(SimpleNamespace(scene=scene, view_layer=scene.view_layers[0], screen=None,
                                                      selected_objects=[], mode="OBJECT"), settings)
            except Exception:
                traceback.print_exc()
    if _owns_scene_settings():
        del bpy.types.Scene.slot_symbol_settings
    for cls in reversed(_CLASSES):
        if _is_class_registered(cls):
            bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    try:
        unregister()
    except Exception:
        pass
    register()
