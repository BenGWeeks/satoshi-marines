"""Validate a sliced full kit and cache the organic support paths for Blender."""

import re
from collections import Counter

import numpy as np
import trimesh as tm
from base_names import DEPTH, NAMES
from full_plate import LAYOUT, NAME_HALF_SIZE, NAME_TOLERANCE, PROJECT, ROOT, part
from plate_mesh import read_parts

CACHE = ROOT / "cad/cache"


def check_project():
    regions = []
    for (label, vertices, faces), (name, x, y) in zip(
        read_parts(PROJECT), LAYOUT, strict=True
    ):
        assert label == name.replace("/", " - ")
        mesh = tm.Trimesh(vertices, faces, process=False)
        original = part(name)
        assert mesh.is_volume and mesh.body_count == 1, name
        assert np.allclose(mesh.bounds[0], [x, y, 0], atol=0.001), name
        assert abs(mesh.volume - original.volume) < original.volume * 0.0002, name
        assert np.allclose(mesh.extents, original.extents, atol=0.001), name
        regions.append(mesh.bounds)
    print("33 named parts, scale and bed contact verified", flush=True)
    return regions


def check_names(regions, paths):
    """Check support beads near the bed, including their full extrusion width."""
    low = paths[paths[:, 4] <= DEPTH + NAME_TOLERANCE]
    radius = low[:, 5:6] / 2
    start, end = low[:, :2], low[:, 2:4]
    lo = np.minimum(start, end) - radius
    hi = np.maximum(start, end) + radius
    counts = {}
    for (name, _, _), bounds in zip(LAYOUT, regions, strict=True):
        if name.endswith("/Body"):
            centre = bounds.mean(axis=0)[:2]
            overlaps = (hi >= centre - NAME_HALF_SIZE) & (lo <= centre + NAME_HALF_SIZE)
            counts[name.split("/")[0]] = int(overlaps.all(axis=1).sum())
    print("Support moves inside name recesses", counts)
    assert set(counts) == set(NAMES) and not any(counts.values()), counts


def check_paths(regions):
    x = y = z = layer = 0
    kind = ""
    settings = {}
    paths = []
    limits = [250, 210, 0, 0]
    hits = Counter()
    support_groups = Counter()
    current = ""
    height = 0.2
    width = 0.42
    tokens = re.compile(r"([XYZE])([-0-9.]+)")
    with (CACHE / "full.gcode").open() as source:
        for line in source:
            if line.startswith(";LAYER_CHANGE"):
                layer += 1
            if line.startswith("; printing object "):
                current = line.split("object ", 1)[1].split(" id:", 1)[0]
            if line.startswith(";TYPE:"):
                kind = line[6:].strip()
            if line.startswith(";HEIGHT:"):
                height = float(line[8:])
            if line.startswith(";WIDTH:"):
                width = float(line[7:])
            if line.startswith("; ") and " = " in line:
                key, val = line[2:].rstrip("\n").split(" = ", 1)
                settings[key] = val
            if not layer or not line.startswith("G1 "):
                continue
            params = dict(tokens.findall(line.split(";")[0]))
            ax, ay = x, y
            x, y, z = (float(params.get(k, v)) for k, v in zip("XYZ", (x, y, z)))
            if kind == "Custom" or float(params.get("E", 0)) <= 0 or (ax, ay) == (x, y):
                continue
            r = width / 2
            limits = [
                min(limits[0], x - r, ax - r),
                min(limits[1], y - r, ay - r),
                max(limits[2], x + r, ax + r),
                max(limits[3], y + r, ay + r),
            ]
            if kind.startswith("Support material"):
                support_groups[current] += 1
                paths.append((ax, ay, x, y, z, width, height))
            elif layer == 1 and kind != "Skirt/Brim":
                for i, (lo, hi) in enumerate(regions):
                    if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1]:
                        hits[i] += 1
                        break
    print("Extrusion bounds including skirt and line width", limits)
    print("Support moves", len(paths), "First layer parts", len(hits))
    for key in [
        "filament used [g]",
        "estimated printing time (normal mode)",
        "support_material_style",
        "support_material_threshold",
        "brim_width",
        "nozzle_diameter",
    ]:
        print(key, settings[key])
    print("Groups with organic support", support_groups)
    assert set(support_groups) == {"Relay", "Hal", "Vault", "Squad parts"}
    assert len(hits) == 33 and len(paths) > 0
    assert limits[0] >= 0 and limits[1] >= 0 and limits[2] <= 250 and limits[3] <= 210
    for key, value in dict(
        support_material_style="organic",
        support_material="1",
        support_material_auto="1",
        complete_objects="0",
        nozzle_diameter="0.4",
    ).items():
        assert settings[key] == value
    paths = np.asarray(paths, dtype=np.float32)
    check_names(regions, paths)
    np.save(CACHE / "support-paths.npy", paths)


if __name__ == "__main__":
    check_paths(check_project())
