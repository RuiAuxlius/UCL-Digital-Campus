"""Between Lectures / a camera-only Blender 5.2 edit in native campus coordinates.

Build after lecture_cameras15.py and lecture_ambience15.py. Use --check to
reopen and verify. --audit tests the negatives without Blender, audio or writes.
No viewer import, GPU jobs, handlers, movie strips or master-file writes.
"""
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
import sys
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
D = HERE.parent
sys.path[:0] = [str(HERE), str(D)]
VENUES = os.environ.get("UCL_HALLS16", "0") == "1"
if VENUES:
    import lecture_drop16 as drop
else:
    import lecture_drop15 as drop
from fastcurves import curves

LOG = D / ("logs/Halls16" if VENUES else "logs")
WORK = D / ("tmp/films/Lectures16" if VENUES else "tmp/films/Lectures")
EDIT = LOG / "LectureCameras15.json"
SAFETY = LOG / "LectureSafety15.json"
AUDIO = WORK / "mix.wav"
OUT = D.parent / "17_Exports/London/Workshop" / drop.FILENAME
REPORT = LOG / "LectureRig15.json"
MASTER = "00   /   Between Lectures   /   Shot list + mix"
READ_ME = "00   /   Between Lectures"
INSTALL = "lecture_drop16.py" if VENUES else "lecture_drop15.py"
ASPECT = 16 / 9
# Thresholds in the corresponding native units. Do not manufacture animation
# from the last bit of the source float32 projection matrices.
NOISE = dict(lens=0.00002, shift_x=2e-7, shift_y=2e-7, clip_start=1e-7, clip_end=.004)
LIMITS = dict(position_error_m=.00025, axis_error_deg=.00025, lens_error_mm=.0001,
              shift_error=2e-6, near_error_m=.000001, far_error_m=.01,
              framing_error_px=.025, focus_error_m=.0001)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / norm(x)[..., None]


def dot(x, y):
    return np.sum(x * y, axis=-1)


def quaternions(m):
    """Choose the largest component for numerical stability even at 180 degrees."""
    a, b, c, d, e, f, g, h, i = m.reshape(-1, 9).T
    variants = np.array([
        [1+a+e+i, h-f, c-g, d-b],
        [h-f, 1+a-e-i, b+d, c+g],
        [c-g, b+d, 1-a+e-i, f+h],
        [d-b, c+g, f+h, 1-a-e+i],
    ]).transpose(2, 0, 1)
    q = unit(variants[np.arange(len(m)), variants.diagonal(axis1=1, axis2=2).argmax(axis=1)])
    signs = np.where(dot(q[1:], q[:-1]) < 0, -1., 1.)
    q[1:] *= np.cumprod(signs)[:, None]
    return q


def rotations(q):
    w, x, y, z = unit(q).T
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)],
        [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)],
        [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)],
    ]).transpose(2, 0, 1)


