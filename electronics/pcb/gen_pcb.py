#!/usr/bin/env python3
"""Generate the rgb-candle carrier PCBs (plain + Qi variant, plus 3D preview boards with the printed enclosure).
Run gen_sch.py and gen_3d.py first, then with KiCad's bundled python:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_pcb.py
Coordinates: mm, component side (F) view, USB edge at y=0. The XIAO sits flush on the back (B),
so its pinout appears mirrored vs the Seeed top-view drawing."""
import math, os, pcbnew
from pcbnew import VECTOR2I, FromMM
from gen_sch import uid, parts, VARIANTS

HERE = os.path.dirname(os.path.abspath(__file__))
KLIB = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"
ROW = [2.93 + 2.54 * i for i in range(7)]          # XIAO pin rows
XL, XR = 1.27, 16.51                               # pin columns (F view)
VBAT, BGND = (13.335, 10.24), (13.335, 8.33)       # XIAO underside battery pads (F view)
W, H, M, RAD = 17.78, 24.0, 0.36, 1.5              # XIAO width, board length, side margin, corner radius
XJ = 8.89                                          # LED socket column = board centre line
LED = (XJ, ROW[3] + 3.81)                          # LED axis = enclosure axis
JX = 12.75                                         # JST pin 1
CAVITY_R = 19.5                                    # base.stl inner radius (measured from the STL)

# ---- project footprints
names = ["D0","D1","D2","D3","D4","D5","D6","D7","D8","D9","D10","3V3","GND","VBUS"]
pads = [(i + 1, XR, ROW[i]) for i in range(7)] + [(14 - i, XL, ROW[i]) for i in range(7)]
mod = ['(footprint "XIAO_nRF52840_Flush_Back" (version 20240108) (generator "gen_pcb") (layer "F.Cu")',
       ' (descr "Seeed XIAO nRF52840 soldered flush on the back side; BAT pads soldered through holes 19/20")',
       ' (attr through_hole)',
       ' (property "Reference" "REF**" (at 8.89 -1 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))',
       ' (property "Value" "XIAO_nRF52840" (at 8.89 1 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
       f' (fp_rect (start 0 0) (end {W} 20.95) (stroke (width 0.1) (type default)) (fill none) (layer "B.Fab"))',
       ]  # no B.CrtYd on purpose: J1 pins sit under the XIAO (as in the original build); trim them flush
for n, x, y in pads:
    mod.append(f' (pad "{n}" thru_hole circle (at {x} {y:.2f}) (size 1.8 1.8) (drill 1.0) (layers "*.Cu" "*.Mask"))')
for n, (x, y) in ((19, VBAT), (20, BGND)):
    mod.append(f' (pad "{n}" thru_hole circle (at {x} {y}) (size 1.4 1.4) (drill 0.8) (layers "*.Cu" "*.Mask"))')
