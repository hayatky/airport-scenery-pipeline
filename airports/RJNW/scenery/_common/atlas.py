"""Half-open pixel rectangles. Repeating trims share material relief, never object AO."""

from dataclasses import dataclass, field


@dataclass
class Atlas:
    size: int = 2048
    pad: int = 12
    cells: dict = field(default_factory=dict, init=False)
    stretch: set = field(default_factory=set, init=False)

    def cell(self, key, rect, *, stretch=False):
        x, y, r, b = rect
        if (
            key in self.cells
            or self.pad < 1
            or not (0 <= x < r <= self.size and 0 <= y < b <= self.size)
            or min(r - x, b - y) <= 2 * self.pad
            or any(not isinstance(i, int) for i in rect)
        ):
            raise ValueError((key, rect))
        for other, (a, c, d, e) in self.cells.items():
            if x < d and a < r and y < e and c < b:
                raise ValueError(f"{key} overlaps {other}")
        self.cells[key] = tuple(rect)
        if stretch:
            self.stretch.add(key)
        return self

    def band(self, key, top, bottom, *, stretch=True):
        return self.cell(key, (0, top, self.size, bottom), stretch=stretch)

    def project(self, key, us, vs):
        x, y, r, b = self.cells[key]
        u, v = min(us), min(vs)
        w, h = max(us) - u, max(vs) - v
        if min(w, h) <= 0:
            raise ValueError(f"Collapsed projection: {key}")
        sx, sy = (r - x - 2 * self.pad) / w, (b - y - 2 * self.pad) / h
        if key not in self.stretch:
            sx = sy = min(sx, sy)
        return [
            (
                (x + self.pad + (s - u) * sx) / self.size,
                1 - (b - self.pad - (t - v) * sy) / self.size,
            )
            for s, t in zip(us, vs, strict=True)
        ]


def trims(size=2048):
    atlas = Atlas(size, max(2, size // 256))
    for i, key in enumerate(
        (
            "wall",
            "metal",
            "stone",
            "tile",
            "wood",
            "louver",
            "glass",
            "paint",
            "band",
            "lamp",
            "roof",
            "concrete",
        )
    ):
        row, col = divmod(i, 3)
        atlas.cell(
            key,
            (
                size * col // 3,
                size * row // 4,
                size * (col + 1) // 3,
                size * (row + 1) // 4,
            ),
            stretch=key in {"glass", "louver", "band"},
        )
    return atlas
