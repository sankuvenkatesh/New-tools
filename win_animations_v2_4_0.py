bl_info = {
    "name": "Win Animations - Custom Text Rigs + 50 Variations",
    "author": "Venkatesh Sanku",
    "version": (2, 4, 0),
    "blender": (5, 2, 0),
    "location": "View3D > Sidebar (N) > Win Anim",
    "description": "Build 1-2 row text rigs from any letters + 50 Entry / Loop / Exit animations",
    "category": "Animation",
}

# Changes in 2.4.0  (tested in Blender 5.2.4 LTS, headless: 6 rigs x 50 variations, extreme-value sweeps)
#  SIX NEW VARIATIONS, EVERY VALUE TUNABLE
#  - V45 Coin Toss, V46 Magnet Snap, V47 Origami Fold, V48 Ricochet, V49 Jack In The Box, V50 March In.
#    Each has its own Entry / Loop / Exit, built on the same clip rules (rest on 29/30, 31/85, 86).
#  - New Tune panel: every motion value, the durations, letter delays and cascade orders of V45 - V50,
#    grouped Entry / Loop / Exit, with ranges and tooltips. Values are stored in the .blend.
#  - Live: changing a value rebuilds the selected variation on the enabled rigs (debounced), so you see
#    it while playing. Live off -> a "Rebuild" button appears when the action is out of date.
#  - Reset: per section, per variation, all tuning, or the Settings (Intensity / Stagger / Loop).
#    Copy / Paste the values of a variation as JSON (between scenes / files / team mates).
#  - Every action records the settings + tuned values it was built with (custom properties
#    win_anim_settings / win_anim_tune); Settings shows "Rebuild" only when actions are really stale.
#
# Changes in 2.3.0  (tested in Blender 5.2.4 LTS: 44 automated checks, 5 custom rigs, 220 actions)
#  CUSTOM RIGS
#  - Create Rig takes any text: Row 1 (top) and Row 2 (optional), an optional name, a font, size,
#    tracking and line spacing. Same rig as before: GLOBAL_MASTER > ROW1_ROOT / ROW2_ROOT > one
#    bone + mesh per letter. Letters are spaced by their real glyph width and every glyph is
#    centred on its bone, so spins / pops turn around the letter's true centre. Spaces inside a
#    row are kept. Any number of rigs; each has an Animate checkbox, select and delete buttons.
#  - Rigs from older versions (any armature with a GLOBAL_MASTER bone) are still found.
#  LOOP 31 - 85: bigger, faster, snappier - still ONE pass
#  - New snappy gesture curves o_pop / o_flick: quick rise, small follow-through, soft settle,
#    zero speed at both ends. About 1.5x the motion, 2x the peak speed, 18 instead of 24 frames
#    per letter. Delays per variation in LOOP_TIMING; master / row accents are timed to the pass.
#  - Settings > Loop Energy and Loop Speed tune the loop only (entry / exit stay as they are).
#  - Radial ripples spread by distance rank, so small texts (BIG WIN) still show the ripple.
#  UI: four clean panels - Create Rig, Animate, Settings, Library.
#
# Changes in 2.2.0  (tested in Blender 5.2.4 LTS: install, rigs, 132 actions, every frame, FBX)
#  LOOP DELAYS PER ANIMATION
#  - LOOP_TIMING: one table with the idle delays of every variation, chosen for the motion:
#    ripples / breaths start in the middle (or by distance from the centre) with both words
#    together, sweeps and waves run in reading order with a word beat, sparkles run in random
#    order, camera moves keep a small drag. Delays are no longer squeezed by a fixed cap - they
#    are only compressed when the pass would not fit into 33 - 83.
#  - New cascade order "angle" (V21 rotating wave runs clockwise around the text).
#  - Random loop orders use a fresh seed per build, so a rebuild gives the identical animation.
#  SMOOTHNESS
#  - kick() eases in (KICK_ONSET) - word / master accents no longer jump to full speed in one
#    frame (was a visible 1-frame pop in V1, V2, V8, V9, V13, V19, V23, V32 ...).
#  - V8 entry spin overshoots on one spring instead of a separate kick (no jolt on frame 21).
#  - V2 loop hop: longer crouch / soft take-off and landing; V13 exit: no stretch pop on frame 87.
#  - Loop accents (heartbeat, twinkle, re-ink, recoil) have softer onsets.
#
# Changes in 2.1.0:
#  LOOP (31 - 85) - plays ONCE
#  - Every variation's idle is now a single pass: each letter performs its gesture exactly once
#    (no 2nd wave, no 2-3 sine cycles), staggered so it travels through the text like one wave.
#    Gestures are slower and longer (most letters get 30+ frames) and start / end on rest
#    with zero speed inside 33 - 83, so 31 == 85 is flat and the engine loop is seamless.
#  - All 44 idles live in one place (_loop_v1 ... _loop_v44, built on loop_windows / bake_loop).
#  - No net rotation inside a loop (no 360 flips that end on 360 while the border key is 0).
#  ENTRY / EXIT - letter delays you can see
#  - Entry cascade 1.6 frames per letter + 2 frame word beat, spread up to 13 frames (was ~0.8
#    frames per letter, squeezed into 9). Explicit cascades of V4, V8, V13, V21, V32 - V44 widened.
#  - Exit: both lines leave together, letter by letter (1 frame gap, up to 5 frames). V4, V8, V19,
#    V33, V36 and V43 exits had no per-letter delay at all - now they do. V33 letters also pop in
#    one by one during the dolly rush.
#  - V2: the last bounce squash no longer pops into rest on frame 30.
#  UI
#  - One compact panel: rig rows (enable / status / Create), variation picker with < > arrows and
#    "Apply on select", big Apply button, Entry / Loop / Exit / All preview with the active section
#    highlighted. Settings and Library (build all, verify, every variation) are collapsible.
#
# Changes in 2.0.0:
#  ANIMATION
#  - All 12 animations re-timed with the principles of animation, and 12 new ones (V13 - V24).
#  - Overlapping action done right: every letter now has the SAME duration and the cascade only
#    offsets it (before, all letters had to arrive on one frame, so late letters were rushed).
#    The cascade runs in reading order with an extra beat before the next word (MASSIVE ... WIN!).
#  - Springs, follow-through and drag are real damped motion (baked), squash & stretch keeps the
#    volume, rotations and pops happen around the letter centre, flights travel on arcs.
#  - No dead holds any more: the entry keeps settling right up to frame 30 and the idle eases in
#    over LOOP_RAMP frames (it used to sit completely still for 7-12 frames around frame 30).
#  - Seamless loop: speed is zero on 30 / 31 / 85 / 86, so ENTRY > LOOP > LOOP > EXIT never kinks.
#  - Word parent bones (MASSIVE_ROOT, WIN_ROOT) are now animated for word-level accents and keyed
#    to rest in every action, so switching actions never leaves a stale word pose behind.
#  - Panel: Intensity (exaggeration) and Stagger sliders, a variation picker, section preview
#    (play Entry / Loop / Exit), timeline markers.
#  BUG FIXES
#  - ELASTIC keys had amplitude 0, which makes Blender cancel the wobble: letters snapped into
#    place in 1-2 frames (V1, V5, V7, V8, V9). Amplitude is now set per channel.
#  - New bones are QUATERNION by default, so Euler keys did nothing until a build switched them;
#    the rig creator and Apply now set XYZ.
#  - Letter mesh names clashed between the three rigs (I1_MESH.001 ...): now prefixed per rig.
#  - The V4 camera shake was random noise on every 2nd frame (jittery); now a damped shake.
#  - Word parent bones were missing from the axis detection and from Verify.
#  - Keys are written in bulk, flat runs are removed (much smaller actions, faster builds).

import bpy
import json
import math
import random
import re
import time
import traceback

# ============================================================
# CONSTANTS
# ============================================================

# Quick texts for the Create box (Row 1, Row 2). Any text works - these only fill the fields.
RIG_PRESETS = [("BIG", "WIN"), ("HUGE", "WIN"), ("MEGA", "WIN"), ("MASSIVE", "WIN"), ("EPIC", "WIN"),
               ("SUPER", "WIN"), ("ULTRA", "WIN"), ("JACKPOT", ""), ("FREE", "SPINS"), ("BONUS", "")]

# Manual axis mapping. It is only used when "Auto-detect bone axes" is switched
# off in the panel (or when a bone's axes can not be worked out).
# Each value is the index of the bone-LOCAL axis: 0 = X, 1 = Y, 2 = Z.
AX_SIDE, AX_DEPTH, AX_UP = 0, 1, 2
ROT_PITCH, ROT_ROLL, ROT_YAW = 0, 1, 2
SORT_LEFT_TO_RIGHT = True

# Clip layout - identical for all variations
#   ENTRY  F_START      .. F_ENTRY_END   (1 .. 30)
#   LOOP   F_LOOP_START .. F_IDLE_END    (31 .. 85)   first and last frame = same pose
#   EXIT   F_EXIT_START .. F_END         (86 .. 100)  first frame = same pose as loop end
F_START, F_ENTRY_END = 1, 30
F_LOOP_START, F_IDLE_END = 31, 85
F_EXIT_START, F_END = 86, 100
HIDDEN = 0.001

# Rig creator layout (defaults of the Create box)
LETTER_SPACING = 1.0     # monospaced pitch used by the offline tests only
LINE_HEIGHT = 1.25       # distance between Row 1 and Row 2 (at letter size 0.9)
LETTER_SIZE = 0.9
LETTER_CENTER = 0.5      # height of the middle of a letter above its bone
LETTER_EXTRUDE = 0.05
BONE_LENGTH = 0.5

# TIMING & SPACING (frames, designed for 30 fps). Every animation reads these.
ENTRY_LEAD = 1.0          # frames before the first letter moves
ENTRY_GAP = 1.6           # frames between two letters of a cascade (overlapping action)
ENTRY_WORD_BEAT = 2.0     # extra beat before the next word starts (MASSIVE ... WIN!)
ENTRY_STAGGER_MAX = 13.0  # a whole cascade never spreads over more frames than this
EXIT_GAP = 1.0
EXIT_WORD_BEAT = 0.0
EXIT_STAGGER_MAX = 5.0    # exits are 15 frames: both lines leave together, letter by letter
ANTIC = 3.0               # anticipation (wind-up) frames before an exit action
LOOP_RAMP = 7.0           # frames the idle needs to ease out of / back into the rest pose
BACK_OVERSHOOT = 1.9      # overshoot of Blender's BACK keyframe easing
PIVOT_H = LETTER_CENTER   # pops, spins and flips turn around the letter centre (not its foot)
HINGE_H = LETTER_CENTER + 0.36   # top edge of a letter (V16 hangs the letters from here)


# ============================================================
# EASING & MOTION MATH  (pure functions, u = 0..1)
# All of them start / end exactly on 0 / 1 and most end with zero speed, so the
# poses on the clip borders are exact and the speed there is zero.
# ============================================================

def clamp01(x):
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def seg(f, a, b):
    """0..1 progress of frame f between frame a and frame b (clamped)."""
    if b <= a:
        return 1.0 if f >= b else 0.0
    return clamp01((f - a) / float(b - a))


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(u):
    u = clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def smoother(u):
    u = clamp01(u)
    return u * u * u * (u * (6.0 * u - 15.0) + 10.0)


def linear(u):
    return clamp01(u)


def in_quad(u):
    u = clamp01(u)
    return u * u


def out_quad(u):
    u = clamp01(u)
    return 1.0 - (1.0 - u) * (1.0 - u)


def in_cubic(u):
    u = clamp01(u)
    return u * u * u


def out_cubic(u):
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def io_cubic(u):
    u = clamp01(u)
    return 4.0 * u ** 3 if u < 0.5 else 1.0 - (-2.0 * u + 2.0) ** 3 / 2.0


def in_quart(u):
    u = clamp01(u)
    return u ** 4


def out_quart(u):
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** 4


def in_expo(u):
    u = clamp01(u)
    return (2.0 ** (10.0 * u) - 1.0) / 1023.0


def out_expo(u):
    u = clamp01(u)
    return (1.0 - 2.0 ** (-10.0 * u)) / (1.0 - 2.0 ** -10.0)


def io_sine(u):
    u = clamp01(u)
    return 0.5 - 0.5 * math.cos(math.pi * u)


def out_back(u, s=1.7):
    u = clamp01(u)
    t = u - 1.0
    return 1.0 + (s + 1.0) * t * t * t + s * t * t


def in_back(u, s=1.7):
    u = clamp01(u)
    return u * u * ((s + 1.0) * u - s)


def back_out(s):
    return lambda u: out_back(u, s)


def back_in(s):
    return lambda u: in_back(u, s)


def spring(u, overshoot=0.2, peak=0.32, soft=False, taper=0.55):
    """0 -> 1 like a damped spring: fast start, ONE clear overshoot of about `overshoot`
    near u = peak, a small undershoot, then it is tapered so it lands exactly on 1 with
    zero speed at u = 1.  soft=True starts with zero speed (mass released from rest)."""
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    ov = max(1e-4, overshoot)
    w = math.pi / peak
    a = -math.log(ov) / peak
    if soft:
        osc = math.exp(-a * u) * (math.cos(w * u) + (a / w) * math.sin(w * u))
    else:
        osc = math.exp(-a * u) * math.cos(w * u)
    return 1.0 - osc * (1.0 - smoother(seg(u, taper, 1.0)))


def settle(u, cycles=2.0, decay=4.0, taper=0.5):
    """1 -> 0 damped oscillation (a released pendulum / wobble). Exactly 0 with zero speed at u = 1."""
    if u <= 0.0:
        return 1.0
    if u >= 1.0:
        return 0.0
    v = math.exp(-decay * u) * math.cos(2.0 * math.pi * cycles * u)
    return v * (1.0 - smoother(seg(u, taper, 1.0)))


_KICK_NORM = {}
KICK_ONSET = 0.18         # part of a kick spent getting up to speed (no 1-frame pops)


def _kick_raw(u, cycles, decay, onset):
    return (math.exp(-decay * u) * math.sin(2.0 * math.pi * cycles * u)
            * smoother(clamp01(u / onset)) * (1.0 - smoother(seg(u, 0.55, 1.0))))


