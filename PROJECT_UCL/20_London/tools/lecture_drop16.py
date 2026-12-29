"""在主工程的文字编辑器运行。默认导入当前校区，指定章节或单镜可缩小范围。
Open in the matching master's Blender Text Editor and press Run Script.
This makes new scenes with shared architecture and independent camera cuts.
It never opens or saves a main file. Repeating a selection reuses its scenes.
"""
CHAPTER = 0   # 0 = all applicable chapters. Example: 10 for UCL East.
SHOT = 0      # 0 = no filter. Example: 6011. Set either CHAPTER or SHOT.
LIBRARY = ""  # Optional absolute path to Between Lectures Encore Edit.blend

import hashlib
import itertools
import json
import re
from pathlib import Path

TITLE = "Between Lectures"
FILENAME = TITLE + " Encore Edit.blend"
INDEX = "02   /   LectureCameras16.json"
MASTERS = {"West": "UCL_016", "East": "UCL_East_002"}
PLACES = {"West": "Bloomsbury", "East": "UCL East"}
SOURCE = "BL16 source scene"
REQUEST = "BL16 import"


def site(row):
    return "East" if row["east"] else "West"


def end(row):
    return row["first"] + row["end"] - 1


def label(row):
    return row.get("label", "").split("|", 1)[0].strip() or row["source"]


def camera_name(row):
    # The full title lives on the camera. Stay inside Blender's short ID limit.
    n = f'BL16 {row["shot"]}   /   {label(row)}'
    return n.encode("utf-8")[:59].decode("utf-8", "ignore").rstrip()


def focus_name(row):
    return f'BL16 {row["shot"]}   /   Focus point'


def spans(rows):
    """Each gap or change of coordinate origin starts a new scene."""
    groups = []
    for row in rows:
        if (not groups or site(groups[-1][-1]) != site(row)
                or end(groups[-1][-1]) + 1 != row["first"]):
            groups.append([])
        groups[-1].append(row)
    return groups


def selection(edit, master, chapter=0, shot=0):
    if chapter and shot:
        raise ValueError("Choose either CHAPTER or SHOT, not both.")
    stem = Path(master).stem
    matches = [s for s, name in MASTERS.items()
               if re.search(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])", stem)]
    if len(matches) != 1:
        raise ValueError("Open UCL_016.blend or UCL_East_002.blend, or a copy bearing its ID.")
    campus = matches[0]
    if edit["sources"][campus]["source"] != MASTERS[campus] + ".blend":
        raise ValueError("This camera edition belongs to a different master.")
    rows = [r for r in edit["items"] if (not chapter or r["section"] == chapter)
            and (not shot or r["shot"] == shot)]
    if not rows:
        raise ValueError("Chapter or shot not found in the camera edit.")
    rows = [r for r in rows if site(r) == campus]
    if not rows:
        raise ValueError("That selection belongs to the other campus. Open the matching master.")
    return spans(rows)


def locate():
    import bpy
    if LIBRARY:
        locations = [Path(LIBRARY).expanduser()]
    else:
        locations = []
        for key in [bpy.data.filepath, globals().get("__file__")]:
            if not key:
                continue
            here = Path(key).resolve().parent
            locations.append(here / FILENAME)
            for root in [here, *list(here.parents)[:4]]:
                locations.append(root / "17_Exports/London/Workshop" / FILENAME)
    for path in locations:
        if path.is_file():
            return path.resolve()
    raise FileNotFoundError("Set LIBRARY to the absolute path of " + FILENAME)


def read_index(library):
    """Read metadata only. Do not append the edit, its title strips or its mix."""
    import bpy
    with bpy.data.libraries.load(str(library), link=False) as (available, load):
        if INDEX not in available.texts:
            raise ValueError("Camera edit index missing in " + str(library))
        load.texts = [INDEX]
    text, = load.texts
    try:
        body = text.as_string().strip()
        return json.loads(body), hashlib.sha256(body.encode("utf8")).hexdigest()
    finally:
        bpy.data.texts.remove(text)


