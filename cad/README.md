# Rebuild Operation Genesis

Run from the repository root. The solid geometry uses Python 3.12, CadQuery 2.8.0, cadquery-ocp 7.9.3.1.1, trimesh 5.2.5 and NumPy. The figures also use manifold3d 4.0.0. Put SolidCraft CLI 0.61.0, PrusaSlicer 2.9.4 and librsvg on the path. Install Lato and Noto Sans for the printed sheets.

## Carrier

The [hull](../carrier-ii/Split-hull.sc) has native SolidCraft features. The [assembly](../carrier-ii/Cold-Wallet-II.sc) imports the 15 STEP solids. Edit the panel geometry in [deck.py](deck.py) and the shared shapes in [carrier.py](carrier.py). The connecting faces of the doors, date strip and two skids lie flat on the print bed. Their positions on the vehicle come from the assembly transforms.

The carrier export writes the PrusaSlicer template to `cad/cache/tank.3mf`. The loose and sprue projects share [these PLA settings](mk3s-pla.ini).

```sh
mkdir -p cad/cache
python3 cad/deck.py
solidcraft-cli run cad/cache/split.json --param-check strict --json-out cad/cache/split-check.json
solidcraft-cli run --in carrier-ii/Cold-Wallet-II.step --save carrier-ii/Cold-Wallet-II.sc --json-out cad/cache/assembly-check.json
solidcraft-cli run --in carrier-ii/Cold-Wallet-II.sc --json-out cad/cache/check-again.json
solidcraft-cli run --in carrier-ii/Prow.step --save carrier-ii/Prow.sc
```

The build checks each solid, pairwise intersections, the STEP round trip, part spacing and the 15 closed components before splitting the crown.

## Squad

```sh
python3 cad/resin-base.py
solidcraft-cli run cad/cache/mk2/base.json --param-check strict --out cad/cache/mk2/base.stl
python3 cad/resin.py
```

The 17 parts use common assembly coordinates in millimetres. The script checks each individual mesh, the joints and Hal’s removable pole. The colour data for Blender is saved before STL simplification. The resin printer operator must still orient and support the parts.

## Loose MK3S+ projects

Run after exporting the carrier and figures. The two crown STL files are supplied. [full_plate.py](full_plate.py) uses the original meshes at 100%, sets the print orientations, groups the parts for PrusaSlicer and overrides the carrier group to keep it support-free. The two projects share the printer and PLA settings. The full project includes organic support settings and painted blockers on the roofs and walls of the engraved names. Open the 3MF as a project to retain both.

```sh
mkdir -p cad/cache/loose
python3 cad/full_plate.py
prusa-slicer --dont-arrange --export-gcode --output cad/cache/loose/full.gcode Genesis-MK3S.3mf
prusa-slicer --dont-arrange --export-gcode --output cad/cache/loose/carrier.gcode carrier-ii/Cold-Wallet-II-MK3S.3mf
python3 cad/check_plate.py
python3 cad/first_layer.py cad/cache/loose/carrier.gcode
python3 cad/first_layer.py cad/cache/loose/full.gcode --full
```

Check the slicer output for conflicts, then inspect the first layer and the branch tips in Preview. [check_plate.py](check_plate.py) reopens the 33 parts, compares their sizes and volumes with the source STLs and checks extrusion bounds including line widths. It checks first-layer contact on every part and extracts the organic support moves for the bed render. It rejects a slice if any support extrusion, including its width, overlaps the lettering area within the 0.60 mm recess depth. The three bodies have independent support trees at a 38° threshold. The remaining figure parts share a 30° setting.

## Renders and print sheets

Use a separate Python 3.11 environment with Blender bpy 4.5 and NumPy. The studio renders the component geometry with separate paint materials. The kit and squad renders each publish to two URLs to preserve existing links. The plate view combines the 3MF meshes and build transforms with the sliced support paths. It draws support extrusions as rectangular beads and omits the skirt and brim.

```sh
python3.11 cad/studio.py --save-scene kit 1520 7
python3.11 cad/studio.py resin 1500 6
python3.11 cad/studio.py names 1240 4
for pair in parts:1160 rear-parts:1170 resin-parts:1400 resin-back:1280 outpost:1160 relay-heavy:1280 hal-cloak:1050 exploded-carrier:1440 exploded-squad:1620 deck:1500 chin:1500 rear:1500
do
    python3.11 cad/studio.py "${pair%:*}" "${pair#*:}" 5
done
rsvg-convert -f pdf -o Genesis-Army-Painter-A5.pdf renders/army-painter-card.svg
python3 cad/paint_shopping.py
python3.11 cad/plate_view.py
python3 cad/guide_ii.py
python3 cad/booklet.py
rsvg-convert -w 1800 -o renders/inside-the-kit.png renders/inside-the-kit.svg
rsvg-convert -f pdf -o Genesis-Exploded-A4.pdf renders/inside-the-kit.svg
rsvg-convert -o renders/mk3s-plate.png renders/mk3s-plate.svg
```

The [shopping checklist](../Genesis-Paint-Shopping-A5.pdf) reads product links, codes and prices from the [BOM](../BOM.md). Use PyMuPDF, qrcode, Pillow and Lato. When revising the list, check the stock and prices, update the date and totals, and check the product codes against the uses in [paint_shopping.py](paint_shopping.py).

