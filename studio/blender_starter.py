# Blender 3.x/4.x starter scene for Les Aventuriers de l'École.
# Run: blender -b --python studio/blender_starter.py
# This creates a lightweight reusable 3D blocking scene, not final character rigs.
import bpy
import math
from mathutils import Vector

OUT = "output/blender"
os = __import__("os")
os.makedirs(OUT, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials,):
    pass

def mat(name, color, roughness=0.82):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = roughness
    return m

def cube(name, loc, scale, material, bevel=0.12):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("Soft cartoon edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return o

def uv(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o

def cylinder(name, loc, radius, depth, material, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=depth, location=loc, rotation=rotation)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    bevel = o.modifiers.new("Rounded edges", "BEVEL")
    bevel.width = 0.06
    bevel.segments = 2
    o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

# Palette
navy=mat("Noe blue", (0.055,0.22,0.62)); beige=mat("Warm beige", (0.72,0.55,0.34))
skin=mat("Warm skin", (0.56,0.31,0.19)); hair=mat("Dark brown hair", (0.10,0.055,0.035))
white=mat("Eyes white", (0.95,0.95,0.90)); black=mat("Pupils", (0.015,0.012,0.01))
red=mat("Zoe coral", (0.85,0.12,0.12)); green=mat("Sami green", (0.12,0.48,0.28))
purple=mat("Lina violet", (0.36,0.18,0.62)); orange=mat("Tom orange", (0.92,0.42,0.08))
ground=mat("Courtyard", (0.56,0.64,0.53)); wall=mat("School cream", (0.86,0.78,0.60))
roof=mat("School roof", (0.22,0.28,0.38)); glass=mat("Blue windows", (0.20,0.55,0.72))

# Stage and school facade
cube("Courtyard", (0,0,-0.18), (18,15,0.3), ground, 0.08)
cube("School facade", (0,5.5,2.0), (13,0.45,4.2), wall, 0.12)
cube("School roof", (0,5.5,4.2), (13.8,0.8,0.35), roof, 0.08)
for x in (-4.5,-1.5,1.5,4.5):
    cube("Window frame", (x,5.24,2.35), (1.25,0.08,1.35), roof, 0.04)
    cube("Window glass", (x,5.18,2.35), (1.05,0.05,1.15), glass, 0.03)
cube("Entrance door", (0,5.18,1.35), (1.45,0.08,2.35), roof, 0.05)
cube("Door panel", (0,5.11,1.35), (1.15,0.04,2.05), beige, 0.03)

def make_child(name, x, y, shirt, pants, hair_mat, scale=1.0, hairstyle="short"):
    root=bpy.data.objects.new(name+"_ROOT", None)
    bpy.context.collection.objects.link(root)
    parts=[]
    def add(obj):
        obj.parent=root
        parts.append(obj)
        return obj
    # body and head, proportions are intentionally stylized and reusable
    add(cylinder(name+"_body", (x,y,1.05*scale), 0.31*scale, 0.78*scale, shirt))
    add(uv(name+"_head", (x,y,1.78*scale), (0.34*scale,0.30*scale,0.39*scale), skin))
    add(uv(name+"_hair", (x,y-0.015,2.02*scale), (0.35*scale,0.31*scale,0.22*scale), hair_mat))
    # face eyes point toward camera (camera is at y=-10)
    for ex in (-0.12,0.12):
        add(uv(name+"_eye", (x+ex*scale,y-0.275*scale,1.82*scale), (0.055*scale,0.035*scale,0.075*scale), white))
        add(uv(name+"_pupil", (x+ex*scale,y-0.307*scale,1.82*scale), (0.025*scale,0.018*scale,0.04*scale), black))
    # legs and shoes
    for lx in (-0.14,0.14):
        add(cylinder(name+"_leg", (x+lx*scale,y,0.48*scale), 0.09*scale, 0.55*scale, pants))
        add(uv(name+"_shoe", (x+lx*scale,y-0.08,0.19*scale), (0.13*scale,0.22*scale,0.09*scale), black))
    # simple arms
    arms=[]
    for ax in (-0.39,0.39):
        arm=cylinder(name+"_arm", (x+ax*scale,y,1.12*scale), 0.085*scale, 0.62*scale, shirt, (0,0,math.radians(18 if ax<0 else -18)))
        add(arm); arms.append(arm)
    # small backpack for Noé
    if name=="Noe":
        add(cube("Noe backpack", (x,y+0.25,1.18*scale), (0.42,0.18,0.55), orange, 0.1))
    root.location=(0,0,0)
    return root, arms

noe, noe_arms=make_child("Noe",-2.3,0,navy,beige,hair)
lina,_=make_child("Lina",-1.0,0,purple,navy,hair,0.98)
sami,_=make_child("Sami",0.35,0,green,beige,black,0.94)
zoe,_=make_child("Zoe",1.7,0,red,navy,red,0.98)
tom,_=make_child("Tom",3.0,0,orange,beige,hair,0.94)

# Camera and lights
bpy.ops.object.camera_add(location=(0,-12,5.0))
camera=bpy.context.object
camera.name="Episode Camera"
target=Vector((0,2.0,1.5))
camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
camera.data.lens=42
bpy.context.scene.camera=camera

bpy.ops.object.light_add(type="AREA", location=(-4,-5,8))
key=bpy.context.object; key.name="Large soft key"; key.data.energy=1100; key.data.shape="DISK"; key.data.size=7
key.rotation_euler=(math.radians(25),0,math.radians(-25))
bpy.ops.object.light_add(type="AREA", location=(5,2,6))
fill=bpy.context.object; fill.name="Soft fill"; fill.data.energy=700; fill.data.size=5
fill.rotation_euler=(math.radians(20),0,math.radians(150))

scene=bpy.context.scene
# Blender package on GitHub runners may expose a different engine set.
available_engines = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
if "BLENDER_EEVEE_NEXT" in available_engines:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
elif "BLENDER_EEVEE" in available_engines:
    scene.render.engine = "BLENDER_EEVEE"
else:
    scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.render.resolution_percentage=40
# Keep the cloud preview fast enough for the GitHub Actions time limit.
# EEVEE uses temporal render samples; 16 is sufficient for this low-resolution preview.
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 16
scene.render.fps=24
scene.frame_start=1
scene.frame_end=120
scene.render.image_settings.file_format="PNG"
scene.render.filepath=os.path.join(OUT,"frame_")
scene.world.color=(0.16,0.16,0.16)

# Subtle group entrance animation; keyframes are easy to replace per shot.
for obj, offset in ((noe,-1.2),(lina,-0.5),(sami,0),(zoe,0.5),(tom,1.0)):
    obj.location.x=offset-0.7
    obj.keyframe_insert(data_path="location", frame=1)
    obj.location.x=offset
    obj.keyframe_insert(data_path="location", frame=48)
    obj.location.x=offset+0.08
    obj.keyframe_insert(data_path="location", frame=72)
    obj.location.x=offset
    obj.keyframe_insert(data_path="location", frame=120)

# Noé waves one arm by rotating it around its own origin (simple blocking motion).
for arm in noe_arms:
    arm.rotation_euler[1]=0
    arm.keyframe_insert(data_path="rotation_euler", frame=1)
noe_arms[1].rotation_euler[1]=math.radians(-55)
noe_arms[1].keyframe_insert(data_path="rotation_euler", frame=48)
noe_arms[1].rotation_euler[1]=math.radians(-15)
noe_arms[1].keyframe_insert(data_path="rotation_euler", frame=80)
noe_arms[1].rotation_euler[1]=0
noe_arms[1].keyframe_insert(data_path="rotation_euler", frame=120)

# Save reusable editable Blender project and render a short preview.
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"aventuriers_starter.blend"))
scene.frame_set(1)
scene.render.filepath=os.path.join(OUT,"preview.png")
bpy.ops.render.render(write_still=True)
print("Starter scene created:", os.path.join(OUT,"aventuriers_starter.blend"))
print("Preview rendered:", os.path.join(OUT,"preview.png"))
