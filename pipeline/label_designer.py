"""
Tanzanite Studio — Crisp Brand Logo & Product Packaging Label Generator
Owner: Saif Shahzad (Production Lead) & Noor Ul Haq (CTO)

Rule enforced:
"AI never redraws labels or logos. We design the label and logo as a separate crisp image layer."
Generates high-DPI transparent PNG labels, badges, and SVG logos for:
1. Tanzanite Studio (Master Brand)
2. Crumbsmith Bakery (Sample Brand 1)
3. Jarful Achar Co. (Sample Brand 2)
4. Ember & Elaichi Chai (Sample Brand 3)
"""

from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LABELS_DIR = ROOT / "assets" / "labels"


def _load_font(size: int, bold: bool = False, serif: bool = False) -> ImageFont.FreeTypeFont:
    candidates = []
    if serif:
        candidates = [
            r"C:\Windows\Fonts\georgia.ttf" if not bold else r"C:\Windows\Fonts\georgiab.ttf",
            r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
        ]
    else:
        candidates = [
            r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
        ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def generate_tanzanite_logo() -> Path:
    LABELS_DIR.mkdir(parents=True, exist_ok=True)
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 64" fill="none">
  <defs>
    <linearGradient id="tzGrad" x1="0" y1="0" x2="56" y2="56" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#6D55FF"/>
      <stop offset="55%" stop-color="#4F39F6"/>
      <stop offset="100%" stop-color="#291896"/>
    </linearGradient>
  </defs>
  <polygon points="28,4 50,18 44,48 28,60 12,48 6,18" fill="url(#tzGrad)"/>
  <polygon points="28,4 50,18 28,28 6,18" fill="#8E7BFF" fill-opacity="0.45"/>
  <polygon points="28,28 50,18 44,48 28,60" fill="#1E106E" fill-opacity="0.38"/>
  <polygon points="28,13 40,21 36,42 28,49 20,42 16,21" stroke="#FFFFFF" stroke-opacity="0.55" stroke-width="1.4" fill="none"/>
  <text x="64" y="31" font-family="Plus Jakarta Sans, Segoe UI, sans-serif" font-weight="800" font-size="21" fill="#14131A" letter-spacing="-0.5">TANZANITE</text>
  <text x="65" y="49" font-family="Plus Jakarta Sans, Segoe UI, sans-serif" font-weight="600" font-size="11.5" fill="#4F39F6" letter-spacing="3.2">AI VIDEO STUDIO</text>
</svg>"""
    svg_path = LABELS_DIR / "tanzanite_logo.svg"
    svg_path.write_text(svg, encoding="utf-8")

    # High-res transparent PNG watermark / badge
    img = Image.new("RGBA", (620, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((4, 4, 616, 136), radius=28, fill=(20, 19, 26, 225), outline=(124, 92, 255, 220), width=3)
    # Gem polygon
    d.polygon([(58, 22), (92, 44), (83, 94), (58, 116), (33, 94), (24, 44)], fill=(79, 57, 246, 255))
    d.polygon([(58, 22), (92, 44), (58, 62), (24, 44)], fill=(142, 123, 255, 200))
    f_title = _load_font(36, bold=True)
    f_sub = _load_font(20, bold=False)
    d.text((114, 28), "TANZANITE STUDIO", font=f_title, fill=(255, 255, 255, 255))
    d.text((116, 76), "Real Product · AI Scenes · 48h Delivery", font=f_sub, fill=(196, 185, 255, 255))
    png_path = LABELS_DIR / "tanzanite_badge.png"
    img.save(png_path)
    return png_path


def generate_crumbsmith_label() -> Path:
    LABELS_DIR.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (640, 340), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Artisanal bakery seal label
    d.rounded_rectangle((12, 12, 628, 328), radius=30, fill=(253, 246, 236, 250), outline=(62, 31, 20, 255), width=6)
    d.rounded_rectangle((26, 26, 614, 314), radius=22, outline=(217, 155, 82, 255), width=3)
    f_kicker = _load_font(20, bold=True)
    f_brand = _load_font(54, bold=True, serif=True)
    f_prod = _load_font(26, bold=True)
    f_meta = _load_font(20, bold=False)
    d.text((320, 56), "EST. ISLAMABAD · ARTISANAL BAKEHOUSE", font=f_kicker, fill=(156, 98, 40, 255), anchor="mm")
    d.text((320, 128), "CRUMBSMITH", font=f_brand, fill=(62, 31, 20, 255), anchor="mm")
    d.line((130, 168, 510, 168), fill=(217, 155, 82, 255), width=3)
    d.text((320, 208), "BELGIAN WALNUT FUDGE BROWNIE", font=f_prod, fill=(62, 31, 20, 255), anchor="mm")
    d.text((320, 258), "100% Real Butter & Dark Couverture · Freshly Baked", font=f_meta, fill=(108, 72, 52, 255), anchor="mm")
    out = LABELS_DIR / "crumbsmith_bakery_label.png"
    img.save(out)
    return out


def generate_jarful_label() -> Path:
    LABELS_DIR.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (640, 380), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Desi heritage jar wrap label
    d.rounded_rectangle((10, 10, 630, 370), radius=24, fill=(255, 250, 235, 252), outline=(158, 42, 28, 255), width=8)
    d.rounded_rectangle((26, 26, 614, 354), radius=16, outline=(229, 169, 34, 255), width=4)
    # Top crimson ribbon
    d.rounded_rectangle((140, 42, 500, 88), radius=12, fill=(158, 42, 28, 255))
    f_rib = _load_font(21, bold=True)
    f_brand = _load_font(56, bold=True, serif=True)
    f_prod = _load_font(30, bold=True)
    f_sub = _load_font(21, bold=False)
    d.text((320, 65), "SMALL BATCH · SUN-CURED", font=f_rib, fill=(255, 248, 225, 255), anchor="mm")
    d.text((320, 145), "JARFUL ACHAR CO.", font=f_brand, fill=(48, 24, 14, 255), anchor="mm")
    d.line((100, 192, 540, 192), fill=(229, 169, 34, 255), width=3)
    d.text((320, 232), "DESI AAM KA ACHAR", font=f_prod, fill=(158, 42, 28, 255), anchor="mm")
    d.text((320, 278), "Pure Sarson Ka Tel · Ghar Ke Sabut Masalay", font=f_sub, fill=(75, 45, 25, 255), anchor="mm")
    d.text((320, 318), "NET WT. 500g  |  100% HALAL & PRESERVATIVE FREE", font=f_rib, fill=(130, 85, 20, 255), anchor="mm")
    out = LABELS_DIR / "jarful_achar_label.png"
    img.save(out)
    return out


def generate_ember_label() -> Path:
    LABELS_DIR.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (640, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((12, 12, 628, 308), radius=32, fill=(20, 42, 34, 248), outline=(212, 149, 72, 255), width=6)
    d.rounded_rectangle((26, 26, 614, 294), radius=24, outline=(212, 149, 72, 140), width=2)
    f_top = _load_font(19, bold=True)
    f_brand = _load_font(48, bold=True, serif=True)
    f_prod = _load_font(26, bold=True)
    f_meta = _load_font(20, bold=False)
    d.text((320, 62), "ISLAMABAD WINTER ROASTERY & CHAI HOUSE", font=f_top, fill=(230, 170, 92, 255), anchor="mm")
    d.text((320, 126), "EMBER & ELAICHI", font=f_brand, fill=(247, 244, 235, 255), anchor="mm")
    d.line((140, 168, 500, 168), fill=(212, 149, 72, 255), width=2)
    d.text((320, 208), "ROASTED CARDAMOM DOODH PATTI", font=f_prod, fill=(230, 170, 92, 255), anchor="mm")
    d.text((320, 252), "F-7 Markaz Balcony · Fresh Crushed Green Elaichi", font=f_meta, fill=(210, 222, 216, 255), anchor="mm")
    out = LABELS_DIR / "ember_elaichi_chai_label.png"
    img.save(out)
    return out


def generate_all_labels() -> dict[str, str]:
    return {
        "tanzanite": str(generate_tanzanite_logo()),
        "crumbsmith_bakery": str(generate_crumbsmith_label()),
        "jarful_achar": str(generate_jarful_label()),
        "ember_elaichi_chai": str(generate_ember_label()),
    }


if __name__ == "__main__":
    created = generate_all_labels()
    for k, v in created.items():
        print(f"[OK] {k}: {v}")