class Take:
    def __init__(self, row):
        self.row = row
        shot = row["shot"]
        self.frames = np.arange(row["first"], drop.end(row) + 1)
        require(row["start"] == 1 and len(self.frames) > 1, f"Invalid trim {shot}")
        require(row["file"] == f"cam{shot}.ucl", f"Unexpected filename {shot}")
        src = WORK / "negatives" / drop.site(row) / row["file"]
        body = src.read_bytes()
        require(hashlib.sha256(body).hexdigest() == row["sha256"], f"Changed negative {shot}")
        raw = np.frombuffer(body, "<f4").reshape(len(self.frames), 36).astype(float)
        require(np.isfinite(raw).all(), f"Non-finite frame {shot}")
        self.xyz = raw[:, 32:35]
        self.view = m = raw[:, :16].reshape(-1, 4, 4).transpose(0, 2, 1)
        # Rows 0 and 1 encode both the gate and the basis. Preserve roll. Gate()
        # already accounted for architectural shift when it reframed the negative.
        front = unit(m[:, 3, :3])
        across = m[:, 0, :3]
        sx = dot(front, across)
        sy = dot(front, m[:, 1, :3])
        side = unit(across - sx[:, None] * front)
        up = unit(np.cross(side, front))
        self.axes = np.stack([side, up, -front], axis=2)
        self.q = quaternions(self.axes)
        fx = dot(across, side)
        fy = dot(m[:, 1, :3], up)
        require(np.min(fx) > 0 and np.max(np.abs(fy/fx - ASPECT)) < 1e-5,
                f"Expected a horizontal 16:9 gate for {shot}")
        # The negatives use reversed Z. Extract both physical clip distances.
        depth = -dot(m[:, 2, :3], front)
        z0 = dot(m[:, 2, :3], self.xyz) + m[:, 2, 3]
        self.optics = dict(lens=18*fx, shift_x=-.5*sx, shift_y=-.5*sy/ASPECT,
                           clip_start=z0/(1+depth), clip_end=z0/depth)
        require(np.min(depth) > 0 and np.min(z0) > 0, f"Invalid depth range {shot}")
        self.animated, self.static = {}, {}
        for k, values in self.optics.items():
            if np.ptp(values) > NOISE[k]:
                self.animated[k] = values
            else:
                self.static[k] = (0. if k.startswith("shift") and np.max(np.abs(values)) < NOISE[k]
                                  else float(np.median(values)))
        lens = self.optics["lens"]
        require(abs(lens[0] - row["mm"]) < .0001 and abs(np.ptp(lens) - row["lens_travel"]) < .00003,
                f"Lens summary mismatch {shot}")
        require(abs(np.sum(norm(np.diff(self.xyz, axis=0))) - row["length"]) < .0001,
                f"Move length mismatch {shot}")
        require(("sharp" in row) == ("stop" in row), f"Incomplete focus cue {shot}")
        if "sharp" in row:
            require(min(dot(front, row["sharp"] - self.xyz)) > .35 and row["stop"] > 0,
                    f"Focus point behind camera {shot}")

    def predicted(self):
        optical = {k: v.astype("f4").astype(float) for k, v in self.animated.items()}
        optical.update({k: float(np.float32(v)) for k, v in self.static.items()})
        return self.measure(self.xyz, rotations(self.q.astype("f4").astype(float)), optical)

    def measure(self, xyz, axes, optical, select=slice(None), projection=None):
        # Compare rays all the way out to the four film corners in UHD pixels.
        # Work relative to the eye to avoid subtracting large world translations.
        origin = self.xyz[select]
        intended = self.axes[select]
        view = self.view[select, :, :3]
        cross = np.cross(axes, intended, axis=1)
        angles = np.arctan2(np.linalg.norm(cross, axis=1), np.sum(axes * intended, axis=1))
        report = dict(position_error_m=float(norm(xyz - origin).max()),
                      axis_error_deg=float(np.degrees(angles).max()))
        for prop, key in [("lens", "lens_error_mm"), ("shift_x", "shift_error"),
                          ("shift_y", "shift_error"), ("clip_start", "near_error_m"),
                          ("clip_end", "far_error_m")]:
            error = float(np.max(np.abs(optical[prop] - self.optics[prop][select])))
            report[key] = max(report.get(key, 0), error)
        if projection is None:
            fx = np.asarray(optical["lens"])[..., None] / 18
            sx = 2*np.asarray(optical["shift_x"])[..., None]
            sy = 2*np.asarray(optical["shift_y"])[..., None]*ASPECT
            test = np.stack([fx*axes[:, :, 0] + sx*axes[:, :, 2],
                             ASPECT*fx*axes[:, :, 1] + sy*axes[:, :, 2], -axes[:, :, 2]], axis=1)
        else:
            test = projection[:, [0, 1, 3], :3] @ axes.transpose(0, 2, 1)
        actual = view[:, [0, 1, 3], :]
        # Solve directly for rays in the original projection, including any offset.
        corners = np.array([[-1, 1, -1, 1, 0], [1, 1, -1, -1, 0], [1, 1, 1, 1, 1]])
        rays = np.linalg.inv(actual) @ corners
        projected = test @ rays
        pixels = (projected[:, :2] / projected[:, 2:] - corners[:2]) * np.array([[1920], [1080]])
        report["framing_error_px"] = float(np.linalg.norm(pixels, axis=1).max())
        accept(report, self.row["shot"])
        return report


def accept(errors, shot):
    for key, value in errors.items():
        require(value < LIMITS[key], f"{shot} {key} = {value} exceeds {LIMITS[key]}")


def maxima(metrics):
    return {key: max(m.get(key, 0.) for m in metrics) for key in LIMITS}


