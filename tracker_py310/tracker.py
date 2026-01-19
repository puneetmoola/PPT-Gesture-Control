import cv2
import mediapipe as mp
import time
import socket
from collections import deque

# Send gestures to Python 3.13 controller
UDP_IP = "127.0.0.1"
UDP_PORT = 5055
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# MediaPipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)
mp_draw = mp.solutions.drawing_utils

# Swipe detection tuning
HISTORY = 10
MIN_SWIPE_PX = 180
MAX_SWIPE_TIME = 0.6
COOLDOWN = 1.0

points = deque(maxlen=HISTORY)
times = deque(maxlen=HISTORY)
last_trigger = 0.0

cap = cv2.VideoCapture(0)

def detect_swipe(points, times):
    if len(points) < HISTORY:
        return None

    (x0, y0) = points[0]
    (x1, y1) = points[-1]
    dt = times[-1] - times[0]
    dx = x1 - x0
    dy = y1 - y0

    if dt <= 0 or dt > MAX_SWIPE_TIME:
        return None
    if abs(dx) < MIN_SWIPE_PX:
        return None
    if abs(dx) < 2 * abs(dy):
        return None

    return "SWIPE_RIGHT" if dx > 0 else "SWIPE_LEFT"

while True:
    ok, frame = cap.read()
    if not ok:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    h, w = frame.shape[:2]
    wrist_xy = None

    if result.multi_hand_landmarks:
        hand_lms = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_lms, mp_hands.HAND_CONNECTIONS)

        wrist = hand_lms.landmark[0]  # wrist landmark
        cx = int(wrist.x * w)
        cy = int(wrist.y * h)
        wrist_xy = (cx, cy)
        cv2.circle(frame, wrist_xy, 8, (0, 0, 255), -1)

    now = time.time()
    if wrist_xy is not None:
        points.append(wrist_xy)
        times.append(now)

        swipe = detect_swipe(points, times)
        if swipe and (now - last_trigger) > COOLDOWN:
            sock.sendto(swipe.encode("utf-8"), (UDP_IP, UDP_PORT))
            print("Sent:", swipe)

            last_trigger = now
            points.clear()
            times.clear()

    cv2.imshow("Hand Tracker (Py3.10)", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
