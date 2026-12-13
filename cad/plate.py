"""Check the native figure exports, place the one-bed kit and create the MK3S+ project."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json, sys, subprocess, tempfile
import numpy as np
import trimesh as tm

root = Path(__file__).resolve().parents[1]
out = root / "stl"
cache = root / "cad" / "cache"
carrier = tm.load(out / "Carrier-plate.stl")
plate = [carrier]
assert carrier.body_count == 8 and carrier.is_volume
for i, name in enumerate(["Vault", "Hal", "Relay"]):
    report = json.loads((cache / (name + "-final.json")).read_text())
    body = report["bodies"][0]
    source = cache / (name + "-final.stl")
    assert report["body_count"] == 1 and body["closed"]
    mesh = tm.load(source)
    shells = sorted(mesh.split(only_watertight=False), key=lambda x: -abs(x.volume))
    fig = shells[0]
    for small in shells[1:]:
        assert small.is_watertight and -0.0001 < small.volume < 0
    assert (
        fig.is_volume
        and abs(fig.volume - body["volume_mm3"]) < 0.002 * body["volume_mm3"]
    )
    assert np.allclose(fig.extents[:2], [32, 32], atol=0.01)
    assert abs(fig.bounds[0, 2]) < 1e-5
    print(name, "XYZ", fig.extents, "volume", fig.volume, "shells", len(shells))
    fig.export(out / ("Marine-" + name + ".stl"))
    fig.apply_translation((204, 36 + i * 55, 0))
    for prev in plate:
        assert (
            np.max(
                np.maximum(
                    fig.bounds[0] - prev.bounds[1], prev.bounds[0] - fig.bounds[1]
                )
            )
            > 5
        )
    plate.append(fig)
kit = tm.util.concatenate(plate)
assert np.all(kit.bounds[0, :2] > 5) and np.all(kit.bounds[1, :2] < [245, 205])
print("Bed", kit.bounds)
printfile = out / "Genesis-plate.stl"
kit.export(printfile)
assert tm.load(printfile).body_count == 11
with tempfile.TemporaryDirectory() as d:
    path = Path(d) / "plate.3mf"
    subprocess.run(
        [
            "prusa-slicer",
            "--center",
            "114,100",
            "--export-3mf",
            "--output",
            str(path),
            str(printfile),
        ],
        check=True,
    )
    with ZipFile(path) as z:
        files = {f: z.read(f) for f in z.namelist()}
    settings = Path(sys.argv[1]).read_text()
    files["Metadata/Slic3r_PE.config"] = "".join(
        "; " + s + "\n"
        for s in settings.splitlines()
        if " = " in s and not s.startswith("#")
    ).encode()
    with ZipFile(root / "Genesis-MK3S.3mf", "w", ZIP_DEFLATED) as z:
        for k, v in files.items():
            z.writestr(k, v)