def sources():
    encoded = EDIT.read_bytes()
    digest = hashlib.sha256(encoded).hexdigest()
    edit = json.loads(encoded)
    rows = edit["items"]
    require(rows and edit["rate"] == 24 and not edit["warnings"], "Incomplete or flagged shot list")
    require(len({r["shot"] for r in rows}) == len(rows), "Duplicate shot ID")
    require([r["first"] for r in rows] == [1] + [drop.end(r)+1 for r in rows[:-1]]
            and drop.end(rows[-1]) == edit["frames"], "Timeline gap or overlap")
    expected = [(ch["id"], ch["shots"]) for ch in edit["chapters"]]
    actual = [(n, [r["shot"] for r in group])
              for n, group in itertools.groupby(rows, key=lambda r: r["section"])]
    require(actual == expected, "The chapter list and camera frames disagree")
    for area, name in drop.MASTERS.items():
        index = D / ("east/logs" if area == "East" else "logs") / (name + ".json")
        source = edit["sources"][area]
        require(source["source"] == name + ".blend" and source["sha256"] == load(index)["sha256"],
                "Wrong edition for " + area)
    safe = load(SAFETY)
    # Safety is grouped by campus, while the film returns west at the end.
    require(safe["edit"] == digest and not safe["alerts"]
            and sorted((s["shot"], s["samples"]) for s in safe["checked"])
            == sorted((r["shot"], r["end"] * r["taps"]) for r in rows), "Run camera safety checks first")
    takes = {r["shot"]: Take(r) for r in rows}
    return edit, digest, takes


def audio_info(edit, digest):
    if not AUDIO.is_file():
        raise FileNotFoundError(f"Missing {AUDIO}. Finish video/lecture_ambience15.py first.")
    with wave.open(str(AUDIO), "rb") as wav:
        require((wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) == (48000, 2, 3),
                "Expected a stereo 48 kHz / 24-bit mix")
        samples = wav.getnframes()
        require(samples*edit["rate"] == edit["frames"]*48000, "Audio and video durations differ")
    sound = sha(AUDIO)
    if (WORK / "sound.json").is_file():
        mix = load(WORK / "sound.json")
        rec = WORK / "soundwalk.json"
        require(mix["pcm"] == sound and mix["samples"] == samples, "Changed mix.wav")
        require(mix["source"]["files"] == sha(rec) and load(rec)["input"]["cameras"] == digest,
                "This sound walk belongs to another camera edit")
    return sound, samples


def scene_name(index, rows):
    return f"{index:02d}   /   {drop.PLACES[drop.site(rows[0])]}   /   {rows[0]['first']}–{drop.end(rows[-1])}"


def install_take(scene, col, take):
    import bpy
    row = take.row
    name = drop.camera_name(row)
    optics = bpy.data.cameras.new(name)
    optics.type = "PERSP"
    optics.sensor_fit = "HORIZONTAL"
    optics.sensor_width = 36.
    optics.display_size = .22
    for prop in take.optics:
        setattr(optics, prop, take.static[prop] if prop in take.static else float(take.animated[prop][0]))
    if take.animated:
        curves(optics, take.frames, take.animated, f'Optics   /   {row["shot"]}')
    ob = bpy.data.objects.new(name, optics)
    col.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.location, ob.rotation_quaternion = take.xyz[0], take.q[0]
    curves(ob, take.frames, dict(location=take.xyz, rotation_quaternion=take.q), name)
    area = drop.site(row)
    for prop, value in {
        "Shot": row["shot"], "Chapter": row["section"], "Site": area,
        "Master": drop.MASTERS[area], "First": row["first"], "Last": drop.end(row),
        "Frames": row["end"], "Title": row["label"] or row["source"], "Source": row["source"],
        "Original move": json.dumps(row["rule"]), "Metres": row["length"],
        "Weather cue": row["weather"], "Exposure EV": row["ev"], "Shutter": row["shutter"],
        "Take time s": row["seconds"], "Gate cue": row["gate"], "Sound walk": row["id"],
        "Camera SHA256": row["sha256"], "Original SHA256": row["parent"],
    }.items():
        ob[prop] = value
    optics.dof.use_dof = "sharp" in row
    if "sharp" in row:
        target = bpy.data.objects.new(drop.focus_name(row), None)
        target["Focus of"] = row["shot"]
        target.empty_display_type = "PLAIN_AXES"
        target.empty_display_size = .05
        target.location = row["sharp"]
        col.objects.link(target)
        optics.dof.focus_object = target
        optics.dof.aperture_fstop = row["stop"]
    scene.timeline_markers.new(name, frame=row["first"]).camera = ob
    if row["first"] == scene.frame_start:
        scene.camera = ob
    return ob


