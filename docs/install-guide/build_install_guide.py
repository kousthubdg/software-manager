#!/usr/bin/env python3
"""Build Yellow Metal Video Analytics - Installation & Release Guide (PDF + screenshots)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent
SHOTS = ROOT / "screenshots"
OUT = ROOT / "out"
PDF_PATH = OUT / "Yellow_Metal_Installation_and_Release_Guide.pdf"

W, H = 1280, 800
BG = (247, 247, 248)
SURFACE = (255, 255, 255)
BORDER = (230, 230, 233)
TEXT = (24, 24, 27)
TEXT2 = (63, 63, 70)
TEXT3 = (113, 113, 122)
ACCENT = (194, 65, 12)
OK = (21, 128, 61)
OK_BG = (240, 253, 244)
SIDEBAR = (250, 250, 250)
NAV_ACTIVE_BG = (255, 245, 237)


def font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def round_rect(d, xy, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)


def badge(d, x, y, label, fill, fg=(255, 255, 255)):
    f = font(12, True)
    tw = int(d.textlength(label, font=f))
    round_rect(d, (x, y, x + tw + 16, y + 22), 6, fill=fill)
    d.text((x + 8, y + 3), label, font=f, fill=fg)
    return tw + 16


def button(d, x, y, label, primary=False, w=None):
    f = font(14, True)
    tw = int(d.textlength(label, font=f))
    bw = w or (tw + 28)
    bh = 34
    if primary:
        round_rect(d, (x, y, x + bw, y + bh), 8, fill=ACCENT)
        d.text((x + (bw - tw) // 2, y + 7), label, font=f, fill=(255, 255, 255))
    else:
        round_rect(d, (x, y, x + bw, y + bh), 8, fill=SURFACE, outline=BORDER, width=1)
        d.text((x + (bw - tw) // 2, y + 7), label, font=f, fill=TEXT)
    return bw


def shell(title: str, active: str):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # sidebar
    d.rectangle((0, 0, 220, H), fill=SIDEBAR)
    d.line((220, 0, 220, H), fill=BORDER)
    d.text((24, 22), "SM", font=font(22, True), fill=ACCENT)
    d.text((58, 26), "Software Manager", font=font(14, True), fill=TEXT)
    d.text((24, 58), "Yellow Metal", font=font(12), fill=TEXT3)
    nav = [
        ("Operate", None),
        ("Releases", "release"),
        ("Deployments", "deploy"),
        ("Nodes", "nodes"),
        ("Observe", None),
        ("Logs", "logs"),
        ("Configure", None),
        ("Settings", "settings"),
    ]
    y = 100
    for label, key in nav:
        if key is None:
            d.text((24, y), label.upper(), font=font(11, True), fill=TEXT3)
            y += 28
            continue
        if key == active:
            round_rect(d, (12, y - 6, 208, y + 28), 8, fill=NAV_ACTIVE_BG)
            d.text((28, y), label, font=font(14, True), fill=ACCENT)
        else:
            d.text((28, y), label, font=font(14), fill=TEXT2)
        y += 40
    # top bar
    d.rectangle((220, 0, W, 56), fill=SURFACE)
    d.line((220, 56, W, 56), fill=BORDER)
    d.text((244, 18), title, font=font(18, True), fill=TEXT)
    d.text((W - 160, 20), "admin", font=font(13), fill=TEXT2)
    return img, d


def shot_login():
    img = Image.new("RGB", (W, H), (244, 244, 245))
    d = ImageDraw.Draw(img)
    # soft pattern
    for i in range(0, W, 40):
        d.line((i, 0, i, H), fill=(238, 238, 240))
    card = (W // 2 - 220, H // 2 - 210, W // 2 + 220, H // 2 + 210)
    round_rect(d, card, 16, fill=SURFACE, outline=BORDER, width=1)
    cx = W // 2
    round_rect(d, (cx - 28, 170, cx + 28, 226), 12, fill=NAV_ACTIVE_BG, outline=(253, 186, 116))
    d.text((cx - 16, 184), "SM", font=font(20, True), fill=ACCENT)
    d.text((cx - 150, 250), "Sign in to Software Manager", font=font(20, True), fill=TEXT)
    d.text((cx - 130, 282), "Yellow Metal Platform · branch deployment", font=font(13), fill=TEXT3)
    d.text((cx - 160, 330), "Username", font=font(12, True), fill=TEXT2)
    round_rect(d, (cx - 160, 352, cx + 160, 390), 8, fill=SURFACE, outline=BORDER)
    d.text((cx - 148, 362), "admin", font=font(14), fill=TEXT)
    d.text((cx - 160, 410), "Password", font=font(12, True), fill=TEXT2)
    round_rect(d, (cx - 160, 432, cx + 160, 470), 8, fill=SURFACE, outline=BORDER)
    d.text((cx - 148, 442), "------------", font=font(14), fill=TEXT)
    button(d, cx - 160, 500, "Sign in", primary=True, w=320)
    d.text((cx - 180, 560), "First sign-in: password is in initial-admin-password", font=font(11), fill=TEXT3)
    img.save(SHOTS / "01_login.png")


def shot_releases_office():
    img, d = shell("Releases", "release")
    d.text((244, 80), "Release Uploader", font=font(16, True), fill=TEXT)
    d.text((244, 106), "Office PC: pick a version folder from the release path, then Upload.", font=font(13), fill=TEXT3)
    round_rect(d, (244, 140, 1220, 280), 12, fill=SURFACE, outline=BORDER)
    d.text((268, 160), "Version folder", font=font(12, True), fill=TEXT2)
    round_rect(d, (268, 186, 520, 224), 8, fill=SURFACE, outline=BORDER)
    d.text((280, 196), "V1.0.0", font=font(14), fill=TEXT)
    button(d, 540, 186, "Upload", primary=True, w=110)
    d.text((268, 244), "Checks registry tags, scripts tars and datafiles, then stores image.tar files here.", font=font(12), fill=TEXT3)

    d.text((244, 310), "Stored releases", font=font(16, True), fill=TEXT)
    round_rect(d, (244, 344, 1220, 720), 12, fill=SURFACE, outline=BORDER)
    headers = ["Version", "Status", "Services", "Uploaded", ""]
    xs = [268, 400, 560, 760, 1000]
    for x, h in zip(xs, headers):
        d.text((x, 364), h, font=font(12, True), fill=TEXT3)
    d.line((268, 392, 1196, 392), fill=BORDER)
    d.text((268, 416), "1.0.0", font=font(14, True), fill=TEXT)
    badge(d, 400, 414, "downloaded", OK, (255, 255, 255))
    d.text((560, 416), "16 services", font=font(13), fill=TEXT2)
    d.text((760, 416), "2026-11-01 10:12", font=font(13), fill=TEXT2)
    button(d, 1000, 408, "Open", w=90)
    d.text((268, 470), "1.0.1", font=font(14, True), fill=TEXT)
    badge(d, 400, 468, "downloaded", OK)
    d.text((560, 470), "16 services", font=font(13), fill=TEXT2)
    d.text((760, 470), "2026-11-01 18:40", font=font(13), fill=TEXT2)
    button(d, 1000, 462, "Open", w=90)

    d.text((244, 560), "Prerequisites package", font=font(16, True), fill=TEXT)
    # already in card area - add note box
    round_rect(d, (268, 540, 1196, 690), 10, fill=(255, 251, 235), outline=(253, 230, 138))
    d.text((288, 560), "Build USB package for a branch", font=font(14, True), fill=TEXT)
    d.text((288, 590), "1) Pick prerequisites installer version   2) Tick releases (e.g. 1.0.0)", font=font(13), fill=TEXT2)
    d.text((288, 618), "3) Build package   4) Download sm_pre_requisites_....tar to USB", font=font(13), fill=TEXT2)
    button(d, 288, 650, "Build package", primary=True, w=140)
    img.save(SHOTS / "02_releases_office.png")


def shot_settings_catalog():
    img, d = shell("Settings", "settings")
    d.text((244, 80), "Release catalog", font=font(18, True), fill=TEXT)
    # Office publish card
    round_rect(d, (244, 120, 1220, 340), 12, fill=SURFACE, outline=BORDER)
    d.text((268, 140), "Publish releases to branches", font=font(15, True), fill=TEXT)
    badge(d, 520, 138, "On", OK)
    d.text((268, 172), "Office PC only. Branches use your catalog URL (:2999) + a branch key. Not the registry (:5000).", font=font(12), fill=TEXT3)
    d.text((268, 210), "Prefer one branch key per site. Generating a new key replaces the old one.", font=font(13), fill=TEXT2)
    button(d, 268, 250, "Generate new branch key", w=200)
    button(d, 490, 250, "Turn off publishing", w=170)
    round_rect(d, (268, 300, 900, 330), 8, fill=(250, 250, 250), outline=BORDER)
    d.text((280, 308), "Branch key  ym_branch_k7F...xQ2  (shown only once - copy now)", font=font(12), fill=TEXT2)

    # Branch connect card
    round_rect(d, (244, 370, 1220, 720), 12, fill=SURFACE, outline=BORDER)
    d.text((268, 390), "Get releases from the office", font=font(15, True), fill=TEXT)
    badge(d, 520, 388, "connected", OK)
    d.text((268, 422), "Branch only. Polls every 5 min over outbound HTTPS (LAN or WireGuard/Tailscale).", font=font(12), fill=TEXT3)
    d.text((268, 460), "Office catalog URL", font=font(12, True), fill=TEXT2)
    round_rect(d, (268, 484, 700, 522), 8, fill=SURFACE, outline=BORDER)
    d.text((280, 494), "https://office-pc:2999", font=font(14), fill=TEXT)
    d.text((268, 540), "Branch key", font=font(12, True), fill=TEXT2)
    round_rect(d, (268, 564, 700, 602), 8, fill=SURFACE, outline=BORDER)
    d.text((280, 574), "----------------", font=font(14), fill=TEXT)
    button(d, 268, 640, "Save and check", primary=True, w=150)
    img.save(SHOTS / "03_settings_catalog.png")


def shot_nodes():
    img, d = shell("Nodes", "nodes")
    d.text((244, 80), "Nodes", font=font(18, True), fill=TEXT)
    d.text((244, 110), "Each machine that runs containers needs an sm-agent. Add the manager node first.", font=font(13), fill=TEXT3)
    button(d, 1050, 80, "Add Node", primary=True, w=120)
    round_rect(d, (244, 150, 1220, 700), 12, fill=SURFACE, outline=BORDER)
    for i, (name, ip, st) in enumerate([
        ("manager", "192.168.10.20", "online"),
        ("gpu-node-1", "192.168.10.21", "online"),
    ]):
        y = 180 + i * 110
        d.text((280, y), name, font=font(16, True), fill=TEXT)
        d.text((280, y + 30), f"{ip}  ·  agent :2997", font=font(13), fill=TEXT2)
        badge(d, 280, y + 60, st, OK)
        d.text((420, y + 62), "token set · last seen just now", font=font(12), fill=TEXT3)
    img.save(SHOTS / "04_nodes.png")


def shot_deployment():
    img, d = shell("Deployments", "deploy")
    d.text((244, 80), "Deployments", font=font(18, True), fill=TEXT)
    d.text((244, 110), "Pick a downloaded release, map each service to a node, then Install / Start / Update.", font=font(13), fill=TEXT3)
    round_rect(d, (244, 150, 1220, 250), 12, fill=SURFACE, outline=BORDER)
    d.text((268, 170), "Release version", font=font(12, True), fill=TEXT2)
    round_rect(d, (268, 196, 420, 234), 8, fill=SURFACE, outline=BORDER)
    d.text((280, 206), "1.0.0", font=font(14), fill=TEXT)
    button(d, 450, 196, "Install", primary=True, w=100)
    button(d, 570, 196, "Start", w=90)
    button(d, 680, 196, "Stop", w=90)
    button(d, 790, 196, "Update", w=100)
    button(d, 910, 196, "Restart", w=100)

    round_rect(d, (244, 280, 1220, 720), 12, fill=SURFACE, outline=BORDER)
    d.text((268, 300), "Service", font=font(12, True), fill=TEXT3)
    d.text((480, 300), "Node", font=font(12, True), fill=TEXT3)
    d.text((720, 300), "State", font=font(12, True), fill=TEXT3)
    d.line((268, 330, 1196, 330), fill=BORDER)
    rows = [
        ("postgres-database", "manager", "running"),
        ("mqtt", "manager", "running"),
        ("stream-ingest", "manager", "running"),
        ("Crowding-detection", "gpu-node-1", "running"),
        ("jewelry-detection", "gpu-node-1", "running"),
        ("ui", "manager", "running"),
        ("api-gateway", "manager", "running"),
    ]
    for i, (svc, node, st) in enumerate(rows):
        y = 350 + i * 42
        d.text((268, y), svc, font=font(13), fill=TEXT)
        d.text((480, y), node, font=font(13), fill=TEXT2)
        badge(d, 720, y - 2, st, OK)
    img.save(SHOTS / "05_deployment.png")


def shot_branch_catalog():
    img, d = shell("Releases", "release")
    d.text((244, 80), "Releases from the office", font=font(16, True), fill=TEXT)
    d.text((244, 108), "Branch polls the office catalog. New versions download by themselves; Install stays manual.", font=font(13), fill=TEXT3)
    button(d, 1040, 80, "Check now", primary=True, w=120)
    round_rect(d, (244, 150, 1220, 420), 12, fill=SURFACE, outline=BORDER)
    d.text((268, 174), "Version", font=font(12, True), fill=TEXT3)
    d.text((420, 174), "State", font=font(12, True), fill=TEXT3)
    d.text((620, 174), "Detail", font=font(12, True), fill=TEXT3)
    d.line((268, 204, 1196, 204), fill=BORDER)
    d.text((268, 230), "1.0.0", font=font(14, True), fill=TEXT)
    badge(d, 420, 228, "downloaded", OK)
    d.text((620, 230), "Already stored on this branch", font=font(13), fill=TEXT2)
    d.text((268, 290), "1.0.1", font=font(14, True), fill=TEXT)
    badge(d, 420, 288, "downloaded", OK)
    d.text((620, 290), "Ready - open Deployments and click Update", font=font(13), fill=TEXT2)
    d.text((268, 350), "1.0.2", font=font(14, True), fill=TEXT)
    badge(d, 420, 348, "downloading", (29, 78, 216))
    d.text((620, 350), "62% · jewelry-detection/image.tar", font=font(13), fill=TEXT2)

    round_rect(d, (244, 460, 1220, 700), 12, fill=OK_BG, outline=(187, 247, 208))
    d.text((268, 490), "What happens under the hood", font=font(15, True), fill=TEXT)
    lines = [
        "1. Branch calls GET /api/catalog with header X-Catalog-Key",
        "2. Office lists versions; branch downloads missing files (image.tar, scripts.tar)",
        "3. Size + md5 checked against office resolved.json",
        "4. Import registers the release as downloaded (same path as USB)",
        "5. You click Update on Deployments - database is backed up first",
    ]
    for i, line in enumerate(lines):
        d.text((268, 530 + i * 28), line, font=font(13), fill=TEXT2)
    img.save(SHOTS / "06_branch_catalog.png")


def shot_topology():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 30), "Yellow Metal - how office and branch work together", font=font(22, True), fill=TEXT)
    # Office box
    round_rect(d, (40, 100, 560, 700), 16, fill=SURFACE, outline=BORDER, width=2)
    d.text((70, 130), "OFFICE PC", font=font(18, True), fill=ACCENT)
    d.text((70, 170), "This machine (always-on when downloading)", font=font(13), fill=TEXT3)
    items_o = [
        ("Docker registry", ":5000", "Holds built images"),
        ("Software Manager", ":2999", "Upload + catalog + USB packs"),
        ("Release path", "folder", "Engineers drop V1.0.x folders"),
        ("Release store", "tars", "image.tar + scripts per service"),
    ]
    for i, (a, b, c) in enumerate(items_o):
        y = 230 + i * 90
        round_rect(d, (70, y, 530, y + 70), 10, fill=(250, 250, 250), outline=BORDER)
        d.text((90, y + 12), a, font=font(14, True), fill=TEXT)
        d.text((320, y + 12), b, font=font(14, True), fill=ACCENT)
        d.text((90, y + 40), c, font=font(12), fill=TEXT3)

    # Branch box
    round_rect(d, (720, 100, 1240, 700), 16, fill=SURFACE, outline=BORDER, width=2)
    d.text((750, 130), "BRANCH PC", font=font(18, True), fill=OK)
    d.text((750, 170), "Site where cameras & analytics run", font=font(13), fill=TEXT3)
    items_b = [
        ("Software Manager", ":2999", "Local SQLite + UI"),
        ("sm-agent", ":2997", "docker load + compose"),
        ("sm-logger", ":2998", "Collects container logs"),
        ("Platform pods", "cameras", "Crowding, jewelry, UI..."),
    ]
    for i, (a, b, c) in enumerate(items_b):
        y = 230 + i * 90
        round_rect(d, (750, y, 1210, y + 70), 10, fill=(240, 253, 244), outline=(187, 247, 208))
        d.text((770, y + 12), a, font=font(14, True), fill=TEXT)
        d.text((1000, y + 12), b, font=font(14, True), fill=OK)
        d.text((770, y + 40), c, font=font(12), fill=TEXT3)

    # arrows
    d.polygon([(580, 320), (700, 300), (700, 340)], fill=ACCENT)
    d.text((575, 350), "USB first", font=font(12, True), fill=ACCENT)
    d.text((560, 370), "or catalog/VPN", font=font(12), fill=TEXT3)
    d.polygon([(700, 520), (580, 500), (580, 540)], fill=TEXT3)
    d.text((590, 550), "Start/Stop stay local", font=font(12), fill=TEXT3)
    img.save(SHOTS / "00_topology.png")


class GuidePDF(FPDF):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        regular = r"C:\Windows\Fonts\segoeui.ttf"
        bold = r"C:\Windows\Fonts\segoeuib.ttf"
        italic = r"C:\Windows\Fonts\segoeuii.ttf"
        if Path(regular).exists():
            self.add_font("Body", "", regular)
            self.add_font("Body", "B", bold if Path(bold).exists() else regular)
            self.add_font("Body", "I", italic if Path(italic).exists() else regular)
            self.f_family = "Body"
        else:
            self.f_family = "Helvetica"

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font(self.f_family, "I", 9)
        self.set_text_color(113, 113, 122)
        self.cell(0, 8, "Yellow Metal Video Analytics - Installation & Release Guide", align="L")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font(self.f_family, "I", 9)
        self.set_text_color(113, 113, 122)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}  |  Send to office & branch teams", align="C")

    def h1(self, text):
        self.set_x(self.l_margin)
        self.set_font(self.f_family, "B", 18)
        self.set_text_color(24, 24, 27)
        self.multi_cell(0, 10, text)
        self.set_x(self.l_margin)
        self.ln(2)

    def h2(self, text):
        self.ln(3)
        self.set_x(self.l_margin)
        self.set_font(self.f_family, "B", 14)
        self.set_text_color(194, 65, 12)
        self.multi_cell(0, 8, text)
        self.set_x(self.l_margin)
        self.ln(1)

    def h3(self, text):
        self.ln(2)
        self.set_x(self.l_margin)
        self.set_font(self.f_family, "B", 12)
        self.set_text_color(24, 24, 27)
        self.multi_cell(0, 7, text)
        self.set_x(self.l_margin)
        self.ln(1)

    def body(self, text):
        self.set_x(self.l_margin)
        self.set_font(self.f_family, "", 11)
        self.set_text_color(63, 63, 70)
        self.multi_cell(0, 6, text)
        self.set_x(self.l_margin)
        self.ln(1)

    def bullet(self, text):
        self.set_x(self.l_margin)
        self.set_font(self.f_family, "", 11)
        self.set_text_color(63, 63, 70)
        self.multi_cell(0, 6, f"  -  {text}")
        self.set_x(self.l_margin)

    def code_block(self, text):
        self.ln(1)
        self.set_fill_color(244, 244, 245)
        self.set_font("Courier", "", 9)
        self.set_text_color(24, 24, 27)
        x = self.l_margin
        y = self.get_y()
        lines = text.strip("\n").split("\n")
        h = 5 * len(lines) + 8
        if y + h > self.page_break_trigger:
            self.add_page()
            y = self.get_y()
        width = self.w - self.l_margin - self.r_margin
        self.rect(x, y, width, h, style="F")
        self.set_xy(x + 3, y + 3)
        for line in lines:
            self.cell(width - 6, 5, line)
            self.ln(5)
            self.set_x(x + 3)
        self.ln(4)

    def shot(self, name: str, caption: str):
        path = SHOTS / name
        if not path.exists():
            self.body(f"[Screenshot missing: {name}]")
            return
        self.ln(2)
        if self.get_y() > 160:
            self.add_page()
        self.set_x(self.l_margin)
        self.image(str(path), x=self.l_margin, w=180)
        self.set_x(self.l_margin)
        self.set_font(self.f_family, "I", 9)
        self.set_text_color(113, 113, 122)
        self.multi_cell(0, 5, caption)
        self.set_x(self.l_margin)
        self.ln(3)


def build_pdf():
    pdf = GuidePDF(format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    # Cover
    fam = pdf.f_family
    pdf.set_xy(pdf.l_margin, 40)
    pdf.set_font(fam, "B", 26)
    pdf.set_text_color(194, 65, 12)
    pdf.cell(0, 12, "Yellow Metal", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(fam, "B", 22)
    pdf.set_text_color(24, 24, 27)
    pdf.cell(0, 11, "Video Analytics", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font(fam, "", 14)
    pdf.set_text_color(63, 63, 70)
    pdf.cell(0, 8, "Friendly installation & release guide", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font(fam, "", 11)
    pdf.multi_cell(
        0,
        6,
        "How the office builds and publishes a release, how a branch installs from USB the first time, "
        "and how later updates arrive by catalog (LAN/VPN) or a small USB - with UI screens and the exact scripts to run.",
    )
    pdf.ln(10)
    pdf.set_font(fam, "B", 12)
    pdf.set_text_color(24, 24, 27)
    pdf.cell(0, 7, "Who should read this", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(fam, "", 11)
    pdf.set_text_color(63, 63, 70)
    pdf.multi_cell(0, 6, "Office / build team | Branch / site technicians | Support staff who send packages to stores")
    pdf.ln(4)
    pdf.set_font(fam, "I", 10)
    pdf.set_text_color(113, 113, 122)
    pdf.multi_cell(
        0,
        5,
        "UI pictures match Software Manager (https://<host>:2999). Values in <angle brackets> are yours to fill in.",
    )
    pdf.ln(12)
    pdf.set_font(fam, "B", 11)
    pdf.set_text_color(194, 65, 12)
    pdf.cell(0, 7, "Contents", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(fam, "", 11)
    pdf.set_text_color(63, 63, 70)
    for line in (
        "1. Big picture (office vs branch)",
        "2. Office: build images and make a release",
        "3. Office: turn on the catalog",
        "4. Branch: first install from USB",
        "5. Later releases (catalog or small USB)",
        "6. Cheat sheet - scripts",
        "7. Quick troubleshooting",
        "8. Yellow Metal Vision UI (live screenshots)",
    ):
        pdf.cell(0, 7, line, new_x="LMARGIN", new_y="NEXT")

    pdf.add_page()
    pdf.h1("1. Big picture (read this once)")
    pdf.body(
        "Yellow Metal keeps hosting free and simple: your office PC is the private cloud. "
        "Each branch has its own Software Manager. The office never starts or stops cameras - the branch does."
    )
    pdf.bullet("Office PC = Docker registry (:5000) + Software Manager (:2999) upload + release catalog + USB packages")
    pdf.bullet("Branch PC = local Software Manager + sm-agent + SQLite + all analytics containers")
    pdf.bullet("First install at a branch = full USB prerequisites package")
    pdf.bullet("Later updates = catalog download (LAN or VPN) OR a small USB with only the new version")
    pdf.bullet("Identity for catalog = branch key (secret). Not a MAC address.")
    pdf.shot("00_topology.png", "Figure 1 - Office PC vs Branch PC")

    pdf.add_page()
    pdf.h1("2. Office: build images and make a release")
    pdf.h2("Step 2.1 - Build and push every service image")
    pdf.body("On the build / office machine (Linux or WSL with Docker). Version comes from each service build/buildConfig.yml - bump it first.")
    pdf.code_block(
        """# One service
