bl_info = {
    "name": "Win Animations - Direct Object / Bone Animator (50 Variations)",
    "author": "Venkatesh Sanku",
    "version": (3, 4, 7),
    "blender": (5, 2, 0),
    "location": "View3D > Sidebar (N) > Win Anim",
    "description": "Direct object / bone animator with section retiming and non-destructive clip merging",
    "category": "Animation",
}

# Changes in 3.4.7 (V1-V50 builders / animation math unchanged)
#  - Renaming an object, armature, bone or the earlier action no longer breaks Restore or loses keys.
#  - A child applied while its parent is mid-animation (or hidden) now moves correctly.
#  - Edit detection is exact (no rounding) and versioned; records of 3.4.6 are migrated. Actions of
#    older versions that cannot be verified are kept as WA_Backup_<name>.
#  - TESTED with the Blender 5.2.4 LTS Python module.
#
# Changes in 3.4.6 (V1-V50 builders / animation math unchanged)
#  - Restore now notices every kind of edit (handles, handle / key types, easing, modifiers, extrapolation,
#    mute ...) and keeps such an action as WA_Edited_<name> instead of deleting it.
#  - Easing curves cut at a range edge (Elastic, Bounce, Circular ...) keep their shape between frames too.
#  - TESTED with the Blender 5.2.4 LTS Python module.
#
# Changes in 3.4.5 - range merge fixes (V1-V50 builders / animation math unchanged)
#  - Re-applying over an already applied range no longer fails with "Keyframe not in F-Curve".
#  - Motion outside the applied range is preserved (curve cut at the range edges, auto handles frozen).
#  - Quaternion-mode bones / objects (Blender's default for bones) no longer fail with
#    "'Quaternion' object has no attribute 'length'".
#  - Restore never deletes keys you added after Apply: an edited action is kept as WA_Edited_<name>.
#  - Preview uses Blender's preview range, so it no longer shortens the scene frame range; Stop gives it back.
#  - TESTED with the Blender 5.2.4 LTS Python module.
#
# Changes in 3.4.4 - Euler fallback initialization and AXIS_ANGLE rest-axis continuity.
# Changes in 3.4.2 - minor edge-case reliability fixes (V1-V50 builders / animation math unchanged)
#  - Partial Restore removes only the restored owner from shared clip records; remaining owners keep their clips.
#  - Preview ranges are filtered to the current Object / Pose Mode owners, with a legacy-record fallback.
#  - Quaternion sign continuity starts from the last pre-range quaternion sample.
#  - Native YXZ / other Euler orders and AXIS_ANGLE rotation modes remain native during Apply.
#  - Retired combined actions release the base name before it is normalized, avoiding routine .001 churn.
#
# Changes in 3.4.0 - section retiming + non-destructive mixed clips (V1-V50 builders unchanged)
#  - Entry / Idle / Exit can be applied independently from the current playhead.
#  - The Direct Engine remaps sampled F-Curve time; no variation builder or motion formula is edited.
#  - Each owner gets a combined action copy. Only target transform keys inside the applied range are replaced;
#    keyframes outside that interval and the prior action remain in the file.
#  - Repeated applications of different variations / sections merge into the same owner action.
#  - Target curves with modifiers or sampled data, and unsupported multi-layer / multi-strip Actions, are
#    rejected before writing because range-only preservation cannot be guaranteed for those structures.
#  - FPS and section lengths are included in the shared Settings dirty-state / reset controls; choosing a
#    variation never auto-applies a bake.
#  - The V45-V50 Tune panel is hidden; all 50 variations use the same global Settings controls.
#
# Changes in 3.3.1  - fixes, and tested on Blender 5.2.4 LTS
#  - The panel no longer crashes in Pose Mode when no bone is selected.
#  - Rollback: every record of something the write created now knows its action (channelbags were not removed);
#    restoring an in-place rebuild no longer creates an empty channelbag that was not there before.
#  - The selection is only examined when there is a message to show; a successful Clear removes the old
#    messages; Tune Paste no longer switches your "Live" setting off and on.
#  - Objects moving to another variation no longer leave their curves behind in the old variation's action;
#    Clear also removes the empty animation data block that Apply had made.
#  - TESTED on Blender 5.2.4 LTS (the official bpy module), and 5.3.1 / 5.0.1: all 50 variations, objects, bones,
#    hierarchies, rollback by failure injection, random operation sequences.
#
# Changes in 3.3.0  - reliability release (animation maths, timing, frames and workflow are unchanged)
#  DATA SAFETY
#  - One Apply is ONE transaction over every object and armature. All the animation is computed first (the scene
#    is not touched), then everything is written; any failure puts the whole scene back - all armatures,
#    actions, slots, curves, rest records, rotation modes, FPS, frame range, preview mode and markers.
#  - Bones: the armature's own action is copied with Blender's native copy (every curve, modifier - Noise, Cycles,
#    Generator, Limits, Stepped, Envelope ... -, group and slot exactly as it is) and only the selected bones'
#    curves are replaced. The original action is never touched; bones that are not selected keep their
#    animation exactly. There is one add-on action per armature, whichever variation you switch to.
#  - Old curves can no longer come back: Clear, then Apply on other bones used to bring the earlier curves back.
#  - Envelope modifiers: Blender's Python API cannot create Envelope control points safely (it corrupts memory and
#    crashes later - reproduced in Blender 5.0.1 and 5.3.1 without this add-on). They are only ever copied
#    natively. An operation that would have to recreate one (Clear on one bone of several whose own curve has
#    one, or rebuilding a curve you added one to) stops BEFORE changing anything and says so.
#  - Looking at an action never changes it (no layer, strip or channelbag is created while reading).
#  - Clear brings back Euler, quaternion and axis-angle values and the rotation mode exactly (Blender converts
#    the values whenever the mode changes).
#  ANIMATION
#  - Stepped keys (V10 Glitch Flicker) are written as CONSTANT keys again; before, values were blended between frames.
#  - Loop Energy 0 now freezes the loop in every variation (V10 flicker, V11 dip and the V25 / V26 / V31 master
#    breath ignored it). At the default 1.0 nothing changed.
#  RUNTIME
#  - Picking variations quickly applies once (debounced), the Apply button never bakes twice, and the timers of an
#    older copy of the script are cancelled when the script runs again (session token).
#  PANEL / CODE
#  - Notes and errors are only shown for the selection they belong to; the state of a build is parsed once;
#    34 definitions of the rig version that nothing reached were removed (found by a call-graph audit).
#  - TESTED on the Blender Python module 5.0.1 and 5.3.1.
#
# Changes in 3.2.0  - fixes from a code review (each one reproduced and tested in Blender first)
#  - PARENT + CHILD: if an object / bone and its parent are both selected, the child no longer moves twice.
#    Every selected item ends where it would without the parent (positions exact in all 50 variations,
#    objects and bones, also with rotated / scaled parents and rolled bones). While the parent squashes or
#    stretches, a child can show a slight skew that an object / bone cannot hold (shape exact in about
#    half of the variations). For exact shapes unparent them (Alt+P) or select only one of the two.
#  - NOTES under the status line instead of silent surprises: letters lying flat on the XY plane,
#    constraints, transform drivers, NLA tracks, connected bones (Blender locks their position, only
#    rotation / scale animate), bones that do not inherit rotation / scale, an armature in Rest Position,
#    children of a selected parent.
#  - ROLLBACK is stronger: every undo step is tried on its own (one failing step does not stop the rest),
#    an incomplete rollback is reported as "ROLLBACK INCOMPLETE (...)", the fake-user flag of the earlier
#    action is restored too, and copying another bone's curve can no longer be skipped silently.
#  - TESTED on the Blender Python module 5.0.1 and 5.3.1: 918 injected write failures (objects and bones, every
#    write step, three starting situations) all went back to the identical scene state.
#
# Changes in 3.1.0
#  - SIMPLER UI: one panel "Win Animations" = what is selected, variation (arrows / list), Apply, Clear,
#    Entry / Loop / Exit / All preview. Tune (only for V45-V50), Settings and Library are folded
#    sub-panels. Apply turns red ("Apply changes") when Settings / Tune values changed after the last apply.
#  - FIXED: Preview / Stop buttons raised an error (missing helper); running the script again now
#    cleans up the older copy completely (property groups were left registered); picking a variation with
#    nothing selected is silent; picking keeps the frame range while a section is being previewed and
#    otherwise sets 1-100; Pivot is part of the "Apply changes" detection.
#  - TESTED on the Blender Python module 5.0.1 and 5.3.1.
#
# Changes in 3.0.0  - DIRECT OBJECT / BONE ANIMATOR (no Create Rig, no GLOBAL_MASTER, no *_BONE names)
#  HOW IT WORKS
#  - Object Mode: select any objects (text letters, symbols, icons, meshes, empties, cameras ...) and
#    press Apply. Pose Mode: select any bones and press Apply. Nothing is created or parented.
#  - The items are read like a line of text: rows from top to bottom, every row left to right.
#    Row 1 / Row 2 accents (the old ROW roots) and the whole-group accents (the old GLOBAL_MASTER) are
#    calculated for you and baked into every object / bone - no helper objects or bones are added.
#  - Every variation (V1 - V50, Tune panel, Intensity, Stagger, Loop settings) is exactly the same
#    animation as before. Frames: Entry 1-30, Loop 31-85, Exit 86-100.
#  OBJECTS AND BONES
#  - Distances scale to the size of your objects (bones: their length) - Settings > Motion Size
#    multiplies on top. Spins / pops / squashes turn around the object's centre (Settings > Pivot).
#  - Works with parents, rotated objects, any rotation mode, rolled bones and rotated armatures:
#    the animation is solved in the parent space of the object / in the rest frame of the bone.
#    Look-alike limits: constraints, drivers and NLA tracks are not isolated (a note is shown).
#  - One action per variation: WA_<variation>, one slot per object (one slot per armature for bones).
#    Applying on other objects / bones adds to the same action, the others are left alone.
#  SAFETY
#  - Your pose / transform is the rest pose; Clear puts it back (and the action that was active
#    before). Pose Mode: bones that are not selected keep their existing animation.
#  - Writing is all-or-nothing: if anything fails half way, actions, slots, curves, rest records and
#    rotation modes are rolled back to exactly what they were.
#  - Clear acts only on the selected bones; the other bones keep their Win animation (or earlier animation).
#  - Anything that was animated before stays in the file (fake user switched on).
#  - Compared with the old rig animation: 44 of 50 variations match to 1e-6; V4 / V10 / V17 / V19 differ
#    slightly because the rig skewed letters (non-uniform group scale + letter rotation) and objects /
#    bones cannot hold a skew.
#  REMOVED: Create Rig / Delete Rig / Text presets / Build All / Verify (nothing to build in advance).
#
# ---- older history (rig version) ----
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

# Manual axis mapping. It is only used when "Auto-detect bone axes" is switched
# off in the panel (or when a bone's axes can not be worked out).
# Each value is the index of the bone-LOCAL axis: 0 = X, 1 = Y, 2 = Z.
AX_SIDE, AX_DEPTH, AX_UP = 0, 1, 2
ROT_PITCH, ROT_ROLL, ROT_YAW = 0, 1, 2

# Clip layout - identical for all variations
#   ENTRY  F_START      .. F_ENTRY_END   (1 .. 30)
#   LOOP   F_LOOP_START .. F_IDLE_END    (31 .. 85)   first and last frame = same pose
#   EXIT   F_EXIT_START .. F_END         (86 .. 100)  first frame = same pose as loop end
F_START, F_ENTRY_END = 1, 30
F_LOOP_START, F_IDLE_END = 31, 85
F_EXIT_START, F_END = 86, 100
HIDDEN = 0.001

LETTER_SIZE = 0.9
LETTER_CENTER = 0.5      # height of the middle of a letter above its bone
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


def in_expo(u):
    u = clamp01(u)
    return (2.0 ** (10.0 * u) - 1.0) / 1023.0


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


def _mv(a, v):
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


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


def _snap(vec, one=False):
    """Remove float noise (1e-17 ...) so rest poses are exactly 0 / 1."""
    base = 1.0 if one else 0.0
    return tuple((base if abs(c - base) < 1e-12 else c) + 0.0 for c in vec)


# Everything the builders "key" is collected here first and written to the
# Action in one go afterwards (see write_action).
TRACK = {}    # (bone name, property) -> {frame: ((x, y, z), style)}


def _record(bone_name, prop, frame, vec, style):
    TRACK.setdefault((bone_name, prop), {})[frame] = (vec, style)


def key(bone, frame, loc=None, rot=None, scl=None, style=SMOOTH):
    """The builders key logical world-axis vectors (side, depth, up); the engine turns them into
    object / bone channels afterwards."""
    frame = int(round(frame))
    if loc is not None:
        _record(bone.name, "location", frame, _snap(loc), style)
    if rot is not None:
        _record(bone.name, "rotation_euler", frame, _snap(rot), style)
    if scl is not None:
        _record(bone.name, "scale", frame, _snap(scl, True), style)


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


def alt(i):
    return -1.0 if i % 2 else 1.0


# ============================================================
# WORDS AND LETTER POSITIONS
# ============================================================

CTX = {"wx": {}, "wz": {}, "k": {}, "center": 0.0, "span": 0.0, "cz": 0.0,
       "gc": {}, "gspan": {}, "gpos": {}, "groups": [], "roots": [], "wroots": [],
       "rel": {}, "exag": 1.0, "stagger": 1.0, "loop_energy": 1.0, "loop_speed": 1.0, "tune": {}}


def side_by(b, dx_world):
    return dx_world * CTX["k"].get(b.name, 1.0)


def group_info(b, i, n):
    """(index of the letter inside its word, number of letters of that word)"""
    g = CTX["gpos"].get(b.name)
    return (g[1], g[2]) if g is not None else (i, n)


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
        if x <= 1e-9:
            return None, None, None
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
        return LOC(up=-0.045 * x * abs(t)), ROT(pitch=32.0 * x * t, roll=4.0 * x * t), None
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
            lambda f: (None, None, SCL(1.0 + 0.012 * X() * CTX.get("loop_energy", 1.0) * lwave(f, 1) * _env(f))))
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


# ============================================================
# DIRECT ENGINE
# No rig: the SELECTED OBJECTS (Object Mode) or the SELECTED POSE BONES (Pose Mode) are animated
# themselves. The 50 variations below are unchanged: they still key a "master", one "row root" per
# text row and one "letter" per item, in logical world axes (side / depth / up). Here those logical
# keys are turned into real object / bone channels:
#   1. the builders run on light stand-ins (Item) and their keys are collected as world-axis deltas
#   2. the keyed curves are sampled on every frame exactly like Blender plays them (F-Curve evaluate)
#   3. per frame:  world delta = master * row root * item   (rotations / scales happen around the
#      item's centre, master / row about the centre of the group / row)
#   4. the delta is moved into the local space of the object (its parent space) or of the bone
#      (its rest frame), so it also works with parents, rotated rests and rolled bones
#   5. baked keys go into an Action:  WA_<variation>,  one slot per object / armature
# ============================================================

import bisect
import hashlib
import functools
from mathutils import Matrix, Vector, Euler, Quaternion

WA_MARK = "win_anim_direct"     # custom property on every action made here
REST_KEY = "win_anim_rest"      # custom property: transform an object / bone had before the animation
PREV_KEY = "win_anim_prev"      # custom property: [action name, slot id] that was active before
PREV_REF = "win_anim_prev_ref"      # pointer to that earlier action
PREV_SLOT = "win_anim_prev_slot"
NAME_KEY = "win_anim_name"          # name at the last write, to follow renames
BONE_KEY = "win_anim_bone"
STATE_KEY = "win_anim_state"    # custom property: JSON {variation, settings, tune} of the last build
MASTER_NAME = "__WA_MASTER__"
ROOT_PREFIX = "__WA_ROW"
_PROPS = ("location", "rotation_euler", "scale")
_REST_VALUE = {"location": (0.0, 0.0, 0.0), "rotation_euler": (0.0, 0.0, 0.0), "scale": (1.0, 1.0, 1.0)}
FCURVE_PATH = re.compile(r'^pose\.bones\["(.+)"\]\.(location|rotation_euler|rotation_quaternion|rotation_axis_angle|scale)$')
ADDON_VERSION = ".".join(str(v) for v in bl_info["version"])
_NO_BOX = {'EMPTY', 'LIGHT', 'CAMERA', 'SPEAKER', 'LIGHT_PROBE', 'ARMATURE'}


class DirectError(RuntimeError):
    """Something the user can fix (nothing selected, wrong mode ...)."""


