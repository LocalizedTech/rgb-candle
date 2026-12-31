# RGB Candle

An RGB candle running ESPHome over Thread.

<table>
  <tr>
    <td width="33.3%"><img src="images/1.jpg" alt="Candle" width="100%"></td>
    <td width="33.3%"><img src="images/2.jpg" alt="Christmas Star" width="100%"></td>
    <td width="33.3%"><img src="images/3.jpg" alt="Christmas Tree" width="100%"></td>
  </tr>
</table>

## Features

* **Home Assistant** - Fully compatible with Home Assistant, like any other ESPHome device
* **Swappable Tops** - Print any model to use as the top of the candle.
* **Various Effects** - Candle flickering, Christmas mode (blinking red, green and blue).
* **Battery Life** - 20-50 hours from initial measurements, depending on brightness and color. More accurate measurements coming soon.

## Bill of Materials
* XIAO nRF52840
* OSTAMA51A5A (RGB LED)
  * I've also used the following ones which work well
  * OSTBEA5MC2B
  * OSTAPA57E1A
* JST-PH connector
  * I used this since it has a small footprint, which is needed to fit in the enclosure
* 2.54mm machined-pin female header
  * For connecting the LED if you want to swap it easily. Otherwise you can just solder it directly to the board.
* Resistors
  * I used 150, 180, 330 Ohm, but depends on which LED you select
* White PETG
  * Other materials probably work equally well, but haven't tested it

## PCB

A KiCad carrier PCB that replaces the perfboard, with an optional Qi charging variant, is in [`electronics/pcb`](electronics/pcb).

<img src="electronics/pcb/renders/rgb-candle-qi-in-base.png" alt="PCB in the printed base" width="50%">
