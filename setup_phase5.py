"""
ChemVR-Lab Phase 5 setup: AR app (camera + card chena + tap hishab + card er opor 3D).

Chalao (D:/DIP_project folder e):
    py setup_phase5.py --force
(--force dorkar: viz/render.py, viz/viewer.py, tools/make_markers.py notun version e bodlabe)
"""
import sys
from pathlib import Path

FILES = {
    "chemistry/cardlogic.py": r'''"""
ChemVR-Lab - Kothao kon card ekshathe thakle ki hobe.

resolve(engine, card_ids, cards) -> spec dict (ba None)
  kind = reaction   : reactions.json er reaction mile gelo
         formation  : shudhu moul card, tader poromanu mile kono joug hoy (dHf theke)
         compound   : ekta joug card (bhenge dekhano hobe)
         molecule   : 2 ta ekoi diatomic moul card (jemon O + O -> O2)
         atom       : ekta moul card
         unknown    : database e nai  -> ERROR_MSG
"""
import json
from collections import Counter
from fractions import Fraction
from math import gcd

from chemistry.engine import (DATA_DIR, ELEMENT_FORMS, ERROR_MSG, DataUnavailable,
                              parse_formula, strip_state)

DIATOMIC = {"H", "O", "N", "Cl"}


def load_cards():
    """{int id: {'type',...}}"""
    with open(DATA_DIR / "cards.json", encoding="utf-8") as f:
        raw = json.load(f)["cards"]
    return {int(k): v for k, v in raw.items()}


def card_label(info):
    return info["symbol"] if info["type"] == "element" else strip_state(info["key"])


def _lcm(a, b):
    return a * b // gcd(a, b)


def _integerize(species):
    """{key: Fraction} -> ({key: int}, multiplier)"""
    den = 1
    for v in species.values():
        den = _lcm(den, Fraction(v).denominator)
    return {k: int(Fraction(v) * den) for k, v in species.items()}, den


def _fmt_ratio(r):
    return str(r.numerator) if r.denominator == 1 else f"{r.numerator}/{r.denominator}"


def resolve(engine, card_ids, cards):
    infos = [cards[i] for i in card_ids if i in cards]
    if not infos:
        return None

    # ---- ekta card ----
    if len(infos) == 1:
        c = infos[0]
        if c["type"] == "compound":
            return {"kind": "compound", "key": c["key"]}
        return {"kind": "atom", "symbol": c["symbol"]}

    # ---- species + poromanu gona ----
    species, atoms, elem_atoms, only_elements = Counter(), Counter(), Counter(), True
    for c in infos:
        if c["type"] == "compound":
            only_elements = False
            species[c["key"]] += 1
            atoms.update(parse_formula(c["key"]))
        else:
            elem_atoms[c["symbol"]] += 1
            atoms[c["symbol"]] += 1
    species = {k: Fraction(v) for k, v in species.items()}
    for el, n in elem_atoms.items():
        form = ELEMENT_FORMS[el]
        species[form] = species.get(form, Fraction(0)) + (
            Fraction(n, 2) if el in DIATOMIC else Fraction(n))

    def _need_text(rk):
        return " + ".join(f"{int(v) if Fraction(v).denominator == 1 else v} {strip_state(k)}"
                          for k, v in rk.items())

    def _reaction(r, notes):
        return {"kind": "reaction", "title": r["name"],
                "reactants": dict(r["reactants"]), "products": dict(r["products"]),
                "dH": engine.reaction_enthalpy(r["reactants"], r["products"]),
                "notes": notes}

    # ---- 1) naam deya reaction, ek-i anupat e ----
    loose = None
    for r in engine.reactions:
        rk = r["reactants"]
        if set(rk) != set(species):
            continue
        ratios = {species[k] / Fraction(rk[k]) for k in rk}
        if len(ratios) == 1:
            ratio = ratios.pop()
            return _reaction(r, [] if ratio == 1 else
                             [f"your cards = {_fmt_ratio(ratio)} x this equation"])
        loose = loose or r

    if only_elements:
        # ---- 2) ekoi diatomic moul: O + O -> O2 ----
        if len(elem_atoms) == 1:
            el = next(iter(elem_atoms))
            n = elem_atoms[el]
            if el in DIATOMIC and n % 2 == 0:
                return {"kind": "molecule", "key": ELEMENT_FORMS[el], "count": n // 2}
            if el not in DIATOMIC:
                return {"kind": "atom", "symbol": el}

        # ---- 3) poromanu mile kono joug (formation, dHf theke) ----
        for key, info in engine.compounds.items():
            if info["dHf"] == 0:
                continue
            comp = parse_formula(key)
            if set(comp) != set(atoms):
                continue
            ks = {Fraction(atoms[e], comp[e]) for e in comp}
            if len(ks) != 1 or ks.pop().denominator != 1:
                continue
            per_unit = {}
            for el, n in comp.items():
                form = ELEMENT_FORMS[el]
                per_unit[form] = per_unit.get(form, Fraction(0)) + (
                    Fraction(n, 2) if el in DIATOMIC else Fraction(n))
            reac, mult = _integerize(per_unit)
            prod = {key: mult}
            try:
                dH = engine.reaction_enthalpy(reac, prod)
            except DataUnavailable:
                continue
            notes = [f"{info['dHf']:+.1f} kJ per mol of {strip_state(key)}"] if mult != 1 else []
            return {"kind": "formation", "title": f"Formation of {strip_state(key)}",
                    "reactants": reac, "products": prod, "dH": dH, "notes": notes}

    # ---- 4) card thik, kintu anupat thik na -> balanced equation ta dekhai + hint ----
    if loose is not None:
        return _reaction(loose, [f"balanced equation needs: {_need_text(loose['reactants'])}"])

    return {"kind": "unknown", "message": ERROR_MSG}
''',

    "data/cards.json": r'''{
  "_info": "ArUco DICT_4X4_50 marker ID -> card. element = ekta poromanu. compound = tayri joug (key = compounds.json er key).",
  "cards": {
    "1":  {"type": "element", "symbol": "H"},
    "2":  {"type": "element", "symbol": "O"},
    "3":  {"type": "element", "symbol": "C"},
    "4":  {"type": "element", "symbol": "Cu"},
    "5":  {"type": "element", "symbol": "S"},
    "6":  {"type": "element", "symbol": "Na"},
    "7":  {"type": "element", "symbol": "Cl"},
    "8":  {"type": "element", "symbol": "Fe"},
    "9":  {"type": "element", "symbol": "Al"},
    "10": {"type": "element", "symbol": "Mg"},
    "11": {"type": "element", "symbol": "N"},

    "20": {"type": "compound", "key": "H2O(l)"},
    "21": {"type": "compound", "key": "CO2(g)"},
    "22": {"type": "compound", "key": "CH4(g)"},
    "23": {"type": "compound", "key": "NH3(g)"},
    "24": {"type": "compound", "key": "NaCl(s)"},
    "25": {"type": "compound", "key": "MgO(s)"},
    "26": {"type": "compound", "key": "CuO(s)"},
    "27": {"type": "compound", "key": "CuSO4(s)"},
    "28": {"type": "compound", "key": "Fe2O3(s)"},
    "29": {"type": "compound", "key": "Al2O3(s)"},
    "30": {"type": "compound", "key": "HCl(g)"},
    "31": {"type": "compound", "key": "C2H5OH(l)"},
    "32": {"type": "compound", "key": "CO(g)"},
    "33": {"type": "compound", "key": "SO2(g)"},
    "34": {"type": "compound", "key": "NO(g)"},
    "35": {"type": "compound", "key": "C2H2(g)"}
  }
}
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
def thermal_overlay(img, kind, intensity, s, tau, center, radius_px, local=False):
    """local=True: shudhu kendrer kachhe (AR overlay), pura parda tint na."""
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
    if local:
        reach = radius_px * 1.5
        x0, y0 = max(0, int(cx - reach)), max(0, int(cy - reach))
        x1, y1 = min(w, int(cx + reach)), min(h, int(cy + reach))
        if x1 <= x0 or y1 <= y0:
            return
        ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2) / reach
        glow = np.clip(1.0 - d, 0.0, 1.0) ** 1.6
        roi = img[y0:y1, x0:x1].astype(np.float32) + glow[..., None] * color * (1.1 * strength)
        img[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)
    else:
        glow = _glow_mask(w, h, cx, cy, radius_px * 1.9)
        add = glow[..., None] * color * (1.15 * strength)
        add += color * (0.12 * strength)                # pura parda halka rong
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
    ew = equation_width(scene.tokens, 0.8)
    eq_scale = 0.8 if ew <= w - 48 else max(0.4, 0.8 * (w - 48) / ew)
    ew = equation_width(scene.tokens, eq_scale)
    draw_equation(img, scene.tokens, max(24, (w - ew) // 2), 78, eq_scale, (235, 235, 235))
    for k, n in enumerate(info.get("notes", [])):
        cv2.putText(img, n, (max(24, (w - _tw(n, 0.5)) // 2), 106 + 20 * k), FONT, 0.5,
                    (170, 220, 240), 1, cv2.LINE_AA)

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
    s = 1.0 if info.get("static") else s_of_time(t)
    zr = max(zoom_radius(scene, s), 2.0)
    scale = 0.40 * min(w, h) / zr
    cx, cy = w * 0.5, h * 0.50
    yaw = yaw_offset + 0.35 * t
    mx, my = _draw_scene(img, scene, s, t, yaw, pitch, cx, cy, scale)
    intensity = float(np.clip(math.sqrt(abs(info["dH"]) / 1300.0), 0.14, 1.0))
    thermal_overlay(img, info["kind"], intensity, s, t, (mx, my), scale * zr)
    draw_hud(img, scene, info, s)
    return img


# ------------------------------------------------------------ AR overlay (camera frame er upor)
def render_overlay(img, scene, info, t, center, radius_px, yaw_offset=0.0, pitch=0.35):
    """img (camera frame) er upor, `center` e `radius_px` boro 3D animation aanke (in-place).
    Thermal glow shudhu kendrer kachhe; chhoto label (equation + dH) upore."""
    h, w = img.shape[:2]
    cx, cy = center
    s = 1.0 if info.get("static") else s_of_time(t)
    zr = max(zoom_radius(scene, s), 2.0)
    scale = radius_px * 1.25 / zr

    # pichone halka kalo choto 'disc' - jate 3D camera chobir upor-o dekha jay
    x0, y0 = max(0, int(cx - radius_px * 1.1)), max(0, int(cy - radius_px * 1.1))
    x1, y1 = min(w, int(cx + radius_px * 1.1)), min(h, int(cy + radius_px * 1.1))
    if x1 > x0 and y1 > y0:
        roi = img[y0:y1, x0:x1]
        disc = roi.copy()
        cv2.circle(disc, (int(cx - x0), int(cy - y0)), int(radius_px * 1.05), (22, 16, 14),
                   -1, cv2.LINE_AA)
        cv2.addWeighted(disc, 0.55, roi, 0.45, 0, roi)

    mx, my = _draw_scene(img, scene, s, t, yaw_offset + 0.35 * t, pitch, cx, cy, scale)
    intensity = float(np.clip(math.sqrt(abs(info["dH"]) / 1300.0), 0.14, 1.0))
    thermal_overlay(img, info["kind"], intensity, s, t, (mx, my), radius_px, local=True)

    # label: equation (upore) + dH (niche)
    kind = info["kind"]
    accent = {"exothermic": (70, 140, 255), "endothermic": (255, 200, 110)}.get(
        kind, (220, 220, 220))
    sc = 0.5
    ew = equation_width(scene.tokens, sc)
    ex = int(min(max(cx - ew / 2, 6), max(6, w - ew - 6)))
    ey = int(max(cy - radius_px * 1.12, 26))
    cv2.rectangle(img, (ex - 6, ey - 20), (ex + ew + 6, ey + 10), (18, 14, 12), -1)
    draw_equation(img, scene.tokens, ex, ey, sc, (235, 235, 235))
    dh = info["dH"]
    txt = ("no net heat change" if kind == "thermoneutral"
           else f"dH = {dh:+.0f} kJ  {'heat released' if dh < 0 else 'heat absorbed'}")
    tw = _tw(txt, 0.5, 1)
    tx = int(min(max(cx - tw / 2, 6), max(6, w - tw - 6)))
    ty = int(min(cy + radius_px * 1.12 + 18, h - 8))
    cv2.rectangle(img, (tx - 6, ty - 18), (tx + tw + 6, ty + 8), (18, 14, 12), -1)
    cv2.putText(img, txt, (tx, ty), FONT, 0.5, accent, 1, cv2.LINE_AA)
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

from chemistry.engine import ChemEngine, DataUnavailable, classify, strip_state  # noqa: E402
from chemistry.geometry import NoGeometry  # noqa: E402
from viz.render import HOLD, TOTAL, WIN, render_frame  # noqa: E402
from viz.scene import build_scene  # noqa: E402

WINDOW = "ChemVR-Lab 3D"


class Entry:
    """Ekta animation: scene + info (title, dH, kind)."""

    def __init__(self, scene, title, dH, notes=None, static=False):
        self.scene = scene
        self.info = {"title": title, "dH": dH, "kind": classify(dH),
                     "notes": list(notes or []), "static": static}


def entry_for_reaction(engine, reaction):
    res = engine.run_named(reaction)
    scene = build_scene(reaction["reactants"], reaction["products"])
    return Entry(scene, reaction["name"], res["dH"])


def entry_for_decomposition(engine, key):
    dec = engine.decomposition(key)
    scene = build_scene({key: 1}, dec["products"])
    # dekhano scene e 'multiplier' ta joug ache, tai dH o oi poriman (animation er sathe mile)
    dH = round(dec["dH"] * scene.multiplier + 0.0, 1)
    notes = ([f"{dec['dH']:+.1f} kJ per mol of {strip_state(key)}"]
             if scene.multiplier != 1 else [])
    return Entry(scene, f"Decomposition of {strip_state(key)}", dH, notes)


def entry_for_spec(engine, spec):
    """cardlogic.resolve() er spec -> Entry (ba None, kichu dekhanor na thakle)"""
    kind = spec["kind"]
    if kind in ("reaction", "formation"):
        scene = build_scene(spec["reactants"], spec["products"])
        return Entry(scene, spec["title"], spec["dH"], spec.get("notes"))
    if kind == "compound":
        return entry_for_decomposition(engine, spec["key"])
    if kind == "molecule":
        key = spec["key"]
        scene = build_scene({key: spec["count"]}, {key: spec["count"]})
        return Entry(scene, f"{strip_state(key)} molecule", 0.0,
                     ["bond formed between the cards' atoms"], static=True)
    return None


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

    "viz/ar.py": r'''"""
ChemVR-Lab - AR layer: camera te dekha card -> reaction -> card er opor 3D animation

ARSession  : card gulor ghon ghon ashar-jaoa (flicker) shamlay, card set sthir hole
             chemistry/cardlogic.resolve() chalay, animation er jonno Entry banay.
draw_ar    : camera frame er opor outline + 3D animation + HUD aanke.

Card set ta bodle gele animation abar shuru hoy. Card bhalo moto na dekha gele
grace somoy (0.6s) porjonto agertai dhore rakhe, tai animation jhapsa hoy na.
"""
import math
from collections import Counter

import cv2
import numpy as np

from chemistry.cardlogic import card_label, load_cards, resolve
from chemistry.engine import ERROR_MSG, DataUnavailable, strip_state
from chemistry.geometry import NoGeometry
from viz.render import FONT, render_overlay
from viz.viewer import entry_for_spec

OUTLINE = (255, 60, 200)
TEXT_BG = (18, 14, 12)


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class ARSession:
    def __init__(self, engine, cards=None, grace=0.6, settle=0.4):
        self.engine = engine
        self.cards = cards if cards is not None else load_cards()
        self.grace, self.settle = grace, settle
        self.history = []                 # [(time, Counter(ids))]
        self.counts = Counter()           # grace er moddhe dekha card (id -> songkha)
        self.live = []                    # ei frame er detection
        self.candidate = None
        self.cand_since = 0.0
        self.committed = ()               # sthir (id, songkha) tuple
        self.status = "empty"             # empty | anim | message
        self.entry = None
        self.spec = None
        self.message = ""
        self.t0 = 0.0
        self.anchor = None                # (cx, cy, radius_px, yaw) -- smoothed

    # ------------------------------------------------------------
    def update(self, detections, now, size):
        w, h = size
        self.live = list(detections)
        self.history.append((now, Counter(d["id"] for d in detections)))
        self.history = [(t, c) for t, c in self.history if now - t <= self.grace]
        counts = Counter()
        for _, c in self.history:
            for i, n in c.items():
                counts[i] = max(counts[i], n)
        self.counts = counts

        sig = tuple(sorted(counts.items()))
        if sig != self.candidate:
            self.candidate, self.cand_since = sig, now
        if sig != self.committed and now - self.cand_since >= self.settle:
            self._commit(sig, now)
        self._update_anchor(w, h)
        return self

    def _commit(self, sig, now):
        self.committed = sig
        self.t0 = now
        self.entry, self.spec, self.message = None, None, ""
        ids = [i for i, n in sig for _ in range(n)]
        spec = resolve(self.engine, ids, self.cards) if ids else None
        self.spec = spec
        if spec is None:
            self.status = "empty"
        elif spec["kind"] == "unknown":
            self.status, self.message = "message", spec.get("message", ERROR_MSG)
        elif spec["kind"] == "atom":
            self.status = "message"
            self.message = f"{spec['symbol']}: one atom - add more cards"
        else:
            try:
                self.entry = entry_for_spec(self.engine, spec)
            except (DataUnavailable, NoGeometry, ValueError, KeyError):
                self.entry = None
            if self.entry is None:
                self.status, self.message = "message", ERROR_MSG
            else:
                self.status = "anim"

    def _update_anchor(self, w, h):
        if not self.live:
            return
        cx = float(np.mean([d["center"][0] for d in self.live]))
        cy = float(np.mean([d["center"][1] for d in self.live]))
        side = float(np.mean([d["side"] for d in self.live]))
        lo, hi = 0.17 * min(w, h), 0.34 * min(w, h)
        rad = float(np.clip(side * 1.8, lo, hi))
        yaw = math.atan2(np.mean([math.sin(d["roll"]) for d in self.live]),
                         np.mean([math.cos(d["roll"]) for d in self.live]))
        if self.anchor is None:
            self.anchor = (cx, cy, rad, yaw)
            return
        a = 0.3
        px, py, pr, pyaw = self.anchor
        self.anchor = (px + a * (cx - px), py + a * (cy - py), pr + a * (rad - pr),
                       pyaw + a * _wrap(yaw - pyaw))

    # ------------------------------------------------------------
    def labels(self):
        """Dekha card er nam, 'H H O' -> [('2', 'H'), ('1', 'O')] jemon (count, label)"""
        return [(n, card_label(self.cards[i])) for i, n in sorted(self.counts.items())
                if i in self.cards]


# ============================================================ drawing
def _fit_scale(text, max_w, base=0.7, thick=2, floor=0.35):
    sc = base
    while sc > floor and cv2.getTextSize(text, FONT, sc, thick)[0][0] > max_w:
        sc -= 0.05
    return sc


def _label_box(img, text, x, y, scale=0.5, color=(235, 235, 235), thick=1):
    """Dark backing shoho lekha (camera chobir upor poRar jonno)."""
    (tw, th), _ = cv2.getTextSize(text, FONT, scale, thick)
    cv2.rectangle(img, (x - 5, y - th - 5), (x + tw + 5, y + 6), TEXT_BG, -1)
    cv2.putText(img, text, (x, y), FONT, scale, color, thick, cv2.LINE_AA)
    return x + tw + 10


def draw_outlines(out, detections):
    for d in detections:
        pts = np.asarray(d["pts"], dtype=np.int32).reshape(-1, 1, 2)
        cv2.polylines(out, [pts], True, OUTLINE, 2, cv2.LINE_AA)
        x, y = int(d["pts"][0][0]), int(d["pts"][0][1])
        cv2.putText(out, f"{d['label']}  {d['distance_cm']:.0f}cm", (x, max(14, y - 8)),
                    FONT, 0.5, OUTLINE, 1, cv2.LINE_AA)


def draw_ar(frame, session, now, outlines=True, hint=None):
    """Camera frame er opor AR dekhao. Return: notun image (frame bodlay na)."""
    h, w = frame.shape[:2]
    out = frame.copy()
    if outlines:
        draw_outlines(out, session.live)

    if session.status == "anim" and session.entry is not None:
        e = session.entry
        cx, cy, rad, yaw = session.anchor or (w / 2, h / 2, 0.28 * min(w, h), 0.0)
        render_overlay(out, e.scene, e.info, max(0.0, now - session.t0), (cx, cy), rad,
                       yaw_offset=yaw)
        for k, note in enumerate(e.info.get("notes", [])):
            _label_box(out, note, 10, h - 34 - 24 * k, 0.5, (170, 220, 240))
    else:
        if session.status == "message":
            text = session.message
        elif session.counts:
            text = "Reading cards..."
        else:
            text = "Show element / compound cards to the camera"
        sc = _fit_scale(text, w - 60)
        (tw, th), _ = cv2.getTextSize(text, FONT, sc, 2)
        x, y = (w - tw) // 2, int(h * 0.88)
        cv2.rectangle(out, (x - 14, y - th - 14), (x + tw + 14, y + 16), TEXT_BG, -1)
        cv2.putText(out, text, (x, y), FONT, sc, (235, 235, 235), 2, cv2.LINE_AA)

    # upor-bam: nam + dekha card
    x = _label_box(out, "ChemVR-Lab AR", 10, 22, 0.55, (255, 255, 255), 1)
    labels = session.labels()
    if labels:
        parts = [f"{n} {lab}" if n > 1 else lab for n, lab in labels]
        _label_box(out, "Cards: " + " + ".join(parts), 10, 50, 0.5, (160, 235, 255))
    if hint:
        (tw, _), _ = cv2.getTextSize(hint, FONT, 0.42, 1)
        _label_box(out, hint, max(6, w - tw - 16), h - 8, 0.42, (170, 170, 170))
    return out


# ============================================================ simulation / test helpers
def ids_for_tokens(cards, text):
    """'H,H,O' ba 'Al, Fe2O3' -> [card id]  (ID na pele ValueError)"""
    ids = []
    for tok in [t.strip() for t in text.split(",") if t.strip()]:
        low = tok.lower()
        found = None
        for cid, info in sorted(cards.items()):
            names = {card_label(info).lower()}
            if info["type"] == "compound":
                names.add(info["key"].lower())
            if low in names:
                found = cid
                break
        if found is None:
            raise ValueError(f"Card pawa jayni: '{tok}'")
        ids.append(found)
    return ids


def simulated_detections(ids, size):
    """Camera chhara test: card gulo ekta line e saja ache bhebe nakol detection."""
    w, h = size
    n = max(len(ids), 1)
    side = float(min(96, (w - 60) / n * 0.7))
    gap = side * 1.5
    cy = h * 0.55
    dets = []
    for k, cid in enumerate(ids):
        cx = w / 2 + (k - (n - 1) / 2) * gap
        s = side / 2
        pts = np.array([[cx - s, cy - s], [cx + s, cy - s], [cx + s, cy + s], [cx - s, cy + s]])
        dets.append({"id": cid, "label": "", "pts": pts, "center": (cx, cy), "side": side,
                     "roll": 0.0, "distance_cm": 30.0, "tilt_deg": 0.0})
    return dets


def synthetic_background(w, h, seed=1):
    """Camera na thakle: desk-er moto halka rong-er pichhon."""
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    base = np.array([105, 132, 150], np.float32) * (0.78 + 0.30 * y)
    img = np.broadcast_to(base, (h, w, 3)).copy()
    noise = cv2.GaussianBlur(rng.normal(0, 7, (h, w)).astype(np.float32), (0, 0), 2.0)
    return np.clip(img + noise[..., None], 0, 255).astype(np.uint8)
''',

    "vision/card_detector.py": r'''"""
ChemVR-Lab - Card detector (live camera frame theke ArUco card chena)

DIP steps:
  BGR -> gray -> Gaussian blur -> CLAHE (alo shoman) -> ArUco (threshold + contour + decode)
  -> solvePnP (perspective/geometric transformation) -> doori, kon (roll, tilt)

Ekoi card (jemon duto H) duto alada marker hishebe ashe, tai ek ID ekadhikbar paoa jay.
Doori hishab: camera calibrate kora nai, tai focal ~ 0.8 x chobir width dhora hoyeche.
Tai doori ANUMANIK (kisu % bhul hote pare). Marker er asol maap MARKER_CM e dao.
"""
import math

import cv2
import numpy as np

from chemistry.cardlogic import card_label, load_cards

ARUCO_DICT = cv2.aruco.DICT_4X4_50
MARKER_CM = 4.8          # print kora marker er (kalo borderer) bhitorer maap, cm


def make_detect_fn(dictionary_id=ARUCO_DICT):
    """OpenCV 5.x / 4.7+ er ArucoDetector, na hole purono API."""
    if not hasattr(cv2, "aruco"):
        raise RuntimeError("cv2.aruco nai: 'py -m pip install opencv-contrib-python'")
    dictionary = cv2.aruco.getPredefinedDictionary(dictionary_id)
    if hasattr(cv2.aruco, "ArucoDetector"):
        params = cv2.aruco.DetectorParameters()
        try:
            params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
        except AttributeError:
            pass
        det = cv2.aruco.ArucoDetector(dictionary, params)

        def detect(gray):
            corners, ids, _ = det.detectMarkers(gray)
            return corners, ids
    else:
        params = cv2.aruco.DetectorParameters_create()

        def detect(gray):
            corners, ids, _ = cv2.aruco.detectMarkers(gray, dictionary, parameters=params)
            return corners, ids
    return detect


class CardDetector:
    def __init__(self, cards=None, marker_cm=MARKER_CM):
        self.cards = cards if cards is not None else load_cards()
        self._detect = make_detect_fn()
        self.marker_cm = marker_cm
        self._clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        self.gray_eq = None

    def preprocess(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        eq = self._clahe.apply(cv2.GaussianBlur(gray, (3, 3), 0))
        self.gray_eq = eq
        return gray, eq

    def detect(self, frame):
        """Return [{'id','label','pts','center','side','roll','distance_cm','tilt_deg'}]
        (card er kromo: bam theke dane)"""
        gray, eq = self.preprocess(frame)
        found = []                                     # (id, pts4x2)
        for img in (eq, gray):                         # duto chobi e khuje milano
            corners, ids = self._detect(img)
            if ids is None:
                continue
            for c, i in zip(corners, ids.ravel()):
                i = int(i)
                if i not in self.cards:
                    continue
                pts = np.asarray(c, dtype=np.float64).reshape(4, 2)
                ctr = pts.mean(axis=0)
                side = np.mean([np.linalg.norm(pts[(k + 1) % 4] - pts[k]) for k in range(4)])
                # ekoi ID, ekoi jayga -> ager pass e e pawa gese
                if any(j == i and np.linalg.norm(ctr - q.mean(axis=0)) < 0.6 * side
                       for j, q in found):
                    continue
                found.append((i, pts))
        h, w = frame.shape[:2]
        dets = [self._describe(i, pts, w, h) for i, pts in found]
        return sorted(dets, key=lambda d: d["center"][0])

    def _describe(self, cid, pts, w, h):
        edges = [np.linalg.norm(pts[(k + 1) % 4] - pts[k]) for k in range(4)]
        side = float(np.mean(edges))
        top = pts[1] - pts[0]
        roll = math.atan2(top[1], top[0])             # chobir tolay card er ghurno (radian)
        f = 0.8 * w
        dist, tilt = f * self.marker_cm / max(side, 1e-6), 0.0
        pose = self._pose(pts, f, w, h)
        if pose:
            dist, tilt = pose
        return {"id": cid, "label": card_label(self.cards[cid]), "pts": pts,
                "center": tuple(float(v) for v in pts.mean(axis=0)), "side": side,
                "roll": roll, "distance_cm": float(dist), "tilt_deg": float(tilt)}

    def _pose(self, pts, f, w, h):
        K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]], dtype=np.float64)
        s = self.marker_cm / 2.0
        obj = np.array([[-s, s, 0], [s, s, 0], [s, -s, 0], [-s, -s, 0]], dtype=np.float64)
        try:
            ok, rvec, tvec = cv2.solvePnP(obj, pts, K, None,
                                          flags=cv2.SOLVEPNP_IPPE_SQUARE)
        except cv2.error:
            return None
        if not ok:
            return None
        R, _ = cv2.Rodrigues(rvec)
        dist = float(np.linalg.norm(tvec))
        tilt = math.degrees(math.acos(min(1.0, abs(float(R[2, 2])))))
        return dist, tilt
