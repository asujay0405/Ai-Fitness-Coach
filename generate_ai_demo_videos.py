"""Forever Fit — procedural 3D exercise demo generator.

Run inside Blender 4.x, e.g.:
    blender -b -t 6 -P generate_ai_demo_videos.py -- --exercise all --output ai_demo_videos

Creates silent MP4s of an original stylized fitness avatar. This is NOT
photorealistic AI video generation or validated exercise instruction.
MediaPipe may not recognize the synthetic avatar reliably.
"""
import argparse
import math
import shutil
import sys
from pathlib import Path

try:
    import bpy
    from mathutils import Vector, Matrix
except ImportError:
    raise SystemExit("Run this script with Blender, not regular Python. See the command in the instructions.")

EXERCISES = ["bicep_curl", "squat", "push_up", "shoulder_press", "pull_up"]
V = Vector
Z = V((0, 0, 1))
X = V((1, 0, 0))

def args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--exercise", choices=["all"] + EXERCISES, default="all")
    p.add_argument("--output", default="ai_demo_videos")
    p.add_argument("--fps", type=int, default=24, choices=[12, 24, 30])
    p.add_argument("--reps", type=int, default=2, choices=range(1, 7))
    p.add_argument("--seconds-per-rep", type=float, default=4.0)
    p.add_argument("--resolution", choices=["360p", "540p", "720p", "1080p"], default="720p")
    p.add_argument("--still", action="store_true", help="Render one midpoint preview PNG per exercise instead of MP4")
    p.add_argument("--engine", choices=["eevee", "cycles"], default="eevee")
    p.add_argument("--samples", type=int, default=24, help="Renderer samples (lower is faster)")
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--install-app", action="store_true", help="Add the new mode to the existing Streamlit app after rendering")
    p.add_argument("--install-app-only", action="store_true", help="Install the mode without rendering")
    p.add_argument("--app-root", default=".", help="Path to Ai-Fitness-Coach")
    return p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

