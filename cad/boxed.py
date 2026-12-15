"""Low-profile boxed kit. Split only the solid decorative roof casting."""

from pathlib import Path

from full_plate import LAYOUT, build

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "boxed"
FULL = OUT / "Genesis-34-PLA-MK3S.3mf"
CARRIER = OUT / "Carrier-17-PLA-MK3S.3mf"
BOX_LAYOUT = []
for name, x, y in LAYOUT:
    if name == "Crown":
        BOX_LAYOUT.extend([("Crown-A", 159.5, 52), ("Crown-B", 179, 52)])
        continue
    x, y = {
        "Doors": (115, 85),
        "Dish": (158.4, 85),
        "Stand": (181.5, 85),
        "Tray": (198, 7),
    }.get(name, (x, y))
    BOX_LAYOUT.append((name, x, y))


def split():
    import cadquery as cq
    import numpy as np
    import trimesh as tm
    from carrier import combine, mesh, panel, shift
    from deck import crown_layers

    # Keep the two new faces planar. The original assembled outline is unchanged.
    obj = combine([shape for _, shape in crown_layers()])
    original = tm.load(ROOT / "carrier-ii/Crown.stl")
    assert abs(obj.Volume() - original.volume) < 0.01
    cut = 34.6
    assembly = cq.Assembly(name="Crown pair")
    pieces = []
    for name, lo, hi in (("Crown-A", cut, 65), ("Crown-B", 0, cut)):
        piece = obj.intersect(panel(lo, -20, hi - lo, 40, -5, 25))
        assert piece.isValid() and len(piece.Solids()) == 1
        pieces.append(piece)
        assembly.add(piece, name=name)
        plate = mesh(piece.moved(shift(axis=(0, 1, 0), angle=90)))
        plate.apply_translation(-plate.bounds[0])
        path = OUT / (name + ".stl")
        plate.export(path)
        check = tm.load(path)
        assert check.is_volume and check.body_count == 1
        assert abs(check.volume - piece.Volume()) < 0.01
        assert check.extents[2] < 27
        area = check.area_faces[check.triangles[:, :, 2].max(axis=1) < 0.001].sum()
        assert area > 200
        print(name, check.extents, area, flush=True)
    back, front = pieces
    assert front.intersect(back).Volume() < 1e-6
    joined = front.fuse(back).clean()
    assert len(joined.Solids()) == 1 and joined.isValid()
    assert abs(joined.Volume() - obj.Volume()) < 1e-5
    assert joined.cut(obj).Volume() + obj.cut(joined).Volume() < 1e-5
    assert np.allclose(
        mesh(joined.moved(shift(axis=(0, 1, 0), angle=90))).extents,
        original.extents,
        atol=1e-4,
    )
    path = OUT / "Crown-pair.step"
    assembly.export(str(path))
    loaded = cq.importers.importStep(str(path)).val()
    assert len(loaded.Solids()) == 2 and loaded.isValid()
    assert abs(loaded.Volume() - obj.Volume()) < 1e-4


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    split()
    build(BOX_LAYOUT, FULL)
    build(BOX_LAYOUT, CARRIER, with_squad=False)
