"""
ChemVR-Lab Phase 6 setup: bangla voice + electron megh (s,p,d,f orbital).

Chalao (D:/DIP_project folder e):
    py setup_phase6.py --force
(--force dorkar: viz/ar.py, ar_app.py, tests/test_ar.py notun version e bodlabe)
"""
import sys
from pathlib import Path

FILES = {
    "chemistry/orbitals.py": r'''"""
ChemVR-Lab - Electron cloud (orbital) er gonit o tottho.

Hydrogen-moto (Z = 1) orbital: psi = R_nl(r) * Y_lm(angle).  |psi|^2 = ekhane elektron
pawar shombhabyota ('ghonotto').  Onno poromanur jonno eta SCHEMATIC (shape thik, size noy).

ORBITALS[...]  : s, p, d, f block er orbital (nam, n, l, akriti, udahoron moul)
sample_cloud() : |psi|^2 onujayi ranDom bindu (electron er 'megh')
ELEMENTS       : 11 ta element card er shesh (valence) orbital + electron configuration
"""
import numpy as np

# ------------------------------------------------------------------ radial
def _laguerre(k, alpha, x):
    """Generalized Laguerre L_k^(alpha)(x)  (recurrence)"""
    if k == 0:
        return np.ones_like(x)
    l0, l1 = np.ones_like(x), 1.0 + alpha - x
    for j in range(1, k):
        l0, l1 = l1, ((2 * j + 1 + alpha - x) * l1 - (j + alpha) * l0) / (j + 1)
    return l1


def radial(n, l, r):
    """R_nl(r) (a0 ekoke, normalize chhara -- ghonotto-r anupat-i dorkar)"""
    rho = 2.0 * np.asarray(r, dtype=np.float64) / n
    return rho ** l * np.exp(-rho / 2.0) * _laguerre(n - l - 1, 2 * l + 1, rho)


# ------------------------------------------------------------------ angular (real harmonics)
ANGULAR = {
    "s": lambda x, y, z, r: np.ones_like(r),
    "x": lambda x, y, z, r: x / r,
    "y": lambda x, y, z, r: y / r,
    "z": lambda x, y, z, r: z / r,
    "z2": lambda x, y, z, r: (3 * z * z - r * r) / (r * r),
    "xz": lambda x, y, z, r: x * z / (r * r),
    "yz": lambda x, y, z, r: y * z / (r * r),
    "xy": lambda x, y, z, r: x * y / (r * r),
    "x2-y2": lambda x, y, z, r: (x * x - y * y) / (r * r),
    "z3": lambda x, y, z, r: z * (5 * z * z - 3 * r * r) / r ** 3,
    "xz2": lambda x, y, z, r: x * (5 * z * z - r * r) / r ** 3,
    "yz2": lambda x, y, z, r: y * (5 * z * z - r * r) / r ** 3,
    "z(x2-y2)": lambda x, y, z, r: z * (x * x - y * y) / r ** 3,
    "xyz": lambda x, y, z, r: x * y * z / r ** 3,
    "x(x2-3y2)": lambda x, y, z, r: x * (x * x - 3 * y * y) / r ** 3,
    "y(3x2-y2)": lambda x, y, z, r: y * (3 * x * x - y * y) / r ** 3,
}

SHAPES = {
    "s": ("a sphere", "গোলকের মতো"),
    "p": ("a dumbbell: two lobes along one axis",
          "ডাম্বেলের মতো, একটি অক্ষ বরাবর দুটি পাপড়ি"),
    "z2": ("two lobes on the z axis and a ring (donut) around the middle",
           "z অক্ষ বরাবর দুটি পাপড়ি আর মাঝখানে একটি বলয়"),
    "d": ("a four-leaf clover: four lobes", "চার পাপড়ির ক্লোভারের মতো"),
    "f": ("complex: many lobes (6 to 8) and rings",
          "জটিল আকৃতি, অনেকগুলো পাপড়ি ও বলয়"),
}

BLOCK_ORDER = ["s", "p", "d", "f"]
_S_EX = {1: [("H", "1s1")], 2: [("Li", "[He] 2s1")],
         3: [("Na", "[Ne] 3s1"), ("Mg", "[Ne] 3s2")]}
_P_EX = {2: [("C", "[He] 2s2 2p2"), ("O", "[He] 2s2 2p4")],
         3: [("Cl", "[Ne] 3s2 3p5"), ("S", "[Ne] 3s2 3p4")]}
_D_EX = [("Fe", "[Ar] 3d6 4s2"), ("Cu", "[Ar] 3d10 4s1")]
_F_EX = [("Ce", "[Xe] 4f1 5d1 6s2"), ("Nd", "[Xe] 4f4 6s2")]


def _orb(name, n, l, ang, block, shape_key, examples):
    return {"name": name, "n": n, "l": l, "ang": ang, "block": block,
            "shape_en": SHAPES[shape_key][0], "shape_bn": SHAPES[shape_key][1],
            "examples": examples, "radial_nodes": n - l - 1, "angular_nodes": l}


BLOCKS = {
    "s": [_orb(f"{n}s", n, 0, "s", "s", "s", _S_EX[n]) for n in (1, 2, 3)],
    "p": [_orb("2px", 2, 1, "x", "p", "p", _P_EX[2]), _orb("2py", 2, 1, "y", "p", "p", _P_EX[2]),
          _orb("2pz", 2, 1, "z", "p", "p", _P_EX[2]), _orb("3pz", 3, 1, "z", "p", "p", _P_EX[3])],
    "d": [_orb("3dz2", 3, 2, "z2", "d", "z2", _D_EX), _orb("3dxy", 3, 2, "xy", "d", "d", _D_EX),
          _orb("3dx2-y2", 3, 2, "x2-y2", "d", "d", _D_EX), _orb("3dxz", 3, 2, "xz", "d", "d", _D_EX),
          _orb("3dyz", 3, 2, "yz", "d", "d", _D_EX)],
    "f": [_orb("4f" + a, 4, 3, a, "f", "f", _F_EX)
          for a in ("z3", "xz2", "yz2", "z(x2-y2)", "xyz", "x(x2-3y2)", "y(3x2-y2)")],
}
ORBITALS = {o["name"]: o for b in BLOCK_ORDER for o in BLOCKS[b]}

# element card -> shesh (valence) orbital (protinidhi), block, electron configuration
ELEMENTS = {
    "H": ("s", "1s", "1s1"), "Na": ("s", "3s", "[Ne] 3s1"), "Mg": ("s", "3s", "[Ne] 3s2"),
    "C": ("p", "2pz", "[He] 2s2 2p2"), "N": ("p", "2pz", "[He] 2s2 2p3"),
    "O": ("p", "2pz", "[He] 2s2 2p4"), "Al": ("p", "3pz", "[Ne] 3s2 3p1"),
    "S": ("p", "3pz", "[Ne] 3s2 3p4"), "Cl": ("p", "3pz", "[Ne] 3s2 3p5"),
    "Fe": ("d", "3dz2", "[Ar] 3d6 4s2"), "Cu": ("d", "3dz2", "[Ar] 3d10 4s1"),
}


# ------------------------------------------------------------------ sampling
_cache = {}


def sample_cloud(name, count=14000, grid=84, seed=0):
    """|psi|^2 theke 'count' ta bindu. Return dict:
       pts (N,3) float32, ~[-1,1] (rmax e normalize), dens (N) 0..1, sign (N) +-1, rmax (a0)"""
    key = (name, count, grid, seed)
    if key in _cache:
        return _cache[key]
    orb = ORBITALS[name]
    n, l = orb["n"], orb["l"]
    rs = np.linspace(1e-4, 4.0 * n * n + 12.0, 4000)
    P = rs ** 2 * radial(n, l, rs) ** 2
    c = np.cumsum(P)
    c /= c[-1]
    rmax = float(rs[min(np.searchsorted(c, 0.995), len(rs) - 1)])      # 99.5% elektron bhitore

    ax = ((np.arange(grid) + 0.5) / grid * 2.0 - 1.0) * rmax
    X, Y, Z = np.meshgrid(ax, ax, ax, indexing="ij")
    r = np.maximum(np.sqrt(X * X + Y * Y + Z * Z), 1e-6)
    psi = radial(n, l, r) * ANGULAR[orb["ang"]](X, Y, Z, r)
    dens = psi * psi
    p = dens.ravel()
    p = p / p.sum()
    rng = np.random.default_rng(seed)
    idx = rng.choice(p.size, size=count, p=p)
    ix, iy, iz = np.unravel_index(idx, (grid, grid, grid))
    cell = 2.0 * rmax / grid
    jit = rng.uniform(-0.5, 0.5, size=(count, 3)) * cell
    pts = np.stack([ax[ix], ax[iy], ax[iz]], axis=1) + jit
    out = {"name": name, "orb": orb, "rmax": rmax,
           "pts": (pts / rmax).astype(np.float32),
           "dens": (dens.ravel()[idx] / dens.max()).astype(np.float32),
           "sign": np.where(psi.ravel()[idx] >= 0, 1.0, -1.0).astype(np.float32)}
    _cache[key] = out
    return out
''',

    "viz/orbital_view.py": r'''"""
ChemVR-Lab - Electron cloud viewer (s, p, d, f block)

Chalao:
    py viz/orbital_view.py            # window
    py viz/orbital_view.py --voice    # bangla bornona (edge-tts/gTTS lage)
    py viz/orbital_view.py --save o.mp4 --orbital 3dz2     # video

Key: 1 2 3 4 = s p d f block   n/p = porer/ager orbital   c = rong (ghonotto / phase)
     space = ghurano thamao    v = bornona shono   mouse drag = ghurao   q = bondho

Ujjol rong = ghonotto beshi (ekhane elektron pawar shombhabyota beshi).
Rong 'phase' mode e: komola = +, neel = - (tarmaneto tarang-function er chinho).
"""
import argparse
import math
import re
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from chemistry.orbitals import BLOCK_ORDER, BLOCKS, ELEMENTS, ORBITALS, sample_cloud  # noqa: E402
from viz.render import FONT, make_background  # noqa: E402

WIN = (960, 720)
WINDOW = "ChemVR-Lab Electron Cloud"
_STOPS = [(0.00, (0, 0, 4)), (0.25, (87, 16, 110)), (0.50, (188, 55, 84)),
          (0.75, (249, 142, 9)), (1.00, (252, 255, 164))]          # RGB (inferno-moto)


def _build_lut():
    t = np.linspace(0, 1, 256)
    xs = [s[0] for s in _STOPS]
    rgb = np.stack([np.interp(t, xs, [s[1][c] for s in _STOPS]) for c in range(3)], axis=1)
    return rgb[:, ::-1].astype(np.float32) / 255.0                 # BGR 0..1


LUT = _build_lut()
POS_BGR = np.array([40, 150, 255], np.float32) / 255.0             # phase + : komola
NEG_BGR = np.array([255, 190, 50], np.float32) / 255.0             # phase - : neel


def _rot(yaw, pitch):
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return rx @ ry


def render_cloud(cloud, size, center, radius_px, yaw, pitch=0.35, mode="density"):
    """Bindu megh -> float32 BGR (0..1), kalo pichhone (additive glow)."""
    w, h = size
    p = cloud["pts"] @ _rot(yaw, pitch).T.astype(np.float32)
    cam = 3.6
    f = cam / (cam - p[:, 2])
    sx = np.rint(center[0] + radius_px * 0.9 * p[:, 0] * f).astype(np.int64)
    sy = np.rint(center[1] - radius_px * 0.9 * p[:, 1] * f).astype(np.int64)
    ok = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
    d = np.sqrt(cloud["dens"])
    if mode == "phase":
        base = np.where(cloud["sign"][:, None] > 0, POS_BGR, NEG_BGR)
        col = base * (0.35 + 0.65 * d)[:, None]
    else:
        col = LUT[np.clip((d * 255).astype(np.int32), 0, 255)]
    depth = 0.6 + 0.4 * np.clip((p[:, 2] + 1.0) / 2.0, 0, 1)         # samne ujjol
    col = col * (depth * 0.9)[:, None]
    flat = (sy * w + sx)[ok]
    acc = np.zeros((h, w, 3), np.float32)
    for ch in range(3):
        acc[..., ch] = np.bincount(flat, weights=col[ok, ch], minlength=w * h).reshape(h, w)
    sigma = max(0.9, radius_px / 170.0)
    soft = cv2.GaussianBlur(acc, (0, 0), sigma) * (2.0 * math.pi * sigma * sigma)
    return 1.0 - np.exp(-(0.85 * soft + 0.55 * acc) * 1.15)


def draw_orbital_overlay(frame, cloud, center, radius_px, yaw, mode="density"):
    """Camera frame er opor (in-place): deep chakti + megh. Frame er baire gele kete jay."""
    h, w = frame.shape[:2]
    S = int(radius_px * 2.4)
    if S < 8:
        return
    x0, y0 = int(center[0] - S / 2), int(center[1] - S / 2)
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(w, x0 + S), min(h, y0 + S)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    layer = render_cloud(cloud, (S, S), (S / 2, S / 2), radius_px, yaw, mode=mode)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    inside = (np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2) < radius_px * 1.05)
    layer = layer[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    inside = inside[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    roi = frame[cy0:cy1, cx0:cx1].astype(np.float32)
    roi[inside] *= 0.45                                       # kalo chakti
    roi += layer * 255.0
    frame[cy0:cy1, cx0:cx1] = np.clip(roi, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ text
def draw_config(img, text, x, y, scale, color, thick=1):
    """'[Ar] 3d6 4s2' -- orbital er pore songkha ke upore chhoto kore aanke."""
    for tok in text.split(" "):
        m = re.fullmatch(r"(\d[spdf])(\d+)", tok)
        if m:
            base, sup = m.groups()
            cv2.putText(img, base, (x, y), FONT, scale, color, thick, cv2.LINE_AA)
            x += cv2.getTextSize(base, FONT, scale, thick)[0][0] + 1
            cv2.putText(img, sup, (x, y - int(scale * 11)), FONT, scale * 0.6, color, thick,
                        cv2.LINE_AA)
            x += cv2.getTextSize(sup, FONT, scale * 0.6, thick)[0][0] + 7
        else:
            cv2.putText(img, tok, (x, y), FONT, scale, color, thick, cv2.LINE_AA)
            x += cv2.getTextSize(tok, FONT, scale, thick)[0][0] + 7
    return x


def draw_element_labels(img, symbol, center, radius_px, cloud):
    """AR e atom card er opor: 'Fe: 3dz2 (d-block)' + config."""
    block, orb_name, config = ELEMENTS[symbol]
    h, w = img.shape[:2]
    x = int(max(10, min(w - 250, center[0] - 120)))
    y = int(max(60, center[1] - radius_px * 1.12))
    for text, yy, sc, col in ((f"{symbol}: {orb_name} orbital ({block}-block)", y, 0.55, (255, 255, 255)),):
        (tw, th), _ = cv2.getTextSize(text, FONT, sc, 1)
        cv2.rectangle(img, (x - 5, yy - th - 5), (x + tw + 5, yy + 6), (18, 14, 12), -1)
        cv2.putText(img, text, (x, yy), FONT, sc, col, 1, cv2.LINE_AA)
    cv2.rectangle(img, (x - 5, y + 12), (x + 230, y + 36), (18, 14, 12), -1)
    draw_config(img, config, x, y + 30, 0.5, (160, 235, 255))
    yb = int(min(h - 14, center[1] + radius_px * 1.15))
    note = "bright = high electron density"
    cv2.rectangle(img, (x - 5, yb - 16), (x + 230, yb + 6), (18, 14, 12), -1)
    cv2.putText(img, note, (x, yb), FONT, 0.45, (200, 200, 200), 1, cv2.LINE_AA)


# ------------------------------------------------------------------ full-screen view
def render_view(orb_name, t, yaw_offset=0.0, pitch=0.35, mode="density", size=WIN, auto=True):
    w, h = size
    orb = ORBITALS[orb_name]
    cloud = sample_cloud(orb_name)
    img = make_background(w, h)
    yaw = yaw_offset + (0.5 * t if auto else 0.0)
    layer = render_cloud(cloud, (w, h), (w * 0.52, h * 0.52), 0.34 * h, yaw, pitch, mode)
    img = np.clip(img.astype(np.float32) + layer * 255.0, 0, 255).astype(np.uint8)

    white, acc = (245, 245, 245), (110, 190, 255)
    cv2.putText(img, f"{orb_name} orbital", (28, 52), FONT, 1.2, white, 2, cv2.LINE_AA)
    cv2.putText(img, f"{orb['block']}-block    n = {orb['n']}    l = {orb['l']}", (30, 84),
                FONT, 0.65, acc, 1, cv2.LINE_AA)
    cv2.putText(img, f"radial nodes: {orb['radial_nodes']}    angular nodes: {orb['angular_nodes']}",
                (30, 110), FONT, 0.55, (190, 190, 190), 1, cv2.LINE_AA)
    cv2.putText(img, "shape: " + orb["shape_en"], (30, h - 92), FONT, 0.55, white, 1, cv2.LINE_AA)
    y = h - 62
    for sym, cfg in orb["examples"]:
        x = 30
        cv2.putText(img, f"e.g. {sym}:", (x, y), FONT, 0.55, acc, 1, cv2.LINE_AA)
        draw_config(img, cfg, x + 92, y, 0.55, white)
        y += 26
    # legend
    lx, ly = w - 270, h - 56
    if mode == "phase":
        cv2.rectangle(img, (lx, ly), (lx + 24, ly + 14), (POS_BGR * 255).astype(int).tolist(), -1)
        cv2.putText(img, "+ phase", (lx + 32, ly + 12), FONT, 0.45, white, 1, cv2.LINE_AA)
        cv2.rectangle(img, (lx + 110, ly), (lx + 134, ly + 14), (NEG_BGR * 255).astype(int).tolist(), -1)
        cv2.putText(img, "- phase", (lx + 142, ly + 12), FONT, 0.45, white, 1, cv2.LINE_AA)
    else:
        bar = (LUT[np.linspace(0, 255, 220).astype(int)] * 255).astype(np.uint8)[None, :, :]
        img[ly:ly + 14, lx:lx + 220] = np.repeat(bar, 14, axis=0)
        cv2.putText(img, "low", (lx, ly - 6), FONT, 0.45, white, 1, cv2.LINE_AA)
        cv2.putText(img, "high electron density", (lx + 60, ly - 6), FONT, 0.45, white, 1, cv2.LINE_AA)
    return img


def run_window(start="1s", speaker=None):
    state = {"drag": False, "x": 0, "y": 0, "yaw": 0.0, "pitch": 0.35}
    block = ORBITALS[start]["block"]
    idx = [o["name"] for o in BLOCKS[block]].index(start)
    mode, paused, t_off = "density", False, 0.0

    def on_mouse(ev, x, y, flags, _):
        if ev == cv2.EVENT_LBUTTONDOWN:
            state.update(drag=True, x=x, y=y)
        elif ev == cv2.EVENT_LBUTTONUP:
            state["drag"] = False
        elif ev == cv2.EVENT_MOUSEMOVE and state["drag"]:
            state["yaw"] += (x - state["x"]) * 0.01
            state["pitch"] = max(-1.4, min(1.4, state["pitch"] + (y - state["y"]) * 0.01))
            state.update(x=x, y=y)

    cv2.namedWindow(WINDOW)
    cv2.setMouseCallback(WINDOW, on_mouse)
    t0 = time.time()
    frame_no = 0
    from voice.script_bn import script_for_orbital

    def speak():
        if speaker:
            speaker.say(script_for_orbital(BLOCKS[block][idx]))

    speak()
    while True:
        frame_no += 1
        now = time.time()
        if paused:
            t0 = now - t_off
        t_off = now - t0
        name = BLOCKS[block][idx]["name"]
        img = render_view(name, now - t0, state["yaw"], state["pitch"], mode, auto=not paused)
        hint = "1-4 block  n/p orbital  c colour  space pause  v voice  drag rotate  q quit"
        cv2.putText(img, hint, (28, WIN[1] - 10), FONT, 0.42, (130, 130, 130), 1, cv2.LINE_AA)
        cv2.imshow(WINDOW, img)
        key = cv2.waitKey(15) & 0xFF
        closed = frame_no > 15 and cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1
        if key == ord("q") or closed:
            break
        if key in (ord("1"), ord("2"), ord("3"), ord("4")):
            block, idx = BLOCK_ORDER[key - ord("1")], 0
            speak()
        elif key in (ord("n"), ord("p")):
            idx = (idx + (1 if key == ord("n") else -1)) % len(BLOCKS[block])
            speak()
        elif key == ord("c"):
            mode = "phase" if mode == "density" else "density"
        elif key == ord(" "):
            paused = not paused
        elif key == ord("v"):
            speak()
    if speaker:
        speaker.stop()
    cv2.destroyAllWindows()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orbital", default="1s", help="jemon 1s, 2pz, 3dz2, 4fxyz")
    ap.add_argument("--save", metavar="FILE.mp4")
    ap.add_argument("--seconds", type=float, default=8.0)
    ap.add_argument("--voice", action="store_true", help="bangla bornona")
    args = ap.parse_args()
    if args.orbital not in ORBITALS:
        raise SystemExit("Orbital pawa jayni. Ache: " + ", ".join(ORBITALS))
    if args.save:
        w, h = WIN
        wr = cv2.VideoWriter(args.save, cv2.VideoWriter_fourcc(*"mp4v"), 30, (w, h))
        for k in range(int(args.seconds * 30)):
            wr.write(render_view(args.orbital, k / 30))
        wr.release()
        print("Saved:", args.save)
        return
    speaker = None
    if args.voice:
        from voice.speaker import Speaker
        speaker = Speaker()
        print("Voice:", speaker.status)
    run_window(args.orbital, speaker)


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
from viz.orbital_view import draw_element_labels, draw_orbital_overlay
from chemistry.orbitals import ELEMENTS as ORB_ELEMENTS, sample_cloud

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
        self.cloud = None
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
            sym = spec["symbol"]
            if sym in ORB_ELEMENTS:
                self.status = "orbital"       # ekta atom card -> electron megh
                self.cloud = sample_cloud(ORB_ELEMENTS[sym][1])
            else:
                self.status = "message"
                self.message = f"{sym}: one atom - add more cards"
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
    elif session.status == "orbital" and session.cloud is not None:
        cx, cy, rad, yaw = session.anchor or (w / 2, h / 2, 0.28 * min(w, h), 0.0)
        t = max(0.0, now - session.t0)
        draw_orbital_overlay(out, session.cloud, (cx, cy), rad, yaw + 0.6 * t)
        draw_element_labels(out, session.spec["symbol"], (cx, cy), rad, session.cloud)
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

    "ar_app.py": r'''"""
ChemVR-Lab - AR app (camera + card chena + Hess's Law + card er opor 3D animation)

Chalao:
    py ar_app.py                          # live camera
    py ar_app.py --camera 1               # onno camera
    py ar_app.py --sim H,H,O              # card chhara, nakol card (camera thakle tar opor)
    py ar_app.py --image cards.jpg        # card er chobi theke
    py ar_app.py --sim Al,Fe2O3 --save demo.mp4 --seconds 9    # video file (report er jonno)

Key:  q = bondho   s = screenshot   r = animation abar (+ voice abar)   d = DIP chhobi
      --voice : bangla bornona (py -m pip install edge-tts)   1 ta element card = electron megh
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


def run_live(args, detector, session, sim_ids, narrator=None):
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
        if narrator:
            narrator.update(session)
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
            if narrator:
                narrator.repeat()
        elif key == ord("d"):
            dip = not dip
            show_dip(detector, dip)
    if cap is not None:
        cap.release()
    if narrator:
        narrator.speaker.stop()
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
    ap.add_argument("--voice", action="store_true", help="bangla voice bornona")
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
        narrator = None
        if args.voice:
            from voice.narrator import Narrator
            from voice.speaker import Speaker
            speaker = Speaker()
            print("Voice:", speaker.status)
            narrator = Narrator(engine, speaker)
        run_live(args, detector, session, sim_ids, narrator)


if __name__ == "__main__":
    main()
''',

    "voice/__init__.py": r'''''',

    "voice/script_bn.py": r'''"""
ChemVR-Lab - Bangla bornona (script). Ekhane kono TTS nai, shudhu bangla lekha toiri hoy.

script_for_spec()    : card theke paoa reaction/joug/onu -> bangla bornona (electron sharing shoho)
script_for_orbital() : s/p/d/f orbital -> bangla bornona
script_for_atom()    : ekta element card -> bangla bornona
"""
import re

from chemistry.engine import strip_state
from chemistry.geometry import NoGeometry, get_molecule

BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def bn_num(x):
    """12.5 -> '১২.৫' (bangla songkha, TTS bhalo poRe)"""
    if isinstance(x, float) and x == int(x):
        x = int(x)
    return str(x).translate(BN_DIGITS)


# element: (bangla nam, shesh stor e electron, chinho-sahoho ion charge ba None)
EL = {
    "H": ("হাইড্রোজেন", 1, +1), "C": ("কার্বন", 4, None), "N": ("নাইট্রোজেন", 5, None),
    "O": ("অক্সিজেন", 6, -2), "S": ("সালফার", 6, -2), "Cl": ("ক্লোরিন", 7, -1),
    "Na": ("সোডিয়াম", 1, +1), "Mg": ("ম্যাগনেসিয়াম", 2, +2), "Al": ("অ্যালুমিনিয়াম", 3, +3),
    "Fe": ("আয়রন (লোহা)", 8, +3), "Cu": ("কপার (তামা)", 11, +2),
}
METALS = {"Na", "Mg", "Al", "Fe", "Cu"}
_ORD = {1: "একক", 2: "দ্বিবন্ধন", 3: "ত্রিবন্ধন"}


def _bond_text(key):
    """Joug er bondhon dekhe 'electron kibhabe bhagabhagi/dan' er bangla bornona."""
    try:
        mol = get_molecule(key)
    except NoGeometry:
        return ""
    atoms, bonds = mol["atoms"], mol["bonds"]
    formula = mol["formula"]
    kinds = {b[3] for b in bonds}
    elems = [el for el, _ in atoms]
    ionic = "ionic" in kinds or (any(e in METALS for e in elems) and any(e in ("O", "Cl", "S") for e in elems))
    if ionic:
        metal = next((e for e in elems if e in METALS), None)
        non = next((e for e in elems if e not in METALS), None)
        if metal and non:
            ch = EL[metal][2]
            return (f"এখানে {EL[metal][0]} ধাতু, সে তার বাইরের স্তরের ইলেকট্রন {bn_num(ch)}টি করে ছেড়ে দেয়। "
                    f"{EL[non][0]} অধাতু, সে সেই ইলেকট্রন গ্রহণ করে। ইলেকট্রন শেয়ার হয় না, পুরোপুরি স্থানান্তরিত হয়। "
                    f"ফলে ধনাত্মক ও ঋণাত্মক আয়ন তৈরি হয় এবং তাদের মধ্যে আয়নিক আকর্ষণে জোড়া লেগে থাকে।")
    # covalent
    shared = [b for b in bonds if b[3] == "covalent"]
    if not shared:
        return ""
    multi = [b for b in shared if b[2] > 1]
    parts = []
    center = max(set(elems), key=lambda e: sum(1 for b in shared for i in (b[0], b[1]) if atoms[i][0] == e))
    nb = len(shared)
    parts.append(f"এই অণুতে {bn_num(nb)}টি সমযোজী বন্ধন আছে। প্রতিটি বন্ধনে দুটি পরমাণু ইলেকট্রন জোড়া শেয়ার করে।")
    if multi:
        names = {_ORD[b[2]] for b in multi}
        parts.append("এখানে " + " ও ".join(sorted(names)) + " আছে, অর্থাৎ একই দুই পরমাণুর মধ্যে একাধিক জোড়া ইলেকট্রন শেয়ার হচ্ছে।")
    if center in EL and EL[center][1] <= 7:
        need = max(0, 8 - EL[center][1]) if center != "H" else 1
        parts.append(f"{EL[center][0]}-এর বাইরের স্তরে {bn_num(EL[center][1])}টি ইলেকট্রন, শেয়ারের মাধ্যমে সে স্থিতিশীল আটটি ইলেকট্রনের বিন্যাস পায়।"
                     if center != "H" else "")
    if formula in ("H2O", "NH3", "SO2"):
        parts.append("কেন্দ্রীয় পরমাণুর একজোড়া ইলেকট্রন বন্ধনে অংশ নেয় না, তাই অণুটি বাঁকা বা পিরামিডের মতো দেখায়।")
    return " ".join(p for p in parts if p)


def _heat_text(dH, total_for=""):
    if dH is None:
        return ""
    if abs(dH) < 1.0:
        return "এখানে উল্লেখযোগ্য তাপের পরিবর্তন হয় না।"
    amt = bn_num(round(abs(dH), 1))
    if dH < 0:
        return (f"বিক্রিয়াটি তাপমোচী। এতে {amt} কিলোজুল তাপ বের হয়, তাই এনথালপি পরিবর্তন ঋণাত্মক। "
                f"চারপাশ গরম হয়ে ওঠে, ছবিতে লালচে আভা আর স্ফুলিঙ্গ দেখছ।")
    return (f"বিক্রিয়াটি তাপহারী। এতে {amt} কিলোজুল তাপ শোষিত হয়, তাই এনথালপি পরিবর্তন ধনাত্মক। "
            f"চারপাশ ঠান্ডা হয়, ছবিতে নীলচে আভা দেখছ।")


def _names(engine, side):
    return " এবং ".join((f"{bn_num(n)}টি " if n > 1 else "") + engine.name(k, "bn") for k, n in side.items())


def script_for_spec(engine, spec, dH=None):
    """spec = cardlogic.resolve() er fol. dH = dekhano animation er total dH (na dile spec theke)."""
    kind = spec["kind"]
    if kind in ("reaction", "formation"):
        d = spec["dH"] if dH is None else dH
        txt = f"{_names(engine, spec['reactants'])} থেকে {_names(engine, spec['products'])} তৈরি হচ্ছে। "
        txt += "প্রথমে পুরনো বন্ধন ভাঙছে, তারপর পরমাণুগুলো নতুন বন্ধনে জুড়ছে। "
        for key in spec["products"]:
            t = _bond_text(key)
            if t:
                txt += f"{engine.name(key, 'bn')} সম্পর্কে: {t} "
        return txt + _heat_text(d)
    if kind == "compound":
        key = spec["key"]
        d = engine.decomposition(key)["dH"] if dH is None else dH
        txt = f"{engine.name(key, 'bn')} ভেঙে মৌলগুলো আলাদা হয়ে যাচ্ছে। "
        t = _bond_text(key)
        if t:
            txt += t + " "
        return txt + "ভাঙতে হলে এই বন্ধনগুলো শক্তি দিয়ে ছিঁড়তে হয়। " + _heat_text(d)
    if kind == "molecule":
        key = spec["key"]
        t = _bond_text(key)
        return f"কার্ডের পরমাণুগুলো মিলে {engine.name(key, 'bn')} অণু তৈরি হয়েছে। {t}"
    if kind == "atom":
        return script_for_atom(spec["symbol"])
    return "এই কার্ডগুলো দিয়ে স্থিতিশীল কোনো বিক্রিয়া পাওয়া যায়নি, অথবা তথ্য নেই।"


def script_for_atom(symbol):
    from chemistry.orbitals import ELEMENTS, ORBITALS
    name, ve, _ = EL.get(symbol, (symbol, None, None))
    if symbol not in ELEMENTS:
        return f"এটি {name} পরমাণু।"
    block, orb, cfg = ELEMENTS[symbol]
    o = ORBITALS[orb]
    bn_block = {"s": "এস", "p": "পি", "d": "ডি", "f": "এফ"}[block]
    return (f"এটি {name} পরমাণু। এর শেষ ইলেকট্রন {bn_block}-ব্লকের অরবিটালে থাকে। "
            f"ছবিতে দেখছ ইলেকট্রনের মেঘ। যেখানে উজ্জ্বল, সেখানে ইলেকট্রন পাওয়ার সম্ভাবনা বেশি। "
            f"আকৃতি {o['shape_bn']}। আরও কার্ড যোগ করলে বিক্রিয়া দেখতে পাবে।")


_ORBITAL_INTRO = {
    "s": "এস-ব্লক। এস অরবিটাল গোলাকার, সব দিকে সমান। প্রথম শক্তিস্তরে একটিই এস অরবিটাল থাকে, তাতে সর্বোচ্চ দুটি ইলেকট্রন বসে।",
    "p": "পি-ব্লক। পি অরবিটাল ডাম্বেলের মতো, দুটি পাপড়ি একটি অক্ষ বরাবর। মাঝখানে নিউক্লিয়াসে ইলেকট্রন পাওয়ার সম্ভাবনা শূন্য। "
         "তিনটি পি অরবিটাল আছে, px, py, pz, তাই সর্বোচ্চ ছয়টি ইলেকট্রন বসে।",
    "d": "ডি-ব্লক। ডি অরবিটাল পাঁচটি। বেশিরভাগ চার পাপড়ির ক্লোভারের মতো, শুধু ডি জেড-টু-এর মাঝখানে একটি বলয় আছে। "
         "পাঁচটিতে সর্বোচ্চ দশটি ইলেকট্রন বসে। লোহা ও তামার মতো রূপান্তর ধাতু এই ব্লকের।",
    "f": "এফ-ব্লক। এফ অরবিটাল সাতটি, আকৃতি জটিল, অনেকগুলো পাপড়ি ও বলয়। সর্বোচ্চ চৌদ্দটি ইলেকট্রন বসে। "
         "ল্যান্থানাইড ও অ্যাক্টিনাইড মৌলগুলো এই ব্লকের।",
}


def script_for_orbital(orb):
    """orb = chemistry.orbitals.ORBITALS[...] er ekta entry"""
    pre = f"{bn_num(orb['n'])} নম্বর শক্তিস্তরের {orb['name'].replace('-', ' ')} অরবিটাল। "
    txt = pre + _ORBITAL_INTRO[orb["block"]]
    if orb["radial_nodes"]:
        txt += f" এই অরবিটালে {bn_num(orb['radial_nodes'])}টি গোলাকার নোড আছে, যেখানে ইলেকট্রন পাওয়ার সম্ভাবনা শূন্য।"
    txt += " উজ্জ্বল জায়গায় ইলেকট্রন ঘনত্ব বেশি।"
    return txt
''',

    "voice/speaker.py": r'''"""
ChemVR-Lab - Bangla TTS speaker (background thread, audio cache, offline cache)

Backend (auto): edge-tts  ->  gTTS  ->  none (shudhu console e lekha)
    py -m pip install edge-tts      (bhalo, bn-BD voice; internet lage)
    py -m pip install gTTS          (fallback)
Ekbar bolle audio voice/cache/ e jomay -- porer bar internet lage na (pregenerate.py).
Playback: Windows MCI (kono extra install nai); onno OS e ffplay/afplay/mpg123.
"""
import ctypes
import hashlib
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from queue import Empty, Queue

CACHE = Path(__file__).resolve().parent / "cache"
EDGE_VOICE = "bn-BD-NabanitaNeural"          # nari; purush: bn-BD-PradeepNeural


class Backend:
    name = "none"

    def synth(self, text, path):          # path e mp3 lekho; ba exception
        raise RuntimeError("TTS backend nai")


class EdgeBackend(Backend):
    name = "edge-tts"

    def __init__(self, voice=EDGE_VOICE):
        import edge_tts                    # noqa: F401  (na thakle ImportError)
        self.voice = voice

    def synth(self, text, path):
        import asyncio
        import edge_tts

        async def go():
            await edge_tts.Communicate(text, self.voice).save(str(path))
        asyncio.run(go())


class GTTSBackend(Backend):
    name = "gTTS"

    def __init__(self):
        import gtts                        # noqa: F401

    def synth(self, text, path):
        from gtts import gTTS
        gTTS(text=text, lang="bn").save(str(path))


def pick_backend():
    for cls in (EdgeBackend, GTTSBackend):
        try:
            return cls()
        except ImportError:
            continue
    return Backend()


def cache_path(text, tag="bn", cache=CACHE):
    h = hashlib.sha1(f"{tag}|{text}".encode("utf-8")).hexdigest()[:20]
    return Path(cache) / f"{h}.mp3"


class Player:
    """MP3 chalay. stop() choltey cholte thamay."""

    def __init__(self):
        self.proc = None
        self.alias = None
        self.win = sys.platform == "win32"

    def play(self, path, stop_flag):
        if self.win:
            self._play_win(path, stop_flag)
            return
        exe = (shutil.which("ffplay") or shutil.which("afplay") or shutil.which("mpg123"))
        if not exe:
            return
        args = [exe] + (["-nodisp", "-autoexit", "-loglevel", "quiet"] if "ffplay" in exe else []) + [str(path)]
        self.proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        while self.proc.poll() is None and not stop_flag.is_set():
            stop_flag.wait(0.05)
        self.stop()

    def _play_win(self, path, stop_flag):
        mci = ctypes.windll.winmm.mciSendStringW
        alias = f"cvr{os.getpid()}_{threading.get_ident()}"
        self.alias = alias
        buf = ctypes.create_unicode_buffer(64)
        if mci(f'open "{path}" type mpegvideo alias {alias}', None, 0, 0):
            self.alias = None
            return
        mci(f"play {alias}", None, 0, 0)
        while not stop_flag.is_set():
            mci(f"status {alias} mode", buf, 63, 0)
            if buf.value != "playing":
                break
            stop_flag.wait(0.05)
        mci(f"close {alias}", None, 0, 0)
        self.alias = None

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
        self.proc = None


class Speaker:
    """say(text): background e bolo. notun say() purano ta thamiye dey. Kokhono crash kore na."""

    def __init__(self, backend=None, player=None, cache=CACHE, enabled=True, echo=True):
        self.backend = backend if backend is not None else pick_backend()
        self.player = player if player is not None else Player()
        self.cache = Path(cache)
        self.cache.mkdir(parents=True, exist_ok=True)
        self.enabled, self.echo = enabled, echo
        self.last_error = ""
        self.spoken = []                    # test/log: je text gulo bola holo
        self._q = Queue()
        self._stop = threading.Event()
        self._gen = 0
        self._idle = threading.Event()
        self._idle.set()
        self._t = threading.Thread(target=self._loop, daemon=True)
        self._t.start()

    @property
    def status(self):
        return f"backend = {self.backend.name}" + (f" ({self.last_error})" if self.last_error else "")

    def say(self, text):
        if not self.enabled or not text:
            return
        self._gen += 1
        self._stop.set()                   # cholo audio thamao
        self.player.stop()
        self._idle.clear()
        self._q.put((self._gen, text))

    def stop(self):
        self._gen += 1
        self._stop.set()
        self.player.stop()

    def wait(self, timeout=10.0):
        return self._idle.wait(timeout)

    def audio_for(self, text):
        """cache e thakle sheta, na hole synth kore. Fail hole None."""
        p = cache_path(text, cache=self.cache)
        if p.exists() and p.stat().st_size > 0:
            return p
        tmp = p.with_suffix(".tmp")
        try:
            self.backend.synth(text, tmp)
            os.replace(tmp, p)
            self.last_error = ""
            return p
        except Exception as e:             # internet nai, backend nai ... shob
            self.last_error = f"{type(e).__name__}: {str(e)[:60]}"
            try:
                tmp.unlink()
            except OSError:
                pass
            return None

    def _loop(self):
        while True:
            try:
                gen, text = self._q.get(timeout=0.2)
            except Empty:
                continue
            while not self._q.empty():     # sudhu sesh ta
                gen, text = self._q.get_nowait()
            self._stop.clear()
            try:
                if self.echo:
                    try:
                        print("[voice]", text)
                    except UnicodeError:      # purano console e bangla lekha jay na
                        print("[voice] (bornona chalu)")
                path = self.audio_for(text)
                if path is not None and gen == self._gen:
                    self.spoken.append(text)
                    self.player.play(path, self._stop)
                elif path is None and self.echo:
                    print("[voice] audio hoy ni:", self.last_error)
            except Exception as e:
                self.last_error = f"{type(e).__name__}: {e}"
            if self._q.empty():
                self._idle.set()
''',

    "voice/narrator.py": r'''"""AR session er sathe voice jora: card set sthir hole (committed bodlale) ekbar bolbe."""
import time

from voice.script_bn import script_for_spec


class Narrator:
    def __init__(self, engine, speaker, delay=0.8):
        self.engine, self.speaker, self.delay = engine, speaker, delay
        self.last = None            # jar bornona hoye gechhe
        self.pending, self.since = None, 0.0
        self.text = ""

    def update(self, session, now=None):
        """card bodlanor majhkhaner khanik-khon er 'ulta-palta' set bolbe na: delay sec sthir thakle bolbe."""
        now = time.time() if now is None else now
        if session.committed != self.pending:
            self.pending, self.since = session.committed, now
        if session.committed == self.last or now - self.since < self.delay:
            return
        self.last = session.committed
        self.text = self._text(session)
        if self.text:
            self.speaker.say(self.text)
        else:
            self.speaker.stop()

    def repeat(self):
        if self.text:
            self.speaker.say(self.text)

    def _text(self, session):
        spec = session.spec
        if spec is None:
            return ""
        dH = session.entry.info["dH"] if session.entry is not None else None
        try:
            return script_for_spec(self.engine, spec, dH)
        except Exception:
            return ""
''',

    "voice/pregenerate.py": r'''"""
Shob bornona age-i toiri kore cache e rakho (internet thakte ekbar chalao; por-e offline kaj korbe).
    py voice/pregenerate.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chemistry.engine import ChemEngine  # noqa: E402
from chemistry.orbitals import ELEMENTS, ORBITALS  # noqa: E402
from viz.viewer import all_entries  # noqa: E402
from voice.script_bn import script_for_atom, script_for_orbital, script_for_spec  # noqa: E402
from voice.speaker import Speaker  # noqa: E402


def all_scripts(engine):
    texts = [script_for_orbital(o) for o in ORBITALS.values()]
    texts += [script_for_atom(s) for s in ELEMENTS]
    for r in engine.reactions:
        spec = {"kind": "reaction", "title": r["name"], "reactants": r["reactants"],
                "products": r["products"], "dH": engine.run_named(r)["dH"]}
        texts.append(script_for_spec(engine, spec))
    for key, info in engine.compounds.items():
        if info["dHf"] != 0:
            texts.append(script_for_spec(engine, {"kind": "compound", "key": key}))
    return list(dict.fromkeys(texts))


def main():
    sp = Speaker(echo=False)
    print("Backend:", sp.backend.name)
    if sp.backend.name == "none":
        raise SystemExit("Age:  py -m pip install edge-tts")
    texts = all_scripts(ChemEngine())
    ok = 0
    for i, t in enumerate(texts, 1):
        print(f"{i}/{len(texts)}", end="\r")
        ok += sp.audio_for(t) is not None
    print(f"\n{ok}/{len(texts)} ta audio toiri. {sp.last_error}")


if __name__ == "__main__":
    main()
''',

    "tests/test_orbitals.py": r'''"""Electron cloud test. Chalao:  py tests/test_orbitals.py"""
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chemistry.orbitals import BLOCKS, ELEMENTS, ORBITALS, radial, sample_cloud
from viz.orbital_view import draw_orbital_overlay, render_cloud, render_view

# ---------- 1. radial node songkha = n - l - 1 ----------
for name, o in ORBITALS.items():
    r = np.linspace(0.01, 120, 60000)
    R = radial(o["n"], o["l"], r)
    sc = int(np.sum(np.sign(R[:-1]) * np.sign(R[1:]) < 0))
    assert sc == o["radial_nodes"] == o["n"] - o["l"] - 1, (name, sc)
print(f"radial nodes: {len(ORBITALS)} orbital OK")

# ---------- 2. <r> = (a0/2) * (3 n^2 - l(l+1))  (hydrogen er sutro) ----------
for name in ("1s", "2s", "3s", "2pz", "3pz", "3dz2", "3dxy", "4fz3", "4fxyz"):
    c = sample_cloud(name, count=40000)
    o = ORBITALS[name]
    mean_r = float(np.linalg.norm(c["pts"], axis=1).mean() * c["rmax"])
    want = 0.5 * (3 * o["n"] ** 2 - o["l"] * (o["l"] + 1))
    assert abs(mean_r - want) / want < 0.07, (name, mean_r, want)
print("<r> hydrogen sutro (1s=1.5, 2p=5, 3d=10.5, 4f=18 a0): OK")

# ---------- 3. akriti: nodal plane, phase, shomomiti ----------
c = sample_cloud("2pz", count=30000)
x, y, z = c["pts"].T
assert np.mean(np.abs(z) < 0.03) < 0.02, "pz: z=0 tale elektron thakbe na"
assert abs(np.mean(c["sign"]) ) < 0.06, "pz: duto lobe er phase ulte"
assert np.all(np.sign(z[np.abs(z) > 0.05]) == c["sign"][np.abs(z) > 0.05]), "pz: phase = z er chinho"
c = sample_cloud("1s", count=20000)
assert np.all(c["sign"] > 0) and np.abs(c["pts"].mean(axis=0)).max() < 0.02
c = sample_cloud("3dxy", count=30000)
x, y, z = c["pts"].T
m = (np.abs(x) > 0.06) & (np.abs(y) > 0.06)
assert np.mean(np.sign(x[m] * y[m]) == c["sign"][m]) > 0.99, "dxy: chaar lobe er chinho"
c = sample_cloud("3dz2", count=30000)
x, y, z = c["pts"].T
ring = np.mean((np.abs(z) < 0.1 * c["pts"].std()) & (np.hypot(x, y) > 0.2))
assert ring > 0.03, "dz2: majhkhane bolOy (donut) nai"
print("shape: pz nodal plane, 1s sphere, dxy cloverleaf, dz2 donut: OK")

# ---------- 4. shob block, shob orbital, shomoy ----------
assert [len(BLOCKS[b]) for b in "spdf"] == [3, 4, 5, 7]
t0 = time.time()
for name in ORBITALS:
    sample_cloud(name, count=14000, seed=1)
print(f"clouds: {len(ORBITALS)} orbital banate {time.time() - t0:.1f}s")
for sym, (block, orb, cfg) in ELEMENTS.items():
    assert orb in ORBITALS and ORBITALS[orb]["block"] == block, sym

# ---------- 5. renderer ----------
t0 = time.time()
n = 0
for name in ORBITALS:
    for mode in ("density", "phase"):
        img = render_view(name, 1.0, mode=mode)
        assert img.shape == (720, 960, 3) and img.dtype == np.uint8
        bg = render_view(name, 1.0, mode=mode)
        assert img.std() > 12, f"blank: {name}"
        n += 1
ms = (time.time() - t0) / (2 * n) * 1000
print(f"render_view: {n} frames OK, {ms:.0f} ms/frame")
assert ms < 150

# AR overlay: kinara kete gele-o kaj kore, ar frame er baire kichu lekhe na
frame = np.full((480, 640, 3), 90, np.uint8)
ref = frame.copy()
draw_orbital_overlay(frame, sample_cloud("3dz2"), (320, 240), 140, 0.7)
assert not np.array_equal(frame, ref)
for center in ((5, 5), (635, 475), (-50, 240), (700, 240)):
    f2 = ref.copy()
    draw_orbital_overlay(f2, sample_cloud("2pz"), center, 120, 0.3)
print("AR orbital overlay (edge/off-screen) OK")

# phase vs density alada chhobi dey
c = sample_cloud("3dxy")
a = render_cloud(c, (300, 300), (150, 150), 100, 0.4, mode="density")
b = render_cloud(c, (300, 300), (150, 150), 100, 0.4, mode="phase")
assert not np.allclose(a, b)
print("\nALL ORBITAL TESTS PASSED")
''',

    "tests/test_voice.py": r'''"""Voice test (asol TTS/internet chhara -- fake backend). Chalao:  py tests/test_voice.py"""
import re
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chemistry.cardlogic import load_cards, resolve
from chemistry.engine import ChemEngine
from chemistry.orbitals import ORBITALS
from viz.ar import ARSession, ids_for_tokens, simulated_detections
from voice.narrator import Narrator
from voice.pregenerate import all_scripts
from voice.script_bn import bn_num, script_for_orbital, script_for_spec
from voice.speaker import Backend, Speaker, cache_path

BN = re.compile(r"[ঀ-৿]")
eng, cards = ChemEngine(), load_cards()


class FakeBackend(Backend):
    name = "fake"
    def __init__(self):
        self.calls = []
    def synth(self, text, path):
        self.calls.append(text)
        Path(path).write_bytes(b"ID3fake")


class FakePlayer:
    def __init__(self):
        self.played = []
    def play(self, path, stop_flag):
        self.played.append(Path(path).name)
    def stop(self):
        pass


# 1. bangla songkha
assert bn_num(285.8) == "২৮৫.৮" and bn_num(824.0) == "৮২৪" and bn_num(2) == "২"

# 2. shob script bangla, khali noy, 'nan'/'None' nai
texts = all_scripts(eng)
assert len(texts) >= 19 + 11 + len(eng.reactions)
for t in texts:
    assert len(BN.findall(t)) > 30 and "None" not in t and "nan" not in t, t[:80]
    assert "{" not in t and "}" not in t
print(f"{len(texts)} ta bangla bornona toiri, shob thik")

# 3. bishoy: heat ar electron sharing
spec = resolve(eng, ids_for_tokens(cards, "H,H,O"), cards)
t = script_for_spec(eng, spec)
assert "তাপমোচী" in t and "শেয়ার" in t and "সমযোজী" in t, t
spec = resolve(eng, ids_for_tokens(cards, "Fe2O3"), cards)
t = script_for_spec(eng, spec)
assert "তাপহারী" in t and "আয়ন" in t and "৮২৪.২" in t, t          # ionic: dan-grohon; 824.2 kJ
spec = resolve(eng, ids_for_tokens(cards, "Na,Cl"), cards)
print("NaCl card:", spec["kind"], "OK")
for name, o in ORBITALS.items():
    assert "অরবিটাল" in script_for_orbital(o)

# 4. speaker: cache, thread, notun say() agerta batil
tmp = tempfile.mkdtemp()
fb, fp = FakeBackend(), FakePlayer()
sp = Speaker(fb, fp, cache=tmp, echo=False)
sp.say("পরীক্ষা এক")
assert sp.wait(3) and fb.calls == ["পরীক্ষা এক"] and len(fp.played) == 1
sp.say("পরীক্ষা এক")                                             # cache hit
assert sp.wait(3) and len(fb.calls) == 1 and len(fp.played) == 2
assert cache_path("পরীক্ষা এক", cache=tmp).exists()
print("speaker: synth + cache + play OK")

# 5. backend fail (internet nai) -> crash noy, last_error
class Bad(Backend):
    name = "bad"
    def synth(self, text, path):
        raise ConnectionError("no internet")
sp2 = Speaker(Bad(), FakePlayer(), cache=tempfile.mkdtemp(), echo=False)
sp2.say("কিছু একটা")
assert sp2.wait(3) and "ConnectionError" in sp2.last_error and not sp2.player.played
sp3 = Speaker(Backend(), FakePlayer(), cache=tempfile.mkdtemp(), echo=False)   # backend nai
sp3.say("x"); assert sp3.wait(3)
print("speaker: offline/no-backend graceful OK")

# 6. narrator <-> AR session: card set bodlale ekbar bolbe
fb, fp = FakeBackend(), FakePlayer()
sp = Speaker(fb, fp, cache=tempfile.mkdtemp(), echo=False)
nar = Narrator(eng, sp)
sess = ARSession(eng, cards)
now = 0.0
def feed(tokens, secs=2.6):
    global now
    ids = ids_for_tokens(cards, tokens) if tokens else []
    for _ in range(int(secs * 20)):
        now += 0.05
        sess.update(simulated_detections(ids, (960, 540)), now, (960, 540))
        nar.update(sess, now)
feed("H,H,O"); sp.wait(3)
assert len(fb.calls) == 1 and "তাপমোচী" in fb.calls[0]
feed("H,H,O"); sp.wait(3)
assert len(fb.calls) == 1, "ekoi card set e abar bolbe na"
feed("Fe"); sp.wait(3)
assert len(fb.calls) == 2 and "পরমাণু" in fb.calls[1], [c[:40] for c in fb.calls]
feed("Na,Mg"); sp.wait(3)
assert len(fb.calls) == 3 and "স্থিতিশীল কোনো বিক্রিয়া" in fb.calls[2]
nar.repeat(); sp.wait(3)
assert len(fp.played) == 4
print("narrator + AR session OK")
print("\nALL VOICE TESTS PASSED")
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
assert s.status == "orbital" and s.cloud is not None and s.cloud["name"] == "1s"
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
    print("  py tests/test_orbitals.py")
    print("  py tests/test_voice.py")
    print("  py tests/test_ar.py")
    print("  py viz/orbital_view.py")
    print("  py -m pip install edge-tts")
    print("  py ar_app.py --voice")


if __name__ == "__main__":
    main()