def kick(u, cycles=1.25, decay=5.0, onset=KICK_ONSET):
    """0 -> +1 -> small recoil -> 0: the reaction to a hit (camera kick, word accent).
    Eases in over `onset` (so it never jumps to full speed in one frame), peak value is
    exactly 1, ends on 0 with zero speed."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    keyc = (cycles, decay, onset)
    if keyc not in _KICK_NORM:
        _KICK_NORM[keyc] = max(abs(_kick_raw(x / 800.0, cycles, decay, onset)) for x in range(1, 800)) or 1.0
    return _kick_raw(u, cycles, decay, onset) / _KICK_NORM[keyc]


def bump(f, c, rise, fall=None):
    """Smooth 0 -> 1 -> 0 pulse peaking on frame c. Zero outside [c - rise, c + fall]."""
    if fall is None:
        fall = rise
    if f <= c - rise or f >= c + fall:
        return 0.0
    if f <= c:
        return smoother(1.0 - (c - f) / rise)
    return smoother(1.0 - (f - c) / fall)


def hop(u):
    """Parabolic jump 0 -> 1 -> 0 (gravity arc)."""
    u = clamp01(u)
    return 4.0 * u * (1.0 - u)


def pw(t, *pts):
    """Piecewise curve:  pw(t, (t0, v0), (t1, v1, ease), (t2, v2, ease), ...)
    Every segment uses its own ease (default smooth). Holds the first / last value outside."""
    if t <= pts[0][0]:
        return pts[0][1]
    for a, b in zip(pts, pts[1:]):
        if t <= b[0]:
            ease = b[2] if len(b) > 2 else smooth
            u = (t - a[0]) / float(b[0] - a[0]) if b[0] > a[0] else 1.0
            return a[1] + (b[1] - a[1]) * ease(u)
    return pts[-1][1]


def bounce_drop(u, bounces=2, rest=0.3):
    """Height 1 -> 0 of a dropped ball (u 0..1): a free fall, then `bounces` hops, each
    `rest` times as high. Returns (height, [impact times as u])."""
    times = [1.0]                                   # fall from height 1 takes "1"
    for k in range(1, bounces + 1):
        times.append(2.0 * math.sqrt(rest ** k))    # air time of bounce k
    total = sum(times)
    impacts, acc = [], 0.0
    for d in times:
        acc += d
        impacts.append(acc / total)
    u = clamp01(u)
    if u >= 1.0:
        return 0.0, impacts
    t = u * total
    if t < times[0]:
        x = t / times[0]
        return 1.0 - x * x, impacts
    t -= times[0]
    for k in range(1, bounces + 1):
        d = times[k]
        if t < d:
            x = t / d
            return (rest ** k) * 4.0 * x * (1.0 - x), impacts
        t -= d
    return 0.0, impacts


def noise1(f, seed=0.0):
    """Smooth deterministic noise (-1..1): a sum of incommensurate sines."""
    return (math.sin(f * 1.31 + seed * 2.1) * 0.5 + math.sin(f * 2.17 + seed * 5.3) * 0.3
            + math.sin(f * 3.73 + seed * 1.7) * 0.2)


def ddf(fn, f, h=0.5):
    """Speed (per frame) of a scalar curve fn(f)."""
    return (fn(f + h) - fn(f - h)) / (2.0 * h)


def stretch_of(speed, k=1.0, lo=0.75, hi=1.45):
    """Squash & stretch factor from a speed: fast = longer along the motion."""
    return max(lo, min(hi, 1.0 + k * abs(speed)))


def env(f):
    """Idle envelope: 0 on frame 31, eases to 1 over LOOP_RAMP frames, back to 0 on frame 85.
    Zero value AND zero speed on both ends -> perfectly seamless loop seam."""
    return smoother(seg(f, F_LOOP_START, F_LOOP_START + LOOP_RAMP)) * \
        smoother(clamp01((F_IDLE_END - f) / LOOP_RAMP))


def loop_u(f):
    return (f - F_LOOP_START) / float(F_IDLE_END - F_LOOP_START)


def lwave(f, cycles, phase=0.0):
    """Idle sine with a whole number of cycles over the loop, eased in / out by env()."""
    return env(f) * math.sin(2.0 * math.pi * cycles * loop_u(f) - phase)


def lwave2(f, cycles, phase=0.0):
    """Like lwave, but a cosine-shaped bob that rests between moves (0..1, never negative)."""
    return env(f) * (0.5 - 0.5 * math.cos(2.0 * math.pi * cycles * loop_u(f) - phase))


# ============================================================
# TRANSFORM HELPERS
# All vectors are written in "logical" order: (side, depth, up) = world (X, Y, Z).
# key() converts them to the pose-bone channels of every bone.
# ============================================================

def LOC(up=0.0, side=0.0, depth=0.0):
    return (side, depth, up)


def ROT(pitch=0.0, roll=0.0, yaw=0.0):
    # pitch = around the side axis (X), roll = around the depth axis (Y), yaw = around the up axis (Z)
    return (math.radians(pitch), math.radians(roll), math.radians(yaw))


def SCL(s=1.0, up=1.0, side=1.0, depth=None):
    if depth is None:
        depth = side
    return (s * side, s * depth, s * up)


def SQ(s=1.0, stretch=1.0):
    """Uniform scale s with a VOLUME-PRESERVING vertical stretch (>1) / squash (<1)."""
    st = max(0.05, stretch)
    k = 1.0 / math.sqrt(st)
    return (s * k, s * k, s * st)


def SQX(s=1.0, stretch=1.0):
    """Uniform scale s with a volume-preserving horizontal (side) stretch / squash."""
    st = max(0.05, stretch)
    k = 1.0 / math.sqrt(st)
    return (s * st, s * k, s * k)


def vadd(*vs):
    out = [0.0, 0.0, 0.0]
    for v in vs:
        if v is not None:
            out[0] += v[0]
            out[1] += v[1]
            out[2] += v[2]
    return tuple(out)


REST_LOC, REST_ROT, REST_SCL = LOC(), ROT(), SCL()
SMOOTH = ("BEZIER", "AUTO", 0.0)
STEP = ("CONSTANT", "AUTO", 0.0)


def S(interp, ease="EASE_OUT", period=0.4):
    return (interp, ease, period)
# ============================================================
# EXACT AXIS CONVERSION  (pure Python 3x3 math, M[row][col])
# ============================================================

def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mt(a):
    return [[a[j][i] for j in range(3)] for i in range(3)]


def _mv(a, v):
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


def _det3(a):
    return (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
            - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
            + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))


def _rx(a):
    c, s = math.cos(a), math.sin(a)
    return [[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]]


def _ry(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]]


def _rz(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]


def _euler_to_mat(e):
    """Blender 'XYZ' Euler (X is applied first, then Y, then Z) -> Rz * Ry * Rx."""
    return _mm(_rz(e[2]), _mm(_ry(e[1]), _rx(e[0])))


_TWO_PI = 2.0 * math.pi


def _near(angle, ref):
    """angle + k * 360 deg, choosing k so the result is as close as possible to ref."""
    return angle + _TWO_PI * round((ref - angle) / _TWO_PI)


def _mat_to_euler_near(M, ref):
    """'XYZ' Euler angles of the rotation matrix M that are closest to `ref`.
    Both Euler solutions are tried and every angle is shifted by whole turns, so the
    winding the animator asked for (360 / 540 degree spins ...) is kept."""
    cy = math.hypot(M[0][0], M[1][0])
    cands = []
    if cy > 1e-8:
        cands.append((math.atan2(M[2][1], M[2][2]),
                      math.atan2(-M[2][0], cy),
                      math.atan2(M[1][0], M[0][0])))
        cands.append((math.atan2(-M[2][1], -M[2][2]),
                      math.atan2(-M[2][0], -cy),
                      math.atan2(-M[1][0], -M[0][0])))
    else:
        # gimbal lock (y = +-90 deg): only x -/+ z is defined, keep z of the reference
        y = math.copysign(math.pi / 2.0, -M[2][0])
        z = ref[2]
        xb = math.atan2(-M[1][2], M[1][1])
        cands.append((xb + z if y > 0.0 else xb - z, y, z))
    best, best_d = None, None
    for c in cands:
        t = tuple(_near(c[i], ref[i]) for i in range(3))
        d = sum((t[i] - ref[i]) ** 2 for i in range(3))
        if best is None or d < best_d:
            best, best_d = t, d
    return best


def _snap(vec, one=False):
    """Remove float noise (1e-17 ...) so rest poses are exactly 0 / 1."""
    base = 1.0 if one else 0.0
    return tuple((base if abs(c - base) < 1e-12 else c) + 0.0 for c in vec)


def _clean_axis_value(x):
    if abs(x) < 1e-9:
        return 0.0
    if abs(abs(x) - 1.0) < 1e-9:
        return math.copysign(1.0, x)
    return x


# Everything the builders "key" is collected here first and written to the
# Action in one go afterwards (see write_action).
TRACK = {}    # (bone name, property) -> {frame: ((x, y, z), style)}
AXINFO = {}   # bone name -> axis information (see _bone_frame / _manual_info)


def _manual_info():
    return {"auto": False,
            "loc": ((AX_SIDE, 1.0), (AX_DEPTH, 1.0), (AX_UP, 1.0)),
            "rot": ((ROT_PITCH, 1.0), (ROT_ROLL, 1.0), (ROT_YAW, 1.0))}


def _manual_convert(vec, amap, scale=False):
    out = [1.0, 1.0, 1.0] if scale else [0.0, 0.0, 0.0]
    for k in range(3):
        out[amap[k][0]] = vec[k]
    return tuple(out)


def _bone_frame(armature, pb):
    """Orientation of a pose bone in the world.
    A    : 3x3 matrix whose columns are the bone's local X/Y/Z axes in world space
           (orthonormal: a rotation, or a rotation + mirror)
    perm : which bone axis (index, sign) lies along world X (side), Y (depth), Z (up)
    det  : +1 for a rotation, -1 for a mirrored frame
    Returns None when the frame is sheared or not lined up with the world axes."""
    try:
        mw = armature.matrix_world
        ml = pb.bone.matrix_local
        cols, lens = [], []
        for j in range(3):
            a = [ml[r][j] for r in range(3)]
            w = [mw[r][0] * a[0] + mw[r][1] * a[1] + mw[r][2] * a[2] for r in range(3)]
            ln = math.sqrt(w[0] * w[0] + w[1] * w[1] + w[2] * w[2])
            if ln < 1e-9:
                return None
            cols.append([c / ln for c in w])
            lens.append(ln)
        A = [[_clean_axis_value(cols[j][r]) for j in range(3)] for r in range(3)]
        G = _mm(_mt(A), A)
        if max(abs(G[i][j] - (1.0 if i == j else 0.0)) for i in range(3) for j in range(3)) > 1e-3:
            return None                                   # sheared / non-uniform scale
        perm, used = [], set()
        for k in range(3):                                # world X, Y, Z
            best, score = None, 0.0
            for j in range(3):
                if j not in used and abs(A[k][j]) > score:
                    best, score = j, abs(A[k][j])
            if best is None or score < 0.85:
                return None
            used.add(best)
            perm.append((best, 1.0 if A[k][best] > 0.0 else -1.0))
        # exact: the bone axes lie exactly on the world axes (a signed permutation matrix)
        exact = all(abs(A[k][j] - (perm[k][1] if j == perm[k][0] else 0.0)) < 1e-9
                    for k in range(3) for j in range(3))
        return {"auto": True, "A": A, "At": _mt(A), "perm": tuple(perm), "exact": exact,
                "det": 1.0 if _det3(A) > 0.0 else -1.0, "sidelen": lens[perm[0][0]]}
    except Exception as err:
        print("WARNING bone frame:", err)
        return None


def _loc_to_local(info, v):
    """World-aligned displacement (side, depth, up) -> pose-bone location:  t = A^T * v."""
    if not info["auto"]:
        return _snap(_manual_convert(v, info["loc"]))
    return _snap(_mv(info["At"], v))


def _scl_to_local(info, v):
    """Scale along the world axes -> scale along the bone axes that lie on them."""
    if not info["auto"]:
        return _snap(_manual_convert(v, info["loc"], True), True)
    out = [1.0, 1.0, 1.0]
    for k in range(3):
        out[info["perm"][k][0]] = v[k]
    return _snap(out, True)


def _rot_to_local(info, v):
    """World-axis rotation (pitch about X, roll about Y, yaw about Z; Euler XYZ) ->
    pose-bone 'XYZ' Euler:   R_bone = A^T * R_world * A,  then back to Euler angles."""
    if not info["auto"]:
        return _snap(_manual_convert(v, info["rot"]))
    nonzero = sum(1 for c in v if abs(c) > 1e-12)
    if nonzero == 0:
        return (0.0, 0.0, 0.0)
    ref = [0.0, 0.0, 0.0]
    for k in range(3):
        j, sgn = info["perm"][k]
        ref[j] = sgn * info["det"] * v[k]        # exact for a single-axis rotation on aligned bones
    if nonzero == 1 and info["exact"]:
        return _snap(ref)
    Rw = _euler_to_mat(v)
    Rb = _mm(info["At"], _mm(Rw, info["A"]))
    return _snap(_mat_to_euler_near(Rb, ref))


def _record(bone_name, prop, frame, vec, style):
    TRACK.setdefault((bone_name, prop), {})[frame] = (vec, style)


def key(bone, frame, loc=None, rot=None, scl=None, style=SMOOTH):
    frame = int(round(frame))
    info = AXINFO.get(bone.name)
    if info is None:
        info = _manual_info()
    if loc is not None:
        _record(bone.name, "location", frame, _loc_to_local(info, loc), style)
    if rot is not None:
        _record(bone.name, "rotation_euler", frame, _rot_to_local(info, rot), style)
    if scl is not None:
        _record(bone.name, "scale", frame, _scl_to_local(info, scl), style)


def key_all(bone, frame, loc=None, rot=None, scl=None, style=SMOOTH):
    key(bone, frame,
        REST_LOC if loc is None else loc,
        REST_ROT if rot is None else rot,
        REST_SCL if scl is None else scl, style)


_BORDER_FRAMES = (F_ENTRY_END, F_LOOP_START, F_IDLE_END, F_EXIT_START)
_BORDER_SET = frozenset(_BORDER_FRAMES)


def ensure_boundaries(bones):
    """Every channel of every bone gets a key (rest pose) on the four clip borders
    30 / 31 / 85 / 86. This makes entry-end, loop-start, loop-end and exit-start identical
    and explicit, and gives every action the same set of channels."""
    for b in bones:
        for prop, rest in (("location", (0.0, 0.0, 0.0)),
                           ("rotation_euler", (0.0, 0.0, 0.0)),
                           ("scale", (1.0, 1.0, 1.0))):
            frames = TRACK.setdefault((b.name, prop), {})
            for f in _BORDER_FRAMES:
                frames[f] = (rest, SMOOTH)


def bake(bone, f0, f1, fn, style=SMOOTH):
    """Key fn(f) -> (loc, rot, scl) on every frame f0..f1 (None = rest pose).
    The four border frames are always the exact rest pose (see ensure_boundaries)."""
    for f in range(int(f0), int(f1) + 1):
        if f in _BORDER_SET:
            continue
        loc, rot, scl = fn(f)
        key_all(bone, f, loc, rot, scl, style)


def pivot(rot=None, scl=None, h=None):
    """Location that makes a rotation / scale happen around the point h above the bone
    (the letter centre by default) instead of around the bone head (the letter's foot).
    Pose bones apply  location + R * S * p,  so  loc = p - R * S * p  keeps p in place."""
    if h is None:
        h = PIVOT_H
    p = [0.0, 0.0, h]
    if scl is not None:
        p2 = [scl[0] * p[0], scl[1] * p[1], scl[2] * p[2]]
    else:
        p2 = p
    if rot is not None and any(abs(c) > 1e-12 for c in rot):
        p2 = _mv(_euler_to_mat(rot), p2)
    return (p[0] - p2[0], p[1] - p2[1], p[2] - p2[2])


def sample(bone, f0, f1, step, fn, style=SMOOTH):
    for f in list(range(f0, f1, step)) + [f1]:
        loc, rot, scl = fn(f)
        key(bone, f, loc, rot, scl, style)


def tpos(i, n):
    return i / float(n - 1) if n > 1 else 0.0


def alt(i):
    return -1.0 if i % 2 else 1.0


# ============================================================
# WORDS AND LETTER POSITIONS
# ============================================================

CTX = {"wx": {}, "wz": {}, "k": {}, "center": 0.0, "span": 0.0, "cz": 0.0,
       "gc": {}, "gspan": {}, "gpos": {}, "groups": [], "roots": [], "wroots": [],
       "rel": {}, "exag": 1.0, "stagger": 1.0, "loop_energy": 1.0, "loop_speed": 1.0, "tune": {}}


def _is_letter_bone(pb):
    n = pb.name
    return n != "GLOBAL_MASTER" and not n.endswith("_ROOT") and n.endswith("_BONE")


def _world_pos(armature, pb):
    mw = armature.matrix_world
    h = pb.bone.head_local
    return tuple(mw[r][0] * h[0] + mw[r][1] * h[1] + mw[r][2] * h[2] + mw[r][3] for r in range(3))


def _split_rows(items, pos):
    """Letters that have no word parent bone: split them into text rows by their height."""
    if len(items) < 2:
        return [list(items)]
    xs = sorted(pos(b)[0] for b in items)
    gaps = sorted(b - a for a, b in zip(xs, xs[1:]) if b - a > 1e-6)
    typical = gaps[len(gaps) // 2] if gaps else 1.0
    tol = max(0.5 * typical, 1e-3)
    rows = []
    for b in sorted(items, key=lambda p: -pos(p)[2]):
        z = pos(b)[2]
        if rows and abs(z - rows[-1][0]) <= tol:
            rows[-1][1].append(b)
        else:
            rows.append([z, [b]])
    return [r[1] for r in rows]


def get_word_groups(armature):
    """[(root bone or None, [letter bones left -> right]), ...] in reading order:
    the top word first, then the words below it.  A word is every letter that shares the
    same parent bone (MASSIVE_ROOT, WIN_ROOT ...). Letters that hang directly on
    GLOBAL_MASTER are split into text rows by their height instead."""
    like = [pb for pb in armature.pose.bones if _is_letter_bone(pb)]
    carriers = {pb.parent.name for pb in like if pb.parent is not None}
    letters = [pb for pb in like if pb.name not in carriers]    # a bone that carries letters is a word parent
    if not letters:
        return []
    pos = {pb.name: _world_pos(armature, pb) for pb in letters}
    by_parent, order = {}, []
    for pb in letters:
        p = pb.parent
        pkey = p.name if (p is not None and p.name != "GLOBAL_MASTER") else None
        if pkey not in by_parent:
            by_parent[pkey] = []
            order.append(pkey)
        by_parent[pkey].append(pb)
    groups = []
    for pkey in order:
        members = by_parent[pkey]
        if pkey is None:
            for row in _split_rows(members, lambda b: pos[b.name]):
                groups.append([None, row])
        else:
            groups.append([armature.pose.bones.get(pkey), members])
    if SORT_LEFT_TO_RIGHT:
        for g in groups:
            g[1].sort(key=lambda b: pos[b.name][0])

        def gkey(g):
            zs = [pos[b.name][2] for b in g[1]]
            xs = [pos[b.name][0] for b in g[1]]
            return (-round(sum(zs) / len(zs), 3), round(sum(xs) / len(xs), 3))
        groups.sort(key=gkey)
    return [(r, ls) for r, ls in groups]


def get_letter_bones(armature):
    """All letter bones in reading order (top word first, each word left to right)."""
    return [b for _root, ls in get_word_groups(armature) for b in ls]


def prepare_context(armature, letters, master=None, auto_axes=True, groups=None,
                    exag=1.0, stagger=1.0, loop_energy=1.0, loop_speed=1.0, tune_values=None):
    CTX["wx"], CTX["wz"], CTX["k"], CTX["center"], CTX["span"], CTX["cz"] = {}, {}, {}, 0.0, 0.0, 0.0
    CTX["tune"] = dict(tune_values or {})
    CTX["gc"], CTX["gspan"], CTX["gpos"], CTX["rel"] = {}, {}, {}, {}
    CTX["exag"], CTX["stagger"] = float(exag), float(stagger)
    CTX["loop_energy"], CTX["loop_speed"] = float(loop_energy), max(0.25, float(loop_speed))
    if groups is None:
        groups = get_word_groups(armature)
    CTX["groups"] = groups
    CTX["wroots"] = [r for r, _ in groups]
    CTX["roots"] = [r for r in CTX["wroots"] if r is not None]
    AXINFO.clear()
    for pb in ([master] if master is not None else []) + CTX["roots"] + list(letters):
        fr = _bone_frame(armature, pb) if auto_axes else None
        AXINFO[pb.name] = fr if fr is not None else _manual_info()
    try:
        mw = armature.matrix_world
        for pb in letters:
            h = pb.bone.head_local
            CTX["wx"][pb.name] = mw[0][0] * h[0] + mw[0][1] * h[1] + mw[0][2] * h[2] + mw[0][3]
            CTX["wz"][pb.name] = mw[2][0] * h[0] + mw[2][1] * h[1] + mw[2][2] * h[2] + mw[2][3]
            info = AXINFO[pb.name]
            if info["auto"]:
                # world distance -> armature units (the sign is handled by the axis conversion)
                CTX["k"][pb.name] = 1.0 / info["sidelen"] if info["sidelen"] > 1e-9 else 1.0
            else:
                ml = pb.bone.matrix_local
                axis = [ml[r][AX_SIDE] for r in range(3)]      # bone axis that carries "side"
                dir_x = mw[0][0] * axis[0] + mw[0][1] * axis[1] + mw[0][2] * axis[2]
                CTX["k"][pb.name] = 1.0 / dir_x if abs(dir_x) > 1e-6 else 1.0
        xs = list(CTX["wx"].values())
        zs = list(CTX["wz"].values())
        CTX["center"] = (min(xs) + max(xs)) / 2.0
        CTX["span"] = max(xs) - min(xs)
        CTX["cz"] = (min(zs) + max(zs)) / 2.0
        for pb in letters:
            kk = abs(CTX["k"][pb.name])
            CTX["rel"][pb.name] = ((CTX["wx"][pb.name] - CTX["center"]) * kk,
                                   (CTX["wz"][pb.name] - CTX["cz"]) * kk)
        for gi, (_root, ls) in enumerate(groups):
            gx = [CTX["wx"][b.name] for b in ls if b.name in CTX["wx"]]
            if not gx:
                continue
            c, sp = (min(gx) + max(gx)) / 2.0, max(gx) - min(gx)
            for k, b in enumerate(ls):
                CTX["gc"][b.name], CTX["gspan"][b.name] = c, sp
                CTX["gpos"][b.name] = (gi, k, len(ls))
    except Exception as err:
        print("WARNING prepare_context:", err)


def side_by(b, dx_world):
    return dx_world * CTX["k"].get(b.name, 1.0)


def group_info(b, i, n):
    """(index of the letter inside its word, number of letters of that word)"""
    g = CTX["gpos"].get(b.name)
    return (g[1], g[2]) if g is not None else (i, n)


def tpos_word(b, i, n):
    """0..1 position of the letter inside ITS word (tpos() counts over the whole text)."""
    k, m = group_info(b, i, n)
    return k / float(m - 1) if m > 1 else 0.0


def letter_offset(b, i, n):
    """World distance of a letter from the middle of its own word."""
    if b.name in CTX["wx"] and CTX["gspan"].get(b.name, CTX["span"]) > 1e-4:
        return CTX["wx"][b.name] - CTX["gc"].get(b.name, CTX["center"])
    k, m = group_info(b, i, n)
    return (k - (m - 1) / 2.0) * 0.5


class LI:
    """Everything an animation needs to know about one letter."""
    __slots__ = ("b", "name", "i", "n", "gi", "k", "m", "s", "sd", "a", "dx", "rx", "rz", "seed")

    def __init__(self, b, i, n):
        self.b, self.name, self.i, self.n = b, b.name, i, n
        g = CTX["gpos"].get(b.name)
        self.gi = g[0] if g is not None else 0
        self.k, self.m = group_info(b, i, n)
        self.s = 2.0 * self.k / (self.m - 1) - 1.0 if self.m > 1 else 0.0   # -1 left .. +1 right of its word
        self.sd = 0.0 if abs(self.s) < 1e-6 else math.copysign(1.0, self.s)
        self.a = alt(i)
        self.dx = side_by(b, letter_offset(b, i, n))      # distance from the word centre (bone units)
        self.rx, self.rz = CTX["rel"].get(b.name, (self.dx, 0.0))   # from the text centre
        self.seed = (i * 7919 + 13) % 1000 / 1000.0


def letter_infos(letters):
    n = len(letters)
    return [LI(b, i, n) for i, b in enumerate(letters)]


def word_count(L):
    return max(li.gi for li in L) + 1 if L else 0


def cascade(L, gap, beat, cap, order="reading", words="sequence", rng=None):
    """Start offset (frames, float) of every letter -> {name: offset}.
    order : reading | reverse | rtl | center (word centre first) | edges | random | radial | angle
    words : sequence (next word starts after the last one + beat) | together
    The cascade is squeezed so it never spreads over more than `cap` frames, and the
    panel's Stagger slider scales it. Letters keep an EVEN rhythm (fractional frames)."""
    st = CTX.get("stagger", 1.0)
    gap, beat, cap = gap * st, beat * st, cap * st
    ng = word_count(L)
    by_word = [[li for li in L if li.gi == g] for g in range(ng)]
    rmax = max([math.hypot(li.rx, li.rz) for li in L] or [1.0]) or 1.0
    rank = {}
    start = 0.0
    for g, ws in enumerate(by_word):
        if not ws:
            continue
        m = len(ws)
        c = (m - 1) / 2.0
        keys = {}
        for li in ws:
            if order == "center":
                keys[li.name] = abs(li.k - c)
            elif order == "edges":
                keys[li.name] = c - abs(li.k - c)
            elif order == "rtl":
                keys[li.name] = m - 1 - li.k              # words in order, each right to left
            elif order == "radial":                  # distance from the text centre, spread like ranks
                keys[li.name] = math.hypot(li.rx, li.rz) / rmax * max(1.0, (len(L) - 1) / 2.0)
            elif order == "angle":                   # clockwise around the text centre, from the top
                ang = (math.pi / 2.0 - math.atan2(li.rz, li.rx)) % (2.0 * math.pi)
                keys[li.name] = ang / (2.0 * math.pi) * max(1, len(L) - 1)
            else:
                keys[li.name] = li.k
        if order == "random":
            idx = list(range(m))
            (rng or random.Random(5 + g)).shuffle(idx)
            keys = {li.name: idx[li.k] for li in ws}
        if words == "together":
            start = 0.0
        for li in ws:
            rank[li.name] = start + keys[li.name] * gap
        last = max(keys.values()) * gap
        start = start + last + gap + beat
    if order == "reverse" and words == "sequence":
        top = max(rank.values()) if rank else 0.0
        rank = {k: top - v for k, v in rank.items()}         # last letter first (un-typing)
    elif order == "reverse":
        for g in range(ng):                                   # words together: right to left
            ws = [li for li in L if li.gi == g]
            if ws:
                top = max(rank[li.name] for li in ws)
                for li in ws:
                    rank[li.name] = top - rank[li.name]
    total = max(rank.values()) if rank else 0.0
    if total > cap > 0.0:
        sc = cap / total
        rank = {k: v * sc for k, v in rank.items()}
    return rank


def entry_dur(want, off, lead=ENTRY_LEAD, end=F_ENTRY_END):
    """Duration of each letter's entry so the LAST letter of the cascade still lands on `end`."""
    room = end - (F_START + lead) - max(off.values() or [0.0])
    return max(6.0, min(float(want), room))


def exit_dur(off, start=F_EXIT_START, end=F_END):
    """Duration of each letter's exit so the last letter is gone exactly on `end`."""
    return max(6.0, (end - start) - max(off.values() or [0.0]))


def word_starts(L, off):
    """First / last start offset per word -> ([first...], [last...])."""
    ng = word_count(L)
    first, last = [1e9] * ng, [-1e9] * ng
    for li in L:
        o = off[li.name]
        first[li.gi] = min(first[li.gi], o)
        last[li.gi] = max(last[li.gi], o)
    return first, last


def bake_words(f0, f1, fn):
    """Animate the word parent bones (MASSIVE_ROOT, WIN_ROOT ...): fn(f, gi) -> (loc, rot, scl).
    Rigs without word parents simply skip this word-level layer."""
    for gi, rb in enumerate(CTX["wroots"]):
        if rb is not None:
            bake(rb, f0, f1, lambda f, gi=gi: fn(f, gi))


def X():
    """Exaggeration multiplier from the panel's Intensity slider (1.0 = as designed)."""
    return CTX.get("exag", 1.0)


# ============================================================
# SHARED BUILDING BLOCKS FOR THE VARIATIONS
# ============================================================

EXIT_MIN_DUR = 9.0      # every letter gets at least this many frames to leave
ENTRY_MIN_DUR = 13.0


def entry_cascade(L, order="reading", gap=ENTRY_GAP, beat=ENTRY_WORD_BEAT, cap=ENTRY_STAGGER_MAX,
                  min_dur=ENTRY_MIN_DUR, lead=ENTRY_LEAD, words="sequence", rng=None):
    st = max(1e-3, CTX.get("stagger", 1.0))
    room = (F_ENTRY_END - F_START - lead - min_dur) / st
    return cascade(L, gap, beat, max(0.0, min(cap, room)), order, words, rng)


def exit_cascade(L, order="reading", gap=EXIT_GAP, beat=EXIT_WORD_BEAT, cap=EXIT_STAGGER_MAX,
                 words="together", rng=None):
    st = max(1e-3, CTX.get("stagger", 1.0))
    room = (F_END - F_EXIT_START - EXIT_MIN_DUR) / st
    return cascade(L, gap, beat, max(0.0, min(cap, room)), order, words, rng)


def appear(f, s0, n=3.0):
    """Hidden until s0, then grows to full size in n frames (fast start, soft landing)."""
    return pw(f, (s0, HIDDEN), (s0 + n, 1.0, out_cubic))


def vanish(f, a, b, ease=in_quad):
    return pw(f, (a, 1.0), (b, HIDDEN, ease))


def master_push(master, start=0.95):
    """Moving hold for the whole entry: the text block slowly settles into its size, so the
    picture never freezes while the last letters land."""
    bake(master, F_START, F_ENTRY_END,
         lambda f: (None, None, SCL(lerp(start, 1.0, out_cubic(seg(f, F_START, F_ENTRY_END))))))


def word_kicks_entry(L, off, D, frac=0.35, amount=0.06, dur=10.0, roll=0.0, up=0.0):
    """Word-level accent: each word parent gets a punch when its LAST letter lands."""
    _first, last = word_starts(L, off)
    x = X()

    def fn(f, gi):
        tw = F_START + ENTRY_LEAD + last[gi] + frac * D
        d = max(3.0, min(dur, F_ENTRY_END - tw))
        k = kick(seg(f, tw, tw + d))
        return (LOC(up=up * x * k) if up else None,
                ROT(roll=roll * x * k) if roll else None,
                SCL(1.0 + amount * x * k))
    bake_words(F_START, F_ENTRY_END, fn)


def letter_seed(li, salt=0):
    return random.Random(li.i * 101 + salt * 7 + 3)


# ============================================================
# LOOP SECTION (frames 31 - 85): ONE PASS
#
# Every letter performs its idle gesture exactly ONCE inside its own window, and the windows
# are staggered (overlapping action) so the gesture travels through the text like one wave.
# Nothing repeats inside the loop. The windows sit inside [31 + LOOP_LEAD, 85 - LOOP_TAIL]
# and every gesture starts / ends on rest with zero speed, so 31 and 85 are identical, flat
# and the clip repeats seamlessly (85 -> 31) in the engine.
# ============================================================

LOOP_LEAD = 2.0           # frames of rest after 31 before the first letter moves
LOOP_TAIL = 2.0           # frames of rest before 85
LOOP_GAP = 2.0            # default frames between two letters of the idle wave
LOOP_WORD_BEAT = 2.0      # default extra beat before the next row
LOOP_MIN_DUR = 24.0       # a "fill" gesture never gets shorter than this

# Delays and gesture length of the loop per variation, chosen for what the motion is:
#   ripples / breaths   order center | radial, both rows together, wide gaps (reads as a ring)
#   sweeps / waves      reading order, gap ~ 1/8 - 1/6 of the gesture so 4 - 6 letters overlap
#   sparkles            random order, wide gaps (they must not line up)
#   camera / rigid      small gaps - the block moves as one, the letters drag behind
# dur = frames of ONE letter's gesture. The whole pass is centred in 33 - 83 and the delays are
# only squeezed when it would not fit. Settings > Loop Speed scales dur and gap together.
LOOP_TIMING = {
    1: dict(order="center", words="together", gap=2.0, dur=24),               # heartbeat ripple
    2: dict(order="reading", gap=2.4, beat=2.5, dur=22),                      # stadium hop
    3: dict(order="reading", gap=2.2, beat=2.0, dur=20),                      # coin wobble
    4: dict(order="center", words="together", gap=2.5, dur=24),               # power surge
    5: dict(order="reading", gap=2.0, beat=2.0, dur=24),                      # metronome
    6: dict(order="reading", gap=2.0, beat=2.0, dur=24),                      # hover
    7: dict(order="reading", gap=2.2, beat=2.0, dur=22),                      # jelly jiggle
    8: dict(order="reading", gap=1.8, beat=2.0, dur=14),                      # glint sweep
    9: dict(order="random", rng=9, gap=2.6, dur=22),                          # magnet orbit
    10: dict(order="random", rng=10, gap=1.0, dur=4),                         # glitch burst
    11: dict(order="reading", gap=2.4, beat=2.0, dur=18),                     # domino chain
    12: dict(order="center", words="together", gap=3.0, dur=24),              # bellows
    13: dict(order="reading", gap=2.2, beat=2.0, dur=14),                     # reel nudge
    14: dict(order="reading", gap=2.2, beat=2.0, dur=12),                     # typewriter re-ink
    15: dict(order="random", rng=15, gap=2.6, dur=14),                        # twinkles
    16: dict(order="reading", gap=2.0, beat=2.0, dur=24),                     # wind gust
    17: dict(order="reading", gap=2.0, beat=2.0, dur=22),                     # rocking wheels
    18: dict(order="reading", gap=1.6, beat=1.5, dur=20),                     # zipper shimmy
    20: dict(order="reading", gap=2.2, beat=2.0, dur=20),                     # flap tip
    21: dict(order="angle", words="together", gap=1.8, dur=22),               # rotating wave
    22: dict(order="reading", gap=2.0, beat=2.0, dur=24),                     # floating cards
    23: dict(order="radial", words="together", gap=3.0, dur=16),              # shockwave ring
    24: dict(order="random", rng=24, gap=2.4, dur=22),                        # bubbles
    25: dict(order="reading", gap=2.4, beat=2.0, dur=22),                     # flag wave
    26: dict(order="reading", gap=2.2, beat=2.0, dur=24),                     # ocean swell
    27: dict(order="reading", gap=2.2, beat=2.0, dur=18),                     # nod
    28: dict(order="reading", gap=2.4, beat=2.0, dur=22),                     # snake slither
    29: dict(order="reading", gap=2.2, beat=2.0, dur=20),                     # hello wave
    30: dict(order="reading", gap=2.0, beat=1.5, dur=22),                     # folding screen
    31: dict(order="center", words="together", gap=3.0, dur=24),              # depth float
    32: dict(order="radial", words="together", gap=2.5, dur=16),              # cannon recoil
    33: dict(order="reading", gap=1.6, beat=1.5, dur=26),                     # dolly drag
    34: dict(order="radial", words="together", gap=3.0, dur=22),              # tunnel breath
    35: dict(order="reading", gap=1.8, beat=1.5, dur=22),                     # depth swap
    36: dict(order="reading", gap=1.6, beat=1.5, dur=26),                     # turntable drag
    37: dict(order="center", words="together", gap=3.0, dur=22),              # screen bend
    38: dict(order="reading", gap=1.8, beat=1.5, dur=24),                     # parallax sway
    39: dict(order="random", rng=39, gap=2.4, dur=14),                        # equalizer
    40: dict(order="reading", gap=2.2, beat=2.0, dur=16),                     # zoom click
    41: dict(order="reading", gap=2.6, beat=2.5, dur=16),                     # magnifier sweep
    42: dict(order="reading", words="together", gap=2.6, dur=16),             # tsunami crest
    43: dict(order="reading", gap=1.8, beat=1.5, dur=24),                     # crane drift
    44: dict(order="center", words="together", gap=3.0, dur=24),              # vertigo pump
}

_WAVE_NORM = 4.0 / (3.0 * math.sqrt(3.0))      # peak of sin(2 pi u) * sin(pi u)


def o_bump(u):
    """0 -> 1 -> 0, one soft swell (an envelope). Zero value and zero speed at u = 0 and 1."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    s = math.sin(math.pi * u)
    return s * s


def o_wave(u):
    """0 -> +1 -> -1 -> 0, one symmetric back-and-forth. Zero value and speed at both ends."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    return math.sin(2.0 * math.pi * u) * math.sin(math.pi * u) / _WAVE_NORM


def o_pop(u, peak=0.3, over=0.16):
    """Snappy swell: quick rise to 1 at u = peak, then it settles back with a small dip below
    rest (follow-through). Zero value and zero speed at u = 0, at the peak and at u = 1."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    if u < peak:
        return smoother(u / peak)
    return 1.0 - spring((u - peak) / (1.0 - peak), over, 0.42, soft=True)


def o_flick(u, peak=0.24, over=0.5):
    """Snappy swing: quick to +1, swings through to about -over, settles on rest.
    Zero value and zero speed at both ends - one gesture."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    if u < peak:
        return smoother(u / peak)
    return 1.0 - spring((u - peak) / (1.0 - peak), over, 0.36, soft=True)


def o_wiggle(u, n=2.0):
    """n quick wiggles inside ONE gesture (a hand wave, a jelly jiggle). Ends on rest."""
    return math.sin(2.0 * math.pi * n * u) * o_bump(u)


def o_kick(u):
    """Eases in, punches to +1, small recoil, settles on 0 (a reaction inside the loop)."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    return kick(u, 1.0, 3.5, onset=0.26)


def loop_windows(L, dur=None, order="reading", gap=LOOP_GAP, beat=LOOP_WORD_BEAT,
                 words="sequence", rng=None):
    """{letter name: (start, end)} - one window per letter inside the loop.
    dur=None fills the loop; otherwise the gesture lasts `dur` frames. Loop Speed scales the
    gesture and its delays. The whole pass is centred in the loop; the delays are kept as
    designed and only squeezed when the pass would not fit."""
    st = max(1e-3, CTX.get("stagger", 1.0))
    sp = max(0.25, CTX.get("loop_speed", 1.0))
    gap, beat = gap / sp, beat / sp
    t0 = F_LOOP_START + LOOP_LEAD
    avail = (F_IDLE_END - LOOP_TAIL) - t0
    if dur is not None:
        dur = float(dur) / sp
    need = min(avail, LOOP_MIN_DUR if dur is None else dur)
    if isinstance(rng, int):
        rng = random.Random(rng)              # fresh generator: identical result on every build
    off = cascade(L, gap, beat, max(0.0, (avail - need) / st), order, words, rng)
    top = max(off.values()) if off else 0.0
    d = (avail - top) if dur is None else min(dur, avail - top)
    start = t0 + 0.5 * (avail - top - d)
    return {k: (start + v, start + v + d) for k, v in off.items()}


def bake_loop(L, fn, style=SMOOTH, **kw):
    """fn(li, u, f) -> (loc, rot, scl); u = 0..1 progress of the letter's one gesture.
    Returns the windows, so a master / row layer can be timed with the letters."""
    win = loop_windows(L, **kw)
    for li in L:
        a, b = win[li.name]
        bake(li.b, F_LOOP_START, F_IDLE_END,
             lambda f, li=li, a=a, b=b: fn(li, seg(f, a, b), f), style)
    return win


def _span(win, part="all"):
    """Frames covered by the letter pass: all letters, or the first letter's window."""
    if part == "first":
        return min(win.values())
    return min(a for a, _b in win.values()), max(b for _a, b in win.values())


def bake_master_loop(master, fn, span=None):
    """fn(u, f) -> (loc, rot, scl); u = 0..1 over `span` (default: the whole loop)."""
    a, b = span if span is not None else (F_LOOP_START + LOOP_LEAD, F_IDLE_END - LOOP_TAIL)
    bake(master, F_LOOP_START, F_IDLE_END, lambda f: fn(seg(f, a, b), f))


def _side(li):
    return li.sd or li.a


# ---------------- one-pass idles, V1 - V24 ----------------
# x already contains Intensity * Loop Energy.

def _loop_v1(master, L, x):
    """Heartbeat: one strong lub-dub, rippling out from the middle of each row."""
    def beat(u):
        return bump(u, 0.22, 0.16, 0.24) + 0.6 * bump(u, 0.52, 0.16, 0.38)

    def fn(li, u, f):
        p = beat(u)
        sc = SQ(1.0 + 0.10 * x * p, 1.0 + 0.07 * x * p)
        rot = ROT(roll=4.0 * x * _side(li) * p)
        return vadd(LOC(up=0.06 * x * p), pivot(rot, sc)), rot, sc
    win = bake_loop(L, fn, **LOOP_TIMING[1])
    bake_master_loop(master, lambda u, f: (None, None, SCL(1.0 + 0.04 * x * beat(u))), _span(win, "first"))


def _loop_v2(master, L, x):
    """Stadium wave: crouch, hop, land - once, left to right."""
    def fn(li, u, f):
        # one continuous squash & stretch: overlapping bumps, so the speed never drops to zero
        # between two fast phases (that reads as a twitch)
        st = (1.0 - 0.16 * x * bump(u, 0.16, 0.16, 0.16)               # crouch
              + 0.13 * x * bump(u, 0.38, 0.14, 0.16)                   # stretched on take-off
              + 0.06 * x * bump(u, 0.62, 0.12, 0.12)                   # stretched falling
              - 0.12 * x * bump(u, 0.80, 0.12, 0.20))                  # land
        return LOC(up=0.26 * x * o_bump(seg(u, 0.26, 0.74))), None, SQ(1.0, st)
    bake_loop(L, fn, **LOOP_TIMING[2])


def _loop_v3(master, L, x):
    """Coin flick: a quick turn to the side that swings back, with a little lift."""
    def fn(li, u, f):
        w = o_flick(u)
        rot = ROT(yaw=60.0 * x * _side(li) * w, roll=3.0 * x * w)
        return vadd(LOC(up=0.09 * x * o_pop(u)), pivot(rot, None)), rot, None
    bake_loop(L, fn, **LOOP_TIMING[3])


def _loop_v4(master, L, x):
    """One power surge with a tremble, from the middle out."""
    def fn(li, u, f):
        s, tr = o_pop(u, 0.3, 0.12), o_bump(u)
        rot = ROT(roll=2.2 * x * tr * noise1(f * 2.9, li.seed * 9 + 3))
        sc = SCL(1.0 + 0.045 * x * s)
        return vadd(LOC(up=0.016 * x * tr * noise1(f * 2.3, li.seed * 9)), pivot(rot, sc)), rot, sc
    win = bake_loop(L, fn, **LOOP_TIMING[4])

    def m(u, f):
        s = o_pop(u, 0.3, 0.1)
        return (LOC(side=0.018 * x * s * noise1(f * 1.7, 1.0), up=0.012 * x * s * noise1(f * 1.9, 2.0)),
                ROT(roll=1.2 * x * s * noise1(f * 2.1, 3.0)), SCL(1.0 + 0.045 * x * s))
    bake_master_loop(master, m, _span(win))


def _loop_v5(master, L, x):
    """Metronome: one snappy tick on the rounded foot, every letter a little behind."""
    def fn(li, u, f):
        ang = 14.0 * x * o_flick(u)
        return (LOC(side=-math.radians(ang) * 0.22, up=0.02 * x * o_bump(u)),
                ROT(roll=ang, pitch=3.0 * x * o_pop(u)), None)
    win = bake_loop(L, fn, **LOOP_TIMING[5])
    bake_master_loop(master, lambda u, f: (None, ROT(roll=2.0 * x * o_flick(u)), None), _span(win))


def _loop_v6(master, L, x):
    """Thrust: a quick lift with a tilt, settling back down."""
    def fn(li, u, f):
        w, b = o_flick(u), o_pop(u)
        return (LOC(up=0.12 * x * b), ROT(pitch=5.0 * x * w, roll=3.0 * x * li.a * w),
                SQ(1.0, 1.0 + 0.06 * x * w))
    bake_loop(L, fn, **LOOP_TIMING[6])


def _loop_v7(master, L, x):
    """One jelly jiggle travelling through the row (volume stays the same)."""
    def fn(li, u, f):
        j = o_wiggle(u, 1.5) * math.exp(-1.2 * u) * 1.5
        return (LOC(up=0.035 * x * o_pop(u)), ROT(roll=3.0 * x * li.a * o_flick(u)),
                SQ(1.0, 1.0 + 0.15 * x * j))
    bake_loop(L, fn, **LOOP_TIMING[7])


def _loop_v8(master, L, x):
    """One bright glint sweeps across the letters, the block sways with it."""
    def fn(li, u, f):
        p = o_pop(u, 0.35, 0.1)
        sc = SCL(1.0 + 0.2 * x * p)
        rot = ROT(roll=6.0 * x * li.a * p)
        return vadd(LOC(up=0.08 * x * p), pivot(rot, sc)), rot, sc
    win = bake_loop(L, fn, **LOOP_TIMING[8])
    bake_master_loop(master, lambda u, f: (None, ROT(roll=2.0 * x * o_flick(u)), SCL(1.0 + 0.025 * x * o_pop(u))),
                     _span(win))


def _loop_v9(master, L, x):
    """Magnet orbit: every letter whips once around its spot."""
    rng = random.Random(21)
    ph = {li.name: rng.uniform(0.0, 2.0 * math.pi) for li in L}

    def fn(li, u, f):
        r, w = 0.06 * x * o_bump(u), 2.0 * math.pi * smooth(u) + ph[li.name]
        rot = ROT(roll=4.0 * x * li.a * o_flick(u))
        return vadd(LOC(side=r * math.cos(w), up=r * math.sin(w)), pivot(rot, None)), rot, None
    bake_loop(L, fn, **LOOP_TIMING[9])


def _loop_v10(master, L, x):
    """One short glitch burst runs through the text (stepped keys on purpose)."""
    off_pose = (None, None, SCL(HIDDEN))

    def fn(li, u, f):
        if 0.0 < u < 1.0:
            rr = random.Random(li.i * 31 + int(f))
            return off_pose if rr.random() < 0.15 else _glitch_state(li.seed, f, 0.8 * x)
        return None, None, None
    win = bake_loop(L, fn, style=STEP, **LOOP_TIMING[10])
    a, b = _span(win)
    mid = 0.5 * (a + b)
    bake(master, F_LOOP_START, F_IDLE_END, lambda f: (
        _glitch_state(0.77, f, 0.3 * x) if mid - 2 <= f < mid + 2 else (None, None, None)), style=STEP)


def _loop_v11(master, L, x):
    """One domino ripple: each letter tips forward and springs back, left to right."""
    def tipc(u):
        return pw(u, (0.0, 0.0), (0.24, 1.0, io_sine), (1.0, 0.0, lambda v: spring(v, 0.3, 0.35, soft=True)))

    def fn(li, u, f):
        t = tipc(u)
        return LOC(up=-0.045 * abs(t)), ROT(pitch=32.0 * x * t, roll=4.0 * x * t), None
    bake_loop(L, fn, **LOOP_TIMING[11])


def _loop_v12(master, L, x):
    """The bellows breathe once - a quick open and a soft close, from the middle out."""
    def fn(li, u, f):
        w = o_pop(u, 0.35, 0.15)
        rot = ROT(roll=5.0 * x * li.s * w)
        sc = SCL(1.0 + 0.035 * x * w)
        return (vadd(LOC(side=0.11 * x * li.dx * w, up=0.03 * x * (1.0 - abs(li.s)) * w), pivot(rot, sc)),
                rot, sc)
    bake_loop(L, fn, **LOOP_TIMING[12])


def _loop_v13(master, L, x):
    """One reel nudge ripples across."""
    def fn(li, u, f):
        k, g = o_kick(u), bump(u, 0.25, 0.2, 0.5)
        return LOC(up=-0.11 * x * k), None, SQ(1.0 + 0.08 * x * g, 1.0 + 0.09 * x * g)
    bake_loop(L, fn, **LOOP_TIMING[13])


def _loop_v14(master, L, x):
    """The typewriter re-inks the line once, left to right."""
    def fn(li, u, f):
        p = o_pop(u, 0.3, 0.15)
        rot = ROT(roll=2.5 * x * li.a * p)
        return pivot(rot, None), rot, SQ(1.0 - 0.06 * x * p, 1.0 - 0.09 * x * p)
    bake_loop(L, fn, **LOOP_TIMING[14])


def _loop_v15(master, L, x):
    """Every letter twinkles once, in random order."""
    def fn(li, u, f):
        p = o_pop(u, 0.3, 0.1)
        rot = ROT(roll=12.0 * x * li.a * p)
        sc = SCL(1.0 + 0.22 * x * p)
        return pivot(rot, sc), rot, sc
    win = bake_loop(L, fn, **LOOP_TIMING[15])
    bake_master_loop(master, lambda u, f: (None, None, SCL(1.0 + 0.02 * x * o_bump(u))), _span(win))


def _loop_v16(master, L, x):
    """One gust of wind: the signs swing on their hinge, each a little after its neighbour."""
    def fn(li, u, f):
        rot = ROT(roll=9.0 * x * o_flick(u) + 2.0 * x * o_wiggle(u, 2.5), pitch=4.5 * x * o_pop(u))
        return pivot(rot, None, HINGE_H), rot, None
    bake_loop(L, fn, **LOOP_TIMING[16])


def _loop_v17(master, L, x):
    """Rock back and forth once, rolling (no sliding)."""
    def fn(li, u, f):
        th = math.radians(11.0 * x * o_flick(u))
        rot = ROT(roll=math.degrees(th))
        return vadd(LOC(side=th * PIVOT_H), pivot(rot, None)), rot, None
    bake_loop(L, fn, **LOOP_TIMING[17])


def _loop_v18(master, L, x):
    """One zipper shimmy - the two halves rub against each other."""
    def fn(li, u, f):
        dr = -1.0 if li.i % 2 == 0 else 1.0
        w = o_flick(u)
        return LOC(side=0.08 * x * dr * w), ROT(roll=5.0 * x * dr * w), None
    bake_loop(L, fn, **LOOP_TIMING[18])


def _loop_v19(master, L, x):
    """One tug on each rubber band (row parent bones); the ends of the band react last."""
    st = CTX.get("stagger", 1.0)
    sp = max(0.25, CTX.get("loop_speed", 1.0))
    have_roots = any(r is not None for r in CTX["wroots"])
    WD, ROWD = 18.0 / sp, 4.0 * st / sp
    nrows = max(1, word_count(L)) if have_roots else 1
    spread = ROWD * (nrows - 1) + 1.0 + 0.6 * st * max([abs(li.dx) for li in L] or [0.0])
    T0 = F_LOOP_START + LOOP_LEAD + max(0.0, 0.5 * ((F_IDLE_END - LOOP_TAIL - F_LOOP_START - LOOP_LEAD) - WD - spread))

    def band(f, gi):
        k = o_kick(seg(f, T0 + ROWD * gi, T0 + ROWD * gi + WD))
        return None, None, SQX(1.0, 1.0 + 0.10 * x * k)
    if have_roots:
        bake_words(F_LOOP_START, F_IDLE_END, band)
    else:
        bake(master, F_LOOP_START, F_IDLE_END, lambda f: band(f, 0))
    for li in L:
        d = T0 + (ROWD * li.gi if have_roots else 0.0) + 1.0 + 0.6 * st * abs(li.dx)

        def idle(f, d=d, li=li):
            k = o_kick(seg(f, d, d + WD - 2.0))
            rot = ROT(roll=6.0 * x * li.s * k)
            return vadd(LOC(up=0.045 * x * k), pivot(rot, None)), rot, None
        bake(li.b, F_LOOP_START, F_IDLE_END, idle)


def _loop_v20(master, L, x):
    """One flap: each letter tips almost over and clacks back, left to right."""
    amp = min(85.0, 75.0 * x)

    def flap(u):
        return pw(u, (0.0, 0.0), (0.32, 1.0, io_sine), (1.0, 0.0, lambda v: spring(v, 0.25, 0.35, soft=True)))

    def fn(li, u, f):
        rot = ROT(pitch=-amp * flap(u))
        return pivot(rot, None), rot, None
    bake_loop(L, fn, **LOOP_TIMING[20])


def _loop_v21(master, L, x):
    """One rotating wave runs clockwise around the text centre."""
    def fn(li, u, f):
        a0 = math.atan2(li.rz, li.rx)
        r, w = 0.05 * x * o_bump(u), 2.0 * math.pi * smooth(u) + a0
        rot = ROT(roll=3.0 * x * o_flick(u))
        return vadd(LOC(side=r * math.cos(w), up=r * math.sin(w)), pivot(rot, None)), rot, None
    win = bake_loop(L, fn, **LOOP_TIMING[21])
    bake_master_loop(master, lambda u, f: (None, ROT(roll=2.0 * x * o_flick(u)), None), _span(win))


def _loop_v22(master, L, x):
    """The cards lift and tilt once, like a breath of air under them."""
    def fn(li, u, f):
        rot = ROT(pitch=6.0 * x * o_flick(u), roll=3.0 * x * _side(li) * o_pop(u))
        return vadd(LOC(up=0.05 * x * o_pop(u)), pivot(rot, None)), rot, None
    bake_loop(L, fn, **LOOP_TIMING[22])


def _loop_v23(master, L, x):
    """One ripple runs out from the centre."""
    def fn(li, u, f):
        k = o_kick(u)
        sc = SCL(1.0 + 0.08 * x * k)
        return vadd(LOC(up=0.10 * x * k), pivot(None, sc)), None, sc
    bake_loop(L, fn, **LOOP_TIMING[23])


def _loop_v24(master, L, x):
    """Every bubble bobs once, in its own random order and direction."""
    sgn = {li.name: letter_seed(li, 25).choice((-1.0, 1.0)) for li in L}

    def fn(li, u, f):
        w, b, s = o_flick(u), o_pop(u), sgn[li.name]
        sc = SQ(1.0, 1.0 + 0.05 * x * w)
        rot = ROT(roll=4.5 * x * s * w)
        return vadd(LOC(up=0.08 * x * b, side=0.04 * x * s * o_bump(u)), pivot(rot, sc)), rot, sc
    bake_loop(L, fn, **LOOP_TIMING[24])


# ---------------- one-pass idles, V25 - V44 ----------------

def _loop_v25(master, L, x):
    """Flag in the wind: one snapping wave runs through."""
    def fn(li, u, f):
        w = o_flick(u)
        rot = ROT(roll=-12.0 * x * w)
        return vadd(LOC(up=0.16 * x * w, depth=0.3 * x * o_pop(u)), pivot(rot, None)), rot, None
    bake_loop(L, fn, **LOOP_TIMING[25])


def _loop_v26(master, L, x):
    """One ocean swell rolls under the letters."""
    def fn(li, u, f):
        w, b = o_flick(u), o_pop(u)
        rot = ROT(roll=-9.0 * x * w, pitch=4.5 * x * b)
        return vadd(LOC(up=0.24 * x * b, side=0.18 * x * w), pivot(rot, None)), rot, None
    bake_loop(L, fn, **LOOP_TIMING[26])


def _loop_v27(master, L, x):
    """One nod travels through the text."""
    def fn(li, u, f):
        b = o_pop(u)
        return LOC(up=0.04 * x * b), ROT(pitch=16.0 * x * b, roll=2.5 * x * o_flick(u)), None
    bake_loop(L, fn, **LOOP_TIMING[27])


def _loop_v28(master, L, x):
    """One depth slither, like a snake passing through."""
    def fn(li, u, f):
        w = o_flick(u)
        d = 0.45 * x * w
        rot = ROT(roll=7.5 * x * w)
        sc = SCL(1.0 - 0.3 * d)
        return vadd(LOC(depth=d, side=0.12 * x * o_pop(u)), pivot(rot, sc)), rot, sc
    bake_loop(L, fn, **LOOP_TIMING[28])


def _loop_v29(master, L, x):
    """One "hello": each letter pops up and waves, left to right."""
    def fn(li, u, f):
        b, wg = o_pop(u), o_wiggle(u, 2.0)
        return LOC(up=0.18 * x * b), ROT(roll=30.0 * x * wg, yaw=11.0 * x * wg), SCL(1.0 + 0.14 * x * b)
    bake_loop(L, fn, **LOOP_TIMING[29])


def _loop_v30(master, L, x):
    """The folding screen snaps in a little and opens again, once."""
    def fn(li, u, f):
        b = o_pop(u)
        return LOC(depth=0.14 * x * li.a * b), ROT(yaw=24.0 * x * li.a * b), None
    bake_loop(L, fn, **LOOP_TIMING[30])


def _loop_v31(master, L, x):
    """Each letter darts toward the camera and floats back, once."""
    def fn(li, u, f):
        d = -0.6 * x * o_pop(u)
        sc = SCL(1.0 - 0.25 * d)
        return vadd(LOC(depth=d, up=0.05 * x * o_flick(u)), pivot(None, sc)), None, sc
    bake_loop(L, fn, **LOOP_TIMING[31])


def _loop_v32(master, L, x):
    """One cannon recoil, from the centre out."""
    def fn(li, u, f):
        k = o_kick(u)
        sc = SCL(1.0 - 0.08 * x * k)
        return vadd(LOC(depth=0.45 * x * k), pivot(None, sc)), None, sc
    bake_loop(L, fn, **LOOP_TIMING[32])


def _loop_v33(master, L, x):
    """One quick dolly push-in and ease-out; the letters ripple behind it."""
    win = bake_loop(L, lambda li, u, f: (LOC(depth=0.22 * x * o_flick(u)), None, None), **LOOP_TIMING[33])
    bake_master_loop(master, lambda u, f: (LOC(depth=-0.7 * x * o_pop(u)), None, SCL(1.0 + 0.06 * x * o_pop(u))),
                     _span(win))


def _loop_v34(master, L, x):
    """The tunnel breathes once, from the centre out."""
    def fn(li, u, f):
        w = o_pop(u)
        sc = SCL(1.0 + 0.11 * x * w)
        loc = LOC(side=li.rx * 0.08 * x * w, up=li.rz * 0.08 * x * w, depth=-0.45 * x * w)
        return vadd(loc, pivot(None, sc)), None, sc
    bake_loop(L, fn, **LOOP_TIMING[34])


def _loop_v35(master, L, x):
    """Near and far letters swap depth once."""
    def fn(li, u, f):
        sg = 1.0 if li.i % 2 == 0 else -1.0
        d = 0.65 * x * sg * o_pop(u)
        sc = SCL(1.0 - 0.28 * d)
        return vadd(LOC(depth=d), pivot(None, sc)), None, sc
    bake_loop(L, fn, **LOOP_TIMING[35])


def _loop_v36(master, L, x):
    """The turntable flicks once; the letters turn a little after it."""
    win = bake_loop(L, lambda li, u, f: (LOC(depth=0.08 * x * o_pop(u)), ROT(yaw=9.0 * x * o_flick(u)), None),
                    **LOOP_TIMING[36])
    bake_master_loop(master, lambda u, f: (None, ROT(yaw=28.0 * x * o_flick(u)), None), _span(win))


def _loop_v37(master, L, x):
    """The screen bends toward you once, from the middle out."""
    def fn(li, u, f):
        w = o_pop(u)
        depth = -0.8 * x * (1.0 - abs(li.s)) * w
        rot = ROT(yaw=-24.0 * x * li.s * w)
        sc = SCL(1.0 - 0.2 * depth)
        return vadd(LOC(depth=depth), pivot(rot, sc)), rot, sc
    bake_loop(L, fn, **LOOP_TIMING[37])


def _loop_v38(master, L, x):
    """One quick camera whip with parallax (near letters move more)."""
    def fn(li, u, f):
        near = li.i % 2 == 1
        return (LOC(side=-(0.32 if near else 0.12) * x * o_flick(u),
                    depth=(-0.22 if near else 0.22) * x * o_pop(u)), None, None)
    bake_loop(L, fn, **LOOP_TIMING[38])


def _loop_v39(master, L, x):
    """Equalizer: every bar jumps once, in random order."""
    def fn(li, u, f):
        w = o_pop(u, 0.3, 0.2)
        return None, None, SCL(1.0, up=1.0 + 0.28 * x * w, side=1.0 - 0.06 * x * w)
    bake_loop(L, fn, **LOOP_TIMING[39])


def _loop_v40(master, L, x):
    """One zoom click: in, hold, out - left to right."""
    def fn(li, u, f):
        s = 1.0 + 0.18 * x * (smooth(seg(u, 0.0, 0.18)) - smooth(seg(u, 0.55, 0.8)))
        return LOC(depth=-2.0 * (s - 1.0)), None, SCL(s)
    bake_loop(L, fn, **LOOP_TIMING[40])


def _loop_v41(master, L, x):
    """The magnifier sweeps over the text once."""
    def fn(li, u, f):
        b = o_pop(u, 0.36, 0.05)
        sc = SCL(1.0 + 0.45 * x * b)
        return vadd(LOC(depth=-1.0 * x * b, up=0.07 * x * b), pivot(None, sc)), None, sc
    bake_loop(L, fn, **LOOP_TIMING[41])


def _loop_v42(master, L, x):
    """One big crest runs through both rows."""
    def fn(li, u, f):
        b = o_pop(u, 0.4, 0.12)
        rot = ROT(roll=-11.0 * x * li.a * b)
        sc = SCL(1.0 + 0.5 * x * b)
        return vadd(LOC(up=0.5 * x * b, depth=-1.2 * x * b), pivot(rot, sc)), rot, sc
    bake_loop(L, fn, **LOOP_TIMING[42])


def _loop_v43(master, L, x):
    """One crane bob; the letters bob after it."""
    win = bake_loop(L, lambda li, u, f: (LOC(up=0.055 * x * o_flick(u)), None, None), **LOOP_TIMING[43])
    bake_master_loop(master, lambda u, f: (LOC(up=0.15 * x * o_flick(u), depth=0.22 * x * o_pop(u)),
                                           ROT(pitch=3.0 * x * o_flick(u)), None), _span(win))


def _loop_v44(master, L, x):
    """One vertigo pump: spacing stretches at constant apparent size, from the middle out."""
    def fn(li, u, f):
        w = o_flick(u)
        depth = 1.3 * x * w
        sc = SCL(1.0 + VERTIGO_K * depth)
        loc = LOC(side=li.rx * 0.12 * x * w, up=li.rz * 0.12 * x * w, depth=depth)
        return vadd(loc, pivot(None, sc)), None, sc
    bake_loop(L, fn, **LOOP_TIMING[44])


# ============================================================
# V1 - ELASTIC POP
# ============================================================

def v1_elastic_pop(master, letters):
    x, L = X(), letter_infos(letters)
    # ---- ENTRY: pop out of the letter centre on a spring, rise, the tilt drags 2 frames behind ----
    off = entry_cascade(L)
    D = entry_dur(16, off)
    master_push(master, 0.95)
    word_kicks_entry(L, off, D, frac=0.3, amount=0.06)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        tilt0 = 22.0 * x * (li.sd or li.a)

        def rise(f, s0=s0):
            return -0.35 * (1.0 - spring(seg(f, s0, s0 + D), 0.16 * x, 0.36))

        def entry(f, s0=s0, rise=rise, tilt0=tilt0):
            pop = spring(seg(f, s0, s0 + D), 0.28 * x, 0.30)
            tilt = 1.0 - spring(seg(f, s0 + 2.0, s0 + D), 0.40 * x, 0.30)
            sc = SQ(HIDDEN + (1.0 - HIDDEN) * pop, stretch_of(ddf(rise, f), 1.6 * x))
            rot = ROT(roll=tilt0 * tilt)
            return vadd(LOC(up=rise(f)), pivot(rot, sc)), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v1 ----
    _loop_v1(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: crouch (anticipation), pop bigger, then shrink away while drifting up ----
    off = exit_cascade(L, "reverse")
    DX = exit_dur(off)
    bake(master, F_EXIT_START, F_END, lambda f: (None, None, SCL(pw(
        f, (86, 1.0), (89, 0.97, io_sine), (91, 1.04, out_quad), (100, 0.9, in_quad)))))
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        a = ANTIC
        side = li.sd or li.a

        def ex(f, x0=x0, a=a, side=side):
            squash = pw(f, (x0, 1.0), (x0 + a, 1.0 - 0.16 * x, io_sine), (x0 + a + 2, 1.0 + 0.10 * x, out_quad),
                        (x0 + a + 5, 1.0))
            s = pw(f, (x0 + a, 1.0), (x0 + a + 2, 1.0 + 0.22 * x, out_cubic), (x0 + DX, HIDDEN, back_in(1.6)))
            up = pw(f, (x0, 0.0), (x0 + a, -0.04, io_sine), (x0 + DX, 0.35, in_quad))
            rot = ROT(roll=pw(f, (x0 + a, 0.0), (x0 + DX, -24.0 * x * side, in_quad)))
            sc = SQ(s, squash)
            return vadd(LOC(up=up), pivot(rot, sc)), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V2 - BOUNCE DROP
# ============================================================

def v2_bounce_drop(master, letters):
    x, L = X(), letter_infos(letters)
    DROP, REST = 2.2, 0.28
    # ---- ENTRY: real ball physics - free fall, two bounces, squash on every contact ----
    off = entry_cascade(L)
    D = entry_dur(17, off)
    DB = 0.78 * D                                   # bounces done here, the rest is the last squash
    _h, impacts = bounce_drop(0.5, 2, REST)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        hits = [s0 + t * DB for t in impacts]

        def height(f, s0=s0):
            return DROP * bounce_drop(seg(f, s0, s0 + DB), 2, REST)[0]

        def entry(f, s0=s0, hits=hits, height=height, li=li):
            up = height(f)
            st = stretch_of(ddf(height, f), 0.28 * x, hi=1.35)          # stretched while falling fast
            for j, (fi, amt) in enumerate(zip(hits, (0.32, 0.16, 0.07))):
                st *= 1.0 - amt * x * bump(f, fi, 1.2, 3.5 if j < 2 else 2.0)
            tilt = 14.0 * x * li.a * (1.0 - smooth(seg(f, s0, hits[0])))
            tilt -= 7.0 * x * li.a * kick(seg(f, hits[0], hits[0] + 9))    # recoil after the 1st hit
            return LOC(up=up), ROT(roll=tilt), SQ(appear(f, s0, 3), st)
        bake(li.b, F_START, F_ENTRY_END, entry)
    first, last = word_starts(L, off)

    def floor(f, gi):                               # the word "floor" gives under the first impacts
        t = F_START + ENTRY_LEAD + (first[gi] + last[gi]) / 2.0 + impacts[0] * DB
        return LOC(up=-0.05 * x * kick(seg(f, t, min(F_ENTRY_END, t + 9)))), None, None
    bake_words(F_START, F_ENTRY_END, floor)

    # ---- LOOP (31-85): one pass, see _loop_v2 ----
    _loop_v2(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: crouch, little hop (anticipation), then gravity takes them down ----
    off = exit_cascade(L)
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        a = ANTIC

        def upf(f, x0=x0, a=a):
            return pw(f, (x0, 0.0), (x0 + a, -0.05, io_sine), (x0 + a + 3, 0.18 * x, out_quad), (x0 + DX, -2.4, in_quad))

        def ex(f, x0=x0, a=a, upf=upf, li=li):
            crouch = pw(f, (x0, 1.0), (x0 + a, 1.0 - 0.18 * x, io_sine), (x0 + a + 2, 1.0, out_quad))
            st = crouch * stretch_of(ddf(upf, f), 0.12 * x, hi=1.4)
            s = vanish(f, x0 + 0.6 * DX, x0 + DX)
            return LOC(up=upf(f)), ROT(roll=pw(f, (x0 + a + 2, 0.0), (x0 + DX, 32.0 * x * li.a, in_quad))), SQ(s, st)
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V3 - SPIN FLIP
# ============================================================

def v3_spin_flip(master, letters):
    x, L = X(), letter_infos(letters)
    # ---- ENTRY: 360 degree coin spin that overshoots and swings back (follow-through) ----
    off = entry_cascade(L)
    D = entry_dur(16, off)
    master_push(master, 0.9)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        sgn = li.sd or li.a

        def entry(f, s0=s0, sgn=sgn):
            u = seg(f, s0, s0 + D)
            yaw = 360.0 * sgn * (1.0 - spring(u, 0.06 * x, 0.45))
            sc = SCL(HIDDEN + (1.0 - HIDDEN) * spring(seg(f, s0, s0 + 0.7 * D), 0.18 * x, 0.35))
            rot = ROT(yaw=yaw)
            return vadd(LOC(up=-0.25 * (1.0 - out_cubic(u))), pivot(None, sc)), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v3 ----
    _loop_v3(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: wind up the other way (anticipation), then spin out and up, accelerating ----
    off = exit_cascade(L)
    DX = exit_dur(off)
    bake(master, F_EXIT_START, F_END, lambda f: (None, None, SCL(pw(f, (86, 1.0), (100, 0.8, in_quad)))))
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        sgn = li.sd or li.a

        def ex(f, x0=x0, sgn=sgn):
            yaw = pw(f, (x0, 0.0), (x0 + ANTIC, -25.0 * x * sgn, io_sine), (x0 + DX, 400.0 * sgn, in_cubic))
            sc = SCL(pw(f, (x0 + ANTIC, 1.0), (x0 + DX, HIDDEN, back_in(1.4))))
            up = pw(f, (x0, 0.0), (x0 + ANTIC, -0.04, io_sine), (x0 + DX, 0.45, in_quad))
            return vadd(LOC(up=up), pivot(None, sc)), ROT(yaw=yaw), sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V4 - SLAM SHAKE
# ============================================================

def v4_slam_shake(master, letters):
    x, L = X(), letter_infos(letters)
    IMPACT = 11.0
    # ---- ENTRY: the whole text slams in from huge, camera shake, shockwave through the letters ----
    def shake(f):
        if f <= IMPACT:
            return 0.0
        return math.exp(-0.22 * (f - IMPACT)) * (1.0 - smoother(seg(f, IMPACT, F_ENTRY_END - 1)))

    def m_entry(f):
        s = pw(f, (F_START, 2.8), (IMPACT, 1.0, in_quart))
        st = 1.0 - 0.24 * x * kick(seg(f, IMPACT, IMPACT + 13), 1.25, 4.0)
        e, t = shake(f), f - IMPACT
        loc = LOC(up=pw(f, (F_START, 0.3), (IMPACT, 0.0, in_quart)) + 0.10 * x * e * math.sin(t * 3.1 + 1.0),
                  side=0.16 * x * e * math.sin(t * 2.4))
        return loc, ROT(roll=3.5 * x * e * math.sin(t * 2.0 + 0.5)), SQ(s, st)
    bake(master, F_START, F_ENTRY_END, m_entry)
    off = entry_cascade(L, gap=1.0, beat=1.0, cap=7.0)
    for li in L:
        s0 = F_START + off[li.name]
        ti = IMPACT + 1.0 + 1.2 * abs(li.dx)          # the shockwave reaches the outer letters later

        def entry(f, s0=s0, ti=ti, li=li):
            jump = hop(seg(f, ti, ti + 7))
            st = (1.0 + 0.10 * x * jump) * (1.0 - 0.14 * x * bump(f, ti + 7, 1.2, 3.0))
            rot = ROT(roll=7.0 * x * (li.sd or li.a) * kick(seg(f, ti, min(F_ENTRY_END, ti + 13))))
            sc = SQ(appear(f, s0, 3), st)
            return vadd(LOC(up=0.10 * x * jump), pivot(rot, None)), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v4 ----
    _loop_v4(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: squash down (anticipation) then zoom through the camera, letters fan apart ----
    XA = F_EXIT_START + ANTIC + 1
    bake(master, F_EXIT_START, F_END, lambda f: (
        LOC(up=pw(f, (86, 0.0), (XA, -0.05, io_sine), (100, 0.25, in_quad))), None,
        SCL(pw(f, (86, 1.0), (XA, 0.86, io_sine), (100, 3.6, in_expo)))))
    off = exit_cascade(L, "center", cap=4.0)         # the middle breaks apart first
    for li in L:
        rng = letter_seed(li, 4)
        spin = (li.sd or li.a) * rng.uniform(25.0, 60.0)
        lift = rng.uniform(-0.4, 0.4)
        o = off[li.name]

        def ex(f, li=li, spin=spin, lift=lift, o=o):
            u = in_cubic(seg(f, XA + o, F_END))
            rot = ROT(roll=spin * x * u)
            sc = SCL(vanish(f, 93 + o, F_END))
            return vadd(LOC(side=0.6 * li.dx * u, up=lift * u), pivot(rot, sc)), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V5 - PENDULUM SWING  (roly-poly: the letters rock on their feet)
# ============================================================

def v5_pendulum_swing(master, letters):
    x, L = X(), letter_infos(letters)
    # ---- ENTRY: drop in tipped over, land, rock on the foot until the swing dies out ----
    off = entry_cascade(L)
    D = entry_dur(19, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        land = s0 + 0.3 * D
        sgn = li.sd or li.a

        def entry(f, s0=s0, land=land, sgn=sgn):
            up = 1.4 * (1.0 - in_quad(seg(f, s0, land)))
            ang = 42.0 * x * sgn * settle(seg(f, land, s0 + D), 2.0, 3.0)
            ang = pw(f, (s0, 60.0 * sgn), (land, ang, out_quad)) if f < land else ang
            st = (1.0 + 0.2 * x * seg(f, s0, land) * (1.0 if f < land else 0.0)) * \
                (1.0 - 0.2 * x * bump(f, land, 1.0, 3.0))
            side = -math.radians(ang) * 0.22                 # the rounded foot rolls a little
            return LOC(up=up, side=side), ROT(roll=ang), SQ(appear(f, s0, 3), st)
        bake(li.b, F_START, F_ENTRY_END, entry)
    master_push(master, 0.97)

    # ---- LOOP (31-85): one pass, see _loop_v5 ----
    _loop_v5(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: rock back (anticipation), then tip over and fall ----
    off = exit_cascade(L, "reverse")
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        sgn = li.sd or li.a

        def ex(f, x0=x0, sgn=sgn):
            ang = pw(f, (x0, 0.0), (x0 + ANTIC, -12.0 * x * sgn, io_sine), (x0 + DX, 85.0 * sgn, in_quad))
            up = pw(f, (x0 + ANTIC + 2, 0.0), (x0 + DX, -1.6, in_quad))
            return LOC(up=up), ROT(roll=ang), SCL(vanish(f, x0 + 0.55 * DX, x0 + DX))
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V6 - ROCKET RISE
# ============================================================

def v6_rocket_rise(master, letters):
    x, L = X(), letter_infos(letters)
    # ---- ENTRY: launch from below, stretched by the speed, overshoot, thrust cut, settle ----
    off = entry_cascade(L)
    D = entry_dur(16, off)
    bake(master, F_START, F_ENTRY_END,
         lambda f: (LOC(up=-0.08 * (1.0 - out_cubic(seg(f, F_START, F_ENTRY_END)))), None, None))
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def upf(f, s0=s0):
            return -1.8 * (1.0 - spring(seg(f, s0, s0 + D), 0.10 * x, 0.42))

        def entry(f, s0=s0, upf=upf, li=li):
            u = seg(f, s0, s0 + D)
            w = kick(u, 2.0, 2.5)                       # rocket instability, dies out
            st = stretch_of(ddf(upf, f), 0.30 * x, hi=1.55)
            return (LOC(up=upf(f), side=0.05 * x * li.a * w), ROT(roll=-6.0 * x * li.a * w),
                    SQ(appear(f, s0, 3), st))
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v6 ----
    _loop_v6(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: crouch (anticipation), then blast off - stretched, accelerating ----
    off = exit_cascade(L)
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        a = ANTIC + 1

        def upf(f, x0=x0, a=a):
            return pw(f, (x0, 0.0), (x0 + a, -0.10, io_sine), (x0 + DX, 3.6, in_expo))

        def ex(f, x0=x0, a=a, upf=upf, li=li):
            crouch = pw(f, (x0, 1.0), (x0 + a, 1.0 - 0.2 * x, io_sine), (x0 + a + 1.5, 1.0, out_quad))
            st = crouch * stretch_of(ddf(upf, f), 0.22 * x, hi=1.8)
            return (LOC(up=upf(f)), ROT(roll=pw(f, (x0 + a, 0.0), (x0 + DX, 4.0 * li.a, in_quad))),
                    SQ(vanish(f, x0 + 0.75 * DX, x0 + DX), st))
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V7 - JELLY WOBBLE
# ============================================================

def v7_jelly_wobble(master, letters):
    x, L = X(), letter_infos(letters)
    # ---- ENTRY: plop down, splat, then jiggle like jelly (volume stays the same) ----
    off = entry_cascade(L)
    D = entry_dur(18, off)
    master_push(master, 0.94)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        land = s0 + 0.28 * D

        def entry(f, s0=s0, land=land, li=li):
            fall = seg(f, s0, land)
            up = 0.7 * (1.0 - in_quad(fall))
            if f < land:
                st = 1.0 + 0.25 * x * fall
            else:
                st = 1.0 - 0.55 * x * settle(seg(f, land, s0 + D), 2.5, 3.0)
            rot = ROT(roll=6.0 * x * li.a * kick(seg(f, land, s0 + D), 1.5, 3.0))
            return LOC(up=up), rot, SQ(appear(f, s0, 2.5), st)
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v7 ----
    _loop_v7(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: big squash (anticipation), spring up stretched, shrink away ----
    off = exit_cascade(L)
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        a = ANTIC

        def ex(f, x0=x0, a=a, li=li):
            st = pw(f, (x0, 1.0), (x0 + a, 1.0 - 0.42 * x, io_sine), (x0 + a + 2, 1.0 + 0.5 * x, out_quad),
                    (x0 + DX, 1.15, smooth))
            up = pw(f, (x0 + a, 0.0), (x0 + DX, 0.8, out_quad))
            rot = ROT(roll=pw(f, (x0 + a, 0.0), (x0 + DX, -10.0 * x * li.a)))
            return LOC(up=up), rot, SQ(pw(f, (x0 + 0.4 * DX, 1.0), (x0 + DX, HIDDEN, back_in(1.5))), st)
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V8 - SPIN ZOOM
# ============================================================

def v8_spin_zoom(master, letters):
    x, L = X(), letter_infos(letters)
    # ---- ENTRY: the block zooms in on a 540 degree spin; the letters DRAG behind the spin ----
    def m_ang(f):
        return 540.0 * (1.0 - spring(seg(f, F_START, 27), 0.018 * x, 0.62))   # spins past, swings back

    def m_entry(f):
        s = HIDDEN + (1.0 - HIDDEN) * spring(seg(f, F_START, 24), 0.12 * x, 0.42)
        return LOC(up=-0.4 * (1.0 - out_quad(seg(f, F_START, 22)))), ROT(roll=m_ang(f)), SCL(s)
    bake(master, F_START, F_ENTRY_END, m_entry)
    off = entry_cascade(L, gap=1.2, cap=8.0)
    for li in L:
        s0 = F_START + 2.0 + off[li.name]
        lag = 1.5 + 0.4 * abs(li.dx)

        def entry(f, s0=s0, lag=lag):
            drag = max(-25.0, min(25.0, -0.16 * x * ddf(m_ang, f - lag)))
            drag *= 1.0 - smoother(seg(f, 25, F_ENTRY_END))
            sc = SCL(HIDDEN + (1.0 - HIDDEN) * spring(seg(f, s0, s0 + 12), 0.2 * x, 0.35))
            rot = ROT(roll=drag)
            return pivot(rot, sc), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v8 ----
    _loop_v8(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: counter-turn (anticipation), then spin out and away ----
    XA = F_EXIT_START + ANTIC

    def mx_ang(f):
        return pw(f, (86, 0.0), (XA, 18.0 * x, io_sine), (100, -540.0, in_cubic))

    bake(master, F_EXIT_START, F_END, lambda f: (
        LOC(up=pw(f, (XA, 0.0), (100, 0.4, in_quad))), ROT(roll=mx_ang(f)),
        SCL(pw(f, (86, 1.0), (XA, 1.05, io_sine), (100, HIDDEN, back_in(1.3))))))
    off = exit_cascade(L, "edges", cap=4.0)          # the outer letters fly off first
    for li in L:
        lag = 1.0 + 0.3 * abs(li.dx)
        t0 = 91.0 + off[li.name]

        def ex(f, lag=lag, t0=t0):
            drag = max(-25.0, min(25.0, -0.12 * x * ddf(mx_ang, f - lag)))
            sc = SCL(vanish(f, t0, min(F_END, t0 + 5.0)))
            rot = ROT(roll=drag)
            return pivot(rot, sc), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V9 - SCATTER ASSEMBLE
# ============================================================

def _arc(p0, t, bend):
    """Point on a curved path from p0 (side, up) to (0, 0): quadratic Bezier whose control
    point is pushed sideways by `bend` - so flights travel on ARCS, not straight lines.
    t may go above 1 (springy overshoot continues along the arrival direction)."""
    cx = p0[0] * 0.5 - p0[1] * bend
    cz = p0[1] * 0.5 + p0[0] * bend
    a, b = (1.0 - t) * (1.0 - t), 2.0 * t * (1.0 - t)
    return a * p0[0] + b * cx, a * p0[1] + b * cz


def v9_scatter_assemble(master, letters):
    x, L = X(), letter_infos(letters)
    rng = random.Random(21)
    # ---- ENTRY: letters fly in from all around on curved paths, spin settles after landing ----
    off = entry_cascade(L, "random", gap=1.4, rng=random.Random(9))
    D = entry_dur(16, off)
    lands = []
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        ang, r = rng.uniform(0.0, 2.0 * math.pi), rng.uniform(1.6, 2.6)
        p0 = (r * math.cos(ang), r * math.sin(ang))
        bend = rng.choice((-1.0, 1.0)) * rng.uniform(0.25, 0.45)
        spun = (rng.uniform(-60, 60), rng.uniform(-200, 200))
        lands.append(s0 + 0.5 * D)

        def entry(f, s0=s0, p0=p0, bend=bend, spun=spun):
            t = spring(seg(f, s0, s0 + D), 0.07 * x, 0.45)
            px, pz = _arc(p0, t, bend)
            r_ = 1.0 - spring(seg(f, s0 + 2.0, s0 + D), 0.22 * x, 0.32)
            rot = ROT(pitch=spun[0] * r_, roll=spun[1] * r_)
            sc = SCL(HIDDEN + (1.0 - HIDDEN) * spring(seg(f, s0, s0 + 0.55 * D), 0.15 * x, 0.35))
            return vadd(LOC(side=px, up=pz), pivot(rot, sc)), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)
    t_all = max(lands)
    bake(master, F_START, F_ENTRY_END, lambda f: (
        None, None, SCL(1.0 + 0.05 * x * kick(seg(f, t_all, F_ENTRY_END)))))

    # ---- LOOP (31-85): one pass, see _loop_v9 ----
    _loop_v9(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: pull in (anticipation), then burst outward on arcs ----
    off = exit_cascade(L, "random", rng=random.Random(3))
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        ang = math.atan2(li.rz + 0.3, li.rx + 1e-6) + rng.uniform(-0.6, 0.6)
        r = rng.uniform(2.0, 3.0)
        p1 = (r * math.cos(ang), r * math.sin(ang))
        bend = rng.choice((-1.0, 1.0)) * 0.3
        spin = (rng.uniform(-70, 70), rng.uniform(-270, 270))

        def ex(f, x0=x0, p1=p1, bend=bend, spin=spin, li=li):
            pull = smooth(seg(f, x0, x0 + ANTIC)) * (1.0 - seg(f, x0 + ANTIC, x0 + ANTIC + 2))
            t = in_cubic(seg(f, x0 + ANTIC, x0 + DX))
            px, pz = _arc(p1, 1.0 - t, bend)
            u = in_quad(seg(f, x0 + ANTIC, x0 + DX))
            rot = ROT(pitch=spin[0] * u, roll=spin[1] * u)
            sc = SQ(vanish(f, x0 + 0.6 * DX, x0 + DX), 1.0 - 0.12 * x * pull)
            return (vadd(LOC(side=px - 0.08 * x * li.dx * pull, up=pz), pivot(rot, sc)), rot, sc)
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V10 - GLITCH FLICKER  (stepped keys on purpose: digital, no in-betweens)
# ============================================================

def _glitch_state(seed, f, strength):
    r = random.Random(int(seed * 100003) + int(f) * 7919)
    return (LOC(side=r.uniform(-1, 1) * 0.22 * strength, up=r.uniform(-1, 1) * 0.06 * strength),
            ROT(roll=r.uniform(-1, 1) * 6.0 * strength),
            SCL(1.0, up=1.0 + r.uniform(-0.25, 0.25) * strength, side=1.0 + r.uniform(-0.2, 0.6) * strength))


def v10_glitch_flicker(master, letters):
    x, L = X(), letter_infos(letters)
    OFF = (None, None, SCL(HIDDEN))
    FL = 23                                           # last flicker frame of the entry
    # ---- ENTRY: letters flicker on (on twos), chaos fades, then a clean lock-in punch ----
    def m_glitch(f):
        amp = x * (1.0 - f / float(FL))
        r = random.Random(int(f) // 2 * 31 + 1)
        return (LOC(side=r.uniform(-1, 1) * 0.08 * amp, up=r.uniform(-1, 1) * 0.03 * amp),
                ROT(roll=r.uniform(-1, 1) * 1.5 * amp), SCL(1.0 + r.uniform(-0.04, 0.06) * amp))
    bake(master, F_START, FL, m_glitch, style=STEP)
    bake(master, FL + 1, F_ENTRY_END, lambda f: (None, None, SCL(1.0 + 0.07 * x * kick(seg(f, FL + 1, F_ENTRY_END)))))
    off = entry_cascade(L, gap=1.0, cap=8.0)
    for li in L:
        f0 = F_START + off[li.name]

        def entry(f, f0=f0, li=li):
            if f >= FL - 1:
                return None, None, None                 # every letter is on for the lock-in
            if f < f0:
                return OFF
            ff = f0 + 2 * ((f - f0) // 2)               # hold every state for 2 frames
            prog = (ff - f0) / float(max(1.0, FL - f0))
            r = random.Random(li.i * 977 + int(ff))
            if r.random() < 0.25 + 0.65 * prog:
                return _glitch_state(li.seed + 0.1, ff, x * (1.0 - prog))
            return OFF
        bake(li.b, F_START, FL, entry, style=STEP)
        bake(li.b, FL + 1, F_ENTRY_END, lambda f: (None, None, None))

    # ---- LOOP (31-85): one pass, see _loop_v10 ----
    _loop_v10(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: corruption grows, letters drop out, then a CRT power-off squeezes the rest ----
    CRT = 95

    def m_exit(f):
        if f < CRT:
            amp = x * (f - F_EXIT_START) / float(CRT - F_EXIT_START)
            r = random.Random(int(f) // 2 * 17 + 9)
            return (LOC(side=r.uniform(-1, 1) * 0.10 * amp, up=r.uniform(-1, 1) * 0.04 * amp),
                    ROT(roll=r.uniform(-1, 1) * 2.0 * amp), None)
        up = pw(f, (CRT, 1.0), (98, 0.03, in_cubic))
        side = pw(f, (CRT, 1.0), (98, 1.25, out_quad), (F_END, HIDDEN, in_cubic))
        return None, None, SCL(1.0, up=up, side=side)
    bake(master, F_EXIT_START, CRT - 1, m_exit, style=STEP)
    bake(master, CRT, F_END, m_exit)
    for li in L:
        r = random.Random(li.i * 53 + 11)
        drop = F_EXIT_START + 3 + r.uniform(0, 8) if r.random() < 0.5 else 999

        def ex(f, li=li, drop=drop):
            if f >= F_END:
                return OFF
            if f >= drop:
                return OFF
            ff = int(f) // 2 * 2
            prog = (ff - F_EXIT_START) / float(CRT - F_EXIT_START)
            rr = random.Random(li.i * 71 + ff)
            if f < CRT and rr.random() < 0.15 + 0.5 * prog:
                return _glitch_state(li.seed + 0.3, ff, x * (0.3 + 0.7 * prog)) if rr.random() < 0.7 else OFF
            return None, None, None
        bake(li.b, F_EXIT_START, F_END, ex, style=STEP)


# ============================================================
# V11 - DOMINO FLIP
# ============================================================

def v11_domino_flip(master, letters):
    x, L = X(), letter_infos(letters)
    # ---- ENTRY: stand up from flat in a chain, rock past upright and settle with a clack ----
    off = entry_cascade(L, gap=1.6, cap=13.0)
    D = entry_dur(16, off)
    master_push(master, 0.97)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0):
            u = seg(f, s0, s0 + D)
            pitch = -90.0 * (1.0 - spring(u, 0.10 * x, 0.42))
            st = 1.0 - 0.10 * x * bump(f, s0 + 0.42 * D, 1.0, 3.0)
            return LOC(up=-0.15 * (1.0 - out_cubic(u))), ROT(pitch=pitch), SQ(appear(f, s0, 2.5), st)
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v11 ----
    _loop_v11(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: rock back (anticipation), topple with gravity, small rebound, gone ----
    off = exit_cascade(L, gap=1.0)
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        hit = x0 + ANTIC + 0.55 * (DX - ANTIC)

        def ex(f, x0=x0, hit=hit):
            pitch = pw(f, (x0, 0.0), (x0 + ANTIC, -8.0 * x, io_sine), (hit, 90.0, in_quad))
            if f > hit:
                pitch = 90.0 - 10.0 * x * kick(seg(f, hit, x0 + DX), 1.0, 3.0)
            return LOC(up=pw(f, (hit - 2, 0.0), (x0 + DX, -0.15))), ROT(pitch=pitch), \
                SCL(vanish(f, x0 + DX - 3, x0 + DX))
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V12 - ACCORDION SPREAD  (fans out around the middle of EACH word)
# ============================================================

def v12_accordion_spread(master, letters):
    x, L = X(), letter_infos(letters)
    # ---- ENTRY: packed in the word centre, the middle letters open first, edges follow ----
    off = entry_cascade(L, "center", gap=1.4)
    D = entry_dur(15, off)
    master_push(master, 0.93)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def sidef(f, s0=s0, li=li):
            return -li.dx * (1.0 - spring(seg(f, s0, s0 + D), 0.10 * x, 0.40))

        def entry(f, s0=s0, sidef=sidef, li=li):
            fan = 1.0 - spring(seg(f, s0 + 1.5, s0 + D), 0.30 * x, 0.30)
            st = stretch_of(ddf(sidef, f), 0.45 * x, hi=1.4)
            sc = SQX(HIDDEN + (1.0 - HIDDEN) * spring(seg(f, s0, s0 + 0.6 * D), 0.12 * x, 0.35), st)
            rot = ROT(roll=30.0 * x * li.s * fan)
            return vadd(LOC(side=sidef(f)), pivot(rot, sc)), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v12 ----
    _loop_v12(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: open a little more (anticipation), then fold back in, edges first ----
    off = exit_cascade(L, "edges")
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0, li=li):
            side = pw(f, (x0, 0.0), (x0 + ANTIC, 0.06 * x * li.dx, io_sine), (x0 + DX, -li.dx, in_cubic))
            rot = ROT(roll=pw(f, (x0 + ANTIC, 0.0), (x0 + DX, -30.0 * x * li.s, in_quad)))
            sc = SCL(vanish(f, x0 + 0.5 * DX, x0 + DX))
            return vadd(LOC(side=side), pivot(rot, sc)), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V13 - REEL STOP  (slot reels: everything spins, the reels stop left to right)
# ============================================================

def v13_reel_stop(master, letters):
    x, L = X(), letter_infos(letters)
    P, V = 1.2, 0.35                       # reel window height, spin speed (units / frame)
    BR = 3.0 * (P / 2.0) / V               # brake frames (matches the spin speed - no speed jump)

    def window(y):
        """Reel window: fully visible near the letter's own spot, hidden at the window edges."""
        return max(HIDDEN, 1.0 - smooth((abs(y) - 0.28) / 0.3))

    off = entry_cascade(L, gap=1.6, beat=2.0, cap=13.0)
    D = entry_dur(14, off)
    stops = {}
    for li in L:
        ts = F_START + ENTRY_LEAD + off[li.name] + 0.5 * D
        stops[li.name] = ts
        tb = ts - BR

        def ypos(f, ts=ts, tb=tb):
            if f < tb:                                         # spinning: the strip repeats
                y = P / 2.0 + V * (tb - f)
                return ((y - P / 2.0) % P) - P / 2.0
            if f < ts:                                         # brake
                return (P / 2.0) * (1.0 - out_cubic(seg(f, tb, ts)))
            return -0.14 * x * kick(seg(f, ts, min(F_ENTRY_END, ts + 9)), 1.0, 3.5)   # reel bounce

        def entry(f, ts=ts, ypos=ypos):
            y = ypos(f)
            spd = V if f < ts - BR else ddf(ypos, f)
            st = stretch_of(spd, 1.7 * x, hi=1.6) * (1.0 - 0.12 * x * bump(f, ts + 1, 1.0, 3.0))
            return LOC(up=y), None, SQ(window(y), st)
        bake(li.b, F_START, F_ENTRY_END, entry)
    ng = word_count(L)
    wstop = [max([stops[li.name] for li in L if li.gi == g] or [F_START]) for g in range(ng)]
    bake_words(F_START, F_ENTRY_END, lambda f, gi: (
        None, None, SCL(1.0 + 0.06 * x * kick(seg(f, wstop[gi] + 1, min(F_ENTRY_END, wstop[gi] + 11))))))

    # ---- LOOP (31-85): one pass, see _loop_v13 ----
    _loop_v13(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: pull up (anticipation), then the reels spin away downwards ----
    off = exit_cascade(L, gap=0.8)
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ypos(f, x0=x0):
            return pw(f, (x0, 0.0), (x0 + ANTIC, 0.08 * x, io_sine), (x0 + DX, -P * 0.75, in_quad))

        def ex(f, ypos=ypos, x0=x0):
            y = ypos(f)
            s = window(y) if f < x0 + DX else HIDDEN
            return LOC(up=y), None, SQ(s, stretch_of(min(0.0, ddf(ypos, f)), 1.7 * x, hi=1.6))   # stretch only while spinning down
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V14 - STAMP SLAM  (typewriter / rubber stamp, one letter per beat)
# ============================================================

def v14_stamp_slam(master, letters):
    x, L = X(), letter_infos(letters)
    SL = 3.0                                    # frames from lift to impact
    off = entry_cascade(L, gap=1.8, beat=2.0, cap=13.0, min_dur=9.0)
    hits = []
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        hit = s0 + SL
        hits.append(hit)
        tilt = letter_seed(li, 1).uniform(-6.0, 6.0) * x

        def entry(f, s0=s0, hit=hit, tilt=tilt):
            if f < s0:
                return None, None, SCL(HIDDEN)
            if f < hit:                                   # coming down, accelerating
                u = in_quart(seg(f, s0, hit))
                sc = SCL(lerp(2.3, 1.0, u))
                rot = ROT(roll=tilt * (1.0 - u) + tilt * 0.5 * u)
                return vadd(LOC(depth=-0.4 * (1.0 - u), up=0.15 * (1.0 - u)), pivot(rot, sc)), rot, sc
            st = 1.0 - 0.22 * x * kick(seg(f, hit, min(F_ENTRY_END, hit + 8)), 1.0, 3.0)
            rot = ROT(roll=tilt * 0.5 * (1.0 - spring(seg(f, hit, min(F_ENTRY_END, hit + 10)), 0.3, 0.3)))
            return pivot(rot, None), rot, SQ(1.0, st)
        bake(li.b, F_START, F_ENTRY_END, entry)

    def m_entry(f):
        k = sum(kick(seg(f, h, min(F_ENTRY_END, h + 6)), 1.0, 4.0) for h in hits)
        return LOC(up=-0.012 * x * k), None, SCL(1.0 - 0.006 * x * k)
    bake(master, F_START, F_ENTRY_END, m_entry)

    # ---- LOOP (31-85): one pass, see _loop_v14 ----
    _loop_v14(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: backspace - press (anticipation), lift off towards the camera, gone; right to left ----
    off = exit_cascade(L, "reverse", gap=0.9)
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0):
            press = pw(f, (x0, 1.0), (x0 + 2, 1.0 - 0.12 * x, io_sine), (x0 + 3, 1.0, out_quad))
            s = pw(f, (x0 + 2, 1.0), (x0 + 5, 1.25, out_quad), (x0 + DX, HIDDEN, in_quad))
            sc = SQ(s, press)
            lift = seg(f, x0 + 2, x0 + DX)
            return vadd(LOC(depth=-0.4 * out_quad(lift), up=0.2 * in_quad(lift)), pivot(None, sc)), None, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V15 - FIREWORK BURST
# ============================================================

def v15_firework_burst(master, letters):
    x, L = X(), letter_infos(letters)
    ng = word_count(L)
    BEAT = 4.0 * CTX.get("stagger", 1.0)
    launch = [F_START + g * BEAT for g in range(ng)]
    burst = [t + 7.0 for t in launch]
    dmax = max([0.6 * abs(li.dx) for li in L] or [0.0])
    D = max(8.0, min(15.0, F_ENTRY_END - max(burst) - dmax))
    # ---- ENTRY: one rocket per word rises, bursts, the letters fly out on arcs to their spots ----
    for li in L:
        b0 = burst[li.gi]
        l0 = launch[li.gi]
        d = 0.6 * abs(li.dx)
        sgn = li.sd or li.a

        def entry(f, b0=b0, l0=l0, d=d, li=li, sgn=sgn):
            if f < l0:
                return None, None, SCL(HIDDEN)
            if f < b0 + d:                                    # the rocket (a small spark)
                u = seg(f, l0, b0)
                up = lerp(-1.9, 0.1, out_quad(u))
                return LOC(side=-li.dx, up=up), None, SQ(0.2, 1.6 - 0.6 * u)
            u = seg(f, b0 + d, b0 + d + D)
            t = spring(u, 0.08 * x, 0.40)
            lag = 1.0 - spring(seg(f, b0 + d + 1.5, b0 + d + D), 0.2 * x, 0.32)
            rot = ROT(roll=300.0 * sgn * lag)
            sc = SCL(0.2 + 0.8 * spring(seg(f, b0 + d, b0 + d + 0.7 * D), 0.3 * x, 0.3))
            return (vadd(LOC(side=-li.dx * (1.0 - t), up=0.1 * (1.0 - t) + 0.5 * x * hop(min(1.0, t))),
                         pivot(rot, sc)), rot, sc)
        bake(li.b, F_START, F_ENTRY_END, entry)
    bake(master, F_START, F_ENTRY_END, lambda f: (None, None, SCL(1.0 + 0.05 * x * sum(
        kick(seg(f, b, min(F_ENTRY_END, b + 10))) for b in burst))))

    # ---- LOOP (31-85): one pass, see _loop_v15 ----
    _loop_v15(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: implode a little (anticipation), then explode - ballistic arcs with gravity ----
    off = exit_cascade(L, "random", gap=0.8, cap=4.0, words="together", rng=random.Random(15))
    DX = exit_dur(off)
    for li in L:
        r = letter_seed(li, 16)
        x0 = F_EXIT_START + off[li.name]
        vx = (li.dx if abs(li.dx) > 1e-3 else r.uniform(-0.5, 0.5)) * 1.3 + r.uniform(-0.4, 0.4)
        vz = r.uniform(1.2, 2.2)
        spin = r.uniform(-300, 300)

        def ex(f, x0=x0, vx=vx, vz=vz, spin=spin, li=li):
            pull = smooth(seg(f, x0, x0 + ANTIC)) * (1.0 - seg(f, x0 + ANTIC, x0 + ANTIC + 1.5))
            t = seg(f, x0 + ANTIC, x0 + DX)
            fly = out_quad(t)
            side = vx * x * fly - 0.15 * li.dx * pull
            up = vz * x * fly - 2.6 * t * t
            rot = ROT(roll=spin * t)
            sc = SCL(pw(f, (x0, 1.0), (x0 + ANTIC, 0.9), (x0 + ANTIC + 2, 1.1, out_quad),
                        (x0 + DX, HIDDEN, in_quad)))
            return vadd(LOC(side=side, up=up), pivot(rot, sc)), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V16 - HINGE SWING  (hanging signs: the letters hang from their top edge)
# ============================================================

def v16_hinge_swing(master, letters):
    x, L = X(), letter_infos(letters)
    off = entry_cascade(L, gap=1.5)
    D = entry_dur(20, off)
    # ---- ENTRY: drop, the chain catches with a jolt, swing on the hinge until it calms ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        catch = s0 + 0.22 * D
        A = 38.0 * x * (li.sd or li.a)

        def entry(f, s0=s0, catch=catch, A=A):
            up = 1.3 * (1.0 - in_quad(seg(f, s0, catch)))
            j = kick(seg(f, catch, catch + 6), 1.0, 3.0)
            ang = A * settle(seg(f, catch, s0 + D), 2.2, 2.6)
            rot = ROT(roll=ang)
            sc = SQ(appear(f, s0, 2.5), 1.0 + 0.15 * x * j)
            return vadd(LOC(up=up - 0.06 * x * j), pivot(rot, sc, HINGE_H)), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v16 ----
    _loop_v16(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: swing back (anticipation), the hinge snaps, the letter tumbles down ----
    off = exit_cascade(L, "random", rng=random.Random(16))
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        sgn = li.sd or li.a

        def ex(f, x0=x0, sgn=sgn):
            sw = pw(f, (x0, 0.0), (x0 + 2, -10.0 * x * sgn, io_sine), (x0 + ANTIC + 1, 0.0, io_sine))
            if f < x0 + ANTIC + 1:
                rot = ROT(roll=sw)
                return pivot(rot, None, HINGE_H), rot, None
            u = seg(f, x0 + ANTIC + 1, x0 + DX)
            rot = ROT(roll=55.0 * sgn * in_quad(u))
            sc = SCL(vanish(f, x0 + 0.6 * DX, x0 + DX))
            return vadd(LOC(up=-2.3 * in_quad(u)), pivot(rot, sc)), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V17 - WHEEL ROLL  (rolls without slipping: turn = distance / radius)
# ============================================================

def v17_wheel_roll(master, letters):
    x, L = X(), letter_infos(letters)
    R, DIST = PIVOT_H, 3.4
    off = entry_cascade(L, "rtl", gap=1.4)
    D = entry_dur(17, off)
    # ---- ENTRY: roll in from the left, the leader first, rock back on the stop ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0):
            side = -DIST * (1.0 - spring(seg(f, s0, s0 + D), 0.04 * x, 0.5))
            rot = ROT(roll=math.degrees(side / R))
            sc = SCL(appear(f, s0, 3))
            return vadd(LOC(side=side), pivot(rot, sc)), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)
    master_push(master, 0.97)

    # ---- LOOP (31-85): one pass, see _loop_v17 ----
    _loop_v17(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: roll back a touch (anticipation), then accelerate away to the right ----
    off = exit_cascade(L, "rtl")
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0):
            side = pw(f, (x0, 0.0), (x0 + ANTIC, -0.12 * x, io_sine), (x0 + DX, 3.6, in_cubic))
            rot = ROT(roll=math.degrees(side / R))
            sc = SCL(vanish(f, x0 + 0.65 * DX, x0 + DX))
            return vadd(LOC(side=side), pivot(rot, sc)), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V18 - ZIPPER SLIDE  (letters slide in from alternating sides and interlock)
# ============================================================

def v18_zipper_slide(master, letters):
    x, L = X(), letter_infos(letters)
    DIST = 3.0
    off = entry_cascade(L, gap=1.6)
    D = entry_dur(14, off)
    # ---- ENTRY: slide in, stretched by the speed; braking makes the top lean forward (drag) ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        dr = -1.0 if li.i % 2 == 0 else 1.0

        def sidef(f, s0=s0, dr=dr):
            return dr * DIST * (1.0 - spring(seg(f, s0, s0 + D), 0.05 * x, 0.45))

        def entry(f, s0=s0, sidef=sidef):
            acc = sidef(f + 1) - 2.0 * sidef(f) + sidef(f - 1)
            lean = max(-25.0, min(25.0, -260.0 * x * acc))
            st = stretch_of(ddf(sidef, f), 0.35 * x, hi=1.7)
            return LOC(side=sidef(f)), ROT(roll=lean), SQX(appear(f, s0, 2), st)
        bake(li.b, F_START, F_ENTRY_END, entry)
    master_push(master, 0.97)

    # ---- LOOP (31-85): one pass, see _loop_v18 ----
    _loop_v18(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: wind back (anticipation), then zip straight through to the other side ----
    off = exit_cascade(L)
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        dr = -1.0 if li.i % 2 == 0 else 1.0           # came from dr, leaves to -dr

        def sidef(f, x0=x0, dr=dr):
            return pw(f, (x0, 0.0), (x0 + ANTIC, 0.08 * x * dr, io_sine), (x0 + DX, -3.2 * dr, in_cubic))

        def ex(f, x0=x0, sidef=sidef, dr=dr):
            lean = pw(f, (x0, 0.0), (x0 + ANTIC, -8.0 * x * dr, io_sine), (x0 + DX, 4.0 * dr))
            st = stretch_of(ddf(sidef, f), 0.35 * x, hi=1.8)
            return LOC(side=sidef(f)), ROT(roll=lean), SQX(vanish(f, x0 + 0.7 * DX, x0 + DX), st)
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V19 - RUBBER SNAP  (each word is a rubber band; uses the word parent bones)
# ============================================================

def v19_rubber_snap(master, letters):
    x, L = X(), letter_infos(letters)
    ng = word_count(L)
    BEAT = 5.0 * CTX.get("stagger", 1.0)
    have_roots = any(r is not None for r in CTX["wroots"])
    t0s = [F_START + g * BEAT for g in range(ng)] if have_roots else [F_START]
    SNAP = 4.0
    SD = 18.0

    def band_entry(f, t0):
        if f < t0:
            return None, None, SCL(HIDDEN)
        line = seg(f, t0, t0 + 3)
        u = seg(f, t0 + SNAP, t0 + SNAP + SD)
        side = lerp(2.6, 1.0, spring(u, 0.20 * x, 0.28))
        up = lerp(0.06, 1.0, spring(u, 0.28 * x, 0.34))
        if f < t0 + SNAP:
            side, up = lerp(1.6, 2.6, out_cubic(line)), lerp(HIDDEN, 0.06, out_cubic(line))
        return None, None, SCL(1.0, up=up, side=side)

    # ---- ENTRY: a thin stretched line snaps back into the word, wobbling like rubber ----
    if have_roots:
        bake_words(F_START, F_ENTRY_END, lambda f, gi: band_entry(f, t0s[gi]))
    else:
        bake(master, F_START, F_ENTRY_END, lambda f: band_entry(f, t0s[0]))
    for li in L:
        t0 = t0s[li.gi] if have_roots else t0s[0]
        d = t0 + SNAP + 0.6 * abs(li.dx)              # the ends of the band react last

        def entry(f, d=d, li=li):
            k = kick(seg(f, d, min(F_ENTRY_END, d + 12)), 1.25, 3.0)
            rot = ROT(roll=10.0 * x * li.s * k)
            return vadd(LOC(up=0.04 * x * k), pivot(rot, None)), rot, None
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v19 ----
    _loop_v19(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: squeeze (anticipation), stretch out into a line, snap away ----
    def band_exit(f, gi):
        x0 = F_EXIT_START + 2.0 * gi * CTX.get("stagger", 1.0)
        side = pw(f, (x0, 1.0), (x0 + ANTIC, 0.85, io_sine), (F_END - 2, 3.0, in_cubic), (F_END, HIDDEN, in_quad))
        up = pw(f, (x0, 1.0), (x0 + ANTIC, 1.0 / 0.85 ** 0.5, io_sine), (F_END - 3, 0.04, in_cubic))
        return None, None, SCL(1.0, up=up, side=side)
    if have_roots:
        bake_words(F_EXIT_START, F_END, band_exit)
    else:
        bake(master, F_EXIT_START, F_END, lambda f: band_exit(f, 0))
    off = exit_cascade(L, "edges", cap=4.0)          # the band snaps from its ends inward
    for li in L:
        t0 = 94.0 + off[li.name]
        bake(li.b, F_EXIT_START, F_END,
             lambda f, t0=t0: (None, None, SCL(vanish(f, t0, min(F_END, t0 + 3.0)))))


# ============================================================
# V20 - SPLIT FLAP  (airport departure board)
# ============================================================

def v20_split_flap(master, letters):
    x, L = X(), letter_infos(letters)
    FLIPS = 4
    off = entry_cascade(L, gap=1.6)
    D = entry_dur(19, off)
    SETTLE = 5.0
    per = (D - SETTLE) / FLIPS
    # ---- ENTRY: the flaps fall half a turn at a time (each one accelerates, then clacks) ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        t_end = s0 + FLIPS * per

        def entry(f, s0=s0, t_end=t_end):
            done = sum(in_quad(seg(f, s0 + k * per, s0 + k * per + 0.72 * per)) for k in range(FLIPS))
            pitch = -180.0 * (FLIPS - done) - 8.0 * x * kick(seg(f, t_end, t_end + SETTLE), 1.0, 3.0)
            st = 1.0 - 0.05 * x * sum(bump(f, s0 + k * per + 0.72 * per, 0.8, 1.5) for k in range(FLIPS))
            rot = ROT(pitch=pitch)
            sc = SQ(appear(f, s0, 2), st)
            return pivot(rot, sc), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v20 ----
    _loop_v20(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: lift back (anticipation), then each flap falls forward and disappears ----
    off = exit_cascade(L, gap=0.8)
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0):
            pitch = pw(f, (x0, 0.0), (x0 + ANTIC, -12.0 * x, io_sine), (x0 + DX - 1, 90.0, in_quad))
            sc = SCL(vanish(f, x0 + DX - 3, x0 + DX))
            rot = ROT(pitch=pitch)
            return pivot(rot, sc), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V21 - VORTEX SPIRAL
# ============================================================

def v21_vortex_spiral(master, letters):
    x, L = X(), letter_infos(letters)
    RADD, TURN = 2.0, 1.3 * math.pi
    off = entry_cascade(L, gap=1.4, cap=10.0)
    D = entry_dur(18, off, end=F_ENTRY_END - 2)
    # ---- ENTRY: spiral in from a wide orbit, the letter turns with the orbit and lags behind ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        r0, a0 = math.hypot(li.rx, li.rz), math.atan2(li.rz, li.rx)

        def ang(f, s0=s0):
            return TURN * (1.0 - out_quad(seg(f, s0, s0 + D)))

        def entry(f, s0=s0, r0=r0, a0=a0, ang=ang):
            r = r0 + RADD * (1.0 - spring(seg(f, s0, s0 + D), 0.06 * x, 0.45, soft=True))
            a = a0 + ang(f)
            side, up = r * math.cos(a) - li.rx, r * math.sin(a) - li.rz
            rot = ROT(roll=-math.degrees(ang(f - 1.5)))
            sc = SCL(0.25 + 0.75 * spring(seg(f, s0, s0 + 0.8 * D), 0.15 * x, 0.35))
            if f < s0:
                sc = SCL(HIDDEN)
            return vadd(LOC(side=side, up=up), pivot(rot, sc)), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v21 ----
    _loop_v21(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: swell outward (anticipation), then get sucked into the centre ----
    rad = cascade(L, 1.0, 0.0, 4.0, "radial", "together")
    top = max(rad.values() or [0.0])
    off = {k: top - v for k, v in rad.items()}                  # outer letters go first
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        r0, a0 = math.hypot(li.rx, li.rz), math.atan2(li.rz, li.rx)

        def ex(f, x0=x0, r0=r0, a0=a0):
            r = pw(f, (x0, r0), (x0 + ANTIC, r0 + 0.12 * x, io_sine), (x0 + DX, 0.0, in_cubic))
            da = TURN * 0.9 * in_cubic(seg(f, x0 + ANTIC, x0 + DX))
            a = a0 + da
            rot = ROT(roll=-math.degrees(da))
            sc = SCL(vanish(f, x0 + 0.4 * DX, x0 + DX))
            return vadd(LOC(side=r * math.cos(a) - li.rx, up=r * math.sin(a) - li.rz), pivot(rot, sc)), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V22 - CARD DEAL  (dealt one by one from a deck at the bottom left)
# ============================================================

def v22_card_deal(master, letters):
    x, L = X(), letter_infos(letters)
    DECK = (-(CTX["span"] * 0.5 + 2.2), -1.8)             # from the text centre, bone units
    off = entry_cascade(L, gap=1.6, beat=2.0, cap=13.0)
    D = entry_dur(14, off)
    # ---- ENTRY: thrown along an arc, spinning, slides past its spot and settles back ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        p0 = (DECK[0] - li.rx, DECK[1] - li.rz)

        def entry(f, s0=s0, p0=p0):
            u = seg(f, s0, s0 + D)
            t = spring(u, 0.06 * x, 0.5)
            px, pz = _arc(p0, t, -0.25)
            rot = ROT(roll=-150.0 * (1.0 - spring(seg(f, s0 + 1, s0 + D), 0.12 * x, 0.35)))
            sc = SCL(appear(f, s0, 2) * lerp(0.7, 1.0, out_cubic(seg(f, s0, s0 + 0.4 * D))))
            return vadd(LOC(side=px, up=pz, depth=-0.25 * hop(min(1.0, t))), pivot(rot, sc)), rot, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v22 ----
    _loop_v22(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: lift (anticipation), then gathered back into the deck, last card first ----
    off = exit_cascade(L, "reverse", gap=0.8)
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        p0 = (DECK[0] - li.rx, DECK[1] - li.rz)

        def ex(f, x0=x0, p0=p0):
            lift = smooth(seg(f, x0, x0 + ANTIC))
            t = 1.0 - in_cubic(seg(f, x0 + ANTIC, x0 + DX))
            px, pz = _arc(p0, t, -0.25)
            rot = ROT(roll=-150.0 * in_quad(seg(f, x0 + ANTIC, x0 + DX)))
            sc = SCL(pw(f, (x0 + ANTIC, 1.0), (x0 + DX - 2, 0.6), (x0 + DX, HIDDEN, in_quad)))
            return vadd(LOC(side=px, up=pz + 0.05 * x * lift, depth=-0.1 * x * lift), pivot(rot, sc)), rot, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V23 - SHOCKWAVE RIPPLE  (everything radiates from the text centre)
# ============================================================

def v23_shockwave_ripple(master, letters):
    x, L = X(), letter_infos(letters)
    dist = {li.name: math.hypot(li.rx, li.rz) for li in L}
    dmax = max(dist.values() or [1.0]) or 1.0
    st = CTX.get("stagger", 1.0)
    C = min(2.2, 8.0 / dmax) * st                         # frames per unit: speed of the ring
    # ---- ENTRY: a ring expands; each letter pops out of the screen as it passes ----
    bake(master, F_START, F_ENTRY_END, lambda f: (None, None, SCL(1.0 + 0.04 * x * kick(seg(f, 2, 14)))))
    for li in L:
        d = dist[li.name] * C
        s0 = F_START + 1.0 + d
        t2 = F_START + 12.0 + d                             # second, smaller ring

        def entry(f, s0=s0, t2=t2):
            k1 = kick(seg(f, s0, min(F_ENTRY_END, s0 + 12)), 1.0, 3.0)
            k2 = kick(seg(f, t2, min(F_ENTRY_END, t2 + 9)), 1.0, 3.0)
            s = HIDDEN + (1.0 - HIDDEN) * spring(seg(f, s0, s0 + 10), 0.22 * x, 0.32)
            sc = SCL(s * (1.0 + 0.06 * x * k2))
            loc = LOC(up=0.25 * x * k1 + 0.08 * x * k2, depth=-0.5 * (1.0 - out_cubic(seg(f, s0, s0 + 8))))
            return vadd(loc, pivot(None, sc)), None, sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v23 ----
    _loop_v23(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: push outward (anticipation), then implode into the centre, outer letters first ----
    rad = cascade(L, 1.0, 0.0, 4.0, "radial", "together")
    top = max(rad.values() or [0.0])
    off = {k: top - v for k, v in rad.items()}
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        dd = dist[li.name] or 1.0
        ux, uz = li.rx / dd, li.rz / dd

        def ex(f, x0=x0, ux=ux, uz=uz, li=li):
            push = 0.08 * x * smooth(seg(f, x0, x0 + ANTIC)) * (1.0 - seg(f, x0 + ANTIC, x0 + ANTIC + 2))
            t = in_cubic(seg(f, x0 + ANTIC, x0 + DX))
            rot = ROT(roll=90.0 * (li.sd or li.a) * t)
            sc = SCL(vanish(f, x0 + ANTIC, x0 + DX))
            return (vadd(LOC(side=ux * push - li.rx * t, up=uz * push - li.rz * t), pivot(rot, sc)), rot, sc)
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V24 - BUBBLE FLOAT
# ============================================================

def v24_bubble_float(master, letters):
    x, L = X(), letter_infos(letters)
    off = entry_cascade(L, "random", gap=1.4, rng=random.Random(24))
    D = entry_dur(18, off)
    # ---- ENTRY: rise in a wobbling bubble that drifts side to side, bob into place ----
    for li in L:
        r = letter_seed(li, 24)
        s0 = F_START + ENTRY_LEAD + off[li.name]
        ph = r.uniform(0.0, 2.0 * math.pi)

        def entry(f, s0=s0, ph=ph):
            u = seg(f, s0, s0 + D)
            fade = 1.0 - smoother(u)
            up = -1.7 * (1.0 - spring(u, 0.05 * x, 0.5, soft=True))
            side = 0.12 * x * math.sin(2.0 * math.pi * 1.5 * u + ph) * fade
            st = 1.0 + 0.12 * x * math.sin(2.0 * math.pi * 3.0 * u + ph) * fade
            s = appear(f, s0, 2) * lerp(0.25, 1.0, out_cubic(seg(f, s0, s0 + 0.6 * D)))
            s *= 1.0 + 0.08 * x * kick(seg(f, s0 + 0.7 * D, s0 + D))
            sc = SQ(s, st)
            return vadd(LOC(up=up, side=side), pivot(None, sc)), ROT(roll=6.0 * x * math.sin(2.0 * math.pi * 1.5 * u + ph + 1.0) * fade), sc
        bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v24 ----
    _loop_v24(master, L, x * CTX.get("loop_energy", 1.0))

    # ---- EXIT: squeeze down (anticipation), float up, swell ... pop! ----
    off = exit_cascade(L, "random", rng=random.Random(25))
    DX = exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        ph = letter_seed(li, 26).uniform(0.0, 2.0 * math.pi)

        def ex(f, x0=x0, ph=ph):
            st = pw(f, (x0, 1.0), (x0 + ANTIC, 1.0 - 0.15 * x, io_sine), (x0 + ANTIC + 2, 1.05, out_quad))
            up = pw(f, (x0, 0.0), (x0 + ANTIC, -0.06, io_sine), (x0 + DX, 1.0, in_quad))
            side = 0.08 * x * math.sin(ph + 2.0 * math.pi * seg(f, x0, x0 + DX))
            side -= 0.08 * x * math.sin(ph)
            s = pw(f, (x0, 1.0), (x0 + DX - 3, 1.08), (x0 + DX - 1.5, 1.0 + 0.3 * x, out_quad),
                   (x0 + DX, HIDDEN, in_quad))
            sc = SQ(s, st)
            return vadd(LOC(up=up, side=side * seg(f, x0, x0 + 2)), pivot(None, sc)), None, sc
        bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# VARIATIONS
# ============================================================

VARIATIONS = [
    ("V1_Elastic_Pop", v1_elastic_pop),
    ("V2_Bounce_Drop", v2_bounce_drop),
    ("V3_Spin_Flip", v3_spin_flip),
    ("V4_Slam_Shake", v4_slam_shake),
    ("V5_Pendulum_Swing", v5_pendulum_swing),
    ("V6_Rocket_Rise", v6_rocket_rise),
    ("V7_Jelly_Wobble", v7_jelly_wobble),
    ("V8_Spin_Zoom", v8_spin_zoom),
    ("V9_Scatter_Assemble", v9_scatter_assemble),
    ("V10_Glitch_Flicker", v10_glitch_flicker),
    ("V11_Domino_Flip", v11_domino_flip),
    ("V12_Accordion_Spread", v12_accordion_spread),
    ("V13_Reel_Stop", v13_reel_stop),
    ("V14_Stamp_Slam", v14_stamp_slam),
    ("V15_Firework_Burst", v15_firework_burst),
    ("V16_Hinge_Swing", v16_hinge_swing),
    ("V17_Wheel_Roll", v17_wheel_roll),
    ("V18_Zipper_Slide", v18_zipper_slide),
    ("V19_Rubber_Snap", v19_rubber_snap),
    ("V20_Split_Flap", v20_split_flap),
    ("V21_Vortex_Spiral", v21_vortex_spiral),
    ("V22_Card_Deal", v22_card_deal),
    ("V23_Shockwave_Ripple", v23_shockwave_ripple),
    ("V24_Bubble_Float", v24_bubble_float),
]

VARIATION_DESCRIPTIONS = {
    1: "Springy pop-in with dragging tilt, one heartbeat, crouch + pop-out",
    2: "Real bounce physics with squash, stadium-wave hops, hop + fall away",
    3: "360° coin spin-in with overshoot, coin wobble wave, wind-up spin-out",
    4: "Huge slam + damped shake + shockwave, power tremble, zoom-through",
    5: "Roly-poly drop and rock, metronome sway, rock back and tip over",
    6: "Rocket launch with stretch, hover float, crouch + blast off",
    7: "Jelly plop and jiggle, squishy wobble, squash-jump out",
    8: "540° spin zoom with dragging letters, glint sweep, spin zoom-out",
    9: "Arcing scatter fly-in, magnet orbit, burst scatter out",
    10: "Digital flicker + lock-in, one glitch burst, CRT power-off",
    11: "Stand up from flat in a chain, domino ripple, topple over",
    12: "Fan out from each word's middle, bellows breathe, fold back",
    13: "Slot reels spin and stop left to right, reel nudge wave, spin away",
    14: "Typewriter stamps one by one, re-ink press, backspace out",
    15: "Rocket per word bursts into letters, twinkles, explode out",
    16: "Hanging signs catch and swing, wind sway, hinge snaps",
    17: "Rolls in like wheels (no sliding), rocking, rolls out",
    18: "Alternating slides interlock, zipper shimmy, zip through",
    19: "Rubber-band words snap into shape, tugs, stretch away",
    20: "Airport split-flap flips, flap-tip wave, flaps fall",
    21: "Spiral in from a vortex, rotating wave, sucked into centre",
    22: "Dealt like cards from a deck, floating tilt, gathered back",
    23: "Shockwave rings pop letters out, one ripple, implode",
    24: "Bubbles rise and wobble, floating bob, float up and pop",
}
# ============================================================
# EXTRA VARIATIONS  V25 - V44  -  SAFE REVISION  (20 new Entry / Loop / Exit actions)
#
# PASTE this WHOLE block ONCE, directly AFTER the VARIATION_DESCRIPTIONS = { ... } dictionary
# and BEFORE the "# RIG CREATION" banner. Nothing that already exists is edited.
#
# Same builders / numbers as your hardened revision. What is different:
#   * NO existing name is re-defined (bake, entry_dur, exit_dur, entry_cascade, exit_cascade,
#     ddf, master_push and the F_* constants stay exactly as they are), so V1 - V24 build
#     exactly as before. Every helper of this block has its own new name (_x_..., _v...).
#   * Nothing touches Blender data while a variation is being built (the old action, scene
#     frame, F-Curves ...). The check at the end of every variation is a pure audit of the
#     animation functions: each curve must be exactly at rest on frames 29/30, 31, 85 and 86.
#     (The action itself is verified by the add-on's own Verify / Build All.)
#   * _vsettle(u <= 0) is 1.0 again (like settle) - it was 0.0 and made the V29 hello wave pop.
#
# Direction reminder:  LOC(depth = NEGATIVE) = TOWARD the camera, POSITIVE = away.
#   WAVING        V25 - V30
#   CAMERA MOVES  V31 - V38
#   SCALING       V39 - V44
# ============================================================

VERTIGO_K = 0.22          # V44: scale compensation per unit of depth (tweak to taste)
XTRA_AUDIT = True         # print a line when a baked curve is not exactly at rest on a clip border
XTRA_STRICT = False       # True -> raise instead (that variation then fails to build)

_ENTRY_SETTLE_FRAME = float(F_ENTRY_END - 1)    # entries are finished one frame before the border
_X_REC = None                                   # curves of the variation that is being built


def _xs(li):
    return li.sd or li.a


def _xclamp(v, lo, hi):
    return max(lo, min(hi, v))


def _safe_mid(a, b, target):
    """Clamp target strictly inside (a, b) so pw() knots never collide or invert."""
    a, b = float(a), float(b)
    if b <= a:
        return a
    eps = min(0.5, 0.25 * (b - a))
    return _xclamp(float(target), a + eps, b - eps)


def _exit_antic(dx):
    """Anticipation length that always fits inside the exit duration dx."""
    dx = float(dx)
    return min(float(ANTIC), max(0.5, 0.45 * dx))


def _capped_lags(raw_lags, min_m_dur=10.0):
    """Scale the master-follow lags so (master end + biggest lag) <= the settle frame."""
    total_avail = float(_ENTRY_SETTLE_FRAME - F_START)
    min_m = min(float(min_m_dur), max(2.0, total_avail * 0.5))
    max_allowed = max(0.0, total_avail - min_m)
    max_raw = max(raw_lags.values(), default=0.0)
    if max_raw > max_allowed and max_raw > 0.0:
        scale = max_allowed / max_raw
        return {k: v * scale for k, v in raw_lags.items()}
    return dict(raw_lags)


# ============================================================
# CURVE PRIMITIVES (they only call the existing easing functions)
# ============================================================

def _vspring(u, *args, **kwargs):
    """spring() that lands on exactly 1.0 (zero speed) at u >= 1."""
    u = float(u)
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    val = float(spring(u, *args, **kwargs))
    return val + (1.0 - val) * smoother(seg(u, 0.75, 1.0))


def _vsettle(u, *args, **kwargs):
    """settle() (1 -> 0 damped wobble) that ends on exactly 0.0 at u >= 1."""
    u = float(u)
    if u <= 0.0:
        return 1.0
    if u >= 1.0:
        return 0.0
    val = float(settle(u, *args, **kwargs))
    return val * (1.0 - smoother(seg(u, 0.75, 1.0)))


def _vkick(u, *args, **kwargs):
    """kick() that ends on exactly 0.0 at u >= 1."""
    u = float(u)
    if u <= 0.0 or u >= 1.0:
        return 0.0
    val = float(kick(u, *args, **kwargs))
    return val * (1.0 - smoother(seg(u, 0.75, 1.0)))


def _vappear(f, s0, dur):
    """appear() that is at exactly 1.0 on or before the settle frame."""
    s0 = float(s0)
    d = min(float(dur), max(0.25, _ENTRY_SETTLE_FRAME - s0))
    if float(f) >= s0 + d:
        return 1.0
    return float(appear(f, s0, d))


def _vvanish(f, t0, t1):
    """vanish() that stays at exactly 1.0 up to frame 86 and ends on HIDDEN at t1."""
    t1 = float(t1)
    min_start = float(F_EXIT_START) + 0.25
    t0 = min(max(float(t0), min_start), max(min_start, t1 - 0.25))
    if t1 <= t0:
        t1 = t0 + 0.25
    f = float(f)
    if f <= t0:
        return 1.0
    if f >= t1:
        return float(HIDDEN)
    return float(vanish(f, t0, t1))


def _vpw(f, *knots):
    """pw() with the first / last value pinned outside the knots."""
    if not knots:
        return 0.0
    f = float(f)
    if f <= float(knots[0][0]):
        return float(knots[0][1])
    if f >= float(knots[-1][0]):
        return float(knots[-1][1])
    return float(pw(f, *knots))


# ============================================================
# TIMING HELPERS  (own copies - the originals are left alone)
# ============================================================

def _x_entry_cascade(L, *args, **kwargs):
    off = dict(entry_cascade(L, *args, **kwargs))
    if not off:
        return off
    max_off = max(off.values())
    max_allowed_off = max(0.0, (_ENTRY_SETTLE_FRAME - float(F_START + ENTRY_LEAD)) - 8.0)
    if max_off > max_allowed_off and max_off > 0.0:
        scale = max_allowed_off / max_off
        off = {k: v * scale for k, v in off.items()}
    return off


def _x_entry_dur(base_d, off):
    """Entry length so that the LAST letter lands on the settle frame (29)."""
    max_off = max(off.values()) if off else 0.0
    avail = _ENTRY_SETTLE_FRAME - (float(F_START + ENTRY_LEAD) + max_off)
    if avail <= 0.5:
        raise ValueError("Insufficient entry frames (%.2f)" % avail)
    return min(float(base_d), avail)


def _x_exit_cascade(L, *args, **kwargs):
    off = dict(exit_cascade(L, *args, **kwargs))
    if not off:
        return off
    max_off = max(off.values())
    total_exit = float(F_END - F_EXIT_START)
    min_dx = max(float(ANTIC) + 3.0, 6.0)
    max_allowed_off = max(0.0, total_exit - min_dx)
    if max_off > max_allowed_off and max_off > 0.0:
        scale = max_allowed_off / max_off
        off = {k: v * scale for k, v in off.items()}
    return off


def _x_exit_dur(off):
    max_off = max(off.values()) if off else 0.0
    avail = float(F_END - F_EXIT_START) - max_off
    if avail <= 0.5:
        raise ValueError("Insufficient exit frames (%.2f)" % avail)
    return avail


def _x_ddf(fn, f):
    """Speed (per frame) of a scalar curve fn(f) - a tight central difference."""
    f = float(f)
    h = 1e-4
    val = (fn(f + h) - fn(f - h)) / (2.0 * h)
    return 0.0 if abs(val) < 1e-9 else val


def _env(f, fade=5.0):
    """Idle envelope: exactly 0 (with zero speed) on frame 31 and 85."""
    f = float(f)
    if f <= float(F_LOOP_START) or f >= float(F_IDLE_END):
        return 0.0
    span = max(1.0, float(F_IDLE_END - F_LOOP_START))
    fade = min(float(fade), span * 0.25)
    return (smooth(seg(f, F_LOOP_START, F_LOOP_START + fade))
            * (1.0 - smooth(seg(f, F_IDLE_END - fade, F_IDLE_END))))


def _x_master_push(master, s0=0.96):
    """Moving hold for the master (entry), a breath in the loop and a slight shrink in the exit."""
    _x_bake(master, F_START, F_ENTRY_END,
            lambda f: (None, None, SCL(s0 + (1.0 - s0) * smoother(seg(f, F_START, _ENTRY_SETTLE_FRAME)))))
    _x_bake(master, F_LOOP_START, F_IDLE_END,
            lambda f: (None, None, SCL(1.0 + 0.012 * X() * lwave(f, 1) * _env(f))))
    _x_bake(master, F_EXIT_START, F_END,
            lambda f: (None, None, SCL(1.0 - (1.0 - s0) * in_quad(seg(f, F_EXIT_START, F_END)))))


# ============================================================
# BAKE + AUDIT  (pure Python: no Blender data is read or written)
# ============================================================

def _x_bake(bone, f0, f1, fn):
    """Exactly the existing bake(), plus: remember the curve so it can be audited afterwards."""
    if _X_REC is not None:
        _X_REC.append((bone, int(f0), int(f1), fn))
    bake(bone, f0, f1, fn)


def _x_dev(pose):
    """Largest distance of one (loc, rot, scl) result from the rest pose (None = rest)."""
    d = 0.0
    for v, rest in zip(pose, (0.0, 0.0, 1.0)):
        if v is not None:
            for c in v:
                d = max(d, abs(c - rest))
    return d


def _x_audit(vname, recs):
    """Every curve has to be exactly at rest on the clip borders: frames 29 / 30 (entry end),
    31 and 85 (loop ends), 86 (exit start). Frames 30 / 31 / 85 / 86 themselves are keyed as the
    rest pose by the add-on, which also gives flat Bezier handles there (zero speed)."""
    probes = {(F_START, F_ENTRY_END): (F_ENTRY_END - 1, F_ENTRY_END),
              (F_LOOP_START, F_IDLE_END): (F_LOOP_START, F_IDLE_END),
              (F_EXIT_START, F_END): (F_EXIT_START,)}
    bad = []
    for bone, f0, f1, fn in recs:
        for f in probes.get((f0, f1), ()):
            try:
                d = _x_dev(fn(f))
            except Exception as err:
                bad.append("%s @ %d: %s" % (bone.name, f, err))
                continue
            if d > 1e-5:
                bad.append("%s @ %d: %.5f from rest" % (bone.name, f, d))
    if bad:
        msg = "%s: %d curve(s) not at rest on a clip border: %s" % (vname, len(bad), "; ".join(bad[:4]))
        if XTRA_STRICT:
            raise AssertionError(msg)
        print("[Win Anim V25-44] " + msg)


def _x_guarded(fn):
    """Wrap a builder: record its curves while it runs, audit them when it is done."""
    def wrapper(master, letters):
        global _X_REC
        prev = _X_REC
        _X_REC = [] if XTRA_AUDIT else None
        try:
            res = fn(master, letters)
            if _X_REC is not None:
                _x_audit(fn.__name__, _X_REC)
            return res
        finally:
            _X_REC = prev
    wrapper.__name__ = fn.__name__
    wrapper.__doc__ = fn.__doc__
    return wrapper


# ============================================================
# V25 - FLAG WAVE
# ============================================================

@_x_guarded
def v25_flag_wave(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5)
    D = _x_entry_dur(17, off)
    _x_master_push(master, 0.96)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0):
            u = seg(f, s0, s0 + D)
            fade = 1.0 - smoother(u)
            w = 2.0 * math.pi * 1.75 * u
            depth = 2.4 * (1.0 - out_cubic(u)) + 0.35 * x * math.sin(w + 0.8) * fade
            up = 0.42 * x * math.sin(w + 1.6) * fade
            rot = ROT(roll=-20.0 * x * math.cos(w + 1.6) * fade)
            return vadd(LOC(up=up, depth=depth), pivot(rot, None)), rot, SCL(_vappear(f, s0, 3))

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v25 ----
    _loop_v25(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.8)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        amp_end = min(x0 + DX, x0 + antic + 3.0)

        def ex(f, x0=x0, amp_end=amp_end):
            u = seg(f, x0, x0 + DX)
            amp = smooth(seg(f, x0, amp_end))
            w = 2.0 * math.pi * 1.5 * u
            side = _vpw(f, (x0, 0.0), (x0 + antic, -0.12 * x, io_sine), (x0 + DX, 3.6, in_cubic))
            up = 0.35 * x * math.sin(w) * amp
            depth = -0.5 * x * math.sin(w + 1.0) * amp
            rot = ROT(
                roll=_vpw(f, (x0 + antic, 0.0), (x0 + DX, -50.0 * x, in_quad))
                + 14.0 * x * math.cos(w) * amp
            )
            sc = SCL(_vvanish(f, x0 + 0.55 * DX, x0 + DX))
            return vadd(LOC(side=side, up=up, depth=depth), pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V26 - OCEAN SWELL
# ============================================================

@_x_guarded
def v26_ocean_swell(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5)
    D = _x_entry_dur(19, off)
    _x_master_push(master, 0.97)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0):
            u = seg(f, s0, s0 + D)
            fade = 1.0 - smoother(u)
            w = 2.0 * math.pi * 1.5 * u
            side = -2.8 * (1.0 - _vspring(u, 0.06 * x, 0.45)) + 0.10 * x * math.sin(w) * fade
            up = 0.40 * x * math.sin(w + 0.9) * fade
            rot = ROT(
                pitch=5.0 * x * math.sin(w + 2.0) * fade,
                roll=-17.0 * x * math.cos(w + 0.9) * fade,
            )
            return vadd(LOC(side=side, up=up), pivot(rot, None)), rot, SCL(_vappear(f, s0, 3))

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v26 ----
    _loop_v26(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, "rtl", gap=0.8)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        amp_end = min(x0 + DX, x0 + antic + 2.0)

        def ex(f, x0=x0, amp_end=amp_end):
            amp = smooth(seg(f, x0, amp_end))
            u = seg(f, x0 + antic, x0 + DX)
            sw = math.sin(2.0 * math.pi * 1.25 * seg(f, x0, x0 + DX)) * amp
            side = _vpw(f, (x0, 0.0), (x0 + antic, -0.15 * x, io_sine), (x0 + DX, 3.8, in_cubic))
            up = 0.3 * x * sw - 0.9 * in_quad(u)
            rot = ROT(
                roll=_vpw(f, (x0 + antic, 0.0), (x0 + DX, -35.0 * x, in_quad)),
                pitch=6.0 * x * sw,
            )
            sc = SCL(_vvanish(f, x0 + 0.55 * DX, x0 + DX))
            return vadd(LOC(side=side, up=up), pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V27 - TIDAL NOD
# ============================================================

@_x_guarded
def v27_tidal_nod(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5)
    D = _x_entry_dur(16, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0):
            t = _vspring(seg(f, s0, s0 + D), 0.12 * x, 0.38)
            lean = 1.0 - t
            sc = SCL(_vappear(f, s0, 3) * (1.0 + 0.35 * lean))
            return LOC(depth=-1.4 * lean), ROT(pitch=68.0 * x * lean), sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v27 ----
    _loop_v27(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.8)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        t_mid = _safe_mid(x0 + antic, x0 + DX, x0 + 0.55 * DX)

        def ex(f, x0=x0, t_mid=t_mid):
            pitch = _vpw(f, (x0, 0.0), (x0 + antic, -12.0 * x, io_sine), (x0 + DX, 75.0 * x, in_cubic))
            depth = _vpw(f, (x0 + antic, 0.0), (x0 + DX, -2.4, in_cubic))
            s = _vpw(f, (x0 + antic, 1.0), (t_mid, 1.3, io_sine), (x0 + DX, HIDDEN, in_quad))
            return LOC(depth=depth), ROT(pitch=pitch), SCL(s)

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V28 - SNAKE TRAIL
# ============================================================

@_x_guarded
def v28_snake_trail(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5, beat=2.0, cap=13.0)
    D = _x_entry_dur(17, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def sidep(f, s0=s0):
            return -3.6 * (1.0 - out_cubic(seg(f, s0, s0 + D)))

        def upp(f, s0=s0):
            u = seg(f, s0, s0 + D)
            return -0.9 * x * math.sin(2.0 * math.pi * 1.5 * u) * (1.0 - u)

        def entry(f, s0=s0, sidep=sidep, upp=upp):
            u = seg(f, s0, s0 + D)
            head = math.degrees(math.atan2(_x_ddf(upp, f), _x_ddf(sidep, f) + 1e-6))
            lean = _xclamp(-0.45 * head, -28.0, 28.0) * (1.0 - smoother(seg(u, 0.65, 1.0)))
            rot = ROT(roll=lean)
            return vadd(LOC(side=sidep(f), up=upp(f)), pivot(rot, None)), rot, SCL(_vappear(f, s0, 3))

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v28 ----
    _loop_v28(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.9)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        lean_end = min(x0 + DX, x0 + antic + 3.0)

        def sidep(f, x0=x0):
            return _vpw(f, (x0, 0.0), (x0 + antic, -0.1 * x, io_sine), (x0 + DX, 4.0, in_cubic))

        def upp(f, x0=x0):
            u = seg(f, x0 + antic, x0 + DX)
            return 0.9 * x * math.sin(2.0 * math.pi * 1.25 * u) * u

        def ex(f, x0=x0, sidep=sidep, upp=upp, lean_end=lean_end):
            head = math.degrees(math.atan2(_x_ddf(upp, f), _x_ddf(sidep, f) + 1e-6))
            lean = _xclamp(-0.45 * head, -28.0, 28.0) * smooth(seg(f, x0 + antic, lean_end))
            rot = ROT(roll=lean)
            sc = SCL(_vvanish(f, x0 + 0.6 * DX, x0 + DX))
            return vadd(LOC(side=sidep(f), up=upp(f)), pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V29 - HELLO WAVE
# ============================================================

@_x_guarded
def v29_hello_wave(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5)
    D = _x_entry_dur(17, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        s_wv = min(s0 + 1.0, s0 + 0.25 * D)

        def entry(f, s0=s0, s_wv=s_wv, li=li):
            rise = _vspring(seg(f, s0, s0 + D), 0.12 * x, 0.38)
            wv = _vsettle(seg(f, s_wv, s0 + D), 3.0, 2.6)
            rot = ROT(
                roll=38.0 * x * li.a * wv,
                yaw=14.0 * x * _xs(li) * _vsettle(seg(f, s_wv, s0 + D), 2.0, 3.0),
            )
            return LOC(up=-1.1 * (1.0 - rise)), rot, SCL(_vappear(f, s0, 3))

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v29 ----
    _loop_v29(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.7)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        w_end = min(x0 + DX, x0 + antic + 4.0)
        v_start = _safe_mid(x0, x0 + DX, min(x0 + 0.65 * DX, x0 + antic + 3.0))

        def ex(f, x0=x0, li=li, w_end=w_end, v_start=v_start):
            wu = seg(f, x0, w_end)
            env_w = math.sin(math.pi * wu) ** 2
            wav = math.sin(2.0 * math.pi * 1.75 * wu) * env_w
            t = seg(f, v_start, x0 + DX)
            rot = ROT(roll=30.0 * x * li.a * wav)
            return (
                LOC(depth=3.2 * in_cubic(t), up=0.08 * x * env_w),
                rot,
                SCL(_vvanish(f, v_start, x0 + DX)),
            )

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V30 - FOLDING SCREEN
# ============================================================

@_x_guarded
def v30_folding_screen(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5)
    D = _x_entry_dur(16, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0, li=li):
            fold = 1.0 - _vspring(seg(f, s0, s0 + D), 0.12 * x, 0.4)
            return (
                LOC(side=-li.rx * 0.45 * fold, depth=-0.5 * li.a * fold),
                ROT(yaw=80.0 * li.a * fold),
                SCL(_vappear(f, s0, 2.5)),
            )

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v30 ----
    _loop_v30(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.7)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0, li=li):
            yaw = _vpw(f, (x0, 0.0), (x0 + antic, -8.0 * x * li.a, io_sine), (x0 + DX, 88.0 * li.a, in_cubic))
            side = _vpw(f, (x0 + antic, 0.0), (x0 + DX, -li.rx * 0.5, in_quad))
            depth = _vpw(f, (x0 + antic, 0.0), (x0 + DX, 0.5 * li.a, in_quad))
            return LOC(side=side, depth=depth), ROT(yaw=yaw), SCL(_vvanish(f, x0 + 0.55 * DX, x0 + DX))

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V31 - FLY THROUGH
# ============================================================

@_x_guarded
def v31_fly_through(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5)
    D = _x_entry_dur(17, off)
    _x_master_push(master, 0.98)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0, li=li):
            t = _vspring(seg(f, s0, s0 + D), 0.10 * x, 0.42)
            k = 1.0 - t
            rot = ROT(roll=25.0 * x * li.a * k)
            sc = SCL(_vappear(f, s0, 2) * (0.25 + 0.75 * t))
            return vadd(LOC(depth=6.0 * k, up=0.2 * k), pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v31 ----
    _loop_v31(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.8)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        t_pre = _safe_mid(x0 + antic, x0 + DX, x0 + DX - 2.0)

        def ex(f, x0=x0, t_pre=t_pre):
            depth = _vpw(f, (x0, 0.0), (x0 + antic, -0.45 * x, io_sine), (x0 + DX, 7.0, in_quad))
            up = _vpw(f, (x0 + antic, 0.0), (x0 + DX, 0.3, in_quad))
            s = _vpw(f, (x0, 1.0), (x0 + antic, 1.1, io_sine), (t_pre, 0.2, in_quad), (x0 + DX, HIDDEN))
            return LOC(depth=depth, up=up), None, SCL(s)

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V32 - CANNON FIRE
# ============================================================

@_x_guarded
def v32_cannon_fire(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, "center", gap=1.4, cap=11.0)
    D = _x_entry_dur(15, off)
    fires = []
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        fires.append(s0 + 0.3 * D)

        def entry(f, s0=s0, li=li):
            k = 1.0 - _vspring(seg(f, s0, s0 + D), 0.08 * x, 0.45)
            rot = ROT(roll=22.0 * x * li.a * k)
            sc = SCL(_vappear(f, s0, 2) * (1.0 + 1.2 * k))
            loc = LOC(
                side=-li.rx * 0.9 * k,
                up=-li.rz * 0.9 * k - 0.3 * k,
                depth=-2.0 * k,
            )
            return vadd(loc, pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    _x_bake(
        master, F_START, F_ENTRY_END,
        lambda f: (
            LOC(
                depth=0.12 * x * sum(
                    _vkick(seg(f, t, min(_ENTRY_SETTLE_FRAME, t + 6.0)), 1.0, 4.0)
                    for t in fires
                )
            ),
            None,
            None,
        ),
    )

    # ---- LOOP (31-85): one pass, see _loop_v32 ----
    _loop_v32(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, "edges", gap=0.6)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        pull_rel = min(x0 + DX, x0 + antic + 2.0)

        def ex(f, x0=x0, li=li, pull_rel=pull_rel):
            t = in_cubic(seg(f, x0 + antic, x0 + DX))
            pull = smooth(seg(f, x0, x0 + antic)) * (1.0 - smooth(seg(f, x0 + antic, pull_rel)))
            rot = ROT(roll=-60.0 * li.a * t)
            sc = SCL(_vpw(f, (x0, 1.0), (x0 + antic, 1.1, io_sine), (x0 + DX, HIDDEN, in_cubic)))
            loc = LOC(side=-li.rx * 0.9 * t, up=-li.rz * 0.9 * t, depth=4.0 * t - 0.25 * x * pull)
            return vadd(loc, pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V33 - DOLLY RUSH
# ============================================================

@_x_guarded
def v33_dolly_rush(master, letters):
    x, L = X(), letter_infos(letters)
    lags = _capped_lags({li.name: 1.0 + 0.7 * abs(li.rx) for li in L}, min_m_dur=10.0)
    max_lag = max(lags.values(), default=0.0)
    m_end = _ENTRY_SETTLE_FRAME - max_lag

    def md(f):
        return 9.0 * (1.0 - _vspring(seg(f, F_START, m_end), 0.06 * x, 0.45))

    def m_entry(f):
        t = _vspring(seg(f, F_START, m_end), 0.06 * x, 0.45)
        return LOC(depth=md(f)), None, SCL((0.12 + 0.88 * t) * _vappear(f, F_START, 2))

    _x_bake(master, F_START, F_ENTRY_END, m_entry)
    off = _x_entry_cascade(L, gap=1.2, beat=2.0, cap=10.0)
    for li in L:
        lag = lags[li.name]
        s0 = F_START + off[li.name]

        def entry(f, lag=lag, s0=s0):
            trail = 0.3 * (md(f - lag) - md(f))
            sc = SCL(_vappear(f, s0, 3))
            return LOC(depth=trail), ROT(pitch=-16.0 * x * _xclamp(trail / 2.5, -1.0, 1.0)), sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v33 ----
    _loop_v33(master, L, x * CTX.get("loop_energy", 1.0))

    antic = _exit_antic(F_END - F_EXIT_START)

    def mx(f):
        return _vpw(f, (F_EXIT_START, 0.0), (F_EXIT_START + antic, -0.5 * x, io_sine), (F_END, 9.0, in_expo))

    _x_bake(
        master, F_EXIT_START, F_END,
        lambda f: (
            LOC(depth=mx(f)),
            None,
            SCL(_vpw(f, (F_EXIT_START, 1.0), (F_EXIT_START + antic, 1.05, io_sine), (F_END, 0.12, in_quad))),
        ),
    )
    off = _x_exit_cascade(L, "edges", cap=4.0)
    for li in L:
        lag = 1.0 + 0.5 * abs(li.rx)
        t0 = F_END - 7.0 + off[li.name]

        def ex(f, lag=lag, t0=t0):
            return LOC(depth=0.3 * (mx(f - lag) - mx(f))), None, SCL(_vvanish(f, t0, F_END))

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V34 - TUNNEL RUSH
# ============================================================

@_x_guarded
def v34_tunnel_rush(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, "center", gap=1.4)
    D = _x_entry_dur(17, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0, li=li):
            t = _vspring(seg(f, s0, s0 + D), 0.10 * x, 0.42)
            k = 1.0 - t
            rot = ROT(roll=140.0 * li.a * k)
            sc = SCL(_vappear(f, s0, 2) * (0.2 + 0.8 * t))
            return vadd(LOC(side=-li.rx * 0.9 * k, up=-li.rz * 0.9 * k, depth=5.0 * k), pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v34 ----
    _loop_v34(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, "edges", gap=0.7)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        dx = li.rx if abs(li.rx) > 0.05 else 0.6 * li.a
        dz = li.rz
        t_peak = _safe_mid(x0 + antic, x0 + DX, x0 + DX - 3.0)
        pull_rel = min(x0 + DX, x0 + antic + 2.0)

        def ex(f, x0=x0, dx=dx, dz=dz, li=li, t_peak=t_peak, pull_rel=pull_rel):
            t = in_cubic(seg(f, x0 + antic, x0 + DX))
            pull = smooth(seg(f, x0, x0 + antic)) * (1.0 - smooth(seg(f, x0 + antic, pull_rel)))
            rot = ROT(roll=-80.0 * li.a * t)
            sc = SCL(_vpw(f, (x0 + antic, 1.0), (t_peak, 3.0, in_cubic), (x0 + DX, HIDDEN, in_quad)))
            loc = LOC(side=dx * 2.0 * t, up=dz * 2.0 * t + 0.2 * t, depth=0.3 * x * pull - 4.8 * t)
            return vadd(loc, pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V35 - DEPTH SWAP
# ============================================================

@_x_guarded
def v35_depth_swap(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.4)
    D = _x_entry_dur(16, off)
    for li in L:
        near = li.i % 2 == 1
        d0, s_start = (-3.0, 2.0) if near else (3.2, 0.45)
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0, d0=d0, s_start=s_start, near=near):
            k = 1.0 - _vspring(seg(f, s0, s0 + D), 0.08 * x, 0.45)
            rot = ROT(roll=12.0 * x * (1.0 if near else -1.0) * k)
            sc = SCL(_vappear(f, s0, 2) * (1.0 + (s_start - 1.0) * k))
            return vadd(LOC(depth=d0 * k), pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v35 ----
    _loop_v35(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.7)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        near = li.i % 2 == 1
        dirn = -1.0 if near else 1.0
        x0 = F_EXIT_START + off[li.name]
        t_peak = _safe_mid(x0 + antic, x0 + DX, x0 + DX - 2.0)

        def ex(f, x0=x0, dirn=dirn, near=near, t_peak=t_peak):
            depth = _vpw(f, (x0, 0.0), (x0 + antic, -0.3 * dirn * x, io_sine), (x0 + DX, 4.0 * dirn, in_cubic))
            s = _vpw(f, (x0 + antic, 1.0), (t_peak, 2.2 if near else 0.3, in_cubic), (x0 + DX, HIDDEN, in_quad))
            return vadd(LOC(depth=depth), pivot(None, SCL(s))), None, SCL(s)

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V36 - CAROUSEL ORBIT
# ============================================================

@_x_guarded
def v36_carousel_orbit(master, letters):
    x, L = X(), letter_infos(letters)
    lags = _capped_lags({li.name: 1.0 + 0.3 * abs(li.dx) for li in L}, min_m_dur=10.0)
    max_lag = max(lags.values(), default=0.0)
    m_end = _ENTRY_SETTLE_FRAME - max_lag

    def my(f):
        return 540.0 * (1.0 - _vspring(seg(f, F_START, m_end), 0.08 * x, 0.45))

    def m_entry(f):
        t = _vspring(seg(f, F_START, m_end), 0.08 * x, 0.45)
        return None, ROT(yaw=my(f)), SCL(0.55 + 0.45 * t)

    _x_bake(master, F_START, F_ENTRY_END, m_entry)
    off = _x_entry_cascade(L, gap=1.2, beat=2.0, cap=10.0)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        lag = lags[li.name]

        def entry(f, s0=s0, lag=lag):
            drag = _xclamp(0.22 * (my(f - lag) - my(f)), -60.0, 60.0)
            return None, ROT(yaw=drag), SCL(_vappear(f, s0, 3))

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v36 ----
    _loop_v36(master, L, x * CTX.get("loop_energy", 1.0))

    antic = _exit_antic(F_END - F_EXIT_START)

    def mx(f):
        return _vpw(f, (F_EXIT_START, 0.0), (F_EXIT_START + antic, -22.0 * x, io_sine), (F_END, 540.0, in_cubic))

    _x_bake(
        master, F_EXIT_START, F_END,
        lambda f: (None, ROT(yaw=mx(f)), SCL(_vpw(f, (F_EXIT_START, 1.0), (F_END, 0.45, in_quad)))),
    )
    off = _x_exit_cascade(L, "edges", cap=4.0)
    for li in L:
        lag = 1.0 + 0.3 * abs(li.dx)
        t0 = F_END - 7.0 + off[li.name]

        def ex(f, lag=lag, t0=t0):
            drag = _xclamp(0.2 * (mx(f - lag) - mx(f)), -60.0, 60.0)
            return None, ROT(yaw=drag), SCL(_vvanish(f, t0, F_END))

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V37 - CURVED SCREEN
# ============================================================

@_x_guarded
def v37_curved_screen(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, "center", gap=1.2)
    D = _x_entry_dur(16, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0, li=li):
            t = _vspring(seg(f, s0, s0 + D), 0.08 * x, 0.45)
            k = 1.0 - t
            rot = ROT(yaw=-70.0 * li.s * k)
            sc = SCL(_vappear(f, s0, 2.5) * (0.35 + 0.65 * t))
            loc = LOC(depth=(3.6 + 0.6 * abs(li.s)) * k, side=li.s * 0.6 * k)
            return vadd(loc, pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v37 ----
    _loop_v37(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, "edges", gap=0.8)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0, li=li):
            t = in_cubic(seg(f, x0 + antic, x0 + DX))
            rot = ROT(yaw=-80.0 * li.s * t)
            depth = _vpw(f, (x0, 0.0), (x0 + antic, -0.2 * x, io_sine), (x0 + DX, 4.2, in_cubic))
            s = _vpw(f, (x0 + antic, 1.0), (x0 + DX, 0.3, in_quad)) * _vvanish(f, x0 + 0.6 * DX, x0 + DX)
            sc = SCL(s)
            return vadd(LOC(depth=depth), pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V38 - TRUCK PAN
# ============================================================

@_x_guarded
def v38_truck_pan(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.2, beat=2.0, cap=10.0)
    D = _x_entry_dur(19, off)
    for li in L:
        near = li.i % 2 == 1
        sd0, dp0, sc0 = (6.5, -1.6, 1.35) if near else (3.2, 1.6, 0.72)
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def sidef(f, s0=s0, sd0=sd0):
            return sd0 * (1.0 - _vspring(seg(f, s0, s0 + D), 0.05 * x, 0.45))

        def entry(f, s0=s0, sidef=sidef, dp0=dp0, sc0=sc0):
            k = 1.0 - _vspring(seg(f, s0, s0 + D), 0.05 * x, 0.45)
            st = stretch_of(_x_ddf(sidef, f), 0.30 * x, hi=1.5)
            return (
                LOC(side=sidef(f), depth=dp0 * k),
                None,
                SQX(_vappear(f, s0, 2) * (1.0 + (sc0 - 1.0) * k), st),
            )

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v38 ----
    _loop_v38(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.6)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        near = li.i % 2 == 1
        x0 = F_EXIT_START + off[li.name]

        def sidef(f, x0=x0, near=near):
            return _vpw(f, (x0, 0.0), (x0 + antic, 0.15 * x, smoother), (x0 + DX, -(9.0 if near else 4.5), in_cubic))

        def ex(f, x0=x0, sidef=sidef, near=near):
            st = stretch_of(_x_ddf(sidef, f), 0.30 * x, hi=1.6)
            k = in_quad(seg(f, x0 + antic, x0 + DX))
            s = (1.0 + (0.35 if near else -0.28) * k) * _vvanish(f, x0 + 0.7 * DX, x0 + DX)
            return LOC(side=sidef(f), depth=(-1.6 if near else 1.6) * k), None, SQX(s, st)

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V39 - UNFOLD SCALE
# ============================================================

@_x_guarded
def v39_unfold_scale(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5)
    D = _x_entry_dur(17, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0):
            if f < s0:
                return LOC(depth=-0.5), None, SCL(HIDDEN)
            sx = 0.03 + 0.97 * out_cubic(seg(f, s0, s0 + 0.4 * D))
            sy = 0.03 + 0.97 * _vspring(seg(f, s0 + 0.3 * D, s0 + D), 0.22 * x, 0.32)
            return LOC(depth=-0.5 * (1.0 - out_cubic(seg(f, s0, s0 + D)))), None, SCL(1.0, up=sy, side=sx, depth=sx)

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v39 ----
    _loop_v39(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.7)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        t_sy_end = _safe_mid(x0 + antic, x0 + DX, x0 + 0.6 * DX)

        def ex(f, x0=x0, t_sy_end=t_sy_end):
            sy = _vpw(f, (x0, 1.0), (x0 + antic, 1.12, io_sine), (t_sy_end, 0.04, in_cubic))
            sx = _vpw(f, (x0, 1.0), (x0 + 0.55 * DX, 1.0), (x0 + DX, HIDDEN, in_quad))
            return None, None, SCL(1.0, up=max(HIDDEN, sy) if f < x0 + DX else HIDDEN, side=sx, depth=sx)

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V40 - ZOOM STEPS
# ============================================================

@_x_guarded
def v40_zoom_steps(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.4)
    D = _x_entry_dur(18, off)
    # all knots stay strictly ordered and the last click is finished by s0 + 0.90 * D
    step_w = min(3.0, 0.28 * D)
    step1_w = min(2.0, 0.24 * D)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def zs(f, s0=s0):
            return _vpw(
                f,
                (s0, HIDDEN),
                (s0 + step1_w, 0.35, out_cubic),
                (s0 + 0.30 * D, 0.35),
                (s0 + 0.30 * D + step_w, 0.7, out_cubic),
                (s0 + 0.62 * D, 0.7),
                (s0 + 0.62 * D + step_w, 1.0, back_out(2.2)),
            )

        def entry(f, zs=zs):
            s = zs(f)
            depth = 2.4 * (1.0 - _xclamp((s - 0.35) / 0.65, -0.3, 1.2))
            return LOC(depth=depth), None, SCL(s)

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v40 ----
    _loop_v40(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.7)
    DX = _x_exit_dur(off)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0):
            s = _vpw(
                f,
                (x0, 1.0),
                (x0 + 0.2 * DX, 1.1, io_sine),
                (x0 + 0.4 * DX, 0.72, io_sine),
                (x0 + 0.55 * DX, 0.72),
                (x0 + 0.75 * DX, 0.42, io_sine),
                (x0 + DX, HIDDEN, in_quad),
            )
            return LOC(depth=2.6 * (1.0 - s)), None, SCL(s)

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V41 - LENS SWEEP
# ============================================================

@_x_guarded
def v41_lens_sweep(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5, beat=2.0)
    D = _x_entry_dur(16, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        s_bulge = min(s0 + 2.0, s0 + 0.35 * D)

        def entry(f, s0=s0, s_bulge=s_bulge):
            bulge = 1.0 - smoother(seg(f, s_bulge, s0 + D))
            sc = SCL(_vappear(f, s0, 3) * (1.0 + 0.45 * x * bulge))
            return vadd(LOC(depth=-0.8 * x * bulge), pivot(None, sc)), None, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v41 ----
    _loop_v41(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.8)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0):
            s = _vpw(f, (x0, 1.0), (x0 + antic, 1.5, io_sine), (x0 + DX, HIDDEN, in_quad))
            depth = _vpw(f, (x0, 0.0), (x0 + antic, -0.9, io_sine), (x0 + DX, -2.0, in_quad))
            sc = SCL(s)
            return vadd(LOC(depth=depth), pivot(None, sc)), None, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V42 - TSUNAMI
# ============================================================

@_x_guarded
def v42_tsunami(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, gap=1.5)
    D = _x_entry_dur(17, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0, li=li):
            u = seg(f, s0, s0 + D)
            k = _vkick(u, 1.0, 3.0)
            rot = ROT(roll=10.0 * x * li.a * k)
            sc = SCL(_vappear(f, s0, 3) * (1.0 + 0.9 * x * k))
            loc = LOC(up=-0.8 * (1.0 - out_cubic(u)) + 1.3 * x * k, depth=-1.6 * x * k)
            return vadd(loc, pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v42 ----
    _loop_v42(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, gap=0.8)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0, li=li):
            t = in_cubic(seg(f, x0 + antic, x0 + DX))
            sw = math.sin(math.pi * seg(f, x0, x0 + DX)) ** 2
            rot = ROT(roll=12.0 * x * li.a * t)
            s = _vpw(f, (x0, 1.0), (x0 + 0.5 * DX, 1.8, io_sine), (x0 + DX, HIDDEN, in_quad))
            sc = SCL(s)
            return vadd(LOC(up=0.9 * x * sw, depth=-2.4 * t), pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V43 - CRANE DOWN
# ============================================================

@_x_guarded
def v43_crane_down(master, letters):
    x, L = X(), letter_infos(letters)
    lags = _capped_lags({li.name: 1.0 + 0.25 * li.i for li in L}, min_m_dur=10.0)
    max_lag = max(lags.values(), default=0.0)
    m_end = _ENTRY_SETTLE_FRAME - max_lag

    def mu(f):
        return 3.6 * (1.0 - _vspring(seg(f, F_START, m_end), 0.07 * x, 0.45))

    def m_entry(f):
        t = _vspring(seg(f, F_START, m_end), 0.07 * x, 0.45)
        return (
            LOC(up=mu(f), depth=2.0 * (1.0 - t)),
            ROT(pitch=-24.0 * x * (1.0 - t)),
            SCL(1.0 + 0.3 * (1.0 - t)),
        )

    _x_bake(master, F_START, F_ENTRY_END, m_entry)
    off = _x_entry_cascade(L, gap=1.0, beat=1.5, cap=8.0)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        lag = lags[li.name]

        def entry(f, s0=s0, lag=lag):
            trail = 0.4 * (mu(f - lag) - mu(f))
            return LOC(up=trail), ROT(pitch=_xclamp(10.0 * x * trail / 1.4, -18.0, 18.0)), SCL(_vappear(f, s0, 3))

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v43 ----
    _loop_v43(master, L, x * CTX.get("loop_energy", 1.0))

    antic = _exit_antic(F_END - F_EXIT_START)

    def mux(f):
        return _vpw(f, (F_EXIT_START, 0.0), (F_EXIT_START + antic, -0.15 * x, io_sine), (F_END, 4.5, in_cubic))

    def m_exit(f):
        t = in_cubic(seg(f, F_EXIT_START + antic, F_END))
        return LOC(up=mux(f), depth=3.0 * t), ROT(pitch=26.0 * x * t), SCL(1.0 - 0.4 * t)

    _x_bake(master, F_EXIT_START, F_END, m_exit)
    off = _x_exit_cascade(L, cap=4.0)
    for li in L:
        lag = 1.0 + 0.25 * li.i
        t0 = F_END - 7.0 + off[li.name]

        def ex(f, lag=lag, t0=t0):
            return LOC(up=0.4 * (mux(f - lag) - mux(f))), None, SCL(_vvanish(f, t0, F_END))

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V44 - VERTIGO ZOOM
# ============================================================

@_x_guarded
def v44_vertigo_zoom(master, letters):
    x, L = X(), letter_infos(letters)
    off = _x_entry_cascade(L, "center", gap=1.2, beat=1.5, cap=9.0)
    D = _x_entry_dur(18, off)
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]

        def entry(f, s0=s0, li=li):
            k = 1.0 - _vspring(seg(f, s0, s0 + D), 0.06 * x, 0.5)
            depth = 4.5 * k
            sc = SCL(_vappear(f, s0, 2) * (1.0 + VERTIGO_K * depth))
            loc = LOC(side=-li.rx * 0.7 * k, up=-li.rz * 0.7 * k, depth=depth)
            return vadd(loc, pivot(None, sc)), None, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    # ---- LOOP (31-85): one pass, see _loop_v44 ----
    _loop_v44(master, L, x * CTX.get("loop_energy", 1.0))

    off = _x_exit_cascade(L, "center", gap=0.5)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        pull_rel = min(x0 + DX, x0 + antic + 2.0)

        def ex(f, x0=x0, li=li, pull_rel=pull_rel):
            k = in_cubic(seg(f, x0 + antic, x0 + DX))
            pull = smooth(seg(f, x0, x0 + antic)) * (1.0 - smooth(seg(f, x0 + antic, pull_rel)))
            depth = 5.0 * k - 0.3 * x * pull
            sc = SCL((1.0 + VERTIGO_K * depth) * _vvanish(f, x0 + 0.6 * DX, x0 + DX))
            loc = LOC(side=-li.rx * 0.8 * k, up=-li.rz * 0.8 * k, depth=depth)
            return vadd(loc, pivot(None, sc)), None, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# REGISTER (appended after V1 - V24)
# ============================================================

VARIATIONS.extend([
    ("V25_Flag_Wave", v25_flag_wave),
    ("V26_Ocean_Swell", v26_ocean_swell),
    ("V27_Tidal_Nod", v27_tidal_nod),
    ("V28_Snake_Trail", v28_snake_trail),
    ("V29_Hello_Wave", v29_hello_wave),
    ("V30_Folding_Screen", v30_folding_screen),
    ("V31_Fly_Through", v31_fly_through),
    ("V32_Cannon_Fire", v32_cannon_fire),
    ("V33_Dolly_Rush", v33_dolly_rush),
    ("V34_Tunnel_Rush", v34_tunnel_rush),
    ("V35_Depth_Swap", v35_depth_swap),
    ("V36_Carousel_Orbit", v36_carousel_orbit),
    ("V37_Curved_Screen", v37_curved_screen),
    ("V38_Truck_Pan", v38_truck_pan),
    ("V39_Unfold_Scale", v39_unfold_scale),
    ("V40_Zoom_Steps", v40_zoom_steps),
    ("V41_Lens_Sweep", v41_lens_sweep),
    ("V42_Tsunami", v42_tsunami),
    ("V43_Crane_Down", v43_crane_down),
    ("V44_Vertigo_Zoom", v44_vertigo_zoom),
])

VARIATION_DESCRIPTIONS.update({
    25: "Flag unfurls with a travelling sine wave, flag-in-wind idle, blown away",
    26: "Drift in like buoys on the swell, slow ocean roll, surf off to the right",
    27: "Swing back upright from a bow, nodding wave, bow into the camera",
    28: "Follow-the-leader snake path in, depth slither, snake away",
    29: "Hands pop up and wave, hello wave runs through, goodbye wave + away",
    30: "Folding screen opens, panels sway in zig-zag depth, folds up",
    31: "Fly out of the distance toward the camera, depth float, race away",
    32: "Fired from the camera in the middle, cannon recoil, sucked back",
    33: "Dolly rush: block rushes in, letters trail, slow dolly, dive away",
    34: "Stream out of the vanishing point, tunnel breathing, rush past camera",
    35: "Near / far letters meet in depth, swap places, shoot apart in depth",
    36: "Turntable: whole text spins 540 deg around the vertical axis, sways, spins out",
    37: "Curved cinema screen: middle first, bends toward you, edges fold away",
    38: "Camera truck pan: parallax slide-in, camera sway, whip-pan away",
    39: "Line widens then grows from the baseline, equalizer idle, collapses",
    40: "Lens zooms in 3 clicks, zoom-click ripple, zooms out in clicks",
    41: "Magnifier reveal, lens sweeps over the text, zoom-in vanish",
    42: "Giant crest runs through the text, one big swell, crest swallows letters",
    43: "Crane down from above with tilt, crane drift, crane up and away",
    44: "Dolly-zoom vertigo: spacing stretches at constant size, pump, squeeze away",
})
# ============================================================
# TUNABLE VARIATIONS  V45 - V50
#
# Every number of these six variations is a panel property (Tune panel), with a sane range,
# a tooltip and a Reset. The builders never read Blender data: they call tune(vi), which
# returns the panel values (snapshotted into CTX["tune"] by _build_one), clamped to their
# ranges - so a value typed in from Python can not break a build either.
#
#   V45 Coin Toss       tossed + flipped, lands and spins down like a coin on a table
#   V46 Magnet Snap     pulled together, accelerating, click-chain on impact / repel apart
#   V47 Origami Fold    unfolds sideways, flap snaps down from the top crease / paper plane out
#   V48 Ricochet        zig-zags in between two walls, squash on every wall / plunger shot out
#   V49 Jack In The Box rattling lid, POP on a coil spring, sway / pushed back in
#   V50 March In        marches in step by step with a waddle and a stomp / about-face, march off
#
# Same clip rules as V25 - V44 (_x_guarded audit): entry is at rest on 29 / 30, every loop
# gesture starts and ends on rest inside 33 - 83, exit starts on rest on 86 and is gone on 100.
# ============================================================

ORDER_ITEMS = [
    ("reading", "Reading", "Left to right, top row first"),
    ("reverse", "Reverse", "Last letter first"),
    ("rtl", "Right to Left", "Rows in order, each row right to left"),
    ("center", "Centre Out", "Middle of each row first"),
    ("edges", "Edges In", "Outer letters first"),
    ("random", "Random", "Random order (see Seed)"),
    ("radial", "Radial", "By distance from the text centre"),
]
ORDER_ITEMS_AUTO = [("auto", "Auto", "The letter at the front of the travel direction goes first")] + ORDER_ITEMS
SIDE_ITEMS = [("left", "Left", "From / to the left"), ("right", "Right", "From / to the right")]
SIDE_ITEMS_ALT = SIDE_ITEMS + [("alternate", "Alternate", "Every second letter from the other side")]

TUNE_GROUPS = (("ENTRY", "Entry  1-30"), ("LOOP", "Loop  31-85"), ("EXIT", "Exit  86-100"), ("MISC", "Random"))


def _tf(key, label, default, lo, hi, desc, group, step=10, precision=2):
    return dict(key=key, label=label, kind="float", default=float(default), min=float(lo), max=float(hi),
                desc=desc, group=group, step=step, precision=precision)


def _ti(key, label, default, lo, hi, desc, group):
    return dict(key=key, label=label, kind="int", default=int(default), min=int(lo), max=int(hi),
                desc=desc, group=group)


def _te(key, label, default, items, desc, group):
    return dict(key=key, label=label, kind="enum", default=default, items=items, desc=desc, group=group)


def _timing(entry_dur, entry_gap, entry_order, loop_dur, loop_gap, loop_order, exit_gap, exit_order, auto=False):
    """The timing values every tunable variation shares (delays are frames between two letters)."""
    oi = ORDER_ITEMS_AUTO if auto else ORDER_ITEMS
    return {
        "ENTRY": [_tf("entry_dur", "Duration", entry_dur, 8, 28, "Frames one letter needs for its entry "
                      "(shortened automatically when the cascade would not land by frame 29)", "ENTRY", 50, 1),
                  _tf("entry_gap", "Letter Delay", entry_gap, 0, 4, "Frames between two letters", "ENTRY"),
                  _te("entry_order", "Order", entry_order, oi, "Which letter starts first", "ENTRY")],
        "LOOP": [_tf("loop_dur", "Duration", loop_dur, 6, 50, "Frames of one letter's idle gesture", "LOOP", 50, 1),
                 _tf("loop_gap", "Letter Delay", loop_gap, 0, 6, "Frames between two letters "
                     "(squeezed only when the pass would not fit into 33-83)", "LOOP"),
                 _te("loop_order", "Order", loop_order, ORDER_ITEMS, "How the gesture travels through the text",
                     "LOOP")],
        "EXIT": [_tf("exit_gap", "Letter Delay", exit_gap, 0, 3, "Frames between two letters", "EXIT"),
                 _te("exit_order", "Order", exit_order, oi, "Which letter leaves first", "EXIT")],
        "MISC": [_ti("seed", "Seed", 7, 0, 9999, "Seed of the Random orders (same seed = same animation)", "MISC")],
    }


def _spec(timing, entry, loop, exit_):
    """Timing values first in every section, then the motion values."""
    return timing["ENTRY"] + entry + timing["LOOP"] + loop + timing["EXIT"] + exit_ + timing["MISC"]


TUNE_SPECS = {
    45: _spec(
        _timing(18, 1.6, "reading", 24, 2.2, "reading", 0.8, "random"),
        [_tf("launch_depth", "Launch Depth", 1.4, 0, 4, "How far below its spot a coin is tossed from", "ENTRY"),
         _tf("toss_height", "Toss Height", 0.9, 0, 3, "Height of the arc above the letter's spot", "ENTRY"),
         _tf("flips", "Flips", 2.0, 0, 6, "Full flips in the air (any value lands upright)", "ENTRY", 25),
         _tf("air_time", "Air Time", 0.5, 0.2, 0.8, "Part of the entry spent in the air", "ENTRY", 5),
         _tf("wobble", "Wobble", 14.0, 0, 40, "Tilt (deg) of the rim wobble after landing", "ENTRY", 100, 1),
         _tf("wobble_turns", "Wobble Turns", 2.5, 0, 6, "Turns of the wobble - it speeds up as it settles",
             "ENTRY", 25),
         _tf("impact_squash", "Impact Squash", 0.22, 0, 0.6, "Squash on landing", "ENTRY", 5)],
        [_tf("loop_hop", "Hop", 0.10, 0, 0.5, "Little hop before the wobble", "LOOP", 2, 3),
         _tf("loop_tilt", "Tilt", 10.0, 0, 30, "Tilt (deg) of the rim wobble", "LOOP", 100, 1),
         _tf("loop_turns", "Turns", 2.0, 0.5, 5, "Turns of the wobble", "LOOP", 25)],
        [_tf("exit_height", "Flick Height", 1.0, 0, 3, "Peak of the flick before the coin drops away", "EXIT"),
         _tf("exit_flips", "Flips", 1.5, 0, 5, "Flips while flying off", "EXIT", 25),
         _tf("exit_drift", "Drift", 0.4, 0, 2, "Sideways spread of the flying coins", "EXIT")]),
    46: _spec(
        _timing(16, 1.6, "center", 18, 2.4, "center", 0.5, "center"),
        [_tf("spread", "Spread", 2.6, 1, 6, "Start distance, times the letter's distance from its row centre",
             "ENTRY"),
         _tf("pull_time", "Pull Time", 0.6, 0.3, 0.85, "Part of the entry spent being pulled in", "ENTRY", 5),
         _tf("lean", "Lean", 12.0, 0, 40, "Tilt (deg) while pulled - swings through on impact", "ENTRY", 100, 1),
         _tf("recoil", "Recoil", 0.08, 0, 0.4, "Bounce back after the click", "ENTRY", 1, 3),
         _tf("impact_squash", "Impact Squash", 0.25, 0, 0.6, "Sideways squash on impact", "ENTRY", 5),
         _tf("buzz", "Field Buzz", 0.03, 0, 0.15, "Magnetic hum while flying in", "ENTRY", 1, 3),
         _tf("master_kick", "Block Kick", 0.03, 0, 0.12, "The whole text kicks on every click", "ENTRY", 1, 3)],
        [_tf("loop_pull", "Pull", 0.12, 0, 0.5, "How far the letters are pulled to the row centre", "LOOP", 1, 3),
         _tf("loop_buzz", "Buzz", 0.02, 0, 0.1, "Magnetic hum during the pulse", "LOOP", 1, 3)],
        [_tf("repel_dist", "Repel Distance", 3.0, 0.5, 8, "How far the letters fly apart", "EXIT"),
         _tf("repel_spin", "Spin", 30.0, 0, 180, "Spin (deg) while flying apart", "EXIT", 100, 1)]),
    47: _spec(
        _timing(18, 1.6, "reading", 20, 2.2, "reading", 0.9, "reading"),
        [_tf("fold_deg", "Fold Angle", 150.0, 0, 180, "How far the flap is folded back over the top crease",
             "ENTRY", 100, 1),
         _tf("side_fold", "Folded Width", 0.25, 0.05, 1, "Width of the folded strip at the start", "ENTRY", 5),
         _tf("open_split", "Open Split", 0.45, 0.15, 0.8, "Part of the entry used to open sideways", "ENTRY", 5),
         _tf("snap", "Paper Snap", 0.12, 0.0, 0.5, "Overshoot when the flap snaps down", "ENTRY", 5),
         _tf("flutter", "Flutter", 6.0, 0, 20, "Paper flutter (deg) while opening", "ENTRY", 100, 1),
         _tf("lift", "Lift", 0.3, 0, 1.5, "Starts this much toward the camera and lays down", "ENTRY")],
        [_tf("loop_crease", "Crease", 14.0, 0, 45, "Flex (deg) around the top crease", "LOOP", 100, 1),
         _tf("loop_twist", "Twist", 8.0, 0, 30, "Twist (deg) of the paper", "LOOP", 100, 1)],
        [_te("plane_dir", "Fly To", "right", SIDE_ITEMS, "Direction of the paper planes", "EXIT"),
         _tf("plane_dist", "Distance", 4.5, 1, 10, "How far the planes fly", "EXIT"),
         _tf("plane_lift", "Climb", 1.2, -1, 3, "Height gained while flying", "EXIT"),
         _tf("plane_bank", "Bank", 30.0, 0, 80, "Banking (deg) in the turn", "EXIT", 100, 1)]),
    48: _spec(
        _timing(18, 1.4, "auto", 16, 2.2, "reading", 0.7, "auto", auto=True),
        [_te("from_side", "From", "right", SIDE_ITEMS_ALT, "Side the letters shoot in from", "ENTRY"),
         _tf("travel", "Travel", 4.0, 1, 10, "Distance travelled", "ENTRY"),
         _tf("wall", "Wall Height", 0.6, 0, 2, "Distance of the two walls from the line (bounce size)", "ENTRY"),
         _tf("bounces", "Bounces", 3.0, 0, 8, "Wall hits on the way in", "ENTRY", 25),
         _tf("squash", "Wall Squash", 0.3, 0, 0.7, "Squash on every wall hit", "ENTRY", 5),
         _tf("tilt", "Tilt", 18.0, 0, 60, "Tilt (deg) into the zig-zag", "ENTRY", 100, 1)],
        [_tf("loop_knock", "Knock", 0.14, 0, 0.6, "How far the bumper knocks a letter", "LOOP", 1, 3),
         _tf("loop_flash", "Flash", 0.12, 0, 0.5, "Scale flash of the bumper hit", "LOOP", 1, 3)],
        [_tf("exit_travel", "Travel", 4.5, 1, 10, "Distance of the shot", "EXIT"),
         _tf("exit_wall", "Wall Height", 0.5, 0, 2, "Bounce size on the way out", "EXIT"),
         _tf("exit_bounces", "Bounces", 2.0, 0, 6, "Wall hits on the way out", "EXIT", 25),
         _tf("plunger", "Plunger", 0.25, 0, 0.6, "Squash of the plunger wind-up", "EXIT", 5)]),
    49: _spec(
        _timing(20, 1.6, "random", 22, 2.4, "random", 1.0, "reverse"),
        [_tf("rattle", "Rattle", 6.0, 0, 20, "Lid rattle (deg) while the crank turns", "ENTRY", 100, 1),
         _tf("rattle_time", "Rattle Time", 0.35, 0.1, 0.6, "Part of the entry spent rattling", "ENTRY", 5),
         _tf("lid", "Lid Height", 0.08, 0.02, 0.5, "Squashed height inside the box", "ENTRY", 1, 3),
         _tf("pop_over", "Pop Overshoot", 0.35, 0.0, 0.9, "Spring overshoot of the pop", "ENTRY", 5),
         _tf("pop_jump", "Pop Jump", 0.25, 0, 1, "Jump of the pop", "ENTRY", 2, 3),
         _tf("sway", "Sway", 16.0, 0, 45, "Sway (deg) on the spring", "ENTRY", 100, 1),
         _tf("sway_cycles", "Sway Cycles", 2.5, 0.5, 5, "Swings before it calms down", "ENTRY", 25)],
        [_tf("loop_comp", "Compress", 0.18, 0, 0.5, "Squash before the boing", "LOOP", 1, 3),
         _tf("loop_ext", "Extend", 0.16, 0, 0.5, "Stretch of the boing", "LOOP", 1, 3),
         _tf("loop_sway", "Sway", 8.0, 0, 30, "Sway (deg) after the boing", "LOOP", 100, 1)],
        [_tf("exit_stretch", "Wind-up Stretch", 0.18, 0, 0.6, "Stretch before it is pushed back in", "EXIT", 5),
         _tf("exit_rattle", "Lid Rattle", 4.0, 0, 20, "Rattle (deg) after the lid closes", "EXIT", 100, 1)]),
    50: _spec(
        _timing(20, 1.2, "auto", 20, 2.0, "reading", 0.8, "auto", auto=True),
        [_te("from_side", "From", "left", SIDE_ITEMS, "Side the letters march in from", "ENTRY"),
         _tf("march_dist", "Distance", 3.5, 0.5, 10, "Distance marched", "ENTRY"),
         _ti("steps", "Steps", 4, 1, 8, "Steps taken (fewer when the entry is short)", "ENTRY"),
         _tf("walk_time", "Walk Time", 0.75, 0.4, 0.95, "Part of the entry spent walking (rest = stomp)", "ENTRY", 5),
         _tf("step_h", "Step Height", 0.18, 0, 0.8, "Hop of every step", "ENTRY", 2, 3),
         _tf("waddle", "Waddle", 10.0, 0, 35, "Side-to-side waddle (deg)", "ENTRY", 100, 1),
         _tf("footfall", "Footfall", 0.10, 0, 0.4, "Squash of every footstep", "ENTRY", 1, 3),
         _tf("stomp", "Final Stomp", 0.25, 0, 0.6, "Squash of the last stomp", "ENTRY", 5)],
        [_tf("loop_step_h", "Step Height", 0.10, 0, 0.5, "Hop of the two steps in place", "LOOP", 1, 3),
         _tf("loop_waddle", "Waddle", 7.0, 0, 30, "Waddle (deg)", "LOOP", 100, 1),
         _tf("loop_stomp", "Footfall", 0.10, 0, 0.4, "Squash of the footsteps", "LOOP", 1, 3)],
        [_te("exit_side", "March To", "right", SIDE_ITEMS, "Side the letters march off to", "EXIT"),
         _tf("exit_dist", "Distance", 4.0, 0.5, 10, "Distance marched off", "EXIT"),
         _ti("exit_steps", "Steps", 3, 1, 6, "Steps on the way out", "EXIT"),
         _tf("exit_turn", "Turn", 20.0, 0, 60, "Turn (deg) toward the exit (about-face)", "EXIT", 100, 1)]),
}


class _TuneValues(dict):
    """dict with attribute access:  P.toss_height"""
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError:
            raise AttributeError(k)


def tune_defaults(vi):
    return {p["key"]: p["default"] for p in TUNE_SPECS.get(vi, ())}


def tune(vi):
    """Values of variation vi: panel values (CTX["tune"]) over the defaults, clamped to the ranges."""
    user = CTX.get("tune", {}).get(vi, {}) or {}
    out = _TuneValues()
    for p in TUNE_SPECS.get(vi, ()):
        v = user.get(p["key"], p["default"])
        try:
            if p["kind"] == "float":
                v = float(v)
                v = p["default"] if v != v else _xclamp(v, p["min"], p["max"])       # NaN -> default
            elif p["kind"] == "int":
                v = int(_xclamp(int(round(float(v))), p["min"], p["max"]))
            elif v not in {it[0] for it in p["items"]}:
                v = p["default"]
        except (TypeError, ValueError):
            v = p["default"]
        out[p["key"]] = v
    return out


def _tseed(P, salt=0):
    return random.Random(int(P.seed) * 7919 + salt)


def _auto_order(order, travel_dir):
    """'auto': the letter at the FRONT of the travel goes first (moving right -> rightmost first)."""
    if order != "auto":
        return order
    return "rtl" if travel_dir > 0 else "reading"


def _tentry(L, P, travel_dir=-1.0):
    order = _auto_order(P.entry_order, travel_dir)
    words = "together" if order == "radial" else "sequence"
    return _x_entry_cascade(L, order, gap=P.entry_gap, beat=ENTRY_WORD_BEAT, words=words, rng=_tseed(P, 1))


def _texit(L, P, travel_dir=1.0):
    order = _auto_order(P.exit_order, travel_dir)
    return _x_exit_cascade(L, order, gap=P.exit_gap, words="together", rng=_tseed(P, 2))


def _tloop(P):
    order = P.loop_order
    words = "together" if order in ("center", "radial", "random") else "sequence"
    return dict(order=order, words=words, gap=P.loop_gap, beat=LOOP_WORD_BEAT, dur=P.loop_dur,
                rng=int(P.seed) * 7919 + 3)


def _tri(v):
    """Triangle wave -1..1 with SHARP corners (hard reflections), 0 at v = 0, +1 at v = 0.25."""
    return (2.0 / math.pi) * math.asin(_xclamp(math.sin(2.0 * math.pi * v), -1.0, 1.0))


def _toss_k(depth, height):
    """Gravity term k of  y(t) = -depth (1 - t) + k t (1 - t)  so the arc peaks at +height."""
    s, h = max(0.0, depth), max(0.0, height)
    if s < 1e-6 and h < 1e-6:
        return 0.0
    b = 2.0 * s + 4.0 * h
    return 0.5 * (b + math.sqrt(max(0.0, b * b - 4.0 * s * s)))


def _march(t, n):
    """Stepping progress: n equal steps, each eased. -> (progress 0..1, step index, step fraction)"""
    n = max(1, int(n))
    if t >= 1.0:
        return 1.0, n - 1, 1.0
    tt = clamp01(t) * n
    k = min(int(tt), n - 1)
    fr = tt - k
    return (k + io_sine(fr)) / n, k, fr


def _coil_side(sy):
    """Width of a squashed / stretched spring letter (volume-ish, clamped so the lid is not huge)."""
    return _xclamp(1.0 / math.sqrt(max(sy, 1e-3)), 0.85, 1.12)


# ============================================================
# V45 - COIN TOSS
# ============================================================

def _loop_v45(master, L, x, P):
    """One coin spin-down: a little hop, then a rim wobble that speeds up as it settles."""
    def fn(li, u, f):
        up = P.loop_hop * x * o_bump(seg(u, 0.0, 0.4))
        wu = seg(u, 0.25, 1.0)
        a = P.loop_tilt * x * math.sin(math.pi * wu ** 0.6) ** 2 if 0.0 < wu < 1.0 else 0.0
        phi = 2.0 * math.pi * P.loop_turns * wu * wu
        return LOC(up=up), ROT(roll=a * math.cos(phi) * _side(li), pitch=0.7 * a * math.sin(phi)), None
    bake_loop(L, fn, **_tloop(P))


@_x_guarded
def v45_coin_toss(master, letters):
    P, x, L = tune(45), X(), letter_infos(letters)
    off = _tentry(L, P)
    D = _x_entry_dur(P.entry_dur, off)
    k = _toss_k(P.launch_depth, P.toss_height)
    # ---- ENTRY: tossed up from below on a gravity arc, flipping, lands, rim wobble spins down ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        land = s0 + P.air_time * D
        sgn = _xs(li)

        def entry(f, s0=s0, land=land, sgn=sgn):
            st = 1.0 - P.impact_squash * x * bump(f, land, 0.8, _xclamp(s0 + D - land, 0.3, 3.0))
            if f < land:
                t = seg(f, s0, land)
                up = -P.launch_depth * (1.0 - t) + k * t * (1.0 - t)
                rot = ROT(pitch=360.0 * P.flips * (1.0 - out_quad(t)))
                sc = SQ(_vappear(f, s0, 2), st)
                return vadd(LOC(up=up), pivot(rot, sc)), rot, sc
            u = seg(f, land, s0 + D)
            a = (P.wobble * x * smoother(clamp01(u / 0.1)) * (1.0 - u) ** 1.6
                 * (1.0 - smoother(seg(u, 0.7, 1.0))))
            phi = 2.0 * math.pi * P.wobble_turns * u * u            # precession speeds up (Euler's disk)
            return None, ROT(roll=a * math.cos(phi) * sgn, pitch=0.7 * a * math.sin(phi)), SQ(1.0, st)

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    _loop_v45(master, L, x * CTX.get("loop_energy", 1.0), P)

    # ---- EXIT: dip (anticipation), flicked up flipping, falls away below ----
    off = _texit(L, P)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0, li=li):
            wind = smooth(seg(f, x0, x0 + antic)) * (1.0 - smooth(seg(f, x0 + antic, x0 + antic + 1.5)))
            t = seg(f, x0 + antic, x0 + DX)
            apex = 0.38
            up = P.exit_height * (1.0 - ((t - apex) / apex) ** 2) if t > 0.0 else 0.0
            rot = ROT(pitch=-360.0 * P.exit_flips * t)
            sc = SQ(_vvanish(f, x0 + 0.6 * DX, x0 + DX), 1.0 - 0.18 * x * wind)
            loc = LOC(up=up - 0.06 * wind, side=P.exit_drift * (li.s or li.a * 0.5) * t)
            return vadd(loc, pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V46 - MAGNET SNAP
# ============================================================

def _loop_v46(master, L, x, P):
    """One field pulse: pulled toward the row centre, buzzing, released on a spring."""
    def fn(li, u, f):
        w = o_pop(u, 0.3, 0.15)
        up = P.loop_buzz * x * noise1(f * 3.3, li.seed * 11) * o_bump(u)
        return (LOC(side=-li.dx * P.loop_pull * x * w, up=up), None,
                SQX(1.0, 1.0 - 0.6 * P.loop_pull * x * w))
    bake_loop(L, fn, **_tloop(P))


@_x_guarded
def v46_magnet_snap(master, letters):
    P, x, L = tune(46), X(), letter_infos(letters)
    off = _tentry(L, P)
    D = _x_entry_dur(P.entry_dur, off)
    hits = []
    # ---- ENTRY: spread out, pulled in ACCELERATING (attraction), click, recoil, the tilt swings through ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        hit = s0 + P.pull_time * D
        hits.append(hit)
        side0 = li.dx * (P.spread - 1.0)
        dirn = -math.copysign(1.0, side0) if abs(side0) > 1e-4 else 0.0     # travel direction

        def sidef(f, s0=s0, hit=hit, side0=side0):
            return side0 * (1.0 - in_cubic(seg(f, s0, hit)))

        def entry(f, s0=s0, hit=hit, side0=side0, dirn=dirn, sidef=sidef, li=li):
            app = _vappear(f, s0, 2)
            click = 1.0 - P.impact_squash * x * bump(f, hit, 0.6, _xclamp(s0 + D - hit, 0.3, 3.0))
            if f < hit:
                t = seg(f, s0, hit)
                buzz = P.buzz * x * noise1(f * 3.1, li.seed * 7) * in_quad(t) * (1.0 - t)
                rot = ROT(roll=-P.lean * x * dirn * in_quad(t))
                st = stretch_of(ddf(sidef, f), 0.25 * x, hi=1.3) * click
                return vadd(LOC(side=sidef(f), up=buzz), pivot(rot, None)), rot, SQX(app, st)
            u = seg(f, hit, s0 + D)
            rot = ROT(roll=-P.lean * x * dirn * _vsettle(u, 1.5, 3.5))
            loc = LOC(side=-dirn * P.recoil * x * _vkick(u, 1.0, 4.0))
            return vadd(loc, pivot(rot, None)), rot, SQX(app, click)

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    _x_bake(master, F_START, F_ENTRY_END, lambda f: (None, None, SCL(1.0 + P.master_kick * x * min(2.0, sum(
        _vkick(seg(f, h, min(_ENTRY_SETTLE_FRAME, h + 6.0)), 1.0, 4.0) for h in hits)))))

    _loop_v46(master, L, x * CTX.get("loop_energy", 1.0), P)

    # ---- EXIT: polarity flips - squeeze in (anticipation), then repelled apart, fast first then slower ----
    off = _texit(L, P)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        d = math.hypot(li.rx, li.rz)
        ux, uz = (li.rx / d, li.rz / d) if d > 0.05 else (0.0, 1.0)

        def ex(f, x0=x0, ux=ux, uz=uz):
            pull = smooth(seg(f, x0, x0 + antic)) * (1.0 - smooth(seg(f, x0 + antic, x0 + antic + 1.5)))
            a = out_cubic(seg(f, x0 + antic, x0 + DX))
            rot = ROT(roll=-P.repel_spin * x * (math.copysign(1.0, ux) if abs(ux) > 1e-3 else 1.0) * a)
            sc = SQX(_vvanish(f, x0 + 0.45 * DX, x0 + DX), 1.0 - 0.15 * x * pull)
            loc = LOC(side=ux * (P.repel_dist * a - 0.08 * x * pull), up=uz * (P.repel_dist * a - 0.08 * x * pull))
            return vadd(loc, pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V47 - ORIGAMI FOLD
# ============================================================

def _loop_v47(master, L, x, P):
    """One paper flex around the top crease, with a little twist."""
    def fn(li, u, f):
        rot = ROT(pitch=P.loop_crease * x * o_flick(u), yaw=P.loop_twist * x * _side(li) * o_wave(u))
        return pivot(rot, None, HINGE_H), rot, None
    bake_loop(L, fn, **_tloop(P))


@_x_guarded
def v47_origami_fold(master, letters):
    P, x, L = tune(47), X(), letter_infos(letters)
    off = _tentry(L, P)
    D = _x_entry_dur(P.entry_dur, off)
    # ---- ENTRY: a folded strip opens sideways, then the flap snaps down over the top crease ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        t_open = s0 + P.open_split * D
        ydir = _xs(li)

        def entry(f, s0=s0, t_open=t_open, ydir=ydir, li=li):
            e1 = io_cubic(seg(f, s0, t_open))
            fold = 1.0 - _vspring(seg(f, t_open - 1.0, s0 + D), P.snap * x, 0.35)
            calm = 1.0 - smoother(seg(f, s0, s0 + D))
            rot = ROT(pitch=P.fold_deg * fold, yaw=90.0 * ydir * (1.0 - e1),
                      roll=P.flutter * x * noise1(f * 1.9, li.seed * 5) * calm)
            sc = SCL(_vappear(f, s0, 2), side=lerp(P.side_fold, 1.0, e1), depth=1.0)
            loc = LOC(depth=-P.lift * (1.0 - out_cubic(seg(f, s0, s0 + D))))
            return vadd(loc, pivot(rot, sc, HINGE_H)), rot, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    _loop_v47(master, L, x * CTX.get("loop_energy", 1.0), P)

    # ---- EXIT: folds into a paper plane, banks and glides away ----
    dirx = 1.0 if P.plane_dir == "right" else -1.0
    off = _texit(L, P, dirx)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        tf = _safe_mid(x0 + antic, x0 + DX, x0 + antic + 0.3 * (DX - antic))

        def ex(f, x0=x0, tf=tf):
            dip = smooth(seg(f, x0, x0 + antic)) * (1.0 - smooth(seg(f, x0 + antic, tf)))
            ef = io_cubic(seg(f, x0 + antic * 0.5, tf))
            t = seg(f, tf, x0 + DX)
            a = in_quad(t)
            rot = ROT(pitch=-25.0 * x * ef, yaw=22.0 * dirx * ef, roll=-dirx * P.plane_bank * x * math.sin(math.pi * t))
            sc = SCL(_vvanish(f, x0 + 0.65 * DX, x0 + DX), side=lerp(1.0, 0.5, ef), depth=1.0)
            loc = LOC(side=dirx * P.plane_dist * a, up=P.plane_lift * (0.4 * a + 0.6 * smooth(t)) - 0.05 * x * dip,
                      depth=1.2 * a)
            return vadd(loc, pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V48 - RICOCHET
# ============================================================

def _ricochet_side(P, li):
    if P.from_side == "alternate":
        return alt(li.i)
    return 1.0 if P.from_side == "right" else -1.0


def _loop_v48(master, L, x, P):
    """One bumper hit: knocked back toward where it came from, scale flash, springs home."""
    def fn(li, u, f):
        sx = _ricochet_side(P, li)
        fl = o_pop(seg(u, 0.0, 0.6), 0.3, 0.1)
        sc = SCL(1.0 + P.loop_flash * x * fl)
        rot = ROT(roll=-sx * 6.0 * x * o_flick(u))
        loc = LOC(side=sx * P.loop_knock * x * o_kick(u), up=0.4 * P.loop_knock * x * o_wave(u))
        return vadd(loc, pivot(rot, sc)), rot, sc
    bake_loop(L, fn, **_tloop(P))


@_x_guarded
def v48_ricochet(master, letters):
    P, x, L = tune(48), X(), letter_infos(letters)
    travel_in = -1.0 if P.from_side == "right" else 1.0     # direction of motion of the entry
    off = _tentry(L, P, travel_in)
    D = _x_entry_dur(P.entry_dur, off)
    wall = max(1e-6, P.wall)
    # ---- ENTRY: shot in between two walls - zig-zag with hard reflections, squash on every wall ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        sx = _ricochet_side(P, li)

        def entry(f, s0=s0, sx=sx):
            p = out_cubic(seg(f, s0, s0 + D))
            amp = P.wall * (1.0 - p)
            ph = P.bounces * p
            tr = _tri(ph)
            hitw = abs(tr) ** 10 * (amp / wall)
            rot = ROT(roll=-sx * P.tilt * x * _tri(ph + 0.25) * (1.0 - p))
            sc = SQ(_vappear(f, s0, 2), 1.0 - P.squash * x * hitw)
            return vadd(LOC(side=sx * P.travel * (1.0 - p), up=amp * tr), pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    _loop_v48(master, L, x * CTX.get("loop_energy", 1.0), P)

    # ---- EXIT: plunger wind-up (squash back), then shot on through with growing bounces ----
    travel_out = -1.0 if P.from_side == "right" else 1.0
    off = _texit(L, P, travel_out)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        dx = -_ricochet_side(P, li)                          # keeps travelling the way it came in

        def ex(f, x0=x0, dx=dx):
            wind = smooth(seg(f, x0, x0 + antic)) * (1.0 - smooth(seg(f, x0 + antic, x0 + antic + 1.2)))
            a = in_quad(seg(f, x0 + antic, x0 + DX))
            tr = _tri(P.exit_bounces * a)
            sc = SQX(_vvanish(f, x0 + 0.6 * DX, x0 + DX), 1.0 - P.plunger * x * wind)
            rot = ROT(roll=dx * 10.0 * x * a)
            loc = LOC(side=dx * (P.exit_travel * a - 0.12 * wind), up=P.exit_wall * a * tr)
            return vadd(loc, pivot(rot, sc)), rot, sc

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V49 - JACK IN THE BOX
# ============================================================

def _loop_v49(master, L, x, P):
    """One boing on the coil: compress, extend, sway once."""
    def fn(li, u, f):
        sy = (1.0 - P.loop_comp * x * bump(u, 0.2, 0.18, 0.12)
              + P.loop_ext * x * bump(u, 0.42, 0.12, 0.25))
        sy = max(0.05, sy)
        return (None, ROT(roll=P.loop_sway * x * _side(li) * o_flick(seg(u, 0.35, 1.0))),
                SCL(1.0, up=sy, side=_coil_side(sy)))
    bake_loop(L, fn, **_tloop(P))


@_x_guarded
def v49_jack_in_the_box(master, letters):
    P, x, L = tune(49), X(), letter_infos(letters)
    off = _tentry(L, P)
    D = _x_entry_dur(P.entry_dur, off)
    lid_w = _coil_side(P.lid)
    # ---- ENTRY: squashed in the box, the lid rattles (anticipation), POP on a spring, sway out ----
    # scales and the sway happen around the letter's FOOT (bone head) - the coil sits in the box
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        tp = s0 + P.rattle_time * D
        sgn = _side(li)

        def entry(f, s0=s0, tp=tp, sgn=sgn, li=li):
            if f < tp:
                r = seg(f, s0, tp)
                env_r = smoother(r) * (1.0 - smoother(seg(r, 0.8, 1.0)))
                roll = P.rattle * x * env_r * math.sin((f - s0) * 2.6 + li.seed * 6.0)
                return None, ROT(roll=roll), SCL(_vappear(f, s0, 2), up=P.lid, side=lid_w)
            u = seg(f, tp, s0 + D)
            sy = P.lid + (1.0 - P.lid) * _vspring(u, P.pop_over * x, 0.28)
            roll = P.sway * x * sgn * _vkick(seg(u, 0.05, 1.0), P.sway_cycles, 2.5)
            return (LOC(up=P.pop_jump * x * _vkick(seg(u, 0.0, 0.6), 1.0, 3.0)), ROT(roll=roll),
                    SCL(1.0, up=sy, side=_coil_side(sy)))

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    _loop_v49(master, L, x * CTX.get("loop_energy", 1.0), P)

    # ---- EXIT: stretch up (anticipation), pushed back into the box, the lid rattles shut ----
    off = _texit(L, P)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    for li in L:
        x0 = F_EXIT_START + off[li.name]
        t_in = _safe_mid(x0 + antic, x0 + DX, x0 + antic + 2.5)

        def ex(f, x0=x0, t_in=t_in, li=li):
            sy = _vpw(f, (x0, 1.0), (x0 + antic, 1.0 + P.exit_stretch * x, io_sine), (t_in, P.lid, in_cubic))
            shut = seg(f, t_in, x0 + DX)
            roll = P.exit_rattle * x * math.sin(shut * 9.0 + li.seed) * hop(shut) if 0.0 < shut < 1.0 else 0.0
            s = _vvanish(f, _safe_mid(t_in, x0 + DX, t_in + 0.5 * (x0 + DX - t_in)), x0 + DX)
            return None, ROT(roll=roll), SCL(s, up=sy, side=_coil_side(sy))

        _x_bake(li.b, F_EXIT_START, F_END, ex)


# ============================================================
# V50 - MARCH IN
# ============================================================

def _loop_v50(master, L, x, P):
    """Two steps on the spot - left, right - with a waddle and soft footfalls."""
    def fn(li, u, f):
        f1, f2 = seg(u, 0.0, 0.5), seg(u, 0.5, 1.0)
        up = P.loop_step_h * x * (o_bump(f1) + o_bump(f2))
        roll = P.loop_waddle * x * (o_bump(f1) - o_bump(f2))
        st = 1.0 - P.loop_stomp * x * (bump(u, 0.5, 0.06, 0.12) + bump(u, 0.9, 0.06, 0.1))
        return LOC(up=up), ROT(roll=roll), SQ(1.0, st)
    bake_loop(L, fn, **_tloop(P))


@_x_guarded
def v50_march_in(master, letters):
    P, x, L = tune(50), X(), letter_infos(letters)
    sdir = -1.0 if P.from_side == "left" else 1.0              # side they come from
    off = _tentry(L, P, -sdir)
    D = _x_entry_dur(P.entry_dur, off)
    walk = P.walk_time * D
    n = max(1, min(int(P.steps), int(walk / 2.5)))
    stomps = []
    # ---- ENTRY: march in step by step (hop, waddle, footfall squash), then one big stomp ----
    for li in L:
        s0 = F_START + ENTRY_LEAD + off[li.name]
        w_end = s0 + walk
        stomps.append(w_end)
        falls = [s0 + walk * (j + 1) / n for j in range(n)]

        def entry(f, s0=s0, w_end=w_end, falls=falls):
            t = seg(f, s0, w_end)
            prog, k, fr = _march(t, n)
            walking = 0.0 < t < 1.0
            up = P.step_h * hop(fr) if walking else 0.0
            roll = P.waddle * x * (1.0 if k % 2 == 0 else -1.0) * math.sin(math.pi * fr) if walking else 0.0
            st = 1.0 - P.footfall * x * sum(bump(f, tj, 0.6, 2.0) for tj in falls[:-1])
            st -= P.stomp * x * bump(f, w_end, 0.6, _xclamp(s0 + D - w_end, 0.3, 4.0))
            return LOC(side=sdir * P.march_dist * (1.0 - prog), up=up), ROT(roll=roll), SQ(_vappear(f, s0, 2), st)

        _x_bake(li.b, F_START, F_ENTRY_END, entry)

    last = max(stomps) if stomps else F_ENTRY_END - 2
    _x_bake(master, F_START, F_ENTRY_END, lambda f: (
        LOC(up=-0.03 * x * _vkick(seg(f, last, min(_ENTRY_SETTLE_FRAME, last + 6.0)), 1.0, 4.0)), None, None))

    _loop_v50(master, L, x * CTX.get("loop_energy", 1.0), P)

    # ---- EXIT: about-face with a little hop (anticipation), then march off ----
    edir = 1.0 if P.exit_side == "right" else -1.0
    off = _texit(L, P, edir)
    DX = _x_exit_dur(off)
    antic = _exit_antic(DX)
    ne = max(1, min(int(P.exit_steps), int((DX - antic) / 2.2)))
    for li in L:
        x0 = F_EXIT_START + off[li.name]

        def ex(f, x0=x0):
            turn = smooth(seg(f, x0, x0 + antic))
            t = seg(f, x0 + antic, x0 + DX)
            prog, k, fr = _march(t, ne)
            walking = 0.0 < t < 1.0
            up = (P.step_h * hop(fr) if walking else 0.0) + 0.06 * x * hop(seg(f, x0, x0 + antic))
            roll = P.waddle * x * (1.0 if k % 2 == 0 else -1.0) * math.sin(math.pi * fr) if walking else 0.0
            return (LOC(side=edir * P.exit_dist * in_quad(prog), up=up), ROT(yaw=P.exit_turn * edir * turn, roll=roll),
                    SCL(_vvanish(f, x0 + 0.65 * DX, x0 + DX)))

        _x_bake(li.b, F_EXIT_START, F_END, ex)


VARIATIONS.extend([
    ("V45_Coin_Toss", v45_coin_toss),
    ("V46_Magnet_Snap", v46_magnet_snap),
    ("V47_Origami_Fold", v47_origami_fold),
    ("V48_Ricochet", v48_ricochet),
    ("V49_Jack_In_The_Box", v49_jack_in_the_box),
    ("V50_March_In", v50_march_in),
])

VARIATION_DESCRIPTIONS.update({
    45: "Coin toss + flips, lands and spins down on its rim, wobble idle, flicked away",
    46: "Magnetic pull with click-chain impacts, field pulse idle, polarity flip repel",
    47: "Origami: opens sideways, flap snaps down, paper flex idle, paper planes out",
    48: "Ricochet between walls with squash on every hit, bumper knock, plunger shot",
    49: "Jack-in-the-box: rattling lid, spring POP + sway, boing idle, pushed back in",
    50: "March in step by step + stomp, steps on the spot, about-face and march off",
})


# ============================================================
# RIG CREATION
# ============================================================

def _get_or_create_gold_material():
    mat = bpy.data.materials.get("Win_Gold")
    if mat:
        return mat
    mat = bpy.data.materials.new("Win_Gold")
    mat.diffuse_color = (1.0, 0.75, 0.1, 1.0)
    try:
        mat.use_nodes = True      # needed before Blender 5.0, deprecated (always on) afterwards
    except Exception:
        pass
    nt = getattr(mat, "node_tree", None)
    if nt is not None:
        bsdf = nt.nodes.get("Principled BSDF")
        if bsdf is None:
            for node in nt.nodes:
                if node.type == 'BSDF_PRINCIPLED':
                    bsdf = node
                    break
        if bsdf is None:
            try:
                bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
                out = None
                for node in nt.nodes:
                    if node.type == 'OUTPUT_MATERIAL':
                        out = node
                        break
                if out is None:
                    out = nt.nodes.new("ShaderNodeOutputMaterial")
                nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
            except Exception:
                bsdf = None
        if bsdf is not None:
            for sock, val in (("Base Color", (1.0, 0.75, 0.1, 1.0)),
                              ("Metallic", 1.0), ("Roughness", 0.2)):
                try:
                    bsdf.inputs[sock].default_value = val
                except Exception:
                    pass
    return mat


def _find_view3d_override():
    """A real 3D Viewport, so bpy.ops also works when we run from a timer."""
    try:
        for window in bpy.context.window_manager.windows:
            screen = window.screen
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    for region in area.regions:
                        if region.type == 'WINDOW':
                            return {"window": window, "screen": screen,
                                    "area": area, "region": region}
    except Exception:
        pass
    return None


def _run_op(op, **kwargs):
    override = _find_view3d_override()
    if override:
        with bpy.context.temp_override(**override):
            return op(**kwargs)
    return op(**kwargs)


def _ensure_object_mode():
    try:
        active = bpy.context.view_layer.objects.active
        if active is not None and active.mode != 'OBJECT':
            _run_op(bpy.ops.object.mode_set, mode='OBJECT')
    except Exception as err:
        print("[Win Anim] could not switch to Object Mode:", err)


def _restore_selection(view_layer, selected, active):
    try:
        for o in view_layer.objects:
            o.select_set(False)
        for o in selected:
            try:
                o.select_set(True)
            except Exception:
                pass
        if active is not None:
            view_layer.objects.active = active
    except Exception:
        pass


def _rig_ok(rig_name):
    obj = bpy.data.objects.get(rig_name)
    return bool(obj is not None and obj.type == 'ARMATURE' and len(obj.data.bones) > 0)


def is_win_rig(obj):
    """A Win Animations rig: made by this add-on (custom property) or any armature with a
    GLOBAL_MASTER bone (rigs from older versions)."""
    try:
        return (obj is not None and obj.type == 'ARMATURE'
                and ("win_anim_rig" in obj.keys() or obj.data.bones.get("GLOBAL_MASTER") is not None))
    except ReferenceError:
        return False


def all_rigs(scene):
    return sorted((o for o in scene.objects if is_win_rig(o)), key=lambda o: o.name)


def rig_label(rig):
    return rig.name[:-len("_ARMATURE")] if rig.name.endswith("_ARMATURE") else rig.name


def _clean_rows(rows):
    """Text rows as typed: outer spaces trimmed, empty rows dropped, inner spaces kept."""
    return [" ".join(r.split()) for r in rows if r and r.strip()]


def _plan_rows(rows, widths, tracking, line_height, space_w):
    """Proportional layout. rows: [text]; widths: {(row, index): glyph width}.
    -> [{"text", "z", "cx", "letters": [(char, x, (row, index)), ...]}] - every row centred
    on X = 0, the first row on top."""
    n = len(rows)
    plan = []
    for k, text in enumerate(rows):
        cursor, items = 0.0, []
        for i, ch in enumerate(text):
            if ch == " ":
                cursor += space_w + tracking
                continue
            w = widths.get((k, i), 0.6)
            items.append((ch, cursor + 0.5 * w, (k, i)))
            cursor += w + tracking
        width = cursor - tracking
        items = [(ch, x - 0.5 * width, key) for ch, x, key in items]
        plan.append({"text": text, "z": ((n - 1) / 2.0 - k) * line_height, "cx": 0.0, "letters": items})
    return plan


def _layout(word):
    """Monospaced layout used by the offline tests: one row per word (kept for compatibility)."""
    rows = [w for w in word.split() if w]
    widths = {(k, i): 0.75 for k, r in enumerate(rows) for i in range(len(r))}
    out = []
    for r in _plan_rows(rows, widths, LETTER_SPACING - 0.75, LINE_HEIGHT, 0.3):
        out.append({"word": r["text"], "z": r["z"], "cx": r["cx"], "letters": [(c, x) for c, x, _k in r["letters"]]})
    return out


def _letter_mesh(name, ch, font, size):
    """One glyph as a mesh, centred horizontally on its origin, standing up (text in the XZ
    plane after the object's 90 degree X rotation). -> (mesh, width)"""
    curve = bpy.data.curves.new(name + "_txt", 'FONT')
    curve.body = ch
    curve.size = size
    curve.align_x = 'CENTER'
    curve.align_y = 'CENTER'
    curve.extrude = LETTER_EXTRUDE * size / LETTER_SIZE
    if font is not None:
        curve.font = font
    tmp = bpy.data.objects.new(name + "_tmp", curve)
    bpy.context.scene.collection.objects.link(tmp)
    mesh = None
    try:
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), depsgraph=dg)
    finally:
        bpy.data.objects.remove(tmp, do_unlink=True)
        try:
            bpy.data.curves.remove(curve)
        except Exception:
            pass
    if mesh is None or len(mesh.vertices) == 0:
        if mesh is not None:
            bpy.data.meshes.remove(mesh)
        return None, 0.0
    xs = [v.co.x for v in mesh.vertices]
    lo, hi = min(xs), max(xs)
    cx = 0.5 * (lo + hi)
    co = [0.0] * (len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", co)
    for j in range(0, len(co), 3):
        co[j] -= cx                                   # the bone / pivot sits on the glyph centre
    mesh.vertices.foreach_set("co", co)
    mesh.update()
    mesh.name = name
    return mesh, hi - lo


def _unique_rig_name(label):
    base = (label.strip() or "WIN").replace("_ARMATURE", "")
    name, k = base, 2
    while bpy.data.objects.get(name + "_ARMATURE") is not None:
        name = "%s %d" % (base, k)
        k += 1
    return name + "_ARMATURE"


def create_rig(rows, label="", font=None, size=LETTER_SIZE, tracking=None, line_height=None):
    """Build ONE armature for the text rows, plus the letter meshes (deformed by the armature),
    in their own collection:
        GLOBAL_MASTER > ROW1_ROOT, ROW2_ROOT ... (one parent bone per row) > one bone per letter
    Row 1 is on top. Letters are spaced by their real glyph width (proportional).
    Returns the armature object. Raises RuntimeError (after cleaning up, so no half-built rig
    stays in the scene) when something goes wrong."""
    rows = _clean_rows(rows)
    if not rows:
        raise RuntimeError("type the letters of Row 1 (and Row 2 if you want a second line)")
    if tracking is None:
        tracking = 0.12 * size
    if line_height is None:
        line_height = LINE_HEIGHT * size / LETTER_SIZE
    rig_name = _unique_rig_name(label or " ".join(rows))
    scene = bpy.context.scene
    view_layer = bpy.context.view_layer
    col_name = rig_label_from_name(rig_name)
    col = bpy.data.collections.new(col_name)
    scene.collection.children.link(col)
    prefix = col.name.replace(" ", "_")
    created_objs, created_meshes = [], []
    arm_data = arm_obj = None
    prev_active = view_layer.objects.active
    prev_selected = [o for o in view_layer.objects if o.select_get()]
    try:
        _ensure_object_mode()
        # 1) glyph meshes first: their widths drive the layout
        counts = {}
        for r in rows:
            for ch in r.replace(" ", ""):
                counts[ch] = counts.get(ch, 0) + 1
        seen, glyphs, widths = {}, {}, {}
        for k, text in enumerate(rows):
            for i, ch in enumerate(text):
                if ch == " ":
                    continue
                if counts[ch] > 1:
                    seen[ch] = seen.get(ch, 0) + 1
                    bone_name = "%s%d_BONE" % (ch, seen[ch])
                else:
                    bone_name = "%s_BONE" % ch
                mesh, w = _letter_mesh("%s_%s_MESH" % (prefix, bone_name[:-5]), ch, font, size)
                if mesh is None:                          # a glyph the font does not have
                    w = 0.5 * size
                else:
                    created_meshes.append(mesh)
                glyphs[(k, i)] = (bone_name, mesh)
                widths[(k, i)] = w
        if not glyphs:
            raise RuntimeError("the font has none of these characters")
        plan = _plan_rows(rows, widths, tracking, line_height, 0.33 * size)
        z_master = sum(p["z"] for p in plan) / len(plan) + LETTER_CENTER

        # 2) armature: bones point along +Y, so bone X / Y / Z = world side / depth / up
        arm_data = bpy.data.armatures.new(rig_name)
        arm_obj = bpy.data.objects.new(rig_name, arm_data)
        col.objects.link(arm_obj)
        created_objs.append(arm_obj)
        arm_obj["win_anim_rig"] = 2
        arm_obj["win_anim_rows"] = "\n".join(rows)
        arm_data.display_type = 'STICK'
        arm_obj.show_in_front = True
        for o in prev_selected:
            o.select_set(False)
        arm_obj.select_set(True)
        view_layer.objects.active = arm_obj
        _run_op(bpy.ops.object.mode_set, mode='EDIT')
        eb = arm_data.edit_bones
        master = eb.new("GLOBAL_MASTER")
        master.head = (0.0, 0.0, z_master)
        master.tail = (0.0, BONE_LENGTH, z_master)
        for k, row in enumerate(plan):
            rb = eb.new("ROW%d_ROOT" % (k + 1))               # the parent bone of this row
            rb.head = (row["cx"], 0.0, row["z"] + LETTER_CENTER)
            rb.tail = (row["cx"], BONE_LENGTH, row["z"] + LETTER_CENTER)
            rb.parent = master
            rb.use_connect = False
            for ch, x, key in row["letters"]:
                b = eb.new(glyphs[key][0])
                b.head = (x, 0.0, row["z"])
                b.tail = (x, BONE_LENGTH, row["z"])
                b.parent = rb
                b.use_connect = False
        _run_op(bpy.ops.object.mode_set, mode='OBJECT')
        for pb in arm_obj.pose.bones:          # new bones are QUATERNION - the actions key Euler XYZ
            pb.rotation_mode = 'XYZ'

        # 3) letter objects, skinned 100 % to their bone
        gold = _get_or_create_gold_material()
        for row in plan:
            for ch, x, key in row["letters"]:
                bone_name, mesh = glyphs[key]
                if mesh is None:
                    continue
                obj = bpy.data.objects.new(mesh.name, mesh)
                col.objects.link(obj)
                created_objs.append(obj)
                obj.location = (x, 0.0, row["z"] + LETTER_CENTER)
                obj.rotation_euler = (math.radians(90.0), 0.0, 0.0)
                if not mesh.materials:
                    mesh.materials.append(gold)
                mod = obj.modifiers.new("Armature", 'ARMATURE')
                mod.object = arm_obj
                vg = obj.vertex_groups.new(name=bone_name)
                vg.add(list(range(len(mesh.vertices))), 1.0, 'REPLACE')
                obj.parent = arm_obj
                obj.parent_type = 'OBJECT'
                obj.matrix_parent_inverse.identity()
                obj["win_anim_letter"] = ch
    except Exception as err:
        traceback.print_exc()
        try:
            if arm_obj is not None and arm_obj.mode != 'OBJECT':
                _run_op(bpy.ops.object.mode_set, mode='OBJECT')
        except Exception:
            pass
        for o in reversed(created_objs):
            try:
                bpy.data.objects.remove(o, do_unlink=True)
            except Exception:
                pass
        for m in created_meshes:
            try:
                bpy.data.meshes.remove(m)
            except Exception:
                pass
        if arm_data is not None:
            try:
                bpy.data.armatures.remove(arm_data)
            except Exception:
                pass
        try:
            bpy.data.collections.remove(col)
        except Exception:
            pass
        _restore_selection(view_layer, prev_selected, prev_active)
        raise RuntimeError(str(err))
    _restore_selection(view_layer, prev_selected, prev_active)
    print("[Win Anim] Created '%s': %d row(s), %d letters" % (rig_name, len(plan),
                                                               sum(len(p["letters"]) for p in plan)))
    return arm_obj


def rig_label_from_name(rig_name):
    return rig_name[:-len("_ARMATURE")] if rig_name.endswith("_ARMATURE") else rig_name


def delete_rig(rig):
    """Remove a rig: its letter meshes, the armature, its Win actions and its collection
    (when nothing else is left in it). Other actions / objects are not touched."""
    prefix = rig.name + "_"
    names = {prefix + v for v, _ in VARIATIONS}
    for act in [a for a in bpy.data.actions if a.name in names or a.name in {n + "__new" for n in names}]:
        act.use_fake_user = False
        bpy.data.actions.remove(act)
    cols = list(rig.users_collection)
    meshes = []
    for child in list(rig.children):
        if child.type == 'MESH':
            meshes.append(child.data)
        bpy.data.objects.remove(child, do_unlink=True)
    arm = rig.data
    bpy.data.objects.remove(rig, do_unlink=True)
    for m in meshes:
        if m.users == 0:
            bpy.data.meshes.remove(m)
    if arm.users == 0:
        bpy.data.armatures.remove(arm)
    for c in cols:
        if c is not None and len(c.objects) == 0 and len(c.children) == 0 and c.name in bpy.data.collections:
            bpy.data.collections.remove(c)


def _redraw_ui():
    try:
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                area.tag_redraw()
    except Exception:
        pass


LAST_ERROR = {"msg": ""}     # shown in the panel until the next successful create


def _set_error(msg):
    LAST_ERROR["msg"] = msg or ""




def _schedule_live_apply():
    """Picking a variation applies it right away. Actions are not built inside a
    property-update callback: a timer does it a moment later."""
    def _job():
        try:
            scene = bpy.context.scene
            props = getattr(scene, "win_anim", None)
            if props is not None:
                _count, errors = _apply_to_rigs(scene, int(props.variation), props, set_range=False)
                _set_error("; ".join(errors))
        except Exception as err:
            traceback.print_exc()
            _set_error("Apply: %s" % err)
        _redraw_ui()
        return None
    bpy.app.timers.register(_job, first_interval=0.01)


def _on_variation_changed(self, context):
    if getattr(self, "auto_apply", False):
        _schedule_live_apply()



# ============================================================
# FCURVE / STYLE / BUILD CORE
# ============================================================

FCURVE_PATH = re.compile(r'^pose\.bones\["(.+)"\]\.(location|rotation_euler|scale)$')
ADDON_VERSION = ".".join(str(v) for v in bl_info["version"])


def iter_fcurves(obj):
    """All F-Curves of the object's action (works with the slotted / layered
    Actions of Blender 4.4+ / 5.x and with the old flat Actions)."""
    ad = obj.animation_data
    if ad is None or ad.action is None:
        return
    action = ad.action
    legacy = getattr(action, "fcurves", None)
    if legacy is not None:
        for fc in legacy:
            yield fc
        return
    slot = getattr(ad, "action_slot", None)
    for layer in action.layers:
        for strip in layer.strips:
            if strip.type != 'KEYFRAME':
                continue
            if slot is not None:
                bag = strip.channelbag(slot)
                bags = [bag] if bag is not None else []
            else:
                bags = list(strip.channelbags)
            for bag in bags:
                for fc in bag.fcurves:
                    yield fc


def _style_point(kp, style, frame, next_frame, change=0.0):
    interp, ease, period = style
    if interp != 'BEZIER':
        kp.interpolation = interp
    if ease != 'AUTO':
        kp.easing = ease
    if interp == 'ELASTIC':
        # Blender damps the wobble away when amplitude < |change| (amplitude 0 = no wobble at all,
        # the 1.x bug). amplitude == |change| gives the classic elastic curve.
        kp.amplitude = abs(change)
        if next_frame is not None:
            kp.period = max(1.0, period * (next_frame - frame))
    elif interp == 'BACK':
        try:
            kp.back = BACK_OVERSHOOT
        except Exception:
            pass


def _compress(points):
    """Drop keys in the middle of flat runs (same value, same smooth / step style on both
    sides). The curve stays exactly the same; actions get much smaller."""
    out, n = [], len(points)
    for k, p in enumerate(points):
        if 0 < k < n - 1 and p[0] not in _BORDER_SET:
            a, b = points[k - 1], points[k + 1]
            if (p[2] == a[2] and p[2] in (SMOOTH, STEP) and abs(a[1] - p[1]) < 1e-9
                    and abs(b[1] - p[1]) < 1e-9):
                continue
        out.append(p)
    return out


def _new_fcurve(bag, path, idx, group):
    try:
        return bag.fcurves.new(data_path=path, index=idx, group_name=group)
    except TypeError:
        return bag.fcurves.new(path, index=idx)


def _fill_fcurve(fc, points):
    """Write (frame, value, style) points into an empty F-Curve in one bulk call."""
    kps = fc.keyframe_points
    kps.add(len(points))
    kps.foreach_set("co", [c for p in points for c in (float(p[0]), float(p[1]))])
    for i, kp in enumerate(kps):
        kp.interpolation = 'BEZIER'
        kp.handle_left_type = 'AUTO_CLAMPED'
        kp.handle_right_type = 'AUTO_CLAMPED'
        st = points[i][2]
        if st is not SMOOTH and st != SMOOTH:
            nxt = points[i + 1] if i + 1 < len(points) else None
            _style_point(kp, st, points[i][0], nxt[0] if nxt else None,
                         (nxt[1] - points[i][1]) if nxt else 0.0)
    fc.update()


def _write_direct(armature, name):
    """Write every collected key straight into the F-Curves of a new slotted Action.
    This does not depend on the user's keying settings ("Only Insert Needed" etc.)."""
    esc = getattr(bpy.utils, "escape_identifier", None)
    action = bpy.data.actions.new(name)
    try:
        slot = action.slots.new(id_type='OBJECT', name=armature.name)
        layer = action.layers.new("Layer")
        strip = layer.strips.new(type='KEYFRAME')
        bag = strip.channelbag(slot, ensure=True)
        for bkey in sorted(TRACK):
            bone_name, prop = bkey
            frames = TRACK[bkey]
            path = 'pose.bones["%s"].%s' % (esc(bone_name) if esc else bone_name, prop)
            order = sorted(frames)
            for idx in range(3):
                pts = _compress([(f, frames[f][0][idx], frames[f][1]) for f in order])
                _fill_fcurve(_new_fcurve(bag, path, idx, bone_name), pts)
        ad = armature.animation_data or armature.animation_data_create()
        ad.action = action
        try:
            ad.action_slot = slot
        except Exception as err:
            print("[Win Anim] could not assign the action slot:", err)
        if getattr(ad, "action_slot", None) is None:
            raise RuntimeError("the action has no slot assigned")
    except Exception:
        try:
            if armature.animation_data:
                armature.animation_data.action = None
        except Exception:
            pass
        try:
            bpy.data.actions.remove(action)
        except Exception:
            pass
        raise
    return action


def _apply_styles_fallback(armature):
    for fc in iter_fcurves(armature):
        m = FCURVE_PATH.match(fc.data_path)
        if not m:
            continue
        frames = TRACK.get((m.group(1), m.group(2)))
        if not frames:
            continue
        pts = fc.keyframe_points
        for idx in range(len(pts)):
            kp = pts[idx]
            frame = int(round(kp.co[0]))
            item = frames.get(frame)
            if item is None:
                continue
            nxt = int(round(pts[idx + 1].co[0])) if idx + 1 < len(pts) else None
            change = (pts[idx + 1].co[1] - kp.co[1]) if idx + 1 < len(pts) else 0.0
            _style_point(kp, item[1], frame, nxt, change)
        fc.update()


def _write_keyframe_insert(armature, name):
    """Fallback: classic keyframe_insert (used only if _write_direct fails)."""
    pbs = armature.pose.bones
    ad = armature.animation_data
    if ad is not None and ad.action is not None:
        ad.action = None                 # so keyframe_insert starts a fresh Action
    keyed = []
    try:
        for bkey in sorted(TRACK):
            bone_name, prop = bkey
            pb = pbs.get(bone_name)
            if pb is None:
                continue
            keyed.append(pb)
            pb.rotation_mode = 'XYZ'
            frames = TRACK[bkey]
            for f in sorted(frames):
                setattr(pb, prop, frames[f][0])
                pb.keyframe_insert(data_path=prop, frame=f, group=bone_name)
        ad = armature.animation_data
        if ad is None or ad.action is None:
            raise RuntimeError("keyframe_insert did not create an Action")
        action = ad.action
        action.name = name
        _apply_styles_fallback(armature)
    except Exception:
        ad = armature.animation_data
        partial = ad.action if ad is not None else None
        if partial is not None:
            ad.action = None
            try:
                bpy.data.actions.remove(partial)
            except Exception:
                pass
        raise
    reset_pose(keyed)
    return action


def write_action(armature, name):
    """Write the collected keys into a NEW action called `name`.
    Other actions are never touched."""
    try:
        action = _write_direct(armature, name)
    except Exception as err:
        print("[Win Anim] direct F-Curve writing failed (%s) - using keyframe_insert instead" % err)
        traceback.print_exc()
        action = _write_keyframe_insert(armature, name)
    action.use_fake_user = True
    return action


def reset_pose(pose_bones):
    for pb in pose_bones:
        pb.rotation_mode = 'XYZ'
        pb.location = REST_LOC
        pb.rotation_euler = REST_ROT
        pb.scale = REST_SCL


def build_variation(armature, master, letters, action_name, builder):
    bones = [master] + CTX["roots"] + letters
    reset_pose(bones)
    TRACK.clear()
    builder(master, letters)
    ensure_boundaries(bones)      # frames 30 / 31 / 85 / 86 = identical rest pose, all channels present
    return write_action(armature, action_name)


def activate(armature, action):
    ad = armature.animation_data or armature.animation_data_create()
    ad.action = action
    try:
        slots = getattr(action, "slots", None)
        if slots is not None and len(slots) and getattr(ad, "action_slot", None) is None:
            want = "OB" + armature.name
            pick = slots[0]
            for s in slots:
                if s.identifier == want:
                    pick = s
                    break
            ad.action_slot = pick
    except Exception as err:
        print("[Win Anim] could not assign the action slot:", err)
    try:
        for pb in armature.pose.bones:   # Euler channels only work in an Euler rotation mode
            if pb.rotation_mode != 'XYZ':
                pb.rotation_mode = 'XYZ'
    except Exception:
        pass


# ============================================================
# ADDON: PROPERTIES
# ============================================================

_VARIATION_ITEMS = [(str(i), "%d  %s" % (i, v.split("_", 1)[1].replace("_", " ")), VARIATION_DESCRIPTIONS.get(i, ""))
                    for i, (v, _) in enumerate(VARIATIONS, start=1)]


class WinAnimProps(bpy.types.PropertyGroup):
    # ---- Create box
    row1: bpy.props.StringProperty(name="Row 1", default="MEGA", description="Letters of the top line")
    row2: bpy.props.StringProperty(name="Row 2", default="WIN",
                                   description="Letters of the second line (leave empty for one line)")
    rig_name: bpy.props.StringProperty(name="Name", default="",
                                       description="Rig name (empty: the text itself, e.g. MEGA WIN)")
    font: bpy.props.PointerProperty(name="Font", type=bpy.types.VectorFont,
                                    description="Font of the letters (empty: Blender's default font)")
    letter_size: bpy.props.FloatProperty(name="Size", default=LETTER_SIZE, min=0.1, max=10.0,
                                         description="Height of the letters")
    tracking: bpy.props.FloatProperty(name="Tracking", default=0.12, min=-0.5, max=2.0, step=1,
                                      description="Extra space between two letters, times the size")
    line_spacing: bpy.props.FloatProperty(name="Line Spacing", default=1.0, min=0.5, max=3.0, step=5,
                                          description="Distance between Row 1 and Row 2 (1 = default)")
    show_layout: bpy.props.BoolProperty(name="Layout", default=False)

    fps: bpy.props.IntProperty(name="FPS", default=30, min=1, max=120,
                               description="The timings are designed in frames at 30 fps")

    auto_axes: bpy.props.BoolProperty(
        name="Auto-detect bone axes", default=True,
        description="Find out which bone axis points up / sideways / to the camera, so the "
                    "animations also work on rigs whose bones are not aligned with the world axes")

    intensity: bpy.props.FloatProperty(
        name="Intensity", default=1.0, min=0.0, max=2.0, step=10,
        description="Exaggeration: scales overshoots, squash & stretch, tilts and shakes "
                    "(1.0 = as designed). Rebuild to apply")

    stagger: bpy.props.FloatProperty(
        name="Stagger", default=1.0, min=0.0, max=2.0, step=10,
        description="Spacing of the letter cascade (0 = all letters together, 1.0 = as designed). "
                    "Long cascades are squeezed so every letter still finishes in its section. "
                    "Rebuild to apply")

    loop_energy: bpy.props.FloatProperty(
        name="Loop Energy", default=1.0, min=0.0, max=2.0, step=10,
        description="Size of the loop (31-85) motion only: 1.0 = as designed. Rebuild to apply")

    loop_speed: bpy.props.FloatProperty(
        name="Loop Speed", default=1.0, min=0.5, max=1.6, step=5,
        description="Tempo of the loop gesture and of its letter delays: >1 faster / snappier, "
                    "<1 slower. It still plays once. Rebuild to apply")

    variation: bpy.props.EnumProperty(name="Variation", items=_VARIATION_ITEMS, default="1",
                                      update=_on_variation_changed)

    auto_apply: bpy.props.BoolProperty(
        name="Apply on select", default=True,
        description="Picking a variation (list or arrows) applies it to the enabled rigs at once, "
                    "building it first if needed")

    preview: bpy.props.EnumProperty(
        name="Preview", default="ALL",
        items=[("ENTRY", "Entry", "Frames 1-30"), ("LOOP", "Loop", "Frames 31-84, repeating"),
               ("EXIT", "Exit", "Frames 86-100"), ("ALL", "All", "Frames 1-100")])

    live_tune: bpy.props.BoolProperty(
        name="Live", default=True,
        description="Rebuild the selected variation on the enabled rigs as soon as a Tune value changes")


# ============================================================
# ADDON: TUNE PROPERTIES  (one PropertyGroup per tunable variation, generated from TUNE_SPECS)
# ============================================================

_LIVE = {"pending": set(), "stamp": 0.0}
LIVE_DEBOUNCE = 0.12      # seconds without a change before the live rebuild runs (slider drags)


def _live_rebuild(vi):
    """Rebuild + apply variation vi on the enabled rigs - only while vi is the selected variation."""
    scene = bpy.context.scene
    props = getattr(scene, "win_anim", None)
    if props is None or int(props.variation) != vi:
        return 0
    count, errors = 0, []
    for rig in _enabled_rigs(scene):
        try:
            _build_one(rig, vi, *_build_args(props))
            _apply_one(rig, vi)
            count += 1
        except Exception as err:
            traceback.print_exc()
            errors.append("%s: %s" % (rig_label(rig), err))
    _set_error("; ".join(errors))
    _redraw_ui()
    return count


def _live_flush():
    pending, _LIVE["pending"] = _LIVE["pending"], set()
    for vi in sorted(pending):
        try:
            _live_rebuild(vi)
        except Exception as err:
            traceback.print_exc()
            _set_error("Live rebuild: %s" % err)


def _live_tick():
    if time.monotonic() - _LIVE["stamp"] < LIVE_DEBOUNCE:
        return 0.04                                   # still dragging - check again soon
    _live_flush()
    return None


def _schedule_tune_rebuild(vi, force=False):
    try:
        props = bpy.context.scene.win_anim
    except Exception:
        return
    if not (force or props.live_tune):
        return
    _LIVE["pending"].add(vi)
    _LIVE["stamp"] = time.monotonic()
    if bpy.app.background:                            # no timers in background mode: rebuild right away
        _live_flush()
        return
    if not bpy.app.timers.is_registered(_live_tick):
        bpy.app.timers.register(_live_tick, first_interval=LIVE_DEBOUNCE)


def _tune_update(vi):
    def update(self, context):
        _schedule_tune_rebuild(vi)
    return update


def _make_tune_group(vi):
    ann = {}
    for p in TUNE_SPECS[vi]:
        common = dict(name=p["label"], description=p["desc"], update=_tune_update(vi))
        if p["kind"] == "float":
            ann[p["key"]] = bpy.props.FloatProperty(default=p["default"], min=p["min"], max=p["max"],
                                                    step=p.get("step", 10), precision=p.get("precision", 2),
                                                    **common)
        elif p["kind"] == "int":
            ann[p["key"]] = bpy.props.IntProperty(default=p["default"], min=p["min"], max=p["max"], **common)
        else:
            ann[p["key"]] = bpy.props.EnumProperty(items=p["items"], default=p["default"], **common)
    return type("WinAnimTuneV%d" % vi, (bpy.types.PropertyGroup,), {"__annotations__": ann})


_TUNE_CLASSES = [_make_tune_group(vi) for vi in sorted(TUNE_SPECS)]
WinAnimTune = type("WinAnimTune", (bpy.types.PropertyGroup,), {"__annotations__": {
    "v%d" % vi: bpy.props.PointerProperty(type=cls) for vi, cls in zip(sorted(TUNE_SPECS), _TUNE_CLASSES)}})


def _tune_group(scene, vi):
    root = getattr(scene, "win_anim_tune", None)
    return getattr(root, "v%d" % vi, None) if root is not None else None


def _tune_snapshot(scene):
    """{variation: {key: value}} - the panel values, read once per build."""
    out = {}
    for vi, specs in TUNE_SPECS.items():
        grp = _tune_group(scene, vi)
        if grp is not None:
            out[vi] = {p["key"]: getattr(grp, p["key"]) for p in specs}
    return out


def _tune_reset(scene, vi, group=""):
    """Back to the defaults (property_unset = the registered default, exact, no update storm)."""
    grp = _tune_group(scene, vi)
    if grp is None:
        return 0
    n = 0
    for p in TUNE_SPECS[vi]:
        if not group or p["group"] == group:
            grp.property_unset(p["key"])
            n += 1
    return n


SETTING_KEYS = ("intensity", "stagger", "loop_energy", "loop_speed")


def _settings_values(props):
    return {k: float(getattr(props, k)) for k in SETTING_KEYS}


def _id_dict(v):
    if v is None:
        return None
    try:
        return v.to_dict()
    except AttributeError:
        return dict(v) if isinstance(v, dict) else None


def _differs(stored, current):
    if stored is None:
        return True
    for k, v in current.items():
        if k not in stored:
            return True
        if isinstance(v, float):
            try:
                if abs(float(stored[k]) - v) > 1e-5:
                    return True
            except (TypeError, ValueError):
                return True
        elif stored[k] != v:
            return True
    return False


def _tune_stale(scene, vi):
    """True when an action of vi on an enabled rig was built with other Tune values."""
    cur = _tune_snapshot(scene).get(vi)
    if cur is None:
        return False
    for rig in _enabled_rigs(scene):
        act = bpy.data.actions.get(_our_action_name(rig, VARIATIONS[vi - 1][0]))
        if act is not None and _differs(_id_dict(act.get("win_anim_tune")), cur):
            return True
    return False


def _settings_stale(scene, props):
    """True when any built action of an enabled rig used other Intensity / Stagger / Loop values.
    Actions of older versions (no record) count as stale only when the values are not the defaults."""
    cur = _settings_values(props)
    for rig in _enabled_rigs(scene):
        for vname, _ in VARIATIONS:
            act = bpy.data.actions.get(_our_action_name(rig, vname))
            if act is None:
                continue
            stored = _id_dict(act.get("win_anim_settings"))
            if stored is None:
                stored = {k: 1.0 for k in SETTING_KEYS}
            if _differs(stored, cur):
                return True
    return False


# ============================================================
# ADDON: HELPERS
# ============================================================

_ICONS = None


def _icon(name):
    """Return the icon name if this Blender version has it, otherwise no icon."""
    global _ICONS
    if _ICONS is None:
        try:
            _ICONS = set(bpy.types.UILayout.bl_rna.functions["label"]
                         .parameters["icon"].enum_items.keys())
        except Exception:
            _ICONS = set()
    return name if (not _ICONS or name in _ICONS) else 'NONE'


def _enabled_rigs(scene):
    """Every Win rig in the scene whose checkbox is on."""
    return [r for r in all_rigs(scene) if getattr(r, "win_anim_enabled", True)]


_MARKERS = (("ENTRY", F_START), ("LOOP", F_LOOP_START), ("EXIT", F_EXIT_START))


def _ensure_scene(scene, fps, set_range=True):
    if set_range:
        scene.frame_start = F_START
        scene.frame_end = F_END
        props = getattr(scene, "win_anim", None)
        if props is not None and props.preview != "ALL":
            props.preview = "ALL"
    scene.render.fps = fps
    scene.render.fps_base = 1.0
    try:
        names = {m.name for m in scene.timeline_markers}
        for label, frame in _MARKERS:
            if label not in names:
                scene.timeline_markers.new(label, frame=frame)
    except Exception as err:
        print("[Win Anim] could not add timeline markers:", err)


class _RigError(RuntimeError):
    """The rig itself can not be animated (no GLOBAL_MASTER / no letter bones)."""


def _our_action_name(rig, vname):
    return "%s_%s" % (rig.name, vname)


def _our_names(rig):
    return {_our_action_name(rig, v) for v, _ in VARIATIONS}


def _protect_foreign_action(rig):
    """Building replaces the rig's active action. If that is one of YOUR actions, switch its
    fake user on so it stays in the file instead of silently disappearing."""
    ad = rig.animation_data
    act = ad.action if ad is not None else None
    if act is None or act.name in _our_names(rig) or act.name.endswith("__new"):
        return
    if not act.use_fake_user:
        act.use_fake_user = True
        print("[Win Anim] '%s' was the active action - fake user switched on so it is kept." % act.name)


def _action_fcurves(action):
    legacy = getattr(action, "fcurves", None)
    if legacy is not None:
        return list(legacy)
    out = []
    for layer in action.layers:
        for strip in layer.strips:
            if strip.type != 'KEYFRAME':
                continue
            for bag in strip.channelbags:
                out.extend(list(bag.fcurves))
    return out


def _verify_action(action, expected_fcurves):
    """Problems of one action (empty list = fine): number of F-Curves, key range and
    identical poses on the clip borders (entry end / loop start / loop end / exit start)."""
    problems = []
    curves = _action_fcurves(action)
    if not curves:
        problems.append("no F-Curves")
    elif len(curves) != expected_fcurves:
        problems.append("%d F-Curves instead of %d (built with an older version? rebuild)"
                        % (len(curves), expected_fcurves))
    lo = hi = None
    bad = 0
    for fc in curves:
        pts = {int(round(kp.co[0])): kp.co[1] for kp in fc.keyframe_points}
        if not pts:
            bad += 1
            continue
        lo = min(pts) if lo is None else min(lo, min(pts))
        hi = max(pts) if hi is None else max(hi, max(pts))
        if any(f not in pts for f in _BORDER_FRAMES):
            bad += 1
        else:
            vals = [pts[f] for f in _BORDER_FRAMES]
            if max(vals) - min(vals) > 1e-6:
                bad += 1
    if lo is not None and lo < F_START:
        problems.append("keys before frame %d" % F_START)
    if hi is not None and hi > F_END:
        problems.append("keys after frame %d" % F_END)
    if bad:
        problems.append("%d channel(s) without the same pose on frames %d / %d / %d / %d"
                        % ((bad,) + _BORDER_FRAMES))
    return problems


def _verify_rig(rig, repair=True):
    """-> ({variation: [problems]}, [notes]). A variation that was not built shows ['not built']."""
    result, notes = {}, []
    groups = get_word_groups(rig)
    roots = [r for r, _ in groups if r is not None]
    expected = (1 + len(roots) + sum(len(ls) for _, ls in groups)) * 9
    for vname, _ in VARIATIONS:
        action = bpy.data.actions.get(_our_action_name(rig, vname))
        if action is None:
            result[vname] = ["not built"]
            continue
        problems = _verify_action(action, expected)
        if not action.use_fake_user:
            if repair:
                try:
                    action.use_fake_user = True
                except Exception:
                    pass
            if action.use_fake_user:
                notes.append("%s: fake user was off - switched on" % action.name)
            else:
                problems.append("fake user is off (the action would be lost when saving)")
        result[vname] = problems
    return result, notes


def _build_one(rig, var_index, auto_axes=True, exag=1.0, stagger=1.0, loop_energy=1.0, loop_speed=1.0,
               tune_values=None):
    """Build one variation on one rig. The new action is built under a temporary name and
    replaces the old one only after it succeeded - a failed build never costs you an action."""
    vname, builder = VARIATIONS[var_index - 1]
    master = rig.pose.bones.get("GLOBAL_MASTER")
    if master is None:
        raise _RigError("no GLOBAL_MASTER bone found")
    groups = get_word_groups(rig)
    letters = [b for _r, ls in groups for b in ls]
    if not letters:
        raise _RigError("no letter bones (*_BONE) found")
    final = _our_action_name(rig, vname)
    tmp = final + "__new"
    stale = bpy.data.actions.get(tmp)
    if stale is not None:
        bpy.data.actions.remove(stale)
    _protect_foreign_action(rig)
    ad = rig.animation_data
    previous = ad.action if ad is not None else None
    if tune_values is None:
        tune_values = _tune_snapshot(bpy.context.scene)
    prepare_context(rig, letters, master, auto_axes, groups=groups, exag=exag, stagger=stagger,
                    loop_energy=loop_energy, loop_speed=loop_speed, tune_values=tune_values)
    try:
        action = build_variation(rig, master, letters, tmp, builder)
    except Exception:
        leftover = bpy.data.actions.get(tmp)
        if leftover is not None:
            ad = rig.animation_data
            if ad is not None and ad.action == leftover:
                ad.action = None
            bpy.data.actions.remove(leftover)
        if previous is not None:
            activate(rig, previous)
        raise
    old = bpy.data.actions.get(final)
    if old is not None and old is not action:
        try:
            old.user_remap(action)        # NLA strips / other users now point at the new action
        except Exception as err:
            print("[Win Anim] could not remap the users of '%s': %s" % (final, err))
        old.use_fake_user = False
        bpy.data.actions.remove(old)
    action.name = final
    action.use_fake_user = True
    action["win_anim"] = "v%s intensity=%.2f stagger=%.2f loop_energy=%.2f loop_speed=%.2f" % (
        ADDON_VERSION, exag, stagger, loop_energy, loop_speed)
    action["win_anim_settings"] = {"intensity": float(exag), "stagger": float(stagger),
                                   "loop_energy": float(loop_energy), "loop_speed": float(loop_speed)}
    if var_index in TUNE_SPECS:
        action["win_anim_tune"] = dict(tune(var_index))        # the clamped values really used
    if action.name != final:
        raise RuntimeError("could not name the action '%s' (the name is already in use)" % final)
    activate(rig, action)
    return True


def _apply_one(rig, var_index):
    vname, _ = VARIATIONS[var_index - 1]
    action = bpy.data.actions.get("%s_%s" % (rig.name, vname))
    if not action:
        return False
    activate(rig, action)
    rig["Animation"] = vname
    return True


def _built_count(vname, scene=None):
    scene = scene or bpy.context.scene
    return sum(1 for r in _enabled_rigs(scene) if bpy.data.actions.get(_our_action_name(r, vname)))


def _rig_total(scene=None):
    return len(_enabled_rigs(scene or bpy.context.scene))


def _build_args(props):
    return props.auto_axes, props.intensity, props.stagger, props.loop_energy, props.loop_speed


def _apply_to_rigs(scene, var_index, props, set_range=True):
    """Apply one variation to every enabled rig (building it first if it is missing).
    -> (number of rigs, [error messages])"""
    _ensure_scene(scene, props.fps, set_range)
    vname, _ = VARIATIONS[var_index - 1]
    count, errors = 0, []
    for rig in _enabled_rigs(scene):
        try:
            if not bpy.data.actions.get(_our_action_name(rig, vname)):
                _build_one(rig, var_index, *_build_args(props))
            if _apply_one(rig, var_index):
                count += 1
        except Exception as err:
            traceback.print_exc()
            errors.append("%s: %s" % (rig.name.replace("_ARMATURE", ""), err))
    scene.frame_set(F_START if set_range else scene.frame_current)
    return count, errors


# ============================================================
# ADDON: OPERATORS
# ============================================================

class WIN_ANIM_OT_build_all(bpy.types.Operator):
    bl_idname = "win_anim.build_all"
    bl_label = "Build All Variations"
    bl_description = ("Build all %d variations on the enabled rigs, then verify that all actions "
                      "per rig were kept safely" % len(VARIATIONS))
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        rigs = _enabled_rigs(context.scene)
        if not rigs:
            self.report({'WARNING'}, "No rigs enabled/found")
            return {'CANCELLED'}
        props = context.scene.win_anim
        _ensure_scene(context.scene, props.fps)
        parts, all_ok = [], True
        for rig in rigs:
            label = rig.name.replace("_ARMATURE", "")
            prev = None
            if rig.animation_data and rig.animation_data.action:
                prev = rig.animation_data.action.name
            for i in range(1, len(VARIATIONS) + 1):
                try:
                    _build_one(rig, i, *_build_args(props))
                except _RigError as err:
                    self.report({'ERROR'}, "%s: %s" % (rig.name, err))
                    break
                except Exception as err:
                    traceback.print_exc()
                    self.report({'ERROR'}, "%s V%d: %s" % (rig.name, i, err))
            # verify, and rebuild anything that is missing / not right (once)
            problems, notes = _verify_rig(rig)
            retry = [i for i, (v, _) in enumerate(VARIATIONS, start=1) if problems[v]]
            if retry and rig.pose.bones.get("GLOBAL_MASTER") is not None and get_letter_bones(rig):
                for i in retry:
                    try:
                        _build_one(rig, i, *_build_args(props))
                    except Exception:
                        traceback.print_exc()
                problems, notes = _verify_rig(rig)
            ok = sum(1 for v, _ in VARIATIONS if not problems[v])
            parts.append("%s %d/%d" % (label, ok, len(VARIATIONS)))
            for v, _ in VARIATIONS:
                if problems[v]:
                    all_ok = False
                    self.report({'WARNING'}, "%s %s: %s" % (label, v, "; ".join(problems[v])))
            # put back the action that was active before
            if prev:
                act = bpy.data.actions.get(prev)
                if act is not None:
                    activate(rig, act)
        if all_ok:
            self.report({'INFO'}, "Build All: " + ", ".join(parts) + " - all actions verified and kept (fake user on)")
        else:
            self.report({'WARNING'}, "Build All: " + ", ".join(parts) + " - see the warnings")
        return {'FINISHED'}


class WIN_ANIM_OT_build_one(bpy.types.Operator):
    bl_idname = "win_anim.build_one"
    bl_label = "Build This Variation"
    bl_description = "(Re)build this variation on the enabled rigs with the current Intensity / Stagger"
    bl_options = {'REGISTER', 'UNDO'}
    variation: bpy.props.IntProperty(default=1, min=1, max=len(VARIATIONS))

    def execute(self, context):
        rigs = _enabled_rigs(context.scene)
        if not rigs:
            self.report({'WARNING'}, "No rigs enabled/found")
            return {'CANCELLED'}
        props = context.scene.win_anim
        _ensure_scene(context.scene, props.fps)
        count = 0
        for rig in rigs:
            try:
                if _build_one(rig, self.variation, *_build_args(props)):
                    rig["Animation"] = VARIATIONS[self.variation - 1][0]
                    count += 1
            except Exception as err:
                traceback.print_exc()
                self.report({'ERROR'}, "%s: %s" % (rig.name, err))
        self.report({'INFO'}, f"Built V{self.variation} on {count} rig(s)")
        return {'FINISHED'}


class WIN_ANIM_OT_apply(bpy.types.Operator):
    bl_idname = "win_anim.apply"
    bl_label = "Apply"
    bl_description = "Apply this variation to the enabled rigs (builds it first if it is missing)"
    bl_options = {'REGISTER', 'UNDO'}
    variation: bpy.props.IntProperty(default=1, min=1, max=len(VARIATIONS))

    def execute(self, context):
        if not _enabled_rigs(context.scene):
            self.report({'WARNING'}, "No rigs enabled/found")
            return {'CANCELLED'}
        props = context.scene.win_anim
        if props.variation != str(self.variation):
            props.variation = str(self.variation)       # keep the picker in sync
        count, errors = _apply_to_rigs(context.scene, self.variation, props)
        for e in errors:
            self.report({'ERROR'}, e)
        self.report({'INFO'}, "V%d applied to %d rig(s)" % (self.variation, count))
        return {'FINISHED'}


class WIN_ANIM_OT_step(bpy.types.Operator):
    bl_idname = "win_anim.step"
    bl_label = "Next / Previous Variation"
    bl_description = "Select the next / previous variation (applies it when 'Apply on select' is on)"
    bl_options = {'REGISTER', 'UNDO'}
    delta: bpy.props.IntProperty(default=1)

    def execute(self, context):
        props = context.scene.win_anim
        n = len(VARIATIONS)
        props.variation = str((int(props.variation) - 1 + self.delta) % n + 1)
        return {'FINISHED'}


class WIN_ANIM_OT_clear(bpy.types.Operator):
    bl_idname = "win_anim.clear"
    bl_label = "Clear All Actions"
    bl_description = "Remove all Win Animation actions from enabled rigs"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        rigs = _enabled_rigs(context.scene)
        removed = 0
        for rig in rigs:
            ad = rig.animation_data
            if ad is not None and ad.action is not None and ad.action.name in _our_names(rig):
                ad.action = None          # only our own action is un-assigned (NLA / drivers stay)
            for vname, _ in VARIATIONS:
                action = bpy.data.actions.get(_our_action_name(rig, vname))
                if action:
                    action.use_fake_user = False
                    bpy.data.actions.remove(action)
                    removed += 1
        self.report({'INFO'}, f"Removed {removed} action(s)")
        return {'FINISHED'}


class WIN_ANIM_OT_verify(bpy.types.Operator):
    bl_idname = "win_anim.verify"
    bl_label = "Verify Actions"
    bl_description = ("Check that all actions exist on every enabled rig: F-Curves, fake user, "
                      "and identical poses on frames 30 / 31 / 85 / 86")
    bl_options = {'REGISTER'}

    def execute(self, context):
        rigs = _enabled_rigs(context.scene)
        if not rigs:
            self.report({'WARNING'}, "No rigs enabled/found")
            return {'CANCELLED'}
        parts, all_ok = [], True
        for rig in rigs:
            label = rig.name.replace("_ARMATURE", "")
            problems, notes = _verify_rig(rig, repair=True)
            built = sum(1 for v, _ in VARIATIONS if problems[v] != ["not built"])
            ok = sum(1 for v, _ in VARIATIONS if not problems[v])
            parts.append("%s %d/%d" % (label, ok, len(VARIATIONS)))
            for n in notes:
                self.report({'INFO'}, n)
            for v, _ in VARIATIONS:
                if problems[v] and problems[v] != ["not built"]:
                    all_ok = False
                    self.report({'WARNING'}, "%s %s: %s" % (label, v, "; ".join(problems[v])))
            if built < len(VARIATIONS):
                all_ok = False
        if all_ok:
            self.report({'INFO'}, "Verify: " + ", ".join(parts) + " - all actions OK")
        else:
            self.report({'WARNING'}, "Verify: " + ", ".join(parts) + " (run Build All to fix missing ones)")
        return {'FINISHED'}


class WIN_ANIM_OT_reset_pose(bpy.types.Operator):
    bl_idname = "win_anim.reset_pose"
    bl_label = "Reset Pose"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        rigs = _enabled_rigs(context.scene)
        for rig in rigs:
            master = rig.pose.bones.get("GLOBAL_MASTER")
            groups = get_word_groups(rig)
            roots = [r for r, _ in groups if r is not None]
            letters = [b for _r, ls in groups for b in ls]
            if master:
                reset_pose([master] + roots + letters)
        self.report({'INFO'}, f"Reset {len(rigs)} rig(s)")
        return {'FINISHED'}


class WIN_ANIM_OT_create_rig(bpy.types.Operator):
    bl_idname = "win_anim.create_rig"
    bl_label = "Create Rig"
    bl_description = ("Create a rig from Row 1 / Row 2: GLOBAL_MASTER > one bone per row > "
                      "one bone + mesh per letter, spaced by the real letter widths")
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        props = context.scene.win_anim
        size = props.letter_size
        try:
            rig = create_rig([props.row1, props.row2], props.rig_name, props.font, size,
                             tracking=props.tracking * size,
                             line_height=LINE_HEIGHT * size / LETTER_SIZE * props.line_spacing)
        except Exception as err:
            _set_error("Create: %s" % err)
            self.report({'ERROR'}, str(err))
            return {'CANCELLED'}
        _set_error("")
        rig.win_anim_enabled = True
        self.report({'INFO'}, "Created %s" % rig_label(rig))
        return {'FINISHED'}


class WIN_ANIM_OT_delete_rig(bpy.types.Operator):
    bl_idname = "win_anim.delete_rig"
    bl_label = "Delete Rig"
    bl_description = "Delete this rig: its letters, armature, Win actions and collection"
    bl_options = {'REGISTER', 'UNDO'}
    name: bpy.props.StringProperty()

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(self, event)

    def execute(self, context):
        rig = bpy.data.objects.get(self.name)
        if not is_win_rig(rig):
            return {'CANCELLED'}
        label = rig_label(rig)
        delete_rig(rig)
        self.report({'INFO'}, "Deleted %s" % label)
        return {'FINISHED'}


class WIN_ANIM_OT_select_rig(bpy.types.Operator):
    bl_idname = "win_anim.select_rig"
    bl_label = "Select Rig"
    bl_description = "Select this rig and make it active"
    bl_options = {'REGISTER', 'UNDO'}
    name: bpy.props.StringProperty()

    def execute(self, context):
        rig = bpy.data.objects.get(self.name)
        if rig is None:
            return {'CANCELLED'}
        _ensure_object_mode()
        for o in context.view_layer.objects:
            o.select_set(False)
        rig.select_set(True)
        context.view_layer.objects.active = rig
        return {'FINISHED'}


class WIN_ANIM_OT_preset(bpy.types.Operator):
    bl_idname = "win_anim.preset"
    bl_label = "Text Preset"
    bl_description = "Fill Row 1 / Row 2 with this text"
    bl_options = {'REGISTER', 'UNDO'}
    index: bpy.props.IntProperty(default=0, min=0)

    def execute(self, context):
        props = context.scene.win_anim
        props.row1, props.row2 = RIG_PRESETS[min(self.index, len(RIG_PRESETS) - 1)]
        props.rig_name = ""
        return {'FINISHED'}


class WIN_ANIM_MT_presets(bpy.types.Menu):
    bl_idname = "WIN_ANIM_MT_presets"
    bl_label = "Text Presets"

    def draw(self, context):
        for k, (r1, r2) in enumerate(RIG_PRESETS):
            self.layout.operator("win_anim.preset", text=(r1 + " " + r2).strip()).index = k


class WIN_ANIM_OT_reset_values(bpy.types.Operator):
    bl_idname = "win_anim.reset_values"
    bl_label = "Reset Values"
    bl_description = "Put values back to their defaults"
    bl_options = {'REGISTER', 'UNDO'}
    scope: bpy.props.EnumProperty(items=[
        ("TUNE", "Tune", "Tune values of one variation (one section when Group is set)"),
        ("SETTINGS", "Settings", "Intensity, Stagger, Loop Energy and Loop Speed"),
        ("ALL", "Everything", "Settings and the Tune values of every variation")], default="TUNE")
    variation: bpy.props.IntProperty(default=0, min=0)
    group: bpy.props.StringProperty(default="")

    @classmethod
    def description(cls, context, props):
        if props.scope == "SETTINGS":
            return "Intensity, Stagger, Loop Energy and Loop Speed back to 1.0"
        if props.scope == "ALL":
            return "Settings and every Tune value back to the defaults"
        if props.group:
            return "%s values of V%d back to the defaults" % (props.group.title(), props.variation)
        return "Every Tune value of V%d back to the defaults" % props.variation

    def invoke(self, context, event):
        if self.scope == "ALL":
            return context.window_manager.invoke_confirm(self, event)
        return self.execute(context)

    def execute(self, context):
        scene = context.scene
        props = scene.win_anim
        n = 0
        if self.scope in ("SETTINGS", "ALL"):
            for k in SETTING_KEYS:
                props.property_unset(k)
                n += 1
        if self.scope == "TUNE":
            n += _tune_reset(scene, self.variation, self.group)
            _schedule_tune_rebuild(self.variation)
        elif self.scope == "ALL":
            for vi in TUNE_SPECS:
                n += _tune_reset(scene, vi)
            if int(props.variation) in TUNE_SPECS:
                _schedule_tune_rebuild(int(props.variation))
        _redraw_ui()
        msg = "Reset %d value(s)" % n
        if self.scope in ("SETTINGS", "ALL") and _settings_stale(scene, props):
            msg += " - Rebuild to apply the Settings"
        self.report({'INFO'}, msg)
        return {'FINISHED'}


class WIN_ANIM_OT_tune_copy(bpy.types.Operator):
    bl_idname = "win_anim.tune_copy"
    bl_label = "Copy Tune Values"
    bl_description = "Copy this variation's Tune values to the clipboard (JSON)"
    bl_options = {'REGISTER'}
    variation: bpy.props.IntProperty(default=45, min=1)

    def execute(self, context):
        vals = _tune_snapshot(context.scene).get(self.variation)
        if vals is None:
            return {'CANCELLED'}
        context.window_manager.clipboard = json.dumps(
            {"win_anim_tune": self.variation, "version": ADDON_VERSION, "values": vals}, indent=1)
        self.report({'INFO'}, "Copied %d values of V%d" % (len(vals), self.variation))
        return {'FINISHED'}


class WIN_ANIM_OT_tune_paste(bpy.types.Operator):
    bl_idname = "win_anim.tune_paste"
    bl_label = "Paste Tune Values"
    bl_description = "Paste Tune values copied from the same variation (unknown / invalid values are skipped)"
    bl_options = {'REGISTER', 'UNDO'}
    variation: bpy.props.IntProperty(default=45, min=1)

    def execute(self, context):
        try:
            data = json.loads(context.window_manager.clipboard)
            src, vals = int(data["win_anim_tune"]), dict(data["values"])
        except Exception:
            self.report({'WARNING'}, "The clipboard holds no Win Anim Tune values")
            return {'CANCELLED'}
        if src != self.variation:
            self.report({'WARNING'}, "Those values are for V%d, not V%d" % (src, self.variation))
            return {'CANCELLED'}
        grp = _tune_group(context.scene, self.variation)
        live, context.scene.win_anim.live_tune = context.scene.win_anim.live_tune, False   # one rebuild, not N
        n, skipped = 0, 0
        try:
            for p in TUNE_SPECS[self.variation]:
                if p["key"] not in vals:
                    continue
                try:
                    v = vals[p["key"]]
                    setattr(grp, p["key"], float(v) if p["kind"] == "float" else (int(v) if p["kind"] == "int" else str(v)))
                    n += 1
                except Exception:
                    skipped += 1
        finally:
            context.scene.win_anim.live_tune = live
        _schedule_tune_rebuild(self.variation)
        self.report({'INFO'}, "Pasted %d value(s)%s" % (n, (", skipped %d" % skipped) if skipped else ""))
        return {'FINISHED'}


_SECTIONS = {
    "ENTRY": (F_START, F_ENTRY_END),
    "LOOP": (F_LOOP_START, F_IDLE_END - 1),     # 85 == 31, so play 31..84 for a seamless repeat
    "EXIT": (F_EXIT_START, F_END),
    "ALL": (F_START, F_END),
}


def _screen_op(op, **kw):
    override = _find_view3d_override()
    if override:
        with bpy.context.temp_override(**override):
            return op(**kw)
    return op(**kw)


def _is_playing(context):
    screen = context.screen or bpy.context.screen
    return bool(screen is not None and screen.is_animation_playing)


class WIN_ANIM_OT_preview(bpy.types.Operator):
    bl_idname = "win_anim.preview"
    bl_label = "Preview Section"
    bl_description = "Play one section on repeat (Loop plays 31-84, so it repeats seamlessly)"
    bl_options = {'REGISTER'}
    section: bpy.props.EnumProperty(items=[(k, k.title(), "") for k in _SECTIONS], default="ALL")

    def execute(self, context):
        scene = context.scene
        a, b = _SECTIONS[self.section]
        try:
            if _is_playing(context):
                _screen_op(bpy.ops.screen.animation_cancel, restore_frame=False)
        except Exception as err:
            print("[Win Anim] could not stop playback:", err)
        scene.frame_start, scene.frame_end = a, b
        scene.frame_set(a)
        scene.win_anim.preview = self.section
        try:
            _screen_op(bpy.ops.screen.animation_play)
        except Exception as err:
            print("[Win Anim] could not start playback:", err)
        return {'FINISHED'}


class WIN_ANIM_OT_stop(bpy.types.Operator):
    bl_idname = "win_anim.stop"
    bl_label = "Stop"
    bl_description = "Stop playback"
    bl_options = {'REGISTER'}

    def execute(self, context):
        try:
            if _is_playing(context):
                _screen_op(bpy.ops.screen.animation_cancel, restore_frame=False)
        except Exception as err:
            print("[Win Anim] could not stop playback:", err)
        return {'FINISHED'}


# ============================================================
# ADDON: PANELS
#   Win Animations          rigs + variation picker + preview (always open)
#     > Settings            intensity, stagger, fps ...        (closed)
#     > Library             build all, verify, every variation (closed)
# ============================================================

def _var_label(i):
    return VARIATIONS[i - 1][0].split("_", 1)[1].replace("_", " ")


def _status(vname, rig_total):
    built = _built_count(vname)
    if rig_total and built == rig_total:
        return "", 'CHECKMARK'
    if built:
        return "%d/%d" % (built, rig_total), 'NONE'
    return "", 'DOT'


class _WinPanel:
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Win Anim"


class VIEW3D_PT_win_create(_WinPanel, bpy.types.Panel):
    bl_idname = "VIEW3D_PT_win_create"
    bl_label = "Create Rig"
    bl_order = 0

    def draw_header(self, context):
        self.layout.label(text="", icon=_icon('FONT_DATA'))

    def draw(self, context):
        layout = self.layout
        props = context.scene.win_anim
        col = layout.column(align=True)
        col.scale_y = 1.15
        col.prop(props, "row1", text="", icon=_icon('TRIA_UP'), placeholder="Row 1  (e.g. MEGA)")
        col.prop(props, "row2", text="", icon=_icon('TRIA_DOWN'), placeholder="Row 2  (optional)")
        row = layout.row(align=True)
        row.prop(props, "rig_name", text="", icon=_icon('OUTLINER_OB_ARMATURE'),
                 placeholder=(" ".join(_clean_rows([props.row1, props.row2])) or "Name"))
        row.menu("WIN_ANIM_MT_presets", text="", icon=_icon('PRESET'))

        box = layout.box()
        head = box.row()
        head.prop(props, "show_layout", text="Font & Spacing", emboss=False,
                  icon=_icon('DISCLOSURE_TRI_DOWN' if props.show_layout else 'DISCLOSURE_TRI_RIGHT'))
        if props.show_layout:
            c = box.column(align=True)
            c.template_ID(props, "font", open="font.open")
            c.separator(factor=0.5)
            c.prop(props, "letter_size")
            c.prop(props, "tracking", slider=True)
            c.prop(props, "line_spacing", slider=True)

        row = layout.row()
        row.scale_y = 1.5
        row.enabled = bool(_clean_rows([props.row1, props.row2]))
        row.operator("win_anim.create_rig", text="Create Rig", icon=_icon('ADD'))
        if LAST_ERROR["msg"]:
            err = layout.box()
            err.alert = True
            err.label(text=LAST_ERROR["msg"][:90], icon=_icon('ERROR'))


class VIEW3D_PT_win_animations(_WinPanel, bpy.types.Panel):
    bl_idname = "VIEW3D_PT_win_animations"
    bl_label = "Animate"
    bl_order = 1

    def draw_header(self, context):
        self.layout.label(text="", icon=_icon('ARMATURE_DATA'))

    def draw(self, context):
        layout = self.layout
        props = context.scene.win_anim
        rigs = all_rigs(context.scene)

        # ---- rigs: one line each ----
        if not rigs:
            box = layout.box()
            box.label(text="No rig yet - create one above", icon=_icon('INFO'))
            return
        col = layout.column(align=True)
        for rig in rigs:
            r = col.box().row(align=True)
            r.prop(rig, "win_anim_enabled", text="")
            letters = sum(1 for b in rig.data.bones if b.name.endswith("_BONE"))
            r.label(text=rig_label(rig), icon=_icon('OUTLINER_OB_ARMATURE'))
            sub = r.row(align=True)
            sub.enabled = False
            sub.label(text="%d" % letters)
            r.operator("win_anim.select_rig", text="", icon=_icon('RESTRICT_SELECT_OFF'),
                       emboss=False).name = rig.name
            r.operator("win_anim.delete_rig", text="", icon=_icon('X'), emboss=False).name = rig.name

        # ---- variation picker ----
        layout.separator(factor=0.6)
        i = int(props.variation)
        vname = VARIATIONS[i - 1][0]
        box = layout.box()
        row = box.row(align=True)
        row.scale_y = 1.3
        row.operator("win_anim.step", text="", icon=_icon('TRIA_LEFT')).delta = -1
        row.prop(props, "variation", text="")
        row.operator("win_anim.step", text="", icon=_icon('TRIA_RIGHT')).delta = 1
        sub = box.column(align=True)
        sub.scale_y = 0.8
        sub.enabled = False
        sub.label(text=VARIATION_DESCRIPTIONS.get(i, ""))
        row = box.row(align=True)
        row.scale_y = 1.5
        row.operator("win_anim.apply", text="Apply", icon=_icon('PLAY')).variation = i
        row.operator("win_anim.build_one", text="", icon=_icon('FILE_REFRESH')).variation = i
        txt, ic = _status(vname, _rig_total(context.scene))
        row.label(text=txt, icon=_icon(ic))

        # ---- preview ----
        row = layout.row(align=True)
        row.scale_y = 1.2
        for sec in ("ENTRY", "LOOP", "EXIT", "ALL"):
            row.operator("win_anim.preview", text=sec.title(), depress=(props.preview == sec)).section = sec
        row.operator("win_anim.stop", text="", icon=_icon('PAUSE'))
        foot = layout.row()
        foot.alignment = 'CENTER'
        foot.enabled = False
        foot.label(text="Entry %d-%d  ·  Loop %d-%d  ·  Exit %d-%d"
                   % (F_START, F_ENTRY_END, F_LOOP_START, F_IDLE_END, F_EXIT_START, F_END))


class VIEW3D_PT_win_anim_tune(_WinPanel, bpy.types.Panel):
    bl_idname = "VIEW3D_PT_win_anim_tune"
    bl_label = "Tune"
    bl_order = 2

    def draw_header(self, context):
        self.layout.label(text="", icon=_icon('MODIFIER'))

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        props = scene.win_anim
        vi = int(props.variation)
        specs = TUNE_SPECS.get(vi)
        if not specs:
            col = layout.column(align=True)
            col.label(text="V%d is shaped by Settings (Intensity ...)" % vi, icon=_icon('INFO'))
            col.label(text="Every value is tunable on V%d - V%d" % (min(TUNE_SPECS), max(TUNE_SPECS)))
            row = layout.row(align=True)
            for k in sorted(TUNE_SPECS):
                row.operator("win_anim.apply", text=str(k)).variation = k
            return
        grp = _tune_group(scene, vi)
        if grp is None:
            layout.label(text="Tune data missing - re-enable the add-on", icon=_icon('ERROR'))
            return

        head = layout.row(align=True)
        head.label(text="V%d  %s" % (vi, _var_label(vi)))
        head.prop(props, "live_tune", text="Live", toggle=True, icon=_icon('REC'))
        head.operator("win_anim.tune_copy", text="", icon=_icon('COPYDOWN')).variation = vi
        head.operator("win_anim.tune_paste", text="", icon=_icon('PASTEDOWN')).variation = vi
        op = head.operator("win_anim.reset_values", text="", icon=_icon('LOOP_BACK'))
        op.scope, op.variation, op.group = "TUNE", vi, ""

        if not _LIVE["pending"] and _tune_stale(scene, vi):     # Live off, or after an undo
            r = layout.row()
            r.alert = True
            r.operator("win_anim.build_one", text="Rebuild V%d with these values" % vi,
                       icon=_icon('FILE_REFRESH')).variation = vi

        for gkey, gtitle in TUNE_GROUPS:
            items = [p for p in specs if p["group"] == gkey]
            if not items:
                continue
            body = None
            if hasattr(layout, "panel"):                       # collapsible sections (Blender 4.1+)
                header, body = layout.panel("win_tune_%d_%s" % (vi, gkey), default_closed=(gkey == "MISC"))
                hr = header.row(align=True)
                hr.label(text=gtitle)
                op = hr.operator("win_anim.reset_values", text="", icon=_icon('LOOP_BACK'), emboss=False)
                op.scope, op.variation, op.group = "TUNE", vi, gkey
            else:
                box = layout.box()
                hr = box.row(align=True)
                hr.label(text=gtitle)
                op = hr.operator("win_anim.reset_values", text="", icon=_icon('LOOP_BACK'), emboss=False)
                op.scope, op.variation, op.group = "TUNE", vi, gkey
                body = box
            if body is None:
                continue
            col = body.column(align=True)
            col.use_property_split = True
            col.use_property_decorate = False
            for p in items:
                col.prop(grp, p["key"], slider=(p["kind"] == "float"))


class VIEW3D_PT_win_anim_settings(_WinPanel, bpy.types.Panel):
    bl_idname = "VIEW3D_PT_win_anim_settings"
    bl_label = "Settings"
    bl_order = 3
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        self.layout.label(text="", icon=_icon('PREFERENCES'))

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False
        props = context.scene.win_anim
        col = layout.column(align=True)
        col.label(text="Whole animation")
        col.prop(props, "intensity", slider=True)
        col.prop(props, "stagger", slider=True)
        col = layout.column(align=True)
        col.label(text="Loop  31-85")
        col.prop(props, "loop_energy", slider=True)
        col.prop(props, "loop_speed", slider=True)
        row = layout.row(align=True)
        op = row.operator("win_anim.reset_values", text="Reset Settings", icon=_icon('LOOP_BACK'))
        op.scope = "SETTINGS"
        if _settings_stale(context.scene, props):
            r = layout.row()
            r.alert = True
            r.operator("win_anim.build_all", text="Rebuild with these values", icon=_icon('FILE_REFRESH'))
        col = layout.column()
        col.separator()
        col.prop(props, "auto_apply")
        col.prop(props, "auto_axes")
        col.prop(props, "fps")


class VIEW3D_PT_win_anim_library(_WinPanel, bpy.types.Panel):
    bl_idname = "VIEW3D_PT_win_anim_library"
    bl_label = "Library"
    bl_order = 4
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        self.layout.label(text="", icon=_icon('ACTION'))

    def draw(self, context):
        layout = self.layout
        props = context.scene.win_anim
        rig_total = _rig_total(context.scene)
        built = sum(1 for v, _ in VARIATIONS if rig_total and _built_count(v, context.scene) == rig_total)
        row = layout.row(align=True)
        row.scale_y = 1.3
        row.operator("win_anim.build_all", text="Build All  (%d/%d)" % (built, len(VARIATIONS)),
                     icon=_icon('ACTION'))
        row = layout.row(align=True)
        row.operator("win_anim.verify", text="Verify", icon=_icon('CHECKMARK'))
        row.operator("win_anim.reset_pose", text="Reset", icon=_icon('LOOP_BACK'))
        row.operator("win_anim.clear", text="Clear", icon=_icon('TRASH'))
        op = layout.operator("win_anim.reset_values", text="Reset All Values", icon=_icon('LOOP_BACK'))
        op.scope = "ALL"
        cur = int(props.variation)
        col = layout.column(align=True)
        for k in range(1, len(VARIATIONS) + 1):
            vn = VARIATIONS[k - 1][0]
            row = col.row(align=True)
            txt, ic = _status(vn, rig_total)
            row.label(text="", icon=_icon(ic))
            op = row.operator("win_anim.apply", text="%2d   %s%s" % (k, _var_label(k), "  ·" if k in TUNE_SPECS else ""),
                              emboss=(k == cur), depress=(k == cur))
            op.variation = k
            row.operator("win_anim.build_one", text="", icon=_icon('FILE_REFRESH'), emboss=False).variation = k


# ============================================================
# REGISTER
# ============================================================

_classes = tuple(_TUNE_CLASSES) + (
    WinAnimTune,
    WinAnimProps,
    WIN_ANIM_OT_build_all,
    WIN_ANIM_OT_build_one,
    WIN_ANIM_OT_apply,
    WIN_ANIM_OT_step,
    WIN_ANIM_OT_clear,
    WIN_ANIM_OT_reset_pose,
    WIN_ANIM_OT_create_rig,
    WIN_ANIM_OT_delete_rig,
    WIN_ANIM_OT_select_rig,
    WIN_ANIM_OT_preset,
    WIN_ANIM_MT_presets,
    WIN_ANIM_OT_verify,
    WIN_ANIM_OT_preview,
    WIN_ANIM_OT_stop,
    WIN_ANIM_OT_reset_values,
    WIN_ANIM_OT_tune_copy,
    WIN_ANIM_OT_tune_paste,
    VIEW3D_PT_win_create,
    VIEW3D_PT_win_animations,
    VIEW3D_PT_win_anim_tune,
    VIEW3D_PT_win_anim_settings,
    VIEW3D_PT_win_anim_library,
)


def _unregister_existing():
    """Clean up an older copy of this add-on that is still registered
    (for example when the script is run again from the Text Editor)."""
    for owner, attr in ((bpy.types.Scene, "win_anim"), (bpy.types.Scene, "win_anim_tune"),
                        (bpy.types.Object, "win_anim_enabled")):
        if hasattr(owner, attr):
            try:
                delattr(owner, attr)
            except Exception:
                pass
    for cls in reversed(_classes):
        old = getattr(bpy.types, cls.__name__, None)
        if old is not None:
            try:
                bpy.utils.unregister_class(old)
            except Exception:
                pass


def register():
    _unregister_existing()
    for cls in _classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.win_anim = bpy.props.PointerProperty(type=WinAnimProps)
    bpy.types.Scene.win_anim_tune = bpy.props.PointerProperty(type=WinAnimTune)
    bpy.types.Object.win_anim_enabled = bpy.props.BoolProperty(
        name="Animate", default=True, description="Build / apply the Win animations on this rig")


def unregister():
    try:
        if bpy.app.timers.is_registered(_live_tick):
            bpy.app.timers.unregister(_live_tick)
    except Exception:
        pass
    _LIVE["pending"].clear()
    if hasattr(bpy.types.Scene, "win_anim_tune"):
        del bpy.types.Scene.win_anim_tune
    if hasattr(bpy.types.Scene, "win_anim"):
        del bpy.types.Scene.win_anim
    if hasattr(bpy.types.Object, "win_anim_enabled"):
        del bpy.types.Object.win_anim_enabled
    for cls in reversed(_classes):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass


if __name__ == "__main__":
    register()
