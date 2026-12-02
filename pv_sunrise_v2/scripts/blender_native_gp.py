"""
Native Blender 5.2.3 LTS Grease Pencil v3 Animation Studio (ZERO AI images!)
Procedurally builds genuine 3D & 2D vector Grease Pencil scenes directly inside Blender:
  1. `city_blueprint_01..24.png` — 3D perspective metropolis + sweeping overpass drawn stroke-by-stroke
     with GREASE_PENCIL_BUILD & GREASE_PENCIL_NOISE while camera slowly orbits in 3D space!
  2. `car_rear_01..08.png` — Stylised 80s retro wedge sports car (cel-shaded flat fill + crisp boiling
     Grease Pencil ink contour + glowing crimson tail-light bar) for the 3D highway chase!
  3. `balcony_traveler_01..12.png` — Poetic cel-shaded silhouette traveler leaning on a rooftop railing
     with wind-blown hair strands & rising coffee steam animated frame-by-frame in Blender GP!
  4. `sunrise_city_build_01..24.png` — Grand bay skyline + suspension bridge + giant sun burst drawn
     in luminous golden Grease Pencil strokes for the 2:32-2:38 Final Build-Up!
"""
import math
import os
import random
import bpy
from mathutils import Vector

OUT_ROOT = r"D:\03_工作项目\做视频\pv_sunrise_v2\assets\blender_gp"
os.makedirs(OUT_ROOT, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.compression = 15
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 8
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    return scene


def make_gp_mat(name, stroke_rgba=None, fill_rgba=None):
    mat = bpy.data.materials.new(name=name)
    bpy.data.materials.create_gpencil_data(mat)
    gp = mat.grease_pencil
    gp.show_stroke = stroke_rgba is not None
    gp.show_fill = fill_rgba is not None
    if stroke_rgba is not None:
        gp.color = stroke_rgba
    if fill_rgba is not None:
        gp.fill_color = fill_rgba
    return mat


def new_gp_obj(name, mats):
    gp_data = bpy.data.grease_pencils.new(name)
    gp_obj = bpy.data.objects.new(name, gp_data)
    bpy.context.scene.collection.objects.link(gp_obj)
    for m in mats:
        gp_data.materials.append(m)
    layer = gp_data.layers.new("Main", set_active=True)
    if hasattr(layer, "use_lights"):
        layer.use_lights = False
    return gp_obj, layer


def add_polylines(drawing, polylines):
    """polylines: list of (pts_3d, mat_idx, radius, cyclic, opacity)"""
    valid = [p for p in polylines if len(p[0]) >= 2]
    if not valid:
        return
    sizes = [len(p[0]) for p in valid]
    start_idx = len(drawing.strokes)
    drawing.add_strokes(sizes)
    for offset, (pts, mat_idx, radius, cyclic, opacity) in enumerate(valid):
        st = drawing.strokes[start_idx + offset]
        st.material_index = mat_idx
        st.cyclic = cyclic
        if cyclic and hasattr(st, "fill_opacity"):
            st.fill_opacity = 1.0
        n = len(pts)
        for i, co in enumerate(pts):
            pt = st.points[i]
            pt.position = co
            u = i / max(1, n - 1)
            taper = 1.0 if cyclic else (0.55 + 0.65 * math.sin(u * math.pi))
            pt.radius = radius * taper
            pt.opacity = opacity


def box_edges(cx, cy, cz, wx, wy, wz, mat_idx, rad=0.018):
    x0, x1 = cx - wx / 2, cx + wx / 2
    y0, y1 = cy - wy / 2, cy + wy / 2
    z0, z1 = cz, cz + wz
    c = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    out = []
    for a, b in edges:
        # Subdivide slightly so Noise modifier gives lively hand-drawn line wobble
        va, vb = Vector(c[a]), Vector(c[b])
        pts = [tuple(va.lerp(vb, t / 4.0)) for t in range(5)]
        out.append((pts, mat_idx, rad, False, 0.95))
    return out


# =============================================================================
# 1) 3D ARCHITECTURAL METROPOLIS BLUEPRINT BUILD (Intro 0:23.5 - 0:35.33)
# =============================================================================
def render_city_blueprint(is_golden=False):
    scene = reset_scene()
    tag = "sunrise_city_build" if is_golden else "city_blueprint"
    out_dir = os.path.join(OUT_ROOT, tag)
    os.makedirs(out_dir, exist_ok=True)

    # Perspective 3D camera orbiting gracefully over the Grease Pencil metropolis!
    cam_data = bpy.data.cameras.new("Cam3D")
    cam_data.lens = 32
    cam_obj = bpy.data.objects.new("Cam3D", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    if is_golden:
        m_main = make_gp_mat("GoldMain", stroke_rgba=(1.0, 0.93, 0.72, 1.0))
        m_acc = make_gp_mat("GoldAcc", stroke_rgba=(1.0, 0.62, 0.25, 1.0))
        m_sub = make_gp_mat("GoldSub", stroke_rgba=(1.0, 0.80, 0.45, 0.70))
    else:
        m_main = make_gp_mat("CyanMain", stroke_rgba=(0.78, 0.95, 1.0, 1.0))
        m_acc = make_gp_mat("MagAcc", stroke_rgba=(1.0, 0.36, 0.82, 1.0))
        m_sub = make_gp_mat("BlueSub", stroke_rgba=(0.35, 0.72, 1.0, 0.72))

    gp_obj, layer = new_gp_obj("CityGP", [m_main, m_acc, m_sub])
    frame = layer.frames.new(1)
    drawing = frame.drawing

    rng = random.Random(2026 if not is_golden else 8500)
    lines = []

    # Sweeping 3D highway viaduct curves stretching toward the horizon
    for side in (-1.35, 1.35):
        pts = []
        for i in range(42):
            u = i / 41.0
            y = -6.0 + u * 44.0
            x = side + math.sin(u * 2.8) * 2.2
            z = 0.8 + math.sin(u * 1.6) * 0.4
            pts.append((x, y, z))
        lines.append((pts, 1, 0.028, False, 0.98))

    # Center dashed highway speed lines
    for i in range(0, 38, 2):
        u0, u1 = i / 41.0, (i + 0.9) / 41.0
        p0 = (math.sin(u0 * 2.8) * 2.2, -6.0 + u0 * 44.0, 0.82)
        p1 = (math.sin(u1 * 2.8) * 2.2, -6.0 + u1 * 44.0, 0.82)
        lines.append(([p0, p1], 0, 0.016, False, 0.85))

    # Suspension bridge towers & cables in the golden sunrise build!
    if is_golden:
        for by in (14.0, 26.0):
            lines.extend(box_edges(-2.8, by, 0.0, 0.45, 0.45, 7.5, 0, 0.026))
            lines.extend(box_edges(2.8, by, 0.0, 0.45, 0.45, 7.5, 0, 0.026))
            lines.append(([(-2.8, by, 6.2), (2.8, by, 6.2)], 0, 0.025, False, 0.95))
            lines.append(([(-2.8, by, 4.0), (2.8, by, 4.0)], 2, 0.018, False, 0.85))
        # Catenary bridge cables
        for sx in (-2.8, 2.8):
            cpts = []
            for k in range(25):
                u = k / 24.0
                y = 6.0 + u * 28.0
                sag = abs(math.sin((y - 14.0) / 12.0 * math.pi))
                z = 7.4 - sag * 4.8
                cpts.append((sx, y, z))
            lines.append((cpts, 1, 0.022, False, 0.95))
        # Giant Rising Sun concentric rays in Grease Pencil!
        sun_c = Vector((0.0, 38.0, 6.5))
        circle_pts = []
        for k in range(49):
            a = k / 48.0 * math.pi * 2.0
            circle_pts.append((sun_c.x + math.cos(a) * 4.4, sun_c.y, sun_c.z + math.sin(a) * 4.4))
        lines.append((circle_pts, 1, 0.045, True, 1.0))
        for k in range(16):
            a = k / 16.0 * math.pi * 2.0
            p0 = (sun_c.x + math.cos(a) * 5.0, sun_c.y, sun_c.z + math.sin(a) * 5.0)
            p1 = (sun_c.x + math.cos(a) * 11.5, sun_c.y, sun_c.z + math.sin(a) * 11.5)
            lines.append(([p0, p1], 2, 0.020, False, 0.80))

    # 38 Procedural 3D Architectural Skyscrapers framing the avenue
    for i in range(38):
        side = -1 if i % 2 == 0 else 1
        x = side * rng.uniform(3.4, 15.5)
        y = rng.uniform(-1.0, 34.0)
        w = rng.uniform(1.2, 3.2)
        d = rng.uniform(1.2, 3.0)
        h = rng.uniform(3.0, 12.5) * (0.65 + (y + 2.0) / 40.0)
        mat_i = 0 if i % 3 != 0 else 2
        lines.extend(box_edges(x, y, 0.0, w, d, h, mat_i, 0.017))
        # Spire antenna on tall towers
        if h > 8.5:
            lines.append(([(x, y, h), (x, y, h + 2.2)], 1, 0.014, False, 0.92))
        # Horizontal architectural floor ribs
        for fl in range(1, int(h), 2):
            lines.append(([(x - w / 2, y - d / 2, fl), (x + w / 2, y - d / 2, fl)], 2, 0.008, False, 0.45))

    add_polylines(drawing, lines)

    # Native Blender 5.2 Grease Pencil Noise + Progressive Build modifiers!
    noise = gp_obj.modifiers.new("HandBoil", type="GREASE_PENCIL_NOISE")
    noise.factor = 0.035
    noise.factor_thickness = 0.25
    noise.use_random = True
    noise.step = 2

    build = gp_obj.modifiers.new("BuildSketch", type="GREASE_PENCIL_BUILD")
    build.mode = "CONCURRENT"
    build.transition = "GROW"
    build.start_delay = 1
    build.length = 22
    build.concurrent_time_alignment = "START"

    for f in range(1, 25):
        u = (f - 1) / 23.0
        # Sweeping 3D cinema crane camera flight through the Grease Pencil city!
        cam_obj.location = (math.sin(u * 1.4) * 2.2, -10.0 + u * 6.5, 3.2 + u * 2.6)
        target = Vector((0.0, 16.0, 4.2 + u * 1.8))
        direction = target - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.frame_set(f)
        scene.render.filepath = os.path.join(out_dir, f"{tag}_{f:02d}.png")
        bpy.ops.render.render(write_still=True)

    print(f"[Blender 5.2 GP] Rendered 24-frame 3D {tag} sequence!", flush=True)


# =============================================================================
# 2) CEL-SHADED 80s RETRO WEDGE SPORTS CAR (Grease Pencil Fill + Boiling Ink!)
# =============================================================================
def render_retro_car():
    scene = reset_scene()
    out_dir = os.path.join(OUT_ROOT, "retro_car")
    os.makedirs(out_dir, exist_ok=True)

    cam_data = bpy.data.cameras.new("OrthoCar")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 3.5556
    cam_obj = bpy.data.objects.new("OrthoCar", cam_data)
    cam_obj.location = (0.0, -5.0, 0.0)
    cam_obj.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    m_body = make_gp_mat("Body", stroke_rgba=(0.95, 0.97, 1.0, 1.0), fill_rgba=(0.14, 0.16, 0.28, 1.0))
    m_roof = make_gp_mat("Roof", stroke_rgba=(0.70, 0.90, 1.0, 1.0), fill_rgba=(0.24, 0.28, 0.44, 1.0))
    m_glass = make_gp_mat("Glass", stroke_rgba=(0.45, 0.88, 1.0, 1.0), fill_rgba=(0.06, 0.10, 0.20, 1.0))
    m_tail = make_gp_mat("Tail", stroke_rgba=(1.0, 0.35, 0.55, 1.0), fill_rgba=(1.0, 0.12, 0.35, 1.0))
    m_rim = make_gp_mat("Rim", stroke_rgba=(1.0, 0.65, 0.88, 1.0), fill_rgba=None)
    m_tire = make_gp_mat("Tire", stroke_rgba=(0.40, 0.45, 0.65, 1.0), fill_rgba=(0.04, 0.05, 0.09, 1.0))

    gp_obj, layer = new_gp_obj("RetroCarGP", [m_body, m_roof, m_glass, m_tail, m_rim, m_tire])

    # Render 8 looping frames with subtle suspension bounce & authentic boiling hand-drawn ink!
    for f in range(1, 9):
        frame = layer.frames.new(f)
        d = frame.drawing
        bob = math.sin(f / 8.0 * math.pi * 2.0) * 0.008
        y0 = -0.58 + bob
        lines = []

        # Rear tires (left & right)
        lines.append(([(-0.56, 0, y0 - 0.12), (-0.36, 0, y0 - 0.12), (-0.36, 0, y0 + 0.08), (-0.56, 0, y0 + 0.08)], 5, 0.007, True, 1.0))
        lines.append(([(0.36, 0, y0 - 0.12), (0.56, 0, y0 - 0.12), (0.56, 0, y0 + 0.08), (0.36, 0, y0 + 0.08)], 5, 0.007, True, 1.0))

        # Main wide wedge lower rear chassis (iconic 80s Countach / Testarossa / AE86 silhouette)
        body_poly = [
            (-0.62, 0, y0 + 0.02), (-0.58, 0, y0 + 0.24), (-0.42, 0, y0 + 0.29),
            ( 0.42, 0, y0 + 0.29), ( 0.58, 0, y0 + 0.24), ( 0.62, 0, y0 + 0.02),
            ( 0.52, 0, y0 - 0.04), (-0.52, 0, y0 - 0.04),
        ]
        lines.append((body_poly, 0, 0.008, True, 1.0))

        # Upper cabin / fastback roofline
        roof_poly = [
            (-0.44, 0, y0 + 0.28), (-0.32, 0, y0 + 0.48),
            ( 0.32, 0, y0 + 0.48), ( 0.44, 0, y0 + 0.28),
        ]
        lines.append((roof_poly, 1, 0.007, True, 1.0))

        # Rear louvered fastback glass window
        glass_poly = [
            (-0.36, 0, y0 + 0.30), (-0.27, 0, y0 + 0.45),
            ( 0.27, 0, y0 + 0.45), ( 0.36, 0, y0 + 0.30),
        ]
        lines.append((glass_poly, 2, 0.005, True, 1.0))
        # Iconic 80s rear window louvers
        for lv in (0.34, 0.38, 0.42):
            w_lv = 0.32 - (lv - 0.30) * 0.55
            lines.append(([(-w_lv, 0, y0 + lv), (w_lv, 0, y0 + lv)], 2, 0.004, False, 0.85))

        # Full-width glowing crimson 80s tail-light bar + dual brake clusters!
        lines.append(([(-0.54, 0, y0 + 0.13), (-0.22, 0, y0 + 0.13), (-0.22, 0, y0 + 0.20), (-0.54, 0, y0 + 0.20)], 3, 0.006, True, 1.0))
        lines.append(([( 0.22, 0, y0 + 0.13), ( 0.54, 0, y0 + 0.13), ( 0.54, 0, y0 + 0.20), ( 0.22, 0, y0 + 0.20)], 3, 0.006, True, 1.0))
        lines.append(([(-0.20, 0, y0 + 0.155), (0.20, 0, y0 + 0.155)], 3, 0.009, False, 1.0))

        # Sleek rear spoiler wing
        lines.append(([(-0.56, 0, y0 + 0.31), (0.56, 0, y0 + 0.31)], 4, 0.010, False, 0.96))
        lines.append(([(-0.46, 0, y0 + 0.27), (-0.48, 0, y0 + 0.31)], 4, 0.006, False, 0.9))
        lines.append(([( 0.46, 0, y0 + 0.27), ( 0.48, 0, y0 + 0.31)], 4, 0.006, False, 0.9))

        # Neon rim-light highlight across shoulder & roof edge
        lines.append(([(-0.58, 0, y0 + 0.24), (-0.42, 0, y0 + 0.29), (0.42, 0, y0 + 0.29), (0.58, 0, y0 + 0.24)], 4, 0.005, False, 0.95))

        add_polylines(d, lines)

    noise = gp_obj.modifiers.new("CarBoil", type="GREASE_PENCIL_NOISE")
    noise.factor = 0.005
    noise.factor_thickness = 0.15
    noise.use_random = True
    noise.step = 1

    for f in range(1, 9):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(out_dir, f"car_{f:02d}.png")
        bpy.ops.render.render(write_still=True)

    print("[Blender 5.2 GP] Rendered 8-frame cel-shaded 80s retro car loop!", flush=True)


# =============================================================================
# 3) POETIC BALCONY TRAVELER SILHOUETTE WITH WIND-BLOWN HAIR & COFFEE STEAM
# =============================================================================
def render_balcony_traveler():
    scene = reset_scene()
    out_dir = os.path.join(OUT_ROOT, "balcony_traveler")
    os.makedirs(out_dir, exist_ok=True)

    cam_data = bpy.data.cameras.new("OrthoTrav")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 3.5556
    cam_obj = bpy.data.objects.new("OrthoTrav", cam_data)
    cam_obj.location = (0.0, -5.0, 0.0)
    cam_obj.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    m_sil = make_gp_mat("Silhouette", stroke_rgba=(1.0, 0.78, 0.62, 0.95), fill_rgba=(0.07, 0.06, 0.14, 0.98))
    m_rail = make_gp_mat("Rail", stroke_rgba=(1.0, 0.82, 0.68, 0.82), fill_rgba=(0.05, 0.05, 0.11, 0.96))
    m_steam = make_gp_mat("Steam", stroke_rgba=(1.0, 0.92, 0.86, 0.55), fill_rgba=None)

    gp_obj, layer = new_gp_obj("TravelerGP", [m_sil, m_rail, m_steam])

    for f in range(1, 13):
        frame = layer.frames.new(f)
        d = frame.drawing
        ph = (f - 1) / 12.0 * math.pi * 2.0
        lines = []

        # Rooftop balcony railing across lower third
        rail_y = -0.36
        lines.append(([(-1.82, 0, rail_y), (1.82, 0, rail_y)], 1, 0.015, False, 1.0))
        lines.append(([(-1.82, 0, rail_y - 0.05), (1.82, 0, rail_y - 0.05)], 1, 0.006, False, 0.8))
        for rx in (-1.55, -1.05, -0.55, -0.05, 0.45, 0.95, 1.45):
            lines.append(([(rx, 0, rail_y), (rx, 0, -1.05)], 1, 0.009, False, 0.95))

        # Small weathered balcony table & steaming ceramic mug on left
        tx = -0.82
        lines.append(([(tx - 0.24, 0, -0.56), (tx + 0.24, 0, -0.56)], 1, 0.012, False, 0.95))
        lines.append(([(tx - 0.18, 0, -0.56), (tx - 0.20, 0, -1.05)], 1, 0.008, False, 0.9))
        lines.append(([(tx + 0.18, 0, -0.56), (tx + 0.20, 0, -1.05)], 1, 0.008, False, 0.9))
        # Ceramic mug silhouette
        lines.append(([(tx - 0.06, 0, -0.56), (tx - 0.055, 0, -0.45), (tx + 0.055, 0, -0.45), (tx + 0.06, 0, -0.56)], 0, 0.006, True, 1.0))
        # Animated curling coffee steam wisps!
        for sw in (-0.02, 0.02):
            spts = []
            for k in range(10):
                u = k / 9.0
                sx = tx + sw + math.sin(u * 4.5 - ph + sw * 30) * 0.035 * u
                sy = -0.43 + u * 0.26
                spts.append((sx, 0, sy))
            lines.append((spts, 2, 0.005, False, 0.65))

        # Poetic anime traveler silhouette leaning on railing (right-of-center rule-of-thirds!)
        cx = 0.44
        sway = math.sin(ph) * 0.025
        sway2 = math.cos(ph) * 0.032

        # Vintage jacket torso + wind-swept hem
        torso = [
            (cx - 0.16, 0, -1.02),
            (cx - 0.18 + sway * 0.3, 0, -0.52),
            (cx - 0.15, 0, -0.22),
            (cx - 0.05, 0, -0.15),
            (cx + 0.06, 0, -0.15),
            (cx + 0.18, 0, -0.22),
            (cx + 0.23 + sway, 0, -0.56),
            (cx + 0.27 + sway2, 0, -1.02),
        ]
        lines.append((torso, 0, 0.007, True, 1.0))

        # Head circle
        head = []
        for k in range(25):
            a = k / 24.0 * math.pi * 2.0
            head.append((cx + 0.01 + math.cos(a) * 0.095, 0, -0.02 + math.sin(a) * 0.112))
        lines.append((head, 0, 0.007, True, 1.0))

        # 5 animated wind-blown hair strands & fluttering scarf tail!
        for h_i in range(5):
            hpts = []
            for k in range(7):
                u = k / 6.0
                hx = cx + 0.05 + u * (0.16 + h_i * 0.035)
                hy = (0.04 - h_i * 0.028) - u * 0.04 + math.sin(ph + u * 3.8 + h_i * 0.9) * 0.025 * u
                hpts.append((hx, 0, hy))
            lines.append((hpts, 0, 0.012 - h_i * 0.0012, False, 0.96))

        # Fluttering scarf streaming to the right in the morning breeze
        scarf = []
        for k in range(10):
            u = k / 9.0
            sx = cx + 0.06 + u * 0.42
            sy = -0.17 - u * 0.08 + math.sin(ph * 1.0 - u * 4.2) * 0.045 * u
            scarf.append((sx, 0, sy))
        lines.append((scarf, 0, 0.020, False, 0.96))

        add_polylines(d, lines)

    noise = gp_obj.modifiers.new("TravBoil", type="GREASE_PENCIL_NOISE")
    noise.factor = 0.004
    noise.factor_thickness = 0.14
    noise.use_random = True
    noise.step = 1

    for f in range(1, 13):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(out_dir, f"traveler_{f:02d}.png")
        bpy.ops.render.render(write_still=True)

    print("[Blender 5.2 GP] Rendered 12-frame animated balcony traveler loop!", flush=True)


if __name__ == "__main__":
    render_city_blueprint(is_golden=False)
    render_city_blueprint(is_golden=True)
    render_retro_car()
    render_balcony_traveler()
