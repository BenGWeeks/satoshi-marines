# Genesis Battlefield

On **Blackout**, bolted kerbs and steel utility covers line a deserted crossroads. On **Frost Relay**, boot prints follow the tracks past snow-covered grilles and chipped safety stripes.

The same four numbered circles appear on both faces. A marine’s 32 mm base fits inside each ring. The centre stays open for Cold Wallet II.

| A · Blackout | B · Frost Relay |
|---|---|
| [![Worn road markings at a dark asphalt junction](blackout.jpg)](blackout.jpg) | [![Twin tracks through packed snow and drifts](relay.jpg)](relay.jpg) |
| [Print on six A4 sheets](blackout-A4.pdf) · [Full board with models](blackout-wide.jpg) | [Print on six A4 sheets](relay-A4.pdf) · [Full board with models](relay-wide.jpg) |

## Squad portraits

The squad uses the [seven Army Painter colours](../Genesis-Army-Painter-A5.pdf). The terrain and lighting change how the colours appear on each side.

[![Vault, Sergeant Hal and Relay beside the Bitcoin service cover on Blackout](blackout-squad.jpg)](blackout-squad.jpg)

**Blackout.** Vault carries the coffer past the service cover. Look just below the rim for the date printed on the road.

[![Relay, Sergeant Hal and Vault on the snowy tyre tracks at Frost Relay](relay-squad.jpg)](relay-squad.jpg)

**Frost Relay.** Relay stands on Node 01. The broken orange circle shows how a 32 mm base fits the objective.

## With Cold Wallet II

[![The Genesis Squad on the streets of Blackout](blackout-detail.jpg)](blackout-detail.jpg)

Sergeant Hal has planted the standard at Node 04 in both carrier scenes. The renders use the [kit geometry](../cad/) at actual scale. The miniatures are separate from the printed artwork.

[![Hal, Vault, Relay and Cold Wallet II in the snow at Frost Relay](relay-detail.jpg)](relay-detail.jpg)

<details>
<summary>Two Bitcoin details to look for</summary>

A worn ₿ with 21 ticks around it marks a service cover on each side. Look for the date from the [carrier’s rear doors](../BUILD.md#print-the-tank-on-a-prusa-mk3s) on the road under the cover in Blackout and the steel panel near the upper-left corner of Frost Relay.

</details>

## Print at home

1. Print the [one-page scale test](Scale-test-A4.pdf) on A4 at **100% or Actual Size**. Check that the line measures 50 mm and a marine base matches the 32 mm circle. Use the tread plate on Blackout and the frosted grille on Frost Relay to check fine detail at arm’s length.
2. Choose [Blackout](blackout-A4.pdf) or [Frost Relay](relay-A4.pdf). Print six portrait A4 pages single-sided at the same scale. Turn off fit-to-page and automatic enlargement.
3. Lay out pages 1, 2, 3 across the top and 4, 5, 6 underneath. Mark the page numbers on the backs before trimming. Cut to the crop marks, keeping the image inside them. The extra image outside the marks allows for trimming.
4. Butt the edges together and tape the seams on the back. The flat map measures **500 × 500 mm**. Repeat for the other face to make two interchangeable paper maps. For storage, the paper maps can also be kept as six loose tiles each.

## Order a rigid board

[Download the board printer ZIP](Genesis-Battlefield-Hayman.zip) · [Read the job note](Job-note.txt) · [Order the box separately](../packaging/hayman/)

Choose one **luxury double-sided board**, satin matt, two-fold cross fold on [Hayman Creative’s game board page](https://www.haymancreative.co.uk/custom-game-board-printing/custom_game_board_printing.php). Request the 508 mm square finished size. The ZIP contains the two RGB PDFs and job note. Use each PDF at 100% with its full page area, including the wrap. Leave the orientation and folds for the printer to check on a proof.

| File | Artwork | Extra on each edge | PDF page |
|---|---|---|---|
| [Front · Blackout](A-Blackout.pdf) | 500 mm square | 3 mm bleed | 506 mm square |
| [Back · Frost Relay](B-Frost-Relay.pdf) | 508 mm square | 20 mm wrap | 548 mm square |

The [front template](https://www.haymancreative.co.uk/resources/PDF-files/Luxury-double-sided-game-board-template-side-1.pdf) leaves a 4 mm rim of the [back wrap](https://www.haymancreative.co.uk/resources/PDF-files/Luxury-double-sided-game-board-template-side-2.pdf) visible around the front. The outside wrap is charcoal. The objective rings, numbers, date and Bitcoin marks are vector. The 1,254 px ground textures resolve to about 63 ppi at full size. Ask for a full-scale detail proof before approving the artwork.

**Check the fit before ordering.** A cross fold gives a nominal 254 × 254 mm footprint before hinge allowances. The advertised 258 mm box leaves only 2 mm per side. The [two sprues](../packaging/hayman/packing.svg) leave about 15.3 mm of depth for the folded board, booklet, flag and protection combined. Ask Hayman to verify the actual folded thickness and clear internal dimensions. The render assumes 2.5 mm panels and illustrates the folds. No physical fit test has been made.

## Rebuild

The [landscape prompts](art/prompts.md) accompany the two saved textures. Run from the repository root with PyMuPDF, librsvg, IBM Plex Mono, IBM Plex Sans Condensed, DejaVu Sans, Noto Sans and the Ghostscript sRGB profile installed. The renders also need the [CAD colour caches and Blender environment](../cad/README.md).

```sh
python3 battlefield/build.py
for view in blackout-wide relay-wide
do
    python3.11 cad/studio.py board-$view 1800 4
done
for view in blackout-detail relay-detail
do
    python3.11 cad/studio.py board-$view 1800 5
done
for view in blackout-squad relay-squad
do
    python3.11 cad/studio.py board-$view 2100 5
done
```
