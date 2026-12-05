"""Shared CAD pieces for Teeter: solid-model primitives, STL export, the sizes of the bought parts the body is
built round, mass properties and the two printability checks. snap.py builds the body from these.

FRAME (mm): origin on the axle midway between the wheels, x forward, y left, z up the body.
SOURCES: every number is tagged [D] datasheet or seller drawing, [E] estimate (typical listing: measure yours),
[C] chosen by this design. The [E] sizes were first worked out for Tailwhip (tailwhip.buildrobotz.com), the
larger robot that reuses Teeter's electronics. The motor numbers snap.py actually uses are in its own MEASURE block.
`pip install manifold3d numpy`."""
from dataclasses import dataclass
import numpy as np
from manifold3d import Manifold

# =============================================================================================== bought parts
CLR = 0.3                          # [C] print clearance around bought parts
R_WHEEL, W_WHEEL = 32.5, 26.0      # [D] 65 mm TT wheel, ~26 mm wide
R_RIM = 25.0                       # [E] rim radius under the tyre
WHEEL_IN = 13.0                    # [C] wheel inner face |y|: each wheel pushed onto its shaft stub
# TT gearmotor, 1:48, dual shaft, mounted with the shaft on the axle and the can pointing up the body.
# These are the first estimates; snap.py's MEASURE block holds the drawing's numbers.
TT_T = 18.8                        # [E] gearbox thickness along the shaft (y)
TT_W = 22.5                        # [E] gearbox width (x)
TT_GB_LEN = 37.0                   # [E] gearbox length (z)
TT_SHAFT_END = 11.0                # [E] shaft centre to the near end of the gearbox
TT_CAN_LEN, TT_CAN_D, TT_CAN_FLAT = 33.0, 20.0, 15.0    # [E] 130-size can: length, diameter, across flats
TT_STUB = 9.1                      # [E] shaft stub beyond each gearbox face
TT_SHAFT_D = 5.4                   # [D] double-D shaft
TT_HOLES = [(-8.0, 18.0), (8.0, 18.0)]   # [E] the two M3 through-holes (x, z), parallel to the shaft
HOLDER = (41.0, 77.5, 20.5)        # [E] 2 x 18650 series holder: x, y, z
HOLDER_FLOOR = 1.2                 # [E] holder floor thickness
ESP = (55.0, 28.0, 1.6)            # [E] ESP32 DevKit (38-pin, WROOM-32) L x W x PCB. 30-pin boards are ~51 x 28
ESP_GAP = 6.0                      # [C] PCB to plate (module side towards the plate, header pins outwards)
IMU = (21.0, 16.0, 1.6)            # [E] GY-521; 2 holes ~3 mm, 15 mm apart, 2.5 mm in from the edge opposite the header
IMU_POST = 2.0                     # [C] height of the posts the GY-521 sits on

# =============================================================================================== materials, printer
PLA, ABS = 1.24, 1.04              # [D] g/cm3
FILL = 0.55                        # [E] printed mass / solid mass at 3 walls + 20 % gyroid for parts this thin
BED = (220, 220, 250)              # [D] Ender 3 (the smallest common bed)
E_PLA, S_ALONG, S_ACROSS = 2300.0, 40.0, 20.0   # [E] printed PLA: modulus, strength along / across layers (MPa)

COL = dict(body=(0.96, 0.55, 0.16), body2=(0.98, 0.78, 0.30), ring=(0.97, 0.97, 0.95), tt=(0.98, 0.83, 0.10),
           can=(0.72, 0.72, 0.75), tyre=(0.12, 0.12, 0.13), rim=(0.98, 0.83, 0.10), pcb=(0.08, 0.40, 0.28),
           pcb_blue=(0.10, 0.25, 0.65), chip=(0.12, 0.12, 0.14), cell=(0.25, 0.55, 0.30), holder=(0.10, 0.10, 0.11),
           cap=(0.15, 0.20, 0.55), steel=(0.65, 0.66, 0.70), lens=(0.05, 0.05, 0.06), horn=(0.95, 0.95, 0.93))


# =============================================================================================== primitives
def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cbox(cx, cy, cz, sx, sy, sz):
    return box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2)

def ycyl(x, z, r, y0, y1, seg=56):
    return Manifold.cylinder(y1 - y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])

def zcyl(x, y, r, z0, z1, seg=48):
    return Manifold.cylinder(z1 - z0, r, r, seg).translate([x, y, z0])

def xcyl(y, z, r, x0, x1, seg=40):
    return Manifold.cylinder(x1 - x0, r, r, seg).rotate([0, 90, 0]).translate([x0, y, z])

def xz_round(x0, x1, z0, z1, r, y0, y1):
    """Box with its four edges along y rounded to r."""
    return Manifold.batch_hull([ycyl(x, z, r, y0, y1) for x in (x0 + r, x1 - r) for z in (z0 + r, z1 - r)])

