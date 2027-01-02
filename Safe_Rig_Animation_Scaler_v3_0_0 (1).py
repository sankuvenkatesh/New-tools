bl_info = {
    "name": "Safe Rig & Animation Scaler",
    "author": "Venkatesh Sanku",
    "version": (3, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar (N) > Safe Scaler",
    "description": (
        "Production-safe, slot-aware Armature & Mesh scaler with preflight validation, "
        "transactional rollback, and Blender 5.2.4 LTS support"
    ),
    "category": "Animation",
}

from dataclasses import dataclass, field
import uuid
import bpy
import ast
import re
import textwrap
import dataclasses
from mathutils import Matrix, Vector


# =====================================================================
# 1. Blender Version & Action API Compatibility (4.2 - 5.2.4 LTS+)
# =====================================================================

MIN_BLENDER_VERSION = (4, 2, 0)
RECOMMENDED_BLENDER_VERSION = (5, 2, 0)


def get_blender_version():
    return tuple(getattr(bpy.app, "version", (0, 0, 0)))


def has_slotted_actions():
    return hasattr(bpy.types, "ActionSlot") or get_blender_version() >= (4, 4, 0)


def get_api_mode_label():
    ver = get_blender_version()
    ver_str = ".".join(str(v) for v in ver)
    mode = "Slotted Actions (5.x)" if has_slotted_actions() else "Legacy Actions (4.x)"
    return f"Blender {ver_str} | {mode}"


def clean_slot_name(slot):
    if slot is None:
        return ""
    name = getattr(slot, "name_display", "") or ""
    if name:
        return name
    ident = getattr(slot, "identifier", "") or getattr(slot, "name", "")
    if len(ident) > 2 and ident[:2].isupper():
        return ident[2:]
    return ident


def get_slot_handle(slot):
    return None if slot is None else getattr(slot, "handle", None)


def get_slot_by_handle(action, handle):
    if action is None or handle is None:
        return None
    for slot in getattr(action, "slots", ()):
        if getattr(slot, "handle", None) == handle:
            return slot
    return None


def _same_slot(a, b):
    if a is b:
        return True
    if a is None or b is None:
        return False
    ah, bh = get_slot_handle(a), get_slot_handle(b)
    if ah is not None and bh is not None:
        return ah == bh
    return (_slot_identifier(a) == _slot_identifier(b) and
            getattr(a, "target_id_type", None) == getattr(b, "target_id_type", None))


def get_action_slots(action):
    if action is None:
        return []
    if hasattr(action, "slots"):
        slots = list(action.slots)
        if slots:
            return slots
    return [None]


def get_anim_data_slot(anim_data):
    if anim_data is None:
        return None
    slot = getattr(anim_data, "action_slot", None)
    if slot is not None:
        return slot
    handle = getattr(anim_data, "action_slot_handle", None)
    if handle is not None and getattr(anim_data, "action", None) is not None:
        return get_slot_by_handle(anim_data.action, handle)
    return None


def set_anim_data_slot(anim_data, slot):
    """Assign or explicitly clear the active ActionSlot."""
    if anim_data is None:
        return
    if hasattr(anim_data, "action_slot"):
        try:
            anim_data.action_slot = slot
            return
        except Exception:
            pass
    if hasattr(anim_data, "action_slot_handle"):
        try:
            anim_data.action_slot_handle = get_slot_handle(slot) if slot else 0
        except Exception:
            pass


def get_nla_strip_slot(strip):
    if strip is None:
        return None
    slot = getattr(strip, "action_slot", None)
    if slot is not None:
        return slot
    handle = getattr(strip, "action_slot_handle", None)
    if handle is not None and getattr(strip, "action", None) is not None:
        return get_slot_by_handle(strip.action, handle)
    return None


def set_nla_strip_slot(strip, slot):
    """Assign or explicitly clear an NLA strip ActionSlot."""
    if strip is None:
        return
    if hasattr(strip, "action_slot"):
        try:
            strip.action_slot = slot
            return
        except Exception:
            pass
    if hasattr(strip, "action_slot_handle"):
        try:
            strip.action_slot_handle = get_slot_handle(slot) if slot else 0
        except Exception:
            pass


def iter_nla_action_strips(anim_data):
    """Yield action-bearing strips at any depth, including strips inside META strips."""
    if anim_data is None:
        return
    for track in getattr(anim_data, "nla_tracks", ()):
        stack = list(getattr(track, "strips", ()))
        while stack:
            strip = stack.pop()
            children = getattr(strip, "strips", None)
            if children is not None:
                stack.extend(list(children))
            if getattr(strip, "action", None) is not None:
                yield strip


def _slot_identifier(slot):
    if slot is None:
        return ""
    return str(getattr(slot, "identifier", "") or "")


def find_corresponding_slot(source_slot, copied_action):
    """Match a copied ActionSlot by stable identifier before display name."""
    if source_slot is None or copied_action is None:
        return None
    slots = list(getattr(copied_action, "slots", ()))
    ident = _slot_identifier(source_slot)
    target_type = getattr(source_slot, "target_id_type", None)
    if ident:
        for slot in slots:
            if _slot_identifier(slot) == ident:
                return slot
    display = clean_slot_name(source_slot)
    matches = [s for s in slots if clean_slot_name(s) == display]
    if target_type is not None:
        typed = [s for s in matches if getattr(s, "target_id_type", None) == target_type]
        if len(typed) == 1:
            return typed[0]
    if len(matches) == 1:
        return matches[0]
    return None


def iter_slot_fcurves(action, slot=None):
    """Yield unique F-Curves from exactly one ActionSlot; never fan out over slots."""
    if action is None:
        return

    if hasattr(action, "layers"):
        slots = list(getattr(action, "slots", ()))
        if slot is None:
            # A multi-slot Action without an explicit binding is ambiguous. Returning
            # every channelbag here would silently edit unrelated rigs.
            if len(slots) != 1:
                return
            slot = slots[0]
        target_handle = get_slot_handle(slot)
        target_ident = _slot_identifier(slot)
        seen = set()
        for layer in action.layers:
            for strip in getattr(layer, "strips", ()):
                bags = getattr(strip, "channelbags", None)
                matched_any = False
                if bags is not None:
                    for bag in bags:
                        bag_slot = getattr(bag, "slot", None)
                        bag_handle = getattr(bag, "slot_handle", None)
                        is_match = (
                            bag_slot is slot
                            or (target_handle is not None and bag_handle == target_handle)
                            or (bag_slot is not None and target_ident and
                                _slot_identifier(bag_slot) == target_ident)
                        )
                        if not is_match:
                            continue
                        matched_any = True
                        for fc in getattr(bag, "fcurves", ()):
                            ptr = fc.as_pointer() if hasattr(fc, "as_pointer") else id(fc)
                            if ptr not in seen:
                                seen.add(ptr)
                                yield fc
                # Some Blender builds expose channelbag(slot) without an enumerable
                # channelbags collection. This is read-only: ensure is never requested.
                if not matched_any and slot is not None and hasattr(strip, "channelbag"):
                    try:
                        bag = strip.channelbag(slot)
                    except Exception:
                        bag = None
                    if bag is not None:
                        for fc in getattr(bag, "fcurves", ()):
                            ptr = fc.as_pointer() if hasattr(fc, "as_pointer") else id(fc)
                            if ptr not in seen:
                                seen.add(ptr)
                                yield fc
    elif hasattr(action, "fcurves"):
        if slot is None:
            yield from action.fcurves


def is_pose_bone_location(data_path):
    return (
        data_path.startswith("pose.bones[")
        and (data_path.endswith('\"].location') or data_path.endswith("'].location"))
    )


def extract_pose_bone_name(data_path):
    if data_path.startswith('pose.bones[\"'):
        end = data_path.find('\"]', 12)
        return data_path[12:end] if end != -1 else None
    if data_path.startswith("pose.bones['"):
        end = data_path.find("']", 12)
        return data_path[12:end] if end != -1 else None
    return None


def is_object_rotation_path(data_path):
    return data_path in ("rotation_euler", "rotation_quaternion", "rotation_axis_angle")


def is_object_scale_path(data_path):
    return data_path == "scale"


def is_object_location_path(data_path):
    return data_path in ("location", "delta_location")


def is_id_linked(id_block):
    return id_block is not None and getattr(id_block, "library", None) is not None


def is_id_override(id_block):
    return id_block is not None and getattr(id_block, "override_library", None) is not None


# =====================================================================
# 2. Target Discovery, Slot-Aware Ownership & Preflight Validation
# =====================================================================

@dataclass
class SlotTask:
    action: object
    slot: object
    slot_handle: object
    slot_name: str
    target_owners: list = field(default_factory=list)
    external_users: list = field(default_factory=list)
    match_reason: str = ""
    has_bone_loc: bool = False
    has_obj_loc: bool = False
    has_bbone: bool = False
    has_delta_scale: bool = False
    has_obj_rot: bool = False
    has_obj_scale: bool = False
    bone_loc_count: int = 0
    obj_loc_count: int = 0
    needs_isolation: bool = False
    skip_reason: str = ""

    @property
    def key(self):
        return (self.action, self.slot_handle)


@dataclass
class PreflightReport:
    status: str = "READY"
    targets: list = field(default_factory=list)
    skipped_linked_objects: list = field(default_factory=list)
    override_objects: list = field(default_factory=list)
    non_uniform_objects: list = field(default_factory=list)
    slot_tasks: list = field(default_factory=list)
    skipped_linked_actions: list = field(default_factory=list)
    shared_slot_conflicts: list = field(default_factory=list)
    multi_owner_loc_conflicts: list = field(default_factory=list)
    animated_obj_channels: dict = field(default_factory=dict)
    driver_notices: list = field(default_factory=list)
    read_objects: set = field(default_factory=set)
    delta_objects: set = field(default_factory=set)
    warnings: list = field(default_factory=list)
    errors: list = field(default_factory=list)

    def format_summary_lines(self):
        lines = []
        arms = sum(1 for o in self.targets if o.type == 'ARMATURE')
        meshes = sum(1 for o in self.targets if o.type == 'MESH')
        active_tasks = [t for t in self.slot_tasks if not t.skip_reason]
        unique_acts = {t.action for t in active_tasks}
        bone_fc = sum(t.bone_loc_count for t in active_tasks)
        obj_fc = sum(t.obj_loc_count for t in active_tasks)
        lines.append(f"Status: {self.status}")
        lines.append(f"Targets: {len(self.targets)} ({arms} Rig, {meshes} Mesh)")
        lines.append(f"Slots: {len(active_tasks)} across {len(unique_acts)} Action(s)")
        lines.append(f"Location F-Curves: {bone_fc} Bone, {obj_fc} Object")
        if self.skipped_linked_objects:
            lines.append(f"Skipped Linked Objects: {len(self.skipped_linked_objects)}")
        if self.skipped_linked_actions:
            lines.append(f"Skipped Linked Actions: {len(self.skipped_linked_actions)}")
        for err in self.errors:
            lines.append(f"[ERROR] {err}")
        for warn in self.warnings:
            lines.append(f"[WARN] {warn}")
        return lines


def collect_target_objects(context, include_linked=True):
    selected = list(getattr(context, "selected_objects", ()))
    active = getattr(context, "active_object", None)
    if not selected and active is not None:
        selected = [active]
    targets, seen = [], set()

    def add_obj(obj):
        if obj is not None and obj not in seen:
            seen.add(obj)
            targets.append(obj)

    for obj in selected:
        add_obj(obj)
    if include_linked:
        changed = True
        while changed:
            changed = False
            armatures = {o for o in targets if o.type == 'ARMATURE'}
            for obj in bpy.data.objects:
                if obj in seen:
                    continue
                if obj.parent in seen:
                    add_obj(obj)
                    changed = True
                    continue
                if armatures and getattr(obj, "modifiers", None):
                    if any(m.type == 'ARMATURE' and getattr(m, "object", None) in armatures
                           for m in obj.modifiers):
                        add_obj(obj)
                        changed = True
    return targets


def _resolve_owner_slot(action, slot):
    if slot is not None:
        return slot
    slots = get_action_slots(action)
    return slots[0] if len(slots) == 1 else None


def _index_scene_slot_usage():
    usage = {}

    def record(act, slot, obj):
        if act is not None:
            usage.setdefault((act, get_slot_handle(slot)), set()).add(obj)

    for obj in bpy.data.objects:
        ad = getattr(obj, "animation_data", None)
        if not ad:
            continue
        if ad.action is not None:
            record(ad.action, _resolve_owner_slot(ad.action, get_anim_data_slot(ad)), obj)
        for strip in iter_nla_action_strips(ad):
            act = strip.action
            record(act, _resolve_owner_slot(act, get_nla_strip_slot(strip)), obj)
    return usage


def _inspect_slot_fcurves(task):
    for fc in iter_slot_fcurves(task.action, task.slot):
        dp = fc.data_path
        if is_pose_bone_location(dp):
            task.has_bone_loc = True
            task.bone_loc_count += 1
        elif is_bbone_curve_path(dp):
            task.has_bbone = True
        elif dp == "delta_scale":
            task.has_delta_scale = True
        elif is_object_location_path(dp):
            task.has_obj_loc = True
            task.obj_loc_count += 1
        elif is_object_rotation_path(dp):
            task.has_obj_rot = True
        elif is_object_scale_path(dp):
            task.has_obj_scale = True


def _get_action_slot_pose_bones(action, slot):
    return {bn for fc in iter_slot_fcurves(action, slot)
            if (bn := extract_pose_bone_name(fc.data_path))}


def analyze_operation(context, props):
    report = PreflightReport()
    ver = get_blender_version()
    if ver < MIN_BLENDER_VERSION:
        report.warnings.append(
            f"Blender {'.'.join(map(str, ver))} is older than recommended 4.2+; verify results."
        )

    raw_targets = collect_target_objects(context, include_linked=props.include_linked)
    if not raw_targets:
        report.status = "BLOCKED"
        report.errors.append("No objects selected. Select an Armature or Object first.")
        return report

    editable_targets = []
    for obj in raw_targets:
        if is_id_linked(obj):
            report.skipped_linked_objects.append(obj)
            report.warnings.append(f"Skipped linked object '{obj.name}' (read-only library data).")
            continue
        if is_id_override(obj):
            report.override_objects.append(obj)
            if not getattr(props, "allow_library_overrides", False):
                report.warnings.append(
                    f"Skipped library-override object '{obj.name}' (enable 'Allow Library Overrides' to include)."
                )
                continue
            report.warnings.append(f"Library-override object '{obj.name}' included; local overrides only.")
        if obj.data is not None and is_id_linked(obj.data):
            if props.apply_location or props.apply_rotation or props.apply_scale:
                report.warnings.append(
                    f"Object '{obj.name}' uses linked data '{obj.data.name}'; transform application will be skipped for its data."
                )
        sx, sy, sz = (abs(v) for v in obj.scale)
        if max(sx, sy, sz) > 1e-6 and (
            abs(sx - sy) > 1e-3 or abs(sy - sz) > 1e-3 or abs(sx - sz) > 1e-3
        ):
            report.non_uniform_objects.append(obj)
            report.warnings.append(
                f"Object '{obj.name}' has non-uniform scale ({obj.scale[0]:.3f}, {obj.scale[1]:.3f}, {obj.scale[2]:.3f})."
            )
        editable_targets.append(obj)

    report.targets = editable_targets
    if not editable_targets:
        report.status = "BLOCKED"
        report.errors.append("All selected objects are read-only linked/override data.")
        return report

    target_set = set(editable_targets)
    target_by_name = {o.name: o for o in editable_targets}
    scene_usage = _index_scene_slot_usage()
    task_map = {}

    def register_slot_task(act, slot, owner_obj, reason):
        if act is None:
            return
        if is_id_linked(act):
            if act not in report.skipped_linked_actions:
                report.skipped_linked_actions.append(act)
                report.warnings.append(f"Skipped linked Action '{act.name}' (read-only).")
            return
        slot = _resolve_owner_slot(act, slot)
        slots = list(getattr(act, "slots", ()))
        ambiguous = hasattr(act, "layers") and len(slots) > 1 and slot is None
        handle = get_slot_handle(slot)
        key = (act, handle)
        if key not in task_map:
            task_map[key] = SlotTask(
                action=act, slot=slot, slot_handle=handle,
                slot_name=clean_slot_name(slot) if slot else "<Unbound / Legacy>",
                match_reason=reason,
            )
        task = task_map[key]
        if ambiguous:
            task.skip_reason = "Action has multiple slots but this owner has no explicit slot binding."
            report.warnings.append(
                f"Skipped ambiguous Action '{act.name}' for '{getattr(owner_obj, 'name', 'unknown owner')}': no explicit slot binding."
            )
        if owner_obj is not None and owner_obj not in task.target_owners:
            task.target_owners.append(owner_obj)

    # Explicitly assigned Active Actions and NLA strips.
    for obj in editable_targets:
        ad = getattr(obj, "animation_data", None)
        if not ad:
            continue
        if ad.action is not None:
            register_slot_task(ad.action, get_anim_data_slot(ad), obj, "Active Action")
        for strip in iter_nla_action_strips(ad):
            register_slot_task(strip.action, get_nla_strip_slot(strip), obj, "NLA Strip")

    scope = props.action_scope
    if scope == 'ALL_FILE':
        for act in bpy.data.actions:
            for slot in get_action_slots(act):
                cname = clean_slot_name(slot)
                register_slot_task(act, slot, target_by_name.get(cname), "All File Actions")
    elif scope == 'MATCHING':
        for act in bpy.data.actions:
            if not hasattr(act, "slots") or not len(act.slots):
                continue
            for slot in act.slots:
                if getattr(slot, "target_id_type", 'OBJECT') != 'OBJECT':
                    continue
                cname = clean_slot_name(slot)
                if cname in target_by_name:
                    register_slot_task(act, slot, target_by_name[cname], "Exact Slot Match")

        if getattr(props, "match_unslotted_by_bones", False):
            target_rigs = [o for o in editable_targets if o.type == 'ARMATURE' and o.data]
            other_rigs = [o for o in bpy.data.objects
                          if o.type == 'ARMATURE' and o.data and o not in target_set]
            other_obj_names = {o.name for o in bpy.data.objects if o not in target_set}
            for act in bpy.data.actions:
                for slot in get_action_slots(act):
                    if (act, get_slot_handle(slot)) in task_map:
                        continue
                    if slot is not None:
                        cname = clean_slot_name(slot)
                        if cname and cname in other_obj_names:
                            continue
                    users = scene_usage.get((act, get_slot_handle(slot)), set())
                    if users - target_set:
                        continue
                    act_bones = _get_action_slot_pose_bones(act, slot)
                    if not act_bones:
                        continue
                    best_rig, best_ratio = None, 0.0
                    for rig in target_rigs:
                        rig_bones = {b.name for b in rig.data.bones}
                        ratio = len(act_bones & rig_bones) / len(act_bones)
                        if ratio >= 0.8 and ratio > best_ratio:
                            best_ratio, best_rig = ratio, rig
                    if best_rig is None:
                        continue
                    ambiguous = any(
                        len(act_bones & {b.name for b in other.data.bones}) / len(act_bones) >= best_ratio
                        for other in other_rigs
                    )
                    if ambiguous:
                        report.warnings.append(
                            f"Skipped ambiguous Action '{act.name}' (bone names also match another armature)."
                        )
                        continue
                    register_slot_task(act, slot, best_rig,
                                       f"Strict Bone Match ({int(best_ratio * 100)}%)")

    policy = getattr(props, "shared_slot_policy", 'ISOLATE')
    for task in task_map.values():
        if task.skip_reason:
            continue
        _inspect_slot_fcurves(task)
        users = scene_usage.get(task.key, set())
        # ALL_FILE deliberately includes every user of every discovered slot; those
        # users are not external conflicts and must not receive an unassigned copy.
        task.external_users = (
            [] if scope == 'ALL_FILE'
            else sorted((u for u in users if u not in target_set), key=lambda o: o.name)
        )
        for owner in task.target_owners:
            ch = report.animated_obj_channels.setdefault(owner, set())
            if task.has_obj_loc:
                ch.add("location")
            if task.has_obj_rot:
                ch.add("rotation")
            if task.has_obj_scale:
                ch.add("scale")

        if task.external_users and (task.has_bone_loc or task.has_obj_loc or task.has_bbone or task.has_delta_scale):
            ext_names = ", ".join(o.name for o in task.external_users)
            report.shared_slot_conflicts.append((task, task.external_users))
            if policy == 'BLOCK':
                report.status = "BLOCKED"
                report.errors.append(
                    f"Action '{task.action.name}' [Slot: {task.slot_name}] is shared with non-target object(s): {ext_names}."
                )
            elif policy == 'SKIP':
                task.skip_reason = f"Shared with non-target: {ext_names}"
                report.warnings.append(
                    f"Will skip '{task.action.name}' [Slot: {task.slot_name}] (shared with {ext_names})."
                )
            elif policy == 'ISOLATE':
                assigned_target_users = users & target_set
                if not assigned_target_users:
                    task.skip_reason = (
                        "Shared slot has no active/NLA assignment on a target object; "
                        "there is no safe target link to redirect to an isolated copy."
                    )
                    report.warnings.append(
                        f"Skipped shared but unassigned slot '{task.action.name}' [{task.slot_name}]; "
                        "no target Action/NLA link exists for safe isolation."
                    )
                else:
                    task.needs_isolation = True
                    report.warnings.append(
                        f"Will auto-isolate copy of '{task.action.name}' [Slot: {task.slot_name}] (shared with {ext_names})."
                    )
            else:
                report.warnings.append(
                    f"Scaling shared Action '{task.action.name}' [Slot: {task.slot_name}] also affects: {ext_names}."
                )

        if task.has_obj_loc and len(task.target_owners) > 1 and props.apply_location:
            locs = [tuple(round(v, 5) for v in o.location) for o in task.target_owners]
            if len(set(locs)) > 1:
                names = ", ".join(o.name for o in task.target_owners)
                report.multi_owner_loc_conflicts.append((task, task.target_owners))
                report.warnings.append(
                    f"Shared object-location slot '{task.action.name}' [{task.slot_name}] has owners at different locations ({names}); apply_location shift skipped for safety."
                )

    report.slot_tasks = sorted(task_map.values(), key=lambda t: (t.action.name, t.slot_name))

    for obj in editable_targets:
        ad = obj.animation_data
        for driver_curve in (ad.drivers if ad else ()):
            path = driver_curve.data_path
            channel = ("location" if path == "location" else
                       "scale" if path == "scale" else
                       "rotation" if path.startswith("rotation_") else None)
            if channel:
                report.animated_obj_channels.setdefault(obj, set()).add(channel)

    report.read_objects, channel_objects = find_read_objects()
    for obj in editable_targets:
        if obj in channel_objects:
            report.animated_obj_channels.setdefault(obj, set()).add("location")
    report.delta_objects = {
        o for o in editable_targets
        if _delta_mode(o, report.animated_obj_channels.get(o, set()))
    }

    context.view_layer.update()
    for task in list(report.slot_tasks):
        if task.skip_reason or not (task.has_bone_loc or task.has_bbone):
            continue
        owners = [o for o in task.target_owners if o.type == 'ARMATURE']
        rigs = owners or [o for o in editable_targets if o.type == 'ARMATURE']

        def factor_of(o):
            return _predict_data_factor(o, props, report.animated_obj_channels.get(o, set()))

        groups = []
        for rig in rigs:
            for group in groups:
                if not _factors_differ([group[0], factor_of(rig)]):
                    group[1].append(rig)
                    break
            else:
                groups.append((factor_of(rig), [rig]))
        if len(groups) < 2:
            continue
        if not owners:
            task.skip_reason = "Unassigned action and the selected rigs have different object scales."
            report.warnings.append(
                f"Skipped unassigned Action '{task.action.name}': selected rigs have different "
                "object scales. Select one rig at a time to scale it."
            )
            continue

        def is_linked(o):
            ad = o.animation_data
            return bool(ad) and (ad.action == task.action or any(
                st.action == task.action for st in iter_nla_action_strips(ad)))

        linked_groups = [[o for o in group if is_linked(o)] for _f, group in groups]
        linked_groups = [g for g in linked_groups if g]
        if not linked_groups:
            task.skip_reason = "Shared by rigs with different scales but not assigned to any of them."
            report.warnings.append(f"Skipped Action '{task.action.name}': assign it to a rig first.")
            continue
        others = [o for o in task.target_owners if o.type != 'ARMATURE']
        task.target_owners = linked_groups[0] + others
        for group in linked_groups[1:]:
            report.slot_tasks.append(dataclasses.replace(
                task, target_owners=group, external_users=list(task.external_users),
                needs_isolation=True))
            report.warnings.append(
                f"'{task.action.name}': {', '.join(o.name for o in group)} get their own "
                "'_Scaled' copy (different object scale)."
            )
    report.multi_owner_loc_conflicts = [
        (t, o) for t, o in report.multi_owner_loc_conflicts if len(t.target_owners) > 1]

    if props.apply_location:
        shared_data = {}
        for obj in editable_targets:
            if obj.data is not None and obj.type in DATA_OBJECT_TYPES:
                shared_data.setdefault(obj.data, []).append(obj.name)
        for names in shared_data.values():
            if len(names) > 1:
                report.warnings.append(
                    f"Linked duplicates ({', '.join(names)}): Apply Location is skipped to keep shared data."
                )

    for obj in editable_targets:
        if props.apply_scale:
            manual = sorted({m.type for m in getattr(obj, "modifiers", ())
                             if m.type in MANUAL_CHECK_MODIFIERS})
            if manual:
                report.warnings.append(f"Check manually on '{obj.name}': {', '.join(manual)} modifier(s).")
        constraint_owners = [obj.constraints]
        if obj.type == 'ARMATURE' and obj.pose:
            constraint_owners += [pb.constraints for pb in obj.pose.bones]
        if any(c.type == 'CHILD_OF' and c.target and c.target not in editable_targets
               for cons in constraint_owners for c in cons):
            report.warnings.append(
                f"'{obj.name}' has a Child Of whose target is not being scaled; select the target too."
            )

    colliders = [o.name for o in context.scene.objects
                 if o not in editable_targets and any(m.type == 'COLLISION' for m in o.modifiers)]
    for obj in editable_targets:
        kinds = {m.type for m in getattr(obj, "modifiers", ())}
        if colliders and (kinds & {'CLOTH', 'SOFT_BODY'} or obj.particle_systems):
            report.warnings.append(f"Also select the colliders: {', '.join(colliders[:4])}.")
            colliders = []
        if 'SOFT_BODY' in kinds:
            report.warnings.append(f"'{obj.name}' soft body: collisions and goal match only approximately.")
        if 'FLUID' in kinds:
            report.warnings.append(f"'{obj.name}' fluid: check its settings, Free Bake and bake again.")
        if obj.rigid_body:
            report.warnings.append(f"'{obj.name}' rigid body: gravity is global, so check the simulation.")
        if obj in report.delta_objects:
            report.warnings.append(f"'{obj.name}': scale is stored in Delta Scale (it has animated deltas).")
        names = _origin_axis_modifiers(obj)
        if names and (props.apply_location or props.apply_rotation):
            report.warnings.append(f"'{obj.name}' keeps location/rotation unapplied ({', '.join(names)}).")
        for mod in getattr(obj, "modifiers", ()):
            if mod.type == 'HOOK' and mod.object and mod.object not in editable_targets:
                report.warnings.append(f"'{obj.name}' hook object is not being scaled; select it too.")
            if (mod.type == 'DISPLACE' and mod.texture and mod.texture_coords == 'OBJECT'
                    and mod.texture_coords_object not in editable_targets):
                report.warnings.append(f"'{obj.name}' Displace coordinate object is not being scaled.")
        for _obj, mod_name, other in find_bound_modifiers([obj]):
            if other is not None and other not in editable_targets:
                report.warnings.append(f"'{mod_name}' on '{obj.name}' is bound to an unscaled object; select it too.")

    for obj, chans in report.animated_obj_channels.items():
        if "rotation" in chans and props.apply_rotation:
            report.warnings.append(
                f"'{obj.name}' has animated Object rotation: Apply Rotation will be skipped on it to prevent double-rotation."
            )
        if "location" in chans and obj.parent is not None and props.apply_location:
            report.warnings.append(
                f"'{obj.name}' is parented with animated Object location: Apply Location will be skipped on it to preserve parent-space F-Curves."
            )

    if report.status != "BLOCKED" and report.warnings:
        report.status = "WARNING"
    return report


# =====================================================================
# 3. Transaction Snapshot & Verified Rollback
# =====================================================================

def _remove_datablock_safely(data_block):
    if data_block is None or getattr(data_block, "users", 0) > 0:
        return
    for collection_name in ("meshes", "armatures", "curves", "metaballs", "lattices"):
        col = getattr(bpy.data, collection_name, None)
        if col is None:
            continue
        try:
            if data_block.name in col and col[data_block.name] == data_block:
                col.remove(data_block)
                return
        except Exception:
            continue


def _snapshot_constraints(constraints):
    records = []
    for index, con in enumerate(constraints):
        rec = {
            "con": con, "name": getattr(con, "name", ""), "index": index,
            "mute": getattr(con, "mute", False), "type": con.type, "props": {},
        }
        ctype = con.type
        if ctype == 'LIMIT_LOCATION':
            for k in ("min_x", "max_x", "min_y", "max_y", "min_z", "max_z"):
                rec["props"][k] = getattr(con, k)
        elif ctype == 'LIMIT_DISTANCE':
            rec["props"]["distance"] = con.distance
        elif ctype == 'FLOOR':
            rec["props"]["offset"] = con.offset
        elif ctype == 'STRETCH_TO':
            rec["props"]["rest_length"] = con.rest_length
        elif ctype == 'TRANSFORM':
            for k in (
                "from_min_x", "from_max_x", "from_min_y", "from_max_y", "from_min_z", "from_max_z",
                "to_min_x", "to_max_x", "to_min_y", "to_max_y", "to_min_z", "to_max_z",
            ):
                rec["props"][k] = getattr(con, k)
        elif ctype == 'ACTION':
            rec["props"]["min"] = con.min
            rec["props"]["max"] = con.max
        records.append(rec)
    return records


def _constraint_for_record(rec, live_constraints=None):
    if live_constraints is None:
        return rec["con"]
    name = rec.get("name", "")
    if name:
        for con in live_constraints:
            if getattr(con, "name", "") == name and con.type == rec["type"]:
                return con
    index = rec.get("index", -1)
    if 0 <= index < len(live_constraints):
        candidate = live_constraints[index]
        if candidate.type == rec["type"]:
            return candidate
    return None


def _restore_constraints(records, live_constraints=None):
    errors = []
    for rec in records:
        con = _constraint_for_record(rec, live_constraints)
        if con is None:
            errors.append(f"Constraint '{rec.get('name', rec['type'])}' could not be resolved")
            continue
        try:
            con.mute = rec["mute"]
            for key, value in rec["props"].items():
                setattr(con, key, value)
        except Exception as exc:
            errors.append(f"Constraint '{getattr(con, 'name', rec['type'])}': {exc}")
    return errors


def _snapshot_fcurve(fc):
    kps = [(
        kp.co.x, kp.co.y,
        kp.handle_left.x, kp.handle_left.y,
        kp.handle_right.x, kp.handle_right.y,
    ) for kp in fc.keyframe_points]
    mods = []
    for mod in fc.modifiers:
        mdata = {"mod": mod, "type": mod.type, "props": {}}
        if mod.type == 'NOISE':
            mdata["props"]["strength"] = mod.strength
        elif mod.type == 'FNGENERATOR':
            mdata["props"]["amplitude"] = mod.amplitude
            mdata["props"]["value_offset"] = mod.value_offset
        elif mod.type == 'GENERATOR':
            mdata["props"]["coefficients"] = list(mod.coefficients)
        elif mod.type == 'LIMITS':
            mdata["props"].update(min_y=mod.min_y, max_y=mod.max_y)
        elif mod.type == 'ENVELOPE':
            mdata["props"].update(
                default_value=mod.default_value, min=mod.min, max=mod.max,
                cps=[(cp.min, cp.max) for cp in mod.control_points],
            )
        mods.append(mdata)
    return {
        "fc": fc,
        "kps": kps,
        "mods": mods,
        "modifier_count": len(fc.modifiers),
    }


def _close_value(actual, expected, tolerance=1e-5):
    """Compare scalars and nested mathutils iterables with a numeric tolerance."""
    # Strings/bytes are scalar values, not iterable numeric containers.
    if isinstance(expected, (str, bytes)) or isinstance(actual, (str, bytes)):
        return actual == expected
    try:
        expected_iter = iter(expected)
    except TypeError:
        expected_iter = None
    try:
        actual_iter = iter(actual)
    except TypeError:
        actual_iter = None
    if expected_iter is not None or actual_iter is not None:
        if expected_iter is None or actual_iter is None:
            return False
        try:
            expected_values = tuple(expected_iter)
            actual_values = tuple(actual_iter)
        except Exception:
            return actual == expected
        return len(actual_values) == len(expected_values) and all(
            _close_value(a, b, tolerance)
            for a, b in zip(actual_values, expected_values)
        )
    try:
        return abs(float(actual) - float(expected)) <= tolerance
    except (TypeError, ValueError, OverflowError):
        return actual == expected


def _restore_fcurve(rec):
    errors = []
    fc = rec["fc"]
    try:
        if len(fc.keyframe_points) != len(rec["kps"]):
            errors.append(f"{fc.data_path}[{fc.array_index}]: keyframe count changed during operation")
        for kp, vals in zip(fc.keyframe_points, rec["kps"]):
            kp.co.x, kp.co.y = vals[0], vals[1]
            kp.handle_left.x, kp.handle_left.y = vals[2], vals[3]
            kp.handle_right.x, kp.handle_right.y = vals[4], vals[5]

        # Remove only modifiers appended by this transaction (the affine offset
        # generator), preserving the original modifier objects and ordering.
        while len(fc.modifiers) > rec["modifier_count"]:
            fc.modifiers.remove(fc.modifiers[-1])
        if len(fc.modifiers) < rec["modifier_count"]:
            errors.append(f"{fc.data_path}[{fc.array_index}]: an original modifier is missing")

        for mdata in rec["mods"]:
            mod, props = mdata["mod"], mdata["props"]
            if mod.type == 'GENERATOR' and "coefficients" in props:
                for i, value in enumerate(props["coefficients"]):
                    if i < len(mod.coefficients):
                        mod.coefficients[i] = value
            elif mod.type == 'ENVELOPE':
                mod.default_value = props["default_value"]
                mod.min = props["min"]
                mod.max = props["max"]
                for cp, (cmin, cmax) in zip(mod.control_points, props["cps"]):
                    cp.min, cp.max = cmin, cmax
            else:
                for key, value in props.items():
                    setattr(mod, key, value)
        fc.update()
        for kp, vals in zip(fc.keyframe_points, rec["kps"]):
            actual = (kp.co.x, kp.co.y, kp.handle_left.x, kp.handle_left.y,
                      kp.handle_right.x, kp.handle_right.y)
            if any(abs(float(a) - float(b)) > 1e-5 for a, b in zip(actual, vals)):
                errors.append(
                    f"VERIFY: {fc.data_path}[{fc.array_index}] keyframe/handle values differ after restore"
                )
                break
        if len(fc.modifiers) != rec["modifier_count"]:
            errors.append(f"VERIFY: {fc.data_path}[{fc.array_index}] modifier count differs after restore")
        for mdata in rec["mods"]:
            mod, props = mdata["mod"], mdata["props"]
            if mod.type == 'GENERATOR' and "coefficients" in props:
                if not _close_value(list(mod.coefficients), props["coefficients"]):
                    errors.append(f"VERIFY: {fc.data_path}[{fc.array_index}] Generator coefficients differ")
            elif mod.type == 'ENVELOPE':
                actual_cps = [(cp.min, cp.max) for cp in mod.control_points]
                if (not _close_value(mod.default_value, props["default_value"]) or
                    not _close_value(mod.min, props["min"]) or
                    not _close_value(mod.max, props["max"]) or
                    not _close_value(actual_cps, props["cps"])):
                    errors.append(f"VERIFY: {fc.data_path}[{fc.array_index}] Envelope values differ")
            else:
                for key, expected in props.items():
                    if not _close_value(getattr(mod, key), expected):
                        errors.append(f"VERIFY: {fc.data_path}[{fc.array_index}] modifier property {key} differs")
                        break
    except Exception as exc:
        errors.append(f"{getattr(fc, 'data_path', '<curve>')}[{getattr(fc, 'array_index', '?')}]: {exc}")
    return errors


class TransactionSnapshot:
    """Immutable original-state snapshot plus a separate working animation map."""

    def __init__(self, context, targets, slot_tasks):
        self.context = context
        self.targets = list(targets)
        self.cur_frame = context.scene.frame_current
        self.prev_mode = context.object.mode if context.object else 'OBJECT'
        self.prev_active = context.view_layer.objects.active
        self.prev_selected = list(context.selected_objects)
        self.obj_states = {}
        self.working_anim = {}
        self.created_actions = []
        self.created_data = []
        self.data_replacements = {}  # obj -> (original data, working copy, original name)
        self.idprop_states = {}      # (ID, key) -> (existed, previous value)
        self.fcurve_snapshots = []
        self._capture(slot_tasks)

    def _capture(self, slot_tasks):
        for obj in self.targets:
            ad = getattr(obj, "animation_data", None)
            anim_state = None
            if ad is not None:
                nla_strips = [
                    (strip, strip.action, get_nla_strip_slot(strip))
                    for strip in iter_nla_action_strips(ad)
                ]
                anim_state = {
                    "action": ad.action,
                    "slot": get_anim_data_slot(ad),
                    "use_nla": ad.use_nla,
                    "nla_strips": list(nla_strips),
                }
                # A separate mutable copy is used by isolation and final re-attach.
                self.working_anim[obj] = {
                    "action": ad.action,
                    "slot": get_anim_data_slot(ad),
                    "nla_strips": list(nla_strips),
                }

            pose_state, bone_constraints = None, {}
            if obj.type == 'ARMATURE' and getattr(obj, "pose", None):
                pose_state = {}
                for pb in obj.pose.bones:
                    pose_state[pb.name] = (
                        pb.location.copy(), pb.rotation_quaternion.copy(),
                        pb.rotation_euler.copy(), tuple(pb.rotation_axis_angle), pb.scale.copy(),
                    )
                    if pb.constraints:
                        bone_constraints[pb.name] = _snapshot_constraints(pb.constraints)

            self.obj_states[obj] = {
                "data": obj.data,
                "parent": obj.parent,
                "parent_type": obj.parent_type,
                "parent_bone": obj.parent_bone,
                "matrix_parent_inverse": obj.matrix_parent_inverse.copy(),
                "matrix_basis": obj.matrix_basis.copy(),
                "location": obj.location.copy(),
                "rotation_mode": obj.rotation_mode,
                "rotation_euler": obj.rotation_euler.copy(),
                "rotation_quaternion": obj.rotation_quaternion.copy(),
                "rotation_axis_angle": tuple(obj.rotation_axis_angle),
                "scale": obj.scale.copy(),
                "delta_location": Vector(obj.delta_location),
                "delta_scale": Vector(obj.delta_scale),
                "delta_rotation_euler": obj.delta_rotation_euler.copy(),
                "delta_rotation_quaternion": obj.delta_rotation_quaternion.copy(),
                "hide_viewport": obj.hide_viewport,
                "hide_get": obj.hide_get(),
                "locks": (
                    tuple(obj.lock_location), tuple(obj.lock_rotation),
                    tuple(obj.lock_scale), obj.lock_rotation_w,
                ),
                "anim": anim_state,
                "pose": pose_state,
                "obj_constraints": _snapshot_constraints(obj.constraints),
                "bone_constraints": bone_constraints,
                "child_of": [(bone, con.name, con.inverse_matrix.copy())
                             for bone, con in iter_child_of(obj)],
                "modifiers": {m.name: _modifier_distance_values(m)
                              for m in getattr(obj, "modifiers", ())},
            }

        self.hooks, self.bendy = [], []
        for obj in self.targets:
            for mod in getattr(obj, "modifiers", ()):
                if mod.type == 'HOOK':
                    self.hooks.append((obj, mod.name, mod.matrix_inverse.copy(), mod.center.copy()))
            if obj.type == 'ARMATURE' and obj.pose:
                for pb in obj.pose.bones:
                    for key in BBONE_LENGTH_PROPS:
                        self.bendy.append((obj, pb.name, key, getattr(pb, key), getattr(pb.bone, key)))
        self.driver_records = []
        self.muted_drivers = []
        self.sim_records, self.particle_records = [], []
        self.node_records, self.texture_records = [], []

        seen_fc = set()
        for task in slot_tasks:
            if task.skip_reason or task.needs_isolation:
                continue
            for fc in iter_slot_fcurves(task.action, task.slot):
                if (is_pose_bone_location(fc.data_path) or is_object_location_path(fc.data_path)
                        or is_bbone_curve_path(fc.data_path) or fc.data_path == "delta_scale"):
                    ptr = fc.as_pointer() if hasattr(fc, "as_pointer") else id(fc)
                    if ptr not in seen_fc:
                        seen_fc.add(ptr)
                        self.fcurve_snapshots.append(_snapshot_fcurve(fc))

    def remember_id_property(self, id_block, key):
        token = (id_block, key)
        if token not in self.idprop_states:
            try:
                existed = key in id_block
                self.idprop_states[token] = (existed, id_block.get(key) if existed else None)
            except Exception:
                self.idprop_states[token] = (False, None)

    def register_data_copy(self, obj, copied_data):
        original = self.obj_states[obj]["data"]
        self.data_replacements[obj] = (
            original, copied_data, original.name if original else "",
            original.as_pointer() if original else 0,
        )
        if copied_data not in self.created_data:
            self.created_data.append(copied_data)

    def restore_locks_and_visibility(self):
        errors = []
        for obj, st in self.obj_states.items():
            try:
                obj.lock_location = st["locks"][0]
                obj.lock_rotation = st["locks"][1]
                obj.lock_scale = st["locks"][2]
                obj.lock_rotation_w = st["locks"][3]
                obj.hide_viewport = st["hide_viewport"]
                obj.hide_set(st["hide_get"])
            except Exception as exc:
                errors.append(f"{obj.name} visibility/locks: {exc}")
        return errors

    def restore_selection_and_mode(self):
        errors = []
        try:
            bpy.ops.object.select_all(action='DESELECT')
        except Exception as exc:
            errors.append(f"Selection clear: {exc}")
        for obj in self.prev_selected:
            try:
                if bpy.data.objects.get(obj.name) is obj:
                    obj.select_set(True)
            except Exception as exc:
                errors.append(f"Selection restore {getattr(obj, 'name', '?')}: {exc}")
        try:
            if self.prev_active and bpy.data.objects.get(self.prev_active.name) is self.prev_active:
                self.context.view_layer.objects.active = self.prev_active
            self.context.scene.frame_set(self.cur_frame)
            self.context.view_layer.update()
        except Exception as exc:
            errors.append(f"Active object/frame restore: {exc}")
        if self.prev_mode != 'OBJECT' and self.context.object:
            try:
                bpy.ops.object.mode_set(mode=self.prev_mode)
            except Exception as exc:
                errors.append(f"Mode restore ({self.prev_mode}): {exc}")
        return errors

    def commit(self):
        """Keep working copies; reclaim orphaned originals, including fake-user-only IDs."""
        unique_originals = {ptr: orig for orig, _copy, _name, ptr
                            in self.data_replacements.values() if orig}
        # Driver variables hold no user count, so re-point them before removal.
        replaced = {}
        for original, copied, _name, _ptr in self.data_replacements.values():
            if original is not None and original.users == 0 and original not in replaced:
                replaced[original] = copied
                if getattr(original, "shape_keys", None):
                    replaced[original.shape_keys] = copied.shape_keys
        for _block, fc in _iter_driver_blocks(set(replaced)):
            for var in fc.driver.variables:
                for target in var.targets:
                    if target.id in replaced:
                        target.id = replaced[target.id]
        reclaim_names = {}
        for pointer, original in unique_originals.items():
            fake_user = bool(getattr(original, "use_fake_user", False))
            users = int(getattr(original, "users", 0))
            # Blender's users count includes the fake user. If no real object/data
            # users remain, the old ID is transaction-orphaned and can be reclaimed.
            real_users = users - (1 if fake_user else 0)
            if real_users <= 0:
                # Preserve both the original name and fake-user protection until
                # the replacement copy has safely inherited them.
                reclaim_names[pointer] = (original.name, fake_user)
                if fake_user:
                    try:
                        original.use_fake_user = False
                    except Exception:
                        reclaim_names.pop(pointer, None)
            _remove_datablock_safely(original)
        for _obj, (_original, copied, _name, key) in self.data_replacements.items():
            if copied is not None and key in reclaim_names:
                try:
                    reclaimed_name, had_fake_user = reclaim_names.pop(key)
                    copied.name = reclaimed_name
                    if had_fake_user:
                        copied.use_fake_user = True
                except Exception:
                    pass
        self.data_replacements.clear()
        self.created_data.clear()

    def rollback(self):
        """Restore original datablock identity and report any incomplete restoration."""
        errors = []
        # Drivers first: some live on working copies that are removed below.
        for driver_curve in self.muted_drivers:
            driver_curve.mute = False
        for fc, kind, expression, curve_record, names in reversed(self.driver_records):
            try:
                for var, name in names:
                    var.name = name
                fc.driver.type = kind
                fc.driver.expression = expression
                errors.extend(_restore_fcurve(curve_record))
            except Exception as exc:
                errors.append(f"Driver restore: {exc}")
        for rec in self.fcurve_snapshots:
            errors.extend(_restore_fcurve(rec))

        # Restore original data pointers before deleting any transaction-created copies.
        for obj, st in self.obj_states.items():
            original = st["data"]
            if obj.data is not original:
                try:
                    obj.data = original
                except Exception as exc:
                    errors.append(f"{obj.name} data pointer: {exc}")

        try:
            for struct, name, value in reversed(self.sim_records):
                setattr(struct, name, value)
            for psys, settings, copy in self.particle_records:
                psys.settings = settings
            for copy in {c for _p, _s, c in self.particle_records}:
                if copy.users == 0:
                    bpy.data.particles.remove(copy)
            for mod, group, created in self.node_records:
                mod.node_group = group
                for tree in created:
                    bpy.data.node_groups.remove(tree)
            for mod, coords, coords_object, helper, basis in self.texture_records:
                mod.texture_coords = coords
                mod.texture_coords_object = coords_object
                if helper is not None:
                    bpy.data.objects.remove(helper)
                else:
                    coords_object.matrix_basis = basis
        except Exception as exc:
            errors.append(f"Simulation/Nodes/Texture restore: {exc}")

        try:
            for obj, mod_name, inverse, center in self.hooks:
                obj.modifiers[mod_name].matrix_inverse = inverse
                obj.modifiers[mod_name].center = center
            for obj, bone, key, pose_value, data_value in self.bendy:
                setattr(obj.pose.bones[bone], key, pose_value)
                setattr(obj.data.bones[bone], key, data_value)
        except Exception as exc:
            errors.append(f"Hook/Bendy restore: {exc}")

        for obj, st in self.obj_states.items():
            try:
                obj.parent = st["parent"]
                obj.parent_type = st["parent_type"]
                if st["parent_type"] == 'BONE':
                    obj.parent_bone = st["parent_bone"]
                obj.matrix_parent_inverse = st["matrix_parent_inverse"]
                obj.matrix_basis = st["matrix_basis"]
                obj.rotation_mode = st["rotation_mode"]
                obj.location = st["location"]
                obj.rotation_euler = st["rotation_euler"]
                obj.rotation_quaternion = st["rotation_quaternion"]
                obj.rotation_axis_angle = st["rotation_axis_angle"]
                obj.scale = st["scale"]
                obj.delta_location = st["delta_location"]
                obj.delta_scale = st["delta_scale"]
                obj.delta_rotation_euler = st["delta_rotation_euler"]
                obj.delta_rotation_quaternion = st["delta_rotation_quaternion"]
                errors.extend(_restore_constraints(st["obj_constraints"], obj.constraints))
                for bone, con_name, inverse in st["child_of"]:
                    owner = obj.pose.bones[bone] if bone else obj
                    owner.constraints[con_name].inverse_matrix = inverse
                for mod_name, values in st["modifiers"].items():
                    mod = obj.modifiers.get(mod_name)
                    if mod is None:
                        errors.append(f"{obj.name}: modifier '{mod_name}' is missing")
                        continue
                    for key, value in values.items():
                        _set_modifier_value(mod, key, value)
            except Exception as exc:
                errors.append(f"{obj.name} object transform/parent: {exc}")

            if st["pose"] is not None and obj.type == 'ARMATURE' and getattr(obj, "pose", None):
                for bname, pvals in st["pose"].items():
                    pb = obj.pose.bones.get(bname)
                    if pb:
                        try:
                            pb.location = pvals[0]
                            pb.rotation_quaternion = pvals[1]
                            pb.rotation_euler = pvals[2]
                            pb.rotation_axis_angle = pvals[3]
                            pb.scale = pvals[4]
                        except Exception as exc:
                            errors.append(f"{obj.name}/{bname} pose: {exc}")
                for bone_name, crecs in st["bone_constraints"].items():
                    pb = obj.pose.bones.get(bone_name)
                    if pb is None:
                        errors.append(f"{obj.name}/{bone_name} constraints: pose bone missing")
                    else:
                        errors.extend(_restore_constraints(crecs, pb.constraints))

            if st["anim"] is not None:
                try:
                    ad = getattr(obj, "animation_data", None) or obj.animation_data_create()
                    ad.use_nla = st["anim"]["use_nla"]
                    ad.action = st["anim"]["action"]
                    set_anim_data_slot(ad, st["anim"]["slot"])
                    for strip, s_act, s_slot in st["anim"]["nla_strips"]:
                        strip.action = s_act
                        set_nla_strip_slot(strip, s_slot)
                except Exception as exc:
                    errors.append(f"{obj.name} animation links: {exc}")

        for (id_block, key), (existed, value) in self.idprop_states.items():
            try:
                if existed:
                    id_block[key] = value
                elif key in id_block:
                    del id_block[key]
            except Exception as exc:
                errors.append(f"{getattr(id_block, 'name', 'ID')} custom property {key}: {exc}")

        for act in self.created_actions:
            try:
                if bpy.data.actions.get(act.name) is act:
                    bpy.data.actions.remove(act, do_unlink=True)
            except Exception as exc:
                errors.append(f"Temporary Action cleanup '{getattr(act, 'name', '?')}': {exc}")
        for datablock in list(self.created_data):
            try:
                if datablock.users > 0:
                    errors.append(f"VERIFY: temporary data-block '{datablock.name}' still has users")
                else:
                    _remove_datablock_safely(datablock)
            except Exception as exc:
                errors.append(f"Temporary data cleanup: {exc}")
        self.created_data.clear()

        errors.extend(self.restore_locks_and_visibility())
        errors.extend(self.restore_selection_and_mode())

        # Verify critical identity/link invariants after attempted rollback.
        for obj, st in self.obj_states.items():
            if obj.data is not st["data"]:
                errors.append(f"VERIFY: {obj.name} data-block identity was not restored")
            if obj.parent is not st["parent"]:
                errors.append(f"VERIFY: {obj.name} parent was not restored")
            if not _close_value(obj.matrix_basis, st["matrix_basis"]):
                errors.append(f"VERIFY: {obj.name} matrix_basis differs after rollback")
            if not _close_value(obj.matrix_parent_inverse, st["matrix_parent_inverse"]):
                errors.append(f"VERIFY: {obj.name} parent inverse differs after rollback")
            if st["pose"] is not None and getattr(obj, "pose", None):
                for bone_name, pvals in st["pose"].items():
                    pb = obj.pose.bones.get(bone_name)
                    if pb is None:
                        errors.append(f"VERIFY: {obj.name}/{bone_name} pose bone missing after rollback")
                        continue
                    current_pose = (pb.location, pb.rotation_quaternion, pb.rotation_euler,
                                    tuple(pb.rotation_axis_angle), pb.scale)
                    if not _close_value(current_pose, pvals):
                        errors.append(f"VERIFY: {obj.name}/{bone_name} pose values differ after rollback")
            constraint_groups = [(st["obj_constraints"], obj.constraints)]
            if obj.type == 'ARMATURE' and getattr(obj, "pose", None):
                for bone_name, records in st["bone_constraints"].items():
                    pb = obj.pose.bones.get(bone_name)
                    constraint_groups.append((records, pb.constraints if pb else None))
            for records, live_constraints in constraint_groups:
                for rec in records:
                    con = _constraint_for_record(rec, live_constraints)
                    if con is None:
                        errors.append(f"VERIFY: constraint '{rec.get('name', rec['type'])}' missing after rollback")
                        continue
                    if getattr(con, "mute", None) != rec["mute"]:
                        errors.append(f"VERIFY: constraint '{getattr(con, 'name', rec['type'])}' mute state differs")
                    for key, expected in rec["props"].items():
                        if key == "cps":
                            continue
                        if not _close_value(getattr(con, key), expected):
                            errors.append(f"VERIFY: constraint '{getattr(con, 'name', rec['type'])}' property {key} differs")
                            break
            if st["anim"] is not None:
                ad = getattr(obj, "animation_data", None)
                if ad is None or ad.action is not st["anim"]["action"]:
                    errors.append(f"VERIFY: {obj.name} active Action was not restored")
                elif ad.use_nla != st["anim"]["use_nla"]:
                    errors.append(f"VERIFY: {obj.name} NLA evaluation state was not restored")
                elif not _same_slot(get_anim_data_slot(ad), st["anim"]["slot"]):
                    errors.append(f"VERIFY: {obj.name} active ActionSlot was not restored")
                if ad is not None:
                    for strip, expected_action, expected_slot in st["anim"]["nla_strips"]:
                        if strip.action is not expected_action:
                            errors.append(f"VERIFY: {obj.name} NLA strip Action was not restored")
                        elif not _same_slot(get_nla_strip_slot(strip), expected_slot):
                            errors.append(f"VERIFY: {obj.name} NLA strip ActionSlot was not restored")
        for obj, st in self.obj_states.items():
            for mod_name, values in st["modifiers"].items():
                mod = obj.modifiers.get(mod_name)
                current = _modifier_distance_values(mod) if mod else {}
                if mod is None or not all(
                    _close_value(current.get(key), value) for key, value in values.items()
                ):
                    errors.append(f"VERIFY: {obj.name} modifier '{mod_name}' differs after rollback")
        return errors


# =====================================================================
# 4. Core Scaling Engine (Transforms, Hierarchy, Constraints, F-Curves)
# =====================================================================

def _append_affine_offset_modifier(fc, offset):
    """Append a constant additive Generator so modifier output receives Y bias."""
    if abs(offset) <= 1e-12:
        return None
    mod = fc.modifiers.new('GENERATOR')
    mod.name = "SRS Affine Y Offset"
    mod.mode = 'POLYNOMIAL'
    # Generator order is documented with a minimum of 1; the x^1 term is zero,
    # so the resulting polynomial is a constant.
    mod.poly_order = 1
    mod.use_additive = True
    mod.coefficients[0] = float(offset)
    mod.coefficients[1] = 0.0
    mod.show_expanded = False
    return mod


def scale_fcurve_values(fc, scale_factor, pivot_val=0.0, applied_loc_shift=0.0, scale_mods=True):
    """Apply y' = S*y + bias while avoiding modifiers on clean/cycles-only curves."""
    bias = (1.0 - scale_factor) * pivot_val - applied_loc_shift
    for kp in fc.keyframe_points:
        kp.co.y *= scale_factor
        kp.handle_left.y *= scale_factor
        kp.handle_right.y *= scale_factor

    if scale_mods:
        mods = list(fc.modifiers)
        affine_mod = next((m for m in mods if (
            m.type == 'GENERATOR' and getattr(m, "name", "") == "SRS Affine Y Offset"
        )), None)
        # A clean curve or a CYCLES-only curve can receive the bias directly on
        # its keys/handles. This keeps exports and the Graph Editor free of helpers.
        needs_post_stack_offset = any(m.type != 'CYCLES' for m in mods)

        for mod in mods:
            # This helper already represents the previous transaction's post-stack
            # translation. Scale it in place, then add the new bias below.
            mtype = mod.type
            if mtype == 'NOISE':
                if getattr(mod, "blend_type", 'REPLACE') != 'MULTIPLY':
                    mod.strength *= scale_factor
            elif mtype == 'FNGENERATOR':
                mod.amplitude *= scale_factor
                mod.value_offset *= scale_factor
            elif mtype == 'GENERATOR':
                if mod.mode == 'POLYNOMIAL':
                    for i in range(len(mod.coefficients)):
                        mod.coefficients[i] *= scale_factor
                elif mod.mode == 'POLYNOMIAL_FACTORISED' and len(mod.coefficients) >= 2:
                    mod.coefficients[0] *= scale_factor
                    mod.coefficients[1] *= scale_factor
            elif mtype == 'LIMITS':
                mod.min_y *= scale_factor
                mod.max_y *= scale_factor
            elif mtype == 'ENVELOPE':
                mod.default_value *= scale_factor
                mod.min *= scale_factor
                mod.max *= scale_factor
                for cp in mod.control_points:
                    cp.min *= scale_factor
                    cp.max *= scale_factor

        if affine_mod is not None:
            # It is a constant additive polynomial, so its constant coefficient
            # is the accumulated offset. Update it instead of stacking duplicates.
            if len(affine_mod.coefficients):
                affine_mod.coefficients[0] += bias
        elif needs_post_stack_offset:
            _append_affine_offset_modifier(fc, bias)
        elif abs(bias) > 1e-12:
            for kp in fc.keyframe_points:
                kp.co.y += bias
                kp.handle_left.y += bias
                kp.handle_right.y += bias
    else:
        # Explicitly disabled modifier scaling: leave modifiers untouched and apply
        # the affine bias to authored keyframes only.
        for kp in fc.keyframe_points:
            kp.co.y += bias
            kp.handle_left.y += bias
            kp.handle_right.y += bias

    fc.update()


# Modifier properties measured in object-local distance units.
MODIFIER_DISTANCE_PROPS = {
    'SOLIDIFY': ("thickness", "nonmanifold_merge_threshold"),
    'BEVEL': ("width",),
    'ARRAY': ("constant_offset_displace", "merge_threshold"),
    'MIRROR': ("merge_threshold", "bisect_threshold"),
    'DISPLACE': ("strength",),
    'SCREW': ("screw_offset", "merge_threshold"),
    'SHRINKWRAP': ("offset", "project_limit"),
    'WELD': ("merge_threshold",),
    'REMESH': ("voxel_size",),
    'WIREFRAME': ("thickness",),
    'CAST': ("radius", "size"),
    'WARP': ("falloff_radius",),
    'HOOK': ("falloff_radius",),
    'WAVE': ("height", "width", "speed", "start_position_x", "start_position_y",
             "falloff_radius", "narrowness"),
    'BOOLEAN': ("double_threshold",),
    'DATA_TRANSFER': ("max_distance",),
    'VERTEX_WEIGHT_PROXIMITY': ("min_dist", "max_dist"),
}

# These cannot be converted reliably; the user is told to check them.
MANUAL_CHECK_MODIFIERS = {
    'MULTIRES', 'OCEAN', 'EXPLODE', 'DYNAMIC_PAINT',
}
INVERSE_DISTANCE_PROPS = {('WAVE', "narrowness")}


def _set_modifier_value(mod, key, value):
    setattr(mod, key, value)


def _modifier_distance_values(mod):
    values = {}
    for key in MODIFIER_DISTANCE_PROPS.get(mod.type, ()):
        if mod.type == 'BEVEL' and mod.offset_type == 'PERCENT':
            continue
        value = getattr(mod, key, None)
        if value is None:
            continue
        values[key] = value if isinstance(value, (int, float)) else tuple(value)
    return values


def scale_modifiers(obj, factor):
    if abs(factor - 1.0) < 1e-7:
        return 0
    count = 0
    for mod in getattr(obj, "modifiers", ()):
        values = _modifier_distance_values(mod)
        for key, value in values.items():
            if (mod.type, key) in INVERSE_DISTANCE_PROPS:
                _set_modifier_value(mod, key, value / factor)
            elif isinstance(value, tuple):
                _set_modifier_value(mod, key, tuple(v * factor for v in value))
            else:
                _set_modifier_value(mod, key, value * factor)
            count += 1
    return count


def _uniform_scale(matrix):
    x, y, z = (abs(v) for v in matrix.to_scale())
    return (x * y * z) ** (1.0 / 3.0)


DATA_OBJECT_TYPES = ('MESH', 'ARMATURE', 'CURVE', 'SURFACE', 'FONT')


def _predict_data_factor(obj, props, chans):
    """The factor execute_safe_scale will bake into obj's data (1.0 = untouched)."""
    if (not props.apply_scale or obj.type not in DATA_OBJECT_TYPES or _delta_mode(obj, chans)
            or obj.data is None or is_id_linked(obj.data)):
        return 1.0
    if "scale" in chans:
        return float(props.scale_factor)
    return _uniform_scale(obj.matrix_world) * float(props.scale_factor)


def _factors_differ(factors):
    return bool(factors) and max(factors) - min(factors) > 1e-5 * max(factors)


def _has_delta_animation(obj):
    ad = getattr(obj, "animation_data", None)
    if ad is None:
        return False
    if any(d.data_path.startswith("delta_") for d in ad.drivers):
        return True
    bound = [(ad.action, get_anim_data_slot(ad))] if ad.action else []
    bound += [(st.action, get_nla_strip_slot(st)) for st in iter_nla_action_strips(ad)]
    return any(fc.data_path.startswith("delta_")
               for act, slot in bound for fc in iter_slot_fcurves(act, slot))


def _has_deltas(obj):
    return (
        any(abs(v - 1.0) > 1e-6 for v in obj.delta_scale)
        or any(abs(v) > 1e-6 for v in obj.delta_rotation_euler)
        or any(abs(v - i) > 1e-6 for v, i in zip(obj.delta_rotation_quaternion, (1, 0, 0, 0)))
    )


def iter_child_of(obj):
    """Yield (pose bone name or None, constraint) for every Child Of on obj."""
    for con in obj.constraints:
        if con.type == 'CHILD_OF':
            yield None, con
    if obj.type == 'ARMATURE' and obj.pose:
        for pb in obj.pose.bones:
            for con in pb.constraints:
                if con.type == 'CHILD_OF':
                    yield pb.name, con


BBONE_LENGTH_PROPS = ("bbone_curveinx", "bbone_curveinz", "bbone_curveoutx", "bbone_curveoutz")


def is_bbone_curve_path(data_path):
    return data_path.startswith("pose.bones[") and data_path.rsplit(".", 1)[-1] in BBONE_LENGTH_PROPS


def scale_bendy_bones(obj, factor):
    if obj.type != 'ARMATURE' or not obj.pose or abs(factor - 1.0) < 1e-7:
        return 0
    count = 0
    for pb in obj.pose.bones:
        for bone in (pb, pb.bone):
            for key in BBONE_LENGTH_PROPS:
                value = getattr(bone, key)
                if value:
                    setattr(bone, key, value * factor)
                    count += 1
    return count


def scale_hooks(targets, bake_maps, data_factor):
    count = 0
    for obj in targets:
        for mod in getattr(obj, "modifiers", ()):
            if mod.type != 'HOOK' or mod.object not in bake_maps:
                continue
            hook = mod.object
            if hook.type == 'ARMATURE' and mod.subtarget:
                f = data_factor[hook]
                left = Matrix.Diagonal((f, f, f, 1.0))
            else:
                left = bake_maps[hook]
            mod.matrix_inverse = left @ mod.matrix_inverse @ bake_maps[obj].inverted_safe()
            mod.center = bake_maps[obj] @ mod.center
            count += 1
    return count


def curves_driving_deformation():
    """Curve objects whose point radius also scales whatever follows them."""
    found = set()
    for obj in bpy.data.objects:
        for mod in obj.modifiers:
            if mod.type == 'CURVE' and mod.object and mod.object.data.use_radius:
                found.add(mod.object)
        if obj.type == 'ARMATURE' and obj.pose:
            for pb in obj.pose.bones:
                for con in pb.constraints:
                    if con.type == 'SPLINE_IK' and con.target and con.use_curve_radius:
                        found.add(con.target)
    return found


def keep_curve_radius(curve, factor):
    """Move the applied scale from point radius to the curve's own thickness."""
    if abs(factor - 1.0) < 1e-7:
        return
    for spline in curve.splines:
        for point in (spline.bezier_points if spline.type == 'BEZIER' else spline.points):
            point.radius /= factor
    curve.bevel_depth *= factor
    curve.extrude *= factor


BIND_OPERATORS = {
    'SURFACE_DEFORM': ("surfacedeform_bind", "is_bound", "target"),
    'MESH_DEFORM': ("meshdeform_bind", "is_bound", "object"),
    'CORRECTIVE_SMOOTH': ("correctivesmooth_bind", "is_bind", None),
    'LAPLACIANDEFORM': ("laplaciandeform_bind", "is_bind", None),
}


def find_bound_modifiers(targets):
    found = []
    for obj in targets:
        for mod in getattr(obj, "modifiers", ()):
            info = BIND_OPERATORS.get(mod.type)
            if not info or not getattr(mod, info[1]):
                continue
            if mod.type == 'CORRECTIVE_SMOOTH' and mod.rest_source != 'BIND':
                continue
            found.append((obj, mod.name, getattr(mod, info[2]) if info[2] else None))
    return found


def rebind_modifiers(context, bound, targets, bake_maps):
    """Re-create bind data at rest pose / Basis shape. Returns (count, warnings)."""
    identity = Matrix.Identity(4)

    def changed(o):
        return o in bake_maps and any(
            abs(bake_maps[o][r][c] - identity[r][c]) > 1e-6 for r in range(4) for c in range(4))

    todo = [(o, n, t) for o, n, t in bound if changed(o) or changed(t)]
    if not todo:
        return 0, []
    warnings, count = [], 0
    rigs = [(o.data, o.data.pose_position) for o in targets if o.type == 'ARMATURE']
    meshes = {m for o, _n, t in todo for m in (o, t)
              if m is not None and m.type == 'MESH' and m.data.shape_keys}
    keys = [(m, m.show_only_shape_key, m.active_shape_key_index) for m in meshes]
    try:
        for data, _old in rigs:
            data.pose_position = 'REST'
        for m in meshes:
            m.show_only_shape_key = True
            m.active_shape_key_index = 0
        context.view_layer.update()
        for obj, mod_name, _target in todo:
            mod = obj.modifiers[mod_name]
            op_name, flag, _attr = BIND_OPERATORS[mod.type]
            operator = getattr(bpy.ops.object, op_name)
            hidden = obj.hide_get()
            try:
                obj.hide_set(False)
                with context.temp_override(object=obj, active_object=obj):
                    operator(modifier=mod_name)
                    operator(modifier=mod_name)
                if getattr(mod, flag):
                    count += 1
                    warnings.append(f"Re-bound '{mod_name}' on '{obj.name}' at rest pose; check the deformation.")
                else:
                    warnings.append(f"Could not re-bind '{mod_name}' on '{obj.name}'; bind it again manually.")
            except Exception as exc:
                warnings.append(f"Re-bind '{mod_name}' on '{obj.name}' failed ({exc}); bind it again manually.")
            finally:
                obj.hide_set(hidden)
    finally:
        for data, old in rigs:
            data.pose_position = old
        for m, only, index in keys:
            m.show_only_shape_key = only
            m.active_shape_key_index = index
        context.view_layer.update()
    return count, warnings


def _iter_driver_blocks(skip):
    names = ("objects", "meshes", "shape_keys", "armatures", "curves", "lattices",
             "materials", "lights", "cameras", "node_groups", "worlds", "scenes")
    for name in names:
        for block in getattr(bpy.data, name):
            trees = [block]
            if name in {"materials", "worlds", "lights"} and block.node_tree:
                trees.append(block.node_tree)
            for item in trees:
                if item in skip or is_id_linked(item) or not item.animation_data:
                    continue
                for fc in item.animation_data.drivers:
                    yield item, fc


def _constraint_path_factor(block, path, world, local):
    match = re.match(r'(.*constraints\[".*?"\])\.(\w+)$', path)
    if not match:
        return 1.0
    prop = match.group(2)
    if prop not in {"distance", "offset", "rest_length", "min_x", "min_y", "min_z",
                    "max_x", "max_y", "max_z"}:
        return 1.0
    try:
        con = block.path_resolve(match.group(1))
    except ValueError:
        return 1.0
    if con.type not in {'LIMIT_LOCATION', 'LIMIT_DISTANCE', 'FLOOR', 'STRETCH_TO'}:
        return 1.0
    if con.type == 'STRETCH_TO':
        return local
    return world if con.owner_space == 'WORLD' else local


def _driven_factor(block, path, targets, data_factor, S):
    """How much the value written by a driver has to grow."""
    if not isinstance(block, bpy.types.Object) or block not in targets:
        return 1.0
    local = data_factor[block]
    if path in {"location", "delta_location", "delta_scale"}:
        return S
    if is_pose_bone_location(path) or is_bbone_curve_path(path):
        return local
    match = re.match(r'modifiers\["(.*?)"\]\.(\w+)$', path)
    if match:
        mod = block.modifiers.get(match.group(1))
        if mod and match.group(2) in MODIFIER_DISTANCE_PROPS.get(mod.type, ()):
            return 1.0 / local if (mod.type, match.group(2)) in INVERSE_DISTANCE_PROPS else local
        return 1.0
    return _constraint_path_factor(block, path, S, local)


def _variable_factor(var, targets, data_factor, S, data_owner):
    """How much the value read by a driver variable has grown (1.0 = unchanged)."""
    def obj_factor(target, space_matters=True):
        obj = target.id
        if obj not in targets:
            return 1.0
        if space_matters and target.transform_space == 'WORLD_SPACE':
            return S
        if target.bone_target and obj.type == 'ARMATURE':
            return data_factor[obj]
        return S

    if var.type == 'TRANSFORMS':
        target = var.targets[0]
        return obj_factor(target) if target.transform_type.startswith('LOC') else 1.0
    if var.type == 'LOC_DIFF':
        factors = [obj_factor(t) for t in var.targets]
        if all(t.id in targets for t in var.targets):
            return S if _factors_differ(factors) else factors[0]
        if any(t.id in targets for t in var.targets):
            return None
        return 1.0
    if var.type == 'SINGLE_PROP':
        target = var.targets[0]
        block, path = target.id, target.data_path
        if block is None:
            return 1.0
        if block in data_owner:
            tail = re.search(r'\.(head|tail|head_local|tail_local|length|co)(\[\d\])?$', path)
            return data_factor[data_owner[block]] if tail else 1.0
        if block not in targets:
            return 1.0
        if re.match(r'pose\.bones\[.*?\]\.(location|head|tail|length|bbone_curve\w+)', path):
            return data_factor[block]
        if re.match(r'(delta_)?location|dimensions', path):
            return S
    return 1.0


def adjust_drivers(targets, data_factor, S, skip_blocks, data_owner, records, notes):
    """Rewrite drivers so they give the same (scaled) result after scaling."""
    target_set = set(targets)
    count = 0
    for block, fc in _iter_driver_blocks(skip_blocks):
        driver = fc.driver
        outputs = _driven_factor(block, fc.data_path, target_set, data_factor, S)
        inputs = {}
        for var in driver.variables:
            factor = _variable_factor(var, target_set, data_factor, S, data_owner)
            if factor is None:
                notes.append(f"Driver on '{block.name}' measures to an unscaled object; check it.")
            elif abs(factor - 1.0) > 1e-7:
                inputs[var.name] = factor
        scripted = driver.type == 'SCRIPTED'
        python_expression, python_changed = None, False
        if scripted and re.search(r'\bbpy\.|\bself\b', driver.expression):
            bone = re.match(r'pose\.bones\[', fc.data_path) is not None
            python_expression, python_changed = _rewrite_python_reads(
                driver.expression, target_set, data_factor, S, (block, bone))
            if not python_changed:
                notes.append(f"Driver on '{block.name}' uses Python; check it.")
        if not inputs and not python_changed and abs(outputs - 1.0) < 1e-7:
            continue

        names = [v.name for v in driver.variables]
        if scripted:
            expression = python_expression if python_changed else driver.expression
        elif not names:
            continue
        elif driver.type == 'SUM':
            expression = "+".join(names)
        elif driver.type == 'AVERAGE':
            expression = f"({'+'.join(names)})/{len(names)}"
        else:
            expression = names[0] if len(names) == 1 else f"{driver.type.lower()}({','.join(names)})"
        for name, factor in inputs.items():
            expression = re.sub(rf"""(?<![\w.'"]){re.escape(name)}(?![\w'"])""",
                                f"({name}/{factor:.9g})", expression)
        keyed = bool(len(fc.keyframe_points) or len(fc.modifiers))
        if abs(outputs - 1.0) >= 1e-7 and not keyed:
            expression = f"{outputs:.9g}*({expression})"
        original = (fc, driver.type, driver.expression, _snapshot_fcurve(fc),
                    [(var, var.name) for var in driver.variables])
        if len(expression) > 255:
            expression = _compact_driver(driver, expression)
        if len(expression) > 255:
            for var, name in original[4]:
                var.name = name
            notes.append(f"Driver on '{block.name}' is too long for Blender's 255 limit; check it.")
            continue
        records.append(original)
        driver.type = 'SCRIPTED'
        driver.expression = expression
        if abs(outputs - 1.0) >= 1e-7 and keyed:
            scale_fcurve_values(fc, outputs, pivot_val=0.0, applied_loc_shift=0.0, scale_mods=True)
        count += 1
    return count


def _is_identity(matrix):
    identity = Matrix.Identity(4)
    return all(abs(matrix[r][c] - identity[r][c]) < 1e-6 for r in range(4) for c in range(4))


def _delta_mode(obj, chans):
    """Deltas plus animation: keep all channels and carry the scale in Delta Scale."""
    if _has_delta_animation(obj):
        return True
    return bool(chans) and (_has_deltas(obj) or any(abs(v) > 1e-6 for v in obj.delta_location))


def _origin_axis_modifiers(obj):
    """Modifiers whose result depends on where the object origin and axes are."""
    found = []
    for mod in getattr(obj, "modifiers", ()):
        kind = mod.type
        if ((kind == 'MIRROR' and mod.mirror_object is None)
                or (kind == 'SIMPLE_DEFORM' and mod.origin is None)
                or (kind == 'CAST' and mod.object is None)
                or (kind == 'SCREW' and mod.object is None)
                or (kind == 'DISPLACE' and mod.direction in {'X', 'Y', 'Z'})
                or kind in {'ARRAY', 'CURVE', 'WAVE', 'DECIMATE', 'REMESH'}):
            found.append(mod.name)
    return found


# ---------- Geometry Nodes ----------
def _transform_node(tree, translation=None, rotation=None, scale=None):
    node = tree.nodes.new('GeometryNodeTransform')
    node.name = "SRS_Scale"
    if translation is not None:
        node.inputs['Translation'].default_value = translation
    if rotation is not None:
        node.inputs['Rotation'].default_value = rotation.to_euler()
    if scale is not None:
        node.inputs['Scale'].default_value = scale
    return node


def _inverse_nodes(tree, bake):
    loc, rot, sca = bake.decompose()
    nodes = []
    if loc.length > 1e-7:
        nodes.append(_transform_node(tree, translation=-loc))
    if abs(rot.angle) > 1e-6:
        nodes.append(_transform_node(tree, rotation=rot.inverted()))
    if any(abs(v - 1.0) > 1e-7 for v in sca):
        nodes.append(_transform_node(tree, scale=(1.0 / sca.x, 1.0 / sca.y, 1.0 / sca.z)))
    return nodes


def _route(tree, link_plan):
    """Replace links by chains of nodes, keeping multi-input socket order."""
    sockets = {}
    for link in list(tree.links):
        sockets.setdefault(link.to_socket.as_pointer(), []).append(link)
    for links in sockets.values():
        if not any(link.as_pointer() in link_plan for link in links):
            continue
        dst = links[0].to_socket
        ordered = sorted(links, key=lambda l: l.multi_input_sort_id) if dst.is_multi_input else links
        plan = [(l.from_socket, link_plan.get(l.as_pointer(), [])) for l in ordered]
        for link in links:
            tree.links.remove(link)
        for source, chain in plan:
            for node in chain:
                tree.links.new(source, node.inputs[0])
                source = node.outputs[0]
            tree.links.new(source, dst)


def _socket_object(socket, inputs):
    """The object arriving at an Object socket; inputs(identifier) reads group inputs."""
    if not socket.is_linked:
        return socket.default_value
    link = socket.links[0]
    if link.from_node.type == 'GROUP_INPUT':
        return inputs(link.from_socket.identifier)
    return None


def _info_target(node, inputs):
    socket = node.inputs.get('Object')
    return None if socket is None else _socket_object(socket, inputs)


def _modifier_inputs(mod):
    def read(identifier):
        if hasattr(mod, "properties"):  # Blender 5.2+
            entry = getattr(mod.properties.inputs, identifier, None)
            return getattr(entry, "value", None)
        return mod.get(identifier)
    return read


def _group_inputs(node, inputs):
    values = {s.identifier: _socket_object(s, inputs) for s in node.inputs if s.type == 'OBJECT'}
    return values.get


def _node_referenced_objects(targets):
    """Objects read by Geometry Nodes: their origin and axes must not move."""
    found = set()

    def walk(tree, inputs, depth):
        if tree is None or depth > 16:
            return
        for node in tree.nodes:
            if node.type == 'OBJECT_INFO':
                other = _info_target(node, inputs)
                if other is not None:
                    found.add(other)
            elif node.type == 'COLLECTION_INFO':
                socket = node.inputs.get('Collection')
                collection = socket.default_value if socket and not socket.is_linked else None
                if collection is not None:
                    found.update(collection.all_objects)
            elif node.type == 'GROUP':
                walk(node.node_tree, _group_inputs(node, inputs), depth + 1)

    for obj in targets:
        for mod in getattr(obj, "modifiers", ()):
            if mod.type == 'NODES':
                walk(mod.node_group, _modifier_inputs(mod), 0)
    return found


def _wrap_tree(group, bake, bake_maps, inputs, is_root, created, notes):
    """Copy of group that computes in the old object space and outputs the new one."""
    tree = group.copy()
    created.append(tree)
    link_plan = {}
    for node in list(tree.nodes):
        if node.type == 'GROUP' and node.node_tree and any(
                n.type in {'OBJECT_INFO', 'COLLECTION_INFO', 'GROUP'} for n in node.node_tree.nodes):
            node.node_tree = _wrap_tree(node.node_tree, bake, bake_maps, _group_inputs(node, inputs),
                                        False, created, notes)
    for link in list(tree.links):
        source, dest = link.from_socket, link.to_socket
        origin, end = link.from_node, link.to_node
        chain = []
        if source.type == 'GEOMETRY':
            if is_root and origin.type == 'GROUP_INPUT':
                chain += _inverse_nodes(tree, bake)
            elif origin.type in {'OBJECT_INFO', 'COLLECTION_INFO'}:
                other = _info_target(origin, inputs) if origin.type == 'OBJECT_INFO' else None
                if origin.transform_space == 'RELATIVE':
                    chain += _inverse_nodes(tree, bake)
                    if other is not None and other not in bake_maps:
                        notes.append(f"Geometry Nodes reads '{other.name}', which is not being scaled.")
                elif other in bake_maps:
                    chain += _inverse_nodes(tree, bake_maps[other])
            if is_root and end.type == 'GROUP_OUTPUT':
                loc, rot, sca = bake.decompose()
                chain.append(_transform_node(tree, loc, rot, sca))
        if chain:
            link_plan[link.as_pointer()] = chain
    _route(tree, link_plan)
    # Object Info "Location" outputs are points in the new space: map them back.
    loc, rot, sca = bake.decompose()
    for node in list(tree.nodes):
        if node.type != 'OBJECT_INFO' or node.transform_space != 'RELATIVE':
            continue
        links = list(node.outputs['Location'].links)
        if not links:
            continue
        destinations = [l.to_socket for l in links]
        sub = tree.nodes.new('ShaderNodeVectorMath')
        sub.operation = 'SUBTRACT'
        sub.inputs[1].default_value = loc
        turn = tree.nodes.new('ShaderNodeVectorRotate')
        turn.rotation_type = 'EULER_XYZ'
        turn.invert = True
        turn.inputs['Rotation'].default_value = rot.to_euler()
        shrink = tree.nodes.new('ShaderNodeVectorMath')
        shrink.operation = 'MULTIPLY'
        shrink.inputs[1].default_value = (1.0 / sca.x, 1.0 / sca.y, 1.0 / sca.z)
        tree.links.new(node.outputs['Location'], sub.inputs[0])
        tree.links.new(sub.outputs[0], turn.inputs['Vector'])
        tree.links.new(turn.outputs[0], shrink.inputs[0])
        for socket in destinations:
            tree.links.new(shrink.outputs[0], socket)
    return tree


def wrap_geometry_nodes(targets, bake_maps, records, notes):
    count = 0
    for obj in targets:
        if _is_identity(bake_maps[obj]):
            continue
        for mod in getattr(obj, "modifiers", ()):
            if mod.type != 'NODES' or mod.node_group is None:
                continue
            original = mod.node_group
            created = []
            records.append((mod, original, created))
            mod.node_group = _wrap_tree(
                original, bake_maps[obj], bake_maps, _modifier_inputs(mod), True, created, notes)
            obj.update_tag()
            count += 1
    return count


# ---------- Displace texture coordinates ----------
def keep_displace_textures(targets, bake_maps, pivot_matrix, records):
    for obj in targets:
        for mod in getattr(obj, "modifiers", ()):
            if mod.type != 'DISPLACE' or mod.texture is None:
                continue
            space = mod.texture_coords_object
            if (mod.texture_coords == 'OBJECT' and space is not None and space not in bake_maps
                    and space.name.startswith("SRS_TexSpace") and not _is_identity(pivot_matrix)):
                # A world-space helper from an earlier run has to follow the new scale.
                records.append((mod, 'OBJECT', space, None, space.matrix_basis.copy()))
                space.matrix_basis = pivot_matrix @ space.matrix_basis
                continue
            local = mod.texture_coords == 'LOCAL' and not _is_identity(bake_maps[obj])
            world = mod.texture_coords == 'GLOBAL' and not _is_identity(pivot_matrix)
            if not (local or world):
                continue
            helper = bpy.data.objects.new(f"SRS_TexSpace_{obj.name}", None)
            for collection in obj.users_collection:
                collection.objects.link(helper)
            records.append((mod, mod.texture_coords, mod.texture_coords_object, helper, None))
            if local:
                helper.parent = obj
                helper.matrix_basis = bake_maps[obj]
            else:
                helper.matrix_basis = pivot_matrix
            helper.empty_display_size = 0.01
            helper.hide_set(True)
            helper.hide_render = True
            mod.texture_coords = 'OBJECT'
            mod.texture_coords_object = helper
    return len(records)


# ---------- simulations ----------
CLOTH_LINEAR_PROPS = (
    "tension_stiffness", "tension_stiffness_max", "compression_stiffness",
    "compression_stiffness_max", "shear_stiffness", "shear_stiffness_max",
    "pin_stiffness", "internal_tension_stiffness", "internal_tension_stiffness_max",
    "internal_compression_stiffness", "internal_compression_stiffness_max",
    "internal_spring_max_length", "sewing_force_max", "voxel_cell_size",
)
PARTICLE_LINEAR_PROPS = (
    "normal_factor", "tangent_factor", "object_align_factor", "factor_random",
    "brownian_factor", "particle_size", "child_radius", "kink_amplitude",
    "root_radius", "tip_radius", "roughness_1", "roughness_1_size", "roughness_2",
    "roughness_2_size", "roughness_endpoint", "clump_noise_size",
)


def _set_scaled(struct, name, factor, records, notes):
    old = getattr(struct, name, None)
    if old is None:
        return
    vector = not isinstance(old, float)
    old = tuple(old) if vector else old
    new = tuple(v * factor for v in old) if vector else old * factor
    if new == old:
        return
    records.append((struct, name, old))
    setattr(struct, name, new)
    got = tuple(getattr(struct, name)) if vector else getattr(struct, name)
    if not _close_value(got, new):
        notes.append(f"Simulation value '{name}' hit Blender's limit; check it.")


def _scale_cloth(settings, collision, S, records, notes):
    _set_scaled(settings.effector_weights, "gravity", S, records, notes)
    for name in CLOTH_LINEAR_PROPS:
        _set_scaled(settings, name, S, records, notes)
    _set_scaled(settings, "uniform_pressure_force", 1.0 / S, records, notes)
    _set_scaled(settings, "target_volume", S ** 3, records, notes)
    for name in ("distance_min", "self_distance_min"):
        _set_scaled(collision, name, S, records, notes)


def scale_simulations(targets, S, records, particle_records, notes):
    """Scale length-dependent physics settings so the simulation scales with the scene."""
    if abs(S - 1.0) < 1e-7:
        return 0
    count = 0
    done_settings = {}
    for obj in targets:
        for mod in getattr(obj, "modifiers", ()):
            if mod.type == 'CLOTH':
                _scale_cloth(mod.settings, mod.collision_settings, S, records, notes)
                count += 1
            elif mod.type == 'SOFT_BODY':
                _set_scaled(mod.settings.effector_weights, "gravity", S, records, notes)
                count += 1
        if getattr(obj, "collision", None) and any(m.type == 'COLLISION' for m in obj.modifiers):
            for name in ("thickness_outer", "thickness_inner"):
                _set_scaled(obj.collision, name, S, records, notes)
        for psys in getattr(obj, "particle_systems", ()):
            if psys.cloth:  # hair dynamics belong to the system, not the settings
                _scale_cloth(psys.cloth.settings, psys.cloth.collision_settings, S, records, notes)
            settings = psys.settings
            if settings in done_settings.values():
                continue
            if settings not in done_settings:
                users = {o for o in bpy.data.objects
                         for p in o.particle_systems if p.settings == settings}
                done_settings[settings] = settings.copy() if users - set(targets) else settings
                _scale_particles(done_settings[settings], S, records, notes)
                count += 1
            if done_settings[settings] != settings:
                particle_records.append((psys, settings, done_settings[settings]))
                psys.settings = done_settings[settings]
    return count


def _scale_particles(settings, S, records, notes):
    _set_scaled(settings.effector_weights, "gravity", S, records, notes)
    for name in PARTICLE_LINEAR_PROPS:
        _set_scaled(settings, name, S, records, notes)


def find_point_caches(targets):
    found = []
    for obj in targets:
        for mod in getattr(obj, "modifiers", ()):
            if mod.type in {'CLOTH', 'SOFT_BODY'}:
                found.append((obj, mod.point_cache, mod.point_cache.is_baked))
        for psys in getattr(obj, "particle_systems", ()):
            found.append((obj, psys.point_cache, psys.point_cache.is_baked))
    return found


def rebake_simulations(context, caches):
    """Baked caches hold old-scale positions: free them and bake again."""
    notes, count = [], 0
    for obj, cache, was_baked in caches:
        if not was_baked:
            continue
        try:
            with context.temp_override(object=obj, active_object=obj, point_cache=cache):
                bpy.ops.ptcache.free_bake()
                bpy.ops.ptcache.bake(bake=True)
            if cache.is_baked:
                count += 1
            else:
                notes.append(f"Bake the simulation on '{obj.name}' again.")
        except Exception as exc:
            notes.append(f"Re-bake failed on '{obj.name}' ({exc}); bake it again.")
    return count, notes


# ---------- drivers that read with Python ----------
class _PythonReads(ast.NodeTransformer):
    """Divide distance reads such as bpy.data.objects['A'].location.x by their factor."""

    def __init__(self, targets, data_factor, S, owner):
        self.targets, self.data_factor, self.S, self.owner = targets, data_factor, S, owner
        self.changed = False
        self.unknown = False

    def _factor(self, node):
        chain = []
        while isinstance(node, (ast.Attribute, ast.Subscript)):
            if isinstance(node, ast.Attribute):
                chain.append(node.attr)
            else:
                chain.append(node.slice.value if isinstance(node.slice, ast.Constant) else None)
            node = node.value
        if not isinstance(node, ast.Name) or node.id not in {"self", "bpy"}:
            return None
        chain.reverse()
        bone = False
        if node.id == "self":
            obj, rest = self.owner[0], chain
            bone = self.owner[1]
        else:
            if chain[:2] != ["data", "objects"] or len(chain) < 3:
                return None
            obj, rest = bpy.data.objects.get(chain[2]), chain[3:]
        if obj is None:
            return None
        if rest[:2] == ["pose", "bones"]:
            bone, rest = True, rest[3:]
        if not rest:
            return None
        if rest[:2] == ["matrix_world", "translation"]:
            rest, bone = ["location"] + rest[2:], False
        tail_ok = all(part in {"x", "y", "z", "length", 0, 1, 2} for part in rest[1:])
        names = {"location", "head", "tail", "length"} if bone else {"location", "delta_location", "dimensions"}
        if rest[0] not in names or not tail_ok:
            return None
        if obj not in self.targets:
            return 1.0
        return self.data_factor[obj] if bone else self.S

    def _visit_read(self, node):
        factor = self._factor(node)
        if factor is None:
            return self.generic_visit(node)
        if abs(factor - 1.0) < 1e-7:
            return node
        self.changed = True
        return ast.BinOp(left=node, op=ast.Div(), right=ast.Constant(float(f"{factor:.9g}")))

    visit_Attribute = _visit_read
    visit_Subscript = _visit_read


def _rewrite_python_reads(expression, targets, data_factor, S, owner):
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError:
        return expression, False
    reads = _PythonReads(targets, data_factor, S, owner)
    tree = reads.visit(tree)
    if not reads.changed:
        return expression, False
    return ast.unparse(tree), True


def _compact_driver(driver, expression):
    """Fit Blender's 255 character limit: drop spaces, then shorten variable names."""
    def squeeze(text):
        return re.sub(r"\s*([-+*/%(),])\s*", r"\1", text)

    expression = squeeze(expression)
    if len(expression) <= 255:
        return expression
    letters = iter("abcdfghjklmnopqrstuvwxyz")
    for var in driver.variables:
        short = next(letters, None)
        if short is None or len(var.name) <= 1:
            continue
        if any(other.name == short for other in driver.variables):
            continue
        expression = re.sub(rf"""(?<![\w.'"]){re.escape(var.name)}(?![\w'"])""", short, expression)
        var.name = short
    return expression


def find_read_objects():
    """(objects whose origin/axes are read, objects whose own channels drivers read)."""
    read, channels = set(), set()

    def constraint_targets(constraints):
        for con in constraints:
            target = getattr(con, "target", None)
            if target is None or con.type == 'CHILD_OF':
                continue
            if not (target.type == 'ARMATURE' and getattr(con, "subtarget", "")):
                read.add(target)

    for obj in bpy.data.objects:
        constraint_targets(obj.constraints)
        if obj.type == 'ARMATURE' and obj.pose:
            for pb in obj.pose.bones:
                constraint_targets(pb.constraints)
        for mod in obj.modifiers:
            if mod.type in {'ARMATURE', 'HOOK', 'SURFACE_DEFORM', 'MESH_DEFORM', 'NODES'}:
                continue
            for prop in mod.bl_rna.properties:
                if prop.type == 'POINTER' and prop.fixed_type.identifier == 'Object':
                    other = getattr(mod, prop.identifier)
                    if other is not None:
                        read.add(other)

    channel_path = re.compile(r'(delta_)?(location|rotation|scale)')
    python_read = re.compile(
        r"""bpy\.data\.objects\[["'](.+?)["']\]\.(location|rotation\w*|matrix_world)""")
    for block, fc in _iter_driver_blocks(set()):
        driver = fc.driver
        for var in driver.variables:
            for target in var.targets:
                other = target.id
                if not isinstance(other, bpy.types.Object) or target.bone_target:
                    continue
                if var.type == 'SINGLE_PROP':
                    if channel_path.match(target.data_path):
                        read.add(other)
                        channels.add(other)
                else:
                    read.add(other)
                    if var.type == 'TRANSFORMS' and target.transform_space == 'LOCAL_SPACE':
                        channels.add(other)
        if driver.type == 'SCRIPTED':
            for name, attribute in python_read.findall(driver.expression):
                other = bpy.data.objects.get(name)
                if other is not None:
                    read.add(other)
                    if attribute != "matrix_world":
                        channels.add(other)
            if isinstance(block, bpy.types.Object) and re.search(
                    r'\bself\.(location|rotation)', driver.expression):
                if not fc.data_path.startswith("pose.bones"):
                    read.add(block)
                    channels.add(block)
    return read, channels


def scale_child_of_inverses(targets, bake_maps, data_factor, pivot_matrix):
    """Rewrite Child Of inverse matrices so the constrained result scales with the rig.

    bake_maps[obj] maps obj's old local coordinates to its new ones.
    """
    count = 0
    for obj in targets:
        for bone_name, con in iter_child_of(obj):
            target = con.target
            if target not in bake_maps:
                continue
            if target.type == 'ARMATURE' and con.subtarget:
                factor = data_factor[target]
                left = Matrix.Diagonal((factor, factor, factor, 1.0))
            else:
                left = bake_maps[target]
            right = bake_maps[obj] if bone_name else pivot_matrix
            con.inverse_matrix = left @ con.inverse_matrix @ right.inverted_safe()
            count += 1
    return count


def scale_constraints(constraints, scale_factor, local_factor=None):
    """scale_factor is the world factor; local_factor is the armature data factor."""
    count = 0
    world = scale_factor
    local = world if local_factor is None else local_factor

    def by_space(con, attr):
        return world if getattr(con, attr, 'WORLD') == 'WORLD' else local

    for con in constraints:
        ctype = con.type
        scale_factor = by_space(con, "owner_space")
        if ctype == 'STRETCH_TO':
            scale_factor = local
        if ctype == 'LIMIT_LOCATION':
            for key in ("min_x", "max_x", "min_y", "max_y", "min_z", "max_z"):
                setattr(con, key, getattr(con, key) * scale_factor)
            count += 1
        elif ctype == 'LIMIT_DISTANCE':
            con.distance *= scale_factor
            count += 1
        elif ctype == 'FLOOR':
            con.offset *= scale_factor
            count += 1
        elif ctype == 'STRETCH_TO' and con.rest_length > 0.0:
            con.rest_length *= scale_factor
            count += 1
        elif ctype == 'TRANSFORM':
            if con.map_from == 'LOCATION':
                scale_factor = by_space(con, "target_space")
                for key in ("from_min_x", "from_max_x", "from_min_y", "from_max_y", "from_min_z", "from_max_z"):
                    setattr(con, key, getattr(con, key) * scale_factor)
                count += 1
            if con.map_to == 'LOCATION':
                scale_factor = by_space(con, "owner_space")
                for key in ("to_min_x", "to_max_x", "to_min_y", "to_max_y", "to_min_z", "to_max_z"):
                    setattr(con, key, getattr(con, key) * scale_factor)
                count += 1
        elif ctype == 'ACTION' and con.transform_channel in ('LOCATION_X', 'LOCATION_Y', 'LOCATION_Z'):
            scale_factor = by_space(con, "target_space")
            con.min *= scale_factor
            con.max *= scale_factor
            count += 1
    return count


def topological_sort_parents(parent_records):
    child_map = {rec["obj"]: rec for rec in parent_records}
    ordered, visited = [], set()

    def visit(obj):
        if obj in visited:
            return
        visited.add(obj)
        rec = child_map.get(obj)
        if rec and rec["parent"] in child_map:
            visit(rec["parent"])
        if rec:
            ordered.append(rec)

    for rec in parent_records:
        visit(rec["obj"])
    return ordered


def _create_action_backup(action, snap):
    """Create a persistent backup carrying a stable source token across Action copies."""
    if action.get("srs_is_backup", False):
        return None
    snap.remember_id_property(action, "srs_source_uid")
    # Always mint a fresh token for this concrete source Action datablock. Custom
    # properties are copied by Blender's ID.copy(), so reusing an old token could
    # make two independently duplicated Actions resolve to the same backup.
    uid = uuid.uuid4().hex
    action["srs_source_uid"] = uid
    bak = action.copy()
    bak.name = f"{action.name}_SRS_BAK"
    bak.use_fake_user = True
    bak["srs_is_backup"] = True
    bak["srs_backup_uid"] = uid
    bak["srs_backup_source"] = action.name
    snap.created_actions.append(bak)
    return bak


def _isolate_shared_slot_task(task, snap):
    """Copy the Action for target users without mutating the immutable rollback snapshot."""
    orig_act = task.action
    new_act = orig_act.copy()
    new_act.name = f"{orig_act.name}_Scaled"
    new_act.use_fake_user = orig_act.use_fake_user
    if orig_act.get("srs_source_uid"):
        new_act["srs_source_uid"] = orig_act["srs_source_uid"]
    snap.created_actions.append(new_act)

    new_slot = find_corresponding_slot(task.slot, new_act) if task.slot is not None else None
    if task.slot is not None and new_slot is None:
        raise RuntimeError(
            f"Could not map slot '{task.slot_name}' to isolated Action '{new_act.name}'."
        )

    for obj in task.target_owners:
        working = snap.working_anim.get(obj)
        if working is None:
            continue
        ad = getattr(obj, "animation_data", None)
        if working["action"] is orig_act:
            assigned_handle = get_slot_handle(working["slot"])
            if assigned_handle == task.slot_handle or task.slot is None:
                working["action"] = new_act
                working["slot"] = new_slot
                if ad is not None:
                    ad.action = new_act
                    set_anim_data_slot(ad, new_slot)

        updated = []
        for strip, strip_action, strip_slot in working["nla_strips"]:
            if strip_action is orig_act and (
                get_slot_handle(strip_slot) == task.slot_handle or task.slot is None
            ):
                strip.action = new_act
                set_nla_strip_slot(strip, new_slot)
                updated.append((strip, new_act, new_slot))
            else:
                updated.append((strip, strip_action, strip_slot))
        working["nla_strips"] = updated

    task.action = new_act
    task.slot = new_slot
    task.slot_handle = get_slot_handle(new_slot)
    task.needs_isolation = False


def _copy_data_for_transform(obj, snap):
    """Copy-on-write protects the original datablock identity until commit."""
    original = obj.data
    if original is None or is_id_linked(original) or not hasattr(original, "copy"):
        return False
    try:
        copied = original.copy()
        snap.register_data_copy(obj, copied)
        copied.use_fake_user = False
        obj.data = copied
        return True
    except Exception as exc:
        raise RuntimeError(f"Could not create safe working copy for '{obj.name}': {exc}") from exc


def execute_safe_scale(context, props):
    """Execute the complete transactional scaling workflow."""
    S = float(props.scale_factor)
    if abs(S - 1.0) < 1e-7 and not (props.apply_location or props.apply_rotation or props.apply_scale):
        return False, "Scale is 1.0 and no Apply Transform options are enabled.", []

    report = analyze_operation(context, props)
    if report.status == "BLOCKED":
        msg = report.errors[0] if report.errors else "Preflight blocked execution."
        return False, msg, report.format_summary_lines()

    targets = report.targets
    slot_tasks = [t for t in report.slot_tasks if not t.skip_reason]
    prev_active = context.view_layer.objects.active
    if props.pivot_mode == 'ACTIVE_ORIGIN' and prev_active in targets:
        pivot = prev_active.matrix_world.translation.copy()
    else:
        pivot = Vector((0.0, 0.0, 0.0))

    snap = None
    backup_count = 0
    isolated_count = 0
    try:
        # Snapshot creation is inside the guarded transaction. It performs no scene
        # mutation, and mode switching is deliberately delayed until after capture.
        snap = TransactionSnapshot(context, targets, slot_tasks)

        if context.object and context.object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')

        # 1. Optional Action backups before any Action or transform mutation.
        if getattr(props, "backup_actions", False):
            backed_up = set()
            for task in slot_tasks:
                if task.action not in backed_up and (task.has_bone_loc or task.has_obj_loc or task.has_bbone or task.has_delta_scale):
                    if _create_action_backup(task.action, snap) is not None:
                        backup_count += 1
                    backed_up.add(task.action)

        # 2. Isolate shared slots. Original animation assignments in obj_states stay
        # immutable; only snap.working_anim and live NLA links receive the copies.
        for task in slot_tasks:
            if task.needs_isolation:
                _isolate_shared_slot_task(task, snap)
                isolated_count += 1

        # 3. Unlock/unhide, mute object constraints, detach active Actions and reset poses.
        # Transform drivers would overwrite the channels while the rig is rebuilt.
        for obj in targets:
            ad = obj.animation_data
            for driver_curve in (ad.drivers if ad else ()):
                path = driver_curve.data_path
                if not driver_curve.mute and (
                        path in {"location", "scale"} or path.startswith(("rotation_", "delta_"))):
                    snap.muted_drivers.append(driver_curve)
                    driver_curve.mute = True
        for obj in targets:
            obj.hide_viewport = False
            obj.hide_set(False)
            obj.lock_location = (False, False, False)
            obj.lock_rotation = (False, False, False)
            obj.lock_scale = (False, False, False)
            obj.lock_rotation_w = False
            for con in obj.constraints:
                con.mute = True
            if obj.type == 'ARMATURE' and getattr(obj, "pose", None):
                for pb in obj.pose.bones:
                    for con in pb.constraints:
                        con.mute = True
            ad = getattr(obj, "animation_data", None)
            if ad:
                ad.action = None
                set_anim_data_slot(ad, None)
                ad.use_nla = False
            if obj.type == 'ARMATURE' and getattr(obj, "pose", None):
                for pb in obj.pose.bones:
                    pb.location = (0.0, 0.0, 0.0)
                    pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
                    pb.rotation_euler = (0.0, 0.0, 0.0)
                    pb.rotation_axis_angle = (0.0, 0.0, 1.0, 0.0)
                    pb.scale = (1.0, 1.0, 1.0)
        context.view_layer.update()

        # 4. Capture hierarchy and detach parenting while preserving world matrices.
        parent_records, parent_space = [], {}
        for obj in targets:
            if obj.parent is not None:
                parent_space[obj] = obj.matrix_world @ obj.matrix_basis.inverted_safe()
                parent_records.append({
                    "obj": obj, "parent": obj.parent,
                    "parent_type": obj.parent_type, "parent_bone": obj.parent_bone,
                })
                world_m = obj.matrix_world.copy()
                obj.parent = None
                obj.matrix_world = world_m
        context.view_layer.update()

        # 5. Protect objects with animated Object scale before uniform scaling.
        for obj in targets:
            chans = report.animated_obj_channels.get(obj, set())
            if "scale" in chans and props.apply_scale:
                loc_d, rot_d, _sca_d = obj.matrix_world.decompose()
                obj.matrix_world = Matrix.Translation(loc_d) @ rot_d.to_matrix().to_4x4()

        delta_objs = report.delta_objects

        # 6. Scale world transforms around the selected pivot.
        M_piv = Matrix.Translation(pivot) @ Matrix.Scale(S, 4) @ Matrix.Translation(-pivot)
        scaled_world_mats = {}
        # Read every target first, then write: deltas must be settled before
        # matrix_world is assigned, otherwise they are counted twice.
        wanted = {obj: M_piv @ obj.matrix_world for obj in targets}
        for obj in targets:
            if obj in delta_objs:
                obj.delta_location = Vector(obj.delta_location) * S
                obj.delta_scale = Vector(obj.delta_scale) * S
            elif report.animated_obj_channels.get(obj):
                obj.delta_location = Vector(obj.delta_location) * S
            else:
                obj.delta_location = (0.0, 0.0, 0.0)
                obj.delta_scale = (1.0, 1.0, 1.0)
                obj.delta_rotation_euler = (0.0, 0.0, 0.0)
                obj.delta_rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
            obj.matrix_world = wanted[obj]
        context.view_layer.update()
        for obj in targets:
            scaled_world_mats[obj] = obj.matrix_world.copy()
        context.view_layer.update()

        # 7. Copy-on-write before transform_apply. The original datablock is never
        # mutated, so rollback can restore the exact original ID pointer.
        applied_loc_deltas = {}
        was_parented = {rec["obj"] for rec in parent_records}
        data_factor = {}
        bake_maps = {}
        node_referenced = _node_referenced_objects(targets)
        bound_modifiers = find_bound_modifiers(targets)
        deform_curves = curves_driving_deformation()
        shared_cache = {}
        data_users = {}
        for obj in targets:
            if obj.data is not None:
                pointer = obj.data.as_pointer()
                data_users[pointer] = data_users.get(pointer, 0) + 1
        for obj in targets:
            chans = report.animated_obj_channels.get(obj, set())
            can_apply_data = (
                obj.type in ('MESH', 'ARMATURE', 'CURVE', 'SURFACE', 'FONT')
                and obj.data is not None and not is_id_linked(obj.data)
            )
            do_loc = props.apply_location and can_apply_data
            do_rot = props.apply_rotation and can_apply_data
            do_sca = props.apply_scale and can_apply_data
            if "rotation" in chans and do_rot:
                do_rot = False
            if "location" in chans and obj in was_parented and do_loc:
                do_loc = False
            # Linked duplicates keep sharing one mesh/armature: location stays
            # on each object so the baked data can be identical.
            source = obj.data
            shared = (source is not None and data_users.get(source.as_pointer(), 0) > 1
                      and not _has_deltas(obj))
            if shared:
                do_loc = False
            if obj in delta_objs:
                do_loc = do_rot = do_sca = False
            elif (_origin_axis_modifiers(obj) or obj in node_referenced
                  or obj in report.read_objects):
                # Mirror, Array, Curve... would change shape if origin or axes moved.
                if do_loc and obj.location.length > 1e-6:
                    do_loc = False
                if do_rot and obj.matrix_basis.to_quaternion().angle > 1e-5:
                    do_rot = False
            data_factor[obj] = _uniform_scale(obj.matrix_world) if do_sca else 1.0
            basis_before = obj.matrix_basis.copy()
            loc_before = obj.location.copy()
            applied_loc_deltas[obj] = loc_before if do_loc else Vector((0.0, 0.0, 0.0))

            if do_loc or do_rot or do_sca:
                key = None
                if shared:
                    # Key on the exact matrix baked into the data. With non-uniform
                    # or mirrored scale it can depend on channels that stay on the object.
                    basis = obj.matrix_basis.to_3x3()
                    _loc, basis_rot, basis_sca = obj.matrix_basis.decompose()
                    kept_rot = Matrix.Identity(3) if do_rot else basis_rot.to_matrix()
                    kept_sca = Matrix.Identity(3) if do_sca else Matrix.Diagonal(basis_sca)
                    baked = (kept_rot @ kept_sca).inverted_safe() @ basis
                    key = (source.as_pointer(),
                           tuple(round(v, 5) for row in baked for v in row))
                if key in shared_cache:
                    snap.register_data_copy(obj, shared_cache[key])
                    obj.data = shared_cache[key]
                    if do_rot:
                        obj.rotation_euler = (0.0, 0.0, 0.0)
                        obj.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
                        obj.rotation_axis_angle = (0.0, 0.0, 1.0, 0.0)
                    if do_sca:
                        obj.scale = (1.0, 1.0, 1.0)
                    context.view_layer.update()
                else:
                    _copy_data_for_transform(obj, snap)
                    bpy.ops.object.select_all(action='DESELECT')
                    obj.select_set(True)
                    context.view_layer.objects.active = obj
                    bpy.ops.object.transform_apply(location=do_loc, rotation=do_rot, scale=do_sca)
                    if obj in deform_curves and obj.type == 'CURVE':
                        keep_curve_radius(obj.data, data_factor[obj])
                    if key is not None:
                        shared_cache[key] = obj.data
            bake_maps[obj] = obj.matrix_basis.inverted_safe() @ basis_before
            scaled_world_mats[obj] = obj.matrix_world.copy()
        context.view_layer.update()

        # 8. Scale supported constraint distance/location properties while every
        # target object's and pose bone's constraints remain muted. They are
        # restored only after all re-parent evaluations have completed.
        constraints_updated = 0
        if props.scale_constraints:
            constraints_updated += scale_child_of_inverses(targets, bake_maps, data_factor, M_piv)
        scale_hooks(targets, bake_maps, data_factor)
        node_notes, sim_notes = [], []
        nodes_wrapped = wrap_geometry_nodes(targets, bake_maps, snap.node_records, node_notes)
        keep_displace_textures(targets, bake_maps, M_piv, snap.texture_records)
        point_caches = find_point_caches(targets)
        sims_updated = scale_simulations(
            targets, S, snap.sim_records, snap.particle_records, sim_notes)
        report.warnings.extend(dict.fromkeys(node_notes + sim_notes))
        for obj in targets:
            scale_bendy_bones(obj, data_factor[obj])
        modifiers_updated = 0
        for obj in targets:
            modifiers_updated += scale_modifiers(obj, data_factor[obj])
            if props.scale_constraints:
                constraints_updated += scale_constraints(obj.constraints, S)
                if obj.type == 'ARMATURE' and getattr(obj, "pose", None):
                    for pb in obj.pose.bones:
                        constraints_updated += scale_constraints(pb.constraints, S, data_factor[obj])

        # 9. Re-parent root-to-leaf with parent-inverse preservation.
        # External parents are deliberately left untouched: their constraint
        # evaluation state must remain identical to Step 4's world capture.
        for rec in topological_sort_parents(parent_records):
            child, parent_obj = rec["obj"], rec["parent"]
            target_world = scaled_world_mats[child]
            chans = report.animated_obj_channels.get(child, set())
            child.parent = parent_obj
            child.parent_type = rec["parent_type"]
            if rec["parent_type"] == 'BONE' and rec["parent_bone"]:
                child.parent_bone = rec["parent_bone"]
            child.matrix_parent_inverse.identity()
            child.matrix_basis.identity()
            context.view_layer.update()
            parent_eval = child.matrix_world.copy()
            try:
                parent_eval_inv = parent_eval.inverted()
            except ValueError:
                parent_eval_inv = Matrix.Identity(4)

            if chans or child in delta_objs:
                # Keep the location channel in the same units times S, whatever the
                # parent's scale or parent-inverse was; the curves are scaled by S.
                shrink = Matrix.Diagonal((1.0 / S, 1.0 / S, 1.0 / S, 1.0))
                child.matrix_parent_inverse = (
                    parent_eval_inv @ M_piv @ parent_space[child] @ shrink
                )
                space = parent_eval @ child.matrix_parent_inverse
                child.matrix_basis = space.inverted_safe() @ target_world
            else:
                child.matrix_parent_inverse = parent_eval_inv
                child.matrix_basis = target_world.copy()
            context.view_layer.update()

        # 9b. Restore object and pose-bone constraints only after every child has
        # been re-parented, preserving each constraint's original mute state.
        for obj in targets:
            orig_st = snap.obj_states[obj]
            for rec in orig_st["obj_constraints"]:
                con = _constraint_for_record(rec, obj.constraints)
                if con is not None:
                    con.mute = rec["mute"]
            if obj.type == 'ARMATURE' and getattr(obj, "pose", None):
                orig_st = snap.obj_states[obj]
                for bone_name, constraint_records in orig_st["bone_constraints"].items():
                    pb = obj.pose.bones.get(bone_name)
                    if pb is not None:
                        for rec in constraint_records:
                            con = _constraint_for_record(rec, pb.constraints)
                            if con is not None:
                                con.mute = rec["mute"]
        context.view_layer.update()

        # 10. Scale strictly matched location curves. Multi-owner conflict is tracked
        # by task identity because task.action/slot changes during shared-slot isolation.
        bone_curves_scaled = 0
        obj_curves_scaled = 0
        actions_touched = set()
        slots_touched = 0
        multi_owner_conflict_ids = {id(t) for t, _owners in report.multi_owner_loc_conflicts}
        for task in slot_tasks:
            if not (task.has_bone_loc or task.has_obj_loc or task.has_bbone or task.has_delta_scale):
                continue
            owner = task.target_owners[0] if len(task.target_owners) == 1 else None
            owner_is_parented = owner in was_parented if owner is not None else False
            if id(task) in multi_owner_conflict_ids or owner is None:
                loc_shift = Vector((0.0, 0.0, 0.0))
            else:
                loc_shift = applied_loc_deltas.get(owner, Vector((0.0, 0.0, 0.0)))
            rigs = [o for o in task.target_owners if o.type == 'ARMATURE']
            if not rigs:
                rigs = [o for o in targets if o.type == 'ARMATURE']
            factors = [data_factor[o] for o in rigs] or [S]
            bone_factor = factors[0]
            if (task.has_bone_loc or task.has_bbone) and _factors_differ(factors):
                raise RuntimeError(
                    f"Action '{task.action.name}' is shared by rigs with different object scales. "
                    "Scale those rigs one at a time."
                )
            slot_modified = False
            for fc in iter_slot_fcurves(task.action, task.slot):
                dp, idx = fc.data_path, fc.array_index
                if is_pose_bone_location(dp) or is_bbone_curve_path(dp):
                    if abs(bone_factor - 1.0) < 1e-7:
                        continue
                    scale_fcurve_values(
                        fc, bone_factor, pivot_val=0.0, applied_loc_shift=0.0,
                        scale_mods=props.scale_fcurve_mods,
                    )
                    bone_curves_scaled += 1
                    slot_modified = True
                elif dp == "location" and 0 <= idx < 3:
                    piv_val = 0.0 if owner_is_parented else pivot[idx]
                    scale_fcurve_values(
                        fc, S, pivot_val=piv_val, applied_loc_shift=loc_shift[idx],
                        scale_mods=props.scale_fcurve_mods,
                    )
                    obj_curves_scaled += 1
                    slot_modified = True
                elif dp in {"delta_location", "delta_scale"} and 0 <= idx < 3:
                    scale_fcurve_values(
                        fc, S, pivot_val=0.0, applied_loc_shift=0.0,
                        scale_mods=props.scale_fcurve_mods,
                    )
                    obj_curves_scaled += 1
                    slot_modified = True
            if slot_modified:
                slots_touched += 1
                actions_touched.add(task.action)

        # 11. Restore unkeyed pose values and re-attach the working Action/NLA links.
        for obj in targets:
            st = snap.obj_states[obj]
            if st["pose"] is not None and obj.type == 'ARMATURE' and getattr(obj, "pose", None):
                for bname, (loc, quat, euler, axis_angle, scale) in st["pose"].items():
                    pb = obj.pose.bones.get(bname)
                    if pb:
                        pb.location = loc * data_factor[obj]
                        pb.rotation_quaternion = quat
                        pb.rotation_euler = euler
                        pb.rotation_axis_angle = axis_angle
                        pb.scale = scale
            working = snap.working_anim.get(obj)
            if working is not None:
                ad = getattr(obj, "animation_data", None) or obj.animation_data_create()
                ad.action = working["action"]
                set_anim_data_slot(ad, working["slot"])
                for strip, strip_action, strip_slot in working["nla_strips"]:
                    strip.action = strip_action
                    set_nla_strip_slot(strip, strip_slot)
                ad.use_nla = st["anim"]["use_nla"] if st["anim"] else True

        # 11b. Drivers that read or write distances.
        driver_notes = []
        originals = {o for o, c, _n, _p in snap.data_replacements.values()
                     if o is not None and o != c}
        skip_blocks = originals | {o.shape_keys for o in originals if getattr(o, "shape_keys", None)}
        data_owner = {}
        for obj in targets:
            for block in (snap.obj_states[obj]["data"], obj.data):
                if block is not None:
                    data_owner[block] = obj
        drivers_updated = adjust_drivers(targets, data_factor, S, skip_blocks, data_owner,
                                         snap.driver_records, driver_notes)
        report.warnings.extend(driver_notes)
        for driver_curve in snap.muted_drivers:
            driver_curve.mute = False

        # 12. Restore user state and commit. The commit keeps target working copies
        # while deleting old data IDs only if no other object still references them.
        snap.restore_locks_and_visibility()
        snap.restore_selection_and_mode()
        data_copy_count = len(snap.data_replacements)
        snap.commit()
        # Bind data cannot be rolled back, so re-binding runs only after commit.
        try:
            rebound, bind_notes = rebind_modifiers(context, bound_modifiers, targets, bake_maps)
        except Exception as exc:
            rebound, bind_notes = 0, [f"Re-binding failed ({exc}); bind modifiers again manually."]
        report.warnings.extend(bind_notes)
        baked, bake_notes = (rebake_simulations(context, point_caches)
                             if props.rebake_simulations else (0, []))
        report.warnings.extend(bake_notes)

        summary_lines = [
            f"Status: SUCCESS (Scale {S:g})",
            f"Objects scaled: {len(targets)}",
            f"Updated: {slots_touched} Slot(s) in {len(actions_touched)} Action(s)",
            f"F-Curves: {bone_curves_scaled} Bone loc, {obj_curves_scaled} Obj loc",
            f"Constraints scaled: {constraints_updated}",
            f"Modifier values scaled: {modifiers_updated}",
            f"Drivers adjusted: {drivers_updated} | Modifiers re-bound: {rebound}",
            f"Node trees: {nodes_wrapped} | Simulations: {sims_updated} | Re-baked: {baked}",
            f"Copy-on-write data blocks: {data_copy_count}",
            "Protected: All Rotation & Scale F-Curves untouched",
        ]
        if isolated_count:
            summary_lines.append(f"Auto-isolated shared slots: {isolated_count}")
        if backup_count:
            summary_lines.append(f"Action backups created: {backup_count} (*_SRS_BAK)")
        for warning in report.warnings:
            summary_lines.append(f"[NOTE] {warning}")
        msg = (
            f"Scaled {len(targets)} object(s) by {S:g} | "
            f"{slots_touched} slot(s) across {len(actions_touched)} action(s) "
            f"({bone_curves_scaled} bone loc, {obj_curves_scaled} obj loc; "
            f"{constraints_updated} constraints)."
        )
        return True, msg, summary_lines

    except Exception as exc:
        rollback_errors = snap.rollback() if snap is not None else []
        err_lines = [
            "Status: ROLLED BACK (Error Caught)",
            f"Error: {type(exc).__name__}: {exc}",
        ]
        if rollback_errors:
            err_lines.append(f"Rollback verification: INCOMPLETE ({len(rollback_errors)} issue(s))")
            err_lines.extend(f"[ROLLBACK] {item}" for item in rollback_errors[:12])
        else:
            err_lines.append("Rollback verification: PASSED (original data-block identities and animation links checked)")
        return False, f"Rolled back due to error: {exc}", err_lines


# =====================================================================
# 5. Properties, Operators & N-Panel UI
# =====================================================================

class SRS_Properties(bpy.types.PropertyGroup):
    scale_factor: bpy.props.FloatProperty(
        name="Scale Factor",
        description="Uniform scale multiplier (e.g. 0.1 shrinks to 10%)",
        default=0.1, min=0.0001, max=1000.0, precision=4,
    )
    pivot_mode: bpy.props.EnumProperty(
        name="Pivot",
        description="Point around which objects are scaled",
        items=[
            ('WORLD_ORIGIN', "World Origin (0,0,0)", "Scale around world origin (recommended for game/VR assets)"),
            ('ACTIVE_ORIGIN', "Active Object Origin", "Scale in-place around the active object's origin"),
        ],
        default='WORLD_ORIGIN',
    )
    apply_location: bpy.props.BoolProperty(name="Location", description="Apply Location transform", default=True)
    apply_rotation: bpy.props.BoolProperty(name="Rotation", description="Apply Rotation transform", default=True)
    apply_scale: bpy.props.BoolProperty(name="Scale", description="Apply Scale transform", default=True)
    include_linked: bpy.props.BoolProperty(
        name="Include Child & Linked Meshes",
        description="Automatically include child objects and meshes bound via Armature modifiers",
        default=True,
    )
    action_scope: bpy.props.EnumProperty(
        name="Action Scope",
        description="Which Action Slots should have their location keyframes scaled",
        items=[
            ('MATCHING', "Rig & Exact Slot Match", "Active, NLA, and exact Blender 5.x slot-name matches"),
            ('ACTIVE_NLA', "Active & NLA Only", "Only Action Slots currently assigned or in NLA tracks"),
            ('ALL_FILE', "All File Actions", "Scale location keyframes across all Action Slots in the file"),
        ],
        default='MATCHING',
    )
    match_unslotted_by_bones: bpy.props.BoolProperty(
        name="Match Unslotted by Bones (Strict >=80%)",
        description="Opt-in heuristic for legacy unslotted actions; disabled by default to prevent false positives",
        default=False,
    )
    shared_slot_policy: bpy.props.EnumProperty(
        name="Shared Slot Policy",
        description="How to handle an (Action, Slot) also used by a non-target object in the scene",
        items=[
            ('ISOLATE', "Auto-Isolate Copy", "Duplicate Action for targets so other characters stay untouched"),
            ('SKIP', "Skip Shared Slots", "Leave shared Action Slots unmodified"),
            ('BLOCK', "Block & Warn", "Abort operation if any slot is shared with non-target objects"),
            ('ALLOW', "Scale Shared Anyway", "Scale the shared slot in-place (affects all its users)"),
        ],
        default='ISOLATE',
    )
    scale_constraints: bpy.props.BoolProperty(
        name="Scale Constraints", description="Scale distance/location limits in bone & object constraints", default=True,
    )
    scale_fcurve_mods: bpy.props.BoolProperty(
        name="Scale F-Curve Modifiers",
        description="Affine-scale Noise, Generator, Limits & Envelope modifiers on location curves",
        default=True,
    )
    backup_actions: bpy.props.BoolProperty(
        name="Create Action Backups (*_SRS_BAK)",
        description="Save fake-user copies of Actions before scaling for one-click recovery",
        default=False,
    )
    allow_library_overrides: bpy.props.BoolProperty(
        name="Allow Library Overrides",
        description="Include library-overridden objects (directly linked objects are always skipped)",
        default=False,
    )
    rebake_simulations: bpy.props.BoolProperty(
        name="Re-bake Simulations", default=True,
        description="Bake cloth, soft body and particle caches again if they were baked before",
    )
    show_advanced: bpy.props.BoolProperty(name="Options", default=False)
    show_report: bpy.props.BoolProperty(name="Last Report", default=True)
    last_report: bpy.props.StringProperty(name="Last Operation Report", default="")


class SRS_OT_set_preset(bpy.types.Operator):
    bl_idname = "srs.set_preset"
    bl_label = "Set Scale Preset"
    bl_description = "Set a quick scale factor value"
    bl_options = {'INTERNAL'}
    value: bpy.props.FloatProperty(default=0.1)

    def execute(self, context):
        context.scene.srs_props.scale_factor = self.value
        return {'FINISHED'}


class SRS_OT_invert_scale(bpy.types.Operator):
    bl_idname = "srs.invert_scale"
    bl_label = "Invert (1/S)"
    bl_description = "Set scale factor to its exact inverse (1 / current scale)"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        props = context.scene.srs_props
        if props.scale_factor > 1e-6:
            props.scale_factor = 1.0 / props.scale_factor
        return {'FINISHED'}


class SRS_OT_preflight(bpy.types.Operator):
    bl_idname = "srs.preflight"
    bl_label = "Dry Run / Preflight Check"
    bl_description = "Inspect targets, Action Slots, conflicts, and warnings without modifying the scene"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        return bool(context.selected_objects or context.active_object)

    def execute(self, context):
        props = context.scene.srs_props
        report = analyze_operation(context, props)
        lines = ["--- DRY RUN (No Changes Made) ---"] + report.format_summary_lines()
        props.last_report = "\n".join(lines)
        props.show_report = True
        level = {'READY': 'INFO', 'WARNING': 'WARNING', 'BLOCKED': 'ERROR'}.get(report.status, 'INFO')
        self.report({level}, f"Dry Run [{report.status}]: {len(report.targets)} target(s), {len(report.slot_tasks)} slot(s).")
        return {'FINISHED'}


class SRS_OT_safe_scale(bpy.types.Operator):
    bl_idname = "srs.safe_scale"
    bl_label = "Safe Scale & Apply"
    bl_description = (
        "Transactionally scale selected Armature/Meshes and apply transforms while keeping "
        "animations, rotations, and scale keyframes intact (auto-rollback on error)"
    )
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return bool(context.selected_objects or context.active_object)

    def execute(self, context):
        props = context.scene.srs_props
        ok, msg, report_lines = execute_safe_scale(context, props)
        if report_lines:
            props.last_report = "\n".join(report_lines)
            props.show_report = True
        if not ok:
            self.report({'ERROR'}, msg)
            return {'CANCELLED'}
        self.report({'INFO'}, msg)
        return {'FINISHED'}


class SRS_OT_restore_action_backups(bpy.types.Operator):
    bl_idname = "srs.restore_action_backups"
    bl_label = "Restore Action Backups"
    bl_description = "Re-assign *_SRS_BAK backup actions back to objects and NLA strips"
    bl_options = {'REGISTER', 'UNDO'}

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(
            self, event, title="Restore Actions only?",
            message="Object/mesh size is NOT restored. Use Ctrl+Z to undo a whole scale.",
        )

    def execute(self, context):
        backups = [a for a in bpy.data.actions if a.get("srs_is_backup", False) or a.get("srs_backup_source")]
        if not backups:
            self.report({'WARNING'}, "No *_SRS_BAK action backups found in this file.")
            return {'CANCELLED'}

        by_uid = {}
        by_source = {}
        for backup in backups:
            uid = backup.get("srs_backup_uid") or backup.get("srs_source_uid")
            if uid:
                by_uid.setdefault(str(uid), backup)
            source = backup.get("srs_backup_source")
            if source:
                by_source.setdefault(str(source), backup)

        def find_backup(current_action):
            if current_action is None or current_action.get("srs_is_backup", False):
                return None
            uid = current_action.get("srs_source_uid")
            if uid and str(uid) in by_uid:
                return by_uid[str(uid)]
            # Compatibility with v2.0 backups, including isolated Action copies.
            name = current_action.name
            candidates = [name]
            base = name
            # Blender may add .001/.002 to duplicate Action names. Remove that
            # suffix before translating the v2.0 "_Scaled" name back to its source.
            if len(base) > 4 and base[-4] == '.' and base[-3:].isdigit():
                base = base[:-4]
            candidates.append(base)
            if base.endswith("_Scaled"):
                candidates.append(base[:-7])
            for candidate in candidates:
                if candidate in by_source:
                    return by_source[candidate]
            return None

        restored = 0
        skipped_slot_mismatch = 0
        for obj in bpy.data.objects:
            ad = getattr(obj, "animation_data", None)
            if not ad:
                continue
            if ad.action is not None:
                backup = find_backup(ad.action)
                if backup is not None:
                    old_slot = get_anim_data_slot(ad)
                    matched_slot = find_corresponding_slot(old_slot, backup) if old_slot else _resolve_owner_slot(backup, None)
                    if old_slot is not None and matched_slot is None:
                        skipped_slot_mismatch += 1
                    else:
                        ad.action = backup
                        set_anim_data_slot(ad, matched_slot)
                        restored += 1
            for strip in iter_nla_action_strips(ad):
                backup = find_backup(strip.action)
                if backup is not None:
                    old_slot = get_nla_strip_slot(strip)
                    matched_slot = find_corresponding_slot(old_slot, backup) if old_slot else _resolve_owner_slot(backup, None)
                    if old_slot is not None and matched_slot is None:
                        skipped_slot_mismatch += 1
                    else:
                        strip.action = backup
                        set_nla_strip_slot(strip, matched_slot)
                        restored += 1

        if restored:
            message = f"Restored {restored} action/NLA link(s) from *_SRS_BAK backups."
            if skipped_slot_mismatch:
                message += f" Left {skipped_slot_mismatch} link(s) unchanged because their slot could not be matched."
            self.report({'INFO'}, message)
            return {'FINISHED'}
        self.report({'WARNING'}, "Backups exist, but no safe matching active Action or NLA links were found.")
        return {'CANCELLED'}


class SRS_OT_copy_report(bpy.types.Operator):
    bl_idname = "srs.copy_report"
    bl_label = "Copy Full Report"
    bl_description = "Copy the last report to the clipboard"

    def execute(self, context):
        context.window_manager.clipboard = context.scene.srs_props.last_report
        return {'FINISHED'}


class SRS_PT_panel(bpy.types.Panel):
    bl_label = "Safe Scaler 3.0"
    bl_idname = "SRS_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Safe Scaler"

    def draw(self, context):
        layout = self.layout
        props = context.scene.srs_props

        col = layout.column(align=True)
        row = col.row(align=True)
        row.prop(props, "scale_factor", text="Scale")
        row.operator("srs.invert_scale", text="1/S")
        row = col.row(align=True)
        for value in (0.01, 0.1, 0.5, 2.0, 10.0, 100.0):
            row.operator("srs.set_preset", text=f"{value:g}").value = value

        row = layout.row()
        row.scale_y = 1.8
        row.operator("srs.safe_scale", text="Scale", icon='CHECKMARK')
        layout.operator("srs.preflight", text="Check first (no changes)", icon='VIEWZOOM')
        if not (context.selected_objects or context.active_object):
            layout.label(text="Select your rig first", icon='ERROR')

        self._draw_result(layout, props)

        box = layout.box()
        box.prop(props, "show_advanced", emboss=False,
                 icon='TRIA_DOWN' if props.show_advanced else 'TRIA_RIGHT')
        if not props.show_advanced:
            return
        col = box.column()
        row = col.row(align=True)
        row.label(text="Apply")
        row.prop(props, "apply_location", toggle=True)
        row.prop(props, "apply_rotation", toggle=True)
        row.prop(props, "apply_scale", toggle=True)
        col.prop(props, "pivot_mode", text="Pivot")
        col.prop(props, "include_linked")
        col.prop(props, "action_scope", text="Actions")
        if props.action_scope == 'MATCHING':
            col.prop(props, "match_unslotted_by_bones")
        col.prop(props, "shared_slot_policy", text="Shared")
        col.prop(props, "scale_constraints")
        col.prop(props, "scale_fcurve_mods")
        col.prop(props, "rebake_simulations")
        col.prop(props, "allow_library_overrides")
        col.prop(props, "backup_actions")
        col.operator("srs.restore_action_backups", icon='RECOVER_LAST')

    @staticmethod
    def _draw_result(layout, props):
        if not props.last_report:
            return
        lines = props.last_report.splitlines()
        status = next((l for l in lines if l.startswith("Status:")), lines[0])
        notes = [l for l in lines if l.startswith(("[", "Error:"))]
        icon = ('ERROR' if any(w in status for w in ("BLOCKED", "ROLLED"))
                else 'INFO' if "WARNING" in status else 'CHECKMARK')
        box = layout.box()
        box.label(text=status.replace("Status: ", ""), icon=icon)
        col = box.column(align=True)
        shown = 0
        for note in notes:
            text = re.sub(r"^\[\w+\] ", "", note)
            for index, part in enumerate(textwrap.wrap(text, 40)):
                col.label(text=part, icon='DOT' if index == 0 else 'BLANK1')
                shown += 1
            if shown >= 12:
                col.label(text="More in Copy Report")
                break
        box.operator("srs.copy_report", text="Copy Report", icon='COPYDOWN')


CLASSES = (
    SRS_Properties,
    SRS_OT_set_preset,
    SRS_OT_invert_scale,
    SRS_OT_preflight,
    SRS_OT_safe_scale,
    SRS_OT_restore_action_backups,
    SRS_OT_copy_report,
    SRS_PT_panel,
)


# =====================================================================
# 6. Reload-Safe Registration
# =====================================================================

def _safe_unregister_class(cls):
    existing = getattr(bpy.types, cls.__name__, None)
    if existing is not None:
        try:
            bpy.utils.unregister_class(existing)
        except Exception:
            pass
    try:
        bpy.utils.unregister_class(cls)
    except Exception:
        pass


def register():
    # Remove the old Scene pointer first; otherwise a script reload can leave a
    # stale RNA property pointing at an unregistered PropertyGroup class.
    if hasattr(bpy.types.Scene, "srs_props"):
        try:
            del bpy.types.Scene.srs_props
        except Exception:
            pass
    for cls in reversed(CLASSES):
        _safe_unregister_class(cls)
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.srs_props = bpy.props.PointerProperty(type=SRS_Properties)


def unregister():
    if hasattr(bpy.types.Scene, "srs_props"):
        try:
            del bpy.types.Scene.srs_props
        except Exception:
            pass
    for cls in reversed(CLASSES):
        _safe_unregister_class(cls)


if __name__ == "__main__":
    register()
