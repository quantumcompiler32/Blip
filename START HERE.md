# Blip Hackpad enclosure

Start with [the fitted assembly](CAD/Blip-Assembly.step). It contains the full-size KiCad board, the case, the two displays, the XIAO, and the controls. See the [PCB seated in the tray](Previews/PCB-in-tray.png) and the [assembled case](Previews/Assembled.png). The case is **129.25 × 144.75 × 18.31 mm** before controls and displays.

| File | Use |
| --- | --- |
| [PCB/Hackpad.kicad_pro](PCB/Hackpad.kicad_pro) | Open the project in KiCad 10. The board, schematic, display libraries, and Gerber archive are included. |
| [CAD/Blip-Assembly.step](CAD/Blip-Assembly.step) | Inspect the populated board inside the case. |
| [Print/Blip-Base.stl](Print/Blip-Base.stl) and [Print/Blip-Lid.stl](Print/Blip-Lid.stl) | Import both into the slicer in millimeters. The base is floor-down and the lid is face-down as exported. |
| [Blip-fit-BOM.csv](Blip-fit-BOM.csv) | Use the corrected 7.62 mm row spacing socket for U3. The original submission BOM is under PCB. |
| [CAD/Fit-results.txt](CAD/Fit-results.txt) | See the CAD verification results. The CAD folder also contains editable Python sources and the underlying reference models. |

## Before ordering electronics

The [PCB and BOM fit audit](BOM%20Fit%20Audit.md) identifies socket-drill and encoder-tab discrepancies to resolve before fabrication or a full parts order.

## Print the fit gauge first

Import [Blip-PCB-Fit-Gauge.stl](Print/Blip-PCB-Fit-Gauge.stl) in millimeters and print it flat using the filament and profile planned for the final case. The [open frame](Previews/PCB-Fit-Gauge.png) retains the base's outer PCB seats and edge guides. Drop the actual PCB in component-side up. It should sit flat without forcing it. The gauge checks the perimeter only. Full assembly is needed to check the lid, solder-tail clearance, screw engagement, and USB-C cable.

Bambu Studio sliced all three parts with supports off. These are estimates using the P1S 0.4 mm nozzle, the printer's standard 0.20 mm process, and Bambu PLA Basic.

| Part | Time | PLA |
| --- | --- | --- |
| PCB fit gauge | 39 min | 22.8 g |
| Base | 1 h 21 min | 62.4 g |
| Lid | 46 min | 27.4 g |

## Assemble and test the fit

1. Drop the PCB into the tray component-side up, with the character display end toward the rear and the XIAO USB-C connector toward the right. The board sits on eight side and four end seats plus two interior posts. The lid captures the board by its edges and fastens to the tray outside the PCB.
2. Install the control deck over the switches and encoder shafts with the keycaps, knobs, XIAO module and displays removed. Use four 3 × 8 mm pan-head screws intended for threading into plastic. The posts have 2.65 mm pilot bores. Check screw engagement in your print before tightening.
3. Reinstall the XIAO and both displays, then the caps and knobs. The graphical display sits above the deck on its socket with its connector passing through a slot. The Newhaven uses a full-width opening. The right-side USB-C opening lines up with the XIAO, so plug the cable in from that side.
4. Before committing to the final print, check that your board drops in flat, your cable plugs in fully, both screens seat squarely, and all keys and encoder push switches travel freely. Use the same cap, knob, cable and header parts you plan to install.

## What was verified in CAD

- The original KiCad board fits at 1:1 with **0.35 mm nominal clearance per side** at the edge guides and **0.18 mm vertical capture gap**. The modeled PCB is **115.25 × 130.75 × 1.51 mm**.
- The case parts and electronics were checked for volumetric interference. The CAD checks include the solder-tail zone, four screw axes, a **13.8 × 11.0 mm USB-C plug body**, **18.1 mm** nominal 1u keycaps at **4 mm** of travel, and **18 mm** knob envelopes at **1.5 mm** of press travel.
- The source board comes from `quantumcompiler32/Blip_hackpad` at `b6f9585a86c223af7a5c8ea43d9d5d660c5c4f81`. Its board file is byte-identical to the source. The older `Hackpad - Moksh` project is the migration baseline.
- The existing Newhaven and DisplayModule component STEP files and Seeed's official XIAO STEP are positioned against the KiCad footprints. Switches, encoders, caps, knobs, sockets and cable use dimensional envelopes. Installed stack height, connector engagement and print shrinkage remain physical checks.
- U3 needs a **7.62 mm** row pitch. The original BOM's Mill-Max `110-44-628-41-001000` has a **15.24 mm** pitch. The package BOM specifies `110-44-328-41-001000`. [Mill-Max catalog](https://www.mill-max.com/sites/default/files/external/catalog/2020-08/088M-145M.pdf#page=3) · [DigiKey listing](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/110-44-328-41-001000/947062)

The topology check flagged internal intersections in some imported electronics models. The two case STEP parts passed topology checks, and both print meshes are watertight.
