# Satoshi Marines — Operation Genesis

![Compact starter box](compact-box.png)

Sergeant Hal, Vault and Relay recover the Genesis Block in the Cold Wallet, a compact tracked carrier. The orange panels and shoulder pads carry raised ivory Bitcoin symbols. The three fictional blasters are part of the poses.

**Project status** — The carrier and squad are concepts. The [Bitcoin relief test](print-test/Bitcoin-relief.stl) is the first printable sample. The full kit has no CAD or production files yet.

The [box size guide](Box-size-guide.pdf) compares the paper prototype with retail kits. The [medium cardboard lid artwork](Satoshi-Marines-Medium.png) uses a 235 × 170 mm layout. Check the printer's preview for cropping and bleed before ordering.

## Paper prototype

Print [Operation Genesis](Operation-Genesis.pdf) single-sided on A4 at actual size. Check the 50 mm bar before cutting. Pages 1–3 form the box. Page 4 lets you compare the new carrier with three existing figures. Page 5 shows the proposed MK3S+ layout at 70%. The lid measures 192 × 128 × 30 mm and the base measures 188 × 124 × 75 mm between folds. The box has not been physically assembled.

## Compact version

The proposed carrier is 104 × 72 × 47 mm. The hull, roof, two fixed track units, two orange panels, separate 126 × 46 mm squad tray and three figures share one plate. The tray sits beside the carrier and no longer slides inside. Each figure has a 32 mm base, a target height of 38 mm above the base and a 40 mm square allocation on the plate. Check arm and cape overhangs when modelling.

## Print budget

PrusaSlicer 2.9.4 estimates for simplified geometry only, using an MK3S profile, PLA, 0.4 mm nozzle, two perimeters, 10% infill and no supports.

| Layer | Carrier | Whole plate including tray |
| --- | --- | --- |
| 0.20 mm | 4 h 53 min, 76 g | 7 h 24 min, 107 g |
| 0.15 mm | 5 h 49 min, 71 g | 8 h 40 min, 99 g |

The test solids in study/estimate.py are rough volumes for estimating print time only. They omit final armour, symbols and pose details. Do not print them. Final timing and fit depend on finished geometry and support settings.

## Source

[Current cover](packaging/compact.png) and [packshot](compact-box.png) are generated concepts. The printed sides use simplified vector type. The earlier large vehicle artwork is retained for reference. The SVG layouts in packaging/ reference the lid image in that folder. Run `sh packaging/build.sh` to regenerate them and the PDF using Node.js, rsvg-convert, Lato, DejaVu Serif and Noto Sans. The full carrier and squad are still at concept stage. The relief test below is a printable STL.

## First print

[Bitcoin relief test](print-test/Bitcoin-relief.stl) contains a 22 × 18 mm panel and a 9 × 10 mm badge with 0.6 mm raised emblems. These flat samples test readability and ease of painting. They do not test the fit on a curved shoulder. Import in millimetres at 100% and leave both backs on the bed. Use PLA, 0.4 mm nozzle, 0.15 mm layers, 0.20 mm first layer, two perimeters and no supports. Inspect the openings and twin bars after a light primer coat. The generator is print-test/badges.py.
