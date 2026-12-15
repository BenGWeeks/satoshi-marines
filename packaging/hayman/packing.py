"""Project the actual sprues into the nominal Size 5 Deep box, in millimetres."""

from base64 import b64encode
from io import BytesIO
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parent
boxed = out.parents[1] / "boxed"
frames = [trimesh.load(boxed / f"{name}-sprue.stl") for name in ("Carrier", "Squad")]
carrier, squad = frames
assert all(f.is_volume and f.body_count == 1 for f in frames)
assert squad.bounds[0, 1] - carrier.bounds[1, 1] > 2.5
lower = np.minimum(*[f.bounds[0] for f in frames])
upper = np.maximum(*[f.bounds[1] for f in frames])
w, h, z = upper - lower
assert w < 258 and h < 258 and z < 50 and lower[2] == 0
cx, cy = (lower[:2] + upper[:2]) / 2
# Render a plan silhouette from the same triangle meshes supplied to the modeller.
scale = 8
plan = Image.new("RGBA", (258 * scale, 258 * scale))
brush = ImageDraw.Draw(plan)
for frame, colour in zip(frames, ("#ff994b", "#7edacc"), strict=True):
    xy = (frame.vertices[:, :2] - [cx, cy]) * [1, -1] + 129
    triangles = np.rint(xy[frame.faces] * scale).astype(int).reshape(-1, 6)
    for face in triangles.tolist():
        brush.polygon(face, fill=colour)
buf = BytesIO()
plan.save(buf, "PNG")
data = b64encode(buf.getvalue()).decode()
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1120" height="1352" viewBox="0 0 280 338" font-family="Lato, sans-serif" fill="#fff1de">
<title>Two sprues in the Size 5 Deep box, viewed from above</title>
<rect width="280" height="338" fill="#11171e"/>
<g font-weight="900">
<text x="11" y="14" font-size="6" letter-spacing=".8" fill="#ff994b">OPERATION GENESIS   /   PACKING</text>
<text x="11" y="29" font-size="10">Size 5 Deep</text>
<text x="269" y="28" text-anchor="end" font-size="6">258 × 258 × 50 mm inside</text>
<rect x="11" y="38" width="258" height="258" fill="#202c39" stroke="#acb9c8" stroke-width=".5"/>
<image x="11" y="38" width="258" height="258" xlink:href="data:image/png;base64,{data}"/>
<text x="19" y="54" font-size="6" fill="#7edacc">SQUAD   /   17 PIECES</text>
<text x="261" y="54" font-size="6" fill="#7edacc" text-anchor="end">{squad.extents[0]:.1f} × {squad.extents[1]:.1f} mm</text>
<text x="19" y="285" font-size="6" fill="#ff994b">CARRIER   /   16 PIECES</text>
<text x="261" y="285" font-size="6" fill="#ff994b" text-anchor="end">{carrier.extents[0]:.1f} × {carrier.extents[1]:.1f} mm</text>
<text x="11" y="311" font-size="7">Both frames   /   {w:.1f} × {h:.1f} × {z:.1f} mm</text>
</g>
<text x="11" y="324" font-size="5.5">Allow about {50 - z:.1f} mm for the folded board, guide and padding. Check the fit before ordering.</text>
</svg>"""
for folder in (boxed, out):
    (folder / "packing.svg").write_text(svg + "\n")
