# Genesis Battlefield

Sergeant Hal has planted the standard at Node 04. The 32 mm base sits on the central disc, leaving the hazard ring visible. The four numbered nodes work as locations for the squad or objectives for a game. The centre stays open for Cold Wallet II.

[![Hal, Vault, Relay and Cold Wallet II on the ice at Frost Relay](relay-detail.jpg)](relay-detail.jpg)

| A · Hash Foundry | B · Frost Relay |
|---|---|
| [![The full industrial yard with the squad on the access road](foundry-wide.jpg)](foundry-wide.jpg) | [![The complete frozen crossing with the squad at the near edge](relay-wide.jpg)](relay-wide.jpg) |
| [Flat artwork](foundry.jpg) · [Print on six A4 sheets](foundry-A4.pdf) | [Flat artwork](relay.jpg) · [Print on six A4 sheets](relay-A4.pdf) |

The two settings share the same four service points. Look for the block numbers on the corner plates and the tiny XXI marks on the hatches. The cracks, pipes and platforms are printed details. The assembly renders use the [kit geometry](../cad/) at actual scale. The pieces are separate from the board artwork.

[![The Genesis Squad on the concrete apron of Hash Foundry](foundry-detail.jpg)](foundry-detail.jpg)

## Print at home

1. Print the [one-page scale test](Scale-test-A4.pdf) on A4 at **100% or Actual Size**. Check that the line measures 50 mm and a marine base matches the 32 mm circle. Inspect both textures at arm’s length.
2. Choose [Hash Foundry](foundry-A4.pdf) or [Frost Relay](relay-A4.pdf). Print six portrait A4 pages single-sided at the same scale. Turn off fit-to-page and automatic enlargement.
3. Lay out pages 1, 2, 3 across the top and 4, 5, 6 underneath. Mark the page numbers on the backs before trimming. Cut to the crop marks, keeping the image inside them. The extra image outside the marks allows for trimming.
4. Butt the edges together and tape the seams on the back. The flat map measures **500 × 500 mm**. Repeat for the other face to make two interchangeable paper maps. For storage, the paper maps can also be kept as six loose tiles each.

## Order a rigid board

[Download the board printer ZIP](Genesis-Battlefield-Hayman.zip) · [Read the job note](Job-note.txt) · [Order the box separately](../packaging/hayman/)

Choose one **luxury double-sided board**, satin matt, two-fold cross fold on [Hayman Creative’s game board page](https://www.haymancreative.co.uk/custom-game-board-printing/custom_game_board_printing.php). Request the 508 mm square finished size. The ZIP contains the two RGB PDFs and job note. Use each PDF at 100% with its full page area, including the wrap. Leave the orientation and folds for the printer to check on a proof.

| File | Artwork | Extra on each edge | PDF page |
|---|---|---|---|
| [Front · Hash Foundry](A-Hash-Foundry.pdf) | 500 mm square | 3 mm bleed | 506 mm square |
| [Back · Frost Relay](B-Frost-Relay.pdf) | 508 mm square | 20 mm wrap | 548 mm square |

The [front template](https://www.haymancreative.co.uk/resources/PDF-files/Luxury-double-sided-game-board-template-side-1.pdf) leaves a 4 mm rim of the [back wrap](https://www.haymancreative.co.uk/resources/PDF-files/Luxury-double-sided-game-board-template-side-2.pdf) visible around the front. The outside wrap is charcoal. The type, hatches and lane markings are vector. The 1,254 px ground textures resolve to about 63 ppi at full size. Ask for a full-scale detail proof before approving the artwork.

**Check the fit before ordering.** A cross fold gives a nominal 254 × 254 mm footprint before hinge allowances. The advertised 258 mm box leaves only 2 mm per side. The [loose kit](../packaging/hayman/packing.svg) leaves 15.35 mm of depth for the folded board, booklet, flag and protection combined. Ask Hayman to verify the actual folded thickness and clear internal dimensions. The render assumes 2.5 mm panels and illustrates the folds. No physical fit test has been made.

## Rebuild

The [landscape prompts](art/prompts.md) accompany the two saved textures. Run from the repository root with PyMuPDF, librsvg, IBM Plex Mono, IBM Plex Sans Condensed, DejaVu Sans, Noto Sans and the Ghostscript sRGB profile installed. The renders also need the [CAD colour caches and Blender environment](../cad/README.md).

```sh
python3 battlefield/build.py
for view in foundry-wide foundry-detail relay-wide relay-detail
do
    python3.11 cad/studio.py board-$view 1800 8
done
```
