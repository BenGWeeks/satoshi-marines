# Rebuilding the prototype

Use a fresh working copy so that output paths are clear. The supplied .sc files are directly editable with SolidCraft 0.61. Changing a .sc document does not change the Python definitions. Re-export changed parts before slicing.

The geometry scripts use Python 3.12, CadQuery 2.8.0, cadquery-ocp 7.9.3.1.1, trimesh 5.2.5 and NumPy. The native documents use SolidCraft CLI 0.61.0. Run from the project root. The examples assume the standalone binary is available as solidcraft-cli.

```sh
python3 cad/carrier.py
python3 cad/native.py Cold-Wallet.sc > cad/cache/carrier.json
python3 cad/native.py Squad-Tray.sc --tray > cad/cache/tray.json
solidcraft-cli run cad/cache/carrier.json --out cad/cache/native.step --param-check strict
solidcraft-cli run cad/cache/tray.json --param-check strict
python3 cad/squad.py
for name in Vault Hal Relay
do
    solidcraft-cli run "cad/cache/$name.json" --param-check strict --out "cad/cache/$name-final.stl" --json-out "cad/cache/$name-final.json"
done
```

The carrier uses a shared description of the panels, wheels and treads. The CadQuery build produces the individual print orientations and the assembly STEP. The SolidCraft generator constructs its own feature history, including the hull cuts. All seven solids matched by volume at the nominal settings. The native figures use ruled loft pairs and extruded armour profiles. Their STL exports are checked for closed shells, volume and base size during plate generation. The early files in study/ estimate rough volumes only.

To rebuild the plate using PrusaSlicer 2.9.4, extract the existing settings before replacing the project. You can supply an equivalent exported INI instead.

```sh
unzip -p Genesis-MK3S.3mf Metadata/Slic3r_PE.config | sed 's/^; //' > cad/cache/mk3.ini
python3 cad/plate.py cad/cache/mk3.ini
prusa-slicer --export-gcode --output cad/cache/check.gcode Genesis-MK3S.3mf
```

For images use a separate Blender 4.5 bpy environment. The studio renders the placed constituent geometry before fusion so that the faces can carry different paint colours. The diagram PDF uses librsvg, Lato and Noto Sans.

```sh
for view in carrier exploded squad kit lift cutaway
do
    python3 cad/studio.py "$view" 1400 12
done
python3 cad/guide.py
```

## Cold Wallet II and the resin squad

Run the original carrier build first to populate the base assembly, colour list, tray and prow. Keep the original Genesis-MK3S.3mf available for the embedded profile. The revision adds manifold3d 4.0.0 for mesh construction and uses the same Python/CadQuery environment as the carrier. Run from the repository root.

```sh
python3 cad/deck.py
solidcraft-cli run cad/cache/split.json --param-check strict --json-out cad/cache/split-check.json
solidcraft-cli run --in carrier-ii/Cold-Wallet-II.step --save carrier-ii/Cold-Wallet-II.sc --json-out cad/cache/assembly-check.json
prusa-slicer --export-gcode --output cad/cache/carrier-ii.gcode carrier-ii/Cold-Wallet-II-MK3S.3mf
python3 cad/first_layer.py cad/cache/carrier-ii.gcode
python3 cad/resin-base.py
solidcraft-cli run cad/cache/mk2/base.json --param-check strict --out cad/cache/mk2/base.stl
python3 cad/resin.py
```

The native split hull and CadQuery export use the same trim profiles. Compare the two native volumes with the first two assembly bodies. The STEP import preserves the assembly solids. The editable sketches for the hull are in Split-hull.sc. The plate includes both tracks with recessed seats. The individual prow and tray are shared with the first edition.

The resin script starts with a SolidCraft base and builds directly in millimetres. It checks for intersections before export and reopens each STL to check volume and component count. The colour data used by Blender comes from the boolean results before the 0.004 mm STL simplification. The files are in assembly coordinates. A resin operator still needs to orient and support the parts.

Use Python 3.11 with bpy 4.5 and NumPy for these renders. The guide script writes the full-size sheets and two ZIPs. Run the booklet script afterwards to reuse the numbered diagrams for the A5 guide, A4 duplex spreads and separate flag sheet. The squad render uses the same flag art and rod dimensions as the printed template and model check in banner.py. The 16-part standard kit includes Vault’s coffer. The 17-part Heavy kit keeps it, gives Relay a second set of Vault’s carrying arms and adds the solid prop. Run `python3 cad/resin.py Gatling` to regenerate just this option after building the foundation. The guide needs rsvg-convert, Lato and Noto Sans.

```sh
for view in deck parts rear rear-parts chin resin resin-parts resin-kit outpost relay-heavy squad-heavy names
do
    python3 cad/studio.py "$view" 1740 10
done
python3 cad/guide_ii.py
python3 cad/booklet.py
```