def xz_prism(cs, y0, y1):
    """Extrude a 2D CrossSection drawn in (x, z) along y from y0 to y1."""
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])

def hull(*ms):
    return Manifold.batch_hull(list(ms))

def union(ms):
    out = Manifold()
    for m in ms:
        out = out + m
    return out

def T(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m

def Ry(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]], float)

def apply(m, M):
    return m.transform(M[:3, :4].tolist())

def mesh_np(m):
    me = m.to_mesh()
    return np.asarray(me.vert_properties)[:, :3].astype(float), np.asarray(me.tri_verts).astype(int)

def centroid(m):
    v, t = mesh_np(m)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    vol6 = np.einsum('ij,ij->i', a, np.cross(b, c))
    return (vol6[:, None] * (a + b + c)).sum(0) / (4 * vol6.sum())


# =============================================================================================== STL files
def stl_clean(v, t):
    """Vertices rounded to float32 (what an STL stores) and welded; triangles that have no area at that precision
    dropped. Manifold may leave such triangles in (a pair lying back to back on one line): slicers report them as
    reversed or non-manifold faces."""
    v32 = np.asarray(v, np.float32)
    u, inv = np.unique(v32, axis=0, return_inverse=True)
    t = inv.reshape(-1)[np.asarray(t)]
    tri = u[t].astype(float)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    keep = np.linalg.norm(n, axis=1) > 1e-9
    return u, t[keep]

def mesh_faults(v, t):
    """(triangles without area, edges not shared by exactly two triangles in opposite directions). (0, 0) = closed."""
    tri = np.asarray(v, float)[t]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    key = lambda a: a[:, 0].astype(np.int64) * (len(v) + 1) + a[:, 1]
    fwd, cf = np.unique(key(e), return_counts=True)
    bad = int((cf != 1).sum()) + int((~np.isin(key(e[:, ::-1]), fwd)).sum())
    return int((np.linalg.norm(n, axis=1) <= 1e-9).sum()), bad

def stl_faults(path):
    """The same two counts for a binary STL as written on disk: what a slicer sees."""
    raw = np.fromfile(path, dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), offset=84)
    u, inv = np.unique(raw['v'].reshape(-1, 3), axis=0, return_inverse=True)
    return mesh_faults(u, inv.reshape(-1, 3))

def to_stl(man, path, strict=False):
    """Binary STL. Print files pass strict=True: the cleaned mesh must be closed. Display and simulator meshes
    (unions of bought parts that touch) fall back to the mesh as Manifold gives it."""
    v, t = stl_clean(*mesh_np(man))
    if mesh_faults(v, t) != (0, 0):
        if strict:
            raise ValueError(f'{path}: mesh is not closed after cleaning: {mesh_faults(v, t)}')
        v, t = mesh_np(man)
    tri = v[t].astype(float); n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(t), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'], rec['v'] = n, tri
    with open(path, 'wb') as f:
        f.write(b'Teeter'.ljust(80, b' ')); f.write(np.uint32(len(t)).tobytes()); f.write(rec.tobytes())


# =============================================================================================== wheels
def wheel(side):
    """One stock TT wheel (tyre, rim with hub and spokes), inner face at |y| = WHEEL_IN. side = +1 left, -1 right."""
    y0, y1 = sorted((side * WHEEL_IN, side * (WHEEL_IN + W_WHEEL)))
    tyre = ycyl(0, 0, R_WHEEL, y0 + 1, y1 - 1, 96) - ycyl(0, 0, R_RIM, y0, y1, 96)
    tyre = tyre + (ycyl(0, 0, R_WHEEL - 1.0, y0, y1, 96) - ycyl(0, 0, R_RIM, y0 - 1, y1 + 1, 96))
    rim = ycyl(0, 0, R_RIM, y0, y1, 72) - ycyl(0, 0, R_RIM - 2, y0 + 3, y1 - 3, 72)
    hub = ycyl(0, 0, 6.5, y0, y1)
    spokes = union([ycyl(0, 0, R_RIM - 1, (y0 + y1) / 2 - 1.5, (y0 + y1) / 2 + 1.5) -
                    union([ycyl(r * np.cos(a), r * np.sin(a), 5.2, y0 - 1, y1 + 1)
                           for a in np.linspace(0, 2 * np.pi, 6, endpoint=False) for r in (15.5,)])])
    return tyre, rim + hub + spokes

def wheels():
    """((tyre, rim) left, (tyre, rim) right)."""
    return wheel(1), wheel(-1)


