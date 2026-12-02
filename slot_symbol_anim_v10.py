bl_info = {
    "name": "Slot Symbol Animation Generator",
    "author": "Venkatesh Sanku",
    "version": (10, 0, 0),
    "blender": (5, 2, 0),
    "location": "View3D > Sidebar > Slot Symbol",
    "description": "40 slot-symbol styles (10 new Slot Specials), punchy C2 win envelope, exact-tangent "
                   "baking (no sub-frame hitches at 60/120 fps), SO(3)-seamless spins, Blender 5.2 LTS Channelbag API",
    "category": "Animation",
}

import math
import traceback

import bmesh
import bpy
from bpy_extras import anim_utils
from bpy.props import BoolProperty, EnumProperty, FloatProperty, PointerProperty, StringProperty
from bpy.types import Operator, Panel, PropertyGroup

ADDON_VERSION = "v10.0"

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
)
STYLE_ORDER = tuple(s for _cat, styles in _STYLE_CATEGORIES for s in styles)
assert sorted(STYLE_ORDER) == sorted(IDLE_STYLES), "Every style must be in exactly one category"

_STYLE_TIPS = {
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
    """NaN / Infinity రక్షణ: ఏవైనా మ్యాథ్ ఎర్రర్స్ వస్తే సేఫ్ వాల్యూకి ఫాల్‌బ్యాక్ అవుతుంది."""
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
# Preview binding / Custom Action safety
# ---------------------------------------------------------------------------
def _reset_root_pose(rig):
    if rig is not None and rig.type == "ARMATURE" and ROOT_BONE in rig.pose.bones:
        pb = rig.pose.bones[ROOT_BONE]
        pb.rotation_mode = "XYZ"
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def _get_rig():
    rig = bpy.data.objects.get(RIG_NAME)
    if rig is None or rig.type != "ARMATURE" or ROOT_BONE not in rig.pose.bones:
        return None
    return rig


def _capture_custom_action(rig):
    if rig is None or rig.animation_data is None:
        return None, None
    act = rig.animation_data.action
    if act is not None and not act.get("is_slot_symbol"):
        return act, getattr(rig.animation_data, "action_slot", None)
    return None, None


def _restore_custom_action(rig, custom_action, custom_slot):
    if rig is None or custom_action is None or custom_action.name not in bpy.data.actions:
        return
    ad = rig.animation_data or rig.animation_data_create()
    ad.action = custom_action
    if custom_slot is not None:
        ad.action_slot = custom_slot
    rig.update_tag(refresh={"DATA"})


def _bind_preview_action(rig, action, slot=None):
    if rig is None or action is None:
        return
    ad = rig.animation_data or rig.animation_data_create()
    previous = ad.action
    if previous is not None and previous is not action and not previous.get("is_slot_symbol"):
        previous.use_fake_user = True          # keep the user's own Action alive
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
        if not only_slot_symbol or ad.action.get("is_slot_symbol"):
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
    if act is not None and act.get("is_slot_symbol"):
        return act
    return None


# ---------------------------------------------------------------------------
# Markers & Metadata
# ---------------------------------------------------------------------------
def _marker_frames():
    return (
        ("Idle_Start", 1),
        ("Win_Trigger", WIN_START),
        ("Win_Impact", WIN_START + round(WIN_IMPACT_T * WIN_DURATION)),
        ("Win_Return", WIN_START + round(WIN_RETURN_T * WIN_DURATION)),
        ("Loop_End", TOTAL_FRAMES),
    )


def _has_scene_markers(scene):
    present = {(m.name, m.frame) for m in scene.timeline_markers}
    return all(item in present for item in _marker_frames())


def _add_scene_markers(scene):
    """(Re)creates only this add-on's markers; the user's other markers are never touched."""
    ours = {name for name, _f in _marker_frames()}
    for marker in [m for m in scene.timeline_markers if m.name in ours]:
        scene.timeline_markers.remove(marker)
    for name, frame in _marker_frames():
        scene.timeline_markers.new(name, frame=frame)


def _setup_action_metadata(action, style_name):
    action["is_slot_symbol"] = True
    action["style_name"] = style_name
    action["generator_version"] = ADDON_VERSION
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
        ("Idle_Loop", 1),
        ("Win_Trigger", WIN_START),
        ("Win_Impact", WIN_START + round(WIN_IMPACT_T * WIN_DURATION)),
        ("Win_Return", WIN_START + round(WIN_RETURN_T * WIN_DURATION)),
        ("Action_End", TOTAL_FRAMES),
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


def _ensure_slot_and_channelbag(rig, action):
    slot = next(
        (s for s in action.slots
         if s.target_id_type in {"OBJECT", "UNSPECIFIED"} and s.name_display == rig.name),
        None,
    )
    if slot is None:
        slot = action.slots.new(id_type="OBJECT", name=rig.name)
    if hasattr(anim_utils, "action_ensure_channelbag_for_slot"):
        channelbag = anim_utils.action_ensure_channelbag_for_slot(action, slot)
    else:
        layer = action.layers[0] if len(action.layers) > 0 else action.layers.new(name="Base")
        strip = layer.strips[0] if len(layer.strips) > 0 else layer.strips.new(type="KEYFRAME")
        channelbag = strip.channelbag(slot, ensure=True)
    return slot, channelbag


def _bake_curves(rig, action, samples, velocities):
    """
    Writes one key per frame with ALIGNED handles set from the analytic per-frame velocity.
    Cubic Hermite with exact tangents: ~45x lower sub-frame error than AUTO_CLAMPED, so a game running
    at 60/120 fps sees no flat-spot hitches at oscillation peaks. Everything uses foreach_set (fast).
    """
    slot, channelbag = _ensure_slot_and_channelbag(rig, action)
    n = len(samples)
    for prop_index, prop in enumerate(_ROOT_PROPS):
        data_path = f'pose.bones["{ROOT_BONE}"].{prop}'
        for axis in range(3):
            if hasattr(channelbag.fcurves, "ensure"):
                fc = channelbag.fcurves.ensure(data_path, index=axis, group_name=ROOT_BONE)
            else:
                fc = channelbag.fcurves.find(data_path, index=axis)
                if fc is None:
                    fc = channelbag.fcurves.new(data_path, index=axis, group_name=ROOT_BONE)
            if hasattr(fc, "auto_smoothing"):
                fc.auto_smoothing = "NONE"
            fc.extrapolation = "CONSTANT"

            flat_idx = prop_index * 3 + axis
            co = [0.0] * (2 * n)
            hl = [0.0] * (2 * n)
            hr = [0.0] * (2 * n)
            for i, (frame, pose) in enumerate(samples):
                y = pose[flat_idx]
                dy = velocities[i][flat_idx] * _HANDLE_DT
                co[2 * i] = float(frame)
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
    return slot


def _evaluate_style_samples(style, travel_y, idle_intensity, win_intensity, squash_intensity):
    """Pre-evaluates all frames + analytic velocities before touching bpy.data (atomic)."""
    variant = IDLE_STYLES.index(style) + 1
    args = (travel_y, idle_intensity, win_intensity, squash_intensity)
    h = 1e-3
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


def _bake_single_style(rig, style, settings):
    samples, velocities = _evaluate_style_samples(
        style, settings.win_travel_y, settings.idle_intensity,
        settings.win_intensity, settings.squash_intensity,
    )
    return _commit_style_action(rig, style, samples, velocities)


# ---------------------------------------------------------------------------
# Scene helpers
# ---------------------------------------------------------------------------
def _configure_scene(scene):
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    if not _has_scene_markers(scene):
        _add_scene_markers(scene)


def _apply_playback_range(scene, mode):
    """Blender playback: last frame of a loop equals the first, so loops stop one frame early (no hitch)."""
    ranges = {
        "IDLE": (1, IDLE_PERIOD),
        "WIN": (WIN_START, TOTAL_FRAMES),
        "FULL": (1, TOTAL_FRAMES - 1),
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
    """Bakes the selected style (or all, if Sync All) and binds it on the rig."""
    rig = _get_rig()
    if rig is None:
        settings.status = "Create the rig first"
        return False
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
            if _get_rig() is not None:
                _preview_style(context, self, also_sync_all=False)
        except Exception as exc:
            traceback.print_exc()
            self.status = f"ERROR: {exc}"
    _run_guarded(_do)


def _on_setting_changed(self, context):
    if not self.live_preview:
        return

    def _do():
        try:
            if _get_rig() is not None:
                _preview_style(context, self, also_sync_all=self.live_sync_all)
        except Exception as exc:
            traceback.print_exc()
            self.status = f"ERROR: {exc}"
    _run_guarded(_do)


def _on_live_toggled(self, context):
    if self.live_preview:
        _on_setting_changed(self, context)


def _on_range_changed(self, context):
    if context and context.scene:
        _apply_playback_range(context.scene, self.playback_range)


# ---------------------------------------------------------------------------
# Rig creation & batch generation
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
    scene = context.scene
    _configure_scene(scene)
    _add_scene_markers(scene)
    rig.pose.bones[ROOT_BONE].rotation_mode = "XYZ"
    custom_action, custom_slot = _capture_custom_action(rig)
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
            _restore_custom_action(rig, custom_action, custom_slot)
        raise

    if custom_action is not None:
        _restore_custom_action(rig, custom_action, custom_slot)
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
        name="Live-sync all 40", description="Live edits re-bake every style, not just the previewed one",
        default=False, update=_on_setting_changed,
    )
    playback_range: EnumProperty(
        name="Loop",
        items=(
            ("IDLE", "Idle", "Loop the idle cycle (frames 1-50)"),
            ("WIN", "Win", "Play the win section (frames 51-151)"),
            ("FULL", "Full", "Idle + Win (frames 1-150, seamless)"),
        ),
        default="FULL", update=_on_range_changed,
    )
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
    bl_description = "Bake and show the selected style"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        settings = context.scene.slot_symbol_settings
        try:
            if not _preview_style(context, settings):
                self.report({"WARNING"}, settings.status)
                return {"CANCELLED"}
        except Exception as exc:
            traceback.print_exc()
            settings.status = f"ERROR: {exc}"
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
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
        if settings.live_preview and _get_rig() is not None:
            _preview_style(context, settings, also_sync_all=settings.live_sync_all)
        settings.status = f"{self.preset.title()} feel"
        return {"FINISHED"}


class SLOTSYMBOL_OT_bake_all(Operator):
    bl_idname = "slotsymbol.bake_all"
    bl_label = "Bake All 40"
    bl_description = "Bake every style into its own Action (in place: NLA strips and references are kept)"
    bl_options = {"REGISTER", "UNDO"}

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
        rig = _get_rig()

        if rig is None:
            col = layout.column()
            col.scale_y = 1.6
            col.operator("slotsymbol.create_symbol", text="Create Rig & Cube", icon="ADD")
            layout.label(text="Start here — one bone, one cube", icon="INFO")
            return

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
        row.operator("slotsymbol.bake_all", text="Bake All 40", icon="RENDER_ANIMATION")

        if settings.status and settings.status != "Ready":
            row = layout.row()
            row.alert = settings.status.startswith("ERROR")
            row.label(text=settings.status, icon="ERROR" if row.alert else "CHECKMARK")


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
        return _get_rig() is not None

    def draw(self, context):
        layout = self.layout
        settings = context.scene.slot_symbol_settings
        active = _get_active_preview_action(_get_rig())
        layout.prop(settings, "live_sync_all")
        row = layout.row(align=True)
        row.label(text=active.name if active else "No preview bound", icon="LINKED" if active else "UNLINKED")
        row.operator("slotsymbol.unlink_preview", text="", icon="X")
        layout.operator("slotsymbol.reset_settings", icon="LOOP_BACK")
        col = layout.column(align=True)
        col.enabled = False
        col.label(text=f"Idle 1–{WIN_START} · Win {WIN_START}–{TOTAL_FRAMES} · {FPS} fps")
        col.label(text="Unity: clip 1–51 loop, 51–151 one-shot")


_CLASSES = (
    SlotSymbolSettings,
    SLOTSYMBOL_OT_create_symbol,
    SLOTSYMBOL_OT_preview,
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
    if not hasattr(bpy.types.Scene, "slot_symbol_settings"):
        bpy.types.Scene.slot_symbol_settings = PointerProperty(type=SlotSymbolSettings)


def unregister():
    try:
        if hasattr(bpy.data, "objects"):
            _unlink_preview_action(bpy.data.objects.get(RIG_NAME), only_slot_symbol=True, reset_pose=True)
    except Exception:
        pass
    if hasattr(bpy.types.Scene, "slot_symbol_settings"):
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
