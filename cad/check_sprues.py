"""Reopen the print projects and verify sprue connectivity and sliced paths."""

import json
import re

import numpy as np
import trimesh as tm
from check_plate import check_paths
from PIL import Image, ImageDraw
from plate_mesh import read_parts
from scipy.ndimage import label
from sprue import CACHE, FULL, SQUAD, TANK


def first_layer(file, regions, expected):
    # Rasterize actual extrusions at 0.05 mm, without supports and skirt.
    scale = 20
    im = Image.new("L", (250 * scale, 210 * scale), 0)
    draw = ImageDraw.Draw(im)
    x = y = layer = 0
    kind = ""
    width = 0.42
    for line in file.open():
        if line.startswith(";LAYER_CHANGE"):
            layer += 1
            if layer > 1:
                break
        if line.startswith(";TYPE:"):
            kind = line[6:].strip()
        if line.startswith(";WIDTH:"):
            width = float(line[7:])
        if line.startswith("G1 "):
            p = {
                k: float(v)
                for k, v in re.findall(r"([XYE])([-0-9.]+)", line.partition(";")[0])
            }
            a, b = x, y
            x, y = p.get("X", a), p.get("Y", b)
            if (
                layer
                and p.get("E", 0) > 0
                and kind not in ("Skirt/Brim", "Custom")
                and not kind.startswith("Support")
            ):
                draw.line(
                    (a * scale, b * scale, x * scale, y * scale),
                    fill=1,
                    width=round(width * scale),
                )
    ids, _ = label(np.asarray(im))
    sizes = np.bincount(ids.ravel())
    largest = sizes[1:].argsort()[::-1] + 1
    print("first layer component areas mm²", sizes[largest[:7]] / scale**2, flush=True)
    # Counters of recessed letters and small raised details can start on
    # independent pads. Every model must also touch its own connected rail.
    assert len(largest) >= expected
    assert (sizes[largest[:expected]] > 1500 * scale**2).all()
    assert (sizes[largest[expected:]] < 4 * scale**2).all()
    for lo, hi in regions:
        x1, y1 = (lo[:2] * scale).astype(int)
        x2, y2 = (hi[:2] * scale).astype(int)
        assert np.isin(ids[y1:y2, x1:x2], largest[:expected]).any(), lo


def check(project, key):
    layout = []
    regions = []
    names = []
    for name, v, t in read_parts(project):
        group = name.split()[0]
        names.append(group)
        obj = tm.Trimesh(v, t, process=False)
        assert obj.is_volume and obj.body_count == 1
        stl = tm.load(project.parent / (group + "-sprue.stl"))
        assert stl.is_volume and stl.body_count == 1
        assert np.allclose(obj.extents, stl.extents, atol=0.0001)
        assert abs(stl.volume - obj.volume) < 0.05
        assert abs(obj.bounds[0, 2]) < 1e-5
        shift = obj.bounds[0] - stl.bounds[0]
        for piece, box in json.loads((CACHE / (group + ".json")).read_text()).items():
            bounds = np.array(box) + shift
            layout.append((piece, *bounds[0, :2]))
            regions.append(bounds)
    assert (
        names
        == {"full": ["Carrier", "Squad"], "carrier": ["Carrier"], "squad": ["Squad"]}[
            key
        ]
    )
    assert len(layout) == {"full": 33, "carrier": 16, "squad": 17}[key]
    assert "Tray" not in [row[0] for row in layout]
    print(project.name, names, flush=True)
    first_layer(CACHE / (key + ".gcode"), regions, len(names))
    check_paths(regions, layout, CACHE, "Squad" in names, sprue=key)


if __name__ == "__main__":
    for name in ("Carrier", "Squad"):
        with (CACHE / (name + "-runners.gcode")).open() as stream:
            assert not any(line.startswith(";TYPE:Support") for line in stream)
    for project, key in ((FULL, "full"), (TANK, "carrier"), (SQUAD, "squad")):
        check(project, key)
