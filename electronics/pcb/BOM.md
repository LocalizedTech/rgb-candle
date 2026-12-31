# Bill of materials with EU prices

Prices seen on 2026-12-31, **excluding VAT**, quantity 1, shipping not included. Currencies are kept as quoted (no conversion). "Checked" says how the price was read: *page* = read on the live product page, *report* = read from the product page by an automated search and not re-checked, *calc* = computed from a VAT-inclusive price.

## One candle, base board

| Ref | Part | Supplier | Supplier no. | Price | In stock | Checked |
|---|---|---|---|---|---|---|
| U1 | Seeed XIAO nRF52840 (102010448) | [Botland](https://botland.store/arduino-compatible-boards-other/21259-seeed-xiao-ble-nrf52840-arduino-micropython-bluetooth-50-with-built-in-antenna-seeedstudio-102010448.html) | SEE-21259 | 8.32 EUR | yes | page |
| LED | OptoSupply OSTAMA51A5A, 5 mm RGB, common anode | [TME](https://www.tme.eu/ro/details/ostama51a5a/led-uri-tht-rotunde/optosupply/) | OSTAMA51A5A | 6.536 RON (5.447 at 10+) | yes, 2948 | page |
| BT1 | Akyga AKY0384, LP601730, 3.7 V 250 mAh, 30×17×6 mm | [TME](https://www.tme.eu/ro/details/aky-lp601730/acumulatori/akyga-battery/aky0384/) | AKY-LP601730 | 17.55 RON (15.78 at 5+) | yes, 662 | page |
| J2 | Battery lead: JST SYR pigtail, 150 mm (mates with the battery's JST SYP plug) | [TME](https://www.tme.eu/ro/katalog/?queryPhrase=JST-SYP-2P-LIPO) | JST-SYP-2P-LIPO | 1.921 RON | yes, 2436 | page |
| Q1 | AO3401A P-MOSFET, SOT-23 | [TME](https://www.tme.eu/ro/katalog/?queryPhrase=AO3401A) | AO3401A | 1.573 RON | yes, 34539 | page |
| R1 | 150 Ω 0805 1% (Yageo RC0805FR-07150RL) | [Reichelt](https://www.reichelt.com/de/en/smd-chip-resistor-type-0805-150-ohm-smd-0805-150-p32876.html) | SMD-0805 150 | 0.025 EUR | yes | report, calc |
| R2 | 180 Ω 0805 1% (Yageo RC0805FR-07180RL) | [Reichelt](https://www.reichelt.com/de/en/smd-chip-resistor-type-0805-180-ohm-smd-0805-180-p32877.html) | SMD-0805 180 | 0.025 EUR | yes | report, calc |
| R3 | 330 Ω 0805 1% (Yageo RC0805FR-07330RL) | [Reichelt](https://reichelt.com/de/en/smd-chip-resistor-type-0805-330-ohm-smd-0805-330-p32880.html) | SMD-0805 330 | 0.025 EUR | yes | report, calc |
| J1 | Precision socket strip, 1×4, 2.54 mm (W+P 256-004-1-50-00) | [Reichelt](https://www.reichelt.com/de/en/shop/product/precision_socket_ic_strip_straight_rm_2_54_4-pin-330908) | 330908 | 0.38 EUR | yes | report, calc |
| PCB | 18.5×24 mm, 2 layers, 1.6 mm | [AISLER](https://aisler.net/en/products/boards) | upload `fab/rgb-candle/*-gerbers.zip` | from 14.20 EUR for 3 boards | made to order | page ("from" price, not a quote for this board) |

**Total for one candle: 27.58 RON + 8.78 EUR parts, plus 4.73 EUR for one of the three boards.**

## Extra for the Qi variant

| Ref | Part | Supplier | Supplier no. | Price | In stock | Checked |
|---|---|---|---|---|---|---|
| D1 | 1N5819HW-7-F Schottky, SOD-123, 40 V 1 A (replaces B5819W) | [TME](https://www.tme.eu/ro/details/1n5819hw-7-f/diode-schottky-smd/diodes-incorporated/) | 1N5819HW-7-F | 1.552 RON (0.684 at 10+) | yes, 11 | page |
| — | Qi receiver, 5 V out, coil ≤ Ø31 mm | **none found** | | | | |

No ready-made Qi receiver with a coil that fits the Ø39 mm cup turned up at EU sellers. The smallest ones found have a 41×29 mm coil (LaskaKit LA122074, 122.30 CZK; Adafruit 1901 at BerryBase, 19.50 EUR incl. VAT), which needs about 50 mm of clear diameter. Fitting Qi into this base means either a custom receiver (for example a Ø19 mm Würth 760308101214 coil with a BQ51013B receiver IC, untested) or a wider printed base.

## Notes

- **Battery connector.** The battery ships with a JST SYP-02T-1 plug (2.5 mm, the red "BEC/RCY" type), not JST-PH. The simplest build solders the mating pigtail into the J2 holes, as in the original build. To use the JST-PH header instead (JST S2B-PH-K-S, TME, 1.011 RON, in stock), the battery plug has to be replaced. Wire gauge of the pigtail vs. the 0.75 mm J2 holes is not checked.
- **XIAO availability.** TME (53.96 RON) and Farnell (8.78 EUR) list it with no stock and 14–16 weeks lead time. Botland sells to businesses with a verified VAT ID only.
- **J1 socket.** The Reichelt page says "precision" and gold-plated but does not say "turned pin"; check the datasheet before ordering.
- **Reichelt prices** are shown with 19% German VAT (0.03 EUR per resistor, 0.45 EUR for the socket); the net figures above are those divided by 1.19.
- **Shipping** dominates a one-off order across three shops: Botland shows delivery from 8.07 EUR; Reichelt and TME shipping to Romania were not checked. Q1 and the PH header are also stocked at Reichelt, and TME lists the resistors without stock.
- **Minimums.** No minimum quantity on any line above. AISLER sells boards in multiples of 3.
