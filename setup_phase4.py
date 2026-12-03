"""
ChemVR-Lab Phase 4 setup: 3D animation (onu, bond bhanga, tap er alo) er file gulo.

Chalao (D:/DIP_project folder e):
    py setup_phase4.py --force
(--force dorkar, karon vision/photo_reader.py ager version er upor boshbe)
"""
import sys
from pathlib import Path

FILES = {
    "chemistry/geometry.py": r'''"""
ChemVR-Lab - 3D geometry (Angstrom) database er joug/moul gulor jonno.

* Chhoto onu (H2O, CO2, CH4, NH3, C2H5OH ...): asol bond length/angle
* Ionic/dhatob (NaCl, MgO, CuO, Al2O3, Fe2O3): 'formula unit' er schematic chhobi,
  asol kelash (lattice) na
* CuSO4.5H2O: Cu er 4 ta water coordinate kora, 5th water sulfate er sathe H-bond

Bond style:  covalent | ionic | coord | hbond
"""
import math
from collections import Counter

import numpy as np

from chemistry.engine import strip_state

# color (BGR, OpenCV), display radius (Angstrom, ball-and-stick)
ELEMENTS = {
    "H":  {"color": (235, 235, 235), "radius": 0.30},
    "C":  {"color": (80, 80, 80),    "radius": 0.45},
    "N":  {"color": (220, 100, 40),  "radius": 0.43},
    "O":  {"color": (50, 50, 230),   "radius": 0.43},
    "S":  {"color": (40, 210, 235),  "radius": 0.55},
    "Cl": {"color": (70, 200, 70),   "radius": 0.55},
    "Na": {"color": (210, 70, 160),  "radius": 0.65},
    "Mg": {"color": (70, 150, 70),   "radius": 0.60},
    "Al": {"color": (190, 175, 205), "radius": 0.60},
    "Fe": {"color": (30, 120, 235),  "radius": 0.62},
    "Cu": {"color": (50, 110, 200),  "radius": 0.62},
}


class NoGeometry(KeyError):
    """Ei jouger 3D geometry nai."""


def _v(*xyz):
    return np.array(xyz, dtype=float)


# ---------------------------------------------------------------- builders
def _single(el):
    return [(el, _v(0, 0, 0))], []


def _diatomic(a, b, d, order=1, style="covalent"):
    return [(a, _v(-d / 2, 0, 0)), (b, _v(d / 2, 0, 0))], [(0, 1, order, style)]


def _water():
    return ([("O", _v(0, 0, 0)), ("H", _v(0.757, -0.586, 0)), ("H", _v(-0.757, -0.586, 0))],
            [(0, 1, 1, "covalent"), (0, 2, 1, "covalent")])


def _co2():
    return ([("C", _v(0, 0, 0)), ("O", _v(1.16, 0, 0)), ("O", _v(-1.16, 0, 0))],
            [(0, 1, 2, "covalent"), (0, 2, 2, "covalent")])


def _ch4():
    a = 0.629
    atoms = [("C", _v(0, 0, 0)), ("H", _v(a, a, a)), ("H", _v(a, -a, -a)),
             ("H", _v(-a, a, -a)), ("H", _v(-a, -a, a))]
    return atoms, [(0, i, 1, "covalent") for i in range(1, 5)]


def _nh3():
    atoms = [("N", _v(0, 0, 0))]
    for k in range(3):
        t = math.radians(120 * k)
        atoms.append(("H", _v(0.94 * math.cos(t), 0.94 * math.sin(t), -0.38)))
    return atoms, [(0, i, 1, "covalent") for i in range(1, 4)]


def _so2():
    return ([("S", _v(0, 0, 0)), ("O", _v(1.069, -0.630, 0)), ("O", _v(-1.069, -0.630, 0))],
            [(0, 1, 2, "covalent"), (0, 2, 2, "covalent")])


def _c2h2():
    return ([("C", _v(0.60, 0, 0)), ("C", _v(-0.60, 0, 0)),
             ("H", _v(1.66, 0, 0)), ("H", _v(-1.66, 0, 0))],
            [(0, 1, 3, "covalent"), (0, 2, 1, "covalent"), (1, 3, 1, "covalent")])


def _ethanol():
    t = math.radians(109.5)
    c, s = math.cos(t), math.sin(t)
    c1, c2 = _v(0, 0, 0), _v(1.52, 0, 0)
    atoms = [("C", c1), ("C", c2)]
    for phi in (0, 120, 240):                         # CH3 er 3 H
        p = math.radians(phi)
        atoms.append(("H", c1 + 1.09 * _v(c, s * math.cos(p), s * math.sin(p))))

    def sub(psi, length):                             # CH2 er upor staggered
        p = math.radians(psi)
        return c2 + length * _v(-c, s * math.cos(p), s * math.sin(p))

    o = sub(180, 1.43)
    atoms += [("O", o), ("H", sub(60, 1.09)), ("H", sub(300, 1.09))]
    a = (c2 - o) / np.linalg.norm(c2 - o)             # O-H
    ref = _v(0, 0, 1)
    p = ref - ref.dot(a) * a
    p /= np.linalg.norm(p)
    th = math.radians(108.5)
    atoms.append(("H", o + 0.96 * (math.cos(th) * a + math.sin(th) * p)))
    bonds = [(0, 1, 1, "covalent"), (0, 2, 1, "covalent"), (0, 3, 1, "covalent"),
             (0, 4, 1, "covalent"), (1, 5, 1, "covalent"), (1, 6, 1, "covalent"),
             (1, 7, 1, "covalent"), (5, 8, 1, "covalent")]
    return atoms, bonds


def _m2o3(metal, d, r):
    """M2O3 formula unit: 2 ta M, tader majhe 3 ta O (face-sharing, schematic)"""
    atoms = [(metal, _v(-d, 0, 0)), (metal, _v(d, 0, 0))]
    for deg in (90, 210, 330):
        t = math.radians(deg)
        atoms.append(("O", _v(0, r * math.cos(t), r * math.sin(t))))
    bonds = [(m, o, 1, "ionic") for m in (0, 1) for o in (2, 3, 4)]
    return atoms, bonds


def _water_at(atoms, bonds, o_pos, bisector, tangent):
    """Ekta water joRa dei: bisector = H duto jedike (O theke), tangent ta perpendicular."""
    b = bisector / np.linalg.norm(bisector)
    t = tangent / np.linalg.norm(tangent)
    i = len(atoms)
    atoms.append(("O", o_pos))
    atoms.append(("H", o_pos + 0.96 * (0.612 * b + 0.791 * t)))
    atoms.append(("H", o_pos + 0.96 * (0.612 * b - 0.791 * t)))
    bonds += [(i, i + 1, 1, "covalent"), (i, i + 2, 1, "covalent")]
    return i


def _cuso4(with_water=False):
    k = 1.47 / math.sqrt(3)
    atoms = [("S", _v(0, 0, 0)),
             ("O", _v(k, k, k)), ("O", _v(k, -k, -k)),
             ("O", _v(-k, k, -k)), ("O", _v(-k, -k, k))]
    cu = _v(k + 1.6, 0, 0)
    atoms.append(("Cu", cu))
    bonds = [(0, i, 1, "covalent") for i in range(1, 5)]
    bonds += [(5, 1, 1, "ionic"), (5, 2, 1, "ionic")]
    if with_water:
        for phi in (0, 90, 180, 270):                 # Cu er 4 coordinated water
            p = math.radians(phi)
            b = _v(0, math.cos(p), math.sin(p))
            i = _water_at(atoms, bonds, cu + 2.0 * b, b, _v(1, 0, 0))
            bonds.append((5, i, 1, "coord"))
        # 5th water: sulfate er O3, O4 er sathe H-bond
        i = _water_at(atoms, bonds, _v(-k - 2.4, 0, 0), _v(1, 0, 0), _v(0, 1, -1))
        bonds += [(i + 1, 3, 1, "hbond"), (i + 2, 4, 1, "hbond")]
    return atoms, bonds


_BUILDERS = {
    "H2": lambda: _diatomic("H", "H", 0.74),
    "O2": lambda: _diatomic("O", "O", 1.21, 2),
    "N2": lambda: _diatomic("N", "N", 1.10, 3),
    "Cl2": lambda: _diatomic("Cl", "Cl", 1.99),
    "C": lambda: _single("C"), "S": lambda: _single("S"),
    "Na": lambda: _single("Na"), "Mg": lambda: _single("Mg"),
    "Al": lambda: _single("Al"), "Fe": lambda: _single("Fe"),
    "Cu": lambda: _single("Cu"),
    "H2O": _water, "CO2": _co2, "CO": lambda: _diatomic("C", "O", 1.13, 3),
    "CH4": _ch4, "C2H2": _c2h2, "C2H5OH": _ethanol, "NH3": _nh3,
    "NO": lambda: _diatomic("N", "O", 1.15, 2),
    "HCl": lambda: _diatomic("H", "Cl", 1.27), "SO2": _so2,
    "NaCl": lambda: _diatomic("Na", "Cl", 2.36, 1, "ionic"),
    "MgO": lambda: _diatomic("Mg", "O", 1.75, 1, "ionic"),
    "CuO": lambda: _diatomic("Cu", "O", 1.80, 1, "ionic"),
    "Al2O3": lambda: _m2o3("Al", 1.3, 1.4),
    "Fe2O3": lambda: _m2o3("Fe", 1.4, 1.4),
    "CuSO4": lambda: _cuso4(False),
    "CuSO4.5H2O": lambda: _cuso4(True),
}
_SCHEMATIC = {"NaCl", "MgO", "CuO", "Al2O3", "Fe2O3", "CuSO4", "CuSO4.5H2O",
              "C", "S", "Na", "Mg", "Al", "Fe", "Cu"}


def get_molecule(key):
    """key ('H2O(l)') -> {'atoms':[(el, xyz)], 'bonds':[(i,j,order,style)],
    'radius', 'schematic'}  (centroid origin e)"""
    formula = strip_state(key)
    if formula not in _BUILDERS:
        raise NoGeometry(f"'{key}' er 3D geometry nai")
    atoms, bonds = _BUILDERS[formula]()
    xyz = np.array([p for _, p in atoms])
    xyz = xyz - xyz.mean(axis=0)
    atoms = [(el, xyz[i]) for i, (el, _) in enumerate(atoms)]
    radius = max(np.linalg.norm(xyz[i]) + ELEMENTS[el]["radius"]
                 for i, (el, _) in enumerate(atoms))
    return {"key": key, "formula": formula, "atoms": atoms, "bonds": bonds,
            "radius": float(radius), "schematic": formula in _SCHEMATIC}


def atom_counts(mol):
    return Counter(el for el, _ in mol["atoms"])
''',

    "viz/__init__.py": r'''# ChemVR-Lab 3D visualization package
''',

    "viz/scene.py": r'''"""
ChemVR-Lab - Reaction animation er 'scene' (shudhu NumPy, rendering nai).

Reactant onu gulo -> bond bhange -> poromanu ghure -> product onu gothon.
pose(scene, s, tau) -> poromanur position + bond er ujjolota.
  s   = 0..1 reaction er opogoti
  tau = ghori (second), halka kompon er jonno
"""
import math
from fractions import Fraction

import numpy as np

from chemistry.engine import strip_state
from chemistry.geometry import ELEMENTS, get_molecule

T_BREAK = 0.10      # ei porjonto sthir (reactant)
T_MOVE_END = 0.65   # ekhane poromanura shesh position e
T_HOLD = 1.0


def smoothstep(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def integer_multiplier(*coef_dicts):
    """Sob coefficient purno songkha korte ni:mnotomo gunok. (1.5 -> x2)"""
    den = 1
    for d in coef_dicts:
        for c in d.values():
            f = Fraction(c).limit_denominator(6)
            den = den * f.denominator // math.gcd(den, f.denominator)
    return den


def _random_rotation(rng):
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    w, x, y, z = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])


def _instances(species, rng):
    """{'Al(s)': 2, ...} -> [instance...]; instance = el list, pos (n,3), bonds, radius"""
    out = []
    for key, count in species.items():
        for _ in range(int(count)):
            mol = get_molecule(key)
            rot = _random_rotation(rng)
            pos = np.array([p for _, p in mol["atoms"]]) @ rot.T
            out.append({"key": key, "els": [el for el, _ in mol["atoms"]],
                        "pos": pos, "bonds": mol["bonds"], "radius": mol["radius"]})
    return out


def _layout(instances):
    """Onu gulo ke grid e sajai. Return: proti instance er offset + pura group er radius."""
    n = len(instances)
    cols = n if n <= 3 else math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    cell = 2 * max(i["radius"] for i in instances) + 0.6
    offsets = []
    for k in range(n):
        r, c = divmod(k, cols)
        offsets.append(np.array([(c - (cols - 1) / 2) * cell,
                                 ((rows - 1) / 2 - r) * cell * 0.8, 0.0]))
    half_w = (cols - 1) / 2 * cell + max(i["radius"] for i in instances)
    half_h = (rows - 1) / 2 * cell * 0.8 + max(i["radius"] for i in instances)
    return offsets, math.hypot(half_w, half_h)


def _ascii_formula(key):
    return strip_state(key)


class Scene:
    pass


def build_scene(reactants, products, seed=7):
    """reactants/products: {'Al(s)': 2, 'Fe2O3(s)': 1}. Fractional hole auto gun kore purno."""
    mult = integer_multiplier(reactants, products)
    reac = {k: Fraction(v).limit_denominator(6) * mult for k, v in reactants.items()}
    prod = {k: Fraction(v).limit_denominator(6) * mult for k, v in products.items()}
    rng = np.random.default_rng(seed)
    r_inst = _instances(reac, rng)
    p_inst = _instances(prod, rng)
    r_off, r_rad = _layout(r_inst)
    p_off, p_rad = _layout(p_inst)

    # global atom list (reactant order)
    els, start, r_atom_of = [], [], []
    for ii, inst in enumerate(r_inst):
        for a, el in enumerate(inst["els"]):
            r_atom_of.append((ii, a))
            els.append(el)
            start.append(inst["pos"][a] + r_off[ii])
    start = np.array(start)

    p_pos, p_els, p_atom_of = [], [], []
    for ii, inst in enumerate(p_inst):
        for a, el in enumerate(inst["els"]):
            p_atom_of.append((ii, a))
            p_els.append(el)
            p_pos.append(inst["pos"][a] + p_off[ii])
    p_pos = np.array(p_pos)

    if sorted(els) != sorted(p_els):
        raise ValueError("Reaction balanced na: poromanur songkha mile na")

    # greedy nearest assignment (proti moul er jonno)
    end = np.zeros_like(start)
    p_to_r = {}
    for el in set(els):
        ri = [i for i, e in enumerate(els) if e == el]
        pi = [i for i, e in enumerate(p_els) if e == el]
        pairs = sorted(((np.linalg.norm(start[a] - p_pos[b]), a, b)
                        for a in ri for b in pi))
        used_r, used_p = set(), set()
        for _, a, b in pairs:
            if a in used_r or b in used_p:
                continue
            used_r.add(a)
            used_p.add(b)
            end[a] = p_pos[b]
            p_to_r[b] = a

    # bonds -> global index
    r_index = {pair: i for i, pair in enumerate(r_atom_of)}
    p_index = {pair: i for i, pair in enumerate(p_atom_of)}
    bonds_r = [(r_index[(ii, i)], r_index[(ii, j)], o, s)
               for ii, inst in enumerate(r_inst) for i, j, o, s in inst["bonds"]]
    bonds_p = [(p_to_r[p_index[(ii, i)]], p_to_r[p_index[(ii, j)]], o, s)
               for ii, inst in enumerate(p_inst) for i, j, o, s in inst["bonds"]]

    # equation tokens (renderer subscript dia aanke)
    def side(species):
        toks = []
        for n, (key, c) in enumerate(species.items()):
            if n:
                toks.append(("plus", ""))
            if c != 1:
                toks.append(("coef", str(c)))
            toks.append(("formula", _ascii_formula(key)))
        return toks

    scene = Scene()
    scene.els = els
    scene.colors = [ELEMENTS[e]["color"] for e in els]
    scene.radii = np.array([ELEMENTS[e]["radius"] for e in els])
    scene.start, scene.end = start, end
    scene.bonds_r, scene.bonds_p = bonds_r, bonds_p
    scene.radius = max(r_rad, p_rad) + 0.5
    scene.radius_start, scene.radius_end = r_rad + 0.5, p_rad + 0.5
    scene.multiplier = int(mult)
    scene.tokens = side(reac) + [("arrow", "")] + side(prod)
    scene.schematic = any(get_molecule(k)["schematic"] for k in list(reac) + list(prod))
    dirs = rng.normal(size=start.shape)
    scene.burst_dir = dirs / np.linalg.norm(dirs, axis=1, keepdims=True)
    scene.phase = rng.uniform(0, 2 * math.pi, size=(len(els), 3))
    return scene


def zoom_radius(scene, s):
    """Camera zoom: shuru r reactant gucchho, shesh e product gucchho fit kore."""
    e = smoothstep((s - T_BREAK) / (T_MOVE_END - T_BREAK))
    return scene.radius_start + (scene.radius_end - scene.radius_start) * e


def pose(scene, s, tau=0.0):
    """Return (pos (N,3), alpha_reactant_bonds, alpha_product_bonds)"""
    e = smoothstep((s - T_BREAK) / (T_MOVE_END - T_BREAK))
    pos = scene.start + (scene.end - scene.start) * e
    mid = math.sin(math.pi * e)                       # majhkhane beshi
    pos = pos + scene.burst_dir * (0.9 * mid)         # bhenge chhitke jay
    pos = pos + 0.07 * (0.3 + mid) * np.sin(6.0 * tau + scene.phase)   # kompon
    a_r = 1.0 - smoothstep((s - T_BREAK) / 0.22)
    a_p = smoothstep((s - (T_MOVE_END - 0.10)) / 0.20)
    return pos, a_r, a_p
''',

    "viz/render.py": r'''"""
ChemVR-Lab - Software 3D renderer (OpenCV + NumPy, kono extra install lage na).

render_frame(...) ekta numpy image (BGR) dey. Eta camera frame er upor-o
(background=frame dile) aanka jay -> AR overlay er jonno ready.

Thermal effect:
  exothermic  -> lal/komola glow + sphulingo (tap beroy)
  endothermic -> neel/borof glow + tushar-kona (tap shoshito hoy)
"""
import math

import cv2
import numpy as np

from viz.scene import pose, smoothstep, zoom_radius

WIN = (960, 720)                 # (width, height)
FONT = cv2.FONT_HERSHEY_SIMPLEX
TOTAL = 7.0                      # reaction animation (sec)
HOLD = 3.0                       # shesh e thamke thaka (sec)
MAX_DH = 1500.0                  # meter er shorbocho (kJ)

BOND_COLOR = {"covalent": (200, 200, 200), "ionic": (150, 195, 235),
              "coord": (210, 170, 110), "hbond": (150, 235, 235)}
EXO_COLOR = (25, 95, 255)        # BGR komola-lal
ENDO_COLOR = (255, 190, 70)      # BGR neel

_cache = {}
_prng = np.random.default_rng(3)
_P_PHASE = _prng.uniform(0, 1, 160)
_P_ANGLE = _prng.uniform(0, 2 * math.pi, 160)
_P_SPEED = _prng.uniform(0.35, 1.0, 160)


# ------------------------------------------------------------ helpers
def s_of_time(t):
    """Ghori somoy -> reaction opogoti 0..1 (shesh e thame, tarpor abar shuru)."""
    t = t % (TOTAL + HOLD)
    return min(t / TOTAL, 1.0)


def make_background(w, h):
    key = ("bg", w, h)
    if key not in _cache:
        top = np.array([48, 34, 30], np.float32)       # BGR gaadho neel-dhushor
        bot = np.array([16, 10, 10], np.float32)
        grad = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        row = top * (1 - grad) + bot * grad
        _cache[key] = np.repeat(row, w, axis=1).astype(np.uint8)
    return _cache[key].copy()


def _rotation(yaw, pitch):
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return rx @ ry


def _glow_mask(w, h, cx, cy, radius):
    key = ("glow", w, h, int(cx) // 8, int(cy) // 8, int(radius) // 8)
    if key not in _cache:
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2) / max(radius, 1.0)
        _cache[key] = np.clip(1.0 - d, 0.0, 1.0) ** 1.6
    return _cache[key]


# ------------------------------------------------------------ text
def _tw(txt, scale, thick=1):
    return cv2.getTextSize(txt, FONT, scale, thick)[0][0]


def draw_formula(img, formula, x, y, scale, color, thick=1):
    """'Fe2O3' ke thik subscript shoho aanke. Return: porer x."""
    prev_alpha = False
    for ch in formula:
        if ch.isdigit() and prev_alpha:                # subscript
            sc = scale * 0.62
            cv2.putText(img, ch, (x, y + int(scale * 9)), FONT, sc, color, thick, cv2.LINE_AA)
            x += _tw(ch, sc, thick) + 1
        elif ch == ".":                                # hydrate dot
            cv2.circle(img, (x + 4, y - int(scale * 8)), 2, color, -1, cv2.LINE_AA)
            x += 10
            prev_alpha = False
        else:
            cv2.putText(img, ch, (x, y), FONT, scale, color, thick, cv2.LINE_AA)
            x += _tw(ch, scale, thick) + 1
            prev_alpha = ch.isalpha() or ch == ")"
    return x


def equation_width(tokens, scale):
    w = 0
    for kind, txt in tokens:
        if kind == "formula":
            w += sum(_tw(c, scale * (0.62 if c.isdigit() else 1.0)) + 1 for c in txt) + 6
        elif kind == "coef":
            w += _tw(txt, scale) + 8
        elif kind == "plus":
            w += _tw("+", scale) + 18
        else:
            w += 58
    return w


def draw_equation(img, tokens, x, y, scale, color):
    for kind, txt in tokens:
        if kind == "formula":
            x = draw_formula(img, txt, x, y, scale, color, 2) + 6
        elif kind == "coef":
            cv2.putText(img, txt, (x, y), FONT, scale, (160, 235, 255), 2, cv2.LINE_AA)
            x += _tw(txt, scale, 2) + 8
        elif kind == "plus":
            x += 8
            cv2.putText(img, "+", (x, y), FONT, scale, color, 2, cv2.LINE_AA)
            x += _tw("+", scale, 2) + 10
        else:                                          # arrow
            x += 10
            ym = y - int(scale * 8)
            cv2.arrowedLine(img, (x, ym), (x + 38, ym), color, 2, cv2.LINE_AA, tipLength=0.35)
            x += 48
    return x


def draw_delta_h(img, x, y, size, color):
    """Delta (triangle) + H"""
    pts = np.array([[x, y], [x + size, y], [x + size // 2, y - size]], np.int32)
    cv2.polylines(img, [pts], True, color, 2, cv2.LINE_AA)
    cv2.putText(img, "H", (x + size + 4, y), FONT, size / 22.0, color, 2, cv2.LINE_AA)
    return x + size + 4 + _tw("H", size / 22.0, 2)


# ------------------------------------------------------------ 3D drawing
def _draw_atom(img, x, y, r, color):
    x, y, r = int(round(x)), int(round(y)), max(2, int(round(r)))
    dark = tuple(int(v * 0.40) for v in color)
    light = tuple(min(255, int(v * 0.55 + 255 * 0.45)) for v in color)
    cv2.circle(img, (x, y), r, dark, -1, cv2.LINE_AA)
    cv2.circle(img, (x - r // 6, y - r // 6), max(1, int(r * 0.84)), color, -1, cv2.LINE_AA)
    cv2.circle(img, (x - r // 3, y - r // 3), max(1, int(r * 0.40)), light, -1, cv2.LINE_AA)
    cv2.circle(img, (x - r // 3, y - r // 3), max(1, int(r * 0.15)), (255, 255, 255), -1,
               cv2.LINE_AA)


def _draw_bond(img, p1, p2, order, style, alpha, thick):
    col = BOND_COLOR.get(style, (200, 200, 200))
    col = tuple(int(c * (0.35 + 0.65 * alpha)) for c in col)
    t = max(1, int(round(thick * (0.5 + 0.5 * alpha))))
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy)
    if ln < 1:
        return
    if style == "hbond":                               # dotted
        n = max(2, int(ln / 7))
        for k in range(0, n, 2):
            a, b = k / n, min((k + 1) / n, 1.0)
            cv2.line(img, (int(x1 + dx * a), int(y1 + dy * a)),
                     (int(x1 + dx * b), int(y1 + dy * b)), col, max(1, t - 1), cv2.LINE_AA)
        return
    if style in ("ionic", "coord"):
        t = max(1, t - 1)
    nx, ny = -dy / ln, dx / ln
    sep = t * 1.7
    for k in range(order):
        off = (k - (order - 1) / 2) * sep
        cv2.line(img, (int(x1 + nx * off), int(y1 + ny * off)),
                 (int(x2 + nx * off), int(y2 + ny * off)), col,
                 max(1, t if order == 1 else max(1, t - 1)), cv2.LINE_AA)


def _draw_scene(img, scene, s, tau, yaw, pitch, cx, cy, scale):
    pos, a_r, a_p = pose(scene, s, tau)
    rot = _rotation(yaw, pitch)
    p = pos @ rot.T
    cam = scene.radius * 3.2
    f = cam / (cam - p[:, 2])
    sx = cx + scale * p[:, 0] * f
    sy = cy - scale * p[:, 1] * f
    items = []
    for i in range(len(scene.els)):
        items.append((p[i, 2], 1, i))
    for alpha, bonds in ((a_r, scene.bonds_r), (a_p, scene.bonds_p)):
        if alpha < 0.04:
            continue
        for i, j, order, style in bonds:
            items.append(((p[i, 2] + p[j, 2]) / 2 - 0.01, 0, (i, j, order, style, alpha)))
    items.sort(key=lambda it: it[0])
    for _, kind, data in items:
        if kind == 1:
            i = data
            _draw_atom(img, sx[i], sy[i], scale * scene.radii[i] * f[i] * 1.1,
                       scene.colors[i])
        else:
            i, j, order, style, alpha = data
            th = scale * 0.16 * (f[i] + f[j]) / 2
            _draw_bond(img, (sx[i], sy[i]), (sx[j], sy[j]), order, style, alpha, th)
    return float(sx.mean()), float(sy.mean())


# ------------------------------------------------------------ thermal
def thermal_overlay(img, kind, intensity, s, tau, center, radius_px):
    if kind not in ("exothermic", "endothermic"):
        return
    h, w = img.shape[:2]
    cx, cy = center
    if kind == "exothermic":
        ramp = smoothstep((s - 0.45) / 0.25)           # bond gothon holey tap
        color = np.array(EXO_COLOR, np.float32)
        pulse = 0.82 + 0.18 * math.sin(2 * math.pi * tau * 1.3)
    else:
        ramp = smoothstep((s - 0.05) / 0.25) * (1 - 0.3 * smoothstep((s - 0.75) / 0.25))
        color = np.array(ENDO_COLOR, np.float32)
        pulse = 0.9 + 0.1 * math.sin(2 * math.pi * tau * 0.7)
    strength = intensity * ramp * pulse
    if strength < 0.01:
        return
    glow = _glow_mask(w, h, cx, cy, radius_px * 1.9)
    add = glow[..., None] * color * (1.15 * strength)
    add += color * (0.12 * strength)                    # pura parda halka rong
    img[:] = np.clip(img.astype(np.float32) + add, 0, 255).astype(np.uint8)

    n = int(25 + 110 * intensity)
    for k in range(n):
        u = (tau * (0.9 if kind == "exothermic" else 0.5) + _P_PHASE[k]) % 1.0
        a, spd = _P_ANGLE[k], _P_SPEED[k]
        r = radius_px * 1.6 * spd
        if kind == "exothermic":                        # sphulingo uporer dike
            x = cx + math.cos(a) * u * r
            y = cy + math.sin(a) * u * r * 0.8 - 90 * u * u
            fade = 1.0 - u
            col = (int(30 * fade), int((90 + 150 * (1 - u)) * fade), int(255 * fade))
            rad = max(1, int(3.5 * fade + 0.5))
        else:                                           # tushar-kona bhitore ashe
            x = cx + math.cos(a) * (1 - u) * r * 1.2
            y = cy + math.sin(a) * (1 - u) * r * 1.0
            fade = math.sin(math.pi * u)
            col = (int(255 * fade), int(235 * fade), int(210 * fade))
            rad = max(1, int(2.6 * fade + 0.5))
        if fade > 0.3 and 0 <= x < w and 0 <= y < h:       # nibhe jawa kon kalo dag na rakhe
            cv2.circle(img, (int(x), int(y)), rad, col, -1, cv2.LINE_AA)


# ------------------------------------------------------------ HUD
def draw_hud(img, scene, info, s):
    h, w = img.shape[:2]
    kind = info["kind"]
    accent = {"exothermic": (70, 140, 255), "endothermic": (255, 200, 110)}.get(
        kind, (210, 210, 210))
    cv2.putText(img, info["title"], (24, 38), FONT, 0.9, (240, 240, 240), 2, cv2.LINE_AA)
    eq_scale = 0.8
    ew = equation_width(scene.tokens, eq_scale)
    draw_equation(img, scene.tokens, max(24, (w - ew) // 2), 78, eq_scale, (235, 235, 235))

    ramp = smoothstep((s - 0.40) / 0.30)
    dh = info["dH"]
    y = h - 62
    x = draw_delta_h(img, 24, y, 22, accent)
    cv2.putText(img, f" = {dh:+.1f} kJ", (x, y), FONT, 0.8, accent, 2, cv2.LINE_AA)
    label = {"exothermic": "EXOTHERMIC - heat released",
             "endothermic": "ENDOTHERMIC - heat absorbed"}.get(kind, "no net heat change")
    cv2.putText(img, label, (24, y + 30), FONT, 0.6, accent, 1, cv2.LINE_AA)
    bx, by, bw, bh = 330, y - 18, 280, 16                # meter
    cv2.rectangle(img, (bx, by), (bx + bw, by + bh), (150, 150, 150), 1)
    fill = int(bw * min(abs(dh) / MAX_DH, 1.0) * ramp)
    if fill > 0:
        cv2.rectangle(img, (bx + 1, by + 1), (bx + fill, by + bh - 1), accent, -1)
    cv2.putText(img, f"0", (bx - 2, by + bh + 16), FONT, 0.4, (160, 160, 160), 1, cv2.LINE_AA)
    cv2.putText(img, f"{int(MAX_DH)} kJ", (bx + bw - 44, by + bh + 16), FONT, 0.4,
                (160, 160, 160), 1, cv2.LINE_AA)
    notes = []
    if scene.multiplier > 1:
        notes.append(f"shown x{scene.multiplier} so atoms stay whole")
    if scene.schematic:
        notes.append("schematic structure for ionic/solid compounds")
    for k, n in enumerate(notes):
        cv2.putText(img, n, (w - 20 - _tw(n, 0.42), h - 20 - 20 * k), FONT, 0.42,
                    (150, 150, 150), 1, cv2.LINE_AA)


# ------------------------------------------------------------ main entry
def render_frame(scene, info, t, size=WIN, yaw_offset=0.0, pitch=0.35, background=None):
    """t = animation somoy (sec). info = {'title','dH','kind'}. Return BGR image."""
    w, h = size
    img = background.copy() if background is not None else make_background(w, h)
    s = s_of_time(t)
    zr = max(zoom_radius(scene, s), 2.0)
    scale = 0.40 * min(w, h) / zr
    cx, cy = w * 0.5, h * 0.50
    yaw = yaw_offset + 0.35 * t
    mx, my = _draw_scene(img, scene, s, t, yaw, pitch, cx, cy, scale)
    intensity = float(np.clip(math.sqrt(abs(info["dH"]) / 1300.0), 0.14, 1.0))
    thermal_overlay(img, info["kind"], intensity, s, t, (mx, my), scale * zr)
    draw_hud(img, scene, info, s)
    return img
''',

    "viz/viewer.py": r'''"""
ChemVR-Lab - 3D reaction viewer

Chalao:
    py viz/viewer.py                          # shob reaction, window e
    py viz/viewer.py "Thermite reaction"      # nirdishto reaction
    py viz/viewer.py --decompose "Fe2O3(s)"   # joug bhenge moul
    py viz/viewer.py --save out.mp4 "Methane combustion"   # video file (report er jonno)

Key:  space = thamao/chalao   r = abar   n / p = porer/ager   mouse drag = ghurao   q = bondho
"""
import argparse
import sys
import time
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from chemistry.engine import ChemEngine, DataUnavailable, classify, pretty  # noqa: E402
from chemistry.geometry import NoGeometry  # noqa: E402
from viz.render import HOLD, TOTAL, WIN, render_frame  # noqa: E402
from viz.scene import build_scene  # noqa: E402

WINDOW = "ChemVR-Lab 3D"


class Entry:
    """Ekta animation: scene + info (title, dH, kind)."""

    def __init__(self, scene, title, dH):
        self.scene = scene
        self.info = {"title": title, "dH": dH, "kind": classify(dH)}


def entry_for_reaction(engine, reaction):
    res = engine.run_named(reaction)
    scene = build_scene(reaction["reactants"], reaction["products"])
    return Entry(scene, reaction["name"], res["dH"])


def entry_for_decomposition(engine, key):
    dec = engine.decomposition(key)
    scene = build_scene({key: 1}, dec["products"])
    return Entry(scene, f"Decomposition of {pretty(key)}", dec["dH"] + 0.0)


def entry_for_result(engine, result):
    """analyzer.analyze() er result -> [Entry]"""
    out = []
    if result["status"] == "reaction":
        by_name = {r["name"]: r for r in engine.reactions}
        for r in result["results"]:
            if r["name"] in by_name:
                out.append(entry_for_reaction(engine, by_name[r["name"]]))
    elif result["status"] in ("single", "no_reaction"):
        keys = result["keys"] if result["status"] == "no_reaction" else result["keys"][:1]
        for k in keys:
            try:
                if engine.dHf(k) != 0:
                    out.append(entry_for_decomposition(engine, k))
            except (DataUnavailable, NoGeometry):
                pass
    return out


def all_entries(engine):
    entries = []
    for r in engine.reactions:
        try:
            entries.append(entry_for_reaction(engine, r))
        except (DataUnavailable, NoGeometry, ValueError):
            pass
    for key, info in engine.compounds.items():
        if info["dHf"] != 0:                      # moul (dHf=0) bhangar kichu nai
            try:
                entries.append(entry_for_decomposition(engine, key))
            except (DataUnavailable, NoGeometry, ValueError):
                pass
    return entries


def save_video(entry, path, fps=30, size=WIN):
    w, h = size
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    if not writer.isOpened():
        raise RuntimeError("Video file khola jayni (codec problem). .mp4 chhara try koro.")
    n = int(fps * (TOTAL + HOLD * 0.6))
    for k in range(n):
        writer.write(render_frame(entry.scene, entry.info, k / fps, size=size))
    writer.release()


def run_window(entries, start=0):
    if not entries:
        print("Dekhanor moto animation nai.")
        return
    idx = start % len(entries)
    state = {"drag": False, "x": 0, "y": 0, "yaw": 0.0, "pitch": 0.35}

    def on_mouse(event, x, y, flags, _):
        if event == cv2.EVENT_LBUTTONDOWN:
            state.update(drag=True, x=x, y=y)
        elif event == cv2.EVENT_LBUTTONUP:
            state["drag"] = False
        elif event == cv2.EVENT_MOUSEMOVE and state["drag"]:
            state["yaw"] += (x - state["x"]) * 0.01
            state["pitch"] = max(-1.3, min(1.3, state["pitch"] + (y - state["y"]) * 0.01))
            state.update(x=x, y=y)

    cv2.namedWindow(WINDOW)
    cv2.setMouseCallback(WINDOW, on_mouse)
    t0, paused_at, paused = time.time(), 0.0, False
    frame_no = 0
    while True:
        frame_no += 1
        entry = entries[idx]
        t = paused_at if paused else time.time() - t0
        img = render_frame(entry.scene, entry.info, t, yaw_offset=state["yaw"],
                           pitch=state["pitch"])
        hint = f"[{idx + 1}/{len(entries)}]  n/p: next/prev   space: pause   r: replay   drag: rotate   q: quit"
        cv2.putText(img, hint, (24, WIN[1] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                    (130, 130, 130), 1, cv2.LINE_AA)
        cv2.imshow(WINDOW, img)
        key = cv2.waitKey(15) & 0xFF
        closed = frame_no > 15 and cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1
        if key == ord("q") or closed:                     # q ba window er X chaple bondho
            break
        if key == ord(" "):
            paused = not paused
            paused_at = t if paused else paused_at
            if not paused:
                t0 = time.time() - paused_at
        elif key == ord("r"):
            t0, paused_at = time.time(), 0.0
        elif key in (ord("n"), ord("p")):
            idx = (idx + (1 if key == ord("n") else -1)) % len(entries)
            t0, paused_at = time.time(), 0.0
    cv2.destroyAllWindows()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name", nargs="?", help="reaction er nam (jemon 'Thermite reaction')")
    ap.add_argument("--decompose", metavar="KEY", help="jouger key, jemon 'Fe2O3(s)'")
    ap.add_argument("--save", metavar="FILE.mp4", help="window na khule video save koro")
    args = ap.parse_args()

    engine = ChemEngine()
    if args.decompose:
        entries = [entry_for_decomposition(engine, args.decompose)]
    elif args.name:
        match = [r for r in engine.reactions if r["name"].lower() == args.name.lower()]
        if not match:
            print("Reaction pawa jayni. Ache:")
            for r in engine.reactions:
                print("  -", r["name"])
            return
        entries = [entry_for_reaction(engine, match[0])]
    else:
        entries = all_entries(engine)

    if args.save:
        save_video(entries[0], args.save)
        print("Saved:", args.save)
    else:
        run_window(entries)


if __name__ == "__main__":
    main()
''',

    "vision/photo_reader.py": r'''"""
ChemVR-Lab - Phase 3: Photo upload (khatar hater lekha pora)

DIP pipeline:
  load -> resize -> gray -> background normalization (lighting thik)
  -> Otsu threshold -> ruled-line removal (morphology) -> noise removal
  -> line segmentation (dilate + contour) -> Tesseract OCR
  -> fuzzy match (chemistry/matcher.py) -> engine (Hess's Law)

Chalao:
    py vision/photo_reader.py                 # file chooser khulbe
    py vision/photo_reader.py photo.jpg       # sorasori
    py vision/photo_reader.py photo.jpg --yes # confirm chhara
Debug chobi: output/photo_debug/  (report er before/after screenshot)
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from chemistry.analyzer import analyze          # noqa: E402
from chemistry.engine import ChemEngine, pretty  # noqa: E402
from chemistry.matcher import CompoundMatcher    # noqa: E402

MAX_WIDTH = 1600
WHITELIST = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789().+,"


# ======================= DIP steps =======================
def load_image(path):
    """Unicode path e-o kaj kore. Phone er EXIF rotation auto thik hoy."""
    data = np.fromfile(str(path), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Chobi pora jayni: {path}")
    h, w = img.shape[:2]
    if w > MAX_WIDTH:
        s = MAX_WIDTH / w
        img = cv2.resize(img, (MAX_WIDTH, int(h * s)), interpolation=cv2.INTER_AREA)
    return img


def normalize_background(gray):
    """Alo-chhaya shoman kora: background ke estimate kore biyog kore dei."""
    dil = cv2.dilate(gray, np.ones((7, 7), np.uint8))
    bg = cv2.medianBlur(dil, 21)
    diff = 255 - cv2.absdiff(gray, bg)
    return cv2.normalize(diff, None, 0, 255, cv2.NORM_MINMAX)


def binarize(norm_img):
    """Lekha = shada (255), background = kalo (0).

    Otsu threshold ke 90..160 er modhye bendhe dei: lekha kom hole Otsu uchu
    threshold dhore khatar halka line-ke-o 'lekha' bhebe boshe, kintu kali
    sob somoy khatar line er cheye gaadho."""
    otsu, _ = cv2.threshold(norm_img, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    thr = float(np.clip(otsu, 90, 160))
    _, b = cv2.threshold(norm_img, thr, 255, cv2.THRESH_BINARY_INV)
    return b


def remove_ruled_lines(b):
    """Khatar lomba/aadaaadi line morphology diye muche fela."""
    h, w = b.shape
    kh = cv2.getStructuringElement(cv2.MORPH_RECT, (max(40, w // 5), 1))
    kv = cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(40, h // 5)))
    lines = cv2.bitwise_or(cv2.morphologyEx(b, cv2.MORPH_OPEN, kh),
                           cv2.morphologyEx(b, cv2.MORPH_OPEN, kv))
    lines = cv2.dilate(lines, np.ones((3, 3), np.uint8))
    cleaned = cv2.subtract(b, lines)
    # lekhar upor diye line gele jei fank hoy seta jora lagao
    return cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_RECT, (1, 9)))


def remove_small_blobs(b, min_area=25):
    n, labels, stats, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
    keep = stats[:, cv2.CC_STAT_AREA] >= min_area
    keep[0] = False                          # label 0 = background
    return keep[labels].astype(np.uint8) * 255


def find_text_lines(clean):
    """Lekha gulo ke line-by-line alada kora. Return: [(x, y, w, h)] upor theke niche."""
    h, w = clean.shape
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (max(25, w // 10), 7))
    blob = cv2.dilate(clean, kernel)
    cnts, _ = cv2.findContours(blob, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = []
    for c in cnts:
        x, y, bw, bh = cv2.boundingRect(c)
        ys, xs = np.nonzero(clean[y:y + bh, x:x + bw])      # shudhu asol lekhar box
        if len(xs) == 0:
            continue
        x, y = x + xs.min(), y + ys.min()
        bw, bh = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
        if bh < max(10, int(h * 0.01)) or bw < 8:
            continue
        if bw * bh > 0.6 * w * h:                           # pura chobi = shadow/border
            continue
        boxes.append((int(x), int(y), int(bw), int(bh)))
    if boxes:                                   # sobcheye boro lekhar tulonay chhoto nongra dag bad
        biggest = max(b[2] * b[3] for b in boxes)
        boxes = [b for b in boxes if b[2] * b[3] >= 0.02 * biggest]
    return sorted(boxes, key=lambda b: (b[1] + b[3] / 2, b[0]))


def crop_line(clean, box, pad=20, text_height=60):
    """OCR er jonno: shada background e kalo lekha, theek size e."""
    x, y, w, h = box
    H, W = clean.shape
    crop = 255 - clean[max(0, y - pad):min(H, y + h + pad),
                       max(0, x - pad):min(W, x + w + pad)]
    scale = float(np.clip(text_height / max(h, 1), 0.5, 4.0))
    crop = cv2.resize(crop, None, fx=scale, fy=scale,
                      interpolation=cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA)
    _, crop = cv2.threshold(crop, 127, 255, cv2.THRESH_BINARY)
    return cv2.copyMakeBorder(crop, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)


def preprocess(img):
    """Shob DIP step ekshathe. Return dict (debug er jonno dhap gulo)."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    norm_img = normalize_background(gray)
    binary = binarize(norm_img)
    no_lines = remove_ruled_lines(binary)
    clean = remove_small_blobs(no_lines)
    return {"gray": gray, "normalized": norm_img, "binary": binary,
            "no_lines": no_lines, "clean": clean}


# ======================= OCR =======================
def find_tesseract():
    env = os.environ.get("TESSERACT_CMD")
    if env and Path(env).exists():
        return env
    found = shutil.which("tesseract")
    if found:
        return found
    for p in (r"C:\Program Files\Tesseract-OCR\tesseract.exe",
              r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"):
        if Path(p).exists():
            return p
    return None


def get_ocr():
    """Return ocr(img) -> (text, confidence 0-100)"""
    try:
        import pytesseract
    except ImportError:
        raise SystemExit("pytesseract nai. Chalao:  py -m pip install pytesseract")
    path = find_tesseract()
    if not path:
        raise SystemExit(
            "Tesseract program pawa jayni.\n"
            "1) Windows installer install koro (UB Mannheim Tesseract)\n"
            "2) Install er por PowerShell bondho kore abar khulo\n"
            "3) Tobuo na hole path dao:  $env:TESSERACT_CMD = "
            "'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'")
    pytesseract.pytesseract.tesseract_cmd = path

    def run(img, psm, whitelist=True):
        cfg = f"--oem 3 --psm {psm}"
        if whitelist:
            cfg += f" -c tessedit_char_whitelist={WHITELIST}"
        return pytesseract.image_to_string(img, config=cfg).strip().replace("\n", " ")

    def candidates(img):
        """Ekta line ke kayekbhabe pora: hater lekhay ek poddhotite bhul hoy,
        onno poddhotite thik hote pare. Pore matcher shobcheye bhalo ta bachbe."""
        thin = cv2.dilate(img, np.ones((2, 2), np.uint8))      # lekha chikon
        thick = cv2.erode(img, np.ones((3, 3), np.uint8))      # lekha mota
        outs = [run(img, 7), run(thin, 7), run(thick, 8), run(img, 8),
                run(img, 7, whitelist=False)]
        return list(dict.fromkeys(t for t in outs if t))

    def ocr(img):
        c = candidates(img)
        return (c[0] if c else ""), 0.0

    ocr.candidates = candidates
    return ocr


# ======================= pipeline =======================
ROTATIONS = [("0", None), ("90 cw", cv2.ROTATE_90_CLOCKWISE),
             ("180", cv2.ROTATE_180), ("90 ccw", cv2.ROTATE_90_COUNTERCLOCKWISE)]


def _process(img, ocr):
    """Ekta orientation e: DIP + line alada + OCR."""
    steps = preprocess(img)
    boxes = find_text_lines(steps["clean"])
    cand_fn = getattr(ocr, "candidates", None)
    lines, crops = [], []
    for box in boxes:
        crop = crop_line(steps["clean"], box)
        if cand_fn:
            cands = cand_fn(crop)
            text = cands[0] if cands else ""
        else:
            text, _ = ocr(crop)
            cands = [text] if text else []
        lines.append({"box": box, "text": text, "candidates": cands, "conf": 0.0})
        crops.append(crop)
    return steps, lines, crops


def _wide_score(boxes):
    """Lekha ki ashole 'chawda' line? (ghurano chobite lekha khara hoy)"""
    total = sum(w * h for _, _, w, h in boxes) or 1
    return sum(w * h for _, _, w, h in boxes if w >= 1.5 * h) / total


def _line_quality(lines, matcher):
    """Database er sathe koto bhalo mile? (boro lekhar owjon beshi)"""
    area = sum(ln["box"][2] * ln["box"][3] for ln in lines) or 1
    return sum(ln["box"][2] * ln["box"][3] * matcher.best_of(ln["candidates"])[0]
               for ln in lines) / area


def _pick_orientation(img, ocr, matcher):
    """Chobi 0/90/180/270 ghurie dekhe shobcheye bhalo dik bache nei."""
    options = []
    for name, code in ROTATIONS:
        im = img if code is None else cv2.rotate(img, code)
        boxes = find_text_lines(preprocess(im)["clean"])
        options.append((_wide_score(boxes), name, im))
    options.sort(key=lambda o: -o[0])            # stable: 0 age, 180 pore
    best = None
    for _, name, im in options[:2]:              # khara/shoyano jora theke dui dik
        steps, lines, crops = _process(im, ocr)
        q = _line_quality(lines, matcher)
        if best is None or q > best[0] + 1e-9:
            best = (q, name, im, steps, lines, crops)
    return best[1:]


def read_photo(path, ocr, debug_dir=None, matcher=None, info=None):
    """Chobi -> [{'box','text','candidates','conf'}]  (upor theke niche).
    matcher dile chobir dik (rotation) nije theke thik kore."""
    img = load_image(path)
    if matcher is not None:
        rotation, img, steps, lines, crops = _pick_orientation(img, ocr, matcher)
    else:
        rotation = "0"
        steps, lines, crops = _process(img, ocr)
    if info is not None:
        info["rotation"] = rotation

    if debug_dir:
        d = Path(debug_dir)
        d.mkdir(parents=True, exist_ok=True)
        imwrite = lambda name, im: cv2.imencode(".png", im)[1].tofile(str(d / name))
        imwrite("01_input.png", img)
        imwrite("02_normalized.png", steps["normalized"])
        imwrite("03_binary.png", steps["binary"])
        imwrite("04_lines_removed.png", steps["no_lines"])
        imwrite("05_clean.png", steps["clean"])
        marked = img.copy()
        for i, ln in enumerate(lines, 1):
            x, y, w, h = ln["box"]
            cv2.rectangle(marked, (x, y), (x + w, y + h), (0, 200, 0), 2)
            cv2.putText(marked, str(i), (x, max(15, y - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        imwrite("06_detected_lines.png", marked)
        for i, c in enumerate(crops, 1):
            imwrite(f"line_{i:02d}.png", c)
    return lines


def collect_items(lines, matcher):
    """Prottek line er lekha ke token e bhege match kora."""
    items = []
    for i, ln in enumerate(lines, 1):
        _, text, results = matcher.best_of(ln.get("candidates") or [ln["text"]])
        ln["best_text"] = text
        for it in results:
            it["line"] = i
            it["conf"] = ln["conf"]
            items.append(it)
    return items


def confirm_items(items, matcher, engine):
    """User ke dekhiye thik/bhul kora. Return: [(line_no, key)]"""
    keys = []
    print("\nChena gulo (Enter = thik ache, noile sothik nam/sutro likho, '-' = bad dao):")
    for n, it in enumerate(items, 1):
        m = it["match"]
        if m:
            label = (f"{pretty(m['key'])} - {engine.name(m['key'])} "
                     f"(score {m['score']:.2f}, {m['how']})")
        else:
            label = "(chena jayni)"
        ans = input(f"  [{n}] pora holo \"{it['raw']}\" -> {label}\n      > ").strip()
        if ans == "-":
            continue
        if ans:
            m = matcher.match_token(ans)
            if not m:
                print("      Database e paini, bad dilam.")
                continue
            print(f"      -> {pretty(m['key'])} ({engine.name(m['key'])})")
        if m:
            keys.append((it["line"], m["key"]))
    extra = input("\nKono nam miss hole ekhane likho (Enter = na): ").strip()
    if extra:
        for it in matcher.match_text(extra):
            if it["match"]:
                print(f"  + {pretty(it['match']['key'])}")
                keys.append((0, it["match"]["key"]))
    return keys


def analyze_page(engine, keyed):
    """Pura pata ekta reaction hishebe; na mille proti line alada hishebe."""
    result = analyze(engine, [k for _, k in keyed])
    if result["status"] in ("reaction", "single", "empty"):
        return [result]
    by_line = {}
    for line_no, key in keyed:
        by_line.setdefault(line_no, []).append(key)
    if len(by_line) > 1:
        per_line = [analyze(engine, ks) for ks in by_line.values()]
        if any(r["status"] in ("reaction", "single") for r in per_line):
            return per_line
    return [result]


def print_result(engine, result):
    print("\n" + "=" * 60)
    status = result["status"]
    if status == "reaction":
        for r in result["results"]:
            print(r["text"])
            if r.get("name_bn"):
                print("   (" + r["name_bn"] + ")")
    elif status == "single":
        print(result["text"])
    elif status == "no_reaction":
        print(result["message"])
        for d in result["decompositions"]:
            print("  -", d["text"])
    else:
        print(result.get("message", ""))
    print("=" * 60)


def choose_file():
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.askopenfilename(
            title="Khatar chobi bachho",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.webp"), ("All", "*.*")])
        root.destroy()
        return path
    except Exception:
        return input("Chobir path likho: ").strip().strip('"')


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("image", nargs="?", help="khatar chobi")
    ap.add_argument("--yes", action="store_true", help="confirm na kore sorasori cholo")
    ap.add_argument("--3d", dest="three_d", action="store_true",
                    help="shesh e sorasori 3D animation dekhao")
    args = ap.parse_args()

    path = args.image or choose_file()
    if not path:
        print("Kono file bacha hoyni.")
        return

    engine = ChemEngine()
    matcher = CompoundMatcher(engine)
    ocr = get_ocr()

    info = {}
    lines = read_photo(path, ocr, debug_dir=ROOT / "output" / "photo_debug",
                       matcher=matcher, info=info)
    if info.get("rotation") not in (None, "0"):
        print(f"\nChobi ghurano chilo, nije {info['rotation']} ghuriye nilam.")
    print(f"\n{len(lines)} ta line pawa gelo:")
    if not lines:
        print("Kono lekha pawa jayni. Alo bhalo kore, kagoj shoja rekhe abar chobi tulo.")
        return

    items = collect_items(lines, matcher)
    for i, ln in enumerate(lines, 1):
        others = [c for c in ln["candidates"] if c != ln.get("best_text")][:3]
        extra = f"   (onno poRa: {', '.join(others)})" if others else ""
        print(f"  Line {i}: \"{ln.get('best_text') or ln['text']}\"{extra}")
    if args.yes:
        keyed = [(it["line"], it["match"]["key"]) for it in items if it["match"]]
    else:
        keyed = confirm_items(items, matcher, engine)

    results = analyze_page(engine, keyed)
    for result in results:
        print_result(engine, result)

    if args.three_d or (not args.yes and sys.stdin.isatty()):
        from viz.viewer import entry_for_result, run_window     # cv2 window, lazy import
        entries = [e for r in results for e in entry_for_result(engine, r)]
        if entries and (args.three_d or
                        input("\n3D animation dekhbe? [Y/n]: ").strip().lower() != "n"):
            print("3D window khulche (n/p = porer/ager, space = thamao, q = bondho)")
            run_window(entries)
    print(f"\nDebug chobi: {ROOT / 'output' / 'photo_debug'}")


if __name__ == "__main__":
    main()
''',

    "tests/test_viz.py": r'''"""Phase 4 test (3D geometry + animation + renderer). Chalao:  py tests/test_viz.py"""
import itertools
import math
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chemistry.analyzer import analyze
from chemistry.engine import ChemEngine, parse_formula
from chemistry.geometry import ELEMENTS, atom_counts, get_molecule
from viz.render import render_frame
from viz.scene import build_scene, integer_multiplier, pose
from viz.viewer import all_entries, entry_for_result, save_video

engine = ChemEngine()


def angle(a, b, c):
    v1, v2 = a - b, c - b
    return math.degrees(math.acos(np.dot(v1, v2) / np.linalg.norm(v1) / np.linalg.norm(v2)))


# ---------- 1. geometry ----------
LIMITS = {"covalent": (0.70, 2.10), "ionic": (1.60, 2.50), "coord": (1.80, 2.20),
          "hbond": (1.50, 2.10)}
for key in engine.compounds:
    mol = get_molecule(key)
    assert atom_counts(mol) == parse_formula(key), f"atom count mismatch: {key}"
    xyz = np.array([p for _, p in mol["atoms"]])
    bonded = set()
    for i, j, order, style in mol["bonds"]:
        bonded.add(frozenset((i, j)))
        d = np.linalg.norm(xyz[i] - xyz[j])
        lo, hi = LIMITS[style]
        assert lo <= d <= hi, f"{key}: {style} bond {i}-{j} = {d:.2f} A (expected {lo}-{hi})"
    for i, j in itertools.combinations(range(len(xyz)), 2):
        if frozenset((i, j)) in bonded:
            continue
        d = np.linalg.norm(xyz[i] - xyz[j])
        assert d >= 1.0, f"{key}: atoms {i},{j} overlap ({d:.2f} A)"
    assert all(el in ELEMENTS for el, _ in mol["atoms"])
print(f"geometry: {len(engine.compounds)} compounds OK")

m = get_molecule("H2O(l)")
assert abs(angle(m["atoms"][1][1], m["atoms"][0][1], m["atoms"][2][1]) - 104.5) < 0.5
m = get_molecule("CH4(g)")
assert abs(angle(m["atoms"][1][1], m["atoms"][0][1], m["atoms"][2][1]) - 109.5) < 0.5
m = get_molecule("CO2(g)")
assert abs(angle(m["atoms"][1][1], m["atoms"][0][1], m["atoms"][2][1]) - 180) < 0.5
m = get_molecule("C2H5OH(l)")                       # C-C-O ~109.5, H-C-C ~109.5
p = [x for _, x in m["atoms"]]
assert abs(angle(p[0], p[1], p[5]) - 109.5) < 0.5
assert abs(angle(p[1], p[0], p[2]) - 109.5) < 0.5
print("bond angles: OK")

# ---------- 2. scene (poromanu songkha songrokkhon) ----------
assert integer_multiplier({"a": 1}, {"b": 1.5}) == 2 and integer_multiplier({"a": 2}, {"b": 1}) == 1
entries = all_entries(engine)
n_react = len(engine.reactions)
n_decomp = sum(1 for v in engine.compounds.values() if v["dHf"] != 0)
assert len(entries) == n_react + n_decomp, (len(entries), n_react, n_decomp)
for en in entries:
    sc = en.scene
    n = len(sc.els)
    assert sc.start.shape == (n, 3) and sc.end.shape == (n, 3)
    assert np.isfinite(sc.start).all() and np.isfinite(sc.end).all()
    for bonds in (sc.bonds_r, sc.bonds_p):
        for i, j, _, _ in bonds:
            assert 0 <= i < n and 0 <= j < n and i != j
    _, ar0, ap0 = pose(sc, 0.0)
    _, ar1, ap1 = pose(sc, 1.0)
    assert ar0 == 1.0 and ap0 == 0.0 and ar1 == 0.0 and ap1 == 1.0
print(f"scenes: {len(entries)} animations (reactions + decompositions) OK")

# shesh ghorate product er bond gulo shabhabik lomba?
for en in entries:
    sc = en.scene
    for i, j, order, style in sc.bonds_p:
        if style == "covalent":
            d = np.linalg.norm(sc.end[i] - sc.end[j])
            assert 0.7 <= d <= 2.1, f"{en.info['title']}: product bond {d:.2f}"
print("product bond lengths in final frame: OK")

# ---------- 3. renderer ----------
t0 = time.time()
frames = 0
for en in entries:
    for t in (0.2, 3.0, 6.9):
        img = render_frame(en.scene, en.info, t)
        assert img.shape == (720, 960, 3) and img.dtype == np.uint8
        assert img.std() > 8, f"blank frame: {en.info['title']} t={t}"
        frames += 1
ms = (time.time() - t0) / frames * 1000
print(f"render: {frames} frames OK, {ms:.0f} ms/frame")
assert ms < 150

# AR overlay: camera size frame er upor
cam = np.full((480, 640, 3), 90, np.uint8)
over = render_frame(entries[0].scene, entries[0].info, 3.0, size=(640, 480), background=cam)
assert over.shape == (480, 640, 3) and not np.array_equal(over, cam)
print("AR overlay on camera-size frame: OK")

# video save
tmp = Path(tempfile.mkdtemp()) / "t.mp4"
try:
    save_video(entries[0], tmp, fps=10, size=(480, 360))
    assert tmp.exists() and tmp.stat().st_size > 1000
    print("video save: OK", tmp.stat().st_size, "bytes")
except RuntimeError as e:
    print("video save skipped:", e)

# ---------- 4. analyzer -> entry ----------
r = analyze(engine, ["Al(s)", "Fe2O3(s)"])
es = entry_for_result(engine, r)
assert len(es) == 1 and es[0].info["title"] == "Thermite reaction" and es[0].info["dH"] == -851.5
r = analyze(engine, ["Fe2O3(s)"])
es = entry_for_result(engine, r)
assert len(es) == 1 and es[0].info["kind"] == "endothermic" and es[0].scene.multiplier == 2
assert entry_for_result(engine, analyze(engine, ["O2(g)"])) == []
assert entry_for_result(engine, analyze(engine, [])) == []
print("analyzer -> 3D entries: OK")

print("\nALL VIZ TESTS PASSED")
''',

}


def main():
    force = "--force" in sys.argv
    root = Path(__file__).resolve().parent
    for rel, content in FILES.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and not force:
            print("Skipped (already exists):", rel)
            continue
        path.write_text(content, encoding="utf-8", newline="\n")
        print("Created:", rel)
    print("\nDone. Ekhon chalao:")
    print("  py tests/test_viz.py")
    print("  py viz/viewer.py")


if __name__ == "__main__":
    main()