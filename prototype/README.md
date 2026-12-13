# Operation Genesis · Mk I prototype

[Back to the current Mk II kit](../README.md)

The original files below keep the simpler one-piece figures, flat badge mounts and lower hatch for a single FDM print. Use the [Mk II files](../README.md) for recessed badges and the split hull.

![Mk I with three one-piece figures and the low hatch](renders/kit.png)

**First printable prototype** · [PrusaSlicer project](../Genesis-MK3S.3mf) · [Illustrated assembly and painting guide](Model-guide.pdf) · [Individual STLs](../stl/)

Sergeant Hal, Vault and Relay recover the Genesis Block in the Cold Wallet, a compact tracked carrier. This first set has 11 parts and fits on a single Original Prusa MK3S+ plate. The renders show the intended paint scheme. The print project uses a single PLA filament. The kit has been checked digitally and has yet to be printed and assembled.

[Original carrier](renders/carrier.png) · [One-piece figures](renders/squad.png)

## Print the original kit

Open the 3MF **as a project** in PrusaSlicer. Keep the supplied orientations at 100%. Confirm the printer and material before slicing. The plate is grouped to preserve the layout. Use the separate STLs for individual tests.

| Print | Normal mode estimate | PLA |
|---|---:|---:|
| [Whole kit](../Genesis-MK3S.3mf) | 11 h 30 min | 108 g |
| [Carrier and tray](../stl/Carrier-plate.stl) | 8 h 41 min | 89 g |
| [Earlier emblem test](../print-test/Bitcoin-relief.stl) | 7 min | 1 g |

These estimates use PrusaSlicer 2.9.4, a 0.4 mm nozzle, 0.20 mm first layer, 0.15 mm subsequent layers, two perimeters, 10% infill and no generated supports. The named-base version of the full plate uses a 3 mm outer brim. Remove it before assembly. The full slice spans X 2.91–225.09 mm and Y 2.91–197.09 mm at extrusion centre lines, including the skirt. The printer's purge line is separate.

**Try [Vault](../stl/Marine-Vault.stl) first.** Inspect the shoulder symbols, visor, underarms and the bridge between the thighs. Some relief is close to a single extrusion wide. Try a light coat of primer before committing to all three. Watch the intake and rear vent bridges on the hull. If necessary, use small painted support regions where the trial shows sagging.

## Edit the original kit in SolidCraft

The five SolidCraft 0.61 documents contain editable sketches and solid features. They include caches so they open more quickly. The coloured views here use Blender materials.

| Model | Size in mm | Notes |
|---|---|---|
| [Cold Wallet](../Cold-Wallet.sc) · [STEP](../Cold-Wallet.step) | 104 × 71.9 × 47 | Seven solids. The Wall parameter controls side thickness. EmblemRise sets the height of the raised Bitcoin relief. |
| [Vault](../Vault.sc) | 41 tall | Dark helmet, left position |
| [Sergeant Hal](../Hal.sc) | 41.28 tall | Ivory helmet, mantle and raised boot |
| [Relay](../Relay.sc) | 41 tall | Orange helmet and pack extension |
| [Squad tray](../Squad-Tray.sc) | 126 × 46 × 4 | BaseDiameter, RadialPlay and Floor control the three seats. |

![Exploded seven-piece carrier](renders/exploded.png)

Dry-fit the flat track backs against the hull sides with the vents towards the rear. Stand the tracks on a level surface and shim the hull 6 mm above it. Centre the prow on the slope, with the lights at the bottom. Align the roof's stripe with the prow. Test the badge positions between the hinges before gluing. Keep the mating faces free of paint.

![Three one-piece figures lifting off their display tray](renders/lift.png)

The 32 mm bases sit in 32.8 mm diameter seats on 42 mm centres. Each marine prints upright as a single piece. The [exploded armour view](renders/cutaway.png) separates Hal's design features to show where to apply each colour. The tray is a separate display stand.

## Original packaging studies

[First squad concept](squad.png) · [Early box](box.png) · [Lid study](packaging/lid.png)

[Box mock-up](compact-box.png) · [Flat lid artwork](packaging/compact.png) · [Size comparison](Box-size-guide.pdf)

The concept artwork predates the models. Use the CAD renders above for actual proportions and poses. The [Mk II gift-box files](../packaging/) use the newer illustration.

[Paper prototype](Operation-Genesis.pdf) prints on A4 at actual size. Pages 1–3 form the box. The last two pages show the early scale study and proposed layout. Use the 3MF for the current bed layout. Regenerate the paper template with `sh prototype/packaging/build.sh` using Node.js, rsvg-convert, Lato, DejaVu Serif and Noto Sans.

[CAD generation and verification](../cad/README.md)