''',

    "tools/make_markers.py": r'''"""
ArUco marker generator (card er jonno). Card list: data/cards.json
Chalao:  py tools/make_markers.py
Output:
  markers/marker_01_H.png ...           proti card ekta chhobi
  markers/sheet_1.png, sheet_2.png ...  chhapar jonno (proti page e 9 ta card)
Print korar somoy 'Actual size / 100%' dio (scale koro na), tarpor kete nao.
Dictionary: DICT_4X4_50.   Element card = ekta poromanu (2 ta H = H2 / 2 ta H + 1 ta O = H2O).
Ekoi card ekadhik lagle (jemon duto H) ekoi page ta duto kete nao ba duibar chhapo.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from chemistry.cardlogic import card_label, load_cards  # noqa: E402

ARUCO_DICT = cv2.aruco.DICT_4X4_50
MARKER_PX = 400
BORDER = 80          # shada margin (detect korar jonno dorkar)

out = Path(__file__).resolve().parent.parent / "markers"
out.mkdir(exist_ok=True)
dictionary = cv2.aruco.getPredefinedDictionary(ARUCO_DICT)


def make_marker(mid):
    if hasattr(cv2.aruco, "generateImageMarker"):
        return cv2.aruco.generateImageMarker(dictionary, mid, MARKER_PX)
    img = np.zeros((MARKER_PX, MARKER_PX), np.uint8)       # purono API
    cv2.aruco.drawMarker(dictionary, mid, MARKER_PX, img, 1)
    return img


def make_card(mid, label):
    m = make_marker(mid)
    canvas = np.full((MARKER_PX + 2 * BORDER + 60, MARKER_PX + 2 * BORDER), 255, np.uint8)
    canvas[BORDER:BORDER + MARKER_PX, BORDER:BORDER + MARKER_PX] = m
    text = f"{label}  (ID {mid})"
    scale = 1.3
    while cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, 3)[0][0] > canvas.shape[1] - 40:
        scale -= 0.05
    cv2.putText(canvas, text, (20, MARKER_PX + BORDER + 45),
                cv2.FONT_HERSHEY_SIMPLEX, scale, 0, 3)
    return canvas


cards = []
for mid, info in sorted(load_cards().items()):
    label = card_label(info)
    card = make_card(mid, label)
    path = out / f"marker_{mid:02d}_{label.replace('.', '_')}.png"
    cv2.imwrite(str(path), card)
    cards.append(card)
    print("Saved:", path)

# ---- chhapar page (A4, 150 dpi = 1240 x 1754 px; cell 400 x 443 -> marker ~4.8 cm) ----
PAGE_W, PAGE_H, CELL_W, CELL_H, COLS, ROWS = 1240, 1754, 400, 443, 3, 3
per_page = COLS * ROWS
for p in range(0, len(cards), per_page):
    page = np.full((PAGE_H, PAGE_W), 255, np.uint8)
    for k, card in enumerate(cards[p:p + per_page]):
        r, c = divmod(k, COLS)
        small = cv2.resize(card, (CELL_W - 8, CELL_H - 8), interpolation=cv2.INTER_AREA)
        x0, y0 = 20 + c * CELL_W, 60 + r * CELL_H
        page[y0 + 4:y0 + 4 + small.shape[0], x0 + 4:x0 + 4 + small.shape[1]] = small
        cv2.rectangle(page, (x0, y0), (x0 + CELL_W - 1, y0 + CELL_H - 1), 170, 1)
    sheet = out / f"sheet_{p // per_page + 1}.png"
    cv2.imwrite(str(sheet), page)
    print("Saved:", sheet)
''',

    "ar_app.py": r'''"""
