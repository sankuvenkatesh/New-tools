bl_info = {
    "name": "Slot Symbol Animation Generator",
    "author": "Venkatesh Sanku",
    "version": (11, 4, 0),
    "blender": (5, 2, 0),
    "location": "View3D > Sidebar > Slot Symbol",
    "description": "50 slot-symbol styles on ANY selected Objects or Pose Bones (or the SymbolRig): "
                   "Preview / Apply / Restore, cascade or sync timing, C2 win envelope, exact-tangent baking, "
                   "SO(3)-seamless spins, Blender 5.2 LTS Channelbag API",
    "category": "Animation",
}

import json
import math
import traceback
import uuid

import bmesh
import bpy
from bpy_extras import anim_utils
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty, PointerProperty, StringProperty
from bpy.types import Operator, Panel, PropertyGroup
from mathutils import Euler, Matrix, Quaternion

ADDON_VERSION = "v%d.%d.%d" % bl_info["version"]

# ---------------------------------------------------------------------------
# Production Frame Architecture
# ---------------------------------------------------------------------------
FPS = 30
RIG_NAME = "SymbolRig"
MESH_NAME = "SymbolCube"
ROOT_BONE = "Root"

IDLE_PERIOD = 50                                   # Idle loop: frames 1..51 (51 == 1)
WIN_DURATION = 100                                 # Win: frames 51..151
TOTAL_FRAMES = IDLE_PERIOD + WIN_DURATION + 1      # 151
WIN_START = IDLE_PERIOD + 1                        # 51

# Win timeline (fractions of WIN_DURATION). 100 frames -> 1 unit = 1 frame * 0.01
WIN_IMPACT_T = 0.14   # pop reaches the camera (Win_Impact marker)
WIN_RETURN_T = 0.85   # return travel begins (Win_Return marker)


def _loop_end(extra=0):
    """Last frame of one seamless Idle + Win loop (it repeats frame 1).

    A cascade delay is rounded up to whole idle cycles, so every delayed target is back at its own
    start pose when the loop wraps. Without a delay this is TOTAL_FRAMES.
    """
    return IDLE_PERIOD * math.ceil((TOTAL_FRAMES - 1 + extra) / IDLE_PERIOD) + 1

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

_ROOT_PROPS = ("location", "rotation_euler", "scale")
_LN2 = math.log(2.0)
_TAU = 2.0 * math.pi
_LAG_PROP_SCALE = {"loc": 0.8, "rot": 1.0, "scale": 1.2}
_IS_LIVE_UPDATING = False


def _version_string():
    return bpy.app.version_string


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
        H = 0.29                                                     # half size of the SymbolCube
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
# Preview binding / Custom Action safety (SymbolRig mode, unchanged from v10)
# ---------------------------------------------------------------------------
def _reset_root_pose(rig):
    if rig is not None and rig.type == "ARMATURE" and ROOT_BONE in rig.pose.bones:
        pb = rig.pose.bones[ROOT_BONE]
        pb.rotation_mode = "XYZ"
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def _is_preview_action(action):
    """True only for a temporary preview Action, not an Action committed by Apply."""
    return bool(action is not None and action.get("is_slot_symbol") and
                not action.get("is_slot_symbol_applied"))


def _get_rig():
    rig = bpy.data.objects.get(RIG_NAME)
    if rig is None or rig.type != "ARMATURE" or ROOT_BONE not in rig.pose.bones:
        return None
    return rig


def _capture_custom_action(rig):
    if rig is None or rig.animation_data is None:
        return None, None, None
    action = rig.animation_data.action
    if action is not None and not _is_preview_action(action):
        slot = getattr(rig.animation_data, "action_slot", None)
        return action, slot, bool(action.use_fake_user)
    return None, None, None


def _restore_custom_action(rig, custom_action, custom_slot, custom_fake_user=None):
    if rig is None or custom_action is None or custom_action.name not in bpy.data.actions:
        return
    ad = rig.animation_data or rig.animation_data_create()
    ad.action = custom_action
    if custom_slot is not None:
        ad.action_slot = custom_slot
    if custom_fake_user is not None and getattr(custom_action, "library", None) is None:
        custom_action.use_fake_user = bool(custom_fake_user)
    rig.update_tag(refresh={"DATA"})


def _bind_preview_action(rig, action, slot=None):
    if rig is None or action is None:
        return
    ad = rig.animation_data or rig.animation_data_create()
    previous = ad.action
    if (previous is not None and previous is not action and
            not _is_preview_action(previous) and getattr(previous, "library", None) is None):
        previous.use_fake_user = True          # keep original/applied Action alive for Restore
    if ad.action is not action:
        ad.action = action
    target_slot = slot or (action.slots[0] if action.slots else None)
    if target_slot is not None and ad.action_slot != target_slot:
        ad.action_slot = target_slot
    rig.update_tag(refresh={"DATA"})


def _unlink_preview_action(rig, only_slot_symbol=True, reset_pose=True, scene=None):
    if rig is None or rig.type != "ARMATURE":
        return False
    unlinked = False
    has_custom = False
    ad = rig.animation_data
    if ad is not None and ad.action is not None:
        if not only_slot_symbol or _is_preview_action(ad.action):
            ad.action = None                   # 5.2: also releases the slot
            unlinked = True
        else:
            has_custom = True
    if reset_pose and not has_custom:
        _reset_root_pose(rig)
    if unlinked:
        rig.update_tag(refresh={"DATA"})
        if scene is not None:
            scene.frame_set(scene.frame_current)
    return unlinked


def _get_active_preview_action(rig):
    if rig is None or rig.type != "ARMATURE" or rig.animation_data is None:
        return None
    act = rig.animation_data.action
    if _is_preview_action(act):
        return act
    return None


# ---------------------------------------------------------------------------
# Markers & Metadata
# ---------------------------------------------------------------------------
def _marker_frames(extra=0):
    return (
        ("Idle_Start", 1),
        ("Win_Trigger", WIN_START),
        ("Win_Impact", WIN_START + round(WIN_IMPACT_T * WIN_DURATION)),
        ("Win_Return", WIN_START + round(WIN_RETURN_T * WIN_DURATION)),
        ("Loop_End", _loop_end(extra)),
    )


def _has_scene_markers(scene, extra=0):
    present = {(m.name, m.frame) for m in scene.timeline_markers}
    return all(item in present for item in _marker_frames(extra))


def _add_scene_markers(scene, extra=0):
    """(Re)creates only this add-on's markers; the user's other markers are never touched."""
    ours = {name for name, _f in _marker_frames()}
    for marker in [m for m in scene.timeline_markers if m.name in ours]:
        scene.timeline_markers.remove(marker)
    for name, frame in _marker_frames(extra):
        scene.timeline_markers.new(name, frame=frame)


