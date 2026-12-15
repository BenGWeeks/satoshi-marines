# Satoshi Marines · Nottingham print pack

This cover shows the **Heavy squad** with Vault’s coffer, Hal’s flag and Relay’s Gatling prop. The scene is a weathered illustration based on the [CAD render](../../renders/resin-kit.png). **Revision 3** updates the carrier count to 16, keeps the illustrated lid and shows the kit on [Blackout](../../battlefield/blackout-detail.jpg) and [Frost Relay](../../battlefield/relay-squad.jpg) on the underside. Both scenes use the actual CAD models. The [optional board](../../battlefield/) has its own print job.

[**Download the printer ZIP**](Satoshi-Marines-Size-5.zip) · [Read the job note](Job-note.txt) · [Flat lid](cover.jpg) · [GPT Image prompt](gpt-image-prompt.txt)

![Closed Size 5 box with the printed lid and two side panels](box-closed.jpg)

| Lift-off lid and base with the A5 guide | Underside of the base |
|---|---|
| [![Open box](box-open.jpg)](box-open.jpg) | [![Box back](box-back.jpg)](box-back.jpg) |

These Blender previews use the PDFs as printed wraps. The open view shows the guide for scale. The base lettering faces up when the open box sits on a table. It reads upside down when the base is flipped over to show the back. The QR code on the back opens the [A5 construction guide](../../Genesis-Guide-A5.pdf).

## File handoff

Send the complete revision 3 ZIP for proofing. It supersedes the previous box files. It contains the job note and the four PDFs below. Keep the mock-ups, custom cover and guide booklet separate. Use only the two files ending in `-print.pdf` for production. The two `-guides.pdf` files include the supplier’s template with pale backing behind the labels to keep them legible.

The files use an embedded sRGB profile with vector lettering and graphics. The digital checks cover the page size, registration marks, a 3 mm bleed around the cuts and embedded fonts. The QR code decodes at both 150 and 300 dpi in the two base PDFs. Check the physical proof for colour and legibility.

## One rigid box for an unassembled set

On [Hayman Creative’s game box page](https://www.haymancreative.co.uk/custom-game-board-printing/custom_game_board_printing.php), choose **Size 5, 258 × 258 × 50 mm internal**, quantity one. Request wrapped and laminated graphics for both pieces, matt finish and a separate lift-off lid. Both kit layouts assume loose prints with no board-game insert. Check the production date before paying. The posted Christmas 2026 cut-offs were 11 December for delivery and 15 December for collection orders. Neither date promises a particular collection day.

The [supplier’s artwork instructions](https://www.haymancreative.co.uk/downloads/templates/templates.php) call for two PDFs for each piece. Supply all four after confirming the size. Each page is 455 × 455 mm. Keep the files at 100%. The print versions have five alignment dots and artwork extending at least 3 mm beyond the cuts. The guide versions add the supplier’s original overlay. No crop marks are needed.

| Piece | Artwork and five dots | Artwork with template |
|---|---|---|
| Lid | [Lid-print.pdf](Lid-print.pdf) | [Lid-guides.pdf](Lid-guides.pdf) |
| Base | [Base-print.pdf](Base-print.pdf) | [Base-guides.pdf](Base-guides.pdf) |

The RGB cover illustration is about 154 pixels per inch at this size. The title and border are vector graphics. Ask to check a proof before printing. The [lid template](https://www.haymancreative.co.uk/resources/PDF-files/Size-5-Lid-50mm.pdf) appears to label one internal dimension as 256 mm. The order page and [base template](https://www.haymancreative.co.uk/resources/PDF-files/Size-5-Base-50mm.pdf) specify 258 mm square. The files follow the fold lines in each supplied PDF.

## Packing

For the [34-piece kit](../../boxed/), use the [updated packing diagram](../../boxed/packing.svg). The split pieces fit upright at 25.40 mm and 26.74 mm. The original packing plan below applies to the 33-piece version.

### Original one-piece crown

![Bounding rectangles for the loose kit](packing.svg)

The diagram checks the bounding rectangles of 15 tank parts, the tray and 17 loose figure pieces. The crown stands **52.14 mm** high on the original Prusa plates, exceeding the nominal box depth by 2.14 mm. After printing, turn the loose piece onto its side. It then occupies 52.14 × 27.36 mm on the box floor and is only **14.76 mm** high.

Relay’s separate accessory measures 34.70 mm upright on the full plate. The diagram uses its loose packing orientation. With all pieces placed as shown, the tallest part is 34.65 mm, leaving **15.35 mm total** for the optional board, [folded guide](../../Genesis-Booklet-A4.pdf), inventory, flag sheet and protective layers.

The 508 mm board folds to a nominal 254 mm square before allowing for hinge width. Centred in a 258 mm interior, that leaves only 2 mm per edge. A 256 mm interior would halve the clearance on that axis. Confirm the actual closed board width, length and thickness with Hayman before approving both jobs.

Bag the small parts separately and tape the smooth-ended brass pole inside its own paper sleeve. Test the packing before ordering an insert. This is a digital layout for loose parts, not a foam cutting pattern.

For a fully assembled 63.4 mm high carrier, use the deeper custom option. The [220 × 160 mm rectangular cover](Custom-cover-proof.pdf) is for discussing the artwork only. Ask the printer for their 220 × 160 × 80 mm internal box template before laying out the wraps. Keep the Size 5 files separate.

## Rebuild

From the repository root, save the two original templates linked above to `cad/cache/hayman/Lid.pdf` and `cad/cache/hayman/Base.pdf`. Use Python with PyMuPDF, NumPy, qrcode, zxing-cpp and trimesh. Install librsvg, Lato, DejaVu Serif and the Ghostscript sRGB profile at `/usr/share/color/icc/ghostscript/srgb.icc`. The mock-ups use Blender’s bpy 4.5 module in Python 3.11. The [illustration prompt](art-direction.md) documents the image generation step.

```sh
python3 packaging/hayman/build.py
python3 packaging/hayman/pack.py
python3 packaging/hayman/packing.py
for view in closed open back
do
    python3.11 packaging/hayman/mockup.py "$view" 1500
done
pdftoppm -singlefile -scale-to 2275 -x 472 -y 472 -W 1331 -H 1331 -jpeg -jpegopt quality=94 packaging/hayman/Lid-print.pdf packaging/hayman/cover
```
