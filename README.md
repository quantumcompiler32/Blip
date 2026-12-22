# Blip

Blip is a custom macropad I am designing for macOS. It combines a 4-row by
3-column mechanical-key matrix, two rotary encoders, a XIAO ESP32-S3, and two
displays. The goal is to make a small physical control surface that can trigger
useful actions and show status without feeling like a tiny touchscreen.

## Features

- 12-key (3x4) mechanical switch matrix
- 1N4148 diode matrix for anti-ghosting
- Seeed Studio XIAO ESP32-S3 controller for native USB HID
- MCP23017 I2C GPIO expander for additional IO
- Newhaven 20x4 character OLED display
- Two rotary encoders with push switches
- USB-C-only power through the removable XIAO module
- A removable MCP23017 GPIO expander and removable display connections

## Bill of materials

The full, quoted CSV is in [`BOM/Hackpad_final_BOM.csv`](./BOM/Hackpad_final_BOM.csv).
It matches the current PCB: 12 keys, 12 diodes, two encoders, two 4.7 kΩ
pull-ups, one 100 nF capacitor, the XIAO ESP32-S3, the MCP23017, and both
display modules. The removable socket and header parts are listed separately
because they are assembly parts rather than separate KiCad footprints.

The current component total is **$97.95 USD** using the listed prices. That
number does not include PCB fabrication, an enclosure, keycaps, encoder knobs,
or mounting hardware. Prices are planning numbers, not a final purchase quote.

## Repository Structure

```text
Blip_hackpad/
├── BOM/                Bill of materials
├── Images/             Schematic and PCB reference images
├── PCB/                KiCad design files and manufacturing outputs
├── docs/               Architecture, specifications, and validation evidence
├── src/
│   ├── blip-agent/     Background host event pipeline
│   ├── control-center/ Minimal diagnostic view
│   ├── firmware/       Complete PlatformIO project
│   ├── shared/         Device-event and semantic-state contracts
│   └── simulator/      Virtual Blip Device and scenario CLI
└── test/               Foundation acceptance tests
```

## Hardware submission status

The KiCad project in `PCB/` is the hardware source of truth. Automated ERC,
DRC, schematic-parity, source-policy, and BOM checks are recorded in
`docs/hardware/`. The Hardware Validation Gate is not a manufacturing approval:
I still need to inspect the current STEP export, confirm connector and encoder
clearances with the real parts, review USB-C access, and sign the final
manufacturing checklist in [`docs/hardware/hardware-change-guide.md`](./docs/hardware/hardware-change-guide.md).
The complete repository-versus-Macondo checklist is in
[`docs/hardware/macondo-submission-checklist.md`](./docs/hardware/macondo-submission-checklist.md).

To rerun the repository checks:

```sh
sh scripts/verify-hardware-source-of-truth.sh
sh scripts/verify-minimal-pcb-corrections.sh
sh scripts/verify-bom-against-pcb.sh
sh scripts/verify-hardware-validation-gate.sh
```

## Simulator tracer scenario

Node.js 22.6 or newer can run the Foundation tracer without installing
dependencies:

```sh
npm test
npm run --silent scenario
npm run --silent scenario:view > /tmp/blip-control-center-diagnostic.html
```

The scenario command emits machine-readable JSON. The HTML command renders the
same Agent observation as a minimal Control Center diagnostic view. Both outputs
label the device as virtual, and the scenario never executes a host action.


## Design images

![Full assembly](Images/Assembled.png)

![PCB in tray](Images/PCB-in-tray.png)

![PCB layout](Images/PCBFront.png)

![PCB schematic](Images/PCBSchematic.png)

## Current bill of materials (preliminary)

[BOM.csv](BOM.csv)