def material(name, rgb, roughness=0.48, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m

def sphere(name, mat, loc=(0,0,0), scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob

def cube(name, mat, location, scale, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    ob = bpy.context.object
    ob.name = name
    ob.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(mat)
    if bevel:
        mod = ob.modifiers.new("Soft edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod = ob.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return ob

def cylinder(name, mat, radius, depth, loc=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=depth, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(mat)
    bevel = ob.modifiers.new("Round edges", "BEVEL")
    bevel.width = 0.007
    bevel.segments = 3
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob

def ring_torso(mat):
    # Sculpted shirt: broader chest and narrower waist.
    profile = [
        (0.00,.162,.103),(.10,.182,.122),(.35,.176,.113),
        (.63,.215,.126),(.84,.245,.122),(.95,.215,.094),
        (1.00,.135,.072),
    ]
    verts, faces = [], []
    n = 40
    for z, rx, ry in profile:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((rx*math.cos(a), ry*math.sin(a), z))
    for j in range(len(profile)-1):
        for i in range(n):
            a = j*n+i; b = j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces += [tuple(reversed(range(n))), tuple(range((len(profile)-1)*n,len(profile)*n))]
    mesh = bpy.data.meshes.new("Athletic tee")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new("Athletic tee", mesh)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    for p in mesh.polygons: p.use_smooth = True
    sub = ob.modifiers.new("Fabric smoothing","SUBSURF")
    sub.levels = 2
    return ob

def shorts_leg(mat):
    # Flat fabric cuff, tapered instead of a spherical thigh covering.
    profile=[(-1,.87),(-.90,.97),(-.45,1.0),(.55,.89),(.91,.83),(1,.80)]
    n=32
    verts=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)
           for z,r in profile for i in range(n)]
    faces=[]
    for j in range(len(profile)-1):
        for i in range(n):
            a=j*n+i; b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(range((len(profile)-1)*n,len(profile)*n))])
    mesh=bpy.data.meshes.new("Tailored shorts leg")
    mesh.from_pydata(verts,[],faces); mesh.update()
    ob=bpy.data.objects.new("Tailored shorts leg",mesh); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    for p in mesh.polygons: p.use_smooth=True
    return ob

def place_segment(ob, a, b, rx, ry=None, overlap=.018):
    a,b = V(a),V(b)
    d = b-a
    ob.location = (a+b)*.5
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.normalized().to_track_quat("Z","Y") if d.length > 1e-6 else Z.to_track_quat("Z","Y")
    ob.scale = (rx, ry if ry is not None else rx, d.length*.5+overlap)

def place_cylinder(ob, a,b):
    a,b=V(a),V(b)
    ob.location=(a+b)*.5
    ob.rotation_mode="QUATERNION"
    ob.rotation_quaternion=(b-a).normalized().to_track_quat("Z","Y")
    ob.scale=(1,1,(b-a).length)

def key(ob, f):
    ob.keyframe_insert("location", frame=f)
    ob.keyframe_insert("rotation_quaternion", frame=f)
    ob.keyframe_insert("scale", frame=f)

def lerp(a,b,t): return V(a).lerp(V(b),t)

def basis(up, forward):
    up = V(up).normalized()
    forward = V(forward)-up*V(forward).dot(up)
    if forward.length < 1e-5: forward = V((0,0,-1))-up*V((0,0,-1)).dot(up)
    forward.normalize()
    right=up.cross(forward).normalized()
    return Matrix((right,-forward,up)).transposed().to_quaternion()

def elbow_ik(a,b,upper,lower,bend):
    a,b=V(a),V(b)
    d=b-a
    dist=max(.001,min(d.length,upper+lower-.001))
    direction=d.normalized()
    k=(upper*upper-lower*lower+dist*dist)/(2*dist)
    perpendicular=V(bend)-direction*V(bend).dot(direction)
    if perpendicular.length<1e-5: perpendicular=direction.cross(X)
    perpendicular.normalize()
    return a+direction*k+perpendicular*math.sqrt(max(0,upper*upper-k*k))

def pose(exercise,t):
    # t smoothly ranges 0 -> 1 -> 0. Coordinates in metres.
    hip_y, hip_z = 0,.98
    shoulder_y, shoulder_z = 0,1.50
    forward=V((0,-1,0))
    if exercise=="squat":
        ankle_z=.13
        knee_y=-.23*t
        knee_z=ankle_z+math.sqrt(.43**2-knee_y**2)
        hip_y=knee_y+.39*t
        hip_z=knee_z+math.sqrt(.43**2-(.39*t)**2)
        shoulder_y=hip_y-.24*t
        shoulder_z=hip_z+math.sqrt(.52**2-(.24*t)**2)
    elif exercise=="push_up":
        shoulder_y=-.57
        shoulder_z=.64-.37*t
        hip_y=.13
        hip_z=shoulder_z+(.13-shoulder_z)*.51
        forward=V((0,0,-1))
    elif exercise=="pull_up":
        shoulder_y=.02+.045*t
        shoulder_z=1.69+.50*t
        hip_z=shoulder_z-.52
        hip_y=.03+.08*t
    hip=V((0,hip_y,hip_z)); shoulder=V((0,shoulder_y,shoulder_z))
    up=(shoulder-hip).normalized()
    limbs={}
    for s in (-1,1):
        h=hip+V((s*.155,0,0))
        sh=shoulder+V((s*.23,0,0))
        if exercise=="squat":
            ankle=V((s*.17,0,.13))
            knee=V((s*.17,knee_y,knee_z))
        elif exercise=="push_up":
            ankle=V((s*.13,.79,.13))
            knee=lerp(h,ankle,.53)
        elif exercise=="pull_up":
            knee=h+V((s*.01,.035,-.42))
            ankle=knee+V((0,.025,-.41))
        else:
            knee=V((s*.16,0,.56))
            ankle=V((s*.16,0,.13))
        if exercise=="bicep_curl":
            el=sh+V((s*.02,.018,-.29))
            q=math.radians(7+144*t)
            wr=el+V((0,-.275*math.sin(q),-.275*math.cos(q)))
        elif exercise=="squat":
            q=math.radians(8+70*t)
            el=sh+V((s*.035,-.29*math.sin(q),-.29*math.cos(q)))
            wr=el+V((0,-.27*math.sin(q+.12),-.27*math.cos(q+.12)))
        elif exercise=="push_up":
            wr=V((s*.285,-.57,.09))
            el=elbow_ik(sh,wr,.29,.275,(s*.9,.8,0))
        elif exercise=="shoulder_press":
            q=math.radians(5+80*t)
            el=sh+V((s*.29*math.cos(q),0,.29*math.sin(q)))
            wr=el+V((s*.012,-.015,.27))
        else:
            wr=V((s*.31,-.015,2.26))
            el=elbow_ik(sh,wr,.29,.275,(s*1,.15,-.6))
        limbs[s]=(h,knee,ankle,sh,el,wr)
    return hip,shoulder,up,forward,limbs

class Avatar:
    def __init__(self, mats, exercise):
        self.m=mats; self.exercise=exercise
        self.shirt=ring_torso(mats["shirt"])
        self.pelvis=sphere("Shorts waistband",mats["shorts"],scale=(.185,.125,.132))
        self.neck=sphere("Neck",mats["skin"])
        self.head=bpy.data.objects.new("Head rig",None)
        bpy.context.collection.objects.link(self.head)
        def head_part(name,mat,loc,scale):
            ob=sphere(name,mat,loc,scale)
            ob.parent=self.head
            return ob
        head_part("Face",mats["skin"],(0,0,0),(.099,.086,.132))
        head_part("Hair",mats["hair"],(0,.010,.075),(.103,.087,.072))
        head_part("Hair fringe",mats["hair"],(-.020,-.059,.067),(.077,.037,.041))
        for s in (-1,1):
            head_part("Ear",mats["skin"],(s*.098,0,-.008),(.020,.026,.037))
            head_part("Eye",mats["white"],(s*.035,-.076,.013),(.024,.014,.015))
            head_part("Pupil",mats["hair"],(s*.035,-.087,.013),(.010,.005,.011))
            head_part("Brow",mats["hair"],(s*.035,-.080,.038),(.024,.008,.007))
        head_part("Nose",mats["skin"],(0,-.088,-.017),(.020,.026,.027))
        head_part("Smile",mats["mouth"],(0,-.076,-.060),(.030,.007,.007))
        self.parts={}
        for s in (-1,1):
            p={}
            for name,mat in [
                ("thigh","skin"),("shorts","shorts"),("knee","skin"),
                ("calf","skin"),("ankle","skin"),("shoe","shoe"),
                ("sole","white"),("upper","skin"),("sleeve","shirt"),
                ("elbow","skin"),("forearm","skin"),("hand","skin")
            ]:
                p[name]=shorts_leg(mats[mat]) if name=="shorts" else sphere(name,mats[mat])
            if exercise in ("bicep_curl","shoulder_press"):
                p["handle"]=cylinder("Dumbbell handle",mats["steel"],.014,1)
                p["weight_a"]=cylinder("Dumbbell plate",mats["weight"],.061,1)
                p["weight_b"]=cylinder("Dumbbell plate",mats["weight"],.061,1)
            self.parts[s]=p

    def update(self, frame,t):
        hip,shoulder,up,forward,limbs=pose(self.exercise,t)
        q=basis(up,forward)
        self.shirt.location=hip
        self.shirt.rotation_mode="QUATERNION"; self.shirt.rotation_quaternion=q
        self.shirt.scale=(1,1,(shoulder-hip).length)
        self.pelvis.location=hip; self.pelvis.rotation_mode="QUATERNION"; self.pelvis.rotation_quaternion=q
        place_segment(self.neck,shoulder-up*.015,shoulder+up*.14,.056,.05)
        self.head.location=shoulder+up*.205
        self.head.rotation_mode="QUATERNION"; self.head.rotation_quaternion=q
        for obj in (self.shirt,self.pelvis,self.neck,self.head): key(obj,frame)
        for s,(h,k,a,sh,e,w) in limbs.items():
            p=self.parts[s]
            place_segment(p["thigh"],h,k,.086,.082,.055)
            place_segment(p["shorts"],h+up*.055,lerp(h,k,.56),.104,.099,.033)
            place_segment(p["knee"],k,k+V((0,0,.001)),.060,.060,.064)
            place_segment(p["calf"],k,a,.064,.060,.048)
            place_segment(p["ankle"],a,a+V((0,0,.001)),.038,.041,.049)
            # A low-profile athletic sneaker with separate pale sole.
            shoe_dir=V((0,-1,0)) if self.exercise!="push_up" else V((0,0,-1))
            shoe_center=a+shoe_dir*.047-V((0,0,.052 if self.exercise!="push_up" else .006))
            p["shoe"].location=shoe_center
            p["shoe"].rotation_mode="QUATERNION"; p["shoe"].rotation_quaternion=shoe_dir.to_track_quat("Y","Z")
            p["shoe"].scale=(.061,.115,.060)
            p["sole"].location=shoe_center-V((0,0,.033))
            p["sole"].rotation_mode="QUATERNION"; p["sole"].rotation_quaternion=p["shoe"].rotation_quaternion
            p["sole"].scale=(.064,.116,.025)
            place_segment(p["upper"],sh,e,.061,.059,.035)
            place_segment(p["sleeve"],sh,lerp(sh,e,.36),.079,.075,.035)
            place_segment(p["elbow"],e,e+V((0,0,.001)),.043,.043,.043)
            place_segment(p["forearm"],e,w,.047,.045,.036)
            hand_dir=(w-e).normalized()
            hand_end=w+hand_dir*.074
            place_segment(p["hand"],w,hand_end,.039,.028,.019)
            if "handle" in p:
                center=w+hand_dir*.035
                place_cylinder(p["handle"],center-X*.126,center+X*.126)
                place_cylinder(p["weight_a"],center-X*.124,center-X*.078)
                place_cylinder(p["weight_b"],center+X*.078,center+X*.124)
            for obj in p.values(): key(obj,frame)

def area(name,loc,power,color,size,target):
    bpy.ops.object.light_add(type="AREA",location=loc)
    ob=bpy.context.object; ob.name=name
    ob.data.energy=power; ob.data.color=color; ob.data.shape="DISK"; ob.data.size=size
    ob.rotation_euler=(V(target)-ob.location).to_track_quat("-Z","Y").to_euler()

def make_text(camera,name,body,x,y,size,mat):
    cu=bpy.data.curves.new(name,"FONT")
    cu.body=body; cu.size=size; cu.space_character=1.05; cu.align_x="LEFT"
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob)
    ob.parent=camera
    ob.location=(x,y,-1.2); ob.data.materials.append(mat)
    # Text is part of the shot, not a simulated analytics overlay.
    return ob

