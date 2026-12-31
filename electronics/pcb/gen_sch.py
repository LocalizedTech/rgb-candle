#!/usr/bin/env python3
"""Generate rgb-candle.kicad_sch (+ project lib symbol, lib tables, .kicad_pro). Plain python3.
Connectivity is by global labels placed on pin ends. UUIDs are deterministic and shared with gen_pcb.py."""
import os, re, uuid, json

HERE = os.path.dirname(os.path.abspath(__file__))
SYM = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
uid = lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL, "rgb-candle/" + s))

def block(text, start):                      # balanced s-expression starting at index
    d = 0
    for i in range(start, len(text)):
        d += text[i] == "("; d -= text[i] == ")"
        if d == 0: return text[start:i + 1]

def libsym(lib, name):
    t = open(SYM + lib + ".kicad_sym").read()
    b = block(t, t.index(f'(symbol "{name}"'))
    assert "(extends" not in b
    return b.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)

def pins(b):                                 # {number: (x, y)} in symbol coords
    out = {}
    for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)', b):
        num = re.search(r'\(number "([^"]+)"', b[m.start():]).group(1)
        out[num] = (float(m.group(1)), float(m.group(2)))
    return out

def pin(num, name, x, y, ang):
    return (f'(pin passive line (at {x} {y} {ang}) (length 2.54) (name "{name}" (effects (font (size 1.27 1.27))))'
            f' (number "{num}" (effects (font (size 1.27 1.27)))))')

left = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]
right = [(14, "VBUS"), (13, "GND"), (12, "3V3"), (11, "D10"), (10, "D9"), (9, "D8"), (8, "D7")]
xp = [pin(i + 1, n, -12.7, 7.62 - 2.54 * i, 0) for i, n in enumerate(left)]
xp += [pin(n, s, 12.7, 7.62 - 2.54 * i, 180) for i, (n, s) in enumerate(right)]
xp += [pin(19, "VBAT", -2.54, -12.7, 90), pin(20, "BAT_GND", 2.54, -12.7, 90)]
prop = lambda k, v, y, hide="": f'(property "{k}" "{v}" (at 0 {y} 0) (effects (font (size 1.27 1.27)){hide}))'
XIAO = ('(symbol "rgb-candle:XIAO_nRF52840" (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
        + prop("Reference", "U", 12.7) + prop("Value", "XIAO_nRF52840", -15.24)
        + prop("Footprint", "rgb-candle:XIAO_nRF52840_Flush_Back", 0, " (hide yes)")
        + prop("Datasheet", "https://wiki.seeedstudio.com/XIAO_BLE/", 0, " (hide yes)")
        + prop("Description", "Seeed XIAO nRF52840, flush mounted on back, BAT pads through holes", 0, " (hide yes)")
        + '\n(symbol "XIAO_nRF52840_0_1" (rectangle (start -10.16 10.16) (end 10.16 -10.16)'
          ' (stroke (width 0.254) (type default)) (fill (type background))))\n'
        + '(symbol "XIAO_nRF52840_1_1"\n' + "\n".join(xp) + '))')
open(os.path.join(HERE, "rgb-candle.kicad_sym"), "w").write(
    '(kicad_symbol_lib (version 20241209) (generator "gen_sch")\n'
    + XIAO.replace('"rgb-candle:XIAO_nRF52840"', '"XIAO_nRF52840"', 1) + "\n)\n")

LIBS = {"rgb-candle:XIAO_nRF52840": XIAO, "Device:R": libsym("Device", "R"),
        "Connector_Generic:Conn_01x04": libsym("Connector_Generic", "Conn_01x04"),
        "Connector_Generic:Conn_01x02": libsym("Connector_Generic", "Conn_01x02"),
        "Transistor_FET:TP0610T": libsym("Transistor_FET", "TP0610T"),     # generic SOT-23 P-FET, 1=G 2=S 3=D
        "Device:D_Schottky": libsym("Device", "D_Schottky"), "Connector:TestPoint": libsym("Connector", "TestPoint")}
R = "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"

