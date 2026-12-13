# Satoshi Marines · Nottingham print pack

This cover shows the **standard squad** with Vault’s coffer, Hal’s flag and Relay’s raised fist. The scene is a weathered illustration based on the [CAD render](../../renders/resin-kit.png). The base has the actual CAD views.

![Proposed lid](cover.jpg)

## One rigid box for an unassembled set

On [Hayman Creative’s game box page](https://www.haymancreative.co.uk/custom-game-board-printing/custom_game_board_printing.php), choose **Size 5, 258 × 258 × 50 mm internal**, quantity one. Request wrapped and laminated graphics for both pieces, matt finish and a separate lift-off lid. The layout assumes the standard loose kit with no board-game insert. Check the production date before paying. The posted Christmas 2026 cut-offs were 11 December for delivery and 15 December for collection orders. Neither date promises a particular collection day.

The [supplier’s artwork instructions](https://www.haymancreative.co.uk/downloads/templates/templates.php) call for two PDFs for each piece. Supply all four after confirming the size. Each page is 455 × 455 mm. Keep the files at 100%. The print versions have five alignment dots and artwork extending at least 3 mm beyond the cuts. The guide versions add the supplier’s original overlay. No crop marks are needed.

| Piece | Artwork and five dots | Artwork with template |
|---|---|---|
| Lid | [Lid-print.pdf](Lid-print.pdf) | [Lid-guides.pdf](Lid-guides.pdf) |
| Base | [Base-print.pdf](Base-print.pdf) | [Base-guides.pdf](Base-guides.pdf) |

The RGB cover illustration is about 154 pixels per inch at this size. The title and border are vector graphics. Ask to check a proof before printing. The [lid template](https://www.haymancreative.co.uk/resources/PDF-files/Size-5-Lid-50mm.pdf) appears to label one internal dimension as 256 mm. The order page and [base template](https://www.haymancreative.co.uk/resources/PDF-files/Size-5-Base-50mm.pdf) specify 258 mm square. The files follow the fold lines in each supplied PDF.

## Packing

![Bounding rectangles for the loose kit](packing.svg)

The diagram checks the bounding rectangles of 11 tank parts, the tray and 16 loose resin pieces. The crown lies on its side. The tallest part is 34.65 mm, leaving 15.35 mm in total for protective layers, the [folded guide](../../Genesis-Booklet-A4.pdf) and the flag sheet. Bag the small parts separately and tape the smooth-ended brass pole inside its own paper sleeve. Test the packing before ordering an insert. This is a digital layout for loose parts, not a foam cutting pattern.

For a fully assembled 63.4 mm high carrier, use the deeper custom option. The [220 × 160 mm rectangular cover](Custom-cover-proof.pdf) is for discussing the artwork only. Ask the printer for their 220 × 160 × 80 mm internal box template before laying out the wraps. Keep the Size 5 files separate.

## Rebuild

From the repository root, save the two original templates linked above to `cad/cache/hayman/Lid.pdf` and `cad/cache/hayman/Base.pdf`. Use Python with PyMuPDF, trimesh, librsvg, Lato and DejaVu Serif. The [illustration prompt](art-direction.md) documents the image generation step.

```sh
python3 packaging/hayman/build.py
python3 packaging/hayman/packing.py
pdftoppm -singlefile -scale-to 2275 -x 472 -y 472 -W 1331 -H 1331 -jpeg -jpegopt quality=94 packaging/hayman/Lid-print.pdf packaging/hayman/cover
```
