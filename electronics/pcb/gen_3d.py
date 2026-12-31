#!/usr/bin/env python3
"""Build simple VRML models for the 3D preview: XIAO, RGB LED, battery, printed base and flame (cutaway).
Usage: python3 gen_3d.py [cad dir]   (defaults to ../../cad: base.stl, flame.stl)
Model frame = KiCad footprint frame: x right, y up (= -footprint y), z up from the board top, mm."""
import math, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BATT = (17.0, 30.0, 6.0)   # LP601730 (Akyga AKY0384, 250 mAh): width, length, thickness
COIL_T = 0.8           # Qi receiver coil + ferrite under the battery
BOARD_TOP_Z = 14.4     # PCB top above the base's outer bottom: floor 1.6 + coil 0.8 + battery 6.0 + XIAO 4.3 + PCB 1.6 (+0.1)
LID_Z = 25.4           # base height = where the flame lid sits
LED_BODY_Z = 14.9      # LED body bottom above the PCB top -> sits inside the flame tube

class Model:
    def __init__(self): self.shapes = []
    def mesh(self, pts, faces, color, alpha=1.0):
        p = ", ".join(f"{x/2.54:.4f} {y/2.54:.4f} {z/2.54:.4f}" for x, y, z in pts)   # VRML unit = 0.1 inch
        f = ", ".join(",".join(map(str, fc)) + ",-1" for fc in faces)
        self.shapes.append(f"Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color[0]} {color[1]} {color[2]} "
                           f"specularColor 0.2 0.2 0.2 shininess 0.3 transparency {1 - alpha} }} }}\n"
                           f" geometry IndexedFaceSet {{ solid FALSE creaseAngle 0.6 coord Coordinate {{ point [ {p} ] }} coordIndex [ {f} ] }} }}")
    def prism(self, bottom, top, color, alpha=1.0):          # two equal-length rings of points
        n = len(bottom)
        faces = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        self.mesh(bottom + top, faces, color, alpha)
    def box(self, x0, y0, z0, x1, y1, z1, color, alpha=1.0):
        ring = lambda z: [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
        self.prism(ring(z0), ring(z1), color, alpha)
    def cyl(self, cx, cy, z0, z1, r0, color, r1=None, alpha=1.0, n=28):
        ring = lambda z, r: [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
        self.prism(ring(z0, r0), ring(z1, r0 if r1 is None else r1), color, alpha)
    def stl(self, path, dz, color, alpha=1.0, keep=lambda c: True):
        b = open(path, "rb").read(); n = struct.unpack_from("<I", b, 80)[0]
        assert len(b) == 84 + 50 * n, "binary STL expected"
        pts, faces = [], []
        for i in range(n):
            v = struct.unpack_from("<9f", b, 84 + 50 * i + 12)
            tri = [(v[0], v[1], v[2] + dz), (v[3], v[4], v[5] + dz), (v[6], v[7], v[8] + dz)]
            if keep([sum(c) / 3 for c in zip(*tri)]):
                faces.append([len(pts), len(pts) + 1, len(pts) + 2]); pts += tri
        self.mesh(pts, faces, color, alpha)
    def save(self, name):
        os.makedirs(os.path.join(HERE, "3d"), exist_ok=True)
        open(os.path.join(HERE, "3d", name), "w").write("#VRML V2.0 utf8\n" + "\n".join(self.shapes) + "\n")

def xiao():   # footprint origin = XIAO corner at the USB end; module hangs under the PCB (z < -1.6)
    m = Model(); z = -1.65
    m.box(0, -20.95, z - 1.0, 17.78, 0, z, (0.08, 0.08, 0.1))                       # module PCB
    for i in range(7):                                                               # castellations
        for x in (0.0, 16.48):
            m.box(x, -(2.93 + 2.54 * i) - 0.8, z - 1.05, x + 1.3, -(2.93 + 2.54 * i) + 0.8, z + 0.02, (0.85, 0.7, 0.25))
    m.box(3.6, -18.6, z - 3.0, 14.2, -7.4, z - 1.0, (0.8, 0.8, 0.82))               # RF shield
    m.box(4.42, -5.85, z - 4.26, 13.36, 1.5, z - 1.0, (0.75, 0.75, 0.78))           # USB-C shell
    m.box(5.4, 1.2, z - 3.6, 12.4, 1.52, z - 1.7, (0.05, 0.05, 0.05))               # USB-C opening
    m.box(6.2, -20.6, z - 1.5, 11.6, -19.4, z - 1.0, (0.9, 0.9, 0.85))              # chip antenna
    m.save("xiao.wrl")

def led():    # footprint origin = J1 pin 1, pins along -y (model frame), LED axis at y = -3.81
    m = Model(); cy = -3.81; z0 = LED_BODY_Z; clear = (1.0, 0.72, 0.35)
    for i in range(4):                                                               # legs splay from 1.27 to 2.54 pitch
        yt, yb = cy + (1.5 - i) * 1.27, -2.54 * i
        ring = lambda y, zz: [(-0.25, y - 0.25, zz), (0.25, y - 0.25, zz), (0.25, y + 0.25, zz), (-0.25, y + 0.25, zz)]
        m.prism(ring(yb, 3.0), ring(yt, z0), (0.8, 0.8, 0.8))
    m.cyl(0, cy, z0, z0 + 1.0, 2.9, clear, alpha=0.75)                              # flange
    m.cyl(0, cy, z0 + 1.0, z0 + 6.1, 2.5, clear, alpha=0.75)                        # body
    for k in range(6):                                                               # dome
        a0, a1 = math.pi / 2 * k / 6, math.pi / 2 * (k + 1) / 6
        m.cyl(0, cy, z0 + 6.1 + 2.5 * math.sin(a0), z0 + 6.1 + 2.5 * math.sin(a1), 2.5 * math.cos(a0), clear,
              r1=max(2.5 * math.cos(a1), 0.05), alpha=0.75)
    m.save("led.wrl")

def enclosure(cad):   # origin = LED axis. Cutaway: the half facing the camera (y < 0) is removed
    half = lambda c: c[1] > -0.01
    m = Model(); m.stl(os.path.join(cad, "base.stl"), -BOARD_TOP_Z, (0.93, 0.93, 0.9), keep=half); m.save("base.wrl")
    m = Model(); m.stl(os.path.join(cad, "flame.stl"), LID_Z - BOARD_TOP_Z, (0.96, 0.95, 0.9), keep=half); m.save("flame.wrl")
    # battery lies along the board, in the 27.1 mm channel between the posts (17 mm does not fit the 15.5 mm pocket)
    z = 1.6 + COIL_T - BOARD_TOP_Z
    m = Model(); m.box(-BATT[0] / 2, -BATT[1] / 2, z, BATT[0] / 2, BATT[1] / 2, z + BATT[2], (0.75, 0.75, 0.78)); m.save("battery.wrl")
    m = Model(); m.cyl(0, 0, 1.6 - BOARD_TOP_Z, z, 15.0, (0.75, 0.45, 0.2)); m.save("qi_coil.wrl")  # Ø30 receiver coil

if __name__ == "__main__":
    xiao(); led()
    enclosure(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "cad"))
    print("3d ok")
