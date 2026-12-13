# Satoshi Marines — Operation Genesis

<p align="center">
  <a href="packaging/hayman/cover.jpg">
    <img src="packaging/hayman/cover.jpg" width="600" alt="Satoshi Marines — Operation Genesis Mk II box cover featuring the three marines and Cold Wallet II">
  </a>
</p>

[Cover illustration](packaging/genesis-weathered.png) · [Unedited CAD scene](renders/resin-kit.png) · [Exploded views and print plate](renders/inside-the-kit.png) · [Nottingham box artwork](packaging/hayman/) · [Outpost render](renders/outpost.png)

[MK3S+ tank and tray](carrier-ii/Cold-Wallet-II-MK3S.3mf) · [Multipart miniatures](resin/) · [Bill of materials](BOM.md) · [Assembly booklet](#print-the-construction-guide) · [Where to print the box](#where-to-print-the-box)

## Cold Wallet II and the multipart squad

The figures and vehicle are modelled in millimetres. The cover uses a weathered illustration based on the CAD render. Use the unedited views and guide to match the parts. The landscape is scenery for the render. All fits and print estimates are digital checks. This version is awaiting a physical test.

### Print the construction guide

[Read the eight-page A5 guide](Genesis-Guide-A5.pdf) · [Print the booklet on A4](Genesis-Booklet-A4.pdf) · [Loose flag sheet](resin/Genesis-Banner.pdf) · [Full-size exploded drawings](Genesis-II.pdf)

Print the **A4 booklet** at actual size in landscape, double-sided, flipping on the short edge. The pages are already in booklet order. Leave the printer’s booklet setting off. Fold both sheets down the centre and nest the sheet with pages 4 and 5 inside the cover. The folded guide measures 210 × 148.5 mm and fits the proposed box.

Print the flag sheet separately, single-sided at 100%. Check the 20 mm bar with a ruler. Cut the sheet in half and tuck one copy inside the guide.

### Print the tank on a Prusa MK3S+ (FDM)

**FDM** stands for **Fused Deposition Modelling**. The MK3S+ feeds plastic filament through a heated nozzle. It lays down lines that fuse to their neighbours and to the layer below. [Prusa also calls this process FFF](https://help.prusa3d.com/article/types-of-printers-and-their-differences_112464), short for **Fused Filament Fabrication**.

Open the [3MF as a project](carrier-ii/Cold-Wallet-II-MK3S.3mf) at 100%. Its 12 pieces are the 11 tank parts and the squad tray. PrusaSlicer 2.9.4 estimates **10 h 5 min and 96 g of PLA** in normal mode. The project uses a 0.4 mm nozzle, a 0.20 mm first layer, 0.15 mm layers after that, two perimeters, 10% infill, a 3 mm brim and no generated supports. The brim helps the upright crown and the dish stand adhere. Remove it before dry-fitting.

[![PrusaSlicer preview of all 12 pieces on the MK3S+ bed, viewed from above](renders/mk3s-bed.png)](renders/mk3s-bed.png)

*PrusaSlicer preview of the 250 × 210 mm bed.* The hull halves and tracks are on the left, the six smaller parts and roof deck are in the middle, and the three-seat tray is on the right. The green outlines show the brims and skirt. The colours identify toolpaths. The whole plate uses one spool of PLA. [Inspect the first layer](renders/mk3s-first-layer.png) in a separate diagram drawn from PrusaSlicer’s extrusion paths.

[Assembled tank](renders/deck.png) · [Exploded front view](renders/parts.png) · [Exploded rear view](renders/rear-parts.png) · [Lower front](renders/chin.png) · [Rear doors](renders/rear.png)

- The [two hull halves](carrier-ii/Split-hull.sc) print on the flat sides hidden by the tracks. Join them down the centre, aligning the door sills and the two vertical edges between the handles. Each closed rear door is moulded into its hull half, including the hinges, handle and four louvres. The doors stay fixed. A dark wash around the door edges helps define the seam.
- Set the floor 6 mm above the table with both tracks level. Install the side pieces with their vents towards the back. The two new tracks have 0.60 mm deep pockets for the 22 × 18 mm plaques. Allow 0.25 mm per side. Dry-fit and clear any first-layer lip before gluing. Leave the contact faces unpainted.
- Fit the [Mk II prow](carrier-ii/Prow.stl) with both banks of three lights facing forward at the lower edge and the deck with its orange mark forward. Centre the one-piece decorative crown on the large pad, angled 12° as shown in the [assembly view](renders/deck.png). Fit the dish stand on the smaller pad. The two blue end caps are solid. The [original tray](stl/Tray.stl) is unchanged. All other individual files are in [carrier-ii](carrier-ii/).
- The six raised headlights print in the same PLA as the front panel. Paint the round lenses warm white with steel rims, the narrow viewports above them blue and the surrounding armour charcoal. [See the front close-up](renders/chin.png).
- [SolidCraft assembly](carrier-ii/Cold-Wallet-II.sc) and [STEP](carrier-ii/Cold-Wallet-II.step) contain 11 closed solids. The assembly is a STEP import. Use [Split-hull.sc](carrier-ii/Split-hull.sc) for the editable hull features.

<details>
<summary>Find the Bitcoin references</summary>

Look above the two doors for the small **03·01 2009** mark. Leave it in the hull colour for a subtle finish. The date comes from the [newspaper headline recorded in the genesis block](https://github.com/bitcoin/bitcoin/blob/master/src/kernel/chainparams.cpp). Count the dish rivets and compare them with the Roman numerals on the tracks. Both point to 21. The ten front slots and eight rear louvres make another pair of clues.

</details>

### Print the figures in resin

![Relay with the rotary cannon, Hal carrying his removable standard and Vault carrying the case](renders/squad-heavy.png)

[Heavy squad · 17 parts](resin/Genesis-Squad-Heavy.zip) · [Original squad · 16 parts](resin/Genesis-Squad.zip) · [Original poses](renders/resin.png) · [Exploded Hal](renders/resin-parts.png) · [Studio view with the carrier](renders/resin-kit.png)

| Figure | Parts | Height including base |
|---|---|---|
| [Vault](resin/Vault/) | Body, head, pack, two arms and the Bitcoin coffer | 40.28 mm |
| [Sergeant Hal](resin/Hal/) | Body, head, pack with cape and two arms | 40.28 mm |
| [Relay](resin/Relay/) | Body, head, pack with aerial, two arms and optional rotary cannon | 44.64 mm |

Each body includes the 32 mm base, legs and torso. Hal’s [windswept cloak](renders/hal-cloak.png) prints with his pack. Each arm includes its shoulder guard and raised ₿. Looking at the front of the figure, Arm A goes on the left of the picture. Dry-fit both of Vault’s arms with the case between the hands before gluing. The round locating pegs have 0.18 mm nominal radial clearance and 0.25 mm depth allowance. They are glue joints. Keep paint out of the sockets.

The STLs share their assembly coordinates. Give a print service the individual parts at 100% in millimetres and ask for detailed resin printing with orientation and supports prepared by the service. Protect the pointing finger, aerial and faces. [Foundation.sc](resin/Foundation.sc) is the SolidCraft base. The sculpted figures are generated as meshes by [resin.py](cad/resin.py).

#### Sergeant Hal’s removable standard

[Materials and UK rod supplier](BOM.md) · [Printable flags](resin/Genesis-Banner.pdf) · [Exploded view](renders/resin-parts.png)

The **gold band is the sleeve**. It starts flat on the paper sheet. Wrap it around the pole and glue the white backs of the two flag faces together. Leave both ends of the loop open so the flag slides on and off like a bead.

![Flag cut-out, end view showing the paper loop around the pole and how to slide the sleeve on](renders/flag-sleeve.png)

Both resin editions use the same Hal. His closed fist has a **1.90 mm through-hole** aligned with a **1.90 mm blind socket** beside his boot. The socket is 3.73 mm deep. A 1.50 mm round brass rod has 0.20 mm clearance per side in the design. Leave both openings clear of supports and paint.

1. Have an adult prepare a 60 mm pole with smooth ends. Use it bare to align the fist and socket while dry-fitting Arm A.
2. Glue the arm at the shoulder. Hold the arm steady and withdraw the pole before the adhesive sets.
3. Wrap one paper strip around the rod, with the top edge 1 mm below the tip. Shape the paper into a shallow wave around a pencil. Glue only the backs of the coloured panels together. Keep the gold band free of glue to form a sleeve. Once dry, the flag can slide off the top of the pole to swap colours. Pinch the sleeve gently if it slips down.
4. Slide the bare end of the pole through the fist into the base. Lift it straight out for packing. The pole and paper in the render are optional extras.

Each figure has its name recessed 0.60 mm into the underside of the 32 mm base. The original single-piece filament figures also have the names. Only multipart Hal takes the flag.

![Undersides of Vault, Hal and Relay with recessed lettering](renders/names.png)

#### Relay with the rotary cannon

[Close-up of Relay](renders/relay-heavy.png) · [Heavy squad ZIP](resin/Genesis-Squad-Heavy.zip) · [Solid miniature prop only](resin/options/Relay/Gatling.stl)

Vault keeps the case in both editions. The **Heavy** ZIP includes the case, the fixed Gatling prop and separate pairs of carrying arms for Vault and Relay. Print every file once, including the two identical pairs of arms. For a conversion from loose parts, print another pair of [Vault’s arms](resin/Vault/) for Relay along with the prop. Keep Relay’s orange helmet, body and aerial pack. Dry-fit the hands before gluing.

The prop extends about 21 mm beyond Relay’s base. Leave room in front of the figure when packing it. This version has been checked digitally and still needs a physical test.

## Where to print the box

[![Rendered Satoshi Marines box with the printed lid and sides](packaging/hayman/box-closed.jpg)](packaging/hayman/)

[**Download the printer ZIP**](packaging/hayman/Satoshi-Marines-Size-5.zip) · [Open box](packaging/hayman/box-open.jpg) · [Back](packaging/hayman/box-back.jpg) · [GPT Image cover prompt](packaging/hayman/gpt-image-prompt.txt)

**Nottingham game box for loose parts.** The [Hayman Creative artwork pack](packaging/hayman/) uses the published Size 5 templates for a 258 × 258 × 50 mm rigid box with a separate lid. Lay the tank top flat for packing. The assembled model is too tall for this box. The [deeper custom box cover](packaging/hayman/Custom-cover-proof.pdf) is a design proof only. Check deadlines with the printer before placing an order.

**For a single printed gift box**, [order one from TD Prints](https://tdprints.co.uk/shop/printed-white-magnetic-gift-box/). Download the [300 × 220 mm upload PDF](Satoshi-Marines-TD-Prints.pdf) and attach it as the design on the product page. Choose quantity one. The £7.50 price before postage covers direct UV printing on the glossy white magnetic box. The listed size is 300 × 220 × 110 mm. The design covers the lid only. The base and sides stay white. The illustration is about 138 ppi at this size. The supplier does not specify whether the box ships assembled.

For a deadline, check the [production and delivery terms](https://tdprints.co.uk/terms-conditions/) and confirm dispatch before paying. The shop aims to post orders received before 11 am the same working day. Royal Mail Special Delivery excludes production time.

**For a smaller DIY box**, [Amazon UK lists this black magnetic cardboard box](https://www.amazon.co.uk/dp/B097R44J2F) at 235 × 170 × 100 mm for £6.99. Fold it into shape. Print the [A4 lid label](Satoshi-Marines-Label-A4.pdf) at actual size on a full sheet of adhesive paper, check the 20 mm line and trim to the marks. Centre the 225 × 162.8 mm label on the lid. Check the inside dimensions before cutting foam. The listing gives the box size only.

**For a separate lift-off lid**, try Hayman Creative. UK prices and options checked on 13 December 2026.

| Supplier | Best use | What to request |
|---|---|---|
| [Hayman Creative, Nottingham](https://www.haymancreative.co.uk/custom-game-board-printing/custom_game_board_printing.php) | Closest to a retail game box | In the game box section, request one custom rigid greyboard lid and base with a matt laminated wrap. Ask for **220 × 160 × 80 mm usable inside**, supplied assembled. The listed £30 custom-size origination charge is extra. Their standard 38 and 50 mm depths are too shallow for the assembled vehicle. |
| [The Card Zoo medium size example](https://thecardzoo.com/our-photo-cake-rings-personalised-wedding-day-keepsake-hamper-gift-memory-box/) | Folding cardboard gift box with a magnetic lid | The medium measures 235 × 170 × 100 mm outside and 220 × 160 × 95 mm inside. The example is £17.95 and uses a wedding design. [Ask first](https://thecardzoo.com/contact-us/) whether they can replace the whole lid design with [our PNG](Satoshi-Marines-Medium.png) and omit the bow. Full-lid custom printing is unconfirmed. Expect to fold it into shape. |
| [Packly online printing](https://www.pack.ly/en/print-boxes) | Online quote and 3D preview for one box | Configure a lid-and-bottom box, confirm the inside measurements and [use their dieline and preview](https://www.pack.ly/en/help-center/post/how-does-packly-work). Choose the board and check whether assembly is required. Their fastest advertised production time of 48 hours excludes transit. |

**Packing check.** The assembled Mk II is about 104 × 72 × 63.4 mm. At 80 mm inside depth, allow about 8 mm of padding above and below. Pack the 126 × 46 mm tray alongside the carrier with the figures supported individually. Avoid loading the dish or aerial. Check the actual foam layout before cutting. The [medium PNG](Satoshi-Marines-Medium.png) is a lid image at 1645 × 1190 pixels. Ask for a proof and use the supplier’s own cutting and bleed template for a full wrap. The [older size guide](Box-size-guide.pdf) assumes the original 47 mm carrier.

## Original single-plate prototype

The original files below keep the simpler one-piece figures, flat badge mounts and lower hatch for a single FDM print. Use the Mk II files above for recessed badges and the split hull.

![CAD render showing all three figures with the Cold Wallet](renders/kit.png)

**First printable prototype** · [PrusaSlicer project](Genesis-MK3S.3mf) · [Illustrated assembly and painting guide](Model-guide.pdf) · [Individual STLs](stl/)

Sergeant Hal, Vault and Relay recover the Genesis Block in the Cold Wallet, a compact tracked carrier. This first set has 11 parts and fits on a single Original Prusa MK3S+ plate. The renders show the intended paint scheme. The print project uses a single PLA filament. The kit has been checked digitally and has yet to be printed and assembled.

### Print the original kit

Open the 3MF **as a project** in PrusaSlicer. Keep the supplied orientations at 100%. Confirm the printer and material before slicing. The plate is grouped to preserve the layout. Use the separate STLs for individual tests.

| Print | Normal mode estimate | PLA |
|---|---:|---:|
| [Whole kit](Genesis-MK3S.3mf) | 11 h 30 min | 108 g |
| [Carrier and tray](stl/Carrier-plate.stl) | 8 h 41 min | 89 g |
| [Earlier emblem test](print-test/Bitcoin-relief.stl) | 7 min | 1 g |

These estimates use PrusaSlicer 2.9.4, a 0.4 mm nozzle, 0.20 mm first layer, 0.15 mm subsequent layers, two perimeters, 10% infill and no generated supports. The named-base version of the full plate uses a 3 mm outer brim. Remove it before assembly. The full slice spans X 2.91–225.09 mm and Y 2.91–197.09 mm at extrusion centre lines, including the skirt. The printer's purge line is separate.

**Try [Vault](stl/Marine-Vault.stl) first.** Inspect the shoulder symbols, visor, underarms and the bridge between the thighs. Some relief is close to a single extrusion wide. Try a light coat of primer before committing to all three. Watch the intake and rear vent bridges on the hull. If necessary, use small painted support regions where the trial shows sagging.

### Edit the original kit in SolidCraft

The five SolidCraft 0.61 documents contain editable sketches and solid features. They include caches so they open more quickly. The coloured views here use Blender materials.

| Model | Size in mm | Notes |
|---|---|---|
| [Cold Wallet](Cold-Wallet.sc) · [STEP](Cold-Wallet.step) | 104 × 71.9 × 47 | Seven solids. The Wall parameter controls side thickness. EmblemRise sets the height of the raised Bitcoin relief. |
| [Vault](Vault.sc) | 41 tall | Dark helmet, left position |
| [Sergeant Hal](Hal.sc) | 41.28 tall | Ivory helmet, mantle and raised boot |
| [Relay](Relay.sc) | 41 tall | Orange helmet and pack extension |
| [Squad tray](Squad-Tray.sc) | 126 × 46 × 4 | BaseDiameter, RadialPlay and Floor control the three seats. |

![Exploded seven-piece carrier](renders/exploded.png)

Dry-fit the flat track backs against the hull sides with the vents towards the rear. Stand the tracks on a level surface and shim the hull 6 mm above it. Centre the prow on the slope, with the lights at the bottom. Align the roof's stripe with the prow. Test the badge positions between the hinges before gluing. Keep the mating faces free of paint.

![Three one-piece figures lifting off their display tray](renders/lift.png)

The 32 mm bases sit in 32.8 mm diameter seats on 42 mm centres. Each marine prints upright as a single piece. The [exploded armour view](renders/cutaway.png) separates Hal's design features to show where to apply each colour. The tray is a separate display stand.

### Original packaging studies

[Box mock-up](compact-box.png) · [Flat lid artwork](packaging/compact.png) · [Medium cardboard box artwork](Satoshi-Marines-Medium.png) · [Size comparison](Box-size-guide.pdf)

The concept artwork predates the models. Use the CAD renders above for actual proportions and poses. The medium artwork is for a 235 × 170 mm lid. Verify the supplier's printable area and internal depth before ordering.

[Paper prototype](Operation-Genesis.pdf) prints on A4 at actual size. Pages 1–3 form the box. The last two pages show the early scale study and proposed layout. Use the 3MF for the current bed layout. Regenerate the paper template with `sh packaging/build.sh` using Node.js, rsvg-convert, Lato, DejaVu Serif and Noto Sans.

[CAD generation and verification](cad/README.md)
