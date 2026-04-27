#!/usr/bin/env python3
"""
Security Camera Streamer
Streams your laptop webcam over your local network.
Open the printed URL on your phone to watch the live feed.

Requirements:
    pip install flask opencv-python
"""

import socket
import cv2
from flask import Flask, Response, render_template_string

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Security Camera</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { margin: 0; background: #111; display: flex; flex-direction: column;
               align-items: center; justify-content: center; min-height: 100vh; }
        h2   { color: #eee; font-family: sans-serif; margin-bottom: 12px; }
        img  { max-width: 100%; border: 2px solid #444; border-radius: 6px; }
    </style>
</head>
<body>
    <h2>Live Camera Feed</h2>
    <img src="/video_feed" alt="Camera stream">
</body>
</html>
"""

def get_local_ip():
    """Return the machine's LAN IP address."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()

def generate_frames(camera_index=0):
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(
            f"Could not open camera {camera_index}. "
            "Try camera_index=1 if you have multiple cameras."
        )
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + buffer.tobytes()
                + b"\r\n"
            )
    finally:
        cap.release()

@app.route("/")
def index():
    return render_template_string(PAGE)

@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )

if __name__ == "__main__":
    PORT = 5000
    ip = get_local_ip()
    print()
    print("=" * 50)
    print("  Security Camera is LIVE")
    print(f"  Local:   http://127.0.0.1:{PORT}")
    print(f"  Network: http://{ip}:{PORT}   <-- open this on your phone")
    print("  Press Ctrl+C to stop.")
    print("=" * 50)
    print()
    # host="0.0.0.0" makes the server reachable from other devices on the network
    app.run(host="0.0.0.0", port=PORT, threaded=True)