def timecode(frame, rate):
    seconds, f = divmod(frame-1, rate)
    return f"{seconds//60:02d}:{seconds%60:02d}:{f:02d}"


def slates(edit, takes):
    """The VSE is a readable index at speed. Nothing is projected onto the cameras."""
    n = edit["frames"]
    white, muted = (.968, .957, .918), (.75, .794, .81)
    warm, cool = (.95, .738, .44), (.48, .84, .852)
    yield "Ground", 2, 1, n, "", 0, 0, (.059, .096, .126)
    yield "Edition", 3, 1, n, "U C L     /     B E T W E E N    L E C T U R E S", .815, 48, muted
    for i, rows in enumerate(drop.spans(edit["items"]), 1):
        campus = drop.site(rows[0])
        title = f"{i:02d}     /     {drop.PLACES[campus].upper()}      +      {drop.MASTERS[campus]}"
        yield f"Origin {i}", 4, rows[0]["first"], drop.end(rows[-1]), title, .183, 54, muted
    for chapter in edit["chapters"]:
        first, last = (takes[chapter["shots"][j]].row for j in (0, -1))
        title = f'{chapter["id"]:02d}     /     {chapter["name"][0].upper()}'
        yield f'Chapter {chapter["id"]}', 5, first["first"], drop.end(last), title, .676, 62, (
            cool if first["east"] else warm)
    for row in edit["items"]:
        shot, first, last = row["shot"], row["first"], drop.end(row)
        title = drop.label(row).replace(" | ", "   /   ")
        lens = takes[shot].optics["lens"]
        focal = f"{lens[0]:.2f}"
        if "lens" in takes[shot].animated:
            focal += f" → {lens[-1]:.2f}"
        stop = f'     f/{row["stop"]:g}' if "stop" in row else ""
        line = f'{shot}      /      {timecode(first, edit["rate"])}      /      {first}–{last}      /      {focal} mm{stop}'
        size = min(168, round(4350 / max(len(title), 1)))
        yield f"Shot {shot}", 6, first, last, title, .526, size, white
        yield f"Lens {shot}", 7, first, last, line, .373, 63, muted


def logging_board(scene, edit, takes, sound_hash):
    import bpy
    font = bpy.data.fonts.load(str(D / "data/type/DM_Sans.ttf"))
    font.pack()
    editor = scene.sequence_editor_create()
    snd = editor.strips.new_sound("Concertino   /   Campus mix", str(AUDIO), 1, 1)
    snd.show_waveform = True
    if snd.frame_final_duration == edit["frames"] + 1:
        snd.frame_final_duration = edit["frames"]
    require(snd.frame_final_duration == edit["frames"], "Mix strip length mismatch")
    for name, ch, first, last, text, y, size, rgb in slates(edit, takes):
        strip = editor.strips.new_effect(name, "TEXT" if text else "COLOR", ch, first, length=last+1-first)
        if not text:
            strip.color = rgb
            continue
        strip.text, strip.font = text, font
        strip.color = (*rgb, 1.)
        strip.font_size = size
        strip.location = (.5, y)
        strip.alignment_x = strip.anchor_x = strip.anchor_y = "CENTER"
        strip.use_shadow = strip.use_outline = strip.use_box = False
        strip.wrap_width = 1.
        strip.blend_type = "ALPHA_OVER"
    for row in edit["items"]:
        scene.timeline_markers.new(drop.camera_name(row), frame=row["first"])
    # Store one independent sound strip in the index, never in each camera scene.
    scene["Audio SHA256"] = sound_hash
    bpy.ops.file.pack_all()
    require(snd.sound.packed_file and font.packed_file, "Mix or typeface was not packed")
    snd.sound.filepath = "//Between Lectures - mix.wav"
    font.filepath = "//DM_Sans.ttf"


