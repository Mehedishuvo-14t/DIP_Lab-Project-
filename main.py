"""
ChemVR-Lab - Phase 1
Camera + Preprocessing + Card (contour) detection + ArUco marker detection

Keys:  q = quit   s = save screenshot (screenshots/ folder)
"""
import os
import time
import cv2
import numpy as np

# ---------------- Settings ----------------
CAM_INDEX = 0                 # kaj na korle 1 diye try koro
MIN_CARD_AREA = 4000          # choto noise contour bad dewar jonno
ARUCO_DICT = cv2.aruco.DICT_4X4_50
ELEMENT_MAP = {1: "H", 2: "O", 3: "C"}   # marker ID -> element


def nothing(_):
    pass


def make_trackbars():
    cv2.namedWindow("HSV Mask")
    cv2.createTrackbar("H min", "HSV Mask", 35, 179, nothing)
    cv2.createTrackbar("H max", "HSV Mask", 85, 179, nothing)
    cv2.createTrackbar("S min", "HSV Mask", 80, 255, nothing)
    cv2.createTrackbar("S max", "HSV Mask", 255, 255, nothing)
    cv2.createTrackbar("V min", "HSV Mask", 60, 255, nothing)
    cv2.createTrackbar("V max", "HSV Mask", 255, 255, nothing)


def preprocess(frame):
    """Noise komano + lighting thik kora."""
    blur = cv2.GaussianBlur(frame, (5, 5), 0)
    gray = cv2.cvtColor(blur, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gray_eq = clahe.apply(gray)
    return blur, gray_eq


def color_segmentation(blur):
    """BGR -> HSV, trackbar er range diye mask banano + morphology."""
    hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)
    g = lambda n: cv2.getTrackbarPos(n, "HSV Mask")
    lower = np.array([g("H min"), g("S min"), g("V min")])
    upper = np.array([g("H max"), g("S max"), g("V max")])
    mask = cv2.inRange(hsv, lower, upper)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask


def threshold_and_edges(gray_eq):
    thresh = cv2.adaptiveThreshold(
        gray_eq, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 31, 7)
    edges = cv2.Canny(gray_eq, 60, 150)
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)
    return thresh, edges


def find_cards(edges):
    """Contour theke 4-kona (card) shape khuje ber kora."""
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    cards = []
    for c in contours:
        if cv2.contourArea(c) < MIN_CARD_AREA:
            continue
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4 and cv2.isContourConvex(approx):
            cards.append(approx.reshape(4, 2))
    return cards


def order_points(pts):
    """4 ta point ke TL, TR, BR, BL order e sajano."""
    pts = np.array(pts, dtype="float32")
    s = pts.sum(axis=1)
    d = np.diff(pts, axis=1).ravel()
    return np.array([pts[np.argmin(s)], pts[np.argmin(d)],
                     pts[np.argmax(s)], pts[np.argmax(d)]], dtype="float32")


def warp_card(frame, pts, size=(200, 280)):
    """Perspective transform: card ke shoja (top-down) kore dekha."""
    src = order_points(pts)
    w, h = size
    dst = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], dtype="float32")
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(frame, M, size)


def make_aruco_detector():
    """OpenCV 5.x (ar 4.7+) API use kore; na pele purono 4.x API te fallback."""
    if not hasattr(cv2, "aruco"):
        raise RuntimeError("cv2.aruco nai. 'py -m pip install opencv-contrib-python' chalao.")
    dictionary = cv2.aruco.getPredefinedDictionary(ARUCO_DICT)
    if hasattr(cv2.aruco, "ArucoDetector"):
        detector = cv2.aruco.ArucoDetector(dictionary, cv2.aruco.DetectorParameters())

        def detect(gray):
            corners, ids, _ = detector.detectMarkers(gray)
            return corners, ids
    else:  # purono API
        params = cv2.aruco.DetectorParameters_create()

        def detect(gray):
            corners, ids, _ = cv2.aruco.detectMarkers(gray, dictionary, parameters=params)
            return corners, ids
    return detect


def open_camera():
    """Windows e DSHOW, na hole MSMF/default backend try kore."""
    for backend in (cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY):
        cap = cv2.VideoCapture(CAM_INDEX, backend)
        if cap.isOpened():
            return cap
        cap.release()
    return None


def main():
    print("OpenCV version:", cv2.__version__)
    cap = open_camera()
    if cap is None:
        print("Camera khola jaini. CAM_INDEX poriborton kore dekho (0, 1, 2).")
        return

    detect_markers = make_aruco_detector()
    make_trackbars()
    os.makedirs("screenshots", exist_ok=True)
    prev = time.time()

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        blur, gray_eq = preprocess(frame)
        mask = color_segmentation(blur)
        thresh, edges = threshold_and_edges(gray_eq)
        cards = find_cards(edges)

        view = frame.copy()

        # contour diye paoya card gulo (green)
        for pts in cards:
            cv2.polylines(view, [pts.reshape(-1, 1, 2)], True, (0, 255, 0), 2)

        # ArUco marker detect (element chena)
        corners, ids = detect_markers(gray_eq)
        if ids is not None:
            # nijer drawing: version-er upor nirbhor kore na
            for c, i in zip(corners, ids.ravel()):
                cv2.polylines(view, [c.reshape(-1, 1, 2).astype(np.int32)],
                              True, (255, 0, 255), 2)
                name = ELEMENT_MAP.get(int(i), "?")
                x, y = c[0][0].astype(int)
                cv2.putText(view, name, (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        # FPS
        now = time.time()
        fps = 1 / (now - prev) if now > prev else 0
        prev = now
        cv2.putText(view, f"FPS: {fps:.0f}  Cards: {len(cards)}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        cv2.imshow("ChemVR-Lab - Output", view)
        cv2.imshow("CLAHE Gray", gray_eq)
        cv2.imshow("Adaptive Threshold", thresh)
        cv2.imshow("Canny Edges", edges)
        cv2.imshow("HSV Mask", mask)

        # prothom card er top-down view
        if cards:
            cv2.imshow("Warped Card", warp_card(frame, cards[0]))

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("s"):
            name = f"screenshots/shot_{int(time.time())}.png"
            cv2.imwrite(name, view)
            print("Saved:", name)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()