mod.append(' (model "${KIPRJMOD}/3d/xiao.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)')
open(os.path.join(HERE, "rgb-candle.pretty", "XIAO_nRF52840_Flush_Back.kicad_mod"), "w").write("\n".join(mod))
open(os.path.join(HERE, "rgb-candle.pretty", "WirePad_1.8x2.4.kicad_mod"), "w").write(
    '(footprint "WirePad_1.8x2.4" (version 20240108) (generator "gen_pcb") (layer "F.Cu")\n (descr "SMD pad for soldering a wire")\n (attr smd exclude_from_pos_files)\n'
    ' (property "Reference" "REF**" (at 0 -2 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    ' (property "Value" "WirePad" (at 0 2 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    ' (pad "1" smd roundrect (at 0 0) (size 1.8 2.4) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.15))\n)')

def model(fp, name, z=0.0):
    m = pcbnew.FP_3DMODEL(); m.m_Filename = "${KIPRJMOD}/3d/" + name; m.m_Offset = pcbnew.VECTOR3D(0, 0, z)
    fp.Models().push_back(m)

def build(name, qi, preview=False):
    board = pcbnew.BOARD(); PARTS = parts(qi); nets = {}
    P = lambda x, y: VECTOR2I(FromMM(x), FromMM(y))
    def net(n):
        if n not in nets:
            nets[n] = pcbnew.NETINFO_ITEM(board, n); board.Add(nets[n])
        return nets[n]

    def place(ref, x, y, rot=0):
        lib, fpname = PARTS[ref][2].split(":")
        own = lib == "rgb-candle"
        fp = pcbnew.FootprintLoad(os.path.join(HERE, lib + ".pretty") if own else KLIB + lib + ".pretty", fpname)
        fp.SetReference(ref); fp.SetValue(PARTS[ref][1])
        fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
        fp.SetFPID(pcbnew.LIB_ID(lib, fpname)); fp.SetPath(pcbnew.KIID_PATH("/" + uid(ref)))   # link to schematic symbol
        board.Add(fp)
        for p in fp.Pads():
            n = PARTS[ref][5].get(p.GetNumber())
            if not n and ref == "U1":                        # name KiCad gives to no-connect pins
                n = f"unconnected-(U1-{names[int(p.GetNumber()) - 1]}-Pad{p.GetNumber()})"
            if n: p.SetNet(net(n))
        fp.Reference().SetLayer(pcbnew.F_Fab); fp.Value().SetVisible(False)   # tiny board: refs live on Fab
        return fp

    def route(netname, pts, w=0.4, layer=pcbnew.F_Cu):
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board); t.SetStart(P(*a)); t.SetEnd(P(*b))
            t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(net(netname)); board.Add(t)

    def text(s, x, y, size=0.8, layer=pcbnew.F_SilkS):
        t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(P(x, y))
        t.SetLayer(layer); t.SetTextSize(P(size, size)); t.SetTextThickness(FromMM(size * 0.15))
        if layer == pcbnew.B_SilkS: t.SetMirrored(True)
        board.Add(t)

    place("U1", 0, 0)
    # rot 90 puts pad 1 at the bottom (LED side), pad 2 at the top (MCU side)
    place("R1", 11.2, 6.8, 90); place("R2", XJ, 6.8, 90); place("R3", 4.6, ROW[6], 0)
    j1 = place("J1", XJ, ROW[3]); model(j1, "led.wrl")
    place("J2", JX, 22.6)
    q1 = place("Q1", 13.3, 14.5, 270)                # rot 270: S top-left, G top-right, D bottom
    qp = {p.GetNumber(): pcbnew.ToMM(p.GetPosition()) for p in q1.Pads()}
    assert qp["3"][1] > 14.5 and qp["1"][0] > 13.3 > qp["2"][0], qp

    # signals on F.Cu
    route("PWM_G", [(XR, ROW[0]), (XJ + 0.53, ROW[0]), (XJ, ROW[0] + 0.53), (XJ, 5.8)])
    route("LED_G", [(XJ, 7.8), (7.2, 9.49), (7.2, 11.4), (XJ, ROW[4])])
    route("PWM_B", [(XR, ROW[1]), (11.2, ROW[1]), (11.2, 5.8)])
    route("LED_B", [(11.2, 7.8), (11.2, 8.9), (9.55, ROW[3]), (XJ, ROW[3])])
    route("+3V3",  [(XL, ROW[2]), (3.0, ROW[2]), (3.0, 12.5), (6.13, ROW[5]), (XJ, ROW[5])], 0.6)
    route("PWM_R", [(XL, ROW[6]), (3.6, ROW[6])])
    route("LED_R", [(5.6, ROW[6]), (XJ, ROW[6])])
    # battery: JST+ -> Q1 drain, Q1 source -> XIAO BAT+ hole, gate to GND
    route("VBAT",   [VBAT, (13.335, 11.5), (qp["2"][0], 12.485), qp["2"]], 0.6)
    route("BAT_IN", [qp["3"], (13.3, 20.8), (JX, 21.35), (JX, 22.6)], 0.6)
    route("GND",    [BGND, (14.3, 8.33), (14.75, 8.78), (14.75, 22.6)], 0.6)
    route("GND",    [(14.75, qp["1"][1]), qp["1"]], 0.6)
    # second ground path to XIAO pin 13 on B.Cu. Under the XIAO it only passes bare solder mask and the XIAO's own GND pad.
    route("GND",    [(XL, ROW[1]), (2.4, 6.6), (11.0, 6.6), (12.73, 8.33), BGND], 0.5, pcbnew.B_Cu)
    if qi:
        place("D1", 3.6, 3.3, 90)                    # pad 1 (K) bottom, pad 2 (A) top
        place("TP1", 6.0, 1.9); place("TP2", 6.0, 5.2)
        route("QI_5V", [(3.6, 1.65), (6.0, 1.65)], 0.5)
        route("VBUS",  [(3.6, 4.95), (3.0, 4.95), (2.75, 4.7), (2.75, 3.9), (1.78, ROW[0]), (XL, ROW[0])], 0.5)
        route("GND",   [(XL, ROW[1]), (2.3, 6.5), (5.4, 6.5), (5.8, 6.1)], 0.5)
        text("+", 7.7, 1.9, 1.0); text("-", 7.7, 5.2, 1.0); text("Qi", 3.6, 7.3)

    for s, y in zip("BGAR", ROW[3:]): text(s, 10.75 if s in "AR" else 6.0, y)
    text("150", 12.3, 4.2); text("180", 6.3, 8.9) if not qi else text("180", 6.6, 9.0)
    text("330", 4.6, 16.6); text("+", 11.2, 20.5, 1.0); text("-", 16.4, 20.5, 1.0); text("USB", 13.0, 1.2)
    text("XIAO  USB ^", 8.89, 2.5, 0.8, pcbnew.B_SilkS)
    text(name + " v2", 6.0, 22.6, 0.8, pcbnew.B_SilkS)

    # outline: rounded rectangle
    x0, y0, x1, y1, r = -M, 0, W + M, H, RAD
    def edge(shape, *pts):
        s = pcbnew.PCB_SHAPE(board); s.SetShape(shape); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1))
        if shape == pcbnew.SHAPE_T_ARC: s.SetArcGeometry(*[P(*p) for p in pts])
        else: s.SetStart(P(*pts[0])); s.SetEnd(P(*pts[1]))
        board.Add(s)
    for a, b in (((x0 + r, y0), (x1 - r, y0)), ((x1, y0 + r), (x1, y1 - r)), ((x1 - r, y1), (x0 + r, y1)), ((x0, y1 - r), (x0, y0 + r))):
        edge(pcbnew.SHAPE_T_SEGMENT, a, b)
    k = r * (1 - math.sqrt(0.5))
    for (cx, cy), sx, sy in (((x0, y0), 1, 1), ((x1, y0), -1, 1), ((x1, y1), -1, -1), ((x0, y1), 1, -1)):
        edge(pcbnew.SHAPE_T_ARC, (cx + sx * r, cy), (cx + sx * k, cy + sy * k), (cx, cy + sy * r))

    if preview:                                      # printed parts + battery, for the 3D render only
        enc = pcbnew.FOOTPRINT(board); enc.SetReference("ENC1"); enc.SetValue("printed enclosure (cutaway)")
        enc.SetPosition(P(*LED)); enc.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        enc.Reference().SetLayer(pcbnew.F_Fab); enc.Value().SetLayer(pcbnew.F_Fab)
        for f in ("base.wrl", "flame.wrl", "battery.wrl") + (("qi_coil.wrl",) if qi else ()): model(enc, f)
        board.Add(enc)
    board.GetDesignSettings().SetCopperLayerCount(2)
    pcbnew.SaveBoard(os.path.join(HERE, name + ("-preview" if preview else "") + ".kicad_pcb"), board)

def fit():
    """Largest radius of the assembly around the LED axis vs. the cavity radius of base.stl."""
    pts = {"XIAO corner (USB end)": [(0, 0), (W, 0)], "XIAO corner (antenna end)": [(0, 20.95), (W, 20.95)],
           "USB-C shell": [(4.42, -1.5), (13.36, -1.5)],
           "JST body": [(JX - 1.95, 22.6 + 6.25), (JX + 3.95, 22.6 + 6.25)],
           "PCB corner (JST end)": [(-M + RAD * 0.29, H - RAD * 0.29), (W + M - RAD * 0.29, H - RAD * 0.29)]}
    rows = {k: max(math.dist(p, LED) for p in v) for k, v in pts.items()}
    for k, r in sorted(rows.items(), key=lambda kv: -kv[1]):
        print(f"  {k:28s} r={r:5.2f} mm  clearance={CAVITY_R - r:5.2f} mm")
    assert max(rows.values()) < CAVITY_R - 1.0, "less than 1 mm radial clearance in base.stl"

if __name__ == "__main__":
    for name, qi in VARIANTS.items():
        build(name, qi); build(name, qi, preview=True)
    print("pcb ok; fit in base.stl (cavity r=%.1f mm, LED on axis):" % CAVITY_R); fit()
