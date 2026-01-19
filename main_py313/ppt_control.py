import socket
import pyautogui

UDP_IP = "127.0.0.1"
UDP_PORT = 5055

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))

print("✅ PowerPoint Controller running (Python 3.13)")
print("➡️ Keep PowerPoint slideshow focused.")
print("Press Ctrl+C to stop.\n")

while True:
    data, _ = sock.recvfrom(1024)
    msg = data.decode("utf-8").strip()
    print("Received:", msg)

    # You can swap these if you want opposite behavior
    if msg == "SWIPE_LEFT":
        pyautogui.press("right")   # next slide
    elif msg == "SWIPE_RIGHT":
        pyautogui.press("left")    # previous slide