def notes(edit):
    rows = edit["items"]
    sections = drop.spans(rows)
    return f"""BETWEEN LECTURES   /   课间     ·     UCL LONDON

{len(rows)} shots   /   {edit['frames']} frames   /   {edit['rate']} fps
Each scene keeps the film's frame numbers. The last frame is inclusive.

00   Shot slates and the packed stereo mix. This is the timing reference.
Switch to Modeling or Animation for the camera scenes, then use Numpad 0.
Choose a marker to find a cut. The buildings live in their native masters.
The camera file contains no architecture, weather, actors or finished movie.

To see the moves inside the model, open the appropriate master or a copy.
Open tools/{INSTALL} in its Text Editor, or append the text block
of that name from this file. Run once. CHAPTER or SHOT limits the range.
The import creates new scenes sharing the source architecture. No auto-run.
Save As a new file if you want to keep the added scenes.

00 是场记和混音。到 Modeling 工作区查看真实相机与焦点。
在对应主工程的文字编辑器打开 {INSTALL} 后运行。
按原片帧号播放。新场景共享模型，可另存副本。手册见 tools/LectureCameras.md。
场记中的数字依次是镜号、入点分秒帧、全片帧区间、焦距和可选光圈。
相机文件不含建筑、天气、人物或成片画面。

""" + "\n".join(scene_name(i, part) + "    /    " + drop.MASTERS[drop.site(part[0])]
                 for i, part in enumerate(sections, 1)) + "\n\n" + "\n".join(
        f'{r["shot"]}     {r["first"]:4}–{drop.end(r):4}     {r["label"] or r["source"]}' for r in rows)


def assemble(path, edit, digest, takes, sound_hash):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.edit.use_global_undo = False
    main = bpy.context.scene
    main.name = MASTER
    drop.configure(main, 1, edit["frames"], edit["rate"])
    main["Edit SHA256"] = digest
    main.render.use_sequencer = True
    main.render.use_compositing = False
    main.view_settings.view_transform = "Standard"
    main.render.filepath = "//Renders/Between Lectures/Slates_"
    logging_board(main, edit, takes, sound_hash)
    chapters = {ch["id"]: ch["name"][0] for ch in edit["chapters"]}
    for i, rows in enumerate(drop.spans(edit["items"]), 1):
        place = drop.site(rows[0])
        scene = bpy.data.scenes.new(scene_name(i, rows))
        scene["Master"] = drop.MASTERS[place]
        scene["Source SHA256"] = edit["sources"][place]["sha256"]
        scene["Edit SHA256"] = digest
        scene["Use"] = f"Camera library. For buildings run {INSTALL} in " + scene["Master"]
        drop.configure(scene, rows[0]["first"], drop.end(rows[-1]), edit["rate"])
        scene.render.filepath = f"//Renders/Between Lectures/{i:02}_"
        scene.unit_settings.system = "METRIC"
        scene.unit_settings.scale_length = 1.
        for section, sub in itertools.groupby(rows, key=lambda r: r["section"]):
            col = bpy.data.collections.new(f"{section:02d}   /   {chapters[section]}")
            scene.collection.children.link(col)
            col.color_tag = "COLOR_04" if place == "East" else "COLOR_02"
            col["Master"] = scene["Master"]
            for row in sub:
                install_take(scene, col, takes[row["shot"]])
        scene.frame_set(scene.frame_start)
    for name, body in [(READ_ME, notes(edit)), (drop.INDEX, EDIT.read_text(encoding="utf8")),
                       (INSTALL, (HERE / INSTALL).read_text(encoding="utf8")),
                       ("OFL.txt", (D / "data/type/OFL.txt").read_text(encoding="utf8"))]:
        text = bpy.data.texts.new(name)
        text.write(body)
        text.use_fake_user = True
    # Present a slate on opening. The Modeling workspace remains a normal 3D view.
    if bpy.context.screen:
        areas = [a for a in bpy.context.screen.areas if a.type == "VIEW_3D"]
        if areas:
            area = max(areas, key=lambda a: a.width * a.height)
            area.type = "SEQUENCE_EDITOR"
            area.spaces.active.view_type = "SEQUENCER_PREVIEW"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "TEXT_EDITOR":
                area.spaces.active.text = bpy.data.texts[READ_ME]
            if area.type == "VIEW_3D":
                area.spaces.active.use_local_camera = False
                area.spaces.active.clip_start = .01
                area.spaces.active.clip_end = 6000.
    main.frame_set(1)
    require("FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True),
            "Saving the camera edit failed")