def studio(exercise, opts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    mats={
        "skin":material("Warm skin",(.56,.31,.19),.50),
        "shirt":material("Midnight blue jersey",(.028,.085,.19),.46),
        "shorts":material("Graphite shorts",(.035,.053,.078),.56),
        "hair":material("Dark hair",(.032,.019,.014),.65),
        "mouth":material("Mouth",(.18,.055,.045),.65),
        "white":material("Off-white",(.90,.94,.95),.42),
        "shoe":material("Blue trainers",(.055,.18,.31),.42),
        "weight":material("Graphite weights",(.045,.065,.088),.40),
        "steel":material("Brushed metal",(.55,.64,.70),.29,.72),
        "floor":material("Warm studio",(.48,.56,.62),.65),
        "mat":material("Sage stage",(.16,.30,.30),.75),
        "rim":material("Stage trim",(.36,.55,.53),.50),
        "wall":material("Studio backdrop",(.40,.52,.62),.82),
        "panel":material("Studio accents",(.13,.26,.38),.60),
        "type":material("Brand lettering",(.035,.07,.12),.55),
    }
    cube("Floor",mats["floor"],(0,0,-.075),(200,200,.15),0)
    # Physical low matte exercise stage.
    if exercise=="push_up":
        cube("Exercise mat",mats["mat"],(0,.07,.013),(1.0,2.25,.026),.012)
    else:
        cube("Exercise mat",mats["mat"],(0,0,.013),(1.52,1.45,.026),.012)
    # Back walls and vertical acoustic accents behind the subject.
    cube("Back wall",mats["wall"],(0,2.8,1.7),(80,.18,3.4),0)
    cube("Side wall",mats["wall"],(-3.8,0,1.7),(.18,80,3.4),0)
    for i in range(5):
        cube("Acoustic slat",mats["panel"],(-1.9+i*.10,2.69,1.36),(.036,.055,2.28),.008)
    if exercise=="pull_up":
        for s in (-1,1):
            stand=cylinder("Pull-up stand",mats["panel"],.035,1)
            place_cylinder(stand,(s*.82,-.015,.03),(s*.82,-.015,2.31))
            cube("Stand base",mats["panel"],(s*.82,-.015,.045),(.16,.85,.09),.02)
        bar=cylinder("Pull-up bar",mats["steel"],.022,1)
        place_cylinder(bar,(-.85,-.015,2.26),(.85,-.015,2.26))
    avatar=Avatar(mats,exercise)
    # Orthographic fitness-video framing, exercise-specific view.
    camera_pos={
        "bicep_curl":(4.0,-4.7,2.15),
        "squat":(4.8,-3.0,2.0),
        "push_up":(4.6,-3.0,2.0),
        "shoulder_press":(2.6,-5.4,2.15),
        "pull_up":(2.35,-5.5,2.55)
    }[exercise]
    target=(0,0, {"pull_up":1.26, "shoulder_press":1.13, "push_up":.43}.get(exercise,1.0))
    bpy.ops.object.camera_add(location=camera_pos)
    cam=bpy.context.object
    cam.rotation_euler=(V(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type="ORTHO"
    cam.data.ortho_scale={"pull_up":4.78,"shoulder_press":4.30,"push_up":3.35}.get(exercise,3.9)
    cam.data.lens=50; scene.camera=cam
    # Camera-facing brand label stays outside the athlete's silhouette.
    # Emission keeps it readable whatever the lighting angle.
    type_mat=mats["type"]
    nodes=type_mat.node_tree.nodes; nodes.clear()
    em=nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value=(.022,.044,.079,1)
    em.inputs["Strength"].default_value=1.0
    out=nodes.new("ShaderNodeOutputMaterial")
    type_mat.node_tree.links.new(em.outputs[0],out.inputs["Surface"])
    left=-cam.data.ortho_scale*.455
    top=cam.data.ortho_scale*9/16*.5
    brand=make_text(cam,"Forever Fit","FOREVER FIT",left,top-.18,.105,type_mat)
    title=make_text(cam,"Exercise title",exercise.replace("_"," ").title(),left,top-.34,.15,type_mat)
    for label in (brand,title):
        if hasattr(label,"visible_shadow"): label.visible_shadow=False
    # Flat studio light makes silhouette & exercise motion easy to read.
    area("Large softbox",(3,-4,5),650,(.89,.95,1.0),4,(0,0,1))
    area("Warm fill",(-3,-2.5,3.5),330,(1.0,.84,.68),3.5,(0,0,1))
    area("Rim light",(1,3,4),850,(.70,.86,1.0),3,(0,0,1.2))
    scene.world=bpy.data.worlds.new("Studio world")
    scene.world.use_nodes=True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.50,.60,.72,1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value=.50
    scene.render.engine = (
        ("BLENDER_EEVEE" if bpy.app.version >= (5, 0, 0)
         else "BLENDER_EEVEE_NEXT")
        if opts.engine == "eevee" else "CYCLES"
    )
    if opts.engine=="cycles":
        scene.cycles.samples=max(1,opts.samples); scene.cycles.use_denoising=False
    else:
        if hasattr(scene,"eevee") and hasattr(scene.eevee,"taa_render_samples"): scene.eevee.taa_render_samples=max(1,opts.samples)
    scene.view_settings.view_transform="AgX"
    scene.render.fps=opts.fps
    height=int(opts.resolution.rstrip("p"))
    scene.render.resolution_x=int(height*16/9)
    scene.render.resolution_x-=scene.render.resolution_x%2
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    scene.render.film_transparent=False
    return scene,avatar

def render(exercise,opts,output):
    scene,avatar=studio(exercise,opts)
    frames_per_rep=max(12,round(opts.fps*opts.seconds_per_rep))
    total=frames_per_rep*opts.reps
    scene.frame_start=1; scene.frame_end=total
    # Add keys every second frame; evenly paced controlled eccentric/concentric.
    for f in sorted(set(range(1,total+1,2))|{total}):
        phase=(f-1)/frames_per_rep
        t=(1-math.cos(2*math.pi*phase))/2
        avatar.update(f,t)
    # A single midpoint image can be rendered before committing to full video.
    if opts.still:
        scene.frame_set(1+frames_per_rep//2)
        scene.render.image_settings.file_format="PNG"
        scene.render.filepath=str(output)
        bpy.ops.render.render(write_still=True)
        return
    if hasattr(scene.render.image_settings, "media_type"):
        scene.render.image_settings.media_type = "VIDEO"

    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format="MPEG4"
    scene.render.ffmpeg.codec="H264"
    scene.render.ffmpeg.constant_rate_factor="HIGH"
    scene.render.ffmpeg.audio_codec="NONE"
    scene.render.filepath=str(output)
    bpy.ops.render.render(animation=True)


def install_app(root):
    """Optional integration for the previously installed smooth-tracking demo mode.

    Validates the exact prior patch; does not overwrite recorded MP4s.
    If local files differ, aborts before changing either Python file.
    """
    root=Path(root).expanduser().resolve()
    main_path=root/"main.py"
    tracker_path=root/"smooth_tracking.py"
    if not main_path.is_file() or not tracker_path.is_file():
        raise RuntimeError("Open the Ai-Fitness-Coach project first. main.py and smooth_tracking.py are required.")
    main=main_path.read_text()
    tracker=tracker_path.read_text()
    if "AI Avatar Demo" in main:
        if "AI Avatar Demo" not in tracker:
            raise RuntimeError("Partial previous installation. No files changed.")
        print("AI Avatar Demo already installed.",flush=True)
        return

    def once(source,old,new):
        if source.count(old)!=1:
            raise RuntimeError("Expected previous Demo Video patch not found: "+old[:75]+"; no files changed.")
        return source.replace(old,new,1)

    main=once(main,'["Live Camera", "Demo Video"],','["Live Camera", "Demo Video", "AI Avatar Demo"],')
    main=once(main,'    if training_source == "Demo Video":',
        '    if training_source in ("Demo Video", "AI Avatar Demo"):\n'
        '        if training_source == "AI Avatar Demo":\n'
        '            st.caption("Code-generated 3D trainer. Pose recognition may vary. Use Preview Exercise to watch without tracking.")')
    old='video_path = f"exercise_demos/{exercise_key}_demo.mp4"'
    new = """video_path = f"{'ai_demo_videos' if training_source == 'AI Avatar Demo' else 'exercise_demos'}/{exercise_key}_demo.mp4" """ .rstrip()
    main=once(main,old,new)

    tracker=once(tracker,
        '    demo = (\n        st.session_state.get("training_source", "Live Camera")\n        == "Demo Video"\n    )',
        '    training_source = st.session_state.get("training_source", "Live Camera")\n'
        '    avatar_demo = training_source == "AI Avatar Demo"\n'
        '    demo = training_source in ("Demo Video", "AI Avatar Demo")')
    tracker=once(tracker,'        / "exercise_demos"','        / ("ai_demo_videos" if avatar_demo else "exercise_demos")')
    tracker=once(tracker,'        st.subheader(f"🎬 AI Tracking Demo — {exercise}")',
        """        st.subheader(f"🎬 {'AI Avatar Demo' if avatar_demo else 'AI Tracking Demo'} — {exercise}")""")
    tracker=once(tracker,'        st.caption("Recorded exercise footage • Real-time AI analysis")',
        '        st.caption("Code-generated animation • Experimental pose analysis" if avatar_demo else "Recorded exercise footage • Real-time AI analysis")')
    for path,code in ((main_path,main),(tracker_path,tracker)):
        compile(code,str(path),"exec")
    for path,code in ((main_path,main),(tracker_path,tracker)):
        backup=path.with_name(path.name+".avatar_demo.bak")
        if not backup.exists():
            shutil.copy2(path,backup)
        path.write_text(code)
    print("Installed AI Avatar Demo and preserved existing training modes.",flush=True)


def main():
    opts=args()
    if opts.install_app_only:
        install_app(opts.app_root)
        return
    if opts.seconds_per_rep<2 or opts.seconds_per_rep>12:
        raise SystemExit("--seconds-per-rep must be between 2 and 12")
    out=Path(opts.output).expanduser().resolve()
    out.mkdir(parents=True,exist_ok=True)
    selected=EXERCISES if opts.exercise=="all" else [opts.exercise]
    for exercise in selected:
        filename=exercise+("_preview.png" if opts.still else "_demo.mp4")
        target=out/filename
        if target.exists() and not opts.overwrite:
            print("Skipping existing:",target,flush=True)
            continue
        print("Rendering:",exercise,"->",target,flush=True)
        # Keep finished files intact if a render is interrupted.
        working=target.with_name("."+target.stem+".partial"+target.suffix)
        if working.exists():
            working.unlink()
        render(exercise,opts,working)
        if not working.is_file() or working.stat().st_size==0:
            raise RuntimeError("Renderer did not produce a file: "+str(working))
        working.replace(target)
    print("Finished. Files:",out,flush=True)
    if opts.install_app:
        if opts.still:
            raise RuntimeError("Generate MP4 videos before installing the app mode.")
        expected=(Path(opts.app_root).expanduser().resolve()/"ai_demo_videos").resolve()
        if out!=expected:
            raise RuntimeError("App mode expects videos under "+str(expected))
        install_app(opts.app_root)

if __name__=="__main__":
    main()
