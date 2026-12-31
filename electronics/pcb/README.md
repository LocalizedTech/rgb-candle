# RGB Candle PCB (KiCad 10)

A carrier PCB that replaces the perfboard from [`../layout.png`](../layout.png). Same circuit, same firmware. Two variants, generated from one script:

- `rgb-candle`: base board.
- `rgb-candle-qi`: same board plus an input for a 5 V Qi receiver module.

<table>
  <tr>
    <td width="33.3%"><img src="renders/rgb-candle-top.png" alt="Board, top" width="100%"></td>
    <td width="33.3%"><img src="renders/assembly.png" alt="Assembly" width="100%"></td>
    <td width="33.3%"><img src="renders/rgb-candle-qi-in-base.png" alt="Qi variant in the printed base" width="100%"></td>
  </tr>
</table>

## Numbers

| | Perfboard | PCB |
|---|---|---|
| Size | 7×9 holes (~18×23 mm) | 18.5×24 mm, 2 layers |
| Hand-soldered traces / wires | 9 + 2 battery wires | 0 |
| Minimum radial clearance in `base.stl` (Ø39 mm cavity, LED on axis) | 0.4 mm (LED position of the perfboard layout) | 2.6 mm |
| Battery plugged in reversed | kills the XIAO charger | blocked by Q1 |
| Ground paths to the XIAO | 1 | 2 |

The clearance is computed by `gen_pcb.py` from geometry measured in the STL; the script fails if it drops below 1 mm.

## Circuit

- Common-anode RGB LED (OSTAMA51A5A): anode on 3V3, cathodes sunk by the PWM pins (inverted in firmware).
- D0 (P0.02) → 180 Ω → green; D1 (P0.03) → 150 Ω → blue; D7 (P1.12) → 330 Ω → red.
- J2 (JST-PH) → Q1 (AO3401A P-MOSFET, reverse-polarity protection, conducts in both directions) → the BAT+ pad under the XIAO.
- Ground reaches the XIAO twice: the GND pin and the BAT− pad.
- J1 pin order, from the USB end: B, G, A (anode), R. The LED sits on the enclosure axis.
- Qi variant: 5 V receiver module on the `Qi +/−` pads → D1 (B5819W Schottky) → the XIAO 5V pin. The XIAO's own charger charges the cell; D1 stops USB from back-feeding the receiver.

## Fit in the printed base (measured from `cad/base.stl` and `cad/flame.stl`)

- Cup: Ø42 × 25.4 mm outside, Ø39 mm inside, 1.6 mm floor.
- Four L-shaped posts, 6.9 mm tall, leave a 27.1 mm wide channel.
- Battery: Akyga AKY0384, LP601730, 3.7 V 250 mAh, 6 × 17 × 30 mm. It lies lengthwise under the board in that channel.
- Vertical stack: floor 1.6 + battery 6.0 + XIAO 4.3 + PCB 1.6 = 13.5 mm; 14.3 mm with a 0.8 mm Qi coil. The JST reaches 20.3 mm of the 25.4 mm available.
- Qi coil: at most Ø31 mm to fit between the posts, flat on the floor under the battery, with ferrite between coil and battery.
- Charging: the XIAO charger delivers 50 mA by default (0.2 C for 250 mAh, about 5 h) or 100 mA (0.4 C).

## Assembly (order matters)

1. Solder R1–R3, Q1, J1 (LED socket), J2 (and D1 on the Qi variant) on the side with the `USB` silkscreen.
2. Trim the J1 pins flush on the back; they end up under the XIAO. Cover them with Kapton tape.
3. Place the XIAO on the back, components facing out, USB towards the marked edge. Solder through the 14 edge holes.
4. Fill the two small holes next to R1 (`150`) with solder: they connect to the BAT+/BAT− pads under the XIAO.
5. Qi: solder the module wires to the `+` and `−` pads.

## Not verified on hardware

- **BAT pad positions** come from Seeed's official `XIAO-nRF52840-SMD` footprint. Print the board 1:1 and check against your module.
- **Battery connector and polarity**: JST-PH has no standard polarity. `+` is J2 pin 1. Q1 protects against reversal, but check before plugging in.
- **Qi module**: no ready-made receiver with a coil ≤ Ø31 mm was found at EU sellers (smallest: 41×29 mm), so the Qi variant has no matching receiver yet. See [BOM.md](BOM.md).
- **3D models** of the XIAO, LED, battery and coil are simplified (boxes and cylinders), for clearance checks only.

## Files

- `gen_sch.py` (netlist, single source of truth), `gen_3d.py` (3D models), `gen_pcb.py` (boards + fit check).
- `fab/<variant>/`: gerbers + drill (zip), BOM, placement, schematic PDF.
- [BOM.md](BOM.md): full bill of materials with EU suppliers and prices.
- `renders/`: renders. `*-preview.kicad_pcb` are the boards with the cut-away enclosure, for 3D viewing only.

Regenerate everything (macOS path of KiCad's bundled Python):

```bash
python3 gen_sch.py && python3 gen_3d.py && /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_pcb.py
```

Checks, both variants: ERC 0, DRC 0 errors, 0 unconnected, 0 schematic parity issues. Two warnings remain: the J2 silkscreen overhangs the board edge, because the connector overhangs on purpose.
