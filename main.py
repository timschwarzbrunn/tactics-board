import cv2
import numpy as np
from datetime import datetime
from pathlib import Path
from scipy.interpolate import splprep, splev

SCREENSHOTS_DIR = Path(__file__).parent / "screenshots"

ARROW_THICKNESS = 3
ARROWHEAD_LENGTH = 25
ARROWHEAD_SPREAD = np.pi / 5
CLOSE_DIST = 20  # px threshold for "same position" to end an arrow
ZOOM_STEP = 0.1
ZOOM_MIN = 1.0
ZOOM_MAX = 8.0

COLOR_MAP = {
    ord("1"): (0, 0, 255),  # red
    ord("2"): (0, 200, 0),  # green
    ord("3"): (255, 80, 0),  # blue
}

arrows: list[tuple[list[tuple[int, int]], tuple[int, int, int]]] = []
current_points: list[tuple[int, int]] = []
current_color: tuple[int, int, int] = COLOR_MAP[ord("1")]
mouse_pos: tuple[int, int] = (0, 0)
paused = False
frozen_frame = None
zoom_level = 1.0


def _draw_arrowhead(img, p1, p2, color, thickness):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    if np.hypot(dx, dy) < 1:
        return
    angle = np.arctan2(dy, dx)
    length = max(ARROWHEAD_LENGTH, thickness * 4)
    left = (
        int(p2[0] - length * np.cos(angle - ARROWHEAD_SPREAD)),
        int(p2[1] - length * np.sin(angle - ARROWHEAD_SPREAD)),
    )
    right = (
        int(p2[0] - length * np.cos(angle + ARROWHEAD_SPREAD)),
        int(p2[1] - length * np.sin(angle + ARROWHEAD_SPREAD)),
    )
    cv2.fillPoly(img, [np.array([p2, left, right], dtype=np.int32)], color)


def draw_spline_arrow(
    img, points, color=COLOR_MAP[ord("1")], thickness=ARROW_THICKNESS
):
    if not points:
        return
    if len(points) == 1:
        cv2.circle(img, points[0], thickness * 2, color, -1)
        return

    pts = np.array(points, dtype=np.float64)

    if len(points) == 2:
        cv2.line(img, points[0], points[1], color, thickness)
        _draw_arrowhead(img, points[0], points[1], color, thickness)
        return

    try:
        k = min(3, len(points) - 1)
        tck, _ = splprep([pts[:, 0], pts[:, 1]], s=0, k=k)
        u_new = np.linspace(0, 1, 300)
        x_new, y_new = splev(u_new, tck)
        spline = np.column_stack([x_new, y_new]).astype(np.int32)
        cv2.polylines(img, [spline.reshape(-1, 1, 2)], False, color, thickness)
        look_back = max(1, len(spline) // 15)
        _draw_arrowhead(
            img, tuple(spline[-look_back - 1]), tuple(spline[-1]), color, thickness
        )
    except Exception:
        pts_int = pts.astype(np.int32)
        cv2.polylines(img, [pts_int.reshape(-1, 1, 2)], False, color, thickness)
        _draw_arrowhead(img, tuple(pts_int[-2]), tuple(pts_int[-1]), color, thickness)


def apply_zoom(frame, zoom):
    if zoom == 1.0:
        return frame
    h, w = frame.shape[:2]
    ch, cw = int(h / zoom), int(w / zoom)
    y1, x1 = (h - ch) // 2, (w - cw) // 2
    return cv2.resize(
        frame[y1 : y1 + ch, x1 : x1 + cw], (w, h), interpolation=cv2.INTER_LINEAR
    )


def mouse_callback(event, x, y, flags, param):
    global current_points, arrows, mouse_pos, current_color
    if event == cv2.EVENT_MOUSEMOVE:
        mouse_pos = (x, y)
    elif event == cv2.EVENT_LBUTTONDOWN:
        mouse_pos = (x, y)
        if (
            current_points
            and np.hypot(x - current_points[-1][0], y - current_points[-1][1])
            < CLOSE_DIST
        ):
            if len(current_points) >= 2:
                arrows.append((list(current_points), current_color))
            current_points.clear()
        else:
            current_points.append((x, y))


def main():
    global \
        paused, \
        frozen_frame, \
        arrows, \
        current_points, \
        mouse_pos, \
        zoom_level, \
        current_color

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: cannot open camera")
        return

    win = "Tactics Board"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    cv2.setMouseCallback(win, mouse_callback)

    while True:
        if not paused:
            ret, frame = cap.read()
            if not ret:
                print("Error: lost camera feed")
                break
            frame = cv2.flip(frame, 1)
            frozen_frame = frame.copy()
        else:
            frame = frozen_frame.copy()

        frame = apply_zoom(frame, zoom_level)

        for points, color in arrows:
            draw_spline_arrow(frame, points, color=color)
        if current_points:
            last = current_points[-1]
            preview = (
                current_points + [mouse_pos]
                if np.hypot(mouse_pos[0] - last[0], mouse_pos[1] - last[1]) > 2
                else current_points
            )
            draw_spline_arrow(frame, preview, color=current_color)

        cv2.imshow(win, frame)

        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), 27):  # q or ESC
            break
        elif key == ord(" "):
            paused = not paused
        elif key == ord("c"):
            arrows.clear()
            current_points.clear()
        elif key == ord("r"):
            current_points.clear()
        elif key in (ord("+"), ord("=")):  # = is unshifted + on most keyboards
            zoom_level = min(ZOOM_MAX, round(zoom_level + ZOOM_STEP, 2))
        elif key == ord("-"):
            zoom_level = max(ZOOM_MIN, round(zoom_level - ZOOM_STEP, 2))
        elif key == ord("0"):
            zoom_level = 1.0
        elif key in COLOR_MAP:
            current_color = COLOR_MAP[key]
        elif key == ord("s"):
            SCREENSHOTS_DIR.mkdir(exist_ok=True)
            ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            path = SCREENSHOTS_DIR / f"screenshot_{ts}.png"
            cv2.imwrite(str(path), frame)
            print(f"Saved {path}")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