class Item:
    """What the builders see: only .name is used by them. Real items carry the rest frame."""
    __slots__ = ("name", "kind", "obj", "pb", "loc", "rot", "scl", "mode0", "euler0",
                 "Q", "B", "W", "center", "height", "stored", "flat")

    def __init__(self, name, kind="VIRTUAL", obj=None, pb=None):
        self.name, self.kind, self.obj, self.pb = name, kind, obj, pb
        self.loc, self.rot, self.scl = (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
        self.mode0, self.euler0 = 'XYZ', (0.0, 0.0, 0.0)
        self.Q = self.B = self.W = Matrix.Identity(4)
        self.center = Vector((0.0, 0.0, 0.0))
        self.height = LETTER_SIZE
        self.stored = None
        self.flat = False


# ---------- rest frame ----------

def _mat_list(m):
    return [float(m[r][c]) for r in range(4) for c in range(4)]


def _list_mat(v):
    v = [float(x) for x in v]
    return Matrix([v[0:4], v[4:8], v[8:12], v[12:16]])


def _current_euler(t):
    """XYZ Euler of an object / pose bone, whatever its rotation mode is."""
    mode = t.rotation_mode
    if mode == 'QUATERNION':
        return tuple(t.rotation_quaternion.to_euler('XYZ'))
    if mode == 'AXIS_ANGLE':
        a = t.rotation_axis_angle
        axis = Vector((a[1], a[2], a[3]))
        if axis.length < 1e-9:
            return (0.0, 0.0, 0.0)
        return tuple(Quaternion(axis, a[0]).to_euler('XYZ'))
    if mode == 'XYZ':
        return tuple(t.rotation_euler)
    return tuple(t.rotation_euler.to_matrix().to_euler('XYZ'))


def _is_ours(action):
    return action is not None and action.get(WA_MARK) is not None


def _owner_ours(owner):
    ad = owner.animation_data
    return ad is not None and _is_ours(ad.action)


def _stored_rest(owner, name=None):
    """The rest transform saved when the add-on animated this object / bone first. It is only
    trusted while the add-on's own action is still on the owner (so a manual edit after Clear
    is picked up as the new rest)."""
    if not _owner_ours(owner):
        return None
    d = owner.get(REST_KEY)
    if d is None:
        return None
    try:
        d = d.to_dict()
    except AttributeError:
        d = dict(d)
    return d if name is None else d.get(name)


def _rest_record(t, W, mode0, euler0):
    loc, rot, scl = tuple(t.location), _current_euler(t), tuple(t.scale)
    B = Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), Vector(scl))
    Q = W @ B.inverted_safe()
    return {"loc": list(loc), "rot": list(rot), "scl": list(scl), "Q": _mat_list(Q),
            "mode": mode0, "euler0": list(euler0),
            "quat0": list(t.rotation_quaternion), "aa0": list(t.rotation_axis_angle)}


def _fill_item(it, rec):
    it.loc, it.rot, it.scl = tuple(rec["loc"]), tuple(rec["rot"]), tuple(rec["scl"])
    it.mode0, it.euler0 = rec.get("mode", 'XYZ'), tuple(rec.get("euler0", rec["rot"]))
    it.Q = _list_mat(rec["Q"])
    it.B = Matrix.LocRotScale(Vector(it.loc), Euler(it.rot, 'XYZ'), Vector(it.scl))
    it.W = it.Q @ it.B
    it.stored = rec


def _object_bounds(obj, W):
    """-> (bbox centre, origin, height, lies_flat) in world space at the rest frame W.
    The animations stand things up along world Z (front view, X = left / right, Y = depth), so the
    height is the Z size. lies_flat: much thinner in Z than in X and Y (text lying on the XY plane)."""
    origin = W.translation.copy()
    pts = []
    try:
        if obj.type not in _NO_BOX:
            pts = [W @ Vector(c) for c in obj.bound_box]
    except Exception:
        pts = []
    if pts:
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        ext = hi - lo
        if max(ext) > 1e-9:
            flat = ext.z < 0.5 * ext.x and ext.z < 0.5 * ext.y
            return (lo + hi) * 0.5, origin, (ext.z if ext.z > 1e-9 else max(ext)), flat
    if obj.type == 'EMPTY':
        return origin, origin, max(1e-6, obj.empty_display_size * 2.0 * abs(W.to_scale().z)), False
    return origin, origin, LETTER_SIZE, False


def _rest_basis(t, rec):
    if rec is None:
        return Matrix.LocRotScale(Vector(t.location), Euler(_current_euler(t), 'XYZ'), Vector(t.scale))
    return Matrix.LocRotScale(Vector(rec["loc"]), Euler(rec["rot"], 'XYZ'), Vector(rec["scl"]))


def _bone_rest_pose(arm, pb):
    """Pose matrix of a bone with it and its parents at the rest they are animated around."""
    basis = _rest_basis(pb, _stored_rest(arm, pb.name))
    if pb.parent is None:
        return pb.bone.matrix_local @ basis
    return (_bone_rest_pose(arm, pb.parent) @ pb.parent.bone.matrix_local.inverted_safe()
            @ pb.bone.matrix_local @ basis)


def _animated_object(o):
    rec = _stored_rest(o)
    return rec is not None and "loc" in rec


def _parent_animated(o):
    p, child = o.parent, o
    while p is not None:
        if _animated_object(p):
            return True
        if child.parent_type == 'BONE' and p.type == 'ARMATURE':
            b = p.pose.bones.get(child.parent_bone)
            while b is not None:
                if _stored_rest(p, b.name) is not None:
                    return True
                b = b.parent
        p, child = p.parent, p
    return False


def _rest_world(o, basis=None):
    """World matrix of an object with every animated parent at rest (basis: its own local transform)."""
    if basis is None:
        basis = _rest_basis(o, _stored_rest(o) if _animated_object(o) else None)
    p = o.parent
    if p is None:
        return basis.copy()
    if o.parent_type == 'OBJECT':
        return _rest_world(p) @ o.matrix_parent_inverse @ basis
    if o.parent_type == 'BONE' and p.type == 'ARMATURE' and p.pose.bones.get(o.parent_bone) is not None:
        b = p.pose.bones[o.parent_bone]
        tip = Matrix.Translation((0.0, b.bone.length, 0.0))
        return _rest_world(p) @ _bone_rest_pose(p, b) @ tip @ o.matrix_parent_inverse @ basis
    return o.matrix_world @ _rest_basis(o, None).inverted_safe() @ basis      # vertex parents etc.


def make_object_item(obj, pivot_mode):
    it = Item(obj.name, "OBJ", obj=obj)
    rec = _stored_rest(obj)
    if rec is None:
        # a parent may be in the middle of its own section (even hidden): measure with it at rest
        W = (_rest_world(obj, _rest_basis(obj, None)) if _parent_animated(obj) else obj.matrix_world.copy())
        rec = _rest_record(obj, W, obj.rotation_mode, tuple(obj.rotation_euler))
    _fill_item(it, rec)
    centre, origin, height, it.flat = _object_bounds(obj, it.W)
    it.center = origin if pivot_mode == 'ORIGIN' else centre
    it.height = height
    return it


def make_bone_item(arm, pb, pivot_mode):
    it = Item(pb.name, "BONE", obj=arm, pb=pb)
    rec = _stored_rest(arm, pb.name)
    if rec is None:
        above, b = _animated_object(arm) or _parent_animated(arm), pb.parent
        while b is not None:
            above = above or _stored_rest(arm, b.name) is not None
            b = b.parent
        if above:
            space = (pb.bone.matrix_local if pb.parent is None else
                     _bone_rest_pose(arm, pb.parent) @ pb.parent.bone.matrix_local.inverted_safe()
                     @ pb.bone.matrix_local)
            W = _rest_world(arm) @ space @ _rest_basis(pb, None)
        else:
            W = arm.matrix_world @ pb.matrix
        rec = _rest_record(pb, W, pb.rotation_mode, tuple(pb.rotation_euler))
    _fill_item(it, rec)
    head = it.W.translation.copy()
    tail = it.W @ Vector((0.0, pb.bone.length, 0.0))
    it.center = (head + tail) * 0.5 if pivot_mode == 'CENTER' else head       # AUTO / ORIGIN: the joint
    it.height = max(1e-6, (tail - head).length)
    return it


def collect_jobs(context, props, objects=None, bones=None):
    """-> list of jobs {"kind": "OBJECTS"|"BONES", "owner": armature | None, "items": [Item]}.
    Object Mode: all selected objects form one job. Pose Mode: the selected bones, one job per armature.
    objects= / bones= are for scripts and tests; the panel uses the selection."""
    try:
        context.view_layer.update()
    except Exception:
        pass
    pivot = props.pivot_mode
    if bones is None and objects is None:
        mode = context.mode
        if mode == 'POSE':
            bones = list(context.selected_pose_bones or [])
            if not bones:
                raise DirectError("Select one or more bones in Pose Mode")
        elif mode == 'OBJECT':
            objects = list(context.selected_objects)
            if not objects:
                raise DirectError("Select one or more objects")
        else:
            raise DirectError("Switch to Object Mode or Pose Mode")
    jobs = []
    if bones is not None:
        by_arm = {}
        for pb in bones:
            by_arm.setdefault(pb.id_data, []).append(pb)
        for arm in sorted(by_arm, key=lambda a: a.name):
            items = [make_bone_item(arm, pb, pivot) for pb in by_arm[arm]]
            jobs.append({"kind": "BONES", "owner": arm, "items": items})
    else:
        items = [make_object_item(o, pivot) for o in objects]
        if items:
            jobs.append({"kind": "OBJECTS", "owner": None, "items": items})
    if not jobs:
        raise DirectError("Nothing selected")
    return jobs


