"""
ChemVR-Lab Phase 7 setup: chobi (photo_reader) o 3D viewer e bangla voice.

Chalao (D:/DIP_project folder e):
    py setup_phase7.py --force
(Phase 6 age chalano thakte hobe. --force dorkar)
"""
import sys
from pathlib import Path

FILES = {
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

    def __init__(self, scene, title, dH, notes=None, static=False, spec=None):
        self.spec = spec                  # voice bornonar jonno (cardlogic spec er moto)
        self.scene = scene
        self.info = {"title": title, "dH": dH, "kind": classify(dH),
                     "notes": list(notes or []), "static": static}


def entry_for_reaction(engine, reaction):
    res = engine.run_named(reaction)
    scene = build_scene(reaction["reactants"], reaction["products"])
    spec = {"kind": "reaction", "title": reaction["name"], "reactants": reaction["reactants"],
            "products": reaction["products"], "dH": res["dH"]}
    return Entry(scene, reaction["name"], res["dH"], spec=spec)


def entry_for_decomposition(engine, key):
    dec = engine.decomposition(key)
    scene = build_scene({key: 1}, dec["products"])
    # dekhano scene e 'multiplier' ta joug ache, tai dH o oi poriman (animation er sathe mile)
    dH = round(dec["dH"] * scene.multiplier + 0.0, 1)
    notes = ([f"{dec['dH']:+.1f} kJ per mol of {strip_state(key)}"]
             if scene.multiplier != 1 else [])
    return Entry(scene, f"Decomposition of {strip_state(key)}", dH, notes,
                 spec={"kind": "compound", "key": key})


def entry_for_spec(engine, spec):
    """cardlogic.resolve() er spec -> Entry (ba None, kichu dekhanor na thakle)"""
    kind = spec["kind"]
    if kind in ("reaction", "formation"):
        scene = build_scene(spec["reactants"], spec["products"])
        return Entry(scene, spec["title"], spec["dH"], spec.get("notes"), spec=spec)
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


def make_narrator(engine):
    """--voice: entry -> bangla bornona (entry None hole thamao). Speaker backend na thakle chup."""
    from voice.script_bn import script_for_spec
    from voice.speaker import Speaker
    speaker = Speaker()
    print("Voice:", speaker.status)

    def narrate(entry):
        if entry is None or entry.spec is None:
            speaker.stop()
            return
        try:
            speaker.say(script_for_spec(engine, entry.spec, entry.info["dH"]))
        except Exception as e:
            print("Voice script hoy ni:", e)
    return narrate


def save_video(entry, path, fps=30, size=WIN):
    w, h = size
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    if not writer.isOpened():
        raise RuntimeError("Video file khola jayni (codec problem). .mp4 chhara try koro.")
    n = int(fps * (TOTAL + HOLD * 0.6))
    for k in range(n):
        writer.write(render_frame(entry.scene, entry.info, k / fps, size=size))
    writer.release()


def run_window(entries, start=0, narrate=None):
    """narrate(entry) -> bangla text bolbe (voice); None hole chup."""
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
    spoken_idx = None
    while True:
        frame_no += 1
        entry = entries[idx]
        if narrate and spoken_idx != idx:
            spoken_idx = idx
            narrate(entry)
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
            spoken_idx = None                             # voice abar
        elif key in (ord("n"), ord("p")):
            idx = (idx + (1 if key == ord("n") else -1)) % len(entries)
            t0, paused_at = time.time(), 0.0
    if narrate:
        narrate(None)
    cv2.destroyAllWindows()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name", nargs="?", help="reaction er nam (jemon 'Thermite reaction')")
    ap.add_argument("--decompose", metavar="KEY", help="jouger key, jemon 'Fe2O3(s)'")
    ap.add_argument("--save", metavar="FILE.mp4", help="window na khule video save koro")
    ap.add_argument("--voice", action="store_true", help="bangla voice bornona")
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
        run_window(entries, narrate=make_narrator(engine) if args.voice else None)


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
    ap.add_argument("--voice", action="store_true", help="3D animation er sathe bangla bornona")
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

    if args.voice:
        args.three_d = True
    if args.three_d or (not args.yes and sys.stdin.isatty()):
        from viz.viewer import entry_for_result, run_window     # cv2 window, lazy import
        entries = [e for r in results for e in entry_for_result(engine, r)]
        if entries and (args.three_d or
                        input("\n3D animation dekhbe? [Y/n]: ").strip().lower() != "n"):
            print("3D window khulche (n/p = porer/ager, space = thamao, q = bondho)")
            narrate = None
            if args.voice:
                from viz.viewer import make_narrator
                narrate = make_narrator(engine)
            run_window(entries, narrate=narrate)
    print(f"\nDebug chobi: {ROOT / 'output' / 'photo_debug'}")


if __name__ == "__main__":
    main()
''',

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
        txt += "ভাঙতে হলে এই বন্ধনগুলো শক্তি দিয়ে ছিঁড়তে হয়। " + _heat_text(d)
        per = engine.decomposition(key)["dH"]
        if abs(per - d) > 0.5:       # animation e ekadhik mol dekhano hochhe
            txt += (f" প্রতি এক মোলে এটি {bn_num(round(abs(per), 1))} কিলোজুল। "
                    f"পর্দায় {bn_num(round(d / per))} মোল দেখানো হচ্ছে, তাই মোট তাপ {bn_num(round(abs(d), 1))} কিলোজুল।")
        return txt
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
# 7. 3D viewer / photo reader: shob Entry te spec ache, bornona toiri hoy, narrate() bole
from viz.viewer import all_entries, entry_for_result, make_narrator
import voice.speaker as vs
entries = all_entries(eng)
assert len(entries) >= 25
for e in entries:
    assert e.spec is not None, e.info["title"]
    t = script_for_spec(eng, e.spec, e.info["dH"])
    assert len(BN.findall(t)) > 30, e.info["title"]
orig = vs.Speaker
fb, fp = FakeBackend(), FakePlayer()
vs.Speaker = lambda: orig(fb, fp, cache=tempfile.mkdtemp(), echo=False)
narrate = make_narrator(eng)
narrate(entries[0])
time.sleep(0.5)
narrate(None)
vs.Speaker = orig
assert len(fb.calls) == 1 and BN.search(fb.calls[0])
fe = [e for e in entries if e.spec.get("key") == "Fe2O3(s)"][0]
t = script_for_spec(eng, fe.spec, fe.info["dH"])
assert "৮২৪.২" in t and "১৬৪৮.৪" in t, t
print("viewer / photo reader voice OK (%d entry)" % len(entries))
print("\nALL VOICE TESTS PASSED")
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
    print("  py tests/test_voice.py")
    print("  py vision/photo_reader.py --voice")
    print("  py viz/viewer.py --voice")


if __name__ == "__main__":
    main()