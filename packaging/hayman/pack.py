"""Check the production PDFs, then package only those files and a short job note."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import pymupdf as pdf
import zxingcpp

from build import CACHE, GUIDE, OUT, ROOT, S


def save_texture(pixmap, name):
    # Publish the complete PNG in one operation if a render is in progress.
    with TemporaryDirectory(dir=CACHE) as temp:
        staging = Path(temp) / name
        pixmap.save(staging)
        staging.replace(CACHE / name)


def dots(page):
    return [
        tuple(d["rect"])
        for d in page.get_drawings()
        if d["type"] == "f"
        and abs(d["rect"].width / S - 3) < 0.02
        and abs(d["rect"].height / S - 3) < 0.02
    ]


def verify(part):
    original = pdf.open(CACHE / f"{part}.pdf")
    art = pdf.open(OUT / f"{part}-print.pdf")
    marked = pdf.open(OUT / f"{part}-guides.pdf")
    template, print_page, proof = original[0], art[0], marked[0]
    assert len(dots(print_page)) == 5
    assert np.allclose(dots(template), dots(print_page), atol=0.01)
    for page in [proof, print_page]:
        assert len(page.parent) == 1
        assert np.allclose(np.array(page.rect)[2:] / S, 455, atol=0.01)
        assert all(page.parent.extract_font(f[0])[3] for f in page.get_fonts())
        assert ("Please Include" in page.get_text()) == (page is proof)
        if part == "Base":
            for dpi in (150, 300):
                pix = page.get_pixmap(dpi=dpi, clip=pdf.Rect(306, 309, 350, 351) * S)
                data = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
                    pix.height, pix.width, 3
                )
                assert zxingcpp.read_barcode(data).text == GUIDE
    # Walk both sides of all supplier cut segments, checking a full 3 mm halo.
    pix = print_page.get_pixmap(matrix=pdf.Matrix(4 / S, 4 / S))
    rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
    for d in template.get_drawings():
        if d["type"] != "s" or d["color"][0] < 0.9:
            continue
        for kind, *points in d["items"]:
            assert kind == "l", kind
            for x, y in (
                np.linspace(*np.array(points) * 4 / S, num=1200).round().astype(int)
            ):
                assert rgb[y - 12 : y + 13, x - 12 : x + 13].max() < 65, (x, y)
    print(part, "passed", flush=True)
    save_texture(
        print_page.get_pixmap(matrix=pdf.Matrix(10 / S, 10 / S)), f"{part}-texture.png"
    )


if __name__ == "__main__":
    for part in ("Lid", "Base"):
        verify(part)
    with pdf.open(ROOT / "Genesis-Guide-A5.pdf") as guide:
        save_texture(guide[0].get_pixmap(dpi=200), "Guide.png")
    with ZipFile(OUT / "Satoshi-Marines-Size-5.zip", "w", ZIP_DEFLATED) as job:
        for name in [
            "Job-note.txt",
            "Lid-print.pdf",
            "Base-print.pdf",
            "Lid-guides.pdf",
            "Base-guides.pdf",
        ]:
            job.write(OUT / name, name)