# =============================================================================================== items, mass properties
@dataclass
class It:
    name: str
    solid: object
    colour: tuple
    group: str            # body | wheels
    mass: float = 0.0     # g; 0 = printed, from volume
    point: tuple = None
    source: str = ''
    material: str = ''
    kind: str = ''        # printed | bought | board | fastener | wire | mass

def mass(i):
    return i.mass if i.mass else i.solid.volume() / 1000.0 * (PLA if i.material == 'PLA' else ABS) * FILL

def com(i):
    return np.array(i.point, float) if i.solid is None else centroid(i.solid)

def bbox(i):
    v = mesh_np(i.solid)[0]
    return v.min(0), v.max(0)

def print_pose(m, rot):
    """The part rotated into its print orientation, centred on the bed, bottom at z = 0."""
    p = m.rotate(rot)
    v = mesh_np(p)[0]
    lo, hi = v.min(0), v.max(0)
    return p.translate([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])


# =============================================================================================== printability checks
def overhangs(m, min_area=4.0):
    """Down-facing regions steeper than 45 deg in the print pose, not on the bed. Returns a list of
    (area mm2, z, size x, size y, flat) per connected region above min_area."""
    v, t = mesh_np(m)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nrm = np.cross(b - a, c - a); ar = np.linalg.norm(nrm, axis=1) / 2; nrm /= (2 * ar[:, None] + 1e-12)
    cz = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    sel = np.where((nrm[:, 2] < -0.7072) & (cz > 0.05))[0]
    parent = {}
    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for f in sel:
        i0, i1, i2 = t[f]
        r0 = find(i0); parent[find(i1)] = r0; parent[find(i2)] = r0
    groups = {}
    for f in sel:
        groups.setdefault(find(t[f][0]), []).append(f)
    out = []
    for fs in groups.values():
        fs = np.array(fs); A = ar[fs].sum()
        if A < min_area:
            continue
        pv = np.vstack([a[fs], b[fs], c[fs]]); lo, hi = pv.min(0), pv.max(0)
        flat = bool((nrm[fs, 2] < -0.98).mean() > 0.8)
        out.append((A, (lo[2] + hi[2]) / 2, hi[0] - lo[0], hi[1] - lo[1], flat))
    return sorted(out, key=lambda r: -r[0])

def cantilevers(m, layer=0.2, line=0.42, angle=30.0):
    """Bambu Studio's "floating cantilever" test (TreeSupport::detect_overhangs), on slices of the part in its
    print pose. Per layer, the overhang is what the layer below, grown by layer / tan(angle), does not cover. A
    patch of it is a cantilever if one of its outlines (a hole counts) touches nothing below, or if a corner of
    it is more than 3 mm from where it is held. Returns [(z, why, mm, area, (x0, y0, x1, y1))]."""
    from manifold3d import JoinType
    def rings(cs):
        return [np.asarray(r, float) for r in cs.to_polygons()]
    def inside(rs, q):
        c = False
        for r in rs:
            x, y = r[:, 0], r[:, 1]; x2, y2 = np.roll(x, -1), np.roll(y, -1)
            c ^= bool((((y > q[1]) != (y2 > q[1])) & (q[0] < (x2 - x) * (q[1] - y) / (y2 - y + 1e-300) + x)).sum() % 2)
        return c
    def dist(rs, q):
        best = 1e9
        for r in rs:
            ab = np.roll(r, -1, axis=0) - r
            t = np.clip(((q - r) * ab).sum(1) / ((ab * ab).sum(1) + 1e-300), 0, 1)
            best = min(best, np.linalg.norm(r + t[:, None] * ab - q, axis=1).min())
        return best
    off = layer / np.tan(np.radians(angle))
    out, prev = [], None
    for z in np.arange(layer / 2, mesh_np(m)[0][:, 2].max(), layer):
        cs = m.slice(float(z))
        if prev is not None and not cs.is_empty():
            low = prev.offset(off, JoinType.Round)
            held = rings(prev.offset(line, JoinType.Round))
            low2 = low.offset(max(line - off, 0) + 0.1, JoinType.Round)
            for poly in (cs - low).decompose():
                if poly.area() < 0.05:
                    continue
                poly = poly.simplify(1e-3)       # corners only, as the slicer's polygons are
                rs = rings(poly); why, d = None, 0.0
                for r in rs:
                    if not any(inside(held, q) for q in r):
                        why, d = 'an outline with nothing under it', max(dist(held, q) for q in r); break
                if why is None:
                    base = rings(poly ^ low2)
                    if not base:
                        continue
                    area2 = lambda r: abs((r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]).sum())
                    d = max(dist(base, q) for q in max(rs, key=area2))
                    why = 'reaches more than 3 mm' if d > 3.0 else None
                if why:
                    out.append((float(z) - layer / 2, why, d, poly.area(), poly.bounds()))
        prev = cs
    return out
