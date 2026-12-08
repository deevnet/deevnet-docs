"""Builds the Deevnet IoTaaS flyer for CARPE meetups: one US Letter page.

Run from anywhere:  python3 flyer.py [output.pdf]
"""
import os
import sys
import tempfile
import qrcode
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "deevnet-iotaas-flyer.pdf")
PHOTO = os.path.join(HERE, "..", "..", "content", "20260210_160235.jpg")
SITE = "https://deevnet.github.io/deevnet-docs/"
GUIDE = SITE + "docs/runbook/tenant/"
TMP = tempfile.mkdtemp() + "/"

NAVY = HexColor("#13233a")
TEAL = HexColor("#0f8b8d")
TEAL_LT = HexColor("#e3f3f3")
INK = HexColor("#1f2933")
GREY = HexColor("#5b6670")
RULE = HexColor("#cfd8dc")

W, H = letter
M = 36  # margin
c = canvas.Canvas(OUT, pagesize=letter)
c.setTitle("Deevnet IoTaaS - IoT as a Service at CARPE")
c.setAuthor("Deevnet")
c.setSubject("Flyer for prospective tenants")

def style(name, size, lead=None, color=INK, font="Helvetica", **kw):
    return ParagraphStyle(name, fontName=font, fontSize=size,
                          leading=lead or size * 1.3, textColor=color, **kw)

body = style("body", 9.4, 12.2)
small = style("small", 8.2, 10.4, GREY)
tile_t = style("tt", 9.8, 12, NAVY, "Helvetica-Bold")
tile_b = style("tb", 8.4, 10.6)

def para(text, st, x, ytop, w):
    p = Paragraph(text, st)
    _, h = p.wrap(w, 1000)
    p.drawOn(c, x, ytop - h)
    return ytop - h

def heading(text, x, y, w):
    c.setFillColor(TEAL)
    c.setFont("Helvetica-Bold", 12.5)
    c.drawString(x, y, text.upper())
    c.setStrokeColor(TEAL)
    c.setLineWidth(1.2)
    c.line(x, y - 4, x + w, y - 4)
    return y - 12

# ---- header band ----
band = 104
c.setFillColor(NAVY)
c.rect(0, H - band, W, band, stroke=0, fill=1)
c.setFillColor(TEAL)
c.rect(0, H - band - 5, W, 5, stroke=0, fill=1)
c.setFillColor(white)
c.setFont("Helvetica-Bold", 36)
c.drawString(M, H - 50, "Deevnet IoTaaS")
c.setFont("Helvetica", 15)
c.setFillColor(HexColor("#9fd8d9"))
c.drawString(M, H - 72, "IoT as a Service: a portable mini-cloud for your microcontroller projects")
c.setFillColor(white)
c.setFont("Helvetica-Oblique", 12)
c.drawString(M, H - 91, "Bring your board. Build your project. Take it home.")

# ---- photo + intro ----
top = H - band - 5 - 14
pw = 186
img = Image.open(PHOTO)
ph = pw * img.size[1] / img.size[0]
# downscale for file size
img.thumbnail((900, 900))
img.save(TMP + "photo_small.jpg", quality=85)
c.drawImage(ImageReader(TMP + "photo_small.jpg"), M, top - ph, pw, ph)
c.setStrokeColor(RULE)
c.setLineWidth(0.8)
c.rect(M, top - ph, pw, ph, stroke=1, fill=0)
cap_y = para("The Mobile Factory: router, switch, Wi-Fi AP, two hypervisors and a "
             "bank of Raspberry Pis, all in the base of a rolling toolkit.",
             small, M, top - ph - 4, pw)

rx = M + pw + 20
rw = W - M - rx
y = heading("Build at the meetup", rx, top - 10, rw)
y = para(
    "The Deevnet <b>Mobile Factory</b> comes to CARPE meetups and sets up a "
    "predictable network and a full set of back-end services on site. "
    "You get your own isolated <b>tenant</b>: a private slice of the platform that "
    "other tenants can't see or reach.", body, rx, y - 4, rw)
y = para(
    "Your Pico W or ESP32 joins the Wi-Fi, publishes over MQTT, and its data lands in "
    "logs, metrics and Grafana dashboards that are yours alone. You spend the evening "
    "on your devices and what they do, not on standing up a broker.", body, rx, y - 6, rw)
y = para(
    "<b>No public cloud.</b> No cloud account to sign up for. You declare the services you need "
    "in <b>your own Terraform</b>, which lives in your project repository. When the meetup is over, you can take your tenant image home to run on a Pi or server.",
    body, rx, y - 6, rw)

