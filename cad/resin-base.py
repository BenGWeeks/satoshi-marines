"""Generate the native 32 mm foundation for the resin figures."""

from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
cache = root / "cad" / "cache" / "mk2"
cache.mkdir(exist_ok=True, parents=True)
steps = []


def add(command, **params):
    steps.append(dict(command=command, params=params))


add(
    "solid.cylinder",
    name="Foot",
    base=[0, 0, 0],
    axis="Z",
    height=0.52,
    radius=16,
    operation="new",
    body_name="Base",
)
for label, z, radius in [("Rim", 0.49, 16), ("Top", 2.65, 15.22)]:
    add("sketch.create", name=label, plane="XY", offset=z)
    add("sketch.circle.center", center=[0, 0], radius=radius)
    add("sketch.finish")
add(
    "solid.loft",
    name="Sloping edge",
    sections=[dict(sketch="Rim"), dict(sketch="Top")],
    targets=["Base"],
    operation="join",
)
add(
    "solid.cylinder",
    name="Lip",
    base=[0, 0, 2.6],
    axis="Z",
    height=0.28,
    radius=15.22,
    operation="join",
    targets=["Base"],
)
add("browser.visibility", folder="sketches", visible=False)
add("file.save", path=str(root / "resin" / "Foundation.sc"), cache=True)
(cache / "base.json").write_text(json.dumps(dict(commands=steps)))