The numbered sheets and resin ZIP come from [guide_ii.py](guide_ii.py). The booklet reuses the diagrams. Regenerate the [box wraps and previews](../packaging/hayman/#rebuild) after the renders and booklet are ready.

## Army Painter studio colours

[Open the assembled scene](Genesis-Army-Painter.blend) in Blender 4.5. The file includes the millimetre-scale models, camera, lights and both flag textures. To change a colour, select a part and edit the RGB node with the paint name in the Shader Editor. All parts using that material change together. The [palette](army_painter.py) maps the seven Warpaints Fanatic bottles to the CAD materials.

| Paint | Code | Reference sRGB | Blender base colour | Main use |
|---|---|---|---|---|
| Burning Ore | WP3098 | `#F5582C` | `#D04D09` | Shoulder pads, cloak, case and panels |
| Night Sky | WP3013 | `#304358` | `#304358` | Armour and hull |
| Matt Black | WP3001 | `#000000` | `#000000` | Joints and base rims |
| Brainmatter Beige | WP3011 | `#DEDBD3` | `#DEDBD3` | Raised symbols, Hal’s helmet and lights |
| Gun Metal | WP3193 | `#4F5053` | `#939699` | Tracks and worn steel |
| True Brass | WP3186 | `#635D58` | `#D89944` | Trim and emblems |
| Bright Sapphire | WP3030 | `#84CEF0` | `#84CEF0` | Lenses and viewports |

The starting references come from [Stickfight’s Burning Ore entry](https://stickfight.co.uk/paint/the-army-painter/burning-ore/) and the Warpaints Fanatic entries in [Paintdex](https://github.com/s10-steve/paintdex/blob/main/data/paints/army-painter.json) for the other six. They are screen approximations. A dried test patch on a primed sprue is the best colour check.

The studio uses Khronos PBR Neutral at −0.7 EV. A deeper orange tint and reduced specular reflection keep the curved pads saturated under the softboxes. The two metal finishes use brighter steel and warmer brass to account for reflected light. The paint card and shopping sheet use the studio base colours as visual cues. Digital shading and blends for the rubble and other secondary details are artistic choices.

Rebuild the [board scenes](../battlefield/#rebuild) before regenerating the [box base and mock-ups](../packaging/hayman/#rebuild). The approved lid illustration and the printable geometry stay the same.

## Citadel paint study

The earlier [six-colour scene](Genesis-Citadel.blend), [render](../renders/citadel.png) and [paint card](../Genesis-Paint-Card-A5.pdf) are retained for existing Citadel users. The [Citadel materials](citadel.py) use screen references from [Pinceaurie](https://pinceaurie.fr/referentiel-teintes) and [CitadelColours](https://github.com/SimoGecko/CitadelColours/blob/main/tables/citadel_colors_sampled.md). These optional commands write separate files.

```sh
python3.11 cad/studio.py --save-scene citadel 1520 6
python3.11 cad/studio.py bitcoin-orange 1520 6
rsvg-convert -o renders/citadel-comparison.png Genesis-Paint-Comparison.svg
rsvg-convert -f pdf -o Genesis-Paint-Card-A5.pdf renders/paint-card.svg
```

## Two-piece crown

The [boxed kit](../boxed/) uses the same source shapes as the one-piece crown. The pair has a flat joint. Its own SolidCraft file imports the two STEP solids. Run the commands below from the root with the original carrier and figure files available. This step also rebuilds both loose projects.

```sh
mkdir -p cad/cache/boxed
python3 cad/boxed.py
solidcraft-cli run --in boxed/Crown-pair.step --save boxed/Crown-pair.sc
solidcraft-cli run --in boxed/Crown-pair.sc --json-out cad/cache/boxed/check.json
python3.11 cad/boxed_view.py
rsvg-convert -f pdf -o boxed/Crown-Insert-A5.pdf boxed/insert.svg
```

## Two clip-off sprues

Run after building the loose projects. [sprue.py](sprue.py) positions the same 33 pieces, locates the contacts on their first layer, and unites them with flat-backed rails using manifold3d. It checks unintended contacts and reopens both STLs. The slice tests also need Pillow and SciPy.

```sh
python3 cad/sprue.py
d=cad/cache/sprue
prusa-slicer --dont-arrange --export-gcode --output "$d/full.gcode" boxed/Genesis-33-PLA-MK3S.3mf
prusa-slicer --dont-arrange --export-gcode --output "$d/carrier.gcode" boxed/Carrier-16-PLA-MK3S.3mf
prusa-slicer --dont-arrange --export-gcode --output "$d/squad.gcode" boxed/Squad-17-PLA-MK3S.3mf
sed 's/^; //' cad/mk3s-pla.ini > "$d/test.ini"
for k in Carrier Squad
do
    prusa-slicer --load "$d/test.ini" --support-material --support-material-auto --support-material-threshold 35 --support-material-style organic --brim-width 0 --center 125,105 --export-gcode --output "$d/$k-runners.gcode" "$d/$k-runners.stl"
done
python3 cad/check_sprues.py
python3 cad/first_layer.py "$d/full.gcode" --full --boxed
python3 cad/first_layer.py "$d/carrier.gcode" --boxed
python3 packaging/hayman/packing.py
python3.11 cad/plate_view.py --boxed --clean
python3.11 cad/plate_view.py --boxed
```

[check_sprues.py](check_sprues.py) checks each 3MF against its STL, verifies first-layer connections on a 0.05 mm grid and checks the support-free frame slices. The checks also cover nozzle size, bed limits, support assignments and the engraved names. Capture the [full](../renders/mk3s-bed.png) and [carrier](../renders/carrier-bed.png) views in PrusaSlicer G-code Viewer. Physical adhesion and tab strength still need testing.