def _setup_action_metadata(action, style_name, offset=0, last=None):
    action["is_slot_symbol"] = True
    if "is_slot_symbol_applied" in action:
        del action["is_slot_symbol_applied"]
    action["style_name"] = style_name
    action["generator_version"] = ADDON_VERSION
    action["cascade_offset"] = int(offset)
    if style_name in _CONTINUOUS_SPIN_META:
        axis_name, idle_revs, total_revs = _CONTINUOUS_SPIN_META[style_name]
        action["loop_type"] = "CONTINUOUS_SPIN_SO3"
        action["spin_axis"] = axis_name
        action["spin_cycles_idle"] = idle_revs
        action["spin_cycles_total"] = total_revs
    else:
        action["loop_type"] = "EXACT_EULER_C2"
        for stale_key in ("spin_axis", "spin_cycles_idle", "spin_cycles_total"):
            if stale_key in action:
                del action[stale_key]

    wanted = (
        ("Idle_Loop", 1 + offset),
        ("Win_Trigger", WIN_START + offset),
        ("Win_Impact", WIN_START + round(WIN_IMPACT_T * WIN_DURATION) + offset),
        ("Win_Return", WIN_START + round(WIN_RETURN_T * WIN_DURATION) + offset),
        ("Action_End", last or TOTAL_FRAMES + offset),
    )
    existing = {m.name: m for m in action.pose_markers}
    for name, frame in wanted:
        marker = existing.get(name) or action.pose_markers.new(name)
        marker.frame = frame


# ---------------------------------------------------------------------------
# Blender 5.2 LTS Action API: Slots, Channelbags, exact-tangent Bezier baking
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
    """One F-curve, one key per frame, ALIGNED handles from the analytic per-frame velocity (cubic Hermite)."""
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


def _bake_curves(rig, action, samples, velocities):
    """SymbolRig mode: writes the Root bone channels (identical result to v10)."""
    slot, channelbag = _ensure_slot_and_channelbag(rig, action)
    frames = [f for f, _pose in samples]
    for prop_index, prop in enumerate(_ROOT_PROPS):
        data_path = f'pose.bones["{ROOT_BONE}"].{prop}'
        for axis in range(3):
            flat_idx = prop_index * 3 + axis
            values = [pose[flat_idx] for _f, pose in samples]
            vels = [v[flat_idx] for v in velocities]
            _write_fcurve(channelbag, data_path, axis, ROOT_BONE, frames, values, vels)
    return slot


def _evaluate_style_samples(style, travel_y, idle_intensity, win_intensity, squash_intensity):
    """Pre-evaluates all frames + analytic velocities before touching bpy.data (atomic)."""
    variant = IDLE_STYLES.index(style) + 1
    args = (travel_y, idle_intensity, win_intensity, squash_intensity)
    h = _SAMPLE_H
    samples = []
    velocities = []
    for frame in range(1, TOTAL_FRAMES + 1):
        pose = _flat_pose(style, variant, float(frame), args)
        a = _flat_pose(style, variant, frame - h, args)
        b = _flat_pose(style, variant, frame + h, args)
        samples.append((frame, pose))
        velocities.append([(b[i] - a[i]) / (2.0 * h) for i in range(9)])
    return samples, velocities


def _release_action_name(action_name):
    existing = bpy.data.actions.get(action_name)
    if existing is not None and not existing.get("is_slot_symbol"):
        existing.name = f"{action_name}_user"


def _commit_style_action(rig, style, samples, velocities):
    """Writes Anim_{style} IN PLACE: NLA strips, Action Editor links and export references stay valid."""
    action_name = f"Anim_{style}"
    _release_action_name(action_name)
    action = bpy.data.actions.get(action_name)
    if action is None:
        action = bpy.data.actions.new(action_name)
        action.use_fake_user = True
    _setup_action_metadata(action, style)
    slot = _bake_curves(rig, action, samples, velocities)
    if hasattr(action, "use_frame_range"):
        action.use_frame_range = True
        action.frame_start = 1.0
        action.frame_end = float(TOTAL_FRAMES)
    return action, slot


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
    for key in (_PROP_REST, _PROP_BONE_REST, _PROP_ORIG):
        result[key] = _as_dict(owner[key]) if key in owner else None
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


def _choose_staged_action_name(owner, requested_name, style):
    """Choose a stable final name, avoiding user Actions and other owners' preview Actions."""
    ad = owner.animation_data
    current = ad.action if ad is not None else None
    if (_is_preview_action(current) and
            str(current.get("style_name", "")) == str(style)):
        remembered = str(current.get(_PROP_STAGED_NAME, ""))
        if remembered:
            return remembered
        # Upgrade an in-session preview created before the desired-name tag existed.
        if current.name.startswith(requested_name):
            return current.name

    existing = bpy.data.actions.get(requested_name)
    if existing is None or (existing is current and _is_preview_action(current)):
        return requested_name

    base = f"{requested_name}_SlotSymbol"
    candidate = base
    index = 1
    while bpy.data.actions.get(candidate) is not None and bpy.data.actions.get(candidate) is not current:
        candidate = f"{base}.{index:03d}"
        index += 1
    return candidate


def _build_staged_action(owner, name, style):
    """Build on a private Action copy so a failed preview never corrupts an existing Action."""
    ad = owner.animation_data
    current = ad.action if ad is not None else None
    current_slot = getattr(ad, "action_slot", None) if ad is not None else None
    prefer = current_slot.name_display if current_slot is not None else None
    desired_name = _choose_staged_action_name(owner, name, style)
    if current is not None:
        staged = current.copy()
    else:
        staged = bpy.data.actions.new(desired_name)
    # Restore UIDs identify the user's source Action, never its temporary staged copy.
    if _PROP_ACTION_UID in staged:
        del staged[_PROP_ACTION_UID]
    if staged.name != desired_name:
        staged.name = desired_name
    staged[_PROP_STAGED_NAME] = desired_name
    staged.use_fake_user = False
    return staged, prefer


def _remove_staged_action(action):
    if action is not None and action.name in bpy.data.actions and action.users == 0 and not action.use_fake_user:
        bpy.data.actions.remove(action)


def _scene_marker_snapshot(scene):
    owned_names = {name for name, _frame in _marker_frames()}
    return [{"name": m.name, "frame": int(m.frame),
             "camera": m.camera.name if getattr(m, "camera", None) else ""}
            for m in scene.timeline_markers if m.name in owned_names]