| Part | Qty | Unit price (USD) | Line total (USD) | Link |
|---|---:|---:|---:|---|
| Seeed Studio XIAO ESP32-S3 (113991114) | 1 | 7.49 | 7.49 | [Part](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/113991114/19285530) |
| XIAO 7-position female socket header (SSW-107-01-T-S) | 2 | 0.96 | 1.92 | [Part](https://www.digikey.com/en/products/detail/samtec-inc/SSW-107-01-T-S/1112298) |
| XIAO 7-position male header (TSW-107-07-T-S) | 2 | 0.57 | 1.14 | [Part](https://www.digikey.com/en/products/detail/samtec-inc/TSW-107-07-T-S/1101617) |
| Newhaven 20x4 Character OLED Display (NHD-0420CW-AB3) | 1 | 36.27 | 36.27 | [Part](https://www.digikey.com/en/products/detail/newhaven-display-intl/NHD-0420CW-AB3/5022951) |
| Newhaven 20-position female socket header (SSW-120-01-T-S) | 1 | 2.51 | 2.51 | [Part](https://www.digikey.com/en/products/detail/samtec-inc/SSW-120-01-T-S/1112285) |
| Samtec TSW-150-07-T-S 50-position header strip | 1 | 2.09 | 2.09 | [Part](https://www.digikey.com/en/products/detail/samtec-inc/TSW-150-07-T-S/1101574) |
| 0.96-inch 128x64 I2C OLED Module (DM-OLED096-636) | 1 | 4.90 | 4.90 | [Part](https://www.displaymodule.com/products/0-96-inch-oled-graphic-display-128x64-with-i2c) |
| Graphical OLED 4-position female socket header (SSW-104-01-T-S) | 1 | 0.61 | 0.61 | [Part](https://www.digikey.com/en/products/detail/samtec-inc/SSW-104-01-T-S/1112301) |
| Graphical OLED 4-position male header (TSW-104-07-T-S) | 1 | 0.16 | 0.16 | [Part](https://www.digikey.com/en/products/detail/samtec-inc/TSW-104-07-T-S/1101620) |
| MCP23017 16-bit I2C GPIO expander (MCP23017-E/SP) | 1 | 1.69 | 1.69 | [Part](https://www.digikey.com/en/products/detail/microchip-technology/MCP23017-E-SP/894272) |
| 28-pin 0.3-inch DIP socket (110-44-328-41-001000) | 1 | 2.80 | 2.80 | [Part](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/110-44-328-41-001000/947062) |
| Alps Alpine EC11E rotary encoder with push switch (EC11E09244AQ) | 2 | 5.30 | 10.60 | [Part](https://www.digikey.com/en/products/detail/alps-alpine/EC11E09244AQ/21721552) |
| Cherry MX PCB-mount mechanical keyswitch (MX2A-E1NW) | 12 | 1.271 | 15.252 | [Part](https://www.digikey.com/en/products/detail/cherry-americas-llc/MX2A-E1NW/21738396) |
| 1N4148 through-hole switching diode (1N4148) | 12 | 0.06 | 0.72 | [Part](https://www.digikey.com/en/products/detail/onsemi/1N4148/458603) |
| 4.7 kOhm 1% 0805 resistor (RC0805FR-074K7L) | 2 | 0.10 | 0.20 | [Part](https://www.digikey.com/en/products/detail/yageo/RC0805FR-074K7L/727929) |
| 100 nF 50 V X7R 0805 ceramic capacitor (CC0805KRX7R9BB104) | 1 | 0.18 | 0.18 | [Part](https://www.digikey.com/en/products/detail/yageo/CC0805KRX7R9BB104/302874) |
| DigiKey estimated FedEx Ground shipping | 1 | 8.49 | 8.49 |  |
| DigiKey estimated import tariff | 1 | 12.31 | 12.31 |  |
| 12-pack clear MX keycaps (if not already owned) | 1 | 6.95 | 6.95 | [Part](https://www.adafruit.com/product/5068) |
| 20 mm rotary knobs (if not already owned) | 2 | 2.95 | 5.90 | [Part](https://www.adafruit.com/product/5527) |
| Total |  |  | 122.182 |  |

Pending costs: PCB fabrication, enclosure/mounting hardware, additional shipping and tax.
