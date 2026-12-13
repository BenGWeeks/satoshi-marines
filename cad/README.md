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