def _capture_scene_original(scene):
    """Capture original scene settings and all pre-existing markers owned by this add-on."""
    if _PROP_SCENE_ORIG in scene:
        return
    snapshot = {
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
    scene[_PROP_SCENE_ORIG] = json.dumps(snapshot, separators=(",", ":"))


def _restore_scene_original(scene):
    """Restore exact marker names/frames and scene timing; leave all unrelated markers untouched."""
    if _PROP_SCENE_ORIG not in scene:
        return False
    try:
        snap = json.loads(str(scene[_PROP_SCENE_ORIG]))
    except Exception:
        del scene[_PROP_SCENE_ORIG]
        return False
    scene.render.fps = int(snap.get("fps", scene.render.fps))
    scene.render.fps_base = float(snap.get("fps_base", scene.render.fps_base))
    scene.frame_start = int(snap.get("frame_start", scene.frame_start))
    scene.frame_end = int(snap.get("frame_end", scene.frame_end))
    scene.use_preview_range = bool(snap.get("use_preview_range", scene.use_preview_range))
    scene.frame_preview_start = int(snap.get("frame_preview_start", scene.frame_preview_start))
    scene.frame_preview_end = int(snap.get("frame_preview_end", scene.frame_preview_end))

    owned_names = {name for name, _frame in _marker_frames()}
    for marker in [m for m in scene.timeline_markers if m.name in owned_names]:
        scene.timeline_markers.remove(marker)
    for entry in snap.get("markers", []):
        marker = scene.timeline_markers.new(str(entry.get("name", "Slot Symbol")),
                                            frame=int(entry.get("frame", 1)))
        camera_name = entry.get("camera", "")
        if camera_name and camera_name in bpy.data.objects:
            marker.camera = bpy.data.objects[camera_name]
    del scene[_PROP_SCENE_ORIG]
    scene.frame_set(int(snap.get("frame_current", scene.frame_current)))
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
        parent_q = matrix.normalized().to_quaternion()
    weights = _scale_weights(parent_q @ rest_q if parent_q is not None else rest_q)
    return loc_m, parent_q, weights, float(rest.get("unit", 1.0))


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
    try:
        info = json.loads(str(action.get(_PROP_TARGETS, "{}")))
    except ValueError:
        info = {}
    fallback = {"offset": int(action.get("cascade_offset", 0))} if not key else {}
    return info.get(key, fallback)


def _parent_space(ob):
    """3x3 (flat list) of the space an object's channels live in, or None when it is world aligned."""
    if ob.parent is None:
        return None
    if ob.parent_type == "OBJECT":
        space = ob.parent.matrix_world @ ob.matrix_parent_inverse
    else:                                    # bone / vertex parents
        space = ob.matrix_world @ ob.matrix_basis.inverted_safe()
    matrix = space.to_3x3()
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
        start = curves["location"][0].keyframe_points[0].co[0] + info.get("offset", 0)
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
        size = sum(abs(v) for v in owner.matrix_world.to_scale()) / 3.0
        if size > 1e-9 and abs(size - 1.0) > 1e-6:
            rest["unit"] = 1.0 / size
    else:
        parent = owner.parent
        # A parent that we animate is mid-motion right now: reuse the space recorded at bake time.
        if (parent is not None and info.get("parent") == parent.name and "space" in info
                and _own_curves(parent, "") is not None):
            space = info["space"]
        else:
            space = _parent_space(owner)
        if space:
            rest["space"] = space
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
            holders += [(pb.name, pb, f'pose.bones["{bpy.utils.escape_identifier(pb.name)}"].')
                        for pb in ob.pose.bones]
        for key, holder, prefix in holders:
            curves = _own_curves(ob, prefix)
            if curves is None:
                continue
            world = ob.matrix_world @ holder.head if key else ob.matrix_world.translation
            rest = _resolve_rest(ob, holder, key, prefix, float(world.x))
            if ob.visible_get():
                _add_user_offset(rest, holder, curves, frame)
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

    rot_prop = "rotation_quaternion" if use_quat else "rotation_euler"
    return values, vels, rot_prop, rot_n, mode


def _eval_series(style, args, offset, last_frame):
    """Per-frame (pose, pose-h, pose+h) with a start delay of `offset` frames (phase shift, loops stay seamless)."""
    variant = IDLE_STYLES.index(style) + 1
    h = _SAMPLE_H
    out = []
    for frame in range(1, last_frame + 1):
        f = float(frame - offset)
        out.append((_flat_pose(style, variant, f, args),
                    _flat_pose(style, variant, f - h, args),
                    _flat_pose(style, variant, f + h, args)))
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


def _finish_action(action, style, offset, last_frame):
    """Finalize metadata and Action range once, after the staged curves have been written."""
    _setup_action_metadata(action, style, offset, last_frame)
    if hasattr(action, "use_frame_range"):
        action.use_frame_range = True
        action.frame_start = 1.0
        action.frame_end = float(last_frame)


def _build_owner_stage(owner, style, name, frames, channel_plans, offset=0, targets=None):
    """Create and fully bake a private Action copy. Owner data is not modified here."""
    action, prefer = _build_staged_action(owner, name, style)
    try:
        slot, channelbag = _ensure_slot_and_channelbag(owner, action, prefer)
        for path_prefix, group_name, channels in channel_plans:
            rot_prop = channels[2]
            _remove_conflicting_rot_fcurves(channelbag, rot_prop, path_prefix)
            _write_target_channels(channelbag, path_prefix, group_name,
                                   frames, channels)
        _finish_action(action, style, offset, frames[-1] if frames else TOTAL_FRAMES)
        try:
            info = json.loads(str(action.get(_PROP_TARGETS, "{}")))
        except ValueError:
            info = {}
        info.update(targets or {})
        action[_PROP_TARGETS] = json.dumps(info, separators=(",", ":"))
        action[_PROP_ACTION_NAME] = name
        return action, slot
    except Exception:
        _remove_staged_action(action)
        raise


def _commit_staged_owner(owner, action, slot, rest_updates=None,
                         bone_modes=None, owner_mode=None, object_rest=False):
    """Commit one completed Action stage; return a complete rollback record."""
    ad = owner.animation_data
    old_action = ad.action if ad is not None else None
    old_slot = getattr(ad, "action_slot", None) if ad is not None else None
    old_fake_user = bool(old_action.use_fake_user) if old_action is not None else False
    old_modes = [(pb, pb.rotation_mode) for pb, _new_mode in bone_modes] if bone_modes else []
    record = {
        "owner": owner,
        "old_action": old_action,
        "old_slot": old_slot,
        "old_fake_user": old_fake_user,
        "old_owner_mode": getattr(owner, "rotation_mode", None),
        "props": _owner_prop_snapshot(owner),
        "old_modes": old_modes,
        "stage": action,
        "desired_name": str(action.get(_PROP_STAGED_NAME, action.name)),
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
    for record in records:
        old = record["old_action"]
        if old is not None and old is not record["stage"] and _is_preview_action(old):
            _remove_staged_action(old)

    # Then restore the intended stable name. If a genuine user datablock still owns it,
    # Blender safely keeps a unique suffix rather than renaming or overwriting that datablock.
    for record in records:
        stage = record["stage"]
        desired_name = str(record.get("desired_name", ""))
        if desired_name and stage.name != desired_name and bpy.data.actions.get(desired_name) is None:
            stage.name = desired_name
        if _PROP_STAGED_NAME in stage:
            del stage[_PROP_STAGED_NAME]


def _bake_objects(settings, objs):
    """Two-phase object bake: evaluate all data, stage all Actions, then commit atomically."""
    style = settings.preview_style
    args = _anim_args(settings)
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
        rest = (_as_dict(ob[_PROP_REST]) if _PROP_REST in ob
                else _resolve_rest(ob, ob, "", "", world_x))
        if "world_x" not in rest:
            rest["world_x"] = world_x
        entries.append({"item": ob, "name": ob.name, "uid": uid,
                        "world_x": rest["world_x"], "rest": rest})
    ordered = _order_entries(entries, settings.cascade_order,
                             settings.cascade_reverse)
    if not ordered:
        return 0, 0

    step, max_off = _timing(settings, len(ordered))
    last = _loop_end(max_off)
    frames = list(range(1, last + 1))
    cache = {}
    plans = []
    # Phase 1: pure evaluation; no Blender animation data is changed.
    for index, entry in enumerate(ordered):
        offset = index * step
        evals = cache.get(offset)
        if evals is None:
            evals = cache[offset] = _eval_series(style, args, offset, last)
        channels = _compute_channels("OBJECT", entry["rest"], style, evals)
        plans.append((entry, offset, channels))

    # Phase 2a: create complete private Action stages for every target.
    stages = []
    try:
        for entry, offset, channels in plans:
            action, slot = _build_owner_stage(
                entry["item"], style, f"Anim_{style}_{entry['item'].name}",
                frames, [("", _OBJECT_GROUP, channels)], offset=offset,
                targets={"": {"offset": offset, "space": entry["rest"].get("space"),
                              "parent": entry["item"].parent.name if entry["item"].parent else ""}})
            stages.append((entry, action, slot, channels))
    except Exception:
        for _entry, action, _slot, _channels in stages:
            _remove_staged_action(action)
        raise

    # Phase 2b: commit all owners. A failure rolls every owner back to its prior state.
    committed = []
    try:
        for entry, action, slot, channels in stages:
            record = _commit_staged_owner(
                entry["item"], action, slot,
                rest_updates=entry["rest"],
                bone_modes=None, owner_mode=channels[4], object_rest=True)
            committed.append(record)
    except Exception:
        for record in reversed(committed):
            _rollback_owner_commit(record)
        for _entry, action, _slot, _channels in stages:
            _remove_staged_action(action)
        raise

    _finish_committed_stages(committed)
    _mark_dirty(settings, [entry["item"] for entry, _a, _s, _c in stages])
    return len(ordered), max_off


def _bake_bones(settings, pairs):
    """Two-phase bone bake supporting selected bones across multiple armatures."""
    style = settings.preview_style
    args = _anim_args(settings)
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
        key = (owner_uid, bone_name)
        if key in seen:
            continue
        seen.add(key)
        world_x = float((arm.matrix_world @ pb.head).x)
        stored = _as_dict(arm[_PROP_BONE_REST]) if _PROP_BONE_REST in arm else {}
        rest = (_as_dict(stored[bone_name]) if bone_name in stored else
                _resolve_rest(arm, pb, bone_name,
                              f'pose.bones["{bpy.utils.escape_identifier(bone_name)}"].', world_x))
        if "world_x" not in rest:
            rest["world_x"] = world_x
        entries.append({"arm": arm, "item": pb, "bone_name": bone_name,
                        "owner_uid": owner_uid,
                        "name": f"{arm.name}:{bone_name}",
                        "world_x": rest["world_x"], "rest": rest})
    ordered = _order_entries(entries, settings.cascade_order,
                             settings.cascade_reverse)
    if not ordered:
        return 0, 0

    step, max_off = _timing(settings, len(ordered))
    last = _loop_end(max_off)
    frames = list(range(1, last + 1))
    cache = {}
    by_arm = {}
    for index, entry in enumerate(ordered):
        offset = index * step
        evals = cache.get(offset)
        if evals is None:
            evals = cache[offset] = _eval_series(style, args, offset, last)
        channels = _compute_channels("BONE", entry["rest"], style, evals)
        by_arm.setdefault(entry["arm"], []).append((entry, offset, channels))

    # Build one private Action stage per armature, preserving unrelated object/bone channels.
    stages = []
    try:
        for arm, bone_plans in by_arm.items():
            channel_plans = []
            rest_updates = {}
            bone_modes = []
            for entry, _offset, channels in bone_plans:
                escaped = bpy.utils.escape_identifier(entry["bone_name"])
                prefix = f'pose.bones["{escaped}"].'
                channel_plans.append((prefix, entry["bone_name"], channels))
                rest_updates[entry["bone_name"]] = entry["rest"]
                bone_modes.append((entry["item"], channels[4]))
            action, slot = _build_owner_stage(
                arm, style, f"Anim_{style}_{arm.name}_Bones", frames, channel_plans, offset=0,
                targets={entry["bone_name"]: {"offset": off} for entry, off, _c in bone_plans})
            stages.append((arm, action, slot, rest_updates, bone_modes))
    except Exception:
        for _arm, action, _slot, _rests, _modes in stages:
            _remove_staged_action(action)
        raise

    committed = []
    try:
        for arm, action, slot, rest_updates, bone_modes in stages:
            record = _commit_staged_owner(arm, action, slot,
                                          rest_updates=rest_updates,
                                          bone_modes=bone_modes)
            committed.append(record)
    except Exception:
        for record in reversed(committed):
            _rollback_owner_commit(record)
        for _arm, action, _slot, _rests, _modes in stages:
            _remove_staged_action(action)
        raise

    _finish_committed_stages(committed)
    _mark_dirty(settings, [arm for arm, _a, _s, _r, _m in stages])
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
            arm = (_find_owner_by_uid(entry.get("uid", ""), uid_index,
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


def _preview_direct(context, settings, fresh):
    """Preview the selected or remembered targets; a new Preview replaces the old un-applied set."""
    scene = context.scene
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
        wanted = {(e.get("arm", e.get("name")), e.get("bone", "")) for e in target["items"]}
        for owner, key, rest in copies:
            if (owner.name, key) in wanted:
                _store_rest(owner, key, rest)
        _store_targets(settings, target)

    loaded = _load_targets(settings)
    if loaded is None:
        settings.status = "Targets not found - press Preview again"
        settings.target_ids = ""
        return False

    if loaded[0] == "OBJECT":
        count, max_off = _bake_objects(settings, loaded[1])
        noun = "object" if count == 1 else "objects"
    else:
        count, max_off = _bake_bones(settings, loaded[1])
        noun = "bone" if count == 1 else "bones"
    if count == 0:
        settings.status = "No valid targets"
        return False

    # Refresh names/UIDs after normalization so renames and duplicated IDs do not stale live targets.
    uid_index = _build_owner_uid_index()
    if loaded[0] == "OBJECT":
        _store_targets(settings, {"kind": "OBJECT", "items": [
            {"uid": _ensure_owner_uid(ob, uid_index), "name": ob.name} for ob in loaded[1]]})
    else:
        _store_targets(settings, {"kind": "BONE", "items": [
            {"uid": _ensure_owner_uid(arm, uid_index), "arm": arm.name, "bone": bone_name}
            for arm, bone_name in loaded[1]]})

    settings.extra_frames = max_off
    if settings.match_scene:
        _capture_scene_original(scene)
        _configure_scene(scene, max_off)
        _apply_playback_range(scene, settings.playback_range, max_off)
    _refresh_view(context, scene)
    tail = f" · cascade +{max_off}f" if max_off else ""
    settings.status = f"Previewing {settings.preview_style} on {count} {noun}{tail}"
    return True


def _replace_superseded(action):
    """Re-applying a style takes over the older, now unused, Action of the same style."""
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


def _finalize_targets(context, settings):
    """Apply commits every preview on each target owner, matching the shared-Action ownership model."""
    loaded = _load_targets(settings)
    if loaded is None:
        settings.target_ids = ""
        return 0
    if loaded[0] == "OBJECT":
        owners = list(loaded[1])
    else:
        owners_by_uid = {}
        uid_index = _build_owner_uid_index()
        for arm, _bone in loaded[1]:
            owners_by_uid[_ensure_owner_uid(arm, uid_index)] = arm
        owners = list(owners_by_uid.values())
    count = len(loaded[1])
    for owner in owners:
        active_action = (owner.animation_data.action
                         if owner.animation_data is not None else None)
        if _is_preview_action(active_action):
            active_action["is_slot_symbol_applied"] = True
            active_action.use_fake_user = True
        original = _as_dict(owner[_PROP_ORIG]) if _PROP_ORIG in owner else None
        replaced = _find_original_action(original)
        if original is not None:
            _restore_original_fake_user(owner, original)
        for key in (_PROP_REST, _PROP_BONE_REST, _PROP_ORIG):
            if key in owner:
                del owner[key]
        _cleanup_action_restore_uid(original)
        if (replaced is not None and replaced != active_action and replaced.library is None
                and not replaced.get("is_slot_symbol")):
            replaced.use_fake_user = True        # the user's own animation must survive Apply + Save
        if active_action is not None and active_action.get("is_slot_symbol_applied"):
            _replace_superseded(active_action)
    _unmark_dirty(settings, owners)
    settings.target_ids = ""
    if not _get_dirty_uids(settings):
        if _PROP_SCENE_ORIG in context.scene:
            del context.scene[_PROP_SCENE_ORIG]
    return count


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
    owners += [ob for ob in context.scene.objects if _PROP_ORIG in ob]   # includes duplicates
    restored = 0
    seen = set()
    for owner in owners:
        if owner is None or owner.library is not None or owner in seen:
            continue
        seen.add(owner)
        has_obj = _PROP_REST in owner
        has_bones = _PROP_BONE_REST in owner
        has_orig = _PROP_ORIG in owner
        if not (has_obj or has_bones or has_orig):
            continue

        ad = owner.animation_data
        current_action = ad.action if ad is not None else None
        current_is_ours = _is_preview_action(current_action)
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

        if has_obj:
            _apply_rest(owner, _as_dict(owner[_PROP_REST]))
        if has_bones and owner.type == "ARMATURE":
            for bone_name, rest in _as_dict(owner[_PROP_BONE_REST]).items():
                pose_bone = owner.pose.bones.get(bone_name)
                if pose_bone is not None:
                    _apply_rest(pose_bone, _as_dict(rest))

        original_snapshot = original if has_orig else None
        for key in (_PROP_REST, _PROP_BONE_REST, _PROP_ORIG):
            if key in owner:
                del owner[key]
        _cleanup_action_restore_uid(original_snapshot)
        if current_is_ours and current_action is not original_action:
            _remove_staged_action(current_action)
        owner.update_tag(refresh={"DATA"})
        restored += 1

    settings.target_ids = ""
    settings.extra_frames = 0
    _set_dirty_uids(settings, set())
    _restore_scene_original(context.scene)
    _refresh_view(context, context.scene)
    return restored


# ---------------------------------------------------------------------------
# Scene helpers
# ---------------------------------------------------------------------------
def _configure_scene(scene, extra=0):
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = _loop_end(extra)
    if not _has_scene_markers(scene, extra):
        _add_scene_markers(scene, extra)


def _apply_playback_range(scene, mode, extra=0):
    """Blender playback: last frame of a loop equals the first, so loops stop one frame early (no hitch)."""
    ranges = {
        "IDLE": (1, IDLE_PERIOD),
        "WIN": (WIN_START, TOTAL_FRAMES + extra),
        "FULL": (1, _loop_end(extra) - 1),
    }
    start, end = ranges.get(mode, ranges["FULL"])
    scene.use_preview_range = True
    scene.frame_preview_start = start
    scene.frame_preview_end = end
    if not (start <= scene.frame_current <= end):
        scene.frame_set(start)


def _refresh_view(context, scene):
    if context is not None and getattr(context, "view_layer", None):
        context.view_layer.update()
    playing = bool(context and getattr(context, "screen", None) and context.screen.is_animation_playing)
    if not playing and scene is not None:
        scene.frame_set(scene.frame_current)


def _preview_style(context, settings, also_sync_all=False):
    """SymbolRig mode: bakes the selected style (or all, if Sync All) and binds it on the rig."""
    rig = _get_rig()
    if rig is None:
        settings.status = "Create the rig first"
        return False
    _require_editable([rig])
    scene = context.scene
    _configure_scene(scene)
    rig.pose.bones[ROOT_BONE].rotation_mode = "XYZ"
    style = settings.preview_style

    styles = IDLE_STYLES if also_sync_all else (style,)
    evaluated = {s: _evaluate_style_samples(s, settings.win_travel_y, settings.idle_intensity,
                                            settings.win_intensity, settings.squash_intensity)
                 for s in styles}
    baked = {s: _commit_style_action(rig, s, *evaluated[s]) for s in styles}
    act, slot = baked[style]
    _bind_preview_action(rig, act, slot)
    _refresh_view(context, scene)
    settings.status = f"Synced all {len(baked)} · showing {style}" if also_sync_all else f"Previewing {style}"
    return True


def _preview_dispatch(context, settings, fresh=True, also_sync_all=False):
    if settings.target_mode == "RIG":
        return _preview_style(context, settings, also_sync_all=also_sync_all)
    return _preview_direct(context, settings, fresh=fresh)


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


def _on_style_changed(self, context):
    def _do():
        try:
            if self.target_mode == "RIG":
                if _get_rig() is not None:
                    _preview_style(context, self, also_sync_all=False)
            elif self.target_ids:
                _preview_direct(context, self, fresh=False)
        except Exception as exc:
            traceback.print_exc()
            self.status = f"ERROR: {exc}"
    _run_guarded(_do)


def _on_setting_changed(self, context):
    if not self.live_preview:
        return

    def _do():
        try:
            if self.target_mode == "RIG":
                if _get_rig() is not None:
                    _preview_style(context, self, also_sync_all=self.live_sync_all)
            elif self.target_ids:
                _preview_direct(context, self, fresh=False)
        except Exception as exc:
            traceback.print_exc()
            self.status = f"ERROR: {exc}"
    _run_guarded(_do)


def _on_live_toggled(self, context):
    if self.live_preview:
        _on_setting_changed(self, context)


def _on_range_changed(self, context):
    if context and context.scene:
        if _get_dirty_uids(self) or self.target_ids:
            _capture_scene_original(context.scene)
        _apply_playback_range(context.scene, self.playback_range, self.extra_frames)


def _on_mode_changed(self, context):
    status = "Ready"
    try:
        if context and context.scene and (_get_dirty_uids(self) or self.target_ids):
            if _restore_all(context, self):
                status = "Preview restored (target changed)"
    except Exception as exc:
        traceback.print_exc()
        status = f"ERROR: {exc}"
    self.target_ids = ""
    self.status = status


# ---------------------------------------------------------------------------
# Rig creation & batch generation (SymbolRig mode)
# ---------------------------------------------------------------------------
def _deselect_all_safe(view_layer):
    objects = getattr(view_layer, "objects", None)
    if objects is not None:
        try:
            for obj in objects:
                obj.select_set(False)
            return
        except TypeError:
            pass
    for obj in bpy.data.objects:
        obj.select_set(False)


def create_symbol():
    if bpy.data.objects.get(RIG_NAME) is not None:
        raise RuntimeError("SymbolRig already exists. Delete it first.")

    context = bpy.context
    scene = context.scene
    collection = context.collection
    view_layer = context.view_layer

    if context.active_object and context.active_object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")

    arm_data = bpy.data.armatures.new("SymbolArmature")
    arm_data.display_type = "OCTAHEDRAL"
    arm_data.show_axes = True

    rig = bpy.data.objects.new(RIG_NAME, arm_data)
    collection.objects.link(rig)

    _deselect_all_safe(view_layer)
    rig.select_set(True)
    view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    try:
        bone = arm_data.edit_bones.new(ROOT_BONE)
        bone.head = (0.0, 0.0, 0.0)
        bone.tail = (0.0, 0.0, 1.0)
        bone.roll = 0.0
        bone.use_deform = True
    finally:
        bpy.ops.object.mode_set(mode="OBJECT")

    mesh_data = bpy.data.meshes.new("SymbolCubeMesh")
    bm = bmesh.new()
    try:
        bmesh.ops.create_cube(bm, size=0.58, calc_uvs=True)
        bm.to_mesh(mesh_data)
    finally:
        bm.free()
    if len(mesh_data.polygons) > 0:
        mesh_data.polygons.foreach_set("use_smooth", [True] * len(mesh_data.polygons))
    mesh_data.update()

    mesh = bpy.data.objects.new(MESH_NAME, mesh_data)
    collection.objects.link(mesh)
    mesh.parent = rig
    group = mesh.vertex_groups.new(name=ROOT_BONE)
    if mesh.data.vertices:
        group.add([v.index for v in mesh.data.vertices], 1.0, "REPLACE")

    arm_mod = mesh.modifiers.new("Armature", "ARMATURE")
    arm_mod.object = rig
    arm_mod.use_vertex_groups = True

    bevel = mesh.modifiers.new("Soft Rounded Edges", "BEVEL")
    bevel.width = 0.055
    bevel.segments = 4
    bevel.limit_method = "ANGLE"

    weighted = mesh.modifiers.new("Weighted Corner Normals", "WEIGHTED_NORMAL")
    weighted.keep_sharp = True

    if scene.camera is None:
        camera_data = bpy.data.cameras.new("VR_StaticCamera")
        camera_data.lens = 50.0
        camera = bpy.data.objects.new("VR_StaticCamera", camera_data)
        collection.objects.link(camera)
        camera.location = (0.0, -2.5, 0.45)
        camera.rotation_euler = (math.radians(82.0), 0.0, 0.0)
        scene.camera = camera

    _configure_scene(scene)
    _deselect_all_safe(view_layer)
    rig.select_set(True)
    view_layer.objects.active = rig
    scene.frame_set(1)
    return f"Rig & Cube ready [{_version_string()}]"


def create_all_animations(context, settings):
    rig = _get_rig()
    if rig is None:
        raise RuntimeError("Create the Symbol Cube rig first.")
    _require_editable([rig])
    scene = context.scene
    _configure_scene(scene)
    _add_scene_markers(scene)
    rig.pose.bones[ROOT_BONE].rotation_mode = "XYZ"
    custom_action, custom_slot, custom_fake_user = _capture_custom_action(rig)
    was_previewing = _get_active_preview_action(rig) is not None

    # 1. Evaluate everything first: a math failure leaves every Action and the rig untouched
    evaluated = {
        s: _evaluate_style_samples(s, settings.win_travel_y, settings.idle_intensity,
                                   settings.win_intensity, settings.squash_intensity)
        for s in IDLE_STYLES
    }
    # 2. Commit in place
    baked = {}
    try:
        for s in IDLE_STYLES:
            baked[s] = _commit_style_action(rig, s, *evaluated[s])
    except Exception:
        if custom_action is not None:
            _restore_custom_action(rig, custom_action, custom_slot, custom_fake_user)
        raise

    if custom_action is not None:
        _restore_custom_action(rig, custom_action, custom_slot, custom_fake_user)
        tail = f" · kept '{custom_action.name}'"
    elif was_previewing and settings.preview_style in baked:
        _bind_preview_action(rig, *baked[settings.preview_style])
        tail = f" · showing {settings.preview_style}"
    else:
        _unlink_preview_action(rig, only_slot_symbol=True, reset_pose=True, scene=scene)
        tail = " · rig clean"
    _refresh_view(context, scene)
    return f"Baked {len(baked)} actions{tail}"


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
class SlotSymbolSettings(PropertyGroup):
    target_mode: EnumProperty(
        name="Target", description="What gets animated",
        items=(
            ("OBJECTS", "Objects", "Animate the selected objects directly (no rig needed)", "OBJECT_DATA", 0),
            ("BONES", "Bones", "Animate the selected pose bones (Pose Mode)", "BONE_DATA", 1),
            ("RIG", "Symbol Rig", "Use the generated SymbolRig + SymbolCube", "ARMATURE_DATA", 2),
        ),
        default="OBJECTS", update=_on_mode_changed,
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
    match_scene: BoolProperty(
        name="Set Scene 30 fps & Range",
        description="Set the scene to 30 fps and frames 1-151 (plus cascade) so the timing matches the markers",
        default=True,
    )
    win_travel_y: FloatProperty(
        name="Pop Distance", description="How far the symbol pops toward the camera on a win",
        default=0.80, min=0.01, max=5.0, soft_max=2.0, unit="LENGTH", update=_on_setting_changed,
    )
    idle_intensity: FloatProperty(
        name="Idle", description="Idle motion strength",
        default=1.0, min=0.1, max=5.0, soft_max=2.5, update=_on_setting_changed,
    )
    win_intensity: FloatProperty(
        name="Win", description="Motion strength while celebrating",
        default=1.3, min=0.1, max=5.0, soft_max=2.5, update=_on_setting_changed,
    )
    squash_intensity: FloatProperty(
        name="Juice", description="Squash & stretch (0 = rigid, 1 = balanced, 2+ = cartoony)",
        default=1.0, min=0.0, max=3.0, soft_max=2.5, update=_on_setting_changed,
    )
    preview_style: EnumProperty(
        name="Style", description="Animation style (changing it previews instantly)",
        items=_STYLE_ENUM_ITEMS, default="CoinFlip", update=_on_style_changed,
    )
    live_preview: BoolProperty(
        name="Live", description="Re-bake the preview while dragging sliders",
        default=True, update=_on_live_toggled,
    )
    live_sync_all: BoolProperty(
        name=f"Live-sync all {len(IDLE_STYLES)}", description="Symbol Rig only: live edits re-bake every style, not just the previewed one",
        default=False, update=_on_setting_changed,
    )
    playback_range: EnumProperty(
        name="Loop",
        items=(
            ("IDLE", "Idle", "Loop the idle cycle (frames 1-50)"),
            ("WIN", "Win", "Play the win section (frames 51-151)"),
            ("FULL", "Full", "Idle + Win (seamless)"),
        ),
        default="FULL", update=_on_range_changed,
    )
    target_ids: StringProperty(name="Previewed targets", default="", options={"HIDDEN"})
    dirty_targets: StringProperty(name="Unapplied preview owners", default="", options={"HIDDEN"})
    extra_frames: IntProperty(name="Cascade frames", default=0, min=0, options={"HIDDEN"})
    status: StringProperty(name="Status", default="Ready")


# ---------------------------------------------------------------------------
# Operators
# ---------------------------------------------------------------------------
class SLOTSYMBOL_OT_create_symbol(Operator):
    bl_idname = "slotsymbol.create_symbol"
    bl_label = "Create Rig & Cube"
    bl_description = "Create a beveled cube driven by a single vertical Root bone"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        try:
            settings.status = create_symbol()
            _preview_style(context, settings)
            _apply_playback_range(context.scene, settings.playback_range)
        except Exception as exc:
            traceback.print_exc()
            settings.status = f"ERROR: {exc}"
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


class SLOTSYMBOL_OT_preview(Operator):
    bl_idname = "slotsymbol.preview"
    bl_label = "Preview"
    bl_description = "Bake the selected style onto the current targets and show it (Restore undoes it)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        try:
            if not _preview_dispatch(context, settings, fresh=True):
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
    bl_description = "Commit the preview on its target owners; Restore will no longer undo it"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        settings = getattr(context.scene, "slot_symbol_settings", None) if context.scene else None
        return bool(settings and settings.target_mode != "RIG")

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        try:
            if not settings.target_ids and not _preview_direct(context, settings, fresh=True):
                self.report({"WARNING"}, settings.status)
                return {"CANCELLED"}
            count = _finalize_targets(context, settings)
            if not count:
                settings.status = "Targets not found - press Preview again"
                self.report({"WARNING"}, settings.status)
                return {"CANCELLED"}
            settings.status = f"Applied {settings.preview_style} to {count} target(s)"
        except Exception as exc:
            traceback.print_exc()
            settings.status = f"ERROR: {exc}"
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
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
        return bool(settings and settings.target_mode != "RIG" and
                    (bool(settings.target_ids) or has_dirty))

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        try:
            n = _restore_all(context, settings)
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
        if settings.live_preview:
            try:
                if settings.target_mode == "RIG":
                    if _get_rig() is not None:
                        _preview_style(context, settings, also_sync_all=settings.live_sync_all)
                elif settings.target_ids:
                    _preview_direct(context, settings, fresh=False)
            except Exception as exc:
                traceback.print_exc()
                settings.status = f"ERROR: {exc}"
                return {"FINISHED"}
        settings.status = f"{self.preset.title()} feel"
        return {"FINISHED"}


class SLOTSYMBOL_OT_bake_all(Operator):
    bl_idname = "slotsymbol.bake_all"
    bl_label = f"Bake All {len(IDLE_STYLES)}"
    bl_description = "Symbol Rig: bake every style into its own Action (in place: NLA strips and references are kept)"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        scene = getattr(context, "scene", None)
        settings = getattr(scene, "slot_symbol_settings", None) if scene else None
        return bool(settings and settings.target_mode == "RIG" and _get_rig() is not None)

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        try:
            settings.status = create_all_animations(context, settings)
        except Exception as exc:
            traceback.print_exc()
            settings.status = f"ERROR: {exc}"
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"}, settings.status)
        return {"FINISHED"}


class SLOTSYMBOL_OT_unlink_preview(Operator):
    bl_idname = "slotsymbol.unlink_preview"
    bl_label = "Unlink Preview"
    bl_description = "Unlink the preview Action and reset the rest pose (Actions stay saved)"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return _get_active_preview_action(_get_rig()) is not None

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        unlinked = _unlink_preview_action(_get_rig(), only_slot_symbol=True, reset_pose=True, scene=context.scene)
        settings.status = "Preview unlinked · rig clean" if unlinked else "Rig is already clean"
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
        mode = settings.target_mode

        layout.row().prop(settings, "target_mode", expand=True)

        if mode == "RIG" and _get_rig() is None:
            col = layout.column()
            col.scale_y = 1.6
            col.operator("slotsymbol.create_symbol", text="Create Rig & Cube", icon="ADD")
            layout.label(text="Start here — one bone, one cube", icon="INFO")
            return

        if mode == "OBJECTS":
            n = len([o for o in context.selected_objects if o.library is None])
            layout.label(text=f"{n} object(s) selected" if n else "Select one or more objects",
                         icon="OBJECT_DATA" if n else "INFO")
        elif mode == "BONES":
            n = _selected_bone_count(context)
            if n is None:
                layout.label(text="Select an armature and enter Pose Mode", icon="INFO")
            else:
                layout.label(text=f"{n} bone(s) selected" if n else "Select one or more bones",
                             icon="BONE_DATA" if n else "INFO")

        # Style browser
        row = layout.row(align=True)
        row.scale_y = 1.35
        row.operator("slotsymbol.step_style", text="", icon="TRIA_LEFT").direction = -1
        row.prop(settings, "preview_style", text="")
        row.operator("slotsymbol.step_style", text="", icon="TRIA_RIGHT").direction = 1
        tip = _STYLE_TIPS.get(settings.preview_style)
        if tip:
            sub = layout.row()
            sub.enabled = False
            sub.label(text=tip)

        # Feel
        box = layout.box()
        row = box.row(align=True)
        for key, label in (("SUBTLE", "Subtle"), ("BALANCED", "Balanced"), ("JUICY", "Juicy")):
            row.operator("slotsymbol.apply_preset", text=label).preset = key
        col = box.column(align=True)
        col.prop(settings, "win_travel_y", slider=True)
        col.prop(settings, "idle_intensity", slider=True)
        col.prop(settings, "win_intensity", slider=True)
        col.prop(settings, "squash_intensity", slider=True)

        # Timing (several targets)
        if mode != "RIG":
            box = layout.box()
            box.row().prop(settings, "timing", expand=True)
            if settings.timing == "CASCADE":
                col = box.column(align=True)
                col.prop(settings, "cascade_frames")
                col.prop(settings, "cascade_order", text="")
                col.prop(settings, "cascade_reverse", toggle=True)

        # Playback
        row = layout.row(align=True)
        row.prop(settings, "playback_range", expand=True)
        playing = bool(context.screen and context.screen.is_animation_playing)
        row.operator("screen.animation_play", text="", icon="PAUSE" if playing else "PLAY")

        # Actions
        row = layout.row(align=True)
        row.scale_y = 1.4
        row.prop(settings, "live_preview", text="Live", toggle=True, icon="REC" if settings.live_preview else "DOT")
        row.operator("slotsymbol.preview", text="Preview", icon="HIDE_OFF")
        if mode == "RIG":
            row.operator("slotsymbol.bake_all", text=f"Bake All {len(IDLE_STYLES)}", icon="RENDER_ANIMATION")
        else:
            row = layout.row(align=True)
            row.scale_y = 1.4
            row.operator("slotsymbol.apply", text="Apply", icon="CHECKMARK")
            row.operator("slotsymbol.restore", text="Restore", icon="LOOP_BACK")

        if settings.status and settings.status != "Ready":
            row = layout.row()
            row.alert = settings.status.startswith("ERROR")
            warning = settings.status.startswith(("Select", "Enter", "Create the", "Targets", "No valid",
                                                  "Nothing"))
            row.label(text=settings.status, icon="ERROR" if row.alert else "INFO" if warning else "CHECKMARK")


class SLOTSYMBOL_PT_advanced(Panel):
    bl_label = "Advanced"
    bl_idname = "SLOTSYMBOL_PT_advanced"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Slot Symbol"
    bl_parent_id = "SLOTSYMBOL_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        scene = getattr(context, "scene", None)
        settings = getattr(scene, "slot_symbol_settings", None)
        if settings is None:
            return False
        return settings.target_mode != "RIG" or _get_rig() is not None

    def draw(self, context):
        layout = self.layout
        settings = context.scene.slot_symbol_settings
        if settings.target_mode == "RIG":
            active = _get_active_preview_action(_get_rig())
            layout.prop(settings, "live_sync_all")
            row = layout.row(align=True)
            row.label(text=active.name if active else "No preview bound", icon="LINKED" if active else "UNLINKED")
            row.operator("slotsymbol.unlink_preview", text="", icon="X")
        else:
            layout.prop(settings, "match_scene")
            col = layout.column(align=True)
            col.enabled = False
            col.label(text="Rest = pose at the first Preview;")
            col.label(text="Restore brings it back.")
        layout.operator("slotsymbol.reset_settings", icon="LOOP_BACK")
        col = layout.column(align=True)
        col.enabled = False
        col.label(text=f"Idle 1–{WIN_START} · Win {WIN_START}–{TOTAL_FRAMES} · {FPS} fps")
        col.label(text="Unity: clip 1–51 loop, 51–151 one-shot")


_CLASSES = (
    SlotSymbolSettings,
    SLOTSYMBOL_OT_create_symbol,
    SLOTSYMBOL_OT_preview,
    SLOTSYMBOL_OT_apply,
    SLOTSYMBOL_OT_restore,
    SLOTSYMBOL_OT_step_style,
    SLOTSYMBOL_OT_apply_preset,
    SLOTSYMBOL_OT_bake_all,
    SLOTSYMBOL_OT_unlink_preview,
    SLOTSYMBOL_OT_reset_settings,
    SLOTSYMBOL_PT_main,
    SLOTSYMBOL_PT_advanced,
)


def register():
    for cls in _CLASSES:
        if not _is_class_registered(cls):
            bpy.utils.register_class(cls)
    # Always (re)point at this version's class: an older copy of the add-on may still be enabled.
    bpy.types.Scene.slot_symbol_settings = PointerProperty(type=SlotSymbolSettings)


def _owns_scene_settings():
    prop = bpy.types.Scene.bl_rna.properties.get("slot_symbol_settings")
    return prop is not None and prop.fixed_type == SlotSymbolSettings.bl_rna


def unregister():
    try:
        scene = getattr(bpy.context, "scene", None)
        if scene is not None and _owns_scene_settings():
            settings = scene.slot_symbol_settings
            if _get_dirty_uids(settings) or settings.target_ids:
                _restore_all(bpy.context, settings)
    except Exception:
        traceback.print_exc()
    try:
        if hasattr(bpy.data, "objects"):
            _unlink_preview_action(bpy.data.objects.get(RIG_NAME), only_slot_symbol=True, reset_pose=True)
    except Exception:
        pass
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
