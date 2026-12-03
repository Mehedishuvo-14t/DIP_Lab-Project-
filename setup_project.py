"""
ChemVR-Lab setup: folder ar sob file ekbare banay.

Chalao (D:/DIP_project folder e, main.py ja ache tar pashe rekhe):
    py setup_project.py
Age thaka file overwrite korte chaile:
    py setup_project.py --force
main.py ke ei script chhuye na.
"""
import sys
from pathlib import Path

FILES = {
    "chemistry/__init__.py": r'''# ChemVR-Lab chemistry package
''',

    "chemistry/engine.py": r'''"""
ChemVR-Lab - Chemistry engine (Hess's Law)

dH(reaction) = sum(n * dHf(products)) - sum(n * dHf(reactants))

Data: data/compounds.json (dHf, kJ/mol, 298 K) and data/reactions.json.
Database-te na thakle DataUnavailable error dei -> UI te ERROR_MSG dekhabe.
"""
import json
import re
from collections import Counter
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ERROR_MSG = "This reaction is not chemically stable or data unavailable"

# element -> standard-state form (decomposition er jonno)
ELEMENT_FORMS = {
    "H": "H2(g)", "O": "O2(g)", "N": "N2(g)", "Cl": "Cl2(g)",
    "C": "C(s)", "S": "S(s)", "Na": "Na(s)", "Mg": "Mg(s)",
    "Al": "Al(s)", "Fe": "Fe(s)", "Cu": "Cu(s)",
}

_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


class DataUnavailable(Exception):
    """Compound/reaction database e nai, ba reaction balanced na."""


def _load_json(name):
    with open(DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)


def strip_state(key):
    """'H2O(l)' -> 'H2O'"""
    return re.sub(r"\((s|l|g|aq)\)$", "", key)


def _parse_group(s):
    """Bracket shoho formula parse: Ca(OH)2 -> {Ca:1, O:2, H:2}"""
    stack = [Counter()]
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "(":
            stack.append(Counter())
            i += 1
        elif ch == ")":
            i += 1
            m = re.match(r"\d+", s[i:])
            mult = int(m.group()) if m else 1
            i += len(m.group()) if m else 0
            if len(stack) < 2:
                raise ValueError(f"Unbalanced bracket in '{s}'")
            top = stack.pop()
            for el, n in top.items():
                stack[-1][el] += n * mult
        else:
            m = re.match(r"[A-Z][a-z]?", s[i:])
            if not m:
                raise ValueError(f"Bad formula '{s}' at position {i}")
            el = m.group()
            i += len(el)
            m2 = re.match(r"\d+", s[i:])
            n = int(m2.group()) if m2 else 1
            i += len(m2.group()) if m2 else 0
            stack[-1][el] += n
    if len(stack) != 1:
        raise ValueError(f"Unbalanced bracket in '{s}'")
    return stack[0]


def parse_formula(key):
    """'CuSO4.5H2O(s)' -> Counter(Cu:1, S:1, O:9, H:10)"""
    formula = strip_state(key).replace("·", ".")
    total = Counter()
    for part in formula.split("."):
        m = re.match(r"^(\d+)(.*)$", part)
        mult, body = (int(m.group(1)), m.group(2)) if m else (1, part)
        for el, n in _parse_group(body).items():
            total[el] += n * mult
    return total


def pretty(key):
    """'CuSO4.5H2O(s)' -> 'CuSO₄·5H₂O'"""
    parts = []
    for part in strip_state(key).split("."):
        m = re.match(r"^(\d+)(.*)$", part)
        lead, body = (m.group(1), m.group(2)) if m else ("", part)
        body = re.sub(r"(?<=[A-Za-z)])(\d+)", lambda x: x.group(1).translate(_SUB), body)
        parts.append(lead + body)
    return "·".join(parts)


def classify(dH, tol=1.0):
    if dH < -tol:
        return "exothermic"
    if dH > tol:
        return "endothermic"
    return "thermoneutral"


class ChemEngine:
    def __init__(self):
        comps = _load_json("compounds.json")
        self.compounds = {k: v for k, v in comps.items() if not k.startswith("_")}
        self.reactions = _load_json("reactions.json")

    # ---------- data ----------
    def dHf(self, key):
        if key not in self.compounds:
            raise DataUnavailable(f"'{key}' not in database")
        return self.compounds[key]["dHf"]

    def name(self, key, lang="en"):
        c = self.compounds.get(key)
        if not c:
            return pretty(key)
        return c["name_bn"] if lang == "bn" else c["name_en"]

    # ---------- checks ----------
    @staticmethod
    def _atoms(side):
        total = Counter()
        for key, n in side.items():
            for el, c in parse_formula(key).items():
                total[el] += c * n
        return total

    def is_balanced(self, reactants, products):
        return self._atoms(reactants) == self._atoms(products)

    # ---------- Hess's Law ----------
    def reaction_enthalpy(self, reactants, products):
        """reactants/products: {'Al(s)': 2, 'Fe2O3(s)': 1} -> dH in kJ (reaction as written)"""
        if not self.is_balanced(reactants, products):
            raise DataUnavailable("Reaction is not balanced")
        h_prod = sum(n * self.dHf(k) for k, n in products.items())
        h_reac = sum(n * self.dHf(k) for k, n in reactants.items())
        return round(h_prod - h_reac, 1)

    def describe(self, reactants, products, name=None):
        """UI/voice er jonno ready result dict."""
        dH = self.reaction_enthalpy(reactants, products)
        kind = classify(dH)
        text = f"{name + ': ' if name else ''}{dH:+.1f} kJ [{kind.capitalize()}]"
        return {"dH": dH, "kind": kind, "text": text, "name": name,
                "reactants": reactants, "products": products}

    def find_reactions(self, reactant_keys):
        """Card gulo theke paoa reactant set -> database er mile jaoa reaction."""
        want = set(reactant_keys)
        return [r for r in self.reactions if set(r["reactants"]) == want]

    def run_named(self, reaction):
        return self.describe(reaction["reactants"], reaction["products"], reaction["name"])

    # ---------- decomposition ("venge dekhano") ----------
    def decomposition(self, key):
        """Joug ke standard-state element e bhenge felle: dH = -dHf. Returns dict."""
        dHf = self.dHf(key)
        atoms = parse_formula(key)
        products = {}
        for el, n in atoms.items():
            form = ELEMENT_FORMS.get(el)
            if form is None:
                raise DataUnavailable(f"No standard form for element '{el}'")
            per = sum(parse_formula(form).values())  # H2 -> 2 atom
            products[form] = n / per
        dH = round(-dHf, 1)
        return {"compound": key, "dH": dH, "kind": classify(dH),
                "products": products,
                "text": f"{pretty(key)} -> elements: {dH:+.1f} kJ/mol [{classify(dH).capitalize()}]"}
''',

    "data/compounds.json": r'''{
  "_info": "Standard enthalpy of formation (dHf, kJ/mol) at 298 K, 1 bar. Textbook/CRC-NIST values. Elements in standard state = 0.",
  "H2(g)":   {"name_en": "Hydrogen", "name_bn": "হাইড্রোজেন", "dHf": 0.0},
  "O2(g)":   {"name_en": "Oxygen", "name_bn": "অক্সিজেন", "dHf": 0.0},
  "N2(g)":   {"name_en": "Nitrogen", "name_bn": "নাইট্রোজেন", "dHf": 0.0},
  "Cl2(g)":  {"name_en": "Chlorine", "name_bn": "ক্লোরিন", "dHf": 0.0},
  "C(s)":    {"name_en": "Carbon (graphite)", "name_bn": "কার্বন (গ্রাফাইট)", "dHf": 0.0},
  "S(s)":    {"name_en": "Sulfur", "name_bn": "সালফার", "dHf": 0.0},
  "Na(s)":   {"name_en": "Sodium", "name_bn": "সোডিয়াম", "dHf": 0.0},
  "Mg(s)":   {"name_en": "Magnesium", "name_bn": "ম্যাগনেসিয়াম", "dHf": 0.0},
  "Al(s)":   {"name_en": "Aluminium", "name_bn": "অ্যালুমিনিয়াম", "dHf": 0.0},
  "Fe(s)":   {"name_en": "Iron", "name_bn": "আয়রন", "dHf": 0.0},
  "Cu(s)":   {"name_en": "Copper", "name_bn": "কপার", "dHf": 0.0},

  "H2O(l)":  {"name_en": "Water", "name_bn": "পানি", "dHf": -285.8},
  "H2O(g)":  {"name_en": "Water vapour", "name_bn": "জলীয় বাষ্প", "dHf": -241.8},
  "CO2(g)":  {"name_en": "Carbon dioxide", "name_bn": "কার্বন ডাই-অক্সাইড", "dHf": -393.5},
  "CO(g)":   {"name_en": "Carbon monoxide", "name_bn": "কার্বন মনোক্সাইড", "dHf": -110.5},
  "CH4(g)":  {"name_en": "Methane", "name_bn": "মিথেন", "dHf": -74.6},
  "C2H2(g)": {"name_en": "Acetylene", "name_bn": "অ্যাসিটিলিন", "dHf": 227.4},
  "C2H5OH(l)": {"name_en": "Ethanol", "name_bn": "ইথানল", "dHf": -277.6},
  "NH3(g)":  {"name_en": "Ammonia", "name_bn": "অ্যামোনিয়া", "dHf": -45.9},
  "NO(g)":   {"name_en": "Nitric oxide", "name_bn": "নাইট্রিক অক্সাইড", "dHf": 91.3},
  "HCl(g)":  {"name_en": "Hydrogen chloride", "name_bn": "হাইড্রোজেন ক্লোরাইড", "dHf": -92.3},
  "SO2(g)":  {"name_en": "Sulfur dioxide", "name_bn": "সালফার ডাই-অক্সাইড", "dHf": -296.8},
  "NaCl(s)": {"name_en": "Sodium chloride", "name_bn": "সোডিয়াম ক্লোরাইড", "dHf": -411.2},
  "MgO(s)":  {"name_en": "Magnesium oxide", "name_bn": "ম্যাগনেসিয়াম অক্সাইড", "dHf": -601.6},
  "Al2O3(s)": {"name_en": "Aluminium oxide", "name_bn": "অ্যালুমিনিয়াম অক্সাইড", "dHf": -1675.7},
  "Fe2O3(s)": {"name_en": "Iron(III) oxide", "name_bn": "আয়রন(III) অক্সাইড", "dHf": -824.2},
  "CuO(s)":  {"name_en": "Copper(II) oxide", "name_bn": "কপার(II) অক্সাইড", "dHf": -157.3},
  "CuSO4(s)": {"name_en": "Copper(II) sulfate (anhydrous)", "name_bn": "নিরুদ কপার সালফেট", "dHf": -771.4},
  "CuSO4.5H2O(s)": {"name_en": "Copper(II) sulfate pentahydrate", "name_bn": "কপার সালফেট পেন্টাহাইড্রেট (তুঁতে)", "dHf": -2279.7}
}
''',

    "data/reactions.json": r'''[
  {"name": "Carbon combustion", "name_bn": "কার্বনের দহন",
   "reactants": {"C(s)": 1, "O2(g)": 1}, "products": {"CO2(g)": 1}},
  {"name": "Water formation", "name_bn": "পানি গঠন",
   "reactants": {"H2(g)": 2, "O2(g)": 1}, "products": {"H2O(l)": 2}},
  {"name": "Methane combustion", "name_bn": "মিথেনের দহন",
   "reactants": {"CH4(g)": 1, "O2(g)": 2}, "products": {"CO2(g)": 1, "H2O(l)": 2}},
  {"name": "Ethanol combustion", "name_bn": "ইথানলের দহন",
   "reactants": {"C2H5OH(l)": 1, "O2(g)": 3}, "products": {"CO2(g)": 2, "H2O(l)": 3}},
  {"name": "Thermite reaction", "name_bn": "থার্মাইট বিক্রিয়া",
   "reactants": {"Al(s)": 2, "Fe2O3(s)": 1}, "products": {"Al2O3(s)": 1, "Fe(s)": 2}},
  {"name": "Copper sulfate hydration", "name_bn": "কপার সালফেটের হাইড্রেশন (তুঁতে গঠন)",
   "reactants": {"CuSO4(s)": 1, "H2O(l)": 5}, "products": {"CuSO4.5H2O(s)": 1}},
  {"name": "Salt formation", "name_bn": "খাবার লবণ গঠন",
   "reactants": {"Na(s)": 2, "Cl2(g)": 1}, "products": {"NaCl(s)": 2}},
  {"name": "Magnesium burning", "name_bn": "ম্যাগনেসিয়ামের দহন",
   "reactants": {"Mg(s)": 2, "O2(g)": 1}, "products": {"MgO(s)": 2}},
  {"name": "Copper oxidation", "name_bn": "কপারের জারণ",
   "reactants": {"Cu(s)": 2, "O2(g)": 1}, "products": {"CuO(s)": 2}},
  {"name": "HCl formation", "name_bn": "হাইড্রোজেন ক্লোরাইড গঠন",
   "reactants": {"H2(g)": 1, "Cl2(g)": 1}, "products": {"HCl(g)": 2}},
  {"name": "Haber process", "name_bn": "অ্যামোনিয়া গঠন (হেবার প্রক্রিয়া)",
   "reactants": {"N2(g)": 1, "H2(g)": 3}, "products": {"NH3(g)": 2}},
  {"name": "Nitric oxide formation", "name_bn": "নাইট্রিক অক্সাইড গঠন (তাপহারী)",
   "reactants": {"N2(g)": 1, "O2(g)": 1}, "products": {"NO(g)": 2}},
  {"name": "Acetylene formation", "name_bn": "অ্যাসিটিলিন গঠন (তাপহারী)",
   "reactants": {"C(s)": 2, "H2(g)": 1}, "products": {"C2H2(g)": 1}}
]
''',

    "tests/test_engine.py": r'''"""Engine test. Chalao:  py tests/test_engine.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chemistry.engine import ChemEngine, DataUnavailable, parse_formula, pretty, ERROR_MSG

e = ChemEngine()

# 1. formula parser
assert dict(parse_formula("CuSO4.5H2O(s)")) == {"Cu": 1, "S": 1, "O": 9, "H": 10}
assert dict(parse_formula("Ca(OH)2")) == {"Ca": 1, "O": 2, "H": 2}
assert pretty("CuSO4.5H2O(s)") == "CuSO₄·5H₂O"

# 2. protiti reaction balanced kina
for r in e.reactions:
    assert e.is_balanced(r["reactants"], r["products"]), f"NOT BALANCED: {r['name']}"

# 3. Known values
expect = {
    "Thermite reaction": -851.5,
    "Copper sulfate hydration": -79.3,
    "Methane combustion": -890.5,
    "Carbon combustion": -393.5,
    "Nitric oxide formation": 182.6,
}
for r in e.reactions:
    res = e.run_named(r)
    print(f"{res['text']}")
    if r["name"] in expect:
        assert abs(res["dH"] - expect[r["name"]]) < 0.15, (r["name"], res["dH"])

# 4. reaction matching
assert e.find_reactions(["Al(s)", "Fe2O3(s)"])[0]["name"] == "Thermite reaction"

# 5. decomposition
d = e.decomposition("H2O(l)")
print(d["text"], d["products"])
assert d["dH"] == 285.8 and d["products"] == {"H2(g)": 1.0, "O2(g)": 0.5}

# 6. error cases
try:
    e.reaction_enthalpy({"Na(s)": 1}, {"NaCl(s)": 1})
    raise SystemExit("should have failed (unbalanced)")
except DataUnavailable:
    print("OK ->", ERROR_MSG)
try:
    e.dHf("XeF9(s)")
    raise SystemExit("should have failed (unknown)")
except DataUnavailable:
    pass

print("\nALL TESTS PASSED")
''',

    "tools/make_markers.py": r'''"""
ArUco marker generator (card er jonno).
Chalao:  py tools/make_markers.py
Output:  markers/marker_01_H.png ... (print kore card e lagao)
Dictionary main.py er sathe milte hobe: DICT_4X4_50
"""
from pathlib import Path

import cv2
import numpy as np

ARUCO_DICT = cv2.aruco.DICT_4X4_50
ELEMENTS = {1: "H", 2: "O", 3: "C", 4: "Cu", 5: "S", 6: "Na",
            7: "Cl", 8: "Fe", 9: "Al", 10: "Mg", 11: "N"}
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


for mid, el in ELEMENTS.items():
    m = make_marker(mid)
    canvas = np.full((MARKER_PX + 2 * BORDER + 60, MARKER_PX + 2 * BORDER), 255, np.uint8)
    canvas[BORDER:BORDER + MARKER_PX, BORDER:BORDER + MARKER_PX] = m
    cv2.putText(canvas, f"{el}  (ID {mid})", (BORDER, MARKER_PX + BORDER + 45),
                cv2.FONT_HERSHEY_SIMPLEX, 1.3, 0, 3)
    path = out / f"marker_{mid:02d}_{el}.png"
    cv2.imwrite(str(path), canvas)
    print("Saved:", path)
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
    for folder in ("screenshots", "markers"):
        (root / folder).mkdir(exist_ok=True)
    print("\nDone. Ekhon chalao:")
    print("  py tests/test_engine.py")
    print("  py tools/make_markers.py")
    print("  py main.py")


if __name__ == "__main__":
    main()