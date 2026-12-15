# Build Operation Genesis Mk II

[Back to the kit](README.md) · [Materials](BOM.md) · [Complete MK3S+ plate](#print-the-full-kit-on-a-prusa-mk3s) · [Tank](#print-the-tank-on-a-prusa-mk3s) · [Figures](#print-the-figures-in-resin) · [Box](packaging/hayman/)

## Boxed kit with 33 pieces

Print [both sprues](boxed/Genesis-33-PLA-MK3S.3mf) together or print the [carrier](boxed/Carrier-16-PLA-MK3S.3mf) and [squad](boxed/Squad-17-PLA-MK3S.3mf) separately. For resin figures, print just the carrier in PLA.

For the boxed kit, print the [crown insert](boxed/Crown-Insert-A5.pdf) and place it before page 4. After joining the two pieces, follow the booklet as usual. Include the [Army Painter card](Genesis-Army-Painter-A5.pdf) with the [seven colours](BOM.md#army-painter-for-the-box-art).

## Print the construction guide

[Read the eight-page A5 guide](Genesis-Guide-A5.pdf) · [Print the booklet on A4](Genesis-Booklet-A4.pdf) · [Loose flag sheet](resin/Genesis-Banner.pdf) · [Whole kit on A4](Genesis-Exploded-A4.pdf) · [Numbered drawings](Genesis-II.pdf)

Print the **A4 booklet** at actual size in landscape, double-sided, flipping on the short edge. The pages are already in booklet order. Leave the printer’s booklet setting off. Fold both sheets down the centre and nest the sheet with pages 4 and 5 inside the cover. The folded guide measures 210 × 148.5 mm and fits the proposed box.

Print the flag sheet separately, single-sided at 100%. Check the 20 mm bar with a ruler. Cut the sheet in half and tuck one copy inside the guide.

## Print the full kit on a Prusa MK3S+

**FDM** stands for **Fused Deposition Modelling**. The MK3S+ feeds plastic filament through a heated nozzle. It lays down lines that fuse to their neighbours and to the layer below. [Prusa also calls this process FFF](https://help.prusa3d.com/article/types-of-printers-and-their-differences_112464), short for **Fused Filament Fabrication**.

[![Both frames in PrusaSlicer](renders/mk3s-bed.png)](renders/mk3s-bed.png)

1. Open the [combined 3MF](boxed/Genesis-33-PLA-MK3S.3mf) **as a project**. Keep both objects at 100% in their saved positions. Use the 0.4 mm hardened nozzle and Generic PLA, 215 °C then 210 °C, with a 60 °C bed. The first layer is 0.20 mm and the rest are 0.15 mm.
2. Check the [first layer](boxed/mk3s-first-layer.png). The horizontal rails and tabs lie flat. There is no brim. Only the [squad](boxed/plate.png) uses organic supports. Watch the long outside edges and the small pads on the first layer. The combined estimate is **17 h 36 min and 128.46 g**.
3. Let the sheet cool. Flex it gently to release each frame, supporting the models from below. Remove the skirt and clip away organic branches in small sections. Protect the aerial, fingers and cloak. Check the names under the bases and Hal’s pole hole. For the boxed gift, [pack the frames intact](boxed/packing.svg).
4. When building, snip tabs at the rail with flush cutters. Support each piece and trim the remaining stub flush. Avoid twisting the small parts. The three bodies and helmets run left to right as Relay, Hal and Vault. The six arms follow the same order in pairs. The packs run Hal, Relay and Vault.

For the faster [loose project](Genesis-MK3S.3mf), allow **16 h 9 min and 114.21 g**. Trim the 1.8 mm brims. [Preview the loose plate](renders/mk3s-plate.png) · [Check the first layer](renders/mk3s-first-layer.png)

The slices have been checked digitally. Bed adhesion, tab strength, lettering and fit still need a physical test.

## Print the tank on a Prusa MK3S+

The [16-part carrier sprue](boxed/Carrier-16-PLA-MK3S.3mf) takes **9 h 42 min and 92.54 g**. The [loose carrier](carrier-ii/Cold-Wallet-II-MK3S.3mf) takes **8 h 56 min and 84.19 g**. Both print without supports. Keep the small dish stand.

[![Carrier sprue in PrusaSlicer](renders/carrier-bed.png)](renders/carrier-bed.png)

[Assembled tank](renders/deck.png) · [Exploded front view](renders/parts.png) · [Exploded rear view](renders/rear-parts.png) · [Lower front](renders/chin.png) · [Rear doors](renders/rear.png)

- The [two hull halves](carrier-ii/Split-hull.sc) print on the flat sides hidden by the tracks. Join them down the centre on a level surface and align the floor and slopes. Let the seam set before adding the trim.
- Glue the [single door panel](carrier-ii/Doors.stl) flat against the rear wall. Both door leaves, hinges, handles and lamps are on one backing. The central groove depicts the closed doors. Centre the [continuous date plate](carrier-ii/Date.stl) across the slope above them.
- Glue the [front skid](carrier-ii/Front-skid.stl) under the prow and the [rear skid](carrier-ii/Rear-skid.stl) below the doors. Both strips have a flat back. The steel edge faces up and the orange block sits on the hull centreline. [See the detached panels](renders/exploded-carrier.png).
- Set the floor 6 mm above the table with both tracks level. Install the side pieces with their vents towards the back. The two new tracks have 0.60 mm deep pockets for the 22 × 18 mm plaques. Allow 0.25 mm per side. Dry-fit and clear any first-layer lip before gluing. Leave the contact faces unpainted.
- Fit the [Mk II prow](carrier-ii/Prow.stl) with both banks of three lights facing forward at the lower edge and the deck with its orange mark forward. Centre the joined decorative crown on the large pad, angled 12° as shown in the [assembly view](renders/deck.png). Fit the dish stand on the smaller pad. Paint both solid end faces matte black. All other individual files are in [carrier-ii](carrier-ii/).
- The six raised headlights print in the same PLA as the front panel. Use Brainmatter Beige for the round headlights, Gun Metal for the rims, Bright Sapphire for the narrow viewports and Night Sky for the surrounding armour. [See the front close-up](renders/chin.png).
- [SolidCraft assembly](carrier-ii/Cold-Wallet-II.sc) and [STEP](carrier-ii/Cold-Wallet-II.step) contain 15 closed solids. The assembly is a STEP import. Use [Split-hull.sc](carrier-ii/Split-hull.sc) for the editable hull features.

<details>
<summary>Find the Bitcoin references</summary>

Look above the two doors for the small **03·01·2009** mark. Leave it in the hull colour for a subtle finish. The date comes from the [newspaper headline recorded in the genesis block](https://github.com/bitcoin/bitcoin/blob/master/src/kernel/chainparams.cpp). Count the dish rivets and compare them with the Roman numerals on the tracks. Both point to 21. The ten front slots and eight rear louvres make another pair of clues.

</details>

## Print the figures in resin

[![Relay, Sergeant Hal and Vault in 17 pieces](renders/exploded-squad.png)](renders/exploded-squad.png)

[All 17 parts](resin/Genesis-Squad-Heavy.zip) · [Paint reference](renders/resin.png) · [Exploded Hal](renders/resin-parts.png) · [Studio view with the carrier](renders/kit.png)

| Figure | Parts | Height including base |
|---|---|---|
| [Vault](resin/Vault/) | Body, head, pack, two arms and the Bitcoin coffer | 40.28 mm |
| [Sergeant Hal](resin/Hal/) | Body, head, pack with cape and two arms | 40.28 mm |
| [Relay](resin/Relay/) | Body, head, pack with aerial, two arms and solid Gatling prop | 44.64 mm |

Each body includes the 32 mm base, legs and torso. Hal’s [windswept cloak](renders/hal-cloak.png) prints with his pack. Each arm includes its shoulder guard and raised ₿. Looking at the front of the figure, Arm A goes on the left of the picture. Dry-fit both of Vault’s arms with the case between the hands before gluing. The round locating pegs have 0.18 mm nominal radial clearance and 0.25 mm depth allowance. They are glue joints. Keep paint out of the sockets.

The STLs share their assembly coordinates. Give a print service the individual parts at 100% in millimetres and ask for detailed resin printing with orientation and supports prepared by the service. Protect the pointing finger, aerial and faces. [Foundation.sc](resin/Foundation.sc) is the SolidCraft base. The sculpted figures are generated as meshes by [resin.py](cad/resin.py).

### Sergeant Hal’s removable standard

[Materials and UK rod supplier](BOM.md) · [Printable flags](resin/Genesis-Banner.pdf) · [Exploded view](renders/resin-parts.png)

The **gold band is the sleeve**. It starts flat on the paper sheet. Wrap it around the pole and glue the white backs of the two flag faces together. Leave both ends of the loop open so the flag slides on and off like a bead.

![Flag cut-out, end view showing the paper loop around the pole and how to slide the sleeve on](renders/flag-sleeve.png)

Hal’s closed fist has a **1.90 mm through-hole** aligned with a **1.90 mm blind socket** beside his boot. The socket is 3.73 mm deep. A 1.50 mm round brass rod has 0.20 mm clearance per side in the design. Leave both openings clear of supports and paint.

1. Have an adult prepare a 60 mm pole with smooth ends. Use it bare to align the fist and socket while dry-fitting Arm A.
2. Glue the arm at the shoulder. Hold the arm steady and withdraw the pole before the adhesive sets.
3. Wrap one paper strip around the rod, with the top edge 1 mm below the tip. Shape the paper into a shallow wave around a pencil. Glue only the backs of the coloured panels together. Keep the gold band free of glue to form a sleeve. Once dry, the flag can slide off the top of the pole to swap colours. Pinch the sleeve gently if it slips down.
4. Slide the bare end of the pole through the fist into the base. Lift it straight out for packing. The pole and paper in the render are optional extras.

Each figure has its name recessed 0.60 mm into the underside of the 32 mm base.

![Undersides of Vault, Hal and Relay with recessed lettering](renders/names.png)

### Relay with the rotary cannon

[Close-up of Relay](renders/relay-heavy.png) · [Heavy squad ZIP](resin/Genesis-Squad-Heavy.zip) · [Solid miniature prop only](resin/Relay/Gatling.stl)

Print each file in the ZIP once. Relay and Vault each need a pair of carrying arms. Keep the matching sets together using the filenames. Dry-fit both hands with the appropriate accessory. Paint the end faces on Relay’s prop matte black.

The prop extends about 21 mm beyond Relay’s base. Leave room in front of the figure when packing it. This version has been checked digitally and still needs a physical test.