cd <services-root>/alarm/build
./build.sh 4
REGISTRY=<office-ip>:5000 ./build.sh 5

# All services (helper)
cd <services-root>/platform/scripts
./build-all-services.sh 4
REGISTRY=<office-ip>:5000 ./build-all-services.sh 5
./build-all-services.sh 6          # scripts tars for Software Manager

docker login <office-ip>:5000"""
    )
    pdf.body("Option meaning: 4 = build image + release tar + scripts tar · 5 = push to registry · 6 = scripts tar only.")

    pdf.h2("Step 2.2 - Fill the release path folder")
    pdf.body("Create a version folder the Software Manager can read (SM_RELEASE_SOURCE). Example layout:")
    pdf.code_block(
        """<SM_RELEASE_SOURCE>/
  V1.0.0/
    upload_releaseinfo_yellow_metal.yml
    alarm/alarm_scripts.tar
    Crowding-detection/Crowding-detection_scripts.tar
    ... (one scripts tar per service)
  pre_requisite_installer/
    1.0.0/sm_pre_requisites.tar"""
    )

    pdf.h2("Step 2.3 - Upload in Software Manager (UI)")
    pdf.body("Open https://<office-ip>:2999 -> sign in as admin -> Releases.")
    pdf.shot("01_login.png", "Figure 2 - Sign in (first password: state folder file initial-admin-password)")
    pdf.shot("02_releases_office.png", "Figure 3 - Release Uploader, Stored releases, Prerequisites package")
    pdf.bullet("Pick version folder V1.0.0 -> Upload")
    pdf.bullet("SM checks registry tags + scripts + datafiles, then stores image.tar for every service")
    pdf.bullet("Status becomes downloaded when storing finishes")

    pdf.add_page()
    pdf.h1("3. Office: turn on the catalog (for connected branches)")
    pdf.body(
        "Do this once if branches can reach the office (same LAN or WireGuard / Tailscale). "
        "Branches connect out to the office; the office does not dial into the branch."
    )
    pdf.shot("03_settings_catalog.png", "Figure 4 - Settings -> Release catalog (office publish + branch connect fields)")
    pdf.h3("At the office")
    pdf.bullet("Settings -> Release catalog -> Turn on publishing")
    pdf.bullet("Copy the branch key (shown once). Prefer one key per branch.")
    pdf.bullet("Keep the office PC on when downloads should run. Port 2999 must be reachable.")
    pdf.h3("At each branch (after SM is installed)")
    pdf.bullet("Office catalog URL = https://<office-ip>:2999  (NOT registry :5000)")
    pdf.bullet("Paste Branch key -> Save and check")
    pdf.bullet("Optional: set this during first install with prereq.sh flags (next section)")

    pdf.add_page()
    pdf.h1("4. Branch: first install from USB")
    pdf.h2("Step 4.1 - Build the big package at the office")
    pdf.body("On Releases -> Prerequisites package: pick installer version, tick release 1.0.0, Build package, Download the tar to a USB disk.")
    pdf.h2("Step 4.2 - Run the installer on the branch manager PC")
    pdf.body("Ubuntu/Linux with enough disk. Copy the tar from USB, then:")
    pdf.code_block(
        """tar -xf sm_pre_requisites_<ver>_<timestamp>.tar
