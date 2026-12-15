"""Local geodesics on WGS84. Angles in degrees, distances in metres."""

import json
from math import atan2, cos, degrees, hypot, isfinite, radians, sin, sqrt, tan
from pathlib import Path

DATA = json.loads(
    Path(__file__).parents[1].joinpath("coords.json").read_text(encoding="utf8")
)
FEATURES = {f["id"]: f for f in DATA["gsi_photo_estimates"]["features"]}
ARP = DATA["aip"]["arp"]
RUNWAY = DATA["aip"]["runway"]["thresholds"]["07"]["true_heading_deg"]
HEADING = (RUNWAY - 90) % 360
GROUND = 0.0
SKIRT = -0.8
PIVOTS = dict(zip((3, 4), DATA["xplane12"]["jetway_base_pivots"], strict=True))
F = 1 / 298.257223563
E2 = F * (2 - F)


def point(anchor):
    """Accept a feature ID, coords.json record, or calibrated (lat, lon)."""
    if isinstance(anchor, str):
        anchor = FEATURES[anchor]
    lat, lon = (anchor["lat"], anchor["lon"]) if isinstance(anchor, dict) else anchor
    if not (-90 < lat < 90 and -180 <= lon <= 180):
        raise ValueError(anchor)
    return lat, lon


def _radii(phi):
    q = 1 - E2 * sin(phi) ** 2
    n = 6378137 / sqrt(q)
    return n * (1 - E2) / q, n


def forward(x, y, origin=ARP):
    """Integrate the geodesic equations by RK4 over one airport-scale step."""
    lat, lon = point(origin)
    length = hypot(x, y)
    if not length <= 10000:
        raise ValueError("RJNW offsets must be within 10 km")
    start = radians(lat), radians(lon), radians(HEADING) + atan2(x, y)

    def step(delta=(0, 0, 0), fraction=0):
        phi, _, az = (a + fraction * b for a, b in zip(start, delta, strict=True))
        m, n = _radii(phi)
        return (
            length * cos(az) / m,
            length * sin(az) / (n * cos(phi)),
            length * sin(az) * tan(phi) / n,
        )

    a = step()
    b = step(a, 0.5)
    c = step(b, 0.5)
    d = step(c, 1)
    return tuple(
        degrees(start[i] + (a[i] + 2 * b[i] + 2 * c[i] + d[i]) / 6) for i in (0, 1)
    )


def inverse(target, origin=ARP):
    """Solve for the runway-frame offset with the local curvature as Jacobian."""
    lat, lon = point(target)
    p, q = point(origin)
    phi = radians(p)
    m, n = _radii(phi)
    theta = radians(HEADING)
    x = y = 0.0
    for _ in range(6):
        north, east = radians(lat - p) * m, radians(lon - q) * n * cos(phi)
        if hypot(north, east) < 1e-7:
            return x, y
        x += east * cos(theta) - north * sin(theta)
        y += east * sin(theta) + north * cos(theta)
        p, q = forward(x, y, origin)
    raise ValueError("Outside local frame")


def pier_ends(center="RJNW_Terminal"):
    return {spot: inverse(pivot, center) for spot, pivot in PIVOTS.items()}


def verify_piers(center, ends):
    """Ends must be the actual two pier endpoint XYs in the model."""
    errors = {
        s: hypot(*inverse(forward(*ends[s], center), pivot))
        for s, pivot in PIVOTS.items()
    }
    if any(not isfinite(e) or e >= 0.1 for e in errors.values()):
        raise ValueError(f"Pier error in metres: {errors}")
    return errors


def update_placement(manifest, center, *, ends=None):
    """Explicit opt-in only. Pass a calibrated center, not an unconfirmed estimate."""
    path = Path(manifest)
    config = json.loads(path.read_text(encoding="utf8"))
    lat, lon = point(center)
    inverse(center)
    if config["asset"] == "RJNW_Terminal":
        if ends is None:
            raise ValueError("Supply measured pier ends")
        verify_piers(center, ends)
    config["placement"].update(lat=lat, lon=lon, heading=HEADING, approximate=False)
    path.write_text(
        json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