ChemVR-Lab - AR app (camera + card chena + Hess's Law + card er opor 3D animation)

Chalao:
    py ar_app.py                          # live camera
    py ar_app.py --camera 1               # onno camera
    py ar_app.py --sim H,H,O              # card chhara, nakol card (camera thakle tar opor)
    py ar_app.py --image cards.jpg        # card er chobi theke
    py ar_app.py --sim Al,Fe2O3 --save demo.mp4 --seconds 9    # video file (report er jonno)

Key:  q = bondho   s = screenshot   r = animation abar   d = DIP chhobi (CLAHE/threshold/edges)
Card: tools/make_markers.py diye chhapo (markers/sheet_*.png). Card list: data/cards.json
"""
import argparse
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from chemistry.cardlogic import load_cards  # noqa: E402
from chemistry.engine import ChemEngine  # noqa: E402
from viz.ar import (ARSession, draw_ar, ids_for_tokens, simulated_detections,  # noqa: E402
                    synthetic_background)

WINDOW = "ChemVR-Lab AR"
MAX_W = 960
HINT = "q quit  s shot  r replay  d DIP"


def fit_width(frame, max_w=MAX_W):
    h, w = frame.shape[:2]
    if w <= max_w:
        return frame
    return cv2.resize(frame, (max_w, int(h * max_w / w)), interpolation=cv2.INTER_AREA)


def open_camera(index):
    for backend in (cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY):
        cap = cv2.VideoCapture(index, backend)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            return cap
        cap.release()
    return None


def load_image(path):
    img = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise SystemExit(f"Chobi pora jayni: {path}")
    return fit_width(img)


def step(frame, now, detector, session, sim_ids, hint=HINT):
    """Ek frame: detect -> session -> draw."""
    h, w = frame.shape[:2]
    if sim_ids is not None:
        dets = simulated_detections(sim_ids, (w, h))
    else:
        dets = detector.detect(frame)
    session.update(dets, now, (w, h))
    return draw_ar(frame, session, now, hint=hint)


def show_dip(detector, on):
    names = ("DIP 1: CLAHE gray", "DIP 2: adaptive threshold", "DIP 3: Canny edges")
    if not on or detector is None or detector.gray_eq is None:
        for n in names:
            try:
                cv2.destroyWindow(n)
            except cv2.error:
                pass
        return
    eq = detector.gray_eq
    cv2.imshow(names[0], eq)
    cv2.imshow(names[1], cv2.adaptiveThreshold(eq, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                               cv2.THRESH_BINARY_INV, 31, 7))
    cv2.imshow(names[2], cv2.Canny(eq, 60, 150))


def run_live(args, detector, session, sim_ids):
    cap = None if args.no_camera else open_camera(args.camera)
    if cap is None:
        if sim_ids is None and not args.image:
            print("Camera khola jayni. --camera 1 diye dekho, ba --sim H,H,O ba --image file diye chalao.")
            return
        print("Camera pawa jayni, nakol pichhon use korchi.")
    still = load_image(args.image) if args.image else None
    cv2.namedWindow(WINDOW)
    frame_no, dip = 0, False
    while True:
        frame_no += 1
        if still is not None:
            frame = still
        elif cap is not None:
            ok, frame = cap.read()
            if not ok:
                print("Camera theke frame ashche na.")
                break
            frame = fit_width(frame)
        else:
            frame = synthetic_background(960, 540)
        now = time.time()
        out = step(frame, now, detector, session, sim_ids)
        cv2.imshow(WINDOW, out)
        if dip:
            show_dip(detector, True)
        key = cv2.waitKey(1) & 0xFF
        closed = frame_no > 15 and cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1
        if key == ord("q") or closed:
            break
        if key == ord("s"):
            (ROOT / "screenshots").mkdir(exist_ok=True)
            path = ROOT / "screenshots" / f"ar_{int(now)}.png"
            cv2.imencode(".png", out)[1].tofile(str(path))
            print("Saved:", path)
        elif key == ord("r"):
            session.t0 = now
        elif key == ord("d"):
            dip = not dip
            show_dip(detector, dip)
    if cap is not None:
        cap.release()
    cv2.destroyAllWindows()


def run_save(args, detector, session, sim_ids):
    """Window chhara video: pichhon = --image ba nakol desk. Somoy = frame/fps (nirdharito)."""
    still = load_image(args.image) if args.image else synthetic_background(960, 540)
    h, w = still.shape[:2]
    fps = 30
    writer = cv2.VideoWriter(str(args.save), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    if not writer.isOpened():
        raise SystemExit("Video file khola jayni (codec problem).")
    for k in range(int(args.seconds * fps)):
        writer.write(step(still, k / fps, detector, session, sim_ids, hint=None))
    writer.release()
    print("Saved:", args.save)


def main():
    ap = argparse.ArgumentParser(description="ChemVR-Lab AR")
    ap.add_argument("--camera", type=int, default=0, help="camera number (default 0)")
    ap.add_argument("--no-camera", action="store_true", help="camera bebohar koro na")
    ap.add_argument("--sim", metavar="CARDS", help="nakol card, jemon H,H,O ba Al,Fe2O3")
    ap.add_argument("--image", metavar="FILE", help="live camera er bodole ekta chobi")
    ap.add_argument("--save", metavar="FILE.mp4", help="window na khule video save koro")
    ap.add_argument("--seconds", type=float, default=9.0, help="--save er dorghyo")
    args = ap.parse_args()

    engine = ChemEngine()
    cards = load_cards()
    session = ARSession(engine, cards)
    sim_ids = None
    if args.sim:
        try:
            sim_ids = ids_for_tokens(cards, args.sim)
        except ValueError as e:
            raise SystemExit(str(e))
    detector = None
    if sim_ids is None:
        from vision.card_detector import CardDetector
        detector = CardDetector(cards)

    if args.save:
        run_save(args, detector, session, sim_ids)
    else:
        run_live(args, detector, session, sim_ids)


if __name__ == "__main__":
    main()
''',

    "tests/test_ar.py": r'''"""Phase 5 test (card detector + AR session + AR drawing + ar_app). Chalao:  py tests/test_ar.py"""
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from chemistry.cardlogic import card_label, load_cards, resolve
from chemistry.engine import ELEMENT_FORMS, ERROR_MSG, ChemEngine
from chemistry.geometry import get_molecule
from vision.card_detector import MARKER_CM, CardDetector
from viz import render
from viz.ar import (ARSession, draw_ar, ids_for_tokens, simulated_detections,
                    synthetic_background)
from viz.viewer import entry_for_spec

engine = ChemEngine()
cards = load_cards()
ID = {card_label(v): k for k, v in cards.items()}          # 'H' -> 1, 'Fe2O3' -> 28


# ---------- 1. card table ----------
assert len(cards) == len(set(cards)) and all(0 <= i < 50 for i in cards), "bad marker ids"
for cid, info in cards.items():
    if info["type"] == "element":
        assert info["symbol"] in ELEMENT_FORMS, info
    else:
        assert info["key"] in engine.compounds, info
        get_molecule(info["key"])                              # 3D geometry ache
        spec = resolve(engine, [cid], cards)
        assert spec["kind"] == "compound" and entry_for_spec(engine, spec) is not None
print(f"cards: {len(cards)} card OK (element + compound)")


# ---------- 2. card detector (nakol camera chobi) ----------
dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)


def marker_img(mid, px=200):
    if hasattr(cv2.aruco, "generateImageMarker"):
        return cv2.aruco.generateImageMarker(dictionary, mid, px)
    img = np.zeros((px, px), np.uint8)
    cv2.aruco.drawMarker(dictionary, mid, px, img, 1)
    return img


def camera_frame(placements, size=(960, 540), blur=0.0, noise=3.0, seed=0):
    """placements: [(id, cx_cm, cy_cm, dist_cm, roll_deg, tilt_deg)] -> pinhole projection."""
    w, h = size
    f = 0.8 * w
    K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1.0]])
    frame = synthetic_background(w, h, seed)
    for mid, tx, ty, dist, roll, tilt in placements:
        m = marker_img(mid, 200)
        patch = np.full((300, 300), 255, np.uint8)                 # shada kinara shoho
        patch[50:250, 50:250] = m
        patch = cv2.cvtColor(patch, cv2.COLOR_GRAY2BGR)
        half = 1.5 * MARKER_CM / 2
        obj = np.array([[-half, -half, 0], [half, -half, 0], [half, half, 0], [-half, half, 0]])
        r, t = math.radians(roll), math.radians(tilt)
        Rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
        cam = (Rz @ Rx @ obj.T).T + np.array([tx, ty, dist])
        proj = (K @ cam.T).T
        dst = (proj[:, :2] / proj[:, 2:3]).astype(np.float32)
        H = cv2.getPerspectiveTransform(np.float32([[0, 0], [299, 0], [299, 299], [0, 299]]), dst)
        warped = cv2.warpPerspective(patch, H, (w, h), flags=cv2.INTER_LINEAR)
        mask = cv2.warpPerspective(np.full((300, 300), 255, np.uint8), H, (w, h))
        frame[mask > 128] = warped[mask > 128]
    if blur:
        frame = cv2.GaussianBlur(frame, (0, 0), blur)
    n = np.random.default_rng(seed + 1).normal(0, noise, frame.shape)
    return np.clip(frame.astype(np.float32) + n, 0, 255).astype(np.uint8)


det = CardDetector(cards)
frame = camera_frame([(ID["H"], -9, 0, 30, 0, 0), (ID["O"], 0, 0, 30, 0, 0),
                      (ID["Fe2O3"], 9, 0, 30, 0, 0)])
found = det.detect(frame)
assert [d["id"] for d in found] == [ID["H"], ID["O"], ID["Fe2O3"]], [d["id"] for d in found]
assert [d["label"] for d in found] == ["H", "O", "Fe2O3"]
for d in found:
    assert 27 <= d["distance_cm"] <= 33, d["distance_cm"]               # 30 cm +- 10%
print("detector: 3 cards, distance", [round(d["distance_cm"]) for d in found], "cm OK")

# kon + doori: ghurano, tilted, kache/dure, blurry
for roll, tilt, dist in ((25, 0, 30), (-40, 35, 28), (70, 20, 45), (0, 0, 20)):
    f = camera_frame([(ID["Cu"], 2, -1, dist, roll, tilt)], blur=1.0, noise=5.0)
    d = det.detect(f)
    assert len(d) == 1 and d[0]["id"] == ID["Cu"], (roll, tilt, dist, d)
    ang = math.degrees(d[0]["roll"])
    assert abs(((ang - roll + 180) % 360) - 180) < 6 or abs(((ang + roll + 180) % 360) - 180) < 6, \
        (roll, ang)
    assert abs(d[0]["distance_cm"] - dist) / dist < 0.12, (dist, d[0]["distance_cm"])
    assert abs(d[0]["tilt_deg"] - tilt) < 14, (tilt, d[0]["tilt_deg"])
print("detector: rotation / tilt / distance / blur OK")

# ekoi card duibar (duto H), ar notun card kora nai
f = camera_frame([(ID["H"], -6, 0, 30, 0, 0), (ID["H"], 6, 0, 30, 10, 0), (ID["O"], 0, 6, 32, 0, 0)])
d = det.detect(f)
assert sorted(x["id"] for x in d) == sorted([ID["H"], ID["H"], ID["O"]]), [x["id"] for x in d]
assert det.detect(synthetic_background(960, 540)) == []
print("detector: duplicate H cards + empty scene OK")

# marker file gulo asol print theke detect hoy? (tools/make_markers.py chalaleo cholbe)
mk = ROOT / "markers" / "marker_01_H.png"
if mk.exists():
    img = cv2.imread(str(mk))
    page = np.full((720, 800, 3), 200, np.uint8)
    page[40:40 + img.shape[0], 100:100 + img.shape[1]] = img
    assert [x["id"] for x in det.detect(page)] == [1]
    print("detector: printed marker file OK")


# ---------- 3. session: card set -> kon reaction ----------
def run_session(names, seconds=1.2, size=(960, 540), fps=30):
    s = ARSession(engine, cards)
    ids = ids_for_tokens(cards, names)
    for k in range(int(seconds * fps)):
        s.update(simulated_detections(ids, size), k / fps, size)
    return s


s = run_session("H,H,O")
assert s.status == "anim" and s.entry.info["title"] == "Water formation", s.entry and s.entry.info
assert abs(s.entry.info["dH"] - (-571.6)) < 0.2 and s.entry.info["kind"] == "exothermic"
s = run_session("Al,Fe2O3")
assert s.entry.info["title"] == "Thermite reaction" and s.entry.info["dH"] == -851.5
s = run_session("Fe2O3")
assert s.status == "anim" and s.entry.info["kind"] == "endothermic"      # bhenge moul
s = run_session("CuSO4,H2O,H2O,H2O,H2O,H2O")
assert s.status == "anim" and s.entry.info["dH"] < 0, s.entry and s.entry.info
s = run_session("O,O")                                                    # O + O -> O2
assert s.status == "anim" and s.spec["kind"] == "molecule", s.spec
s = run_session("H")
assert s.status == "message" and "one atom" in s.message
s = run_session("Na,Mg")
assert s.status == "message" and s.message == ERROR_MSG, (s.status, s.message)
s = run_session("H", seconds=0.2)                                         # ekhono sthir hoy ni
assert s.status == "empty"
print("session: card set -> reaction (water, thermite, decomposition, O2, errors) OK")

# flicker: card 0.3s onuposthit -> animation restart hoy na
s = ARSession(engine, cards)
ids = ids_for_tokens(cards, "Al,Fe2O3")
t0 = None
for k in range(150):
    now = k / 30
    visible = not (60 <= k < 69)                      # 0.3 sec gayeb
    s.update(simulated_detections(ids, (960, 540)) if visible else [], now, (960, 540))
    if t0 is None and s.status == "anim":
        t0 = s.t0
assert s.status == "anim" and s.t0 == t0, "flicker e animation restart hoyeche"
# card shorale: shesh e empty
for k in range(150, 200):
    s.update([], k / 30, (960, 540))
assert s.status == "empty" and s.entry is None
# card set bodlale notun animation
for k in range(200, 260):
    s.update(simulated_detections(ids_for_tokens(cards, "H,H,O"), (960, 540)), k / 30, (960, 540))
assert s.entry.info["title"] == "Water formation" and s.t0 > t0
print("session: flicker stable, remove, change OK")

# anchor: card jekhane, animation sekhane (smooth)
s = ARSession(engine, cards)
for k in range(60):
    dets = simulated_detections(ids_for_tokens(cards, "H,H,O"), (960, 540))
    for dd in dets:
        dd["center"] = (dd["center"][0] + 200, dd["center"][1] - 100)
    s.update(dets, k / 30, (960, 540))
assert abs(s.anchor[0] - (480 + 200)) < 6 and abs(s.anchor[1] - (297 - 100)) < 6, s.anchor
print("session: anchor follows cards OK")

# ---------- 4. AR drawing ----------
bg = synthetic_background(960, 540)
outs = {}
for name in ("", "H", "H,H,O", "Al,Fe2O3", "Na,Mg", "Fe2O3", "O,O"):
    s = run_session(name, seconds=3.0) if name else run_session("H", seconds=0.1)
    frame = draw_ar(bg, s, 2.9)
    assert frame.shape == bg.shape and frame.dtype == np.uint8
    assert not np.array_equal(frame, bg)
    outs[name] = frame
assert np.array_equal(bg, synthetic_background(960, 540)), "draw_ar background e likhe feleche"
t0 = time.time()
s = run_session("Al,Fe2O3", seconds=2.0)
for k in range(30):
    draw_ar(bg, s, 2.0 + k / 30)
ms = (time.time() - t0) / 30 * 1000
print(f"AR draw: 7 states OK, {ms:.0f} ms/frame (960x540)")
assert ms < 120

# card ghorle cache baro na (memory leak check)
n0 = len(render._cache)
s = run_session("Al,Fe2O3", seconds=1.0)
for k in range(60):
    for dd in s.live:
        dd["center"] = (dd["center"][0] + 3, dd["center"][1] + 1)
    s.update(s.live, 2.0 + k / 30, (960, 540))
    draw_ar(bg, s, 2.0 + k / 30)
assert len(render._cache) - n0 <= 2, "render cache baRche"
print("AR draw: no cache growth while cards move OK")

# ---------- 5. ar_app CLI (window chhara) ----------
tmp = Path(tempfile.mkdtemp())
cam_img = camera_frame([(ID["Al"], -8, 0, 28, 5, 0), (ID["Fe2O3"], 8, 0, 28, -5, 0)])
cv2.imencode(".png", cam_img)[1].tofile(str(tmp / "cards.png"))
for args, name in (
    (["--sim", "H,H,O", "--seconds", "3"], "sim.mp4"),
    (["--image", str(tmp / "cards.png"), "--seconds", "3"], "img.mp4"),
):
    out = tmp / name
    r = subprocess.run([sys.executable, str(ROOT / "ar_app.py"), *args, "--save", str(out)],
                       capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stderr[-800:]
    assert out.exists() and out.stat().st_size > 5000, (name, out.stat().st_size)
cap = cv2.VideoCapture(str(tmp / "img.mp4"))
cap.set(cv2.CAP_PROP_POS_FRAMES, 70)
ok, last = cap.read()
assert ok and not np.array_equal(last, cam_img)
bad = subprocess.run([sys.executable, str(ROOT / "ar_app.py"), "--sim", "Xx", "--save",
                      str(tmp / "x.mp4")], capture_output=True, text=True)
assert bad.returncode != 0 and "pawa jayni" in (bad.stderr + bad.stdout)
print("ar_app CLI: --sim / --image / --save OK")

print("\nALL AR TESTS PASSED")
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
    print("  py tests/test_ar.py")
    print("  py tools/make_markers.py")
    print("  py ar_app.py --sim H,H,O")
    print("  py ar_app.py")


if __name__ == "__main__":
    main()