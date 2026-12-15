"""Clear-span appliance hall, open towards the apron (-Y)."""

from airports.RJNW.scenery.rescue.support import door, layouts, roof
from airports.RJNW.scenery.rescue.support import edit_test as edit_test
from airports.RJNW.scenery.rescue.support import generate as generate

ATLAS = layouts()
REVIEW_WIDTH = 1088
SAMPLES = 12


def draw(p, lod):
    p["Slab"].box(0, 0, -0.8, 24.6, 23.1, 0.86, "concrete")
    p["BayFloor"].box(0, -5.65, 0.06, 22.2, 9.5, 0.025, "floor")
    p["RearBlock"].box(0, 5.25, 0.06, 24.4, 12.3, 6.7, "wall", front="glow")
    roof(p, lod, 24.7, 23.2, 7.14)
    p["Fascia"].box(0, -11, 5.86, 24.7, 1.2, 0.90, "paint")
    p["Lintel"].box(0, -10.12, 5.23, 22.2, 0.56, 1.53, "paint")
    p["Ceiling"].box(0, -5.37, 5.84, 22.2, 8.94, 0.92, "paint")
    for s in (-1, 1):
        p["Base"].box(s * 11.68, 0.53, 0.06, 1.16, 21.86, 0.32, "plinth")
    p["SideWalls"].box(-11.65, -5.65, 0.38, 1.1, 9.5, 6.38, "wall")
    if lod >= 2:
        p["SideWalls"].box(11.65, -5.65, 0.38, 1.1, 9.5, 6.38, "wall")
    else:
        for z, h in ((0.38, 0.84), (2.56, 4.2)):
            p["SideWalls"].box(11.65, -5.65, z, 1.1, 9.5, h, "wall")
        for a, b in ((-10.4, -6.55), (-5.65, -3.55), (-2.65, -0.9)):
            p["Returns"].box(11.65, (a + b) / 2, 1.22, 1.1, b - a, 1.34, "wall")
    for y in (-6.1, -3.1):
        if lod >= 2:
            p["Windows"].box(12.22, y, 1.22, 0.08, 0.9, 1.34, "blue")
        else:
            p["Glass"].box(12.06, y, 1.22, 0.02, 0.9, 1.34, "glass")
            for dy in (-0.45, 0.45):
                p["Jambs"].box(12.07, y + dy, 1.22, 0.19, 0.07, 1.34, "metal")
            for z in (1.22, 2.50):
                p["Sills"].box(12.12, y, z, 0.32, 1, 0.06, "band")
    for x in (-7, 0, 7):
        for dx in (-2.25, 2.25):
            p["GuideLines"].box(x + dx, -5.65, 0.085, 0.07, 9.4, 0.005, "yellow")
    # Merge each row of fixtures at distance to retain all floor markings.
    for y in (-8.2, -3.5):
        if lod == 3:
            p["BayLights"].box(0, y, 5.54, 18.2, 0.25, 0.16, "lamp")
        else:
            for x in (-7, 0, 7):
                p["BayLights"].box(x, y, 5.54, 4.2, 0.36, 0.16, "lamp")
    if lod == 3:
        return
    door(p, lod, 7, 11.4)
    p["ShutterRoll"].box(0, -9.6, 5.16, 22.18, 0.48, 0.68, "band")
    for s in (-1, 1):
        p["SlideRails"].box(s * 11.04, -10.18, 0.085, 0.12, 0.24, 5.15, "metal")
        p["Guards"].box(s * 11.13, -10.49, 0.06, 0.22, 0.18, 1.2, "yellow")
        if lod < 2:
            for z in (0.24, 0.58, 0.92):
                p["GuardBands"].box(s * 11.13, -10.59, z, 0.22, 0.03, 0.12, "dark")
            p["Drain"].drum(s * 12.27, 10.7, 0.03, 0.08, 6.77, "metal", 10)
    for x in (-7, 0, 7):
        if lod < 2:
            for y in (-8.2, -3.5):
                p["Housing"].box(x, y, 5.70, 4.32, 0.44, 0.14, "metal")
            p["SoffitLights"].box(x, -11, 5.78, 1.4, 0.24, 0.08, "lamp")
    if lod < 2:
        for y in (-8.95, -6.8, -4.65, -2.5):
            p["Joists"].box(0, y, 5.37, 22.2, 0.10, 0.47, "band")
            p["Flanges"].box(0, y, 5.33, 22.2, 0.25, 0.04, "metal")
        for x in (-9, 9):
            p["Cabinets"].box(x, -1.27, 0.085, 1.8, 0.74, 2.02, "band")
            for dx in (-0.44, 0.44):
                p["CabinetDoors"].box(x + dx, -1.66, 0.18, 0.82, 0.04, 1.82, "paint")
                p["Pulls"].box(x + dx, -1.71, 1, 0.16, 0.06, 0.05, "metal")