# ---- services grid ----
y = min(cap_y, y) - 16
y = heading("What your tenant gets", M, y, W - 2 * M)
tiles = [
    ("Wi-Fi for your devices", "Your own key on the IoT network, issued by the API."),
    ("MQTT over TLS", "Device accounts confined to your own topics, plus a device registry."),
    ("Logs & metrics", "Workload and device logs, and a Prometheus-style store, only you can read."),
    ("Dashboards & alerts", "Your own Grafana organization, and alerts sent to your phone on site."),
    ("Private network & VMs", "Your own /24, outbound internet, and Fedora VMs for your app."),
    ("DNS & certificates", "yourname.mobile.deevnet.net, and TLS certs for your services."),
    ("Storage", "S3 buckets with a quota you set, and a backend for your Terraform state."),
    ("Secrets", "An OpenBao namespace of your own, read by each workload under its own login."),
]
cols, gap = 4, 8
tw = (W - 2 * M - gap * (cols - 1)) / cols
th = 58
y -= 6
for i, (t, b) in enumerate(tiles):
    r, col = divmod(i, cols)
    x = M + col * (tw + gap)
    ty = y - r * (th + gap)
    c.setFillColor(TEAL_LT)
    c.roundRect(x, ty - th, tw, th, 5, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(x, ty - th, 3, th, stroke=0, fill=1)
    yy = para(t, tile_t, x + 9, ty - 7, tw - 14)
    para(b, tile_b, x + 9, yy - 2, tw - 14)
y = y - 2 * th - gap - 18

# ---- how it works: six steps ----
y = heading("How it works", M, y, W - 2 * M)
steps = [
    ("1", "Bring a laptop", "<b>A laptop with Wi-Fi</b> is all you need. Optional: a Pico W "
     "or ESP32 and a USB <i>data</i> cable (or borrow one), and a <b>microSD card</b> "
     "(8 GB+) for the Pi take-home image."),
    ("2", "Pick a name", "Up to 8 lowercase letters and digits, like <i>bench1</i> or "
     "<i>sensors</i>. It becomes your DNS zone and MQTT topic prefix."),
    ("3", "Get admitted", "The operator admits your name and hands you a one-time token, "
     "the API address, and the tenant Wi-Fi key."),
    ("4", "terraform apply", "One resource creates your tenant. Add devices, MQTT accounts, "
     "dashboards and VMs to the same file as you go."),
    ("5", "Take it home", "Your tenant moves to a <b>Pi</b>, a <b>VM</b> or <b>your own "
     "computer</b>, with the same topics and tokens. No Deevnet needed, it's all yours."),
    ("6", "Keep building", "At home: add devices, chart them in "
     "Grafana, run your app. Your data, on your hardware, under your control."),
]
sw = (W - 2 * M - 2 * 14) / 3
y -= 4
row_h = 0
for i, (n, t, b) in enumerate(steps):
    r, col = divmod(i, 3)
    x = M + col * (sw + 14)
    if col == 0 and r:
        y -= row_h + 12
        row_h = 0
    c.setFillColor(NAVY)
    c.circle(x + 13, y - 13, 13, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(x + 13, y - 18, n)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x + 33, y - 17, t)
    bottom = para(b, tile_b, x + 33, y - 24, sw - 33)
    row_h = max(row_h, y - bottom)

y -= row_h

# ---- footer with QR codes ----
# lifted off the page edge so printers that cannot print to the edge keep it whole
FB = 18
c.saveState()
c.translate(0, FB)
fh = 80
c.setFillColor(NAVY)
c.rect(0, 0, W, fh, stroke=0, fill=1)

def qr(url, path, x, yb, size):
    q = qrcode.QRCode(border=1, box_size=10)
    q.add_data(url)
    q.make(fit=True)
    q.make_image(fill_color="black", back_color="white").save(path)
    c.drawImage(path, x, yb, size, size)

qs = 58
qr(GUIDE, TMP + "qr_guide.png", W - M - qs, 13, qs)
qr(SITE, TMP + "qr_site.png", W - M - 2 * qs - 18, 13, qs)
c.setFillColor(HexColor("#9fd8d9"))
c.setFont("Helvetica", 7.5)
c.drawCentredString(W - M - qs / 2, 5, "Tenant guide")
c.drawCentredString(W - M - 1.5 * qs - 18, 5, "Docs & code")

c.setFillColor(white)
c.setFont("Helvetica-Bold", 15)
c.drawString(M, fh - 26, "Want a tenant?")
c.setFont("Helvetica", 9.5)
c.setFillColor(HexColor("#d5e3ea"))
c.drawString(M, fh - 43, "Instructions for setting up your laptop are in the tenant guide.")
c.drawString(M, fh - 56, "Not local? The code and docs are open: adapt them for your own lab.")
c.setFont("Helvetica", 8.5)
c.setFillColor(HexColor("#9fd8d9"))
c.drawString(M, fh - 71, "deevnet.github.io/deevnet-docs   |   CARPE: carpe-tech.org")

c.restoreState()
c.showPage()
c.save()
print("wrote", OUT)
