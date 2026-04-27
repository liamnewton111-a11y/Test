#!/usr/bin/env python3
"""Run this once to generate the security_camera_guide.pdf"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Preformatted,
    Table, TableStyle, HRFlowable,
)

CODE_FONT = "Courier"
BODY_FONT = "Helvetica"
TITLE_COLOR  = colors.HexColor("#1a1a2e")
ACCENT_COLOR = colors.HexColor("#0077b6")
CODE_BG      = colors.HexColor("#f0f0f0")
STEP_BG      = colors.HexColor("#e8f4fd")

doc = SimpleDocTemplate(
    "security_camera_guide.pdf",
    pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2*cm,  bottomMargin=2*cm,
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "Title2", fontName=f"{BODY_FONT}-Bold", fontSize=22,
    textColor=TITLE_COLOR, spaceAfter=4, leading=28,
)
subtitle_style = ParagraphStyle(
    "Subtitle", fontName=BODY_FONT, fontSize=12,
    textColor=colors.HexColor("#555555"), spaceAfter=12,
)
heading_style = ParagraphStyle(
    "Heading2", fontName=f"{BODY_FONT}-Bold", fontSize=14,
    textColor=ACCENT_COLOR, spaceBefore=14, spaceAfter=6,
)
body_style = ParagraphStyle(
    "Body", fontName=BODY_FONT, fontSize=11,
    leading=16, spaceAfter=6,
)
bullet_style = ParagraphStyle(
    "Bullet", fontName=BODY_FONT, fontSize=11,
    leading=16, leftIndent=18, spaceAfter=4,
    bulletIndent=6,
)
code_style = ParagraphStyle(
    "Code", fontName=CODE_FONT, fontSize=9,
    leading=13, backColor=CODE_BG,
    leftIndent=10, rightIndent=10,
    spaceBefore=6, spaceAfter=6,
)
note_style = ParagraphStyle(
    "Note", fontName=f"{BODY_FONT}-Oblique", fontSize=10,
    textColor=colors.HexColor("#555555"), spaceAfter=6,
)

def step_box(number, title, body_paragraphs):
    """Return a shaded table that looks like a numbered step card."""
    header = Paragraph(f"<font color='#0077b6'><b>Step {number} — {title}</b></font>", body_style)
    content = [header] + body_paragraphs
    t = Table([[content]], colWidths=[16.2*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), STEP_BG),
        ("BOX",        (0,0), (-1,-1), 0.5, ACCENT_COLOR),
        ("ROUNDEDCORNERS", [6]),
        ("TOPPADDING",    (0,0), (-1,-1), 8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
        ("RIGHTPADDING",  (0,0), (-1,-1), 10),
    ]))
    return t

FULL_CODE = '''\
#!/usr/bin/env python3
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
        body { margin: 0; background: #111; display: flex;
               flex-direction: column; align-items: center;
               justify-content: center; min-height: 100vh; }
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
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()

def generate_frames(camera_index=0):
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open camera {camera_index}.")
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            _, buffer = cv2.imencode(
                ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 70]
            )
            yield (
                b"--frame\\r\\n"
                b"Content-Type: image/jpeg\\r\\n\\r\\n"
                + buffer.tobytes()
                + b"\\r\\n"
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
    print(f"  Network: http://{ip}:{PORT}  <-- open on your phone")
    print("  Press Ctrl+C to stop.")
    print("=" * 50)
    app.run(host="0.0.0.0", port=PORT, threaded=True)
'''

story = []

# ── Title block ──────────────────────────────────────────────────────────────
story.append(Paragraph("Security Camera Setup Guide", title_style))
story.append(Paragraph(
    "Stream your laptop webcam live to any phone or browser on your network.",
    subtitle_style,
))
story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT_COLOR))
story.append(Spacer(1, 0.4*cm))

# ── What you need ─────────────────────────────────────────────────────────────
story.append(Paragraph("What You Need", heading_style))
for item in [
    "A laptop with a webcam (Windows, Mac, or Linux)",
    "Python 3 installed — download free at <b>python.org</b>",
    "A phone or tablet on the same Wi-Fi as the laptop",
    "Two free Python libraries: <b>flask</b> and <b>opencv-python</b>",
]:
    story.append(Paragraph(f"• {item}", bullet_style))
story.append(Spacer(1, 0.3*cm))

# ── Step 1 ────────────────────────────────────────────────────────────────────
story.append(step_box(1, "Install the required libraries", [
    Paragraph("Open a terminal (Command Prompt on Windows, Terminal on Mac/Linux) and run:", body_style),
    Preformatted("pip install flask opencv-python", code_style),
    Paragraph("Wait for it to finish. You only need to do this once.", note_style),
]))
story.append(Spacer(1, 0.3*cm))

# ── Step 2 ────────────────────────────────────────────────────────────────────
story.append(step_box(2, "Save the code below as security_camera.py", [
    Paragraph(
        "Open Notepad (Windows) or any text editor, paste the entire code block below, "
        "and save the file as <b>security_camera.py</b> somewhere easy to find "
        "(e.g. your Desktop).",
        body_style,
    ),
]))
story.append(Spacer(1, 0.3*cm))

# ── Code block ────────────────────────────────────────────────────────────────
story.append(Paragraph("Full Source Code — security_camera.py", heading_style))
story.append(Preformatted(FULL_CODE, code_style))
story.append(Spacer(1, 0.3*cm))

# ── Step 3 ────────────────────────────────────────────────────────────────────
story.append(step_box(3, "Run the script", [
    Paragraph("In your terminal, navigate to where you saved the file, then run:", body_style),
    Preformatted("python security_camera.py", code_style),
    Paragraph("You will see output like this:", body_style),
    Preformatted(
        "==================================================\n"
        "  Security Camera is LIVE\n"
        "  Local:   http://127.0.0.1:5000\n"
        "  Network: http://192.168.1.42:5000  <-- open on your phone\n"
        "  Press Ctrl+C to stop.\n"
        "==================================================",
        code_style,
    ),
]))
story.append(Spacer(1, 0.3*cm))

# ── Step 4 ────────────────────────────────────────────────────────────────────
story.append(step_box(4, "Open on your phone", [
    Paragraph(
        "Make sure your phone is connected to the <b>same Wi-Fi</b> as your laptop. "
        "Open any browser on your phone and type in the <b>Network URL</b> shown in "
        "the terminal (it will look like <b>http://192.168.x.x:5000</b>). "
        "The live camera feed will appear instantly — no app needed.",
        body_style,
    ),
]))
story.append(Spacer(1, 0.3*cm))

# ── Sharing over the internet ──────────────────────────────────────────────────
story.append(Paragraph("Sharing With Someone at a Different Location", heading_style))
story.append(Paragraph(
    "If your friend is not on the same Wi-Fi, use <b>ngrok</b> (free) to create "
    "a public link:",
    body_style,
))
for item in [
    "Download ngrok from <b>ngrok.com</b> and create a free account.",
    "Run your camera script first (Step 3 above).",
    "Open a second terminal and run:  <font name='Courier'>ngrok http 5000</font>",
    "ngrok will print a public URL like <b>https://abc123.ngrok.io</b>.",
    "Send that link to your friend — they open it in any browser.",
]:
    story.append(Paragraph(f"• {item}", bullet_style))

story.append(Spacer(1, 0.3*cm))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey))
story.append(Spacer(1, 0.2*cm))

# ── Tips ──────────────────────────────────────────────────────────────────────
story.append(Paragraph("Quick Tips", heading_style))
for tip in [
    "To <b>stop</b> the camera stream, press Ctrl+C in the terminal.",
    "If the camera does not open, change <b>camera_index=0</b> to <b>camera_index=1</b> "
      "inside the <b>generate_frames</b> function.",
    "The ngrok free-plan URL changes every time you restart it.",
    "This guide works on Windows, Mac, and Linux.",
]:
    story.append(Paragraph(f"• {tip}", bullet_style))

doc.build(story)
print("PDF created: security_camera_guide.pdf")