def read_channels(block, times, expected):
    ad = block.animation_data
    require(ad and ad.action and not ad.drivers and not ad.nla_tracks,
            f"Expected a direct action on {block.name}")
    result = {}
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            for curve in bag.fcurves:
                key = curve.data_path, curve.array_index
                points = curve.keyframe_points
                require(key not in result and len(points) == len(times)
                        and not curve.mute and not curve.modifiers, f"Bad channel {block.name} {key}")
                pairs = np.empty((len(times), 2), dtype="f4")
                points.foreach_get("co", pairs.ravel())
                require(np.array_equal(pairs[:, 0], times) and np.isfinite(pairs).all()
                        and all(k.interpolation == "LINEAR" for k in points),
                        f"Missing frame or non-linear key on {block.name} {key}")
                result[key] = pairs[:, 1].astype(float)
    require(set(result) == expected, f"Missing or extra channels on {block.name}")
    return result


def verify_format(scene, rows, rate, program=False):
    r = scene.render
    require((scene.frame_start, scene.frame_end, scene.frame_step, scene.use_preview_range)
            == (rows[0]["first"], drop.end(rows[-1]), 1, False), "Timeline mismatch in " + scene.name)
    require((r.fps, r.fps_base, r.frame_map_old, r.frame_map_new) == (rate, 1., 100, 100)
            and (r.resolution_x, r.resolution_y, r.pixel_aspect_x, r.pixel_aspect_y) == (3840, 2160, 1., 1.)
            and not r.use_border and r.use_sequencer == program, "Timing or gate changed in " + scene.name)
    marks = sorted(scene.timeline_markers, key=lambda m: m.frame)
    require([(m.frame, m.name) for m in marks] == [(r["first"], drop.camera_name(r)) for r in rows],
            "Missing or mistimed markers in " + scene.name)
    return marks


def verify_program(scene, edit, takes, sound_hash, digest):
    marks = verify_format(scene, edit["items"], edit["rate"], True)
    require(all(not m.camera for m in marks) and not scene.objects and scene["Edit SHA256"] == digest,
            "Unexpected camera or wrong index in the slate scene")
    strips = {s.name: s for s in scene.sequence_editor.strips}
    sound, = [s for s in strips.values() if s.type == "SOUND"]
    require(sound.frame_final_start == 1 and sound.frame_final_duration == edit["frames"]
            and not sound.mute and sound.channel == 1 and sound.sound.packed_file,
            "Invalid sound strip or linked audio")
    packed_hash = hashlib.sha256(sound.sound.packed_file.data).hexdigest()
    require(packed_hash == sound_hash == scene["Audio SHA256"], "Packed audio does not match the stereo mix")
    cards = list(slates(edit, takes))
    require(len(strips) == len(cards)+1, "Missing or extra VSE strips")
    for name, channel, first, last, text, _, _, _ in cards:
        strip = strips[name]
        require((strip.channel, strip.frame_final_start, strip.frame_final_end) == (channel, first, last+1)
                and not strip.mute, f"Bad slate timing on {name}")
        if text:
            require(strip.type == "TEXT" and strip.text == text and strip.font.packed_file,
                    "Changed slate or unpacked type in " + name)
        else:
            require(strip.type == "COLOR", "Unexpected picture strip")
    return len(cards)


