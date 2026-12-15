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
for view in parts rear-parts resin-parts resin-back outpost relay-heavy names hal-cloak exploded-carrier exploded-squad
do
    python3.11 cad/studio.py "$view" 1740 10
done
for view in resin deck chin rear
do
    python3.11 cad/studio.py "$view" 1500 5
done
python3.11 cad/studio.py bitcoin-orange 1520 6
python3.11 cad/studio.py --save-scene kit 1520 6
rsvg-convert -o renders/citadel-comparison.png Genesis-Paint-Comparison.svg
rsvg-convert -f pdf -o Genesis-Paint-Card-A5.pdf renders/paint-card.svg
rsvg-convert -f pdf -o Genesis-Army-Painter-A5.pdf packaging/army-painter-card.svg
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

## Citadel paint study

Open [Genesis-Citadel.blend](Genesis-Citadel.blend) in Blender 4.5. The self-contained file has the assembled kit, millimetre units, studio lights, camera and both textures for the printed paper flag. To change a finish, select a part, open its material in the Shader Editor and edit the RGB node labelled with the paint name. Parts sharing that material change together.

[![Original box illustration, Bitcoin orange render and Citadel render, with close-ups of Hal and the side panel](../renders/citadel-comparison.png)](../renders/citadel-comparison.png)

The [comparison layout](../Genesis-Paint-Comparison.svg) places the [original box illustration](../packaging/genesis-weathered.png) on the left. The [centre render](../renders/bitcoin-orange.png) uses the [Bitcoin logo](https://bitcoin.design/guide/getting-started/visual-language/) colour `#F7931A` on the orange panels. The [right render](../renders/kit.png) uses the [six pots in the BOM](../BOM.md#citadel-for-the-studio-render). Both renders use the same meshes, poses, camera, lights and colour management. The printed paper flag retains its own artwork. The lenses and headlights in the new model reflect the studio lights without emitting light.

| Paint | sRGB reference | Areas |
|---|---|---|
| Troll Slayer Orange | `#F16C23` | Shoulder plates, side panels, cloak and case |
| Wraithbone | `#DBD1B2` | Raised marks, helmet and lamps |
| Abaddon Black | `#000000` | Base rims, joints and recesses |
| Leadbelcher | `#969696` | Steel edges, dish and tracks |
| Retributor Armour | `#EDC169` | Gold details and trim |
| Lothern Blue | `#3394C3` | Lenses and front windows |

The first five screen references come from [Pinceaurie](https://pinceaurie.fr/referentiel-teintes). The blue comes from the [CitadelColours sampled table](https://github.com/SimoGecko/CitadelColours/blob/main/tables/citadel_colors_sampled.md). These are approximate display colours. Metallic response and roughness are artistic choices. The [material definitions](citadel.py) derive charcoal and other secondary colours from the six swatches. Those digital blends do not predict physical mixing ratios.

The [Citadel card](../Genesis-Paint-Card-A5.pdf) uses the studio render. The [Army Painter card](../Genesis-Army-Painter-A5.pdf) uses the original cover illustration. The printable STL files, SolidCraft geometry and box artwork are unchanged.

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