def parts(qi=False):
    """ref: (lib_id, value, footprint, x, y, {pin: net}) -- single source of truth, used by gen_pcb.py too"""
    u1 = {"1": "PWM_G", "2": "PWM_B", "8": "PWM_R", "12": "+3V3", "13": "GND", "19": "VBAT", "20": "GND"}
    p = {
     "U1": ("rgb-candle:XIAO_nRF52840", "XIAO nRF52840", "rgb-candle:XIAO_nRF52840_Flush_Back", 101.6, 101.6, u1),
     "R1": ("Device:R", "150R", R, 149.86, 88.9, {"1": "LED_B", "2": "PWM_B"}),
     "R2": ("Device:R", "180R", R, 165.1, 88.9, {"1": "LED_G", "2": "PWM_G"}),
     "R3": ("Device:R", "330R", R, 180.34, 88.9, {"1": "PWM_R", "2": "LED_R"}),
     "J1": ("Connector_Generic:Conn_01x04", "RGB LED (B G A R)", "Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical",
            165.1, 116.84, {"1": "LED_B", "2": "LED_G", "3": "+3V3", "4": "LED_R"}),
     "J2": ("Connector_Generic:Conn_01x02", "LiPo", "Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal",
            165.1, 139.7, {"1": "BAT_IN", "2": "GND"}),
     # reverse-polarity protection: P-FET in the battery + line, conducts both ways (discharge and charge)
     "Q1": ("Transistor_FET:TP0610T", "AO3401A", "Package_TO_SOT_SMD:SOT-23", 195.58, 139.7,
            {"1": "GND", "2": "VBAT", "3": "BAT_IN"}),
    }
    if qi:  # 5 V from a Qi receiver module -> Schottky -> XIAO 5V pin (its own charger IC charges the cell)
        u1["14"] = "VBUS"
        p["D1"] = ("Device:D_Schottky", "B5819W", "Diode_SMD:D_SOD-123", 149.86, 60.96, {"1": "VBUS", "2": "QI_5V"})
        p["TP1"] = ("Connector:TestPoint", "Qi 5V", "rgb-candle:WirePad_1.8x2.4", 165.1, 60.96, {"1": "QI_5V"})
        p["TP2"] = ("Connector:TestPoint", "Qi GND", "rgb-candle:WirePad_1.8x2.4", 180.34, 60.96, {"1": "GND"})
    return p

ROOT = uid("root")
def build(name, qi):
    body = []
    for ref, (lib, val, fp, x, y, nets) in parts(qi).items():
        pp = pins(LIBS[lib])
        body.append(f'(symbol (lib_id "{lib}") (at {x} {y} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid(ref)}")\n'
                    f' (property "Reference" "{ref}" (at {x} {y - 17.78 if ref == "U1" else y - 7.62} 0) (effects (font (size 1.27 1.27))))\n'
                    f' (property "Value" "{val}" (at {x} {y + 17.78 if ref == "U1" else y + 7.62} 0) (effects (font (size 1.27 1.27))))\n'
                    f' (property "Footprint" "{fp}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
                    + "".join(f' (pin "{n}" (uuid "{uid(ref + n)}"))\n' for n in pp)
                    + f' (instances (project "{name}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
        for n, (px, py) in pp.items():
            ex, ey = round(x + px, 2), round(y - py, 2)
            if n in nets:
                body.append(f'(global_label "{nets[n]}" (shape passive) (at {ex} {ey} 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{uid(ref + n + "l")}"))')
            else:
                body.append(f'(no_connect (at {ex} {ey}) (uuid "{uid(ref + n + "nc")}"))')
    notes = ("RGB candle carrier for XIAO nRF52840 (github.com/LocalizedTech/rgb-candle)\\n"
             "LED = common anode (OSTAMA51A5A), anode on 3V3, cathodes sunk by PWM pins (inverted in firmware).\\n"
             "D0=P0.02 green 180R, D1=P0.03 blue 150R, D7=P1.12 red 330R.\\n"
             "Q1 = reverse battery protection. GND reaches the XIAO twice: pin 13 and BAT- pad 20."
             + ("\\nQi: 5 V receiver module on TP1/TP2, D1 stops USB back-feeding the receiver." if qi else ""))
    body.append(f'(text "{notes}" (at 76.2 45.72 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid("notes")}"))')
    open(os.path.join(HERE, name + ".kicad_sch"), "w").write(
        f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{ROOT}") (paper "A4")\n'
        f'(title_block (title "RGB Candle carrier{" + Qi" if qi else ""}") (rev "2"))\n'
        '(lib_symbols\n' + "\n".join(LIBS.values()) + '\n)\n' + "\n".join(body)
        + '\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n')
    pro = os.path.join(HERE, name + ".kicad_pro")
    if not os.path.exists(pro):
        json.dump({"meta": {"filename": name + ".kicad_pro", "version": 3}}, open(pro, "w"), indent=2)

VARIANTS = {"rgb-candle": False, "rgb-candle-qi": True}
if __name__ == "__main__":
    for name, qi in VARIANTS.items(): build(name, qi)
    for kind, uri in (("sym", "rgb-candle.kicad_sym"), ("fp", "rgb-candle.pretty")):
        open(os.path.join(HERE, f"{kind}-lib-table"), "w").write(
            f'({kind}_lib_table\n  (version 7)\n  (lib (name "rgb-candle")(type "KiCad")(uri "${{KIPRJMOD}}/{uri}")(options "")(descr ""))\n)\n')
    print("sch ok")
