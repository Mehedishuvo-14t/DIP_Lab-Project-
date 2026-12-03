"""
ChemVR-Lab Phase 3 setup: chobi upload (hater lekha pora) er file gulo banay.

Chalao (D:/DIP_project folder e):
    py setup_phase3.py
Age thaka file overwrite korte chaile:
    py setup_phase3.py --force
"""
import sys
from pathlib import Path

FILES = {
    "chemistry/matcher.py": r'''"""
ChemVR-Lab - OCR er por pora lekha ke database er joug/moul er sathe milano.

Tier (score):
  1.00  hubohu sutro/symbol   (H2O, Al)
  0.95  boro-choto hater pharak  (h2o, AL), ba nam  ("copper sulfate")
  0.90  OCR er common bhul thik kore mile jay  (H20, AI, CuS04, NaC1)
  <0.85 fuzzy (shobdo-sadrishyo)  ("copper sulphate")
User ke shesh e confirm korte dewa hoy, tai ekhane bhul hole-o khoti nai.
"""
import re

from chemistry.engine import ELEMENT_FORMS, strip_state

# OCR e jeishob okkhor ulte-palte jay: ekei dhoro
_FOLD = str.maketrans({"0": "o", "1": "l", "i": "l", "|": "l", "5": "s"})

# Hater lekhay gulie jaoa joraguli: (a, b, khoroch). Khoroch kom = prai ekrokom.
_CONFUSABLE = {}
for _a, _b, _c in [
    ("o", "0", 0.2), ("l", "1", 0.2), ("l", "i", 0.25), ("1", "i", 0.25),
    ("2", "z", 0.25), ("2", "l", 0.35), ("2", "r", 0.4), ("2", "t", 0.4),
    ("3", "s", 0.3), ("5", "s", 0.25), ("8", "b", 0.3), ("3", "8", 0.3),
    ("6", "g", 0.3), ("9", "g", 0.3), ("9", "q", 0.3), ("1", "7", 0.35),
    ("u", "v", 0.3),
]:
    _CONFUSABLE[(_a, _b)] = _CONFUSABLE[(_b, _a)] = _c


def weighted_distance(a, b):
    """Edit distance, kintu gulie jaoa okkhor jora (2/z, 3/s...) er khoroch kom."""
    prev = [float(j) for j in range(len(b) + 1)]
    for i in range(1, len(a) + 1):
        cur = [float(i)] + [0.0] * len(b)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                sub = 0.0
            else:
                sub = _CONFUSABLE.get((a[i - 1], b[j - 1]), 1.0)
            cur[j] = min(prev[j] + 1.0, cur[j - 1] + 1.0, prev[j - 1] + sub)
        prev = cur
    return prev[len(b)]


def similarity(a, b):
    m = max(len(a), len(b))
    return 1.0 - weighted_distance(a, b) / m if m else 0.0


def norm(s):
    """lowercase + shudhu a-z, 0-9"""
    return re.sub(r"[^a-z0-9]", "", s.lower())


def fold(s):
    return norm(s).translate(_FOLD)


def clean_raw(s):
    return s.replace("·", ".").replace("•", ".").replace("*", ".").replace(" ", "")


def split_segments(text):
    """'Al + Fe2O3, H2O' -> ['Al', 'Fe2O3', 'H2O']"""
    t = text.replace("·", ".").replace("•", ".")
    parts = re.split(r"\s*(?:\+|,|;|&|\band\b)\s*", t, flags=re.I)
    return [p.strip() for p in parts if p.strip()]


class CompoundMatcher:
    def __init__(self, engine):
        self.engine = engine
        self.entries = []        # (folded_text, key, kind, norm_text)
        self.exact = {}          # raw text (case-sensitive) -> key
        self.lower = {}          # norm text -> key
        seen = set()

        def add(text, key, kind):
            f = fold(text)
            if f and (f, key) not in seen:
                seen.add((f, key))
                self.entries.append((f, key, kind, norm(text)))

        symbol_of = {form: sym for sym, form in ELEMENT_FORMS.items()}
        for key, info in engine.compounds.items():
            formula = strip_state(key)
            self.exact.setdefault(formula, key)       # H2O(l) ageh, tai (l) jitbe
            self.lower.setdefault(norm(formula), key)
            add(formula, key, "formula")
            if key in symbol_of:                       # H2(g) <- "H"
                sym = symbol_of[key]
                self.exact.setdefault(sym, key)
                self.lower.setdefault(norm(sym), key)
                add(sym, key, "symbol")
            name = info["name_en"]
            for alias in {name, re.sub(r"\(.*?\)", "", name)}:
                self.lower.setdefault(norm(alias), key)
                add(alias, key, "name")

    def match_token(self, text, allow_fuzzy=True):
        """Ekta lekha -> {'key','score','how','alts'} ba None"""
        raw = clean_raw(text.strip())
        if not raw:
            return None
        scores = {}

        def bump(key, score, how):
            if key not in scores or score > scores[key][0]:
                scores[key] = (score, how)

        if raw in self.exact:
            bump(self.exact[raw], 1.0, "exact")
        n = norm(raw)
        if n in self.lower:
            bump(self.lower[n], 0.95, "case-insensitive")
        f = fold(raw)
        for ft, key, _, _ in self.entries:
            if ft == f:
                bump(key, 0.90, "ocr-fix")
        if allow_fuzzy and len(n) >= 3 and not scores:
            for _, key, _, nt in self.entries:
                if len(nt) < 3:
                    continue
                sim = similarity(n, nt)
                if sim >= 0.7:
                    bump(key, round(sim * 0.85, 2), "fuzzy")
        if not scores:
            return None
        ranked = sorted(scores.items(), key=lambda kv: -kv[1][0])
        best_key, (best_score, how) = ranked[0]
        return {"key": best_key, "score": best_score, "how": how,
                "alts": [(k, s) for k, (s, _) in ranked[1:4]]}

    def best_of(self, texts):
        """Ekadhik OCR pathh theke shobcheye bhalo mile jaoa ta.
        Return: (score 0..1, text, [match results])"""
        best = None
        for t in dict.fromkeys(x for x in texts if x and x.strip()):
            res = self.match_text(t)
            if not res:
                continue
            score = sum(r["match"]["score"] if r["match"] else 0.0 for r in res) / len(res)
            if best is None or score > best[0]:
                best = (score, t, res)
        return best if best else (0.0, "", [])

    def _split_known(self, s):
        """Space chhara jure jaoa nam bhenge felar chesta: 'CuS04H20' -> CuSO4 + H2O"""
        for i in range(len(s) - 1, 0, -1):
            left = self.match_token(s[:i], allow_fuzzy=False)
            if not (left and left["score"] >= 0.9):
                continue
            rest_s = s[i:]
            right = self.match_token(rest_s, allow_fuzzy=False)
            if right and right["score"] >= 0.9:
                return [(s[:i], left), (rest_s, right)]
            rest = self._split_known(rest_s)
            if rest:
                return [(s[:i], left)] + rest
        return None

    def _match_or_split(self, raw):
        m = self.match_token(raw)
        if m and m["score"] >= 0.9:
            return [{"raw": raw, "match": m}]
        parts = self._split_known(clean_raw(raw))
        if parts:
            return [{"raw": r, "match": pm} for r, pm in parts]
        return [{"raw": raw, "match": m}]

    def match_text(self, text):
        """Ek line er lekha -> [{'raw','match'}...]  (ek line e ekadhik nam thakte pare)"""
        results = []
        for seg in split_segments(text):
            words = seg.split()
            if len(words) <= 1:
                results.extend(self._match_or_split(seg))
                continue
            # lomba span age: "Copper sulfate H2O" -> "Copper sulfate" + "H2O"
            i = 0
            while i < len(words):
                for j in range(len(words), i, -1):
                    cand = " ".join(words[i:j])
                    m = self.match_token(cand, allow_fuzzy=False)
                    if m and m["score"] >= 0.9:
                        results.append({"raw": cand, "match": m})
                        i = j
                        break
                else:                      # kono span mile ni -> ekta shobdo, fuzzy/split shoho
                    results.extend(self._match_or_split(words[i]))
                    i += 1
        return results
''',

    "chemistry/analyzer.py": r'''"""
ChemVR-Lab - chena joug/moul gulo (database key) theke final result banano.

1 ta joug  -> bhenge moul e felar tap (decomposition) + gothoner tap (dHf)
2+ ta      -> database e mile jaoa reaction + dH
na mille   -> ERROR_MSG
"""
from fractions import Fraction

from chemistry.engine import DataUnavailable, ERROR_MSG, classify, pretty


def format_products(products):
    """{'Fe(s)': 2.0, 'O2(g)': 1.5} -> '2 Fe + 3/2 O₂'"""
    parts = []
    for key, n in products.items():
        fr = Fraction(n).limit_denominator(4)
        coef = "" if fr == 1 else f"{fr} "
        parts.append(f"{coef}{pretty(key)}")
    return " + ".join(parts)


def analyze(engine, keys):
    keys = list(dict.fromkeys(keys))        # duplicate bad, kromo thik
    if not keys:
        return {"status": "empty", "keys": [],
                "message": "Kono joug ba moul chena jayni."}

    if len(keys) == 1:
        key = keys[0]
        try:
            dec = engine.decomposition(key)
            dHf = engine.dHf(key)
        except DataUnavailable:
            return {"status": "error", "keys": keys, "message": ERROR_MSG}
        dec["dH"] = dec["dH"] + 0.0          # -0.0 hole 0.0
        kind = classify(dec["dH"])
        if dHf == 0:
            text = f"{pretty(key)}: moul (standard state), bhenge felar tap = 0"
        else:
            text = (f"{pretty(key)} -> {format_products(dec['products'])}\n"
                    f"Bhenge moul e gele: {dec['dH']:+.1f} kJ/mol [{kind.capitalize()}] "
                    f"(tap dite hoy)\n"
                    f"Ulte, moul theke gothon: dHf = {dHf:+.1f} kJ/mol (tap beroy)")
        return {"status": "single", "keys": keys, "decomposition": dec,
                "dHf": dHf, "text": text,
                "equation": f"{pretty(key)} -> {format_products(dec['products'])}"}

    reactions = engine.find_reactions(keys)
    if reactions:
        results = [engine.run_named(r) for r in reactions]
        for res, r in zip(results, reactions):
            res["name_bn"] = r.get("name_bn", "")
        return {"status": "reaction", "keys": keys, "results": results,
                "text": "\n".join(r["text"] for r in results)}

    # reaction nai: tobe protita jouger bhenge-felar tap dekhano jay kina
    parts = []
    for k in keys:
        try:
            dec = engine.decomposition(k)
        except DataUnavailable:
            continue
        dec["dH"] = dec["dH"] + 0.0
        if engine.dHf(k) == 0:
            dec["text"] = f"{pretty(k)}: moul (standard state), bhenge felar tap = 0"
        parts.append(dec)
    return {"status": "no_reaction", "keys": keys, "message": ERROR_MSG,
            "decompositions": parts}
''',

    "vision/__init__.py": r'''# ChemVR-Lab vision package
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

    for result in analyze_page(engine, keyed):
        print_result(engine, result)
    print(f"\nDebug chobi: {ROOT / 'output' / 'photo_debug'}")


if __name__ == "__main__":
    main()
''',

    "tests/test_photo.py": r'''"""Phase 3 test (matcher + analyzer + photo pipeline). Chalao:  py tests/test_photo.py"""
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chemistry.analyzer import analyze
from chemistry.engine import ChemEngine, ERROR_MSG
from chemistry.matcher import CompoundMatcher
from vision import photo_reader as pr

engine = ChemEngine()
matcher = CompoundMatcher(engine)


def key_of(text):
    m = matcher.match_token(text)
    return m["key"] if m else None


# ---------- 1. matcher ----------
cases = {
    "H2O": "H2O(l)", "H20": "H2O(l)", "Water": "H2O(l)", "water": "H2O(l)",
    "Al": "Al(s)", "AI": "Al(s)", "H": "H2(g)", "O": "O2(g)", "C": "C(s)",
    "Fe2O3": "Fe2O3(s)", "Fe203": "Fe2O3(s)", "CuS04": "CuSO4(s)",
    "NaC1": "NaCl(s)", "CO2": "CO2(g)", "C02": "CO2(g)",
    "CuSO4.5H2O": "CuSO4.5H2O(s)", "CuSO4·5H2O": "CuSO4.5H2O(s)",
    "Copper sulfate": "CuSO4(s)", "copper sulphate": "CuSO4(s)",
    "Methane": "CH4(g)", "Aluminium": "Al(s)", "Hydrogen": "H2(g)",
    # hater lekhar asol Tesseract bhul (2 -> L/r, 3 -> s)
    "FeLOs": "Fe2O3(s)", "Fe2Os": "Fe2O3(s)", "Fer0s": "Fe2O3(s)", "Fe20s": "Fe2O3(s)",
}
bad = {t: key_of(t) for t, k in cases.items() if key_of(t) != k}
assert not bad, f"matcher wrong: {bad}"
assert key_of("Qq9") is None and key_of("") is None
print("matcher: OK")

# ekadhik nam ek line e
got = [r["match"]["key"] for r in matcher.match_text("Al + Fe2O3")]
assert got == ["Al(s)", "Fe2O3(s)"], got
got = [r["match"]["key"] for r in matcher.match_text("Al Fe2O3")]
assert got == ["Al(s)", "Fe2O3(s)"], got
got = [r["match"]["key"] for r in matcher.match_text("Copper sulfate H2O")]
assert got == ["CuSO4(s)", "H2O(l)"], got
print("multi-name split: OK")

# ---------- 2. analyzer ----------
r = analyze(engine, ["Al(s)", "Fe2O3(s)"])
assert r["status"] == "reaction" and r["results"][0]["dH"] == -851.5, r
r = analyze(engine, ["CuSO4(s)", "H2O(l)"])
assert r["results"][0]["dH"] == -79.3, r
r = analyze(engine, ["H2O(l)"])
assert r["status"] == "single" and r["decomposition"]["dH"] == 285.8, r
assert "H₂ + 1/2 O₂" in r["text"], r["text"]
r = analyze(engine, ["Fe2O3(s)"])
assert "Fe₂O₃ -> 2 Fe + 3/2 O₂" in r["text"], r["text"]
r = analyze(engine, ["O2(g)"])
assert "0" in r["text"] and "-0.0" not in r["text"], r["text"]
r = analyze(engine, ["Al(s)", "NaCl(s)"])
assert r["status"] == "no_reaction" and r["message"] == ERROR_MSG
assert analyze(engine, [])["status"] == "empty"
print("analyzer: OK")


# ---------- 3. photo pipeline (synthetic notebook photo) ----------
def make_notebook(path, lines, font=cv2.FONT_HERSHEY_SIMPLEX, scale=2.6):
    h, w = 900, 1300
    img = np.full((h, w, 3), 235, np.uint8)
    xx = np.linspace(0.75, 1.0, w)[None, :, None]              # asomaan alo
    img = (img * xx).astype(np.uint8)
    for y in range(120, h, 70):                                  # khatar line (halka nil)
        cv2.line(img, (0, y), (w, y), (200, 170, 130), 2)
    cv2.line(img, (110, 0), (110, h), (120, 120, 220), 2)         # margin
    for text, y in lines:
        cv2.putText(img, text, (170, y), font, scale, (50, 40, 30), 5, cv2.LINE_AA)
    noise = np.random.default_rng(0).normal(0, 6, img.shape)
    img = np.clip(img + noise, 0, 255).astype(np.uint8)
    cv2.imencode(".jpg", img)[1].tofile(str(path))


tmp = Path(tempfile.mkdtemp())
photo = tmp / "khata.jpg"
make_notebook(photo, [("Al + Fe2O3", 260), ("CuSO4  H2O", 540)])

img = pr.load_image(photo)
steps = pr.preprocess(img)
boxes = pr.find_text_lines(steps["clean"])
print("lines found:", len(boxes), boxes)
assert len(boxes) == 2, "expected 2 text lines (ruled lines/margin should be removed)"

# mock OCR diye pura flow (Tesseract na thakleo cholbe)
fake = iter([("Al + Fe2O3", 90.0), ("CuS04 H20", 80.0)])
lines = pr.read_photo(photo, lambda im: next(fake), debug_dir=tmp / "dbg")
items = pr.collect_items(lines, matcher)
keys = [i["match"]["key"] for i in items]
assert keys == ["Al(s)", "Fe2O3(s)", "CuSO4(s)", "H2O(l)"], keys
assert (tmp / "dbg" / "06_detected_lines.png").exists()
print("pipeline with mock OCR: OK")

# ---------- 4. asol Tesseract (thakle) ----------
if pr.find_tesseract():
    ocr = pr.get_ocr()
    real = pr.read_photo(photo, ocr)
    texts = [ln["text"] for ln in real]
    print("REAL OCR:", texts)
    got = [i["match"]["key"] if i["match"] else None for i in pr.collect_items(real, matcher)]
    print("REAL matched:", got)
    assert got == ["Al(s)", "Fe2O3(s)", "CuSO4(s)", "H2O(l)"], got
    print("real Tesseract OCR: OK")
else:
    print("Tesseract nai, asol OCR test skip kora holo")

# ---------- 5. kom lekha (sparse ink) + pura pata vs line-by-line ----------
photo2 = tmp / "one_word.jpg"
make_notebook(photo2, [("Water", 300)])
img2 = pr.load_image(photo2)
boxes2 = pr.find_text_lines(pr.preprocess(img2)["clean"])
print("sparse page lines:", boxes2)
assert len(boxes2) == 1 and boxes2[0][3] < 120, "margin/ruled line wrongly kept as text"
if pr.find_tesseract():
    real2 = pr.read_photo(photo2, pr.get_ocr())
    print("REAL OCR (one word):", [ln["text"] for ln in real2])
    got2 = [i["match"]["key"] if i["match"] else None for i in pr.collect_items(real2, matcher)]
    assert got2 == ["H2O(l)"], got2

# ---------- 6. ghurano chobi (phone sideways save korle) ----------
for name, code in (("rot90cw", cv2.ROTATE_90_CLOCKWISE),
                   ("rot90ccw", cv2.ROTATE_90_COUNTERCLOCKWISE),
                   ("rot180", cv2.ROTATE_180)):
    rotated = cv2.rotate(cv2.imdecode(np.fromfile(str(photo), np.uint8), 1), code)
    rpath = tmp / f"{name}.jpg"
    cv2.imencode(".jpg", rotated)[1].tofile(str(rpath))
    if pr.find_tesseract():
        info = {}
        rl = pr.read_photo(rpath, pr.get_ocr(), matcher=matcher, info=info)
        gk = [i["match"]["key"] if i["match"] else None for i in pr.collect_items(rl, matcher)]
        print(f"{name}: auto-rotation chose '{info['rotation']}' ->", gk)
        assert gk == ["Al(s)", "Fe2O3(s)", "CuSO4(s)", "H2O(l)"], (name, gk)
print("rotated photos: OK")

# pura pata ekta reaction na hole, proti line alada reaction
keyed = [(1, "Al(s)"), (1, "Fe2O3(s)"), (2, "CuSO4(s)"), (2, "H2O(l)")]
res = pr.analyze_page(engine, keyed)
assert [r["status"] for r in res] == ["reaction", "reaction"], res
assert [r["results"][0]["dH"] for r in res] == [-851.5, -79.3]
res = pr.analyze_page(engine, [(1, "Al(s)"), (1, "Fe2O3(s)")])
assert len(res) == 1 and res[0]["status"] == "reaction"
print("page/line analysis: OK")

print("\nALL PHOTO TESTS PASSED")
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
    (root / "output").mkdir(exist_ok=True)
    print("\nDone. Ekhon chalao:")
    print("  py -m pip install pytesseract")
    print("  py tests/test_photo.py")
    print("  py vision/photo_reader.py")


if __name__ == "__main__":
    main()