def verify_camera(scene, camera, take, check_keys=True):
    import bpy
    row = take.row
    shot = row["shot"]
    require(camera and camera.type == "CAMERA" and camera.get("Shot") == shot
            and camera["Camera SHA256"] == row["sha256"] and camera["Master"] == drop.MASTERS[drop.site(row)]
            and camera["First"] == row["first"] and camera["Last"] == drop.end(row),
            f"Wrong active camera at {row['first']}")
    data = camera.data
    require(data.type == "PERSP" and data.sensor_fit == "HORIZONTAL" and data.sensor_width == 36.
            and camera.rotation_mode == "QUATERNION" and not camera.constraints and not camera.parent,
            f"Unexpected transform or camera type at {shot}")
    target = data.dof.focus_object
    require(bool(target) == data.dof.use_dof == ("sharp" in row), f"Wrong focus mode on {shot}")
    if target:
        require(scene.objects.get(target.name) == target and target.get("Focus of") == shot
                and not target.parent and not target.constraints and not target.animation_data
                and abs(data.dof.aperture_fstop-row["stop"]) < 1e-5, f"Invalid focus target on {shot}")
    measurements = []
    if check_keys:
        q = read_channels(camera, take.frames, {("location", j) for j in range(3)} |
                          {("rotation_quaternion", j) for j in range(4)})
        xyz = np.column_stack([q["location", j] for j in range(3)])
        rot = np.column_stack([q["rotation_quaternion", j] for j in range(4)])
        require(np.max(np.abs(norm(rot)-1)) < 1e-5 and np.min(dot(rot[1:], rot[:-1])) > 0.,
                f"Invalid quaternion or discontinuity at {shot}")
        optical = {k: getattr(data, k) for k in take.static}
        if take.animated:
            values = read_channels(data, take.frames, {(name, 0) for name in take.animated})
            optical.update({k: values[k, 0] for k in take.animated})
        else:
            require(not data.animation_data, f"Unexpected lens action at {shot}")
        measurements.append(take.measure(xyz, rotations(rot), optical))
    # In addition to reading every stored key, independently evaluate the real
    # Blender camera including the cut on the first frame and the last held pose.
    at = sorted({0, len(take.frames)//2, len(take.frames)-1})
    for j in at:
        frame = int(take.frames[j])
        scene.frame_set(frame)
        require(scene.camera == camera, f"Bound marker selected the wrong camera at frame {frame}")
        deps = bpy.context.evaluated_depsgraph_get()
        evaluated = camera.evaluated_get(deps)
        world = np.array(evaluated.matrix_world, dtype=float)
        projection = np.array(evaluated.calc_matrix_camera(deps, x=3840, y=2160), dtype=float)
        optical = {k: getattr(evaluated.data, k) for k in take.optics}
        m = take.measure(world[None, :3, 3], world[None, :3, :3], optical, slice(j, j+1), projection[None])
        if target:
            point = np.array(target.evaluated_get(deps).matrix_world.translation)
            m["focus_error_m"] = float(norm(point - row["sharp"]))
            accept(m, shot)
        measurements.append(m)
    return maxima(measurements), len(at)


def imported_test(library, edit, takes):
    """Exercise the same embedded installer on tiny stand-ins, never the large masters."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    counts = {}
    for area, master in drop.MASTERS.items():
        source = bpy.data.scenes.new("Test " + master)
        old = bpy.data.objects.new("Original " + area, bpy.data.cameras.new("Original " + area))
        source.collection.objects.link(old)
        source.camera = old
        source.timeline_markers.new("Keep", frame=1).camera = old
        initial = (source.frame_start, source.frame_end, source.render.filepath)
        groups = drop.selection(edit, master)
        result = drop.install(library, source, master)
        require(len(result) == len(groups), "Unexpected imported scene count")
        require(drop.install(library, result[0], master) == result, "Repeated install duplicated cameras")
        require((source.frame_start, source.frame_end, source.render.filepath) == initial
                and len(source.objects) == 1 and source.camera == old
                and [(m.frame, m.camera) for m in source.timeline_markers] == [(1, old)],
                "Import affected the source scene")
        for work, rows in zip(result, groups, strict=True):
            bpy.context.window.scene = work
            marks = verify_format(work, rows, edit["rate"])
            require(work.objects.get(old.name) == old, "Source objects missing from the scene copy")
            for row, marker in zip(rows, marks, strict=True):
                verify_camera(work, marker.camera, takes[row["shot"]], check_keys=False)
        counts[master] = sum(map(len, groups))
    require(not bpy.data.sounds and not bpy.data.meshes
            and len(bpy.data.cameras) == len(takes)+len(drop.MASTERS), "Import included unrelated objects")
    return counts


def verify(path, edit, digest, takes, sound_hash, samples):
    import bpy
    require("FINISHED" in bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False),
            "Could not reopen " + str(path))
    data = bpy.data
    pieces = drop.spans(edit["items"])
    require(len(data.scenes) == 1+len(pieces) and len(data.cameras) == len(takes)
            and not data.libraries and not data.meshes and len(data.sounds) == 1, "Unexpected linked assets")
    require(json.loads(data.texts[drop.INDEX].as_string()) == edit and
            data.texts[INSTALL].as_string().strip() == (HERE / INSTALL).read_text(encoding="utf8").strip(),
            "Installer or metadata differs from the source")
    slates_count = verify_program(data.scenes[MASTER], edit, takes, sound_hash, digest)
    checked, cuts, segments = 0, [], []
    for i, rows in enumerate(pieces, 1):
        scene = data.scenes[scene_name(i, rows)]
        bpy.context.window.scene = scene
        marks = verify_format(scene, rows, edit["rate"])
        place = drop.site(rows[0])
        require(scene["Master"] == drop.MASTERS[place] and scene["Edit SHA256"] == digest
                and scene["Source SHA256"] == edit["sources"][place]["sha256"]
                and len(scene.objects) == len(rows) + sum("sharp" in r for r in rows),
                "Incorrect camera group in " + scene.name)
        for mark, row in zip(marks, rows, strict=True):
            take = takes[row["shot"]]
            errors, n = verify_camera(scene, mark.camera, take)
            checked += n
            cuts.append(dict(shot=row["shot"], camera=mark.camera.name, section=row["section"],
                             first=row["first"], last=drop.end(row), samples=row["end"],
                             site=place, focus="sharp" in row, animated=list(take.animated),
                             sha256=row["sha256"], **errors))
        segments.append(dict(name=scene.name, master=scene["Master"], shots=len(rows),
                             first=scene.frame_start, last=scene.frame_end))
    report = dict(file=OUT.name, film_title=drop.TITLE, sha256=sha(path), edit=digest,
                  scenes=len(pieces)+1, segments=segments, cuts=cuts, cameras=len(cuts),
                  samples=sum(c["samples"] for c in cuts), evaluated=checked,
                  seconds=edit["frames"]/edit["rate"], fps=edit["rate"], packed=True,
                  slates=slates_count, sound=sound_hash, stereo_samples=samples,
                  animated_lens=[c["shot"] for c in cuts if "lens" in c["animated"]],
                  focus_points=sum(c["focus"] for c in cuts), **maxima(cuts))
    report["import_test"] = imported_test(path, edit, takes)
    return report


def audit(edit, takes):
    rows = edit["items"]
    require(len({drop.camera_name(r) for r in rows}) == len(rows), "Duplicate camera names")
    # Exercise every valid selection and reject accidentally crossing campuses.
    for row in rows:
        site = drop.site(row)
        own, other = (drop.MASTERS[s] for s in [site, "West" if row["east"] else "East"])
        require(drop.selection(edit, own+".blend", shot=row["shot"]) == [[row]], "Wrong selection")
        try:
            drop.selection(edit, other+".blend", shot=row["shot"])
        except ValueError:
            pass
        else:
            raise ValueError("Selection crossed the campus boundary")
    cards = list(slates(edit, takes))
    for channel in {s[1] for s in cards}:
        times = [(s[2], s[3]) for s in cards if s[1] == channel]
        require([a for a, _ in times] == [1] + [b+1 for _, b in times[:-1]]
                and times[-1][1] == edit["frames"], f"Gap on slate channel {channel}")
    metrics = maxima([t.predicted() for t in takes.values()])
    print("NEGATIVES", len(takes), "cameras", edit["frames"], "frames",
          sum("sharp" in r for r in rows), "focus points",
          [k for k, t in takes.items() if "lens" in t.animated], "zoom",
          f"max predicted corner error {metrics['framing_error_px']:.6f} px", flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    opt = cli.add_mutually_exclusive_group()
    opt.add_argument("--check", action="store_true", help="Reopen the published library. No writes.")
    opt.add_argument("--audit", action="store_true", help="Verify raw camera math only. No bpy or mix needed.")
    args = cli.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else None)
    edit, digest, takes = sources()
    audit(edit, takes)
    if args.audit:
        return
    sound_hash, samples = audio_info(edit, digest)
    if args.check:
        previous = load(REPORT)
        report = verify(OUT, edit, digest, takes, sound_hash, samples)
        for key in ("sha256", "edit", "sound", "samples", "evaluated", "cameras", "import_test"):
            require(previous[key] == report[key], "Published receipt mismatch at " + key)
    else:
        OUT.parent.mkdir(exist_ok=True, parents=True)
        temporary = OUT.with_name(f".Between-Lectures-{os.getpid()}.blend")
        pending = REPORT.with_suffix(f".{os.getpid()}.pending")
        try:
            assemble(temporary, edit, digest, takes, sound_hash)
            report = verify(temporary, edit, digest, takes, sound_hash, samples)
            require(sha(EDIT) == digest and sha(AUDIO) == sound_hash, "Sources changed while building")
            pending.write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2)+"\n",
                               encoding="utf8")
            temporary.replace(OUT)
            pending.replace(REPORT)
        finally:
            temporary.unlink(missing_ok=True)
            pending.unlink(missing_ok=True)
    print("LECTURE RIG", report["cameras"], "shots", report["samples"], "frames",
          report["evaluated"], "evaluated", report["sha256"], flush=True)


if __name__ == "__main__":
    main()