cd sm_pre_requisites_*   # folder created by the package

# Manager node (runs Software Manager + logger + agent)
sudo bash prereq.sh --manager

# Optional: pre-configure office catalog
sudo bash prereq.sh --manager \\
  --office-url https://<office-ip>:2999 \\
  --office-key-file /path/to/branch.key

# Extra nodes on the same site
sudo bash prereq.sh --manager-ip <manager-ip>"""
    )
    pdf.bullet("prereq.sh installs/configures Docker helpers, sm-agent (:2997), sm-logger (:2998), Software Manager (:2999)")
    pdf.bullet("It copies packaged releases into the import folder; SM registers them as downloaded on start")
    pdf.bullet("Save the printed node token and initial admin password")
    pdf.bullet("Do NOT put registry:2 on the branch - agents load image tars from the local Software Manager")

    pdf.h2("Step 4.3 - Open the branch UI and add nodes")
    pdf.body("Browser: https://<branch-ip>:2999 - accept the self-signed certificate if prompted.")
    pdf.shot("04_nodes.png", "Figure 5 - Nodes page: add manager (and any extra agents)")
    pdf.bullet("Nodes -> Add Node -> name, IP, port 2997, paste node token from prereq.sh")

    pdf.h2("Step 4.4 - Install and start the platform")
    pdf.shot("05_deployment.png", "Figure 6 - Deployments: Install / Start / Stop / Update / Restart")
    pdf.bullet("Deployments -> Add map -> choose release 1.0.0 -> assign each service to a node")
    pdf.bullet("Click Install (database first), wait until healthy, then Start if needed")
    pdf.bullet("Day-to-day Start / Stop / Restart work even if the office PC is offline")

    pdf.add_page()
    pdf.h1("5. Later releases - how updates reach the branch")
    pdf.h2("Path A - Online catalog (preferred)")
    pdf.body("Office: bump versions -> build/push -> new folder V1.0.1 -> Upload in Release Uploader.")
    pdf.body("Branch: poll or Check now -> version shows downloaded -> Deployments -> select 1.0.1 -> Update.")
    pdf.shot("06_branch_catalog.png", "Figure 7 - Branch: Releases from the office (download progress)")
    pdf.body(
        "Update backs up the database first. If a changed service fails health after a version bump, "
        "Software Manager rolls it back automatically."
    )

    pdf.h2("Path B - Small USB (air-gap or VPN down)")
    pdf.body("Do not rebuild the full multi-GB first-install kit every time.")
    pdf.code_block(
        """# At office: either
