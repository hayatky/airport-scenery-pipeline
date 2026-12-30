"""Outline and extrude just the road signs. No font files are embedded."""

import json
import sys
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import Polygon, constrained_delaunay_triangles, orient_polygons


class Pen(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.paths = []

    def _moveTo(self, p):
        self.path = [p]

    def _lineTo(self, p):
        self.path.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.path[-1]
        for i in range(1, 6):
            t = i / 5
            self.path.append(
                tuple(
                    (1 - t) ** 3 * a
                    + 3 * t * (1 - t) ** 2 * b
                    + 3 * t * t * (1 - t) * c
                    + t**3 * d
                    for a, b, c, d in zip(p0, p1, p2, p3, strict=True)
                )
            )

    def _closePath(self):
        self.paths.append(Polygon(self.path).buffer(0))


font = TTFont(sys.argv[2], fontNumber=0)
glyphs = font.getGlyphSet()
chars = font.getBestCmap()
units = font["head"].unitsPerEm


def shape(label):
    output = []
    cursor = 0
    for c in label:
        glyph = glyphs[chars[ord(c)]]
        pen = Pen(glyphs)
        glyph.draw(pen)
        geometry = Polygon()
        for path in pen.paths:
            geometry = geometry.symmetric_difference(path)
        geometry = orient_polygons(geometry.simplify(units * 0.004))
        for component in getattr(geometry, "geoms", [geometry]):
            if component.is_empty:
                continue
            index = {}
            faces = []

            def vertex(p, side, cursor=cursor, index=index):
                key = ((p[0] + cursor) / units, p[1] / units, side)
                return index.setdefault(key, len(index))

            for tri in constrained_delaunay_triangles(component).geoms:
                pts = list(orient_polygons(tri).exterior.coords)[:-1]
                faces.extend(
                    [[vertex(p, 0) for p in pts], [vertex(p, 1) for p in reversed(pts)]]
                )
            for ring in [component.exterior, *component.interiors]:
                for a, b in zip(ring.coords[:-1], ring.coords[1:], strict=True):
                    faces.append(
                        [vertex(a, 1), vertex(b, 1), vertex(b, 0), vertex(a, 0)]
                    )
            output.append((list(index), faces))
        cursor += glyph.width + units * 0.073
    return output


Path(sys.argv[1], "lettering.json").write_text(
    json.dumps({s: shape(s) for s in ("三沢空港", "出発 DEPARTURE", "到着 ARRIVAL")})
)