def _group_rows(items):
    """Text rows by height (top row first), every row left -> right. Rows: items whose centres are
    closer in height than half of a typical item height."""
    hs = sorted(it.height for it in items)
    tol = max(0.5 * hs[len(hs) // 2], 1e-6)
    rows = []
    for it in sorted(items, key=lambda i: (-i.center.z, i.center.x, i.name)):
        if rows and abs(it.center.z - sum(i.center.z for i in rows[-1]) / len(rows[-1])) <= tol:
            rows[-1].append(it)
        else:
            rows.append([it])
    for r in rows:
        r.sort(key=lambda i: (i.center.x, i.name))
    return rows


def _auto_unit(job):
    hs = sorted(it.height for it in job["items"])
    med = hs[len(hs) // 2]
    return max(1e-6, med / (BONE_LENGTH if job["kind"] == "BONES" else LETTER_SIZE))


def prepare_context_direct(rows, roots, exag, stagger, loop_energy, loop_speed, tune_values, unit):
    """Same CTX the rig version filled from bones. Positions are in DESIGN units (world / unit), so a
    big or a tiny object moves in proportion to its own size."""
    CTX["wx"], CTX["wz"], CTX["k"], CTX["center"], CTX["span"], CTX["cz"] = {}, {}, {}, 0.0, 0.0, 0.0
    CTX["gc"], CTX["gspan"], CTX["gpos"], CTX["rel"] = {}, {}, {}, {}
    CTX["tune"] = dict(tune_values or {})
    CTX["exag"], CTX["stagger"] = float(exag), float(stagger)
    CTX["loop_energy"], CTX["loop_speed"] = float(loop_energy), max(0.25, float(loop_speed))
    CTX["groups"] = [(roots[gi], ls) for gi, ls in enumerate(rows)]
    CTX["wroots"] = list(roots)
    CTX["roots"] = [r for r in roots if r is not None]
    letters = [it for ls in rows for it in ls]
    for it in letters:
        CTX["wx"][it.name] = it.center.x / unit
        CTX["wz"][it.name] = it.center.z / unit
        CTX["k"][it.name] = 1.0
    xs, zs = list(CTX["wx"].values()), list(CTX["wz"].values())
    CTX["center"] = (min(xs) + max(xs)) / 2.0
    CTX["span"] = max(xs) - min(xs)
    CTX["cz"] = (min(zs) + max(zs)) / 2.0
    for it in letters:
        CTX["rel"][it.name] = (CTX["wx"][it.name] - CTX["center"], CTX["wz"][it.name] - CTX["cz"])
    for gi, ls in enumerate(rows):
        gx = [CTX["wx"][b.name] for b in ls]
        c, sp = (min(gx) + max(gx)) / 2.0, max(gx) - min(gx)
        for k, b in enumerate(ls):
            CTX["gc"][b.name], CTX["gspan"][b.name] = c, sp
            CTX["gpos"][b.name] = (gi, k, len(ls))


# ---------- sampling and composing ----------

def _evaluate_tracks(f0=F_START, f1=F_END, frame_map=None):
    """Sample the unchanged builder curves through Blender F-Curve evaluation.

    frame_map is [(output_frame, source_frame), ...].  Source time always remains in the
    original 1..100 builder space; only the destination frame positions / sampling density
    change.  This preserves the builders, easing, stepped keys and spring formulas.
    """
    if frame_map is None:
        frame_map = [(f, float(f)) for f in range(f0, f1 + 1)]
    else:
        frame_map = [(int(dst), float(src)) for dst, src in frame_map]
    output_frames = [dst for dst, _src in frame_map]
    esc = getattr(bpy.utils, "escape_identifier", None)
    for stale in [a for a in bpy.data.actions if a.name.startswith("__win_anim_eval__")]:
        bpy.data.actions.remove(stale)                      # left over from a crash
    act = bpy.data.actions.new("__win_anim_eval__")
    out = {}
    try:
        slot = act.slots.new(id_type='OBJECT', name="eval")
        layer = act.layers.new("Layer")
        strip = layer.strips.new(type='KEYFRAME')
        bag = strip.channelbag(slot, ensure=True)
        curves = {}
        for (name, prop), frames in TRACK.items():
            order = sorted(frames)
            cs = []
            for idx in range(3):
                # Keep the existing compression and style semantics exactly as before.
                pts = _compress([(f, frames[f][0][idx], frames[f][1]) for f in order])
                fc = _new_fcurve(bag, 'pose.bones["%s"].%s' % (esc(name) if esc else name, prop), idx, "eval")
                _fill_fcurve(fc, pts)
                cs.append(fc)
            curves[(name, prop)] = cs
        for name in sorted({n for n, _p in curves}):
            per = {}
            for dst, source in frame_map:
                vals = []
                for prop in _PROPS:
                    cs = curves.get((name, prop))
                    vals.append(tuple(float(c.evaluate(source)) for c in cs) if cs else _REST_VALUE[prop])
                per[dst] = tuple(vals)
            out[name] = per
    finally:
        try:
            bpy.data.actions.remove(act)
        except Exception:
            pass
    steps = {name: {f: [False, False] for f in output_frames} for name in out}
    for (name, prop), frames in TRACK.items():
        order = sorted(frames)
        pi = _PROPS.index(prop)
        for index, (dst, source) in enumerate(frame_map):
            i = bisect.bisect_right(order, source) - 1
            style = frames[order[i]][1] if i >= 0 else SMOOTH
            if index + 1 < len(frame_map):
                next_dst = frame_map[index + 1][0]
            else:
                next_dst = dst
            if any(abs(a - b) > 1e-9 for a, b in zip(out[name][dst][pi], out[name][next_dst][pi])):
                steps[name][dst][1 if style == STEP else 0] = True
    return out, steps


def _at_rest(smp):
    return (all(abs(v) < 1e-9 for v in smp[0]) and all(abs(v) < 1e-9 for v in smp[1])
            and all(abs(v - 1.0) < 1e-9 for v in smp[2]))


def _delta(smp, pivot, unit):
    """World-space matrix of one logical (loc, rot, scl) delta that turns / scales around `pivot`."""
    loc, rot, scl = smp
    t = Matrix.Translation(pivot + Vector(loc) * unit)
    r = Euler(rot, 'XYZ').to_matrix().to_4x4()
    s = Matrix.Diagonal((scl[0], scl[1], scl[2], 1.0))
    return t @ r @ s @ Matrix.Translation(-pivot)


def _world_deltas(it, row_root, master, samples, steps, unit, c_master, c_row, frames=None):
    """Per frame: (is_rest, world delta matrix, moves smoothly, moves in a STEP segment) of one item =
    master * row root * item, every one turning around its own pivot. is_rest frames carry no matrix."""
    sm, si = samples[master.name], samples[it.name]
    sr = samples[row_root.name] if row_root is not None else None
    names = [master.name, it.name] + ([row_root.name] if row_root is not None else [])
    foot = it.center - Vector((0.0, 0.0, PIVOT_H * unit))      # the builders turn things around "foot + PIVOT_H"
    out = []
    frame_list = list(frames) if frames is not None else list(range(F_START, F_END + 1))
    for f in frame_list:
        smooth = any(steps[n][f][0] for n in names)
        stepped = any(steps[n][f][1] for n in names)
        if _at_rest(sm[f]) and _at_rest(si[f]) and (sr is None or _at_rest(sr[f])):
            out.append((True, None, smooth, stepped))
            continue
        D = _delta(sm[f], c_master, unit)
        if sr is not None:
            D = D @ _delta(sr[f], c_row, unit)
        out.append((False, D @ _delta(si[f], foot, unit), smooth, stepped))
    return out


def _channels_for(it, deltas, anc_acts, anc_flags, frames=None):
    """Baked channel values of one item -> ({(prop, idx): [(frame, value, style)]}, actual world deltas, flags).
    anc_acts: the world deltas the nearest SELECTED parent really ends up with (None per frame = it does
    not move). A child follows its parent, so the frame it sits in moves with that delta; it is taken out
    again here, which makes every selected item move as if it had no parent (no double movement). The
    delta that is really reached (not the wanted one) is used, so a skew the parent cannot hold is
    not passed on to the child.
    style: STEP (written as a CONSTANT key) where the motion came from stepped keys only, else SMOOTH."""
    Qi_rest = it.Q
    Wi_inv = it.W.inverted_safe()
    out = {(p, k): [] for p in _PROPS for k in range(3)}
    acts, flags = [], []
    prev = Euler(it.rot, 'XYZ')
    frame_list = list(frames) if frames is not None else list(range(F_START, F_END + 1))
    for n, f in enumerate(frame_list):
        rest_i, D, smooth, stepped = deltas[n]
        if anc_flags is not None:
            smooth, stepped = smooth or anc_flags[n][0], stepped or anc_flags[n][1]
        flags.append((smooth, stepped))
        Da = anc_acts[n] if anc_acts is not None else None
        if rest_i and Da is None:
            loc, rot, scl = it.loc, it.rot, it.scl
            prev = Euler(rot, 'XYZ')
            acts.append(None)
        else:
            Qa = Da @ Qi_rest if Da is not None else Qi_rest
            lv, q, sv = (Qa.inverted_safe() @ (D if D is not None else Matrix.Identity(4)) @ it.W).decompose()
            prev = q.to_euler('XYZ', prev)
            loc, rot, scl = tuple(lv), tuple(prev), tuple(sv)
            real = Qa @ Matrix.LocRotScale(lv, prev, sv)          # where the item really ends up
            acts.append(real @ Wi_inv)
        style = STEP if (stepped and not smooth) else SMOOTH
        for p, vals in zip(_PROPS, (loc, rot, scl)):
            for k in range(3):
                out[(p, k)].append((f, float(vals[k]), style))
    return out, acts, flags


def _nearest_selected_parent(job):
    """{item name: the nearest selected ancestor Item or None}. Unselected parents in between are
    skipped (they follow the selected ancestor rigidly)."""
    items = job["items"]
    anc = {}
    if job["kind"] == "BONES":
        by_name = {it.name: it for it in items}
        for it in items:
            p = it.pb.parent
            while p is not None and p.name not in by_name:
                p = p.parent
            anc[it.name] = by_name[p.name] if p is not None else None
    else:
        by_ptr = {it.obj.as_pointer(): it for it in items}
        for it in items:
            p = it.obj.parent
            while p is not None and p.as_pointer() not in by_ptr:
                p = p.parent
            anc[it.name] = by_ptr[p.as_pointer()] if p is not None else None
    return anc


def _check_borders(name, chans):
    """The four original builder clip borders have to be one and the same pose."""
    for key_, pts in chans.items():
        vals = [v for f, v, _s in pts if f in _BORDER_SET]
        if vals and max(vals) - min(vals) > 1e-6:
            raise RuntimeError("%s %s[%d] is not at rest on frames %d / %d / %d / %d"
                               % ((name,) + key_[:1] + key_[1:] + _BORDER_FRAMES))


def _check_equal_frames(name, chans, frame_a, frame_b):
    """Check that two remapped section borders still carry the same baked pose."""
    for key_, pts in chans.items():
        values = {f: value for f, value, _style in pts}
        if frame_a in values and frame_b in values and abs(values[frame_a] - values[frame_b]) > 1e-6:
            raise RuntimeError("%s %s[%d] has a discontinuity at the remapped section border"
                               % ((name,) + key_[:1] + key_[1:]))


def compute_job(job, vi, settings, tune_values, frame_map=None, border_pairs=()):
    """Run unchanged variation vi on a job -> {item name: channels} at mapped destination frames."""
    vname, builder = VARIATIONS[vi - 1]
    items = job["items"]
    rows = _group_rows(items)
    unit = _auto_unit(job) * settings["motion_size"]
    roots = []
    for gi, ls in enumerate(rows):
        r = Item("%s%d__" % (ROOT_PREFIX, gi + 1))
        xs = [i.center.x for i in ls]
        r.center = Vector(((min(xs) + max(xs)) * 0.5, sum(i.center.y for i in ls) / len(ls),
                           sum(i.center.z for i in ls) / len(ls)))
        roots.append(r)
    master = Item(MASTER_NAME)
    # master pivot = middle of the whole group: centre in x, average depth, average of the row heights
    c_master = Vector(((min(i.center.x for i in items) + max(i.center.x for i in items)) * 0.5,
                       sum(i.center.y for i in items) / len(items),
                       sum(r.center.z for r in roots) / len(roots)))
    letters = [it for ls in rows for it in ls]
    prepare_context_direct(rows, roots, settings["intensity"], settings["stagger"], settings["loop_energy"],
                           settings["loop_speed"], tune_values, unit)
    if frame_map is None:
        frame_map = [(f, float(f)) for f in range(F_START, F_END + 1)]
    frames = [int(dst) for dst, _source in frame_map]
    try:
        TRACK.clear()
        builder(master, letters)
        ensure_boundaries([master] + roots + letters)
        samples, steps = _evaluate_tracks(frame_map=frame_map)
    finally:
        TRACK.clear()
    delta = {}
    for gi, ls in enumerate(rows):
        for it in ls:
            delta[it.name] = _world_deltas(it, roots[gi], master, samples, steps, unit,
                                           c_master, roots[gi].center, frames)
    anc = _nearest_selected_parent(job)

    def depth(it):
        n, a = 0, anc[it.name]
        while a is not None:
            n, a = n + 1, anc[a.name]
        return n
    result, acts, flags = {}, {}, {}
    for it in sorted(letters, key=depth):                      # parents first
        a = anc[it.name]
        chans, acts[it.name], flags[it.name] = _channels_for(
            it, delta[it.name], acts[a.name] if a is not None else None,
            flags[a.name] if a is not None else None, frames)
        if frame_map == [(f, float(f)) for f in range(F_START, F_END + 1)]:
            _check_borders(it.name, chans)
        for fa, fb in border_pairs:
            _check_equal_frames(it.name, chans, fa, fb)
        result[it.name] = chans
    return result


# ---------- notes: things that make the result differ from what is wanted ----------

LAST_NOTES = []          # short lines the panel shows after an Apply


_TRANSFORM_PROPS = ("location", "rotation_euler", "rotation_quaternion", "rotation_axis_angle", "scale")


def _driven_object(ad):
    """True if an object has a driver on a transform channel."""
    return ad is not None and any(fc.data_path in _TRANSFORM_PROPS for fc in ad.drivers)


def _driven_bone(ad, name):
    """True if a pose bone has a driver on a transform channel."""
    if ad is None:
        return False
    esc = getattr(bpy.utils, "escape_identifier", None)
    base = 'pose.bones["%s"].' % (esc(name) if esc else name)
    return any(fc.data_path.startswith(base) and fc.data_path[len(base):] in _TRANSFORM_PROPS for fc in ad.drivers)


def collect_notes(jobs):
    """What the Win animation cannot do for the current selection, in short lines."""
    n = {"flat": 0, "con": 0, "drv": 0, "nla": 0, "conn": 0, "inh": 0, "kids": 0, "all": 0}
    rest_pose = set()
    for job in jobs:
        owner = job["owner"]
        anc = _nearest_selected_parent(job)
        for it in job["items"]:
            n["all"] += 1
            ad = it.obj.animation_data
            if anc[it.name] is not None:
                n["kids"] += 1
            if it.kind == "OBJ":
                n["flat"] += 1 if it.flat else 0
                n["con"] += 1 if len(it.obj.constraints) else 0
                n["drv"] += 1 if _driven_object(ad) else 0
            else:
                pb = it.pb
                n["con"] += 1 if len(pb.constraints) else 0
                n["drv"] += 1 if _driven_bone(ad, pb.name) else 0
                n["conn"] += 1 if (pb.bone.use_connect and pb.parent is not None) else 0
                n["inh"] += 1 if (not pb.bone.use_inherit_rotation or pb.bone.inherit_scale != 'FULL') else 0
                if owner.data.pose_position == 'REST':
                    rest_pose.add(owner.name)
            n["nla"] += 1 if (ad is not None and len(ad.nla_tracks)) else 0
    out = []

    def plural(k, one, many):
        return (one if k == 1 else many) % k
    if rest_pose:
        out.append("Armature is in Rest Position - switch it to Pose Position")
    if n["flat"] * 2 >= n["all"] and n["flat"]:
        out.append(plural(n["flat"], "%d object lies flat - stand it up (rotate X 90°)",
                          "%d objects lie flat - stand them up (rotate X 90°)"))
    if n["kids"]:
        out.append(plural(n["kids"], "%d child follows a selected parent: squash / stretch can skew it slightly",
                          "%d children follow a selected parent: squash / stretch can skew them slightly"))
    if n["conn"]:
        out.append(plural(n["conn"], "%d connected bone cannot move (only rotate / scale)",
                          "%d connected bones cannot move (only rotate / scale)"))
    if n["inh"]:
        out.append(plural(n["inh"], "%d bone does not inherit rotation / scale from its parent",
                          "%d bones do not inherit rotation / scale from their parent"))
    if n["con"]:
        out.append(plural(n["con"], "%d item has constraints - the result can differ",
                          "%d items have constraints - the result can differ"))
    if n["drv"]:
        out.append(plural(n["drv"], "%d item has a transform driver - the driver wins",
                          "%d items have transform drivers - the drivers win"))
    if n["nla"]:
        out.append(plural(n["nla"], "%d item has NLA tracks", "%d items have NLA tracks"))
    return out


# ---------- what an F-Curve carries (copied completely and checked after every copy) ----------

_FC_FLAGS = ("extrapolation", "mute", "lock", "hide", "auto_smoothing", "color_mode")
_KP_TEXT = ("interpolation", "easing", "handle_left_type", "handle_right_type", "type")
_KP_NUM = ("amplitude", "back", "period")
_FREE_HANDLES = ("FREE", "ALIGNED")
_MOD_SKIP = {"rna_type", "active", "show_expanded", "is_valid", "select"}      # state of the editor, not of the curve


def _plain(v):
    """Blender vectors / arrays -> plain tuples, flag sets -> frozensets (so records compare and keep their value)."""
    if v is None or isinstance(v, (str, bytes, bool, int, float)):
        return v
    if isinstance(v, (set, frozenset)):
        return frozenset(v)
    try:
        return tuple(_plain(x) for x in v)
    except TypeError:
        return v


def _same(a, b):
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        try:
            return abs(float(a) - float(b)) <= 1e-5 * max(1.0, abs(float(a)), abs(float(b)))
        except (TypeError, ValueError):
            return a == b
    return a == b


def _rna_values(struct):
    """Every writable plain value of an RNA struct (a modifier): numbers, flags, enums, arrays."""
    out = {}
    for p in struct.bl_rna.properties:
        ident = p.identifier
        if ident in _MOD_SKIP or p.is_readonly or p.type in {'POINTER', 'COLLECTION'}:
            continue
        out[ident] = _plain(getattr(struct, ident))
    return out


def _assign_values(struct, values):
    """Write stored values back. Several rounds, because some properties limit each other (poly_order and
    coefficients, frame_start and frame_end). -> the names that would not stick (empty = all restored)."""
    todo = dict(values)
    for _round in range(4):
        bad = {}
        for k, v in todo.items():
            try:
                if _same(_plain(getattr(struct, k)), v):
                    continue
                setattr(struct, k, set(v) if isinstance(v, frozenset) else v)
                if not _same(_plain(getattr(struct, k)), v):
                    bad[k] = v
            except Exception:
                bad[k] = v
        if not bad:
            return []
        todo = bad
    return sorted(todo)


def _mod_record(m):
    rec = {"type": m.type, "values": _rna_values(m)}
    if m.type == 'ENVELOPE':
        rec["points"] = [(cp.frame, cp.min, cp.max) for cp in m.control_points]
    return rec


def _kp_record(kp):
    rec = {"co": tuple(kp.co), "hl": tuple(kp.handle_left), "hr": tuple(kp.handle_right)}
    for k in _KP_TEXT + _KP_NUM:
        rec[k] = getattr(kp, k)
    return rec


def _fc_record(fc):
    """Everything an F-Curve carries: keyframes (handles, easing, type, amplitude ...), extrapolation, mute,
    lock, smoothing, colour, group and every modifier (Noise, Cycles, Generator, Envelope, Limits ...)."""
    return {"path": fc.data_path, "index": fc.array_index, "group": fc.group.name if fc.group else "",
            "flags": {k: getattr(fc, k) for k in _FC_FLAGS}, "color": tuple(fc.color),
            "points": [_kp_record(kp) for kp in fc.keyframe_points],
            "mods": [_mod_record(m) for m in fc.modifiers]}


def _record_diff(a, b):
    """'' when two curve records are the same, otherwise what differs."""
    for k in ("path", "index", "group"):
        if a[k] != b[k]:
            return "%s: %r / %r" % (k, a[k], b[k])
    for k, v in a["flags"].items():
        if b["flags"].get(k) != v:
            return k
    if a["flags"].get("color_mode") == 'CUSTOM' and not _same(a["color"], b["color"]):
        return "colour"
    if len(a["points"]) != len(b["points"]):
        return "number of keyframes"
    for i, (p, q) in enumerate(zip(a["points"], b["points"])):
        for k in _KP_TEXT:
            if p[k] != q[k]:
                return "keyframe %d %s" % (i, k)
        for k in ("co",) + _KP_NUM:
            if not _same(p[k], q[k]):
                return "keyframe %d %s" % (i, k)
        for side, kind in (("hl", "handle_left_type"), ("hr", "handle_right_type")):
            if p[kind] in _FREE_HANDLES and not _same(p[side], q[side]):
                return "keyframe %d %s" % (i, side)
    if len(a["mods"]) != len(b["mods"]):
        return "number of modifiers"
    for i, (m, n) in enumerate(zip(a["mods"], b["mods"])):
        if m["type"] != n["type"]:
            return "modifier %d type" % i
        for k, v in m["values"].items():
            if not _same(v, n["values"].get(k)):
                return "modifier %d (%s) %s" % (i, m["type"], k)
        if not _same(tuple(map(tuple, m.get("points", ()))), tuple(map(tuple, n.get("points", ())))):
            return "modifier %d control points" % i
    return ""


def _unsafe_records(recs):
    """Curves Blender's Python API cannot recreate safely: an Envelope modifier with control points
    (FModifierEnvelope.control_points.add() corrupts memory in Blender 5.0 / 5.3 and crashes later).
    Curves are never rebuilt from a record when they have one; they are copied natively or not touched."""
    return [r["path"] + "[%d]" % r["index"] for r in recs
            if any(m["type"] == 'ENVELOPE' and m.get("points") for m in r["mods"])]


def _refuse_unsafe(recs, what):
    bad = _unsafe_records(recs)
    if bad:
        raise RuntimeError("%s: %s has an Envelope modifier with control points, which Blender cannot copy "
                           "safely from a script. Nothing was changed." % (what, ", ".join(bad[:3])))


def _paste_modifier(fc, rec):
    if rec["type"] == 'ENVELOPE' and rec.get("points"):
        raise RuntimeError("an Envelope modifier with control points cannot be recreated safely")
    m = fc.modifiers.new(rec["type"])
    bad = _assign_values(m, rec["values"])
    if bad:
        raise RuntimeError("modifier %s: %s could not be restored" % (rec["type"], ", ".join(bad)))


def _paste_fcurve(bag, rec):
    """Create the F-Curve described by a record - keyframes, flags, modifiers - and prove that it came out
    the same. A curve that cannot be copied exactly stops the whole write (and rolls it back)."""
    fc = _new_fcurve(bag, rec["path"], rec["index"], rec["group"])
    pts = rec["points"]
    if pts:
        fc.keyframe_points.add(len(pts))
        for kp, r in zip(fc.keyframe_points, pts):
            kp.co = r["co"]
            for k in ("interpolation", "easing", "type", "amplitude", "back", "period"):
                setattr(kp, k, r[k])
            kp.handle_left_type, kp.handle_right_type = r["handle_left_type"], r["handle_right_type"]
            kp.handle_left, kp.handle_right = r["hl"], r["hr"]
    for k, v in rec["flags"].items():
        setattr(fc, k, v)
    if rec["flags"].get("color_mode") == 'CUSTOM':
        fc.color = rec["color"]
    for m in rec["mods"]:
        _paste_modifier(fc, m)
    fc.update()
    why = _record_diff(rec, _fc_record(fc))
    if why:
        raise RuntimeError("curve %s[%d] was not copied exactly (%s)" % (rec["path"], rec["index"], why))
    return fc


def _paste_fcurves(bag, snap):
    for rec in snap:
        _paste_fcurve(bag, rec)


# ---------- actions, slots, channelbags: reading never changes anything ----------

def _find_bag(action, slot):
    """The channelbag of a slot, or None. Read only: no layer, strip or channelbag is created."""
    if action is None or slot is None:
        return None
    for layer in action.layers:
        for strip in layer.strips:
            if strip.type == 'KEYFRAME':
                bag = strip.channelbag(slot)
                if bag is not None:
                    return bag
    return None


def _existing_wa_action(vname, owner=None):
    """The add-on's action of a variation: the shared one (objects: one slot per object), or - with
    owner - the one of that armature (bones: a native copy of the armature's own action + the Win curves)."""
    for act in bpy.data.actions:
        if (act.get(WA_MARK) is not None and act.get("win_anim_variation") == vname
                and act.get("win_anim_owner") == owner):
            return act
    return None


def _mark_action(act, vname, owner):
    act[WA_MARK] = ADDON_VERSION
    act["win_anim_variation"] = vname
    if owner is not None:
        act["win_anim_owner"] = owner
    elif "win_anim_owner" in act.keys():
        del act["win_anim_owner"]
    act.use_fake_user = True


def _find_wa_action(vname, tx=None, owner=None):
    act = _existing_wa_action(vname, owner)
    if act is not None:
        return act
    act = bpy.data.actions.new("WA_" + vname)
    if tx is not None:
        tx.log("action", act)
    _mark_action(act, vname, owner)
    return act


def _copy_action(src, vname, owner, tx=None):
    """A native copy of an action - every curve, modifier, group and slot exactly as it is - for this armature."""
    act = src.copy()
    if tx is not None:
        tx.log("action", act)
    act.name = "WA_" + vname
    _mark_action(act, vname, owner)
    return act


def _retire_action(act):
    """Remove one of the add-on's own actions when nothing uses it any more (only its fake user is left)."""
    try:
        if act is not None and _is_ours(act) and act.users <= 1:
            bpy.data.actions.remove(act)
    except Exception as err:
        print("[Win Anim] could not remove an unused action:", err)


def _normalize_combined_action_names(tx):
    """Restore stable WA_Combined_<owner> names after replaced copies have been retired."""
    for owner, _had_ad, _old_action, _slot_id, _keys, _fake in tx.owners:
        ad = owner.animation_data
        action = ad.action if ad is not None else None
        if not _is_combined_action(action, owner):
            continue
        wanted = "WA_Combined_" + owner.name
        if action.name != wanted and bpy.data.actions.get(wanted) is None:
            action.name = wanted


def _slot_of(action, owner, tx=None):
    ident = "OB" + owner.name
    for s in action.slots:
        if s.identifier == ident:
            return s
    s = action.slots.new(id_type='OBJECT', name=owner.name)
    if tx is not None:
        tx.log("slot", action, s.identifier)
    return s


def _bag_of(action, slot, tx=None):
    """The channelbag of a slot; created (with its layer and strip) when it is missing - write side only."""
    if len(action.layers):
        layer = action.layers[0]
    else:
        layer = action.layers.new("Layer")
        if tx is not None:
            tx.log("layer", action, layer)
    if len(layer.strips):
        strip = layer.strips[0]
    else:
        strip = layer.strips.new(type='KEYFRAME')
        if tx is not None:
            tx.log("strip", action, layer, strip)
    bag = strip.channelbag(slot)
    if bag is None:
        bag = strip.channelbag(slot, ensure=True)
        if tx is not None:
            tx.log("bag", action, strip, slot.identifier)
    return bag


def _clear_bag(bag, pred=None):
    for fc in list(bag.fcurves):
        if pred is None or pred(fc):
            bag.fcurves.remove(fc)


def _owner_keys(o):
    out = {}
    for k in (REST_KEY, PREV_KEY, STATE_KEY, PREV_REF, PREV_SLOT, NAME_KEY):
        v = o.get(k)
        if v is None or isinstance(v, (str, int, bpy.types.ID)):
            out[k] = v
        else:
            try:
                out[k] = v.to_dict()
            except AttributeError:
                out[k] = list(v)
    return out


_MARKERS = (("ENTRY", F_START), ("LOOP", F_LOOP_START), ("EXIT", F_EXIT_START))


def _scene_state(scene):
    props = getattr(scene, "win_anim", None)
    return {"fs": scene.frame_start, "fe": scene.frame_end, "fc": scene.frame_current,
            "fps": scene.render.fps, "fpsb": scene.render.fps_base,
            "preview": props.preview if props is not None else None,
            "clips": scene.get("win_anim_clips", None),
            "markers": [(m.name, m.frame) for m in scene.timeline_markers]}


def _scene_restore(scene, st):
    scene.frame_start, scene.frame_end = st["fs"], st["fe"]
    scene.render.fps, scene.render.fps_base = st["fps"], st["fpsb"]
    props = getattr(scene, "win_anim", None)
    if props is not None and st["preview"] is not None:
        props.preview = st["preview"]
    if st.get("clips") is None:
        if "win_anim_clips" in scene.keys():
            del scene["win_anim_clips"]
    else:
        scene["win_anim_clips"] = st["clips"]
    have = {(m.name, m.frame) for m in scene.timeline_markers}
    for m in list(scene.timeline_markers):
        if (m.name, m.frame) not in set(st["markers"]):
            scene.timeline_markers.remove(m)
    for name, frame in st["markers"]:
        if (name, frame) not in have:
            scene.timeline_markers.new(name, frame=frame)
    scene.frame_current = st["fc"]


def _scene_clip_ranges(scene):
    try:
        data = json.loads(str(scene.get("win_anim_clips", "[]")))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _ensure_scene(scene, fps, new_ranges=(), variation=0, owners=()):
    """Record clip ranges, expand the timeline, and keep the three section markers current."""
    scene.render.fps = fps
    scene.render.fps_base = 1.0
    records = _scene_clip_ranges(scene)
    for r in new_ranges:
        item = dict(r)
        item["variation"] = int(variation)
        item["owners"] = sorted(set(str(name) for name in owners))
        records.append(item)
    records = records[-500:]       # prevent unbounded scene custom-property growth
    scene["win_anim_clips"] = json.dumps(records, sort_keys=True)
    if records:
        scene.frame_start = min(int(scene.frame_start), min(int(r["start"]) for r in records))
        scene.frame_end = max(int(scene.frame_end), max(int(r["end"]) for r in records))
    marker_names = {"ENTRY": "WA_ENTRY", "IDLE": "WA_IDLE", "EXIT": "WA_EXIT"}
    for section, marker_name in marker_names.items():
        latest = next((r for r in reversed(records) if r.get("section") == section), None)
        if latest is None:
            continue
        marker = next((m for m in scene.timeline_markers if m.name == marker_name), None)
        if marker is None:
            scene.timeline_markers.new(marker_name, frame=int(latest["start"]))
        else:
            marker.frame = int(latest["start"])


def _remove_owner_scene_clips(scene, owner_names):
    """Remove restored owners from shared clip records; keep records for every remaining owner."""
    owner_names = set(str(name) for name in owner_names)
    if not owner_names:
        return
    kept = []
    for record in _scene_clip_ranges(scene):
        owners = record.get("owners")
        if not owners:
            # Older releases did not tag clip records. Preserve unknown ownership rather than
            # accidentally deleting another object's timeline information.
            kept.append(record)
            continue
        remaining = sorted(set(str(name) for name in owners) - owner_names)
        if remaining:
            item = dict(record)
            item["owners"] = remaining
            kept.append(item)
    if kept:
        scene["win_anim_clips"] = json.dumps(kept[-500:], sort_keys=True)
    elif "win_anim_clips" in scene.keys():
        del scene["win_anim_clips"]
    marker_names = {"ENTRY": "WA_ENTRY", "IDLE": "WA_IDLE", "EXIT": "WA_EXIT"}
    for section, marker_name in marker_names.items():
        latest = next((r for r in reversed(kept) if r.get("section") == section), None)
        marker = next((m for m in scene.timeline_markers if m.name == marker_name), None)
        if latest is None:
            if marker is not None:
                scene.timeline_markers.remove(marker)
        elif marker is None:
            scene.timeline_markers.new(marker_name, frame=int(latest["start"]))
        else:
            marker.frame = int(latest["start"])


# ---------- the transaction: one Apply = all or nothing ----------

def _transform_state(t):
    return (t, t.rotation_mode, tuple(t.rotation_euler), tuple(t.rotation_quaternion),
            tuple(t.rotation_axis_angle), tuple(t.location), tuple(t.scale))


class _Tx:
    """Phase 2 of an Apply, after ALL the animation has been computed (phase 1 touches no scene data).
    Everything the write can change is saved first: assignments, custom properties, the curves that will be
    replaced in place, transforms, rotation modes and the scene settings. If anything fails, all of it is
    put back and whatever the transaction itself created (action, slot, layer, strip, channelbag) is
    removed. Data that existed before is never removed. After a successful write the add-on's own
    actions that were replaced are retired (removed when nothing uses them any more)."""

    def __init__(self, scene, jobs, vi):
        self.scene, self.vname = scene, VARIATIONS[vi - 1][0]
        self.created = []
        self.retire = []
        self.retire_slots = []
        self.owners, self.transforms = [], []
        # Kept as empty compatibility fields for rollback of legacy transaction records.
        self.shared0, self.slots0, self.bags0, self.inplace = None, {}, {}, {}
        self.scene0 = _scene_state(scene)
        seen = set()
        for job in jobs:
            owners = [job["owner"]] if job["kind"] == "BONES" else [it.obj for it in job["items"]]
            for owner in owners:
                if owner.as_pointer() in seen:
                    continue
                seen.add(owner.as_pointer())
                ad = owner.animation_data
                cur = ad.action if ad is not None else None
                slot = getattr(ad, "action_slot", None) if ad is not None else None
                self.owners.append((owner, ad is not None, cur, slot.identifier if slot is not None else None,
                                    _owner_keys(owner), cur.use_fake_user if cur is not None else None))
            for it in job["items"]:
                self.transforms.append(_transform_state(it.obj if it.kind == "OBJ" else it.pb))

    def log(self, kind, *what):
        self.created.append((kind,) + what)

    def rollback(self):
        """-> list of the steps that could not be undone (empty = everything is back). Every step is tried
        on its own, so one failing step does not stop the others."""
        failures = []

        def step(label, fn):
            try:
                fn()
            except Exception as err:
                traceback.print_exc()
                failures.append("%s: %s" % (label, err))

        def restore_owner(o, had_ad, action, slot_id):
            ad = o.animation_data
            if ad is None:
                return
            ad.action = action
            if action is not None and slot_id:
                for s in action.slots:
                    if s.identifier == slot_id:
                        ad.action_slot = s
                        break
            if not had_ad and action is None:
                o.animation_data_clear()

        def restore_keys(o, keys):
            for k, v in keys.items():
                if v is None:
                    if k in o.keys():
                        del o[k]
                else:
                    o[k] = v

        def restore_fake(action, flag):
            if action is not None and flag is not None:
                action.use_fake_user = flag

        for o, had_ad, action, slot_id, keys, fake in self.owners:
            step("assignment of %s" % o.name, lambda o=o, h=had_ad, a=action, s=slot_id: restore_owner(o, h, a, s))
            step("custom properties of %s" % o.name, lambda o=o, k=keys: restore_keys(o, k))
            step("fake user of the action of %s" % o.name, lambda a=action, f=fake: restore_fake(a, f))

        for name, (act, slot_id, names, recs, had_bag) in self.inplace.items():
            def restore_inplace(act=act, slot_id=slot_id, names=names, recs=recs, had_bag=had_bag):
                for s in act.slots:
                    if s.identifier == slot_id:
                        bag = _find_bag(act, s)
                        if bag is None:
                            if not had_bag:
                                continue                   # there was none before: restoring must not create one
                            bag = _bag_of(act, s)
                        _clear_bag(bag, lambda fc: _of_bones(fc, names))
                        _paste_fcurves(bag, recs)
            step("curves of %s" % name, restore_inplace)

        act0 = self.shared0
        if act0 is not None:
            for o, _h, _a, _s, _k, _f in self.owners:
                def restore_slot(o=o):
                    for s in list(act0.slots):
                        if s.identifier != "OB" + o.name or o.name not in self.slots0:
                            continue                                  # created here: removed below
                        bag = _find_bag(act0, s)
                        recs = self.bags0.get(o.name)
                        if recs is None:
                            if bag is not None:
                                _clear_bag(bag)
                            continue
                        if bag is None:
                            bag = _bag_of(act0, s)
                        _clear_bag(bag)
                        _paste_fcurves(bag, recs)
                step("curves of %s" % o.name, restore_slot)
        # Undo what this transaction created, newest first: channelbag, strip, layer, slot of an action that
        # existed before. An action created by the transaction is simply removed at the end, with all it holds.
        created_actions = [e[1] for e in self.created if e[0] == "action"]

        def made_here(action):
            return any(action == a for a in created_actions)

        for entry in reversed(self.created):
            kind, action = entry[0], entry[1]
            if kind == "action" or made_here(action):
                continue
            if kind == "bag":
                def drop_bag(action=action, strip=entry[2], ident=entry[3]):
                    for s in list(action.slots):
                        if s.identifier == ident:
                            bag = strip.channelbag(s)
                            if bag is not None:
                                strip.channelbags.remove(bag)
                step("new channelbag %s" % entry[3], drop_bag)
            elif kind == "strip":
                step("new strip", lambda layer=entry[2], strip=entry[3]: layer.strips.remove(strip))
            elif kind == "layer":
                step("new layer", lambda action=action, layer=entry[2]: action.layers.remove(layer))
            elif kind == "slot":
                def drop_slot(action=action, ident=entry[2]):
                    for s in list(action.slots):
                        if s.identifier == ident:
                            bag = _find_bag(action, s)
                            if bag is not None:
                                _clear_bag(bag)
                            action.slots.remove(s)
                step("new slot %s" % entry[2], drop_slot)
        for act in created_actions:
            step("new action", lambda act=act: bpy.data.actions.remove(act))
        for t, mode, eul, quat, aa, loc, scl in self.transforms:
            def restore_rot(t=t, mode=mode, eul=eul, quat=quat, aa=aa, loc=loc, scl=scl):
                t.rotation_mode = mode                     # Blender converts the values here ...
                t.rotation_euler, t.rotation_quaternion, t.rotation_axis_angle = eul, quat, aa      # ... so write them back
                t.location, t.scale = loc, scl
            step("transform of %s" % t.name, restore_rot)
        step("scene settings", lambda: _scene_restore(self.scene, self.scene0))
        return failures


def _of_bones(fc, names):
    """True for the transform curves of the bones whose (escaped) names are in `names`."""
    m = FCURVE_PATH.match(fc.data_path)
    return bool(m) and m.group(1) in names


def _is_in_place(cur, vname, arm):
    """The armature already has this add-on's action of this variation: it is rewritten in place."""
    return (cur is not None and _is_ours(cur) and cur.get("win_anim_variation") == vname
            and cur.get("win_anim_owner") == arm.name)


# ---------- writing ----------

def _remember_prev(owner):
    ad = owner.animation_data
    act = ad.action if ad is not None else None
    if act is None or _is_combined_action(act, owner):
        return
    if not act.use_fake_user:
        act.use_fake_user = True                       # original / legacy action stays in the file
    slot = getattr(ad, "action_slot", None)
    owner[PREV_KEY] = [act.name, slot.identifier if slot is not None else ""]
    owner[PREV_REF] = act                              # a pointer: still found if you rename it
    if slot is not None:
        owner[PREV_SLOT] = slot.handle
    elif PREV_SLOT in owner.keys():
        del owner[PREV_SLOT]


def _assign(owner, action, slot):
    ad = owner.animation_data or owner.animation_data_create()
    ad.action = action
    try:
        ad.action_slot = slot
    except Exception as err:
        print("[Win Anim] could not assign the action slot:", err)


_EULER_ROTATION_MODES = frozenset({'XYZ', 'XZY', 'YXZ', 'YZX', 'ZXY', 'ZYX'})
_ROTATION_MODES = _EULER_ROTATION_MODES | {'QUATERNION', 'AXIS_ANGLE'}


def _normalized_quaternion(values):
    q = Quaternion(tuple(float(v) for v in values))
    if q.magnitude < 1.0e-8:
        return Quaternion((1.0, 0.0, 0.0, 0.0))
    q.normalize()
    return q


def _item_rest_quaternion(item):
    record = item.stored if isinstance(item.stored, dict) else {}
    values = record.get("quat0")
    if values is None:
        target = item.obj if item.kind == "OBJ" else item.pb
        values = tuple(target.rotation_quaternion)
    return _normalized_quaternion(values)


def _item_rest_axis_quaternion(item):
    record = item.stored if isinstance(item.stored, dict) else {}
    values = record.get("aa0")
    if values is None:
        target = item.obj if item.kind == "OBJ" else item.pb
        values = tuple(target.rotation_axis_angle)
    axis = Vector((float(values[1]), float(values[2]), float(values[3])))
    if axis.length < 1.0e-8:
        return Quaternion((1.0, 0.0, 0.0, 0.0))
    return Quaternion(axis.normalized(), float(values[0]))


def _set_native_rotation(target, xyz_euler, mode):
    """Set an XYZ-authored orientation using the target's original Blender rotation representation."""
    mode = mode if mode in _ROTATION_MODES else 'XYZ'
    quat = Euler(tuple(xyz_euler), 'XYZ').to_quaternion()
    target.rotation_mode = mode
    if mode == 'QUATERNION':
        target.rotation_quaternion = quat
    elif mode == 'AXIS_ANGLE':
        axis, angle = quat.to_axis_angle()
        if axis.length < 1.0e-8:
            axis = Vector((0.0, 1.0, 0.0))
        target.rotation_axis_angle = (float(angle), float(axis.x), float(axis.y), float(axis.z))
    else:
        target.rotation_euler = quat.to_euler(mode)


def _commit_rest(it, bone_store=None):
    """First write for an item: save its rest transform without changing its rotation mode.
    Bones pass the armature's shared record (bone_store), which the caller saves once."""
    t = it.obj if it.kind == "OBJ" else it.pb
    if it.kind == "OBJ":
        if REST_KEY not in it.obj or not _owner_ours(it.obj):
            it.obj[REST_KEY] = it.stored
    else:
        bone_store.setdefault(it.name, it.stored)
    _set_native_rotation(t, it.rot, it.mode0)


def _slot_by_id(action, ident):
    for s in action.slots:
        if s.identifier == ident:
            return s
    return None


def _is_combined_action(action, owner):
    # "this object's working copy" is decided by the object's own record, never by its name
    return (action is not None and _is_ours(action)
            and action.get("win_anim_variation") == "Combined"
            and owner.get(REST_KEY) is not None)


def _prev_action(owner):
    """The action the object had before the first Apply -> (action, slot) (found even after a rename)."""
    prev = owner.get(PREV_KEY)
    act = owner.get(PREV_REF)
    if act is None and prev:
        act = bpy.data.actions.get(prev[0])
    if act is None:
        return None, None
    handle = owner.get(PREV_SLOT)
    for s in act.slots:
        if handle is not None and s.handle == handle:
            return act, s
    return act, _slot_by_id(act, prev[1]) if prev else None


def _rename_bone_paths(owner, old, new):
    """Blender renames the curves of the assigned action only; do the same for the remembered one."""
    act, _slot = _prev_action(owner)
    if act is None:
        return
    esc = bpy.utils.escape_identifier
    a, b = 'pose.bones["%s"]' % esc(old), 'pose.bones["%s"]' % esc(new)
    curves = [fc for layer in act.layers for strip in layer.strips for bag in strip.channelbags
              for fc in bag.fcurves if fc.data_path.startswith(a)]
    if not curves:
        return
    if act.users - int(act.use_fake_user) > 1:             # someone else uses it too: rename a copy
        act = act.copy()
        owner[PREV_REF] = act
        owner[PREV_KEY] = [act.name, owner[PREV_KEY][1]]
        _rename_bone_paths(owner, old, new)
        return
    for fc in curves:
        fc.data_path = b + fc.data_path[len(a):]


def _follow_renames(scene):
    """Keep the add-on's records in step with renamed objects, armatures and bones."""
    records, changed = _scene_clip_ranges(scene), False
    for o in list(bpy.data.objects):
        if o.get(REST_KEY) is None or o.library is not None:
            continue
        old = o.get(NAME_KEY)
        if old and old != o.name:
            other = bpy.data.objects.get(old)
            if other is None or other.get(NAME_KEY) != old:          # renamed, not duplicated
                for r in records:
                    if old in (r.get("owners") or []):
                        r["owners"] = sorted({o.name if n == old else n for n in r["owners"]})
                        changed = True
        if old != o.name:
            o[NAME_KEY] = o.name
        if o.type != 'ARMATURE' or o.pose is None:
            continue
        store = o[REST_KEY].to_dict()
        if "loc" in store:                                           # animated as an object
            continue
        moved = {}
        for pb in o.pose.bones:
            tag = pb.get(BONE_KEY)
            if tag and tag != pb.name and tag in store and o.pose.bones.get(tag) is None:
                moved[tag] = pb.name
            if tag and tag != pb.name:
                pb[BONE_KEY] = pb.name
        if moved:
            o[REST_KEY] = {moved.get(k, k): v for k, v in store.items()}
            for a, b in moved.items():
                _rename_bone_paths(o, a, b)
    if changed:
        scene["win_anim_clips"] = json.dumps(records, sort_keys=True)


def _new_combined_action(owner, source, tx):
    """Native-copy the current action so modifiers, groups, slots and untouched curves remain intact."""
    if source is not None:
        action = source.copy()
    else:
        action = bpy.data.actions.new("WA_Combined")
    tx.log("action", action)
    action.name = "WA_Combined_" + owner.name
    _mark_action(action, "Combined", owner.name)
    return action


def _validate_range_merge_action(action):
    """Refuse Action layouts the one-channelbag merge engine cannot address unambiguously."""
    if action is None:
        return
    layers = list(action.layers)
    if len(layers) > 1:
        raise RuntimeError("Range merge stopped: the active Action has multiple layers. Use a single-layer Action; nothing was changed.")
    if not layers:
        return
    strips = list(layers[0].strips)
    if len(strips) > 1:
        raise RuntimeError("Range merge stopped: the active Action has multiple strips. Use a single-strip Action; nothing was changed.")
    if strips and strips[0].type != 'KEYFRAME':
        raise RuntimeError("Range merge stopped: the active Action does not use a Keyframe strip. Nothing was changed.")


def _find_curve(bag, path, index):
    return next((fc for fc in bag.fcurves if fc.data_path == path and fc.array_index == index), None)


def _restore_keyframe_data(kp, rec):
    kp.co = rec["co"]
    for key in ("interpolation", "easing", "type", "amplitude", "back", "period"):
        setattr(kp, key, rec[key])
    kp.handle_left_type = rec["handle_left_type"]
    kp.handle_right_type = rec["handle_right_type"]
    if rec["handle_left_type"] in _FREE_HANDLES:
        kp.handle_left = rec["hl"]
    if rec["handle_right_type"] in _FREE_HANDLES:
        kp.handle_right = rec["hr"]


_EPS = 1e-3


def _close(a, b, tol=1e-4):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def _key(x, y, interp, kind):
    """A new keyframe record (handles flat, frozen)."""
    return {"co": (x, y), "hl": (x - 0.33, y), "hr": (x + 0.33, y), "interpolation": interp, "easing": 'AUTO',
            "type": kind, "handle_left_type": 'FREE', "handle_right_type": 'FREE',
            "amplitude": 0.0, "back": 1.70158, "period": 0.0}


def _frozen(r, **changes):
    out = dict(r, handle_left_type='FREE', handle_right_type='FREE')
    out.update(changes)
    return out


def _split(fc, p, q, x):
    """Cut the segment p..q of the curve fc at frame x without changing its shape.
    -> (p, keys between p and q including one at x, q)."""
    kind = "GENERATED" if 'GENERATED' in (p["type"], q["type"]) else 'KEYFRAME'
    interp = p["interpolation"]
    if interp == 'BEZIER':
        v1, v2, v3, v4 = [list(v) for v in (p["co"], p["hr"], q["hl"], q["co"])]
        h1 = (v1[0] - v2[0], v1[1] - v2[1])
        h2 = (v4[0] - v3[0], v4[1] - v3[1])
        length, total = v4[0] - v1[0], abs(h1[0]) + abs(h2[0])
        if total > length and total > 0:                    # Blender shortens overlapping handles like this
            fac = length / total
            v2 = [v1[0] - fac * h1[0], v1[1] - fac * h1[1]]
            v3 = [v4[0] - fac * h2[0], v4[1] - fac * h2[1]]

        def mix(a, b, u):
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

        def point(u):
            a, b, c = mix(v1, v2, u), mix(v2, v3, u), mix(v3, v4, u)
            d, e = mix(a, b, u), mix(b, c, u)
            return a, c, d, e, mix(d, e, u)
        lo, hi = 0.0, 1.0
        for _i in range(60):
            mid = (lo + hi) * 0.5
            if point(mid)[4][0] < x:
                lo = mid
            else:
                hi = mid
        a, c, d, e, at = point((lo + hi) * 0.5)
        new = _key(x, fc.evaluate(x), 'BEZIER', kind)
        new["hl"], new["hr"] = d, e
        return _frozen(p, hr=a), [new], _frozen(q, hl=c)
    if interp in ('LINEAR', 'CONSTANT'):
        return p, [_key(x, fc.evaluate(x), interp, kind)], q
    # easing curves (BACK, ELASTIC, SINE ...) cannot be cut in one piece: re-key them as Bezier
    return _bake_easing(fc, p, q)


def _bake_easing(fc, p, q):
    """Re-key the easing segment p..q as Bezier keys with the same values and slopes: one per frame,
    plus keys between frames where the shape needs them (Elastic, Bounce, Circular)."""
    x0, x1 = p["co"][0], q["co"][0]
    kind = "GENERATED" if 'GENERATED' in (p["type"], q["type"]) else 'KEYFRAME'

    def slope(x, step):                                   # one-sided, step > 0 looks right, < 0 left
        return (-3.0 * fc.evaluate(x) + 4.0 * fc.evaluate(x + step) - fc.evaluate(x + 2.0 * step)) / (2.0 * step)

    def fit(a, b, out):
        d = b - a
        h = min(0.01, d / 8.0)
        ya, yb = fc.evaluate(a), fc.evaluate(b)
        c1 = ya + slope(a, h) * d / 3.0
        c2 = yb - slope(b, -h) * d / 3.0
        worst = 0.0
        for u in (0.125, 0.25, 0.5, 0.75, 0.875):
            v = (1 - u) ** 3 * ya + 3 * (1 - u) ** 2 * u * c1 + 3 * (1 - u) * u ** 2 * c2 + u ** 3 * yb
            worst = max(worst, abs(v - fc.evaluate(a + u * d)))
        if worst > 0.002 and d > 1.0 / 32.0:
            fit(a, a + d / 2.0, out)
            fit(a + d / 2.0, b, out)
        else:
            out.append((a, ya, b, yb, c1, c2))

    pieces = []
    marks = [x0] + list(range(int(math.floor(x0 + _EPS)) + 1, int(math.ceil(x1 - _EPS)))) + [x1]
    for a, b in zip(marks, marks[1:]):
        fit(a, b, pieces)
    keys = [_key(piece[0], piece[1], 'BEZIER', kind) for piece in pieces[1:]]
    first = _frozen(p, interpolation='BEZIER')
    last = _frozen(q)
    chain = [first] + keys + [last]
    for left, right, (a, _ya, b, _yb, c1, c2) in zip(chain, chain[1:], pieces):
        third = (b - a) / 3.0
        left["hr"] = (a + third, c1)
        right["hl"] = (b - third, c2)
    return first, keys, last


def _write_keys(fc, recs):
    kps = fc.keyframe_points
    kps.clear()
    kps.add(len(recs))
    for kp, r in zip(kps, recs):
        kp.co = r["co"]
    for kp, r in zip(kps, recs):
        for k in ("interpolation", "easing", "type", "amplitude", "back", "period"):
            setattr(kp, k, r[k])
        kp.handle_left_type, kp.handle_right_type = r["handle_left_type"], r["handle_right_type"]
        kp.handle_left, kp.handle_right = r["hl"], r["hr"]
    fc.update()
    for _round in range(6):                 # auto handles that moved because of new neighbours are frozen
        moved = False
        for kp, r in zip(fc.keyframe_points, recs):
            if not (_close(kp.handle_left[0], r["hl"][0]) and _close(kp.handle_left[1], r["hl"][1])
                    and _close(kp.handle_right[0], r["hr"][0]) and _close(kp.handle_right[1], r["hr"][1])):
                kp.handle_left_type, kp.handle_right_type = 'FREE', 'FREE'
                kp.handle_left, kp.handle_right = r["hl"], r["hr"]
                moved = True
        if not moved:
            break
        fc.update()


def _clip_records(bag, points):
    """The section's keys exactly as they would be on an empty curve (handles frozen)."""
    tmp = _new_fcurve(bag, "win_anim_tmp", 0, "tmp")
    try:
        _insert_points(tmp, points)
        tmp.update()
        return [_frozen(_kp_record(kp)) for kp in tmp.keyframe_points]
    finally:
        bag.fcurves.remove(tmp)


def _insert_points(fc, points):
    for frame, value, _style in points:
        try:
            fc.keyframe_points.insert(float(frame), float(value), options={'FAST'})
        except TypeError:
            fc.keyframe_points.insert(float(frame), float(value))
    fc.update()                                  # sorts; then style by position
    by_frame = {int(round(kp.co.x)): kp for kp in fc.keyframe_points}
    for i, (frame, value, style) in enumerate(points):
        kp = by_frame[int(frame)]
        kp.interpolation = 'BEZIER'
        kp.handle_left_type = 'AUTO_CLAMPED'
        kp.handle_right_type = 'AUTO_CLAMPED'
        if style is not SMOOTH and style != SMOOTH:
            nxt = points[i + 1] if i + 1 < len(points) else None
            _style_point(kp, style, frame, nxt[0] if nxt else None,
                         (nxt[1] - value) if nxt else 0.0)


def _merge_fcurve_range(bag, path, index, group, points, frame_start, frame_end,
                        keep_before=False, keep_after=False, static=0.0):
    """Replace frame_start..frame_end of one curve; the motion outside stays as it was.

    keep_before / keep_after: this object / bone already has keys on that side (on any transform
    channel). The curve is then cut at frame_start-1 / frame_end+1 without changing its shape.
    """
    s, e = int(frame_start), int(frame_end)
    fc = _find_curve(bag, path, index)
    if fc is None:
        fc = _new_fcurve(bag, path, index, group)
    else:
        if len(fc.modifiers):
            raise RuntimeError("Range merge stopped: %s[%d] has F-Curve modifiers. Remove/bake them first; nothing was changed." % (path, index))
        sampled = getattr(fc, "sampled_points", None)
        if sampled is not None and len(sampled):
            raise RuntimeError("Range merge stopped: %s[%d] is sampled, not keyframed. Nothing was changed." % (path, index))
        if fc.mute or fc.lock:
            raise RuntimeError("Range merge stopped: %s[%d] is muted or locked. Nothing was changed." % (path, index))

    old = [_kp_record(kp) for kp in fc.keyframe_points]
    if not old and not keep_before and not keep_after:       # nothing to protect
        _insert_points(fc, points)
        fc.update()
        return
    left = [dict(r) for r in old if r["co"][0] < s - _EPS]
    right = [dict(r) for r in old if r["co"][0] > e + _EPS]
    now = (lambda f: fc.evaluate(f)) if old else (lambda f: float(static))

    check = []                                               # must look the same afterwards
    if keep_before:
        lo = int(math.floor(left[max(0, len(left) - 3)]["co"][0])) - 1 if left else s - 4
        check += [(f, now(f)) for f in range(max(lo, s - 4000), s)]
    if keep_after:
        hi = int(math.ceil(right[min(2, len(right) - 1)]["co"][0])) + 1 if right else e + 4
        check += [(f, now(f)) for f in range(e + 1, min(hi, e + 4000) + 1)]

    clip = _clip_records(bag, points)
    before, after = [], []
    linear_ext = fc.extrapolation == 'LINEAR'
    if keep_before or linear_ext:
        g = s - 1
        if not left:
            before = [_key(g, now(g) if keep_before else clip[0]["co"][1], 'LINEAR', 'KEYFRAME')]
        elif left[-1]["co"][0] < g - _EPS:
            i = len(left) - 1
            if i + 1 < len(old):
                p, mids, _q = _split(fc, old[i], old[i + 1], g)
                before = [m for m in mids if m["co"][0] <= g + _EPS]
                if before and before[-1]["interpolation"] != 'CONSTANT':
                    before[-1]["interpolation"] = 'LINEAR'
                left[-1] = p
            else:                                            # it was the last key: hold its value
                before = [_key(g, now(g), 'LINEAR', 'KEYFRAME')]
                left[-1]["interpolation"] = 'LINEAR'
        elif left[-1]["interpolation"] not in ('BEZIER', 'LINEAR', 'CONSTANT'):
            left[-1]["interpolation"] = 'LINEAR'
    if (right or keep_after or linear_ext) and clip[-1]["interpolation"] != 'CONSTANT':
        clip[-1]["interpolation"] = 'LINEAR'
    if keep_after or linear_ext:
        g = e + 1
        if not right:
            after = [_key(g, now(g) if keep_after else clip[-1]["co"][1], 'LINEAR', 'KEYFRAME')]
        elif right[0]["co"][0] > g + _EPS:
            j = len(old) - len(right)
            if j > 0:
                _p, mids, q = _split(fc, old[j - 1], old[j], g)
                after = [m for m in mids if m["co"][0] >= g - _EPS]
                if q["hl"] != old[j]["hl"]:
                    right[0] = dict(right[0], hl=q["hl"], handle_left_type='FREE', handle_right_type='FREE')
            else:
                after = [_key(g, now(g), 'LINEAR', 'KEYFRAME')]

    _write_keys(fc, left + before + clip + after + right)    # rebuilt whole: no stale key references
    for f, v in check:
        if not _close(fc.evaluate(f), v, 1e-3):
            raise RuntimeError("Range merge stopped: %s[%d] would change at frame %d. Nothing was changed." % (path, index, f))


def _pre_range_rotation_values(bag, path, count, frame_start, fallback):
    """Read channel values just before the replacement range, if those channels have earlier keys."""
    values = [float(v) for v in fallback]
    found = False
    probe = float(frame_start) - 1.0e-4
    for index in range(count):
        fc = _find_curve(bag, path, index)
        if fc is None:
            continue
        if any(float(kp.co.x) < float(frame_start) for kp in fc.keyframe_points):
            values[index] = float(fc.evaluate(probe))
            found = True
    return values if found else None


def _merge_item_curves(bag, item, channels, frame_start, frame_end, bone=False):
    """Merge generated XYZ rotations into the item's native Euler / quaternion / axis-angle channels."""
    esc = getattr(bpy.utils, "escape_identifier", None)
    write_channels = dict(channels)
    rotation_keys = [("rotation_euler", i) for i in range(3)]
    present = [key in channels for key in rotation_keys]
    if any(present):
        if not all(present):
            raise RuntimeError("Rotation merge stopped: incomplete Euler sample channels for %s" % item.name)
        euler_by_frame = {}
        for i in range(3):
            for frame, value, style in channels[("rotation_euler", i)]:
                euler_by_frame.setdefault(float(frame), [None, None, None])[i] = (float(value), style)
        if any(any(v is None for v in triple) for triple in euler_by_frame.values()):
            raise RuntimeError("Rotation merge stopped: incomplete Euler sample at a frame for %s" % item.name)

        if bone:
            prefix = 'pose.bones["%s"].' % (esc(item.name) if esc else item.name)
        else:
            prefix = ""
        mode = item.mode0 if item.mode0 in _ROTATION_MODES else 'XYZ'
        converted = {}

        if mode == 'QUATERNION':
            path = prefix + "rotation_quaternion"
            fallback = tuple(_item_rest_quaternion(item))
            previous_values = _pre_range_rotation_values(bag, path, 4, frame_start, fallback)
            previous = _normalized_quaternion(previous_values if previous_values is not None else fallback)
            points = [[], [], [], []]
            for frame in sorted(euler_by_frame):
                triple = euler_by_frame[frame]
                quat = Euler(tuple(v[0] for v in triple), 'XYZ').to_quaternion()
                if previous is not None and previous.dot(quat) < 0.0:
                    quat.negate()
                previous = quat.copy()
                style = triple[0][1]
                for index, value in enumerate(quat):
                    points[index].append((frame, float(value), style))
            for index in range(4):
                converted[("rotation_quaternion", index)] = points[index]

        elif mode == 'AXIS_ANGLE':
            path = prefix + "rotation_axis_angle"
            axis_fallback = tuple(item.stored.get("aa0", (0.0, 0.0, 1.0, 0.0))) if isinstance(item.stored, dict) else (0.0, 0.0, 1.0, 0.0)
            previous_values = _pre_range_rotation_values(bag, path, 4, frame_start, axis_fallback)
            if previous_values is None:
                previous_values = axis_fallback
            previous_angle = float(previous_values[0])
            previous_axis = Vector(previous_values[1:4])
            if previous_axis.length < 1.0e-8:
                previous_axis = Vector((0.0, 1.0, 0.0))
            else:
                previous_axis.normalize()
            points = [[], [], [], []]
            for frame in sorted(euler_by_frame):
                triple = euler_by_frame[frame]
                quat = Euler(tuple(v[0] for v in triple), 'XYZ').to_quaternion()
                axis, angle = quat.to_axis_angle()
                if abs(float(angle)) < 1.0e-6 or axis.length < 1.0e-8:
                    axis = previous_axis.copy()
                else:
                    axis.normalize()
                # Axis-angle has multiple equivalent representations. Pick the one nearest
                # the previous keyed representation; do not hemisphere-negate the quaternion.
                candidates = []
                base_angle = float(angle)
                for signed_angle, signed_axis in ((base_angle, axis), (-base_angle, -axis)):
                    center = int(round((previous_angle - signed_angle) / (2.0 * math.pi)))
                    for turn in (center - 1, center, center + 1):
                        candidate_angle = signed_angle + (2.0 * math.pi * turn)
                        axis_delta = (signed_axis - previous_axis).length_squared
                        score = (candidate_angle - previous_angle) ** 2 + axis_delta
                        candidates.append((score, candidate_angle, signed_axis.copy()))
                _score, chosen_angle, chosen_axis = min(candidates, key=lambda value: value[0])
                values = (float(chosen_angle), float(chosen_axis.x), float(chosen_axis.y), float(chosen_axis.z))
                previous_angle = values[0]
                previous_axis = Vector(values[1:4])
                style = triple[0][1]
                for index, value in enumerate(values):
                    points[index].append((frame, value, style))
            for index in range(4):
                converted[("rotation_axis_angle", index)] = points[index]

        else:
            target_mode = mode if mode in _EULER_ROTATION_MODES else 'XYZ'
            if target_mode == 'XYZ':
                converted = {key: channels[key] for key in rotation_keys}
            else:
                euler_fallback = tuple(item.stored.get("euler0", item.rot)) if isinstance(item.stored, dict) else tuple(item.rot)
                previous_euler_values = _pre_range_rotation_values(
                    bag, prefix + "rotation_euler", 3, frame_start, euler_fallback)
                previous_euler = Euler(
                    tuple(previous_euler_values if previous_euler_values is not None else euler_fallback),
                    target_mode,
                )
                points = [[], [], []]
                for frame in sorted(euler_by_frame):
                    triple = euler_by_frame[frame]
                    quat = Euler(tuple(v[0] for v in triple), 'XYZ').to_quaternion()
                    eul = quat.to_euler(target_mode, previous_euler)
                    previous_euler = eul.copy()
                    for index, value in enumerate(eul):
                        points[index].append((frame, float(value), triple[index][1]))
                for index in range(3):
                    converted[("rotation_euler", index)] = points[index]

        for key in rotation_keys:
            write_channels.pop(key, None)
        write_channels.update(converted)

    prefix = 'pose.bones["%s"].' % (esc(item.name) if esc else item.name) if bone else ""
    target = item.pb if bone else item.obj
    # which sides already carry animation of this object / bone (looked at before anything is written)
    transforms = ("location", "rotation_euler", "rotation_quaternion", "rotation_axis_angle", "scale")
    xs = [kp.co.x for fc in bag.fcurves
          if fc.data_path.startswith(prefix) and fc.data_path[len(prefix):] in transforms
          for kp in fc.keyframe_points]
    keep_before = any(x < frame_start - _EPS for x in xs)
    keep_after = any(x > frame_end + _EPS for x in xs)
    for (prop, index), points in write_channels.items():
        _merge_fcurve_range(bag, prefix + prop, index, item.name, points, frame_start, frame_end,
                            keep_before, keep_after, getattr(target, prop)[index])


HASH_VERSION = 2


def _rounded(v, digits):
    if digits is None:
        return v
    if isinstance(v, float):
        return round(v, digits)
    if isinstance(v, dict):
        return tuple((k, _rounded(v[k], digits)) for k in sorted(v))
    if isinstance(v, (list, tuple)):
        return tuple(_rounded(x, digits) for x in v)
    return v


def _fingerprint(action, digits=None):
    """Everything of an action you can edit (keys, handles, handle / key types, easing, modifiers,
    extrapolation, mute ...), exact to the last bit. Pure view state (selection, hide, lock, colours)
    does not count. digits=4 is the 3.4.6 format, only used to read its records."""
    curves = []
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    rec = _fc_record(fc)
                    rec.pop("color")
                    rec["flags"] = {k: rec["flags"][k] for k in ("extrapolation", "mute", "auto_smoothing")}
                    curves.append((getattr(bag, "slot_handle", 0), fc.data_path, fc.array_index,
                                   _rounded(rec, digits)))
    curves.sort(key=lambda c: c[:3])
    extra = (action.use_cyclic, action.use_frame_range,
             _rounded((action.frame_start, action.frame_end), digits) if action.use_frame_range else None,
             tuple((m.name, m.frame) for m in action.pose_markers))
    return hashlib.sha1(repr((curves, extra)).encode()).hexdigest()


def _fingerprint_345(action):
    keys = [(fc.data_path, fc.array_index,
             tuple((round(kp.co.x, 3), round(kp.co.y, 4), kp.interpolation) for kp in fc.keyframe_points))
            for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
    return hashlib.sha1(repr(sorted(keys)).encode()).hexdigest()


def _edit_state(action, owner):
    """None = untouched since the add-on wrote it; "edited" = you changed it; "unverified" = written by an
    older version that did not record enough to tell."""
    if not _is_combined_action(action, owner):
        return None
    if action.get("win_anim_edited") and action.get("win_anim_hash_version") == HASH_VERSION:
        return "edited"
    saved = action.get("win_anim_hash")
    if action.get("win_anim_hash_version") == HASH_VERSION:
        if saved != _fingerprint(action):
            return "edited"
        return "unverified" if action.get("win_anim_unverified") else None
    if saved is None:                                              # 3.4.4 and earlier: no record
        return "unverified"
    if saved == _fingerprint(action, digits=4):                    # 3.4.6: complete, so migrate it
        return "edited" if action.get("win_anim_edited") else None
    if saved == _fingerprint_345(action):                          # 3.4.5: keys only, handles unknown
        return "edited" if action.get("win_anim_edited") else "unverified"
    return "edited"


def _keep_action(action, state):
    """Keep it in the file as an ordinary action of yours (fake user), never delete it."""
    action.use_fake_user = True
    action.name = ("WA_Edited_" if state == "edited" else "WA_Backup_") + str(action.get("win_anim_owner", "action"))
    for key in (WA_MARK, "win_anim_variation", "win_anim_owner", "win_anim_hash", "win_anim_hash_version",
                "win_anim_edited", "win_anim_unverified"):
        if key in action.keys():
            del action[key]
    if state == "edited":
        LAST_NOTES.append("Keys you edited are kept in action %s" % action.name)
    else:
        LAST_NOTES.append("Made by an older version, edits can't be checked: kept as %s" % action.name)


def _seal_action(action, state):
    for key, on in (("win_anim_edited", state == "edited"), ("win_anim_unverified", state == "unverified")):
        if on:
            action[key] = True                      # travels with every later copy
        elif key in action.keys():
            del action[key]
    action["win_anim_hash"] = _fingerprint(action)
    action["win_anim_hash_version"] = HASH_VERSION


def _write_job(job, vi, per_item, settings, tune_values, tx, section, frame_start, frame_end):
    """Merge one section into a native copy of each owner's combined action."""
    items = job["items"]
    is_bones = job["kind"] == "BONES"
    if is_bones:
        owner = job["owner"]
        current_ad = owner.animation_data
        current = current_ad.action if current_ad is not None else None
        current_slot = getattr(current_ad, "action_slot", None) if current_ad is not None else None
        _validate_range_merge_action(current)
        mine = _is_combined_action(current, owner)
        edited = _edit_state(current, owner)
        _remember_prev(owner)
        store = owner.get(REST_KEY)
        store = store.to_dict() if (store is not None and _owner_ours(owner)) else {}
        for it in items:
            _commit_rest(it, store)
        owner[REST_KEY] = store
        action = _new_combined_action(owner, current, tx)
        slot = _slot_by_id(action, current_slot.identifier) if current_slot is not None else None
        if slot is None:
            slot = _slot_of(action, owner, tx)
        bag = _find_bag(action, slot) or _bag_of(action, slot, tx)
        for it in items:
            _merge_item_curves(bag, it, per_item[it.name], frame_start, frame_end, bone=True)
            it.pb[BONE_KEY] = it.pb.name
        owner[NAME_KEY] = owner.name
        _seal_action(action, edited)
        _assign(owner, action, slot)
        # Retire only the previous combined copy. A legacy WA_<variation> action may be the
        # pre-existing active action and is referenced by PREV_KEY for Restore.
        if mine:
            tx.retire.append(current)
        owners = [owner]
    else:
        owners = []
        for it in items:
            owner = it.obj
            owners.append(owner)
            ad = owner.animation_data
            current = ad.action if ad is not None else None
            current_slot = getattr(ad, "action_slot", None) if ad is not None else None
            _validate_range_merge_action(current)
            mine = _is_combined_action(current, owner)
            edited = _edit_state(current, owner)
            _remember_prev(owner)
            _commit_rest(it)
            action = _new_combined_action(owner, current, tx)
            slot = _slot_by_id(action, current_slot.identifier) if current_slot is not None else None
            if slot is None:
                slot = _slot_of(action, owner, tx)
            bag = _find_bag(action, slot) or _bag_of(action, slot, tx)
            _merge_item_curves(bag, it, per_item[it.name], frame_start, frame_end, bone=False)
            owner[NAME_KEY] = owner.name
            _seal_action(action, edited)
            _assign(owner, action, slot)
            # Keep legacy WA_<variation> actions alive: PREV_KEY may need them for Restore.
            if mine:
                tx.retire.append(current)
    clip_state = json.dumps({"v": vi, "section": section, "start": frame_start, "end": frame_end,
                             "settings": settings, "tune": tune_values.get(vi, {})}, sort_keys=True)
    for owner in owners:
        owner[STATE_KEY] = clip_state
    return True


def _settings_of(props):
    return {"fps": int(props.fps),
            "intensity": float(props.intensity), "stagger": float(props.stagger),
            "loop_energy": float(props.loop_energy), "loop_speed": float(props.loop_speed),
            "motion_size": float(props.motion_size), "pivot_mode": props.pivot_mode,
            "entry_frames": int(props.entry_frames), "idle_frames": int(props.idle_frames),
            "exit_frames": int(props.exit_frames)}


_SECTION_SOURCE_RANGES = {
    "ENTRY": (F_START, F_ENTRY_END),
    "IDLE": (F_LOOP_START, F_IDLE_END),
    "EXIT": (F_EXIT_START, F_END),
}


def _make_frame_map(props, section, start_frame):
    """Map user-sized destination intervals onto the fixed source intervals used by every builder."""
    section = str(section).upper()
    if section == "LOOP":
        section = "IDLE"
    if section not in ("ENTRY", "IDLE", "EXIT", "ALL"):
        raise DirectError("Unknown section: %s" % section)
    counts = {"ENTRY": int(props.entry_frames), "IDLE": int(props.idle_frames),
              "EXIT": int(props.exit_frames)}
    if any(v < 3 or v > 10000 for v in counts.values()):
        raise DirectError("Section frame counts must be between 3 and 10000 (at least one interior sample is required)")
    selected = list(_SECTION_SOURCE_RANGES) if section == "ALL" else [section]
    mapping, ranges = [], []
    cursor = int(start_frame)
    border_pairs = []
    for name in selected:
        src_a, src_b = _SECTION_SOURCE_RANGES[name]
        count = counts[name]
        first, last = cursor, cursor + count - 1
        for offset in range(count):
            # Default lengths must reproduce the original integer sample frames exactly.
            # For custom lengths, pin both endpoints exactly and remap only the interior samples.
            if count == (src_b - src_a + 1):
                source = float(src_a + offset)
            elif offset == 0:
                source = float(src_a)
            elif offset == count - 1:
                source = float(src_b)
            else:
                t = offset / float(count - 1)
                source = src_a + (src_b - src_a) * t
            mapping.append((cursor + offset, source))
        ranges.append({"section": name, "start": first, "end": last})
        cursor = last + 1
    if section == "ALL":
        border_pairs.extend(((ranges[0]["end"], ranges[1]["start"]),
                             (ranges[1]["end"], ranges[2]["start"])))
    elif section == "IDLE":
        border_pairs.append((ranges[0]["start"], ranges[0]["end"]))
    return mapping, ranges, border_pairs


# ---------- what the panel remembers about the last Apply ----------

LAST_SIG = {"sig": None}        # the selection the notes / error belong to


def _sig_of(mode, names):
    names = sorted(names)
    return (mode, len(names), hash(tuple(names)) if len(names) <= 500 else hash(tuple(names[:250] + names[-250:])))


def _selection_sig(context, objects=None, bones=None):
    """A small value that changes when the selection (or the mode) changes."""
    if bones is not None:
        return _sig_of('POSE', ["%s/%s" % (pb.id_data.name, pb.name) for pb in bones])
    if objects is not None:
        return _sig_of('OBJECT', [o.name for o in objects])
    mode = context.mode
    if mode == 'POSE':
        return _sig_of('POSE', ["%s/%s" % (pb.id_data.name, pb.name) for pb in (context.selected_pose_bones or [])])
    if mode == 'OBJECT':
        return _sig_of('OBJECT', [o.name for o in context.selected_objects])
    return _sig_of(mode, [])


def _state_of(owner):
    s = owner.get(STATE_KEY)
    return _parse_state(str(s)) if s else {}


@functools.lru_cache(maxsize=2048)
def _parse_state(s):
    """The JSON of a build is parsed once per distinct text (the panel asks again on every redraw)."""
    try:
        return json.loads(s)
    except Exception:
        return {}


# ---------- apply ----------

def apply_variation(context, vi, props, set_range=True, only_variation=None, objects=None, bones=None,
                    section="ALL", start_frame=None):
    """Build one section at the current playhead and merge it into the owner's combined action.

    Builder time is still the original 1..100. Only the Direct Engine sample-time map changes.
    """
    scene = context.scene
    LAST_NOTES.clear()
    LAST_SIG["sig"] = _selection_sig(context, objects, bones)
    if start_frame is None:
        start_frame = int(scene.frame_current)
    _follow_renames(scene)
    try:
        frame_map, clip_ranges, border_pairs = _make_frame_map(props, section, start_frame)
    except DirectError as err:
        return 0, [str(err)]
    actual_section = "ALL" if str(section).upper() == "ALL" else ("IDLE" if str(section).upper() == "LOOP" else str(section).upper())
    frame_start = int(frame_map[0][0])
    frame_end = int(frame_map[-1][0])
    try:
        jobs = collect_jobs(context, props, objects=objects, bones=bones)
    except DirectError as err:
        return 0, [str(err)]
    try:
        LAST_NOTES.extend(collect_notes(jobs))
    except Exception:
        traceback.print_exc()
    settings = _settings_of(props)
    tune_values = _tune_snapshot(scene)
    plans = []
    try:
        for job in jobs:
            if only_variation is not None:
                owner_list = [job["owner"]] if job["kind"] == "BONES" else [it.obj for it in job["items"]]
                keep = [o for o in owner_list if _state_of(o).get("v") == only_variation]
                if not keep:
                    continue
                if job["kind"] == "OBJECTS":
                    job["items"] = [it for it in job["items"] if it.obj in keep]
            plans.append((job, compute_job(job, vi, settings, tune_values, frame_map, border_pairs)))
    except Exception as err:
        traceback.print_exc()
        return 0, [str(err)]
    if not plans:
        return 0, []
    try:
        tx = _Tx(scene, [j for j, _p in plans], vi)
    except Exception as err:
        traceback.print_exc()
        return 0, [str(err)]
    try:
        clip_owners = []
        for job, _per_item in plans:
            if job["kind"] == "BONES":
                clip_owners.append(job["owner"].name)
            else:
                clip_owners.extend(it.obj.name for it in job["items"])
        _ensure_scene(scene, props.fps, clip_ranges, vi, clip_owners)
        for job, per_item in plans:
            _write_job(job, vi, per_item, settings, tune_values, tx,
                       actual_section, frame_start, frame_end)
    except Exception as err:
        traceback.print_exc()
        failures = tx.rollback()
        if failures:
            return 0, ["%s - ROLLBACK INCOMPLETE (%s)" % (err, "; ".join(failures))]
        return 0, [str(err)]
    for act in tx.retire:
        _retire_action(act)
    for act, name in tx.retire_slots:
        _drop_object_slot(act, name)
    _normalize_combined_action_names(tx)
    scene.frame_set(start_frame if set_range else scene.frame_current)
    return sum(len(j["items"]) for j, _p in plans), []


# ---------- clear / restore ----------

def _restore_prev(owner):
    ad = owner.animation_data
    if ad is None:
        return
    act, slot = _prev_action(owner)
    if _is_ours(ad.action):
        ad.action = None
    if act is not None:
        ad.action = act
        try:
            if slot is not None:
                ad.action_slot = slot
        except Exception as err:
            print("[Win Anim] could not restore the action slot:", err)
    for k in (PREV_KEY, PREV_REF, PREV_SLOT):
        if k in owner.keys():
            del owner[k]


def _restore_transform(t, rec):
    """Put a transform back exactly. Blender converts the rotation values whenever rotation_mode changes,
    so the mode is set first and then EVERY stored representation is written back (Euler, quaternion,
    axis-angle), not only the one of the original mode."""
    t.location = rec["loc"]
    t.scale = rec["scl"]
    t.rotation_mode = rec.get("mode", 'XYZ')
    t.rotation_euler = rec.get("euler0", rec["rot"])
    if rec.get("quat0") is not None:
        t.rotation_quaternion = rec["quat0"]
    if rec.get("aa0") is not None:
        t.rotation_axis_angle = rec["aa0"]


def _tidy_animation_data(owner):
    """The animation data block that Apply created is removed again when nothing is left in it."""
    ad = owner.animation_data
    if ad is not None and ad.action is None and not len(ad.nla_tracks) and not len(ad.drivers):
        owner.animation_data_clear()


def _drop_object_slot(action, owner_name):
    """After Clear: take the object's slot out of the shared action (its curves would otherwise come
    back the next time); an action without slots left is removed."""
    try:
        for s in list(action.slots):
            if s.identifier == "OB" + owner_name:
                bag = _find_bag(action, s)
                if bag is not None:
                    _clear_bag(bag)
                action.slots.remove(s)
        if not len(action.slots):
            _retire_action(action)
    except Exception as err:
        print("[Win Anim] could not tidy the action:", err)


def clear_selection(context, props, objects=None, bones=None):
    """Remove the Win animation from the selected objects (or from the selected bones), put back the pose
    they had before and the animation that was there before. -> count"""
    if bones is None and objects is None:
        if context.mode == 'POSE':
            bones = list(context.selected_pose_bones or [])
        elif context.mode == 'OBJECT':
            objects = list(context.selected_objects)
        else:
            raise DirectError("Switch to Object Mode or Pose Mode")
    n = 0
    _follow_renames(context.scene)
    if bones is not None:
        bones = [b.id_data.pose.bones[b.name] for b in bones]
    LAST_NOTES.clear()
    LAST_SIG["sig"] = _selection_sig(context, objects, bones)
    fully_cleared_owners = set()
    if bones is not None:
        sel = {}
        for pb in bones:
            sel.setdefault(pb.id_data, set()).add(pb.name)
        esc = getattr(bpy.utils, "escape_identifier", None)
        plan = []
        for arm in sorted(sel, key=lambda a: a.name):          # check everything first: no half Clear
            d = arm.get(REST_KEY)
            if d is None:
                continue
            d = d.to_dict()
            owned = sel[arm] & set(d)
            if not owned:
                continue
            remaining = {k: v for k, v in d.items() if k not in owned}
            names = {esc(k) if esc else k for k in owned}
            recs = []
            if _owner_ours(arm) and remaining:
                pact, pslot = _prev_action(arm)
                if pact is not None:
                    pbag = _find_bag(pact, pslot) if pslot is not None else None
                    if pbag is not None:
                        recs = [_fc_record(fc) for fc in pbag.fcurves if _of_bones(fc, names)]
                        _refuse_unsafe(recs, "Clear")
            plan.append((arm, d, owned, remaining, names, recs))
        for arm, d, owned, remaining, names, recs in plan:
            cur = arm.animation_data.action if arm.animation_data is not None else None
            ours = _owner_ours(arm)
            edited = _edit_state(cur, arm) if ours else None
            if ours and remaining:
                # other bones are still animated by the add-on: take out only the selected bones' curves
                # and give them back the curves they had in the earlier action
                ad = arm.animation_data
                slot = getattr(ad, "action_slot", None)
                bag = _find_bag(cur, slot) if slot is not None else None
                if edited:
                    backup = cur.copy()             # the selected bones' curves are about to be replaced
                    backup["win_anim_owner"] = arm.name
                    _keep_action(backup, edited)
                if bag is not None:
                    _clear_bag(bag, lambda fc, names=names: _of_bones(fc, names))
                    _paste_fcurves(bag, recs)
                    if _is_combined_action(cur, arm):
                        _seal_action(cur, edited)
                arm[REST_KEY] = remaining
            else:
                if ours:
                    _restore_prev(arm)
                    if edited:
                        _keep_action(cur, edited)
                    elif cur is not None:
                        _retire_action(cur)
                    _tidy_animation_data(arm)
                for k in (REST_KEY, STATE_KEY, PREV_KEY, PREV_REF, PREV_SLOT, NAME_KEY):
                    if k in arm.keys():
                        del arm[k]
                fully_cleared_owners.add(arm.name)
            for name in owned:
                pb = arm.pose.bones.get(name)
                if pb is not None:
                    if BONE_KEY in pb.keys():
                        del pb[BONE_KEY]
                    _restore_transform(pb, d[name])
                    n += 1
    else:
        for obj in objects:
            d = obj.get(REST_KEY)
            if d is None:
                continue
            cur = obj.animation_data.action if obj.animation_data is not None else None
            if _owner_ours(obj):
                edited = _edit_state(cur, obj)
                _restore_prev(obj)
                if edited:
                    _keep_action(cur, edited)
                elif cur is not None and _is_ours(cur):
                    _retire_action(cur)
                _tidy_animation_data(obj)
            _restore_transform(obj, d.to_dict())
            for k in (REST_KEY, STATE_KEY, PREV_KEY, PREV_REF, PREV_SLOT, NAME_KEY):
                if k in obj.keys():
                    del obj[k]
            fully_cleared_owners.add(obj.name)
            n += 1
    _remove_owner_scene_clips(context.scene, fully_cleared_owners)
    return n


# ---------- error line, redraw, timers ----------

LAST_ERROR = {"msg": "", "sig": None}


def _set_error(msg):
    LAST_ERROR["msg"] = msg or ""
    LAST_ERROR["sig"] = LAST_SIG["sig"]


def _redraw_ui():
    try:
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                area.tag_redraw()
    except Exception:
        pass


_SESSION = object()                    # this copy of the script; an older copy loses it when a new one registers
_AUTO = {"suppress": False}            # True while the Apply operator itself changes the variation
_PICK = {"stamp": 0.0}
PICK_DEBOUNCE = 0.08                   # seconds without a new pick before the variation is applied
_SELECT_HINTS = ("Select one", "Switch to", "Nothing selected")


def _session_ok():
    return bpy.app.driver_namespace.get("win_anim_session") is _SESSION


def _picker_apply():
    try:
        ctx = bpy.context
        scene = ctx.scene
        props = getattr(scene, "win_anim", None)
        if props is not None:
            # keep the frame range while a section (Entry / Loop / Exit) is being previewed
            _count, errors = apply_variation(ctx, int(props.variation), props,
                                               section="ALL", start_frame=scene.frame_current)
            _set_error("; ".join(m for m in errors if not m.startswith(_SELECT_HINTS)))
    except Exception as err:
        traceback.print_exc()
        _set_error("Apply: %s" % err)
    _redraw_ui()


def _picker_tick():
    if not _session_ok():              # a timer of an older copy of the script: do nothing, stop
        return None
    if time.monotonic() - _PICK["stamp"] < PICK_DEBOUNCE:
        return 0.03                    # still clicking - look again soon
    _picker_apply()                    # one apply, for the variation that is selected NOW
    return None


def _schedule_live_apply():
    """Picking a variation applies it, once, a moment after the last pick (quick clicks do not stack up)."""
    _PICK["stamp"] = time.monotonic()
    if bpy.app.background:             # no timers in background mode
        _picker_apply()
        return
    if not bpy.app.timers.is_registered(_picker_tick):
        bpy.app.timers.register(_picker_tick, first_interval=PICK_DEBOUNCE)


def _on_variation_changed(self, context):
    if getattr(self, "auto_apply", False) and not _AUTO["suppress"]:
        _schedule_live_apply()


# ============================================================
# ADDON: TUNE PROPERTIES  (one PropertyGroup per tunable variation, generated from TUNE_SPECS)
# ============================================================

_LIVE = {"pending": set(), "stamp": 0.0, "suppress": False}   # suppress: no rebuild per value (Tune Paste)
LIVE_DEBOUNCE = 0.12      # seconds without a change before the live rebuild runs (slider drags)


def _live_flush():
    pending, _LIVE["pending"] = _LIVE["pending"], set()
    for vi in sorted(pending):
        try:
            _live_rebuild(vi)
        except Exception as err:
            traceback.print_exc()
            _set_error("Live rebuild: %s" % err)


def _live_tick():
    if not _session_ok():                          # a timer of an older copy of the script
        return None
    if time.monotonic() - _LIVE["stamp"] < LIVE_DEBOUNCE:
        return 0.04                                   # still dragging - check again soon
    _live_flush()
    return None


def _schedule_tune_rebuild(vi, force=False):
    try:
        props = bpy.context.scene.win_anim
    except Exception:
        return
    if _LIVE["suppress"] or not (force or props.live_tune):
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
    """V45-V50 retain their authored defaults; the public UI exposes one uniform Settings set for V1-V50."""
    return {vi: {p["key"]: p["default"] for p in specs} for vi, specs in TUNE_SPECS.items()}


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


# ============================================================
# ADDON: PROPERTIES
# ============================================================

_VARIATION_ITEMS = [(str(i), "%d  %s" % (i, v.split("_", 1)[1].replace("_", " ")), VARIATION_DESCRIPTIONS.get(i, ""))
                    for i, (v, _) in enumerate(VARIATIONS, start=1)]

SETTING_KEYS = ("fps", "intensity", "stagger", "loop_energy", "loop_speed", "motion_size", "pivot_mode",
                "entry_frames", "idle_frames", "exit_frames")


class WinAnimProps(bpy.types.PropertyGroup):
    fps: bpy.props.IntProperty(name="FPS", default=30, min=1, max=120,
                               description="The timings are designed in frames at 30 fps")

    entry_frames: bpy.props.IntProperty(name="Entry Frames", default=30, min=3, max=10000,
                                        description="Destination frames for the original Entry motion (source frames 1-30); minimum 3")
    idle_frames: bpy.props.IntProperty(name="Idle Frames", default=55, min=3, max=10000,
                                       description="Destination frames for the original Idle motion (source frames 31-85); minimum 3")
    exit_frames: bpy.props.IntProperty(name="Exit Frames", default=15, min=3, max=10000,
                                       description="Destination frames for the original Exit motion (source frames 86-100)")

    intensity: bpy.props.FloatProperty(
        name="Intensity", default=1.0, min=0.0, max=2.0, step=10,
        description="Exaggeration: scales overshoots, squash & stretch, tilts and shakes "
                    "(1.0 = as designed). Apply again to use it")

    stagger: bpy.props.FloatProperty(
        name="Stagger", default=1.0, min=0.0, max=2.0, step=10,
        description="Spacing of the cascade over the selected items (0 = all together, 1.0 = as designed). "
                    "Apply again to use it")

    loop_energy: bpy.props.FloatProperty(
        name="Loop Energy", default=1.0, min=0.0, max=2.0, step=10,
        description="Size of the loop (31-85) motion only: 1.0 = as designed. Apply again to use it")

    loop_speed: bpy.props.FloatProperty(
        name="Loop Speed", default=1.0, min=0.5, max=1.6, step=5,
        description="Tempo of the loop gesture and of its delays: >1 faster, <1 slower. "
                    "It still plays once. Apply again to use it")

    motion_size: bpy.props.FloatProperty(
        name="Motion Size", default=1.0, min=0.05, max=20.0, step=10, soft_max=5.0,
        description="Distances are designed for letters about 0.9 high (bones: 0.5 long). They are scaled "
                    "automatically to the height of your objects / the length of your bones; this "
                    "multiplies on top of that (1.0 = automatic)")

    pivot_mode: bpy.props.EnumProperty(
        name="Pivot", default='AUTO',
        items=[('AUTO', "Auto", "Objects turn / scale around their bounding-box centre, bones around their head"),
               ('ORIGIN', "Origin", "Objects around their origin, bones around their head"),
               ('CENTER', "Centre", "Objects around their bounding-box centre, bones around their middle")],
        description="The point spins, flips, pops and squashes turn around. Apply again to use it")

    variation: bpy.props.EnumProperty(name="Variation", items=_VARIATION_ITEMS, default="1")

    auto_apply: bpy.props.BoolProperty(
        name="Apply on select", default=False,
        description="Picking a variation (list or arrows) applies it to the selected objects / bones at once")

    preview: bpy.props.EnumProperty(
        name="Preview", default="ALL",
        items=[("ENTRY", "Entry", "Preview the latest Entry clip"), ("IDLE", "Idle", "Preview the latest Idle clip, excluding the repeated border frame"),
               ("EXIT", "Exit", "Preview the latest Exit clip"), ("ALL", "All", "Preview the range containing all recorded clips")])

    live_tune: bpy.props.BoolProperty(
        name="Live", default=True,
        description="Re-apply the selected variation as soon as a Tune value changes "
                    "(only on objects / bones that already carry this variation)")


def _live_rebuild(vi):
    """Re-apply variation vi on the selected targets that already carry it - only while vi is selected."""
    ctx = bpy.context
    props = getattr(ctx.scene, "win_anim", None)
    if props is None or int(props.variation) != vi:
        return 0
    count, errors = apply_variation(ctx, vi, props, set_range=False, only_variation=vi)
    _set_error("; ".join(e for e in errors if "Select" not in e and "Switch" not in e))
    _redraw_ui()
    return count


def _settings_values(props):
    return {k: (getattr(props, k) if k == "pivot_mode" else
                int(getattr(props, k)) if k in ("fps", "entry_frames", "idle_frames", "exit_frames") else
                float(getattr(props, k))) for k in SETTING_KEYS}


def _targets_for_ui(context):
    """-> (mode, count, owners) of the current selection, cheap enough for panel drawing."""
    mode = context.mode
    if mode == 'POSE':
        bones = list(context.selected_pose_bones or [])
        return 'BONES', len(bones), sorted({pb.id_data for pb in bones}, key=lambda a: a.name)
    if mode == 'OBJECT':
        objs = list(context.selected_objects)
        return 'OBJECTS', len(objs), objs
    return 'OTHER', 0, []


def _owners_of_selection(context):
    mode, _n, owners = _targets_for_ui(context)
    return owners


def _tune_stale(scene, vi, owners=None):
    if owners is None:
        owners = _owners_of_selection(bpy.context)
    cur = _tune_snapshot(scene).get(vi)
    if cur is None:
        return False
    for o in owners:
        st = _state_of(o)
        if st.get("v") == vi and _differs(st.get("tune"), cur):
            return True
    return False


def _settings_stale(scene, props, owners=None):
    if owners is None:
        owners = _owners_of_selection(bpy.context)
    cur = _settings_values(props)
    for o in owners:
        st = _state_of(o)
        if st and _differs(st.get("settings"), cur):
            return True
    return False


# ============================================================
# ADDON: OPERATORS
# ============================================================

class WIN_ANIM_OT_apply(bpy.types.Operator):
    bl_idname = "win_anim.apply"
    bl_label = "Apply Section"
    bl_description = "Apply the selected variation's section from the current playhead without replacing keys outside its range"
    bl_options = {'REGISTER', 'UNDO'}
    variation: bpy.props.IntProperty(default=1, min=1, max=len(VARIATIONS))
    section: bpy.props.EnumProperty(items=[("ENTRY", "Entry", "Apply Entry from the current frame"),
                                           ("IDLE", "Idle", "Apply Idle from the current frame"),
                                           ("EXIT", "Exit", "Apply Exit from the current frame"),
                                           ("ALL", "All", "Apply all three sections contiguously")], default="ENTRY")

    def execute(self, context):
        props = context.scene.win_anim
        _AUTO["suppress"] = True
        try:
            if props.variation != str(self.variation):
                props.variation = str(self.variation)
        finally:
            _AUTO["suppress"] = False
        start = int(context.scene.frame_current)
        count, errors = apply_variation(context, self.variation, props, section=self.section,
                                        start_frame=start)
        _set_error("; ".join(errors))
        for error in errors:
            self.report({'ERROR'} if count == 0 else {'WARNING'}, error)
        if count == 0:
            return {'CANCELLED'}
        label = "bone(s)" if context.mode == 'POSE' else "object(s)"
        self.report({'INFO'}, "V%d %s applied to %d %s at frame %d" %
                    (self.variation, self.section.title(), count, label, start))
        for note in LAST_NOTES:
            self.report({'WARNING'}, note)
        return {'FINISHED'}


class WIN_ANIM_OT_step(bpy.types.Operator):
    bl_idname = "win_anim.step"
    bl_label = "Next / Previous Variation"
    bl_description = "Select the next / previous variation without baking; press an Apply button to create a clip"
    bl_options = {'REGISTER', 'UNDO'}
    delta: bpy.props.IntProperty(default=1)

    def execute(self, context):
        props = context.scene.win_anim
        n = len(VARIATIONS)
        props.variation = str((int(props.variation) - 1 + self.delta) % n + 1)
        return {'FINISHED'}


class WIN_ANIM_OT_clear(bpy.types.Operator):
    bl_idname = "win_anim.clear"
    bl_label = "Restore"
    bl_description = ("Remove the Win animation from the selected objects (Object Mode) or the selected bones (Pose Mode): "
                      "their pose and their earlier animation come back. Other bones are left alone")
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        try:
            n = clear_selection(context, context.scene.win_anim)
        except DirectError as err:
            self.report({'WARNING'}, str(err))
            return {'CANCELLED'}
        except RuntimeError as err:                    # a curve that cannot be restored safely: nothing was changed
            self.report({'ERROR'}, str(err))
            return {'CANCELLED'}
        if not n:
            self.report({'INFO'}, "Nothing to clear on the selection")
            return {'CANCELLED'}
        context.scene.frame_set(context.scene.frame_current)
        _set_error("")
        for note in LAST_NOTES:
            self.report({'WARNING'}, note)
        self.report({'INFO'}, "Restored %d item(s)" % n)
        return {'FINISHED'}


class WIN_ANIM_OT_reset_values(bpy.types.Operator):
    bl_idname = "win_anim.reset_values"
    bl_label = "Reset Values"
    bl_description = "Put values back to their defaults"
    bl_options = {'REGISTER', 'UNDO'}
    scope: bpy.props.EnumProperty(items=[
        ("TUNE", "Tune", "Tune values of one variation (one section when Group is set)"),
        ("SETTINGS", "Settings", "FPS, Intensity, Stagger, Loop Energy, Loop Speed, Motion Size, Pivot and section lengths"),
        ("ALL", "Everything", "Settings and the Tune values of every variation")], default="TUNE")
    variation: bpy.props.IntProperty(default=0, min=0)
    group: bpy.props.StringProperty(default="")

    @classmethod
    def description(cls, context, props):
        if props.scope == "SETTINGS":
            return "FPS, section lengths and all shared motion settings back to their defaults"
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
            msg += " - press Apply to use the Settings"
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
        _LIVE["suppress"] = True            # one rebuild after the loop, not one per value; the Live switch stays as it is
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
            _LIVE["suppress"] = False
        _schedule_tune_rebuild(self.variation)
        self.report({'INFO'}, "Pasted %d value(s)%s" % (n, (", skipped %d" % skipped) if skipped else ""))
        return {'FINISHED'}


_SECTIONS = {
    "ENTRY": "Entry",
    "IDLE": "Idle",
    "EXIT": "Exit",
    "ALL": "All",
}


def _preview_owner_names(context):
    """Return the selected Object / Pose Mode owners so preview does not jump to another target's clip."""
    if context.mode == 'POSE':
        bones = list(context.selected_pose_bones or [])
        names = {pb.id_data.name for pb in bones}
        if names:
            return names
        active = getattr(context, "active_object", None)
        return {active.name} if active is not None and active.type == 'ARMATURE' else None
    if context.mode == 'OBJECT':
        objects = list(context.selected_objects or [])
        if objects:
            return {obj.name for obj in objects}
        active = getattr(context, "active_object", None)
        return {active.name} if active is not None else None
    return None


def _records_for_preview_owners(records, owner_names):
    if not owner_names:
        return records
    owner_names = set(str(name) for name in owner_names)
    matching = []
    legacy = []
    for record in records:
        owners = record.get("owners")
        if owners:
            if owner_names.intersection(str(name) for name in owners):
                matching.append(record)
        else:
            legacy.append(record)
    # Only use unscoped records when no owner-scoped record exists for this selection.
    return matching if matching else legacy


def _preview_bounds(scene, props, section, owner_names=None):
    records = _records_for_preview_owners(_scene_clip_ranges(scene), owner_names)
    if section == "ALL":
        if records:
            return min(int(r["start"]) for r in records), max(int(r["end"]) for r in records)
        mapping, _ranges, _pairs = _make_frame_map(props, "ALL", scene.frame_current)
        return int(mapping[0][0]), int(mapping[-1][0])
    record = next((r for r in reversed(records) if r.get("section") == section), None)
    if record is not None:
        a, b = int(record["start"]), int(record["end"])
    else:
        mapping, ranges, _pairs = _make_frame_map(props, section, scene.frame_current)
        a, b = int(ranges[0]["start"]), int(ranges[0]["end"])
    if section == "IDLE":
        b = max(a, b - 1)      # last frame equals the first; omit it so playback loops seamlessly
    return a, b


def _screen_op(op, **kw):
    override = _find_view3d_override()
    if override:
        with bpy.context.temp_override(**override):
            return op(**kw)
    return op(**kw)


def _is_playing(context):
    screen = context.screen or bpy.context.screen
    return bool(screen is not None and screen.is_animation_playing)


def _set_preview_range(scene, a, b):
    scene.use_preview_range = True
    scene.frame_preview_end = b
    scene.frame_preview_start = a
    scene.frame_preview_end = b


class WIN_ANIM_OT_preview(bpy.types.Operator):
    bl_idname = "win_anim.preview"
    bl_label = "Preview Section"
    bl_description = "Play the latest applied section range (Idle omits its duplicate border frame)"
    bl_options = {'REGISTER'}
    section: bpy.props.EnumProperty(items=[(k, v, "") for k, v in _SECTIONS.items()], default="ALL")

    def execute(self, context):
        scene = context.scene
        _follow_renames(scene)
        try:
            owners = _preview_owner_names(context)
            a, b = _preview_bounds(scene, scene.win_anim, self.section, owners)
        except DirectError as err:
            self.report({'ERROR'}, str(err))
            return {'CANCELLED'}
        try:
            if _is_playing(context):
                _screen_op(bpy.ops.screen.animation_cancel, restore_frame=False)
        except Exception as err:
            print("[Win Anim] could not stop playback:", err)
        if "win_anim_preview_range" not in scene.keys():
            scene["win_anim_preview_range"] = [int(scene.use_preview_range), scene.frame_preview_start,
                                               scene.frame_preview_end]
        _set_preview_range(scene, a, max(a, b))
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
        scene = context.scene
        saved = scene.get("win_anim_preview_range")
        if saved is not None:                       # give your own preview range back
            use, a, b = saved
            _set_preview_range(scene, a, b)
            scene.use_preview_range = bool(use)
            del scene["win_anim_preview_range"]
        return {'FINISHED'}


# ============================================================
# ADDON: PANELS   -   one tab "Win Anim"
#   Win Animations   what is selected, variation, Apply, preview        (always visible)
#     Tune           the values of V45 - V50 (shown only for those)     (sub-panel)
#     Settings       intensity, stagger, loop, motion size, pivot       (sub-panel, closed)
#     Library        all 50 variations, one click each                  (sub-panel, closed)
# ============================================================

def _var_label(i):
    return VARIATIONS[i - 1][0].split("_", 1)[1].replace("_", " ")


_UI_OWNER_LIMIT = 200       # redraw stays fast with very large selections


class _WinPanel:
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Win Anim"


class VIEW3D_PT_win_animations(_WinPanel, bpy.types.Panel):
    bl_idname = "VIEW3D_PT_win_animations"
    bl_label = "Win Animations"

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        props = scene.win_anim
        mode, count, owners = _targets_for_ui(context)
        owners = owners[:_UI_OWNER_LIMIT]
        vi = int(props.variation)

        if mode == 'BONES' and count:
            layout.label(text="%d bone%s  ·  %s" % (count, "" if count == 1 else "s", owners[0].name
                                                   + (" +%d" % (len(owners) - 1) if len(owners) > 1 else "")),
                         icon=_icon('BONE_DATA'))
        elif mode == 'BONES':
            layout.label(text="Select one or more bones in Pose Mode", icon=_icon('INFO'))
        elif mode == 'OBJECTS' and count:
            layout.label(text="%d object%s selected" % (count, "" if count == 1 else "s"), icon=_icon('OBJECT_DATA'))
        elif mode == 'OBJECTS':
            layout.label(text="Select objects  (or bones in Pose Mode)", icon=_icon('INFO'))
        else:
            layout.label(text="Switch to Object Mode or Pose Mode", icon=_icon('INFO'))

        if LAST_ERROR["msg"] or LAST_NOTES:
            sig = _selection_sig(context)
            if LAST_ERROR["msg"] and LAST_ERROR["sig"] == sig:
                row = layout.row()
                row.alert = True
                row.label(text=LAST_ERROR["msg"][:100], icon=_icon('ERROR'))
            if LAST_NOTES and LAST_SIG["sig"] == sig:
                for note in LAST_NOTES[:3]:
                    row = layout.row()
                    row.scale_y = 0.8
                    row.label(text=note[:72], icon=_icon('INFO'))

        row = layout.row(align=True)
        row.scale_y = 1.3
        row.operator("win_anim.step", text="", icon=_icon('TRIA_LEFT')).delta = -1
        row.prop(props, "variation", text="")
        row.operator("win_anim.step", text="", icon=_icon('TRIA_RIGHT')).delta = 1
        desc = VARIATION_DESCRIPTIONS.get(vi, "")
        if desc:
            sub = layout.column()
            sub.scale_y = 0.8
            sub.enabled = False
            sub.label(text=desc)

        layout.separator()
        layout.label(text="Section lengths (frames)")
        row = layout.row(align=True)
        row.prop(props, "entry_frames", text="Entry")
        row.prop(props, "idle_frames", text="Idle")
        row.prop(props, "exit_frames", text="Exit")
        info = layout.row()
        info.enabled = False
        info.label(text="Apply at frame %d" % scene.frame_current)

        row = layout.row(align=True)
        row.scale_y = 1.35
        row.enabled = bool(count)
        for section, label in (("ENTRY", "Entry"), ("IDLE", "Idle"), ("EXIT", "Exit")):
            op = row.operator("win_anim.apply", text=label, icon=_icon('PLAY'))
            op.variation, op.section = vi, section

        restore = layout.row()
        restore.scale_y = 1.15
        restore.enabled = bool(count)
        restore.operator("win_anim.clear", text="Restore", icon=_icon('LOOP_BACK'))

        layout.separator()
        row = layout.row(align=True)
        row.scale_y = 1.1
        for section in ("ENTRY", "IDLE", "EXIT", "ALL"):
            row.operator("win_anim.preview", text=_SECTIONS[section],
                         depress=(props.preview == section)).section = section
        row.operator("win_anim.stop", text="", icon=_icon('PAUSE'))
        ranges = _records_for_preview_owners(
            _scene_clip_ranges(scene), _preview_owner_names(context))
        if ranges:
            latest = ranges[-1]
            info = layout.row()
            info.enabled = False
            info.label(text="Latest: %s  %d-%d  ·  V%d" %
                       (latest["section"].title(), latest["start"], latest["end"], latest.get("variation", 0)))


class VIEW3D_PT_win_anim_tune(_WinPanel, bpy.types.Panel):
    bl_idname = "VIEW3D_PT_win_anim_tune"
    bl_label = "Tune"
    bl_parent_id = "VIEW3D_PT_win_animations"

    @classmethod
    def poll(cls, context):
        props = getattr(context.scene, "win_anim", None)
        return props is not None and int(props.variation) in TUNE_SPECS

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        props = scene.win_anim
        vi = int(props.variation)
        specs = TUNE_SPECS.get(vi)
        grp = _tune_group(scene, vi)
        if not specs or grp is None:
            layout.label(text="Tune data missing - re-enable the add-on", icon=_icon('ERROR'))
            return

        head = layout.row(align=True)
        head.prop(props, "live_tune", text="Live", toggle=True)
        head.operator("win_anim.tune_copy", text="", icon=_icon('COPYDOWN')).variation = vi
        head.operator("win_anim.tune_paste", text="", icon=_icon('PASTEDOWN')).variation = vi
        op = head.operator("win_anim.reset_values", text="", icon=_icon('LOOP_BACK'))
        op.scope, op.variation, op.group = "TUNE", vi, ""

        for gkey, gtitle in TUNE_GROUPS:
            items = [p for p in specs if p["group"] == gkey]
            if not items:
                continue
            if hasattr(layout, "panel"):                       # collapsible sections (Blender 4.1+)
                header, body = layout.panel("win_tune_%d_%s" % (vi, gkey), default_closed=(gkey == "MISC"))
                header.label(text=gtitle)
            else:
                body = layout.box()
                body.label(text=gtitle)
            if body is None:                                   # section is folded
                continue
            col = body.column(align=True)
            col.use_property_split = True
            col.use_property_decorate = False
            for p in items:
                col.prop(grp, p["key"], slider=(p["kind"] == "float"))


class VIEW3D_PT_win_anim_settings(_WinPanel, bpy.types.Panel):
    bl_idname = "VIEW3D_PT_win_anim_settings"
    bl_label = "Settings"
    bl_parent_id = "VIEW3D_PT_win_animations"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False
        props = context.scene.win_anim
        col = layout.column(align=True)
        col.prop(props, "intensity", slider=True)
        col.prop(props, "stagger", slider=True)
        col.prop(props, "loop_energy", slider=True)
        col.prop(props, "loop_speed", slider=True)
        col = layout.column(align=True)
        col.prop(props, "motion_size")
        col.prop(props, "pivot_mode")
        layout.prop(props, "fps")
        op = layout.operator("win_anim.reset_values", text="Reset Settings")
        op.scope = "SETTINGS"


class VIEW3D_PT_win_anim_library(_WinPanel, bpy.types.Panel):
    bl_idname = "VIEW3D_PT_win_anim_library"
    bl_label = "Library"
    bl_parent_id = "VIEW3D_PT_win_animations"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        props = context.scene.win_anim
        _mode, _count, owners = _targets_for_ui(context)
        latest = {str(_state_of(o).get("v")) for o in owners[:_UI_OWNER_LIMIT]}
        col = layout.column(align=True)
        for k in range(1, len(VARIATIONS) + 1):
            row = col.row(align=True)
            row.label(text="", icon=_icon('CHECKMARK' if str(k) in latest else 'DOT'))
            row.prop_enum(props, "variation", str(k), text="%d   %s" % (k, _var_label(k)))


# ============================================================
# REGISTER
# ============================================================

_classes = tuple(_TUNE_CLASSES) + (
    WinAnimTune,
    WinAnimProps,
    WIN_ANIM_OT_apply,
    WIN_ANIM_OT_step,
    WIN_ANIM_OT_clear,
    WIN_ANIM_OT_preview,
    WIN_ANIM_OT_stop,
    WIN_ANIM_OT_reset_values,
    WIN_ANIM_OT_tune_copy,
    WIN_ANIM_OT_tune_paste,
    VIEW3D_PT_win_animations,
    VIEW3D_PT_win_anim_settings,
    VIEW3D_PT_win_anim_library,
)

# classes of the rig version (v2.x) that may still be registered when this file is run again
_LEGACY_CLASSES = ("WIN_ANIM_OT_build_all", "WIN_ANIM_OT_build_one", "WIN_ANIM_OT_create_rig",
                   "WIN_ANIM_OT_delete_rig", "WIN_ANIM_OT_select_rig", "WIN_ANIM_OT_preset",
                   "WIN_ANIM_MT_presets", "WIN_ANIM_OT_verify", "WIN_ANIM_OT_reset_pose",
                   "VIEW3D_PT_win_create", "VIEW3D_PT_win_anim_tune")


def _registered_candidates(name):
    """Classes called `name` that may still be registered (an older copy of this add-on, or this one).
    Property groups are not reachable through bpy.types by name, so the Python subclass lists are searched too."""
    found = []
    old = getattr(bpy.types, name, None)
    if old is not None:
        found.append(old)
    for base in (bpy.types.PropertyGroup, bpy.types.Operator, bpy.types.Panel):
        for sub in base.__subclasses__():
            if sub.__name__ == name and sub not in found:
                found.append(sub)
    return found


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
    names = [c.__name__ for c in reversed(_classes)] + list(_LEGACY_CLASSES)
    for nm in names:
        for old in _registered_candidates(nm):
            try:
                bpy.utils.unregister_class(old)
            except Exception:
                pass            # not registered (a stale or a new copy)


def register():
    ns = bpy.app.driver_namespace
    for fn in list(ns.get("win_anim_timers", ())):      # timers of an older copy of this script: cancel them
        try:
            if bpy.app.timers.is_registered(fn):
                bpy.app.timers.unregister(fn)
        except Exception:
            pass
    _unregister_existing()
    for cls in _classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.win_anim = bpy.props.PointerProperty(type=WinAnimProps)
    bpy.types.Scene.win_anim_tune = bpy.props.PointerProperty(type=WinAnimTune)
    ns["win_anim_session"] = _SESSION                    # older copies see that they are not the current one
    ns["win_anim_timers"] = [_live_tick, _picker_tick]


def unregister():
    for fn in (_live_tick, _picker_tick):
        try:
            if bpy.app.timers.is_registered(fn):
                bpy.app.timers.unregister(fn)
        except Exception:
            pass
    _LIVE["pending"].clear()
    _LIVE["suppress"] = False
    ns = bpy.app.driver_namespace
    if ns.get("win_anim_session") is _SESSION:
        ns.pop("win_anim_session", None)
        ns.pop("win_anim_timers", None)
    if hasattr(bpy.types.Scene, "win_anim_tune"):
        del bpy.types.Scene.win_anim_tune
    if hasattr(bpy.types.Scene, "win_anim"):
        del bpy.types.Scene.win_anim
    for cls in reversed(_classes):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass


if __name__ == "__main__":
    register()
