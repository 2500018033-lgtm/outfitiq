from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
UPLOAD_DIR = ROOT / "assets" / "uploads"
GENERATED_DIR = ROOT / "assets" / "generated"
PLACEHOLDER_DIR = ROOT / "assets" / "placeholders"


# Foto katalog beresolusi tinggi untuk item awal yang memiliki pasangan visual tepat.
# Item lain tetap memakai gambar ilustrasi lokal sampai foto produknya ditambahkan.
CATALOG_BY_ID = {
    # Foto AI katalog lokal (produk tanpa model, latar putih, resolusi 900x900)
    "PK001": "blouse_ivory_ai.jpg",
    "PK002": "shirt_white_ai.jpg",
    "PK003": "blouse_sage_ai.jpg",
    "PK004": "shirt_beige_ai.jpg",
    "PK005": "blouse_black_ai.jpg",
    "PK006": "knit_dusty_pink_ai.jpg",
    "PK007": "polo_navy_ai.jpg",
    "PK008": "shirt_blue_ai.jpg",
    "PK009": "tee_white_ai.jpg",
    "PK010": "turtleneck_brown_ai.jpg",
    "PK011": "trousers_black_ai.jpg",
    "PK012": "skirt_pleated_beige_ai.jpg",
    "PK013": "trousers_cream_ai.jpg",
    "PK014": "jeans_blue_ai.jpg",
    "PK015": "skirt_black_ai.jpg",
    "PK016": "chino_olive_ai.jpg",
    # Foto katalog tambahan yang sudah tersedia
    "PK026": "blazer_beige.jpg",
    "PK029": "loafers_black.jpg",
    "PK031": "sneakers_white.jpg",
}

CATEGORY_FILES = {
    "Atasan": "atasan.png", "Bawahan": "bawahan.png", "Dress": "dress.png",
    "Outerwear": "outerwear.png", "Sepatu": "sepatu.png",
    "Hijab atau aksesori": "hijab.png", "Aksesori tambahan": "aksesori.png",
}
COLOR_MAP = {
    "Hitam": "#292929", "Putih": "#F5F4EF", "Abu-abu": "#92979A", "Silver": "#B8BEC4",
    "Beige": "#CBB99B", "Cream": "#E9DFC9", "Ivory": "#F1EAD9", "Cokelat": "#80583D",
    "Sage": "#91A88E", "Olive": "#747B45", "Emerald": "#087B58", "Navy": "#263B5A",
    "Biru": "#477BA8", "Dusty Pink": "#C98F9D", "Merah": "#B94C4C", "Kuning": "#E4C65B",
    "Ungu": "#8B72A8", "Oranye": "#D88745",
}


def _font(size):
    for name in ("DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def _draw_garment(draw, category, color):
    # Product-card silhouettes: intentionally clean, consistent and offline-friendly.
    fill = color
    outline = "#536653"
    if category in ("Atasan", "Outerwear"):
        points = [(300,150),(230,175),(145,245),(195,325),(245,295),(250,515),(470,515),(475,295),(525,325),(575,245),(490,175),(420,150),(385,190),(350,190)]
        draw.polygon(points, fill=fill, outline=outline, width=6)
        draw.arc((325,135,395,220), 0, 180, fill="#F7F5EF", width=9)
        if category == "Outerwear":
            draw.line((360,210,360,500), fill="#F7F5EF", width=6)
            draw.line((290,390,340,390), fill=outline, width=4)
            draw.line((380,390,430,390), fill=outline, width=4)
    elif category == "Bawahan":
        draw.polygon([(245,160),(475,160),(455,515),(375,515),(360,300),(345,515),(265,515)], fill=fill, outline=outline, width=6)
        draw.line((250,205,470,205), fill="#F7F5EF", width=7)
        draw.line((360,205,360,295), fill=outline, width=4)
    elif category == "Dress":
        draw.polygon([(310,145),(410,145),(445,210),(500,515),(220,515),(275,210)], fill=fill, outline=outline, width=6)
        draw.arc((320,125,400,220), 0, 180, fill="#F7F5EF", width=8)
        draw.line((285,245,435,245), fill="#F7F5EF", width=5)
    elif category == "Sepatu":
        draw.polygon([(180,350),(255,275),(345,300),(395,365),(520,390),(555,455),(535,500),(160,500),(135,455)], fill=fill, outline=outline, width=6)
        draw.line((180,455,520,455), fill="#F7F5EF", width=8)
        for x in (315,350,385):
            draw.line((x,365,x+35,395), fill=outline, width=5)
    elif category == "Hijab atau aksesori":
        draw.polygon([(360,125),(245,240),(270,450),(360,520),(450,450),(475,240)], fill=fill, outline=outline, width=6)
        draw.ellipse((315,180,405,285), fill="#F7F5EF", outline=outline, width=5)
        draw.arc((265,215,455,500), 15, 165, fill="#F7F5EF", width=7)
    else:
        draw.ellipse((235,185,485,435), fill=fill, outline=outline, width=7)
        draw.ellipse((300,250,420,370), outline="#F7F5EF", width=9)
        draw.line((360,435,360,490), fill=outline, width=8)


def generated_item_image(item: dict) -> str:
    category = str(item.get("kategori", "Aksesori tambahan"))
    name = str(item.get("nama_pakaian", category))
    color_name = str(item.get("warna_utama", "Sage"))
    color = COLOR_MAP.get(color_name, "#91A88E")
    signature = hashlib.md5(f"{item.get('id_pakaian','')}-{category}-{name}-{color_name}".encode("utf-8")).hexdigest()[:12]
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    path = GENERATED_DIR / f"item_{signature}.png"
    if not path.exists():
        image = Image.new("RGB", (720, 760), "#EEF2E9")
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((28, 28, 692, 732), radius=34, fill="#FAF9F4", outline="#D6E0D2", width=4)
        draw.text((58, 52), "OUTFITIQ  /  STYLE CATALOG", fill="#637B63", font=_font(20))
        _draw_garment(draw, category, color)
        draw.rounded_rectangle((55, 620, 665, 700), radius=18, fill="#E8EEE4")
        draw.text((78, 635), name[:34], fill="#344B38", font=_font(24))
        draw.text((78, 670), f"{category}  ·  {color_name}", fill="#647765", font=_font(17))
        image.save(path, quality=92)
    return str(path)


def save_uploaded_image(uploaded_file, item_id: str) -> str:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise ValueError("Format gambar harus JPG, JPEG, PNG, atau WEBP.")
    safe_id = re.sub(r"[^a-zA-Z0-9_-]", "_", item_id)
    destination = UPLOAD_DIR / f"{safe_id}{suffix}"
    destination.write_bytes(uploaded_file.getbuffer())
    return str(destination.relative_to(ROOT)).replace("\\", "/")


def image_source(value="", category="Aksesori tambahan", item=None) -> str:
    """Use an actual user-supplied photo; otherwise show a neutral placeholder."""
    if isinstance(value, dict):
        item = value
        value = item.get("gambar_url", "")
        category = item.get("kategori", category)
    value = str(value or "").strip()
    if value.startswith(("https://", "http://")):
        return value
    if value:
        path = Path(value)
        if not path.is_absolute():
            path = ROOT / path
        if path.exists():
            return str(path)
    placeholder_name = CATEGORY_FILES.get(str(category), "aksesori.png")
    return str(PLACEHOLDER_DIR / placeholder_name)
