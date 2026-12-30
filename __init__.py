# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Tanglement
"""Orbit and Dolly Shots: a framed, animated camera around the selected objects."""

from math import atan, radians, sin, tan

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty
from mathutils import Vector

TAG = "orbit_dolly_shot"
MOVES = (
    ("ORBIT", "Orbit", "Circle around the subject"),
    ("DOLLY", "Dolly In", "Move toward the subject"),
    ("CRANE", "Crane Up", "Rise while looking at the subject"),
)


def subject_bounds(context):
    """Centre and radius of the selected objects, or of a 1 m ball at the 3D cursor."""
    depsgraph = context.evaluated_depsgraph_get()
    points = []
    for obj in context.selected_objects:
        if obj.type in {"CAMERA", "LIGHT", "SPEAKER", "LIGHT_PROBE"} or TAG in obj:
            continue
        evaluated = obj.evaluated_get(depsgraph)
        corners = [Vector(c) for c in evaluated.bound_box]
        if obj.type == "EMPTY":
            corners = [Vector((0.0, 0.0, 0.0))]
        points += [evaluated.matrix_world @ c for c in corners]
    if not points:
        return context.scene.cursor.location.copy(), 1.0
    low = Vector([min(p[i] for p in points) for i in range(3)])
    high = Vector([max(p[i] for p in points) for i in range(3)])
    return (low + high) / 2.0, max((high - low).length / 2.0, 0.01)


def framing_distance(scene, camera_data, radius, margin):
    """Distance at which a ball of this radius fits the narrower side of the frame."""
    render = scene.render
    width = render.resolution_x * render.pixel_aspect_x
    height = render.resolution_y * render.pixel_aspect_y
    ratio = max(width, height) / min(width, height)
    narrow = 2.0 * atan(tan(camera_data.angle / 2.0) / ratio)
    return radius * margin / sin(narrow / 2.0)


def action_curves(obj):
    animation = obj.animation_data
    action = animation.action if animation else None
    if action is None:
        return []
    if hasattr(action, "fcurves"):
        return list(action.fcurves)
    return [
        curve
        for layer in action.layers
        for strip in layer.strips
        for bag in strip.channelbags
        for curve in bag.fcurves
    ]


def key(obj, path, index, first, last, start, end, smooth):
    values = getattr(obj, path)
    for frame, value in ((first, start), (last, end)):
        values[index] = value
        obj.keyframe_insert(path, index=index, frame=frame)
    for curve in action_curves(obj):
        for point in curve.keyframe_points:
            point.interpolation = "SINE" if smooth else "LINEAR"
            point.easing = "EASE_IN_OUT" if smooth else "AUTO"