def configure(scene, first, last, rate):
    scene.use_preview_range = False
    scene.frame_start = 1
    scene.frame_end = last
    scene.frame_start = first
    scene.frame_step = 1
    r = scene.render
    r.fps, r.fps_base = rate, 1.0
    r.frame_map_old = r.frame_map_new = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1.0
    r.resolution_x, r.resolution_y = 3840, 2160
    r.resolution_percentage = 50
    r.use_border = False
    r.use_sequencer = False


def append_cameras(library, rows):
    import bpy
    names = [camera_name(r) for r in rows]
    names += [focus_name(r) for r in rows if "sharp" in r]
    with bpy.data.libraries.load(str(library), link=False) as (available, load):
        missing = set(names) - set(available.objects)
        if missing:
            raise ValueError(f"Missing cameras or focus points: {sorted(missing)}")
        load.objects = names
    # Match by stored IDs: Blender can suffix names on a second import.
    cameras = {ob.get("Shot"): ob for ob in load.objects if ob and ob.type == "CAMERA"}
    if set(cameras) != {r["shot"] for r in rows}:
        raise ValueError("The camera library and its index disagree.")
    for row in rows:
        ob = cameras[row["shot"]]
        if (ob.library or ob.get("Master") != MASTERS[site(row)]
                or ob.get("Camera SHA256") != row["sha256"]):
            raise ValueError("Wrong camera edition for " + ob.name)
        target = ob.data.dof.focus_object
        if ("sharp" in row) != bool(target) or (target and target.get("Focus of") != row["shot"]):
            raise ValueError("Missing or mismatched focus point for " + ob.name)
    return cameras


def install(library, scene, master, chapter=0, shot=0):
    """Append only the selected motion to new local scenes. No operators or saves."""
    import bpy
    source = bpy.data.scenes[scene[SOURCE]] if SOURCE in scene else scene
    edit, digest = read_index(library)
    groups = selection(edit, master, chapter, shot)
    result = []
    for rows in groups:
        first, last = rows[0]["first"], end(rows[-1])
        area = site(rows[0])
        request = f"{source.name} / {digest} / {area} / {first}-{last}"
        previous = [s for s in bpy.data.scenes if s.get(REQUEST) == request]
        if previous:
            if len(previous) != 1:
                raise ValueError("Multiple edited copies of this selection already exist.")
            result.append(previous[0])
            continue
        cameras = append_cameras(library, rows)
        # A shallow scene copy preserves the master's view layers, lights and
        # materials. Camera objects and markers live exclusively in this new scene.
        work = source.copy()
        work.name = f'BL16   /   {PLACES[area]}   /   {first}–{last}'
        work[SOURCE] = source.name
        work["Camera edition"] = digest
        work["Master"] = MASTERS[area]
        work.timeline_markers.clear()
        configure(work, first, last, edit["rate"])
        work.render.filepath = f"//Renders/Between Lectures/{area}_{first}_"
        for section, takes in itertools.groupby(rows, key=lambda r: r["section"]):
            col = bpy.data.collections.new(f"BL16   /   {area}   /   Chapter {section:02}")
            work.collection.children.link(col)
            for row in takes:
                camera = cameras[row["shot"]]
                col.objects.link(camera)
                if "sharp" in row:
                    col.objects.link(camera.data.dof.focus_object)
                work.timeline_markers.new(camera_name(row), frame=row["first"]).camera = camera
        work.camera = cameras[rows[0]["shot"]]
        work[REQUEST] = request
        result.append(work)
    current = result[0]
    if bpy.context.window:
        bpy.context.window.scene = current
    current.frame_set(current.frame_start)
    if bpy.context.screen:
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.use_local_camera = False
                view.region_3d.view_perspective = "CAMERA"
    print("Between Lectures ·", [s.name for s in result])
    return result


if __name__ == "__main__":
    import bpy
    install(locate(), bpy.context.scene, bpy.data.filepath, CHAPTER, SHOT)
