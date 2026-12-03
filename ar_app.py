"""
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
