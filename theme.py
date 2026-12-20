"""Tema warna, font, helper teks, dan penyedia gambar (placeholder otomatis)."""
import hashlib
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "assets" / "images"


class Theme:
    GREEN = "#1FA55B"
    GREEN_DARK = "#178A4A"
    GREEN_LIGHT = "#D3EEDF"
    GREEN_PALE = "#EAF6EF"
    ORANGE = "#F7941D"
    ORANGE_HOVER = "#E0830F"
    BG = "#EEF1EF"
    CARD = "#FFFFFF"
    TEXT = "#1F2937"
    MUTED = "#8A94A0"
    BORDER = "#E5E9E7"
    GOLD = "#F5B301"
    RED = "#E5484D"
    FONT = "Segoe UI"
    CURRENCY = "$"

    @staticmethod
    def money(value):
        return f"{Theme.CURRENCY}{float(value):,.2f}"


def font(size=13, bold=False):
    return ctk.CTkFont(family=Theme.FONT, size=size, weight="bold" if bold else "normal")


def stars(rating):
    n = max(0, min(5, int(round(float(rating)))))
    return "★" * n + "☆" * (5 - n)


def shorten(text, limit):
    text = text or "-"
    return text if len(text) <= limit else text[: limit - 1] + "…"


def plural(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


class ImageStore:
    """Memuat gambar dari assets/images. Jika file belum ada, dibuat placeholder.

    Untuk memakai foto asli, cukup timpa file dengan nama yang sama.
    """

    _cache = {}
    _PALETTE = [("#F4C27A", "#E8913A"), ("#F2A488", "#D9573B"), ("#B7D98A", "#6FAE3C"),
                ("#F7D774", "#E0A800"), ("#9FD3C7", "#2F9E8A"), ("#E9B6C4", "#C95B7B")]

    @staticmethod
    def _font(size):
        for name in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                continue
        return ImageFont.load_default()

    @classmethod
    def _placeholder(cls, filename, label):
        seed = int(hashlib.md5(filename.encode("utf-8")).hexdigest(), 16)
        bg, fg = cls._PALETTE[seed % len(cls._PALETTE)]
        w, h = 480, 320
        img = Image.new("RGB", (w, h), bg)
        d = ImageDraw.Draw(img)
        d.ellipse((-90, -90, 150, 150), fill=fg)
        d.ellipse((w - 140, h - 120, w + 90, h + 110), fill=fg)
        cx, cy = w // 2, h // 2
        d.ellipse((cx - 118, cy - 118, cx + 118, cy + 118), fill="#FFFFFF")
        d.ellipse((cx - 92, cy - 92, cx + 92, cy + 92), fill=fg)
        initials = "".join(p[0] for p in (label or filename).split()[:2]).upper() or "?"
        fnt = cls._font(80)
        try:
            box = d.textbbox((0, 0), initials, font=fnt)
            tw, th = box[2] - box[0], box[3] - box[1]
            d.text((cx - tw / 2 - box[0], cy - th / 2 - box[1]), initials, font=fnt, fill="#FFFFFF")
        except Exception:
            d.text((cx - 30, cy - 20), initials, fill="#FFFFFF")
        return img

    @classmethod
    def get(cls, filename, size, label="", radius=0, circle=False):
        key = (filename, size, radius, circle)
        if key in cls._cache:
            return cls._cache[key]
        path = IMAGE_DIR / filename
        img = None
        if path.exists():
            try:
                img = Image.open(path).convert("RGB")
            except Exception:
                img = None
        if img is None:
            img = cls._placeholder(filename, label)
            try:
                IMAGE_DIR.mkdir(parents=True, exist_ok=True)
                if not path.exists():
                    img.save(path)
            except OSError:
                pass
        w, h = size[0] * 2, size[1] * 2
        ratio = max(w / img.width, h / img.height)
        img = img.resize((int(img.width * ratio) + 1, int(img.height * ratio) + 1), Image.LANCZOS)
        left, top = (img.width - w) // 2, (img.height - h) // 2
        img = img.crop((left, top, left + w, top + h)).convert("RGBA")
        if circle or radius:
            mask = Image.new("L", (w, h), 0)
            draw = ImageDraw.Draw(mask)
            if circle:
                draw.ellipse((0, 0, w - 1, h - 1), fill=255)
            else:
                draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius * 2, fill=255)
            img.putalpha(mask)
        photo = ctk.CTkImage(light_image=img, size=size)
        cls._cache[key] = photo
        return photo
