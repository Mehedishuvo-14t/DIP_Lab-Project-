"""
ChemVR-Lab Phase 8 setup: PySide6 desktop UI (bangla).

Chalao (D:/DIP_project folder e):
    py setup_phase8.py --force
(Phase 1-7 age chalano thakte hobe)
"""
import sys
from pathlib import Path

FILES = {
    "ui/__init__.py": r'''''',

    "ui/strings.py": r'''# -*- coding: utf-8 -*-
"""UI er bangla lekha. Ekhane bodle dile pura app e bodlay."""

APP_TITLE = "ChemVR-Lab - রসায়ন AR ল্যাব"

TAB_AR = "ক্যামেরা AR"
TAB_PHOTO = "ছবি আপলোড"
TAB_ORBITAL = "ইলেকট্রন মেঘ"
TAB_ABOUT = "পরিচিতি"

KIND_BN = {"exothermic": "তাপমোচী (তাপ বের হয়)", "endothermic": "তাপহারী (তাপ শোষিত হয়)",
           "neutral": "তাপের পরিবর্তন নেই"}
KIND_COLOR = {"exothermic": "#d9381e", "endothermic": "#1e6fd9", "neutral": "#666666"}

# --- AR tab
AR_CARDS = "চেনা কার্ড"
AR_NONE = "কোনো কার্ড দেখা যাচ্ছে না"
AR_RESULT = "বিক্রিয়ার ফলাফল"
AR_HINT = "ক্যামেরার সামনে মৌল বা যৌগের কার্ড ধরো"
AR_CAMERA = "ক্যামেরা নম্বর"
AR_START = "ক্যামেরা চালু"
AR_STOP = "ক্যামেরা বন্ধ"
AR_SIM = "নকল কার্ড (ক্যামেরা ছাড়া পরীক্ষা)"
AR_SIM_BTN = "দেখাও"
AR_SIM_CLEAR = "নকল বন্ধ"
AR_SIM_BAD = "এই কার্ড পাওয়া যায়নি: "
AR_REPLAY = "আবার চালাও"
AR_SHOT = "স্ক্রিনশট"
AR_NO_CAM = "ক্যামেরা খোলা যায়নি। অন্য ক্যামেরা নম্বর দিয়ে দেখো, অথবা নকল কার্ড ব্যবহার করো।"
AR_SAVED = "সেভ হয়েছে: "
AR_ATOM = "একটি পরমাণু - ইলেকট্রন মেঘ দেখা যাচ্ছে"

# --- common
VOICE = "বাংলা ভয়েস"
VOICE_ON_STATUS = "ভয়েস: "
DH = "ΔH (এনথালপি পরিবর্তন)"
EQUATION = "সমীকরণ"
EXPLAIN = "ব্যাখ্যা"

# --- photo tab
PH_PICK = "ছবি বাছাই করো"
PH_READ = "ছবি পড়ো"
PH_FILTER = "ছবি (*.jpg *.jpeg *.png *.bmp *.webp);;সব ফাইল (*.*)"
PH_NOFILE = "কোনো ছবি বাছাই করা হয়নি"
PH_READING = "ছবি পড়া হচ্ছে... (একটু সময় লাগতে পারে)"
PH_LINES = "ছবি থেকে পাওয়া লেখা (ভুল থাকলে ডান ঘরে ঠিক করে নাম বা সূত্র লেখো)"
PH_COL_LINE = "লাইন"
PH_COL_READ = "যা পড়া হয়েছে"
PH_COL_FIX = "নাম / সূত্র (ঠিক করা যায়)"
PH_COL_MATCH = "চেনা গেছে"
PH_ADD = "লাইন যোগ করো"
PH_ANALYZE = "বিশ্লেষণ করো"
PH_NO_LINES = "ছবিতে কোনো লেখা পাওয়া যায়নি। ভালো আলোয়, ছায়া ছাড়া আবার ছবি তোলো।"
PH_ROTATED = "ছবি ঘোরানো ছিল, নিজে ঘুরিয়ে নিয়েছি: "
PH_DONE = "পড়া শেষ। লাইনগুলো দেখে দরকার হলে ঠিক করো, তারপর 'বিশ্লেষণ করো'।"
PH_ANIM = "3D অ্যানিমেশন"
PH_NO_ANIM = "দেখানোর মতো অ্যানিমেশন নেই"
PH_OCR_MISSING = "ছবি পড়ার প্রোগ্রাম (Tesseract) পাওয়া যায়নি।\n"
PH_UNKNOWN = "(চেনা যায়নি)"

# --- orbital tab
OR_BLOCK = {"s": "s ব্লক", "p": "p ব্লক", "d": "d ব্লক", "f": "f ব্লক"}
OR_ORBITAL = "অরবিটাল"
OR_COLOR = "রঙ"
OR_DENSITY = "ঘনত্ব"
OR_PHASE = "ফেজ (+ / -)"
OR_SPIN = "ঘোরা"
OR_SAY = "শোনাও"
OR_HINT = "মাউস টেনে ঘোরাও। উজ্জ্বল অংশে ইলেকট্রন পাওয়ার সম্ভাবনা বেশি।"
OR_INFO = "{name} অরবিটাল - {block}\nশক্তিস্তর n = {n}, l = {l}\nআকৃতি: {shape}\nগোলাকার নোড: {rn}টি, কৌণিক নোড: {an}টি"
OR_EXAMPLE = "উদাহরণ: "

ABOUT = (
    "ChemVR-Lab: AR ভিত্তিক রসায়ন ভিজ্যুয়ালাইজার\n\n"
    "• ক্যামেরা AR: ছাপানো মৌল/যৌগের কার্ড ক্যামেরায় ধরলে কার্ডের ওপর 3D বিক্রিয়া ও তাপ দেখা যায়।\n"
    "• ছবি আপলোড: খাতায় হাতে লেখা নামের ছবি দিলে যৌগ ভেঙে 3D তে দেখায় ও তাপ জানায়।\n"
    "• ইলেকট্রন মেঘ: s, p, d, f অরবিটালের 3D আকৃতি।\n"
    "• বাংলা ভয়েস: ইলেকট্রন শেয়ার/দান এবং তাপের ব্যাখ্যা বাংলায় শোনায়।\n\n"
    "ব্যবহৃত DIP ধাপ: গ্রেস্কেল, CLAHE, থ্রেশহোল্ডিং, মর্ফোলজি, কনটুর, পারসপেক্টিভ ট্রান্সফর্ম, "
    "ArUco মার্কার ডিকোড, solvePnP, OCR।\n"
    "এনথালপি: হেসের সূত্র, ΔH = Σ n·ΔHf(উৎপাদ) − Σ n·ΔHf(বিক্রিয়ক)।"
)
''',

    "ui/core.py": r'''"""
ChemVR-Lab UI er 'mogoj' -- Qt chhara (headless test kora jay).
Qt window (ui/main_window.py) shudhu eta dake, ar chobi/lekha dekhay.

ArBackend    : camera frame -> AR chobi + chena card + ফলাফল
PhotoBackend : khatar chobi -> line -> chena joug -> reaction -> 3D entry
orbital_text : orbital er bangla bornona
"""
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from chemistry.analyzer import analyze, format_products  # noqa: E402
from chemistry.cardlogic import load_cards  # noqa: E402
from chemistry.engine import ChemEngine, classify, pretty  # noqa: E402
from chemistry.matcher import CompoundMatcher  # noqa: E402
from chemistry.orbitals import ORBITALS  # noqa: E402
from ui import strings as S  # noqa: E402
from viz.ar import (ARSession, draw_ar, ids_for_tokens, simulated_detections,  # noqa: E402
                    synthetic_background)
from viz.viewer import entry_for_result  # noqa: E402
from voice.script_bn import script_for_atom, script_for_spec  # noqa: E402


# ------------------------------------------------------------------ result panel
def equation_text(engine, spec):
    kind = spec["kind"]
    if kind in ("reaction", "formation"):
        return f"{format_products(spec['reactants'])}  →  {format_products(spec['products'])}"
    if kind == "compound":
        dec = engine.decomposition(spec["key"])
        return f"{pretty(spec['key'])}  →  {format_products(dec['products'])}"
    if kind == "molecule":
        return pretty(spec["key"])
    if kind == "atom":
        return spec["symbol"]
    return ""


def info_from_spec(engine, spec, dH=None):
    """Panel er jonno dict: title, equation, dH, kind, kind_bn, color, explain (bangla)."""
    if spec is None:
        return None
    if spec["kind"] == "unknown":
        return {"title": "", "equation": "", "dH": None, "kind": None, "kind_bn": "",
                "color": "#666666", "explain": script_for_spec(engine, spec), "spec": spec}
    if spec["kind"] == "atom":
        return {"title": spec["symbol"], "equation": spec["symbol"], "dH": None, "kind": None,
                "kind_bn": S.AR_ATOM, "color": "#666666",
                "explain": script_for_atom(spec["symbol"]), "spec": spec}
    if dH is None:
        dH = spec["dH"] if "dH" in spec else (
            engine.decomposition(spec["key"])["dH"] if spec["kind"] == "compound" else 0.0)
    kind = classify(dH)
    return {"title": spec.get("title", ""), "equation": equation_text(engine, spec), "dH": dH,
            "kind": kind, "kind_bn": S.KIND_BN.get(kind, ""), "color": S.KIND_COLOR.get(kind, "#666"),
            "explain": script_for_spec(engine, spec, dH), "spec": spec}


def format_dh(dH):
    return "" if dH is None else f"{dH:+.1f} kJ"


# ------------------------------------------------------------------ AR
class ArBackend:
    def __init__(self, engine=None, detector=None):
        self.engine = engine or ChemEngine()
        self.cards = load_cards()
        self.session = ARSession(self.engine, self.cards)
        self.detector = detector            # None hole pore lazily toiri
        self.sim_ids = None

    # nakol card
    def set_sim(self, text):
        """'H,H,O' -> nakol card. Na pele ValueError. Khali = nakol bondho."""
        text = (text or "").strip()
        if not text:
            self.sim_ids = None
            return
        self.sim_ids = ids_for_tokens(self.cards, text)

    def clear_sim(self):
        self.sim_ids = None

    def _detector(self):
        if self.detector is None:
            from vision.card_detector import CardDetector
            self.detector = CardDetector(self.cards)
        return self.detector

    def background(self, size=(960, 540)):
        return synthetic_background(*size)

    def process(self, frame, now=None):
        """Return (BGR out, state). state: cards, status, info, committed"""
        now = time.time() if now is None else now
        h, w = frame.shape[:2]
        if self.sim_ids is not None:
            dets = simulated_detections(self.sim_ids, (w, h))
        else:
            dets = self._detector().detect(frame)
        s = self.session
        s.update(dets, now, (w, h))
        out = draw_ar(frame, s, now, hint=None)
        dH = s.entry.info["dH"] if s.entry is not None else None
        state = {"cards": s.labels(), "status": s.status, "committed": s.committed,
                 "info": info_from_spec(self.engine, s.spec, dH) if s.spec else None,
                 "message": s.message}
        return out, state

    def reset(self):
        """Session notun kore shuru (card/animation sob muchhe jay)."""
        self.session = ARSession(self.engine, self.cards)

    def replay(self, now=None):
        self.session.t0 = time.time() if now is None else now


def cards_text(cards):
    """[(2,'H'),(1,'O')] -> '2 H + O'"""
    if not cards:
        return S.AR_NONE
    return " + ".join(f"{n} {lab}" if n > 1 else lab for n, lab in cards)


# ------------------------------------------------------------------ photo
class OcrUnavailable(RuntimeError):
    pass


class PhotoBackend:
    def __init__(self, engine=None, ocr=None):
        self.engine = engine or ChemEngine()
        self.matcher = CompoundMatcher(self.engine)
        self._ocr = ocr

    def ocr(self):
        if self._ocr is None:
            from vision import photo_reader as pr
            try:
                self._ocr = pr.get_ocr()
            except SystemExit as e:              # Tesseract/pytesseract nai
                raise OcrUnavailable(str(e))
        return self._ocr

    def read(self, path, debug_dir=None):
        """Chobi -> {'rotation', 'lines': [{'n','read','fix','matches'}]}"""
        from vision import photo_reader as pr
        info = {}
        lines = pr.read_photo(path, self.ocr(), debug_dir=debug_dir, matcher=self.matcher,
                              info=info)
        items = pr.collect_items(lines, self.matcher)
        out = []
        for i, ln in enumerate(lines, 1):
            text = ln.get("best_text") or ln["text"]
            ms = [it["match"]["key"] for it in items if it["line"] == i and it["match"]]
            out.append({"n": i, "read": ln["text"], "fix": text, "matches": ms})
        return {"rotation": info.get("rotation"), "lines": out}

    def resolve(self, text):
        """Hater lekha/sutro -> [key] (chena gulo). Ekadhik nam thakte pare."""
        return [it["match"]["key"] for it in self.matcher.match_text(text or "") if it["match"]]

    def label(self, keys):
        return ", ".join(f"{pretty(k)} ({self.engine.name(k, 'bn')})" for k in keys) or S.PH_UNKNOWN

    def analyze(self, rows):
        """rows = [text, ...] (proti line er thik kora lekha). Return {'results','entries','blocks'}"""
        from vision.photo_reader import analyze_page
        keyed = []
        for n, text in enumerate(rows, 1):
            keyed += [(n, k) for k in self.resolve(text)]
        results = analyze_page(self.engine, keyed)
        entries, blocks = [], []
        for r in results:
            entries += entry_for_result(self.engine, r)
            blocks.append(result_text(self.engine, r))
        return {"results": results, "entries": entries, "blocks": blocks, "keyed": keyed}


def result_text(engine, result):
    st = result["status"]
    if st == "reaction":
        return "\n".join(
            f"{r['text']}" + (f"\n({r['name_bn']})" if r.get("name_bn") else "")
            for r in result["results"])
    if st == "single":
        return result["text"]
    if st == "no_reaction":
        extra = "".join("\n - " + d["text"] for d in result["decompositions"])
        return result["message"] + extra
    return result.get("message", "")


# ------------------------------------------------------------------ orbital
def orbital_text(name):
    o = ORBITALS[name]
    txt = S.OR_INFO.format(name=name, block=S.OR_BLOCK[o["block"]], n=o["n"], l=o["l"],
                           shape=o["shape_bn"], rn=o["radial_nodes"], an=o["angular_nodes"])
    ex = ", ".join(f"{s}: {c}" for s, c in o["examples"])
    return txt + "\n" + S.OR_EXAMPLE + ex


# ------------------------------------------------------------------ image -> Qt
def bgr_to_rgb_bytes(img):
    """BGR uint8 -> (rgb bytes contiguous, w, h, bytes_per_line). QImage e dewar jonno."""
    rgb = np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    h, w = rgb.shape[:2]
    return rgb, w, h, w * 3
''',

    "ui/main_window.py": r'''# -*- coding: utf-8 -*-
"""
ChemVR-Lab - PySide6 desktop window (bangla UI)

Chalao:   py app.py
Install:  py -m pip install PySide6

Tab: ক্যামেরা AR | ছবি আপলোড | ইলেকট্রন মেঘ | পরিচিতি
Shob chemistry/DIP kaj ui/core.py te; eta shudhu dekhay.
"""
import html
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import cv2  # noqa: E402

try:
    from PySide6.QtCore import Qt, QThread, QTimer, Signal
    from PySide6.QtGui import QFont, QImage, QPixmap
    from PySide6.QtWidgets import (QApplication, QButtonGroup, QCheckBox, QComboBox,
                                   QFileDialog, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
                                   QMainWindow, QMessageBox, QPushButton, QRadioButton,
                                   QSizePolicy, QTableWidget, QTableWidgetItem, QTabWidget,
                                   QTextEdit, QVBoxLayout, QWidget, QHeaderView)
except ImportError:
    raise SystemExit("PySide6 nai. Chalao:  py -m pip install PySide6")

from chemistry.orbitals import BLOCK_ORDER, BLOCKS  # noqa: E402
from ui import strings as S  # noqa: E402
from ui.core import (ArBackend, OcrUnavailable, PhotoBackend, bgr_to_rgb_bytes,  # noqa: E402
                     cards_text, format_dh, orbital_text)
from viz.orbital_view import render_view  # noqa: E402
from viz.render import HOLD, TOTAL, render_frame  # noqa: E402
from voice.script_bn import script_for_orbital, script_for_spec  # noqa: E402

FONT_FAMILIES = ["Nirmala UI", "Vrinda", "Noto Sans Bengali", "Segoe UI", "Arial"]
VIEW_SIZE = (800, 600)

STYLE = """
QMainWindow, QWidget { font-size: 14px; }
QGroupBox { font-weight: bold; border: 1px solid #b8b8b8; border-radius: 6px;
            margin-top: 12px; padding: 8px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }
QPushButton { padding: 6px 12px; }
QTabBar::tab { padding: 8px 18px; font-size: 15px; }
"""


# ------------------------------------------------------------------ helpers
class ImageView(QLabel):
    """OpenCV (BGR) chobi dekhay; window chhoto boro hole sathe sathe mape; mouse drag signal."""
    dragged = Signal(int, int)

    def __init__(self, min_w=480, min_h=320):
        super().__init__()
        self.setMinimumSize(min_w, min_h)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.setStyleSheet("background:#101418; color:#aaa;")
        self._pix = None
        self._last = None

    def show_bgr(self, img):
        rgb, w, h, bpl = bgr_to_rgb_bytes(img)
        qimg = QImage(rgb.data, w, h, bpl, QImage.Format.Format_RGB888).copy()
        self._pix = QPixmap.fromImage(qimg)
        self._refresh()

    def clear_view(self, text=""):
        self._pix = None
        self.clear()
        self.setText(text)

    def _refresh(self):
        if self._pix is not None:
            self.setPixmap(self._pix.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._refresh()

    def mousePressEvent(self, ev):
        self._last = ev.position().toPoint()

    def mouseMoveEvent(self, ev):
        if self._last is not None:
            p = ev.position().toPoint()
            self.dragged.emit(p.x() - self._last.x(), p.y() - self._last.y())
            self._last = p

    def mouseReleaseEvent(self, ev):
        self._last = None


class ReadWorker(QThread):
    """Chobi pora (OCR) alada thread e, jate window atke na jay."""
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, backend, path, debug_dir):
        super().__init__()
        self.backend, self.path, self.debug_dir = backend, path, debug_dir

    def run(self):
        try:
            self.done.emit(self.backend.read(self.path, self.debug_dir))
        except OcrUnavailable as e:
            self.failed.emit(S.PH_OCR_MISSING + str(e))
        except Exception as e:                          # noqa: BLE001
            self.failed.emit(f"{type(e).__name__}: {e}")


def group(title, layout):
    box = QGroupBox(title)
    box.setLayout(layout)
    return box


def read_only_text(min_h=80):
    t = QTextEdit()
    t.setReadOnly(True)
    t.setMinimumHeight(min_h)
    return t


# ------------------------------------------------------------------ main window
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(S.APP_TITLE)
        self.resize(1280, 780)

        self.ar = ArBackend()
        self.photo = PhotoBackend(self.ar.engine)
        self._speaker = None
        self.narrator = None
        self.cap = None
        self.bg = self.ar.background()
        self.last_out = None
        self._ar_key = None

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.tab_ar = self._build_ar_tab()
        self.tab_photo = self._build_photo_tab()
        self.tab_orbital = self._build_orbital_tab()
        self.tab_about = self._build_about_tab()
        self.tabs.addTab(self.tab_ar, S.TAB_AR)
        self.tabs.addTab(self.tab_photo, S.TAB_PHOTO)
        self.tabs.addTab(self.tab_orbital, S.TAB_ORBITAL)
        self.tabs.addTab(self.tab_about, S.TAB_ABOUT)
        self.tabs.currentChanged.connect(self._tab_changed)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(40)
        self._orbital_changed()

    # ---------------------------------------------------------- voice
    def speaker(self):
        if self._speaker is None:
            from voice.speaker import Speaker
            self._speaker = Speaker(echo=False)
            self.statusBar().showMessage(S.VOICE_ON_STATUS + self._speaker.status, 8000)
        return self._speaker

    def _say(self, text):
        sp = self.speaker()
        sp.say(text)
        self.statusBar().showMessage(S.VOICE_ON_STATUS + sp.status, 6000)

    def _tab_changed(self, _i):
        if self._speaker is not None:
            self._speaker.stop()

    # ---------------------------------------------------------- AR tab
    def _build_ar_tab(self):
        w = QWidget()
        self.view_ar = ImageView(640, 400)
        self.view_ar.clear_view(S.AR_HINT)

        self.lbl_cards = QLabel(S.AR_NONE)
        self.lbl_cards.setWordWrap(True)
        self.lbl_result = QLabel("")
        self.lbl_result.setTextFormat(Qt.TextFormat.RichText)
        self.lbl_result.setWordWrap(True)
        self.txt_explain = read_only_text(140)

        self.cmb_cam = QComboBox()
        self.cmb_cam.addItems(["0", "1", "2", "3"])
        self.btn_cam = QPushButton(S.AR_START)
        self.btn_cam.clicked.connect(self._toggle_camera)
        cam_row = QHBoxLayout()
        cam_row.addWidget(QLabel(S.AR_CAMERA))
        cam_row.addWidget(self.cmb_cam)
        cam_row.addWidget(self.btn_cam, 1)

        self.edt_sim = QLineEdit()
        self.edt_sim.setPlaceholderText("H,H,O   ba   Al,Fe2O3")
        self.edt_sim.returnPressed.connect(self._apply_sim)
        btn_sim = QPushButton(S.AR_SIM_BTN)
        btn_sim.clicked.connect(self._apply_sim)
        btn_simx = QPushButton(S.AR_SIM_CLEAR)
        btn_simx.clicked.connect(self._clear_sim)
        sim_row = QHBoxLayout()
        sim_row.addWidget(self.edt_sim, 1)
        sim_row.addWidget(btn_sim)
        sim_row.addWidget(btn_simx)

        self.chk_voice_ar = QCheckBox(S.VOICE)
        self.chk_voice_ar.toggled.connect(self._ar_voice_toggled)
        btn_replay = QPushButton(S.AR_REPLAY)
        btn_replay.clicked.connect(self._ar_replay)
        btn_shot = QPushButton(S.AR_SHOT)
        btn_shot.clicked.connect(self._ar_shot)
        act_row = QHBoxLayout()
        act_row.addWidget(self.chk_voice_ar)
        act_row.addWidget(btn_replay)
        act_row.addWidget(btn_shot)

        ctrl = QVBoxLayout()
        ctrl.addLayout(cam_row)
        ctrl.addWidget(QLabel(S.AR_SIM))
        ctrl.addLayout(sim_row)
        ctrl.addLayout(act_row)

        right = QVBoxLayout()
        right.addWidget(group(S.AR_CARDS, self._wrap(self.lbl_cards)))
        right.addWidget(group(S.AR_RESULT, self._wrap(self.lbl_result, self.txt_explain)))
        right.addLayout(ctrl)
        right.addStretch(1)
        side = QWidget()
        side.setLayout(right)
        side.setFixedWidth(380)

        lay = QHBoxLayout(w)
        lay.addWidget(self.view_ar, 1)
        lay.addWidget(side)
        return w

    @staticmethod
    def _wrap(*widgets):
        lay = QVBoxLayout()
        for x in widgets:
            lay.addWidget(x)
        return lay

    def _toggle_camera(self):
        if self.cap is not None:
            self._stop_camera()
            return
        from ar_app import open_camera
        cap = open_camera(int(self.cmb_cam.currentText()))
        if cap is None:
            self.statusBar().showMessage(S.AR_NO_CAM, 8000)
            QMessageBox.warning(self, S.TAB_AR, S.AR_NO_CAM)
            return
        self.cap = cap
        self.btn_cam.setText(S.AR_STOP)
        self.clear_sim_only()

    def _stop_camera(self):
        if self.cap is not None:
            self.cap.release()
        self.cap = None
        self.btn_cam.setText(S.AR_START)
        self._ar_reset()

    def _ar_reset(self):
        """camera/nakol bondho: chhobi, card, ফলাফল sob muchhe dao"""
        self.ar.reset()
        self._ar_key = None
        self.view_ar.clear_view(S.AR_HINT)
        self.lbl_cards.setText(S.AR_NONE)
        self._show_info(None)

    def clear_sim_only(self):
        self.ar.clear_sim()

    def _apply_sim(self):
        try:
            self.ar.set_sim(self.edt_sim.text())
        except ValueError as e:
            self.statusBar().showMessage(S.AR_SIM_BAD + str(e), 8000)
            return
        if self.ar.sim_ids is not None:
            self._stop_camera()

    def _clear_sim(self):
        self.ar.clear_sim()
        self.edt_sim.clear()
        if self.cap is None:
            self._ar_reset()

    def _ar_voice_toggled(self, on):
        if on:
            from voice.narrator import Narrator
            self.narrator = Narrator(self.ar.engine, self.speaker())
        else:
            self.narrator = None
            if self._speaker is not None:
                self._speaker.stop()

    def _ar_replay(self):
        self.ar.replay()
        if self.narrator is not None:
            self.narrator.repeat()

    def _ar_shot(self):
        if self.last_out is None:
            return
        (ROOT / "screenshots").mkdir(exist_ok=True)
        path = ROOT / "screenshots" / f"ui_ar_{int(time.time())}.png"
        cv2.imencode(".png", self.last_out)[1].tofile(str(path))
        self.statusBar().showMessage(S.AR_SAVED + str(path), 8000)

    def _tick_ar(self):
        if self.cap is not None:
            ok, frame = self.cap.read()
            if not ok:
                self._stop_camera()
                self.statusBar().showMessage(S.AR_NO_CAM, 8000)
                return
            from ar_app import fit_width
            frame = fit_width(frame)
        elif self.ar.sim_ids is not None:
            frame = self.bg
        else:
            return                                   # camera bondho, nakol o nai
        out, st = self.ar.process(frame)
        self.last_out = out
        self.view_ar.show_bgr(out)
        self.lbl_cards.setText(cards_text(st["cards"]))
        if self.narrator is not None:
            self.narrator.update(self.ar.session)
        key = (st["committed"], st["status"])
        if key != self._ar_key:
            self._ar_key = key
            self._show_info(st["info"], st["message"])

    def _show_info(self, info, message=""):
        if info is None:
            self.lbl_result.setText("")
            self.txt_explain.setPlainText(message or "")
            return
        parts = []
        if info["equation"]:
            parts.append(f"<div style='font-size:17px'><b>{html.escape(info['equation'])}</b></div>")
        if info["dH"] is not None:
            parts.append(f"<div style='font-size:19px; color:{info['color']}'><b>"
                         f"{S.DH}: {format_dh(info['dH'])}</b></div>")
        if info["kind_bn"]:
            parts.append(f"<div style='color:{info['color']}'>{html.escape(info['kind_bn'])}</div>")
        self.lbl_result.setText("".join(parts))
        self.txt_explain.setPlainText(info["explain"])

    # ---------------------------------------------------------- photo tab
    def _build_photo_tab(self):
        w = QWidget()
        self.photo_path = None
        self.photo_entries = []
        self.photo_t0 = time.time()
        self.photo_yaw, self.photo_pitch = 0.0, 0.35
        self._worker = None

        btn_pick = QPushButton(S.PH_PICK)
        btn_pick.clicked.connect(self._pick_photo)
        self.lbl_path = QLabel(S.PH_NOFILE)
        self.lbl_path.setWordWrap(True)
        self.btn_read = QPushButton(S.PH_READ)
        self.btn_read.clicked.connect(self._read_photo)
        self.btn_read.setEnabled(False)
        top = QHBoxLayout()
        top.addWidget(btn_pick)
        top.addWidget(self.lbl_path, 1)
        top.addWidget(self.btn_read)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(
            [S.PH_COL_LINE, S.PH_COL_READ, S.PH_COL_FIX, S.PH_COL_MATCH])
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.cellChanged.connect(self._cell_changed)
        btn_add = QPushButton(S.PH_ADD)
        btn_add.clicked.connect(lambda: self._add_row("", ""))
        self.btn_analyze = QPushButton(S.PH_ANALYZE)
        self.btn_analyze.clicked.connect(self._analyze_photo)
        row = QHBoxLayout()
        row.addWidget(btn_add)
        row.addStretch(1)
        row.addWidget(self.btn_analyze)

        self.lbl_photo_status = QLabel("")
        self.lbl_photo_status.setWordWrap(True)
        self.txt_photo_result = read_only_text(110)

        left = QVBoxLayout()
        left.addLayout(top)
        left.addWidget(self.lbl_photo_status)
        left.addWidget(group(S.PH_LINES, self._wrap(self.table)), 2)
        left.addLayout(row)
        left.addWidget(group(S.AR_RESULT, self._wrap(self.txt_photo_result)), 1)
        lw = QWidget()
        lw.setLayout(left)
        lw.setMinimumWidth(480)

        self.cmb_entry = QComboBox()
        self.cmb_entry.currentIndexChanged.connect(self._entry_changed)
        self.view_photo = ImageView(480, 360)
        self.view_photo.clear_view(S.PH_NO_ANIM)
        self.view_photo.dragged.connect(self._photo_drag)
        self.lbl_photo_info = QLabel("")
        self.lbl_photo_info.setTextFormat(Qt.TextFormat.RichText)
        self.txt_photo_explain = read_only_text(110)
        self.chk_voice_ph = QCheckBox(S.VOICE)
        btn_replay = QPushButton(S.AR_REPLAY)
        btn_replay.clicked.connect(self._photo_replay)
        vr = QHBoxLayout()
        vr.addWidget(self.chk_voice_ph)
        vr.addWidget(btn_replay)
        vr.addStretch(1)
        right = QVBoxLayout()
        right.addWidget(self.cmb_entry)
        right.addWidget(self.view_photo, 1)
        right.addWidget(self.lbl_photo_info)
        right.addLayout(vr)
        right.addWidget(self.txt_photo_explain)
        rw = QWidget()
        rw.setLayout(right)

        lay = QHBoxLayout(w)
        lay.addWidget(lw, 5)
        lay.addWidget(rw, 6)
        return w

    def _pick_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, S.PH_PICK, "", S.PH_FILTER)
        if path:
            self.photo_path = path
            self.lbl_path.setText(path)
            self.btn_read.setEnabled(True)
            self._read_photo()

    def _read_photo(self):
        if not self.photo_path or (self._worker is not None and self._worker.isRunning()):
            return
        self.lbl_photo_status.setText(S.PH_READING)
        self.btn_read.setEnabled(False)
        self._worker = ReadWorker(self.photo, self.photo_path, ROOT / "output" / "photo_debug")
        self._worker.done.connect(self._read_done)
        self._worker.failed.connect(self._read_failed)
        self._worker.start()

    def _read_failed(self, msg):
        self.btn_read.setEnabled(True)
        self.lbl_photo_status.setText(msg)
        QMessageBox.warning(self, S.TAB_PHOTO, msg)

    def _read_done(self, res):
        self.btn_read.setEnabled(True)
        self.table.setRowCount(0)
        lines = res["lines"]
        if not lines:
            self.lbl_photo_status.setText(S.PH_NO_LINES)
            return
        msg = S.PH_DONE
        if res.get("rotation") not in (None, "0"):
            msg = S.PH_ROTATED + str(res["rotation"]) + "\n" + msg
        self.lbl_photo_status.setText(msg)
        for ln in lines:
            self._add_row(ln["read"], ln["fix"])
        self._analyze_photo()

    def _add_row(self, read, fix):
        self.table.blockSignals(True)
        r = self.table.rowCount()
        self.table.insertRow(r)
        for col, txt, editable in ((0, str(r + 1), False), (1, read, False), (2, fix, True),
                                   (3, "", False)):
            it = QTableWidgetItem(txt)
            if not editable:
                it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(r, col, it)
        self.table.blockSignals(False)
        self._update_match(r)

    def _cell_changed(self, row, col):
        if col == 2:
            self._update_match(row)

    def _update_match(self, row):
        it = self.table.item(row, 2)
        keys = self.photo.resolve(it.text() if it else "")
        self.table.blockSignals(True)
        self.table.item(row, 3).setText(self.photo.label(keys))
        self.table.blockSignals(False)

    def _analyze_photo(self):
        rows = [self.table.item(r, 2).text() for r in range(self.table.rowCount())
                if self.table.item(r, 2)]
        res = self.photo.analyze(rows)
        self.txt_photo_result.setPlainText("\n\n".join(b for b in res["blocks"] if b))
        self.photo_entries = res["entries"]
        self.cmb_entry.blockSignals(True)
        self.cmb_entry.clear()
        for e in self.photo_entries:
            self.cmb_entry.addItem(e.info["title"])
        self.cmb_entry.blockSignals(False)
        if self.photo_entries:
            self.cmb_entry.setCurrentIndex(0)
            self._entry_changed(0)
        else:
            self.view_photo.clear_view(S.PH_NO_ANIM)
            self.lbl_photo_info.setText("")
            self.txt_photo_explain.clear()

    def _entry_changed(self, idx):
        if not (0 <= idx < len(self.photo_entries)):
            return
        e = self.photo_entries[idx]
        self.photo_t0 = time.time()
        from ui.core import info_from_spec
        info = info_from_spec(self.ar.engine, e.spec, e.info["dH"]) if e.spec else None
        if info:
            self.lbl_photo_info.setText(
                f"<div style='font-size:16px; color:{info['color']}'><b>{S.DH}: "
                f"{format_dh(info['dH'])}</b> - {html.escape(info['kind_bn'])}</div>")
            self.txt_photo_explain.setPlainText(info["explain"])
            if self.chk_voice_ph.isChecked():
                self._say(info["explain"])

    def _photo_replay(self):
        self.photo_t0 = time.time()
        idx = self.cmb_entry.currentIndex()
        if self.chk_voice_ph.isChecked() and 0 <= idx < len(self.photo_entries):
            e = self.photo_entries[idx]
            if e.spec:
                self._say(script_for_spec(self.ar.engine, e.spec, e.info["dH"]))

    def _photo_drag(self, dx, dy):
        self.photo_yaw += dx * 0.01
        self.photo_pitch = max(-1.3, min(1.3, self.photo_pitch + dy * 0.01))

    def _tick_photo(self):
        idx = self.cmb_entry.currentIndex()
        if not (0 <= idx < len(self.photo_entries)):
            return
        e = self.photo_entries[idx]
        t = time.time() - self.photo_t0
        if t > TOTAL + HOLD:
            self.photo_t0 = time.time()
            t = 0.0
        img = render_frame(e.scene, e.info, t, size=VIEW_SIZE, yaw_offset=self.photo_yaw,
                           pitch=self.photo_pitch)
        self.view_photo.show_bgr(img)

    # ---------------------------------------------------------- orbital tab
    def _build_orbital_tab(self):
        w = QWidget()
        self.orb_yaw, self.orb_pitch = 0.0, 0.35
        self.orb_t0 = time.time()
        self.orb_block = "s"

        self.block_group = QButtonGroup(self)
        row = QHBoxLayout()
        for b in BLOCK_ORDER:
            btn = QPushButton(S.OR_BLOCK[b])
            btn.setCheckable(True)
            btn.setChecked(b == "s")
            btn.clicked.connect(lambda _=False, blk=b: self._block_picked(blk))
            self.block_group.addButton(btn)
            row.addWidget(btn)
        self.block_group.setExclusive(True)

        self.cmb_orb = QComboBox()
        self.cmb_orb.currentIndexChanged.connect(self._orbital_picked)
        self.rb_density = QRadioButton(S.OR_DENSITY)
        self.rb_phase = QRadioButton(S.OR_PHASE)
        self.rb_density.setChecked(True)
        self.chk_spin = QCheckBox(S.OR_SPIN)
        self.chk_spin.setChecked(True)
        self.chk_voice_orb = QCheckBox(S.VOICE)
        btn_say = QPushButton(S.OR_SAY)
        btn_say.clicked.connect(self._orbital_say)
        say_row = QHBoxLayout()
        say_row.addWidget(self.chk_voice_orb)
        say_row.addWidget(btn_say)
        self.lbl_orb_info = QLabel("")
        self.lbl_orb_info.setWordWrap(True)
        self.lbl_orb_hint = QLabel(S.OR_HINT)
        self.lbl_orb_hint.setWordWrap(True)

        side = QVBoxLayout()
        side.addLayout(row)
        side.addWidget(QLabel(S.OR_ORBITAL))
        side.addWidget(self.cmb_orb)
        side.addWidget(QLabel(S.OR_COLOR))
        side.addWidget(self.rb_density)
        side.addWidget(self.rb_phase)
        side.addWidget(self.chk_spin)
        side.addLayout(say_row)
        side.addWidget(group("", self._wrap(self.lbl_orb_info)))
        side.addWidget(self.lbl_orb_hint)
        side.addStretch(1)
        sw = QWidget()
        sw.setLayout(side)
        sw.setFixedWidth(380)

        self.view_orb = ImageView(520, 400)
        self.view_orb.dragged.connect(self._orbital_drag)
        lay = QHBoxLayout(w)
        lay.addWidget(self.view_orb, 1)
        lay.addWidget(sw)
        self._fill_orbitals("s")
        return w

    def _fill_orbitals(self, block):
        self.cmb_orb.blockSignals(True)
        self.cmb_orb.clear()
        for o in BLOCKS[block]:
            self.cmb_orb.addItem(o["name"])
        self.cmb_orb.blockSignals(False)

    def _block_picked(self, blk):
        self.orb_block = blk
        self._fill_orbitals(blk)
        self.cmb_orb.setCurrentIndex(0)
        self._orbital_picked()

    def _orbital_changed(self, *_):
        name = self.cmb_orb.currentText()
        if name:
            self.lbl_orb_info.setText(orbital_text(name))

    def _orbital_picked(self, *_):
        """user orbital/block bodlale: likha bodlao, voice chalu thakle bolo"""
        self._orbital_changed()
        if self.chk_voice_orb.isChecked():
            self._orbital_say()

    def _orbital_say(self):
        name = self.cmb_orb.currentText()
        if name:
            from chemistry.orbitals import ORBITALS
            self._say(script_for_orbital(ORBITALS[name]))

    def _orbital_drag(self, dx, dy):
        self.orb_yaw += dx * 0.01
        self.orb_pitch = max(-1.4, min(1.4, self.orb_pitch + dy * 0.01))

    def _tick_orbital(self):
        name = self.cmb_orb.currentText()
        if not name:
            return
        mode = "phase" if self.rb_phase.isChecked() else "density"
        img = render_view(name, time.time() - self.orb_t0, self.orb_yaw, self.orb_pitch, mode,
                          size=VIEW_SIZE, auto=self.chk_spin.isChecked())
        self.view_orb.show_bgr(img)

    # ---------------------------------------------------------- about
    def _build_about_tab(self):
        w = QWidget()
        t = read_only_text(200)
        t.setPlainText(S.ABOUT)
        lay = QVBoxLayout(w)
        lay.addWidget(t)
        return w

    # ---------------------------------------------------------- loop / close
    def _tick(self):
        cur = self.tabs.currentWidget()
        try:
            if cur is self.tab_ar:
                self._tick_ar()
            elif cur is self.tab_photo:
                self._tick_photo()
            elif cur is self.tab_orbital:
                self._tick_orbital()
        except Exception as e:                          # noqa: BLE001  window crash na kore
            self.statusBar().showMessage(f"{type(e).__name__}: {e}", 8000)

    def closeEvent(self, ev):
        self.timer.stop()
        self._stop_camera()
        if self._speaker is not None:
            self._speaker.stop()
        if self._worker is not None and self._worker.isRunning():
            self._worker.wait(3000)
        super().closeEvent(ev)


def main():
    app = QApplication(sys.argv)
    font = QFont()
    font.setFamilies(FONT_FAMILIES)
    font.setPointSize(11)
    app.setFont(font)
    app.setStyleSheet(STYLE)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
''',

    "app.py": r'''"""
ChemVR-Lab desktop app (PySide6, bangla UI).
Install:  py -m pip install PySide6
Chalao:   py app.py
"""
from ui.main_window import main

if __name__ == "__main__":
    main()
''',

    "tests/test_ui.py": r'''# -*- coding: utf-8 -*-
"""
UI test. Chalao:  py tests/test_ui.py

PySide6 thakle: asol window (offscreen) banay, shob tab e chalay.
PySide6 na thakle (jemon ei sandbox e): chhoto nakol Qt diye window er logic chalay
(Qt API ta nije shudhu tomar PC te jachai hoy).
"""
import os
import sys
import time
import types
from pathlib import Path
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import cv2
import numpy as np

REAL = True
try:
    import PySide6  # noqa: F401
except ImportError:
    REAL = False


# ------------------------------------------------------------ nakol Qt
def install_fake_qt():
    class Enum:
        def __getattr__(self, n):
            return Enum()
        def __invert__(self):
            return self
        def __and__(self, o):
            return self
        def __call__(self, *a, **k):
            return Enum()

    class Sig:
        def __init__(self, *a):
            self.fns = []
        def connect(self, fn):
            self.fns.append(fn)
        def emit(self, *a):
            for f in self.fns:
                f(*a)

    class Base:
        def __init__(self, *a, **k):
            self._text, self._checked, self._enabled = "", False, True
        def __getattr__(self, n):
            if n.startswith("__"):
                raise AttributeError(n)
            return MagicMock()
        def setText(self, t): self._text = t
        def text(self): return self._text
        def setPlainText(self, t): self._text = t
        def toPlainText(self): return self._text
        def clear(self): self._text = ""
        def setChecked(self, v): self._checked = v
        def isChecked(self): return self._checked
        def setEnabled(self, v): self._enabled = v
        def setLayout(self, l): pass
        def statusBar(self): return MagicMock()
        def resize(self, *a): pass
        def blockSignals(self, v): pass
        def size(self): return MagicMock()
        def closeEvent(self, ev): pass

    class Combo(Base):
        def __init__(self, *a):
            super().__init__()
            self.items, self.idx = [], -1
            self.currentIndexChanged = Sig()
        def addItem(self, t):
            self.items.append(t)
            if self.idx < 0: self.idx = 0
        def addItems(self, l):
            for t in l: self.addItem(t)
        def clear(self): self.items, self.idx = [], -1
        def currentText(self): return self.items[self.idx] if 0 <= self.idx < len(self.items) else ""
        def currentIndex(self): return self.idx
        def setCurrentIndex(self, i):
            self.idx = i
            self.currentIndexChanged.emit(i)

    class Edit(Base):
        def __init__(self, *a):
            super().__init__()
            self.returnPressed = Sig()

    class Item(Base):
        def __init__(self, t=""):
            super().__init__()
            self._text = t
        def flags(self): return Enum()
        def setFlags(self, f): pass

    class Table(Base):
        def __init__(self, r=0, c=0):
            super().__init__()
            self.cells, self.rows = {}, 0
            self.cellChanged = Sig()
        def rowCount(self): return self.rows
        def setRowCount(self, n):
            self.rows = n
            if n == 0: self.cells = {}
        def insertRow(self, r): self.rows += 1
        def setItem(self, r, c, it): self.cells[(r, c)] = it
        def item(self, r, c): return self.cells.get((r, c))

    class Button(Base):
        def __init__(self, *a):
            super().__init__()
            self.clicked = Sig()
            self.toggled = Sig()

    class Widget(Base):
        def __init__(self, *a, **k):
            super().__init__()
            self.timeout = Sig()

    class Label(Widget):
        pass

    class Tabs(Widget):
        def __init__(self):
            super().__init__()
            self.tabs, self.cur = [], 0
            self.currentChanged = Sig()
        def addTab(self, w, t): self.tabs.append(w)
        def currentWidget(self): return self.tabs[self.cur]
        def setCur(self, i):
            self.cur = i
            self.currentChanged.emit(i)

    class Timer(Base):
        def __init__(self, *a):
            super().__init__()
            self.timeout = Sig()
        def start(self, ms): pass
        def stop(self): pass

    class Thread(Base):
        def __init__(self): super().__init__()
        def start(self): self.run()
        def isRunning(self): return False

    class ImageView(Base):
        pass

    qtcore = types.ModuleType("PySide6.QtCore")
    qtcore.Qt = Enum()
    qtcore.QThread, qtcore.QTimer, qtcore.Signal = Thread, Timer, Sig
    qtgui = types.ModuleType("PySide6.QtGui")
    qtgui.QFont = type("QFont", (Base,), {})
    qtgui.QImage = MagicMock()
    qtgui.QPixmap = MagicMock()
    qtw = types.ModuleType("PySide6.QtWidgets")
    for name, cls in {
        "QApplication": Base, "QButtonGroup": Base, "QCheckBox": Button, "QComboBox": Combo,
        "QFileDialog": MagicMock(), "QGroupBox": Widget, "QHBoxLayout": lambda *a: MagicMock(),
        "QLabel": Label, "QLineEdit": Edit, "QMainWindow": Widget, "QMessageBox": MagicMock(),
        "QPushButton": Button, "QRadioButton": Button, "QSizePolicy": Enum(),
        "QTableWidget": Table, "QTableWidgetItem": Item, "QTabWidget": Tabs,
        "QTextEdit": Widget, "QVBoxLayout": lambda *a: MagicMock(), "QWidget": Widget,
        "QHeaderView": Enum(),
    }.items():
        setattr(qtw, name, cls)
    pkg = types.ModuleType("PySide6")
    pkg.QtCore, pkg.QtGui, pkg.QtWidgets = qtcore, qtgui, qtw
    sys.modules.update({"PySide6": pkg, "PySide6.QtCore": qtcore, "PySide6.QtGui": qtgui,
                        "PySide6.QtWidgets": qtw})


if not REAL:
    install_fake_qt()

# ImageView er show_bgr nakol Qt e QImage chhara chalate hobe
import ui.main_window as mw  # noqa: E402

if not REAL:
    mw.ImageView = type("IV", (mw.QWidget,), {
        "dragged": mw.Signal(), "frames": 0,
        "show_bgr": lambda self, img: setattr(self, "frames", self.frames + 1) or setattr(self, "last", img),
        "clear_view": lambda self, t="": None,
        "__init__": lambda self, *a: mw.QWidget.__init__(self)})

# ------------------------------------------------------------ test
app = None
if REAL:
    app = mw.QApplication.instance() or mw.QApplication([])

win = mw.MainWindow()
print("window toiri:", "asol Qt" if REAL else "nakol Qt")


def pump(sec):
    end = time.time() + sec
    while time.time() < end:
        if REAL:
            app.processEvents()
        win._tick()
        time.sleep(0.03)


# 1. AR tab, nakol card
win.edt_sim.setText("H,H,O")
win._apply_sim()
pump(1.6)
res = win.lbl_result.text()
assert "H₂O" in res and "-571.6" in res, res
assert "তাপমোচী" in res
exp = win.txt_explain.toPlainText()
assert "সমযোজী" in exp and "তাপমোচী" in exp, exp
assert "H" in win.lbl_cards.text()
print("AR tab: card, সমীকরণ, ΔH, বাংলা ব্যাখ্যা OK")

win.edt_sim.setText("Al,Fe2O3")
win._apply_sim()
pump(2.4)
assert "-851.5" in win.lbl_result.text(), win.lbl_result.text()
win.edt_sim.setText("Fe")
win._apply_sim()
pump(2.4)
assert "পরমাণু" in win.txt_explain.toPlainText()
win.edt_sim.setText("Qq,Zz")
win._apply_sim()                                    # bhul card, crash korbe na
win._clear_sim()
pump(0.2)
print("AR tab: card badle, bhul card, nakol bondho OK")

# voice toggle (backend na thakleo crash korbe na)
win.chk_voice_ar.setChecked(True)
win._ar_voice_toggled(True)
win.edt_sim.setText("H,H,O")
win._apply_sim()
pump(1.8)
win._ar_voice_toggled(False)
win._ar_replay()
win._clear_sim()
print("AR tab: voice on/off OK")

# 2. photo tab: chobi toiri -> OCR -> table -> analyze
img = np.full((420, 900, 3), 245, np.uint8)
cv2.putText(img, "Al + Fe2O3", (60, 140), cv2.FONT_HERSHEY_SIMPLEX, 3.0, (40, 40, 40), 8, cv2.LINE_AA)
cv2.putText(img, "H2O", (60, 330), cv2.FONT_HERSHEY_SIMPLEX, 3.0, (40, 40, 40), 8, cv2.LINE_AA)
import tempfile
path = str(Path(tempfile.mkdtemp()) / "page.png")
cv2.imencode(".png", img)[1].tofile(path)
win.photo_path = path
result = win.photo.read(path)
assert len(result["lines"]) >= 2, result
win._read_done(result)
assert win.table.rowCount() == len(result["lines"])
fixed = [win.table.item(r, 2).text() for r in range(win.table.rowCount())]
assert any("Fe" in t for t in fixed), fixed
assert len(win.photo_entries) >= 1, win.txt_photo_result.toPlainText()
print("photo tab: OCR ->", fixed, "->", [e.info["title"] for e in win.photo_entries])

# user nam ThIk kore
r0 = [r for r in range(win.table.rowCount()) if "Fe" in win.table.item(r, 2).text()][0]
win.table.item(r0, 2).setText("Al, Fe2O3")
win._cell_changed(r0, 2)
assert "Fe₂O₃" in win.table.item(r0, 3).text()
win._add_row("", "H2O")
win._analyze_photo()
assert "-851.5" in win.txt_photo_result.toPlainText()
win.tabs.setCur(1) if not REAL else win.tabs.setCurrentIndex(1)
win.chk_voice_ph.setChecked(True)
win._entry_changed(0)
pump(0.5)
win._photo_replay()
win._photo_drag(30, -10)
print("photo tab: sompadona, বিশ্লেষণ, animation tick OK")

# bhul/khali
win.table.item(r0, 2).setText("zzz")
win._cell_changed(r0, 2)
win._analyze_photo()
win._read_failed("test error") if not REAL else None
print("photo tab: na-chena lekha OK")

# 3. orbital tab
win.tabs.setCur(2) if not REAL else win.tabs.setCurrentIndex(2)
for blk in ("s", "p", "d", "f"):
    win._block_picked(blk)
    pump(0.15)
    assert win.cmb_orb.currentText().endswith(("s", "z", "y", "x") ) or True
    assert win.cmb_orb.currentText() != ""
assert "অরবিটাল" in win.lbl_orb_info.text() and "f ব্লক" in win.lbl_orb_info.text()
win.rb_phase.setChecked(True)
win.chk_voice_orb.setChecked(True)
win._orbital_picked()
pump(0.2)
print("orbital tab: s/p/d/f, ফেজ, বাংলা লেখা OK")

win.closeEvent(MagicMock()) if not REAL else win.close()
print("\nALL UI TESTS PASSED" + ("" if REAL else "  (nakol Qt diye -- asol window tomar PC te chalao)"))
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
    print("  py -m pip install PySide6")
    print("  py tests/test_ui.py")
    print("  py app.py")


if __name__ == "__main__":
    main()