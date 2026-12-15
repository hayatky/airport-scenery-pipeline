"""Single-storey electrical station. Apron is at -Y."""

from airports.RJNW.scenery.rescue.support import door, layouts
from airports.RJNW.scenery.rescue.support import edit_test as edit_test
from airports.RJNW.scenery.rescue.support import generate as generate

ATLAS = layouts(False)
REVIEW_WIDTH = 1088
SAMPLES = 8
SIGN = "電源局舎"


def draw(p, lod):
    p["Foundation"].box(0, 0, -0.8, 25.12, 26.5, 0.8, "concrete")
    p["Base"].box(0, 0, 0, 25.12, 26.5, 0.30, "plinth")
    p["SwitchHall"].box(0, 0, 0.30, 24.96, 26.24, 3.26, "wall")
    p["Fascia"].box(0, 0, 3.56, 27.6, 28.9, 0.96, "wall", front="paint")
    p["Deck"].box(0, 0, 4.52, 27.6, 28.9, 0.22, "roof", front="paint")
    slots = (-9, -7.97, -6.48, -5.45)
    for x in slots:
        p["Slots"].box(x, -13.17, 1.16, 0.51, 0.14, 1.78, "dark")
        if lod < 2:
            p["Panes"].box(x, -13.25, 1.22, 0.39, 0.04, 1.66, "window")
            p["Sills"].box(x, -13.3, 1.08, 0.67, 0.4, 0.08, "band")
    p["EquipmentWindows"].box(1, -13.19, 1.08, 7.68, 0.16, 1.92, "window")
    p["Sills"].box(1, -13.36, 0.94, 8.08, 0.55, 0.14, "band")
    for s in (-1, 1):
        for y in (-6, 1, 8):
            p["Intakes"].box(s * 12.54, y, 1.04, 0.16, 3.3, 1.64, "louver")
    if lod == 3:
        return
    if lod < 2:
        for i, char in enumerate(SIGN):
            p["Letters"].extrude_text(
                char,
                1 + (i - 1.5) * 1.22,
                -14.49,
                4.14,
                0.66,
                0.66,
                0.084,
                "letters",
                resolution=2,
            )
    for i in range(9):
        p["Mullions"].box(-2.84 + i * 0.96, -13.31, 1.08, 0.075, 0.13, 1.92, "metal")
    for z in (1.08, 2.94):
        p["Rails"].box(1, -13.32, z, 7.75, 0.15, 0.065, "metal")
    for x in (-11.95, -3.82, 5.92, 11.95):
        p["Pilasters"].box(x, -13.32, 0.30, 0.32, 0.40, 3.26, "paint")
        if lod < 2:
            p["Downpipes"].drum(x + 0.24, -13.22, 0.04, 0.071, 3.52, "metal", 10)
    door(p, lod, 9.55, -13.12, -1)
    for x in (-8, 0, 8):
        for dx in (-0.68, 0.68):
            door(p, lod, x + dx, 13.12)
        p["DoorHoods"].box(x, 13.69, 2.79, 3.5, 1.14, 0.17, "metal")
    if lod < 2:
        p["Drip"].box(0, -14.43, 3.53, 27.6, 0.08, 0.04, "metal")
        for x in (-10, -4, 4, 10):
            p["SoffitLights"].box(x, -13.86, 3.49, 1.2, 0.23, 0.07, "lamp")
        for s in (-1, 1):
            for y in (-6, 1, 8):
                for z in (0.97, 2.68):
                    p["VentEdges"].box(s * 12.6, y, z, 0.34, 3.55, 0.07, "band")
                if not lod:
                    for i in range(10):
                        p["Blades"].box(
                            s * 12.66, y, 1.1 + i * 0.16, 0.12, 3.3, 0.033, "metal"
                        )