class CAMERA_OT_orbit_dolly_add(bpy.types.Operator):
    bl_idname = "camera.orbit_dolly_add"
    bl_label = "Add Camera Shot"
    bl_description = "Add a new animated camera that frames the selected objects. Existing cameras are not changed"
    bl_options = {"REGISTER", "UNDO"}

    move: EnumProperty(name="Move", items=MOVES, default="ORBIT")
    seconds: FloatProperty(name="Seconds", default=5.0, min=0.1, soft_max=30.0)
    lens: FloatProperty(name="Focal Length", description="In millimetres", default=50.0, min=8.0, max=300.0)
    margin: FloatProperty(name="Space Around", description="1 fits the subject tightly", default=1.2, min=0.5, max=5.0)
    height: FloatProperty(name="Camera Angle", description="Degrees above the subject", default=15.0, min=-80.0, max=80.0)
    turn: FloatProperty(name="Turn", description="Degrees around the subject", default=360.0, min=-3600.0, max=3600.0)
    travel: FloatProperty(name="Start Further Away", description="How many times the final distance the dolly starts at", default=2.0, min=1.01, max=10.0)
    rise: FloatProperty(name="Rise", description="Degrees the camera climbs", default=40.0, min=-80.0, max=80.0)
    smooth: BoolProperty(name="Ease In and Out", default=False)
    set_range: BoolProperty(name="Set Scene Length", description="Set the end frame of the scene to the end of the shot", default=False)

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def execute(self, context):
        scene = context.scene
        centre, radius = subject_bounds(context)
        name = dict((m[0], m[1]) for m in MOVES)[self.move]

        data = bpy.data.cameras.new(f"{name} Shot")
        data.lens = self.lens
        distance = framing_distance(scene, data, radius, self.margin)
        data.clip_start = min(data.clip_start, distance / 100.0)
        data.clip_end = max(data.clip_end, distance * self.travel * 4.0)
        camera = bpy.data.objects.new(f"{name} Shot", data)
        rig = bpy.data.objects.new(f"{name} Shot Rig", None)
        rig.empty_display_size = radius * 0.5
        rig.location = centre
        for obj in (rig, camera):
            obj[TAG] = True
            context.collection.objects.link(obj)
        camera.parent = rig
        aim = camera.constraints.new("TRACK_TO")
        aim.target = rig
        aim.track_axis = "TRACK_NEGATIVE_Z"
        aim.up_axis = "UP_Y"

        frames = max(1, round(self.seconds * scene.render.fps / scene.render.fps_base))
        first = scene.frame_start
        # A full turn ends one frame after the last rendered frame, so the loop has no double frame.
        last = first + frames
        angle = radians(self.height)
        camera.location = (0.0, -distance, 0.0)
        rig.rotation_euler = (-angle, 0.0, 0.0)
        if self.move == "ORBIT":
            key(rig, "rotation_euler", 2, first, last, 0.0, radians(self.turn), self.smooth)
        elif self.move == "DOLLY":
            key(camera, "location", 1, first, last, -distance * self.travel, -distance, self.smooth)
        else:
            top = max(min(self.height + self.rise, 85.0), -85.0)
            key(rig, "rotation_euler", 0, first, last, -angle, -radians(top), self.smooth)

        scene.camera = camera
        if self.set_range:
            scene.frame_end = last - 1
        for obj in context.selected_objects:
            obj.select_set(False)
        camera.select_set(True)
        context.view_layer.objects.active = camera
        scene.frame_set(scene.frame_current)
        self.report({"INFO"}, f"{name}: frames {first} to {last - 1}")
        return {"FINISHED"}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        for name in ("move", "seconds", "lens", "margin", "height"):
            layout.prop(self, name)
        layout.prop(self, {"ORBIT": "turn", "DOLLY": "travel", "CRANE": "rise"}[self.move])
        layout.prop(self, "smooth")
        layout.prop(self, "set_range")


class CAMERA_OT_orbit_dolly_remove(bpy.types.Operator):
    bl_idname = "camera.orbit_dolly_remove"
    bl_label = "Remove This Shot"
    bl_description = "Remove the active shot camera and its rig. Cameras made in another way are left alone"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return context.mode == "OBJECT" and obj is not None and TAG in obj

    def execute(self, context):
        obj = context.active_object
        rig = obj.parent if obj.type == "CAMERA" else obj
        cameras = [child for child in rig.children if child.type == "CAMERA" and TAG in child] if rig else [obj]
        for camera in cameras:
            data = camera.data
            bpy.data.objects.remove(camera)
            if data.users == 0:
                bpy.data.cameras.remove(data)
        if rig is not None and TAG in rig and not rig.children:
            bpy.data.objects.remove(rig)
        return {"FINISHED"}


class VIEW3D_PT_orbit_dolly(bpy.types.Panel):
    bl_label = "Orbit and Dolly Shots"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Shots"

    def draw(self, context):
        column = self.layout.column(align=True)
        column.operator_context = "EXEC_DEFAULT"
        for identifier, label, _ in MOVES:
            column.operator("camera.orbit_dolly_add", text=label, icon="CAMERA_DATA").move = identifier
        self.layout.operator("camera.orbit_dolly_remove", icon="TRASH")


classes = (CAMERA_OT_orbit_dolly_add, CAMERA_OT_orbit_dolly_remove, VIEW3D_PT_orbit_dolly)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