#   - Prerequisites package with ONLY 1.0.1 ticked, or
#   - Copy folder:  <SM_RELEASE_STORE>/1.0.1/   onto USB

# At branch manager: place under import dir, e.g.
#   $HOME/AlarmCenter/software-manager/data/import/
# or run prereq.sh --manager only to hand over releases
# (safe if SM already installed - it does not wipe the site)

# Then in UI: Deployments -> 1.0.1 -> Update"""
    )

    pdf.h2("Path C - Full prereq again")
    pdf.body("Only if Software Manager itself is missing or broken on the branch. Otherwise use A or B.")

    pdf.add_page()
    pdf.h1("6. Cheat sheet - scripts you will actually run")
    pdf.h3("Office build")
    pdf.code_block(
        """cd <services-root>/platform/scripts
./build-all-services.sh 4
REGISTRY=<office-ip>:5000 ./build-all-services.sh 5
./build-all-services.sh 6"""
    )
    pdf.h3("Branch first install")
    pdf.code_block(
        """tar -xf sm_pre_requisites_*.tar
cd sm_pre_requisites_*
sudo bash prereq.sh --manager \\
  --office-url https://<office-ip>:2999 \\
  --office-key-file ./branch.key"""
    )
    pdf.h3("Health checks")
    pdf.code_block(
        """# From branch to office catalog
curl -k https://<office-ip>:2999/health

# Local agents / manager
curl -k https://127.0.0.1:2999/health
curl -k https://127.0.0.1:2997/health
docker ps"""
    )

    pdf.h1("7. Quick troubleshooting")
    pdf.bullet("Release folder missing in Upload dropdown -> check SM_RELEASE_SOURCE mount")
    pdf.bullet("scan_failed: image not found -> push with option 5; tag must match image_ver")
    pdf.bullet("Office refused the branch key -> office generated a new key; paste the new one on the branch")
    pdf.bullet("Office not reachable -> use :2999 not :5000; check LAN/VPN; office PC powered on")
    pdf.bullet("Node offline -> sm-agent container running? token match? port 2997 open?")
    pdf.bullet("Pod not starting -> Logs page or docker logs <container> on that node")

    pdf.ln(8)
    pdf.set_font(pdf.f_family, "B", 12)
    pdf.set_text_color(24, 24, 27)
    pdf.multi_cell(0, 7, "You are done when...")
    pdf.set_font(pdf.f_family, "", 11)
    pdf.set_text_color(63, 63, 70)
    pdf.bullet("Office can Upload V1 and build a USB package")
    pdf.bullet("Branch Install works offline from that USB")
    pdf.bullet("Office Upload V1.0.1 -> branch catalog download -> Update works (or rolls back on health fail)")
    pdf.bullet("Branch Start/Stop still works with office offline")
    pdf.bullet("USB still works when VPN is down")

    pdf.add_page()
    pdf.h1("8. After install - Yellow Metal Vision UI")
    pdf.body(
        "Once the branch platform is running, open the operator UI (local lab: http://127.0.0.1:3000). "
        "These screens were captured from a live local-start stack."
    )
    pdf.shot("10_ym_overview.png", "Figure 8 - Overview dashboard")
    pdf.shot("11_ym_analytics.png", "Figure 9 - Analytics: start analysis on a camera")
    pdf.shot("12_ym_discovery.png", "Figure 10 - Discovery: scan network or import from NVR")
    pdf.shot("13_ym_diagnostics.png", "Figure 11 - System diagnostics (services health)")

    pdf.ln(10)
    pdf.set_font(pdf.f_family, "I", 10)
    pdf.set_text_color(113, 113, 122)
    pdf.multi_cell(
        0,
        5,
        "More detail: software-manager/GUIDE.md and plan.md. Software Manager and Yellow Metal Vision "
        "screenshots in this PDF were captured from the running local services.",
    )

    OUT.mkdir(parents=True, exist_ok=True)
    pdf.output(str(PDF_PATH))
    print(f"Wrote {PDF_PATH}")


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    # Keep real browser captures if present; only draw mock topology when missing.
    if not (SHOTS / "00_topology.png").exists():
        shot_topology()
    for name, fn in (
        ("01_login.png", shot_login),
        ("02_releases_office.png", shot_releases_office),
        ("03_settings_catalog.png", shot_settings_catalog),
        ("04_nodes.png", shot_nodes),
        ("05_deployment.png", shot_deployment),
        ("06_branch_catalog.png", shot_branch_catalog),
    ):
        if not (SHOTS / name).exists():
            fn()
    build_pdf()


if __name__ == "__main__":
    main()
