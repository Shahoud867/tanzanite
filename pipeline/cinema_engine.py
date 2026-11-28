"""
Tanzanite Studio v4 — Commercial Cinema Compositor & Unobstructed Editorial Motion Graphics Engine
Owners: Saif Shahzad (Production Lead) & Noor Ul Haq (CTO)

Key Commercial Cinema Guarantees:
1. Filmic S-curve Color Science + Warm Highlight Halation + Subtle 35mm Optical Grain
2. Unobstructed Upper-Bokeh Editorial Typography (titles sit cleanly at y=10%..16% above the food,
   backed by a silky optical top scrim — NEVER plastered across the hero product!)
3. Clean Geometric Numerals (`Plus Jakarta Sans Bold` for prices so `1` never looks like `7`!)
4. Real Frosted-Glass (`Backdrop-Blur`) Price/CTA Pills strictly inside safe zone (`y <= 0.77 * h`)
5. Gallery-Lit Studio Packshot End-Cards showcasing 100% real client photography
"""

from __future__ import annotations
import math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "assets" / "fonts"


def get_editorial_font(role: str = "sans_bold", size: int = 44) -> ImageFont.FreeTypeFont:
    # 'price_bold' intentionally maps to PlusJakartaSans-Bold for unmistakable geometric numerals ('1' vs '7')
    mapping = {
        "serif_bold": [FONTS_DIR / "PlayfairDisplay-Bold.ttf", Path(r"C:\Windows\Fonts\georgiab.ttf")],
        "serif_italic": [FONTS_DIR / "PlayfairDisplay-Italic.ttf", Path(r"C:\Windows\Fonts\georgiai.ttf")],
        "sans_bold": [FONTS_DIR / "PlusJakartaSans-Bold.ttf", Path(r"C:\Windows\Fonts\segoeuib.ttf")],
        "price_bold": [FONTS_DIR / "PlusJakartaSans-Bold.ttf", Path(r"C:\Windows\Fonts\segoeuib.ttf")],
        "mono_bold": [FONTS_DIR / "SpaceGrotesk-Bold.ttf", Path(r"C:\Windows\Fonts\consolab.ttf")],
    }
    for cand in mapping.get(role, mapping["sans_bold"]):
        if cand.exists():
            try:
                font = ImageFont.truetype(str(cand), size=size)
                if hasattr(font, "set_variation_by_axes") and "Bold" in cand.name:
                    try:
                        font.set_variation_by_axes([700])
                    except Exception:
                        pass
                return font
            except Exception:
                continue
    return ImageFont.load_default()


def cover_crop_9x16(im: Image.Image, tw: int = 1080, th: int = 1920, focus_y: float = 0.5) -> Image.Image:
    im = im.convert("RGB")
    sw, sh = im.size
    target_r = tw / th
    src_r = sw / sh
    if src_r > target_r:
        nw = int(sh * target_r)
        left = (sw - nw) // 2
        im = im.crop((left, 0, left + nw, sh))
    else:
        nh = int(sw / target_r)
        top = int((sh - nh) * focus_y)
        top = max(0, min(sh - nh, top))
        im = im.crop((0, top, sw, top + nh))
    return im.resize((tw, th), Image.Resampling.LANCZOS)


def apply_cinema_grade_and_halation(
    bgr: np.ndarray,
    preset: str = "warm_bakery",
) -> np.ndarray:
    """Apply filmic S-curve contrast, subtle warm highlight halation bloom, and upper-editorial optical scrim."""
    f = bgr.astype(np.float32) / 255.0

    # Mild S-curve filmic contrast
    f = np.clip(0.5 + 1.07 * (f - 0.5), 0.0, 1.0)

    # Mood color split-toning (BGR order)
    if preset == "warm_bakery":
        f[:, :, 2] = np.clip(f[:, :, 2] * 1.06, 0, 1)
        f[:, :, 1] = np.clip(f[:, :, 1] * 1.02, 0, 1)
        f[:, :, 0] = np.clip(f[:, :, 0] * 0.94, 0, 1)
    elif preset == "desi_rustic":
        f[:, :, 2] = np.clip(f[:, :, 2] * 1.08, 0, 1)
        f[:, :, 1] = np.clip(f[:, :, 1] * 1.03, 0, 1)
        f[:, :, 0] = np.clip(f[:, :, 0] * 0.91, 0, 1)
    elif preset == "winter_cinematic":
        lum = 0.114 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.299 * f[:, :, 2]
        f[:, :, 0] = np.clip(f[:, :, 0] + (1.0 - lum) * 0.045, 0, 1)
        f[:, :, 2] = np.clip(f[:, :, 2] + lum * 0.065, 0, 1)

    # Warm highlight halation bloom
    bright = np.maximum(0.0, f - 0.78) * 3.4
    bloom = cv2.GaussianBlur(bright, (0, 0), sigmaX=20)
    f[:, :, 2] = np.clip(f[:, :, 2] + bloom[:, :, 2] * 0.12, 0, 1)
    f[:, :, 1] = np.clip(f[:, :, 1] + bloom[:, :, 1] * 0.08, 0, 1)

    # Silky upper-third optical scrim (y: 0..0.30) so upper editorial titles read effortlessly on ANY photo
    # while leaving the middle hero food zone (0.30..0.72) bright, appetizing, and 100% unobstructed!
    h, _ = f.shape[:2]
    y_norm = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    top_scrim = np.where(y_norm < 0.30, 0.50 + 0.50 * ((y_norm / 0.30) ** 1.35), 1.0)
    bot_scrim = np.where(y_norm > 0.66, 1.0 - 0.38 * np.clip((y_norm - 0.66) / 0.34, 0.0, 1.0), 1.0)
    f = f * top_scrim * bot_scrim

    return np.clip(f * 255.0, 0, 255).astype(np.uint8)


def build_luxury_packshot_plate(
    bg_photo: Path,
    product_photo: Path,
    brand_kicker: str,
    product_title: str,
    accent_rgb: tuple[int, int, int] = (238, 188, 118),
    tw: int = 1080,
    th: int = 1920,
) -> np.ndarray:
    """Create a sleek gallery-lit studio end-card showcasing the 100% REAL product photo."""
    bg = cover_crop_9x16(Image.open(bg_photo), tw, th).filter(ImageFilter.GaussianBlur(34))
    bg_arr = (np.asarray(bg, dtype=np.float32) * 0.28).astype(np.uint8)
    canvas = Image.fromarray(bg_arr).convert("RGBA")

    glow = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((140, 290, tw - 140, 1170), fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 58))
    glow = glow.filter(ImageFilter.GaussianBlur(95))
    canvas.alpha_composite(glow)

    cw, ch = 680, 760
    prod_im = cover_crop_9x16(Image.open(product_photo), cw, ch)
    shadow = Image.new("RGBA", (cw + 80, ch + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((36, 46, cw + 44, ch + 56), radius=42, fill=(0, 0, 0, 190))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    cx = (tw - cw) // 2
    cy = 310
    canvas.alpha_composite(shadow, (cx - 40, cy - 34))

    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw, ch), radius=36, fill=255)
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    card.paste(prod_im.convert("RGBA"), (0, 0), mask)
    ImageDraw.Draw(card).rounded_rectangle(
        (1, 1, cw - 2, ch - 2), radius=36, outline=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 145), width=2
    )
    canvas.alpha_composite(card, (cx, cy))

    seal_d = ImageDraw.Draw(canvas)
    f_micro = get_editorial_font("sans_bold", 19)
    seal_d.rounded_rectangle((cx + 150, cy + ch - 24, cx + cw - 150, cy + ch + 22), radius=23, fill=(14, 13, 20, 238), outline=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 180), width=1)
    seal_d.text((tw // 2, cy + ch - 1), "100% REAL PRODUCT LAYER", font=f_micro, fill=(245, 242, 236, 255), anchor="mm")

    rgb = np.asarray(canvas.convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def draw_frosted_glass_pill(
    bgr: np.ndarray,
    box: tuple[int, int, int, int],
    radius: int = 28,
    tint_bgr: tuple[int, int, int] = (14, 12, 18),
    tint_alpha: float = 0.62,
    border_rgb: tuple[int, int, int] = (238, 188, 118),
) -> np.ndarray:
    """Blur the ACTUAL underlying video pixels inside `box` to create a true frosted-glass card."""
    x1, y1, x2, y2 = box
    h, w = bgr.shape[:2]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w, x2), min(h, y2)
    if x2 <= x1 or y2 <= y1:
        return bgr

    roi = bgr[y1:y2, x1:x2]
    blurred = cv2.GaussianBlur(roi, (0, 0), sigmaX=18)
    tinted = np.clip(
        blurred.astype(np.float32) * (1.0 - tint_alpha) + np.array(tint_bgr, dtype=np.float32) * tint_alpha,
        0, 255
    ).astype(np.uint8)

    mask = Image.new("L", (x2 - x1, y2 - y1), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, x2 - x1 - 1, y2 - y1 - 1), radius=radius, fill=255)
    m_arr = (np.asarray(mask, dtype=np.float32) / 255.0)[..., None]

    out = bgr.copy()
    out[y1:y2, x1:x2] = (roi * (1.0 - m_arr) + tinted * m_arr).astype(np.uint8)

    pil_im = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(pil_im)
    d.rounded_rectangle((x1, y1, x2 - 1, y2 - 1), radius=radius, outline=border_rgb, width=2)
    return cv2.cvtColor(np.asarray(pil_im), cv2.COLOR_RGB2BGR)


def render_editorial_shot(
    plate_bgr: np.ndarray,
    duration_s: float,
    fps: int = 30,
    brand_kicker: str = "CRUMBSMITH · ISLAMABAD",
    headline_sans: str = "Dark Belgian",
    headline_serif_italic: str = "Walnut Fudge.",
    sub_caption: str = "",
    price_pill: str | None = None,
    cta_sub: str | None = None,
    accent_rgb: tuple[int, int, int] = (238, 192, 126),
    camera_mode: str = "speed_ramp_in",
    rack_focus_intro: bool = False,
    flash_in: bool = False,
    hook_badge: str | None = None,
    watermark: str | None = None,
) -> list[np.ndarray]:
    """Render a 30fps commercial shot with unobstructed upper-zone editorial typography and clean geometric prices."""
    h, w = plate_bgr.shape[:2]
    scale_ui = w / 1080.0
    n = max(1, int(round(duration_s * fps)))
    base_f = plate_bgr.astype(np.float32)

    f_kicker = get_editorial_font("mono_bold", max(13, int(20 * scale_ui)))
    f_sans = get_editorial_font("sans_bold", max(24, int(56 * scale_ui)))
    f_serif = get_editorial_font("serif_italic", max(26, int(62 * scale_ui)))
    f_sub = get_editorial_font("sans_bold", max(14, int(25 * scale_ui)))
    f_price = get_editorial_font("price_bold", max(19, int(38 * scale_ui)))
    f_cta = get_editorial_font("sans_bold", max(13, int(21 * scale_ui)))

    frames: list[np.ndarray] = []
    rng = np.random.default_rng(77)
    grain_up = np.zeros((h, w, 1), dtype=np.float32)

    for i in range(n):
        t = i / fps
        norm_t = i / max(1, n - 1)

        # 1. Smooth commercial cinema camera push/glide
        if camera_mode == "speed_ramp_in":
            punch = math.exp(-t * 7.5) * 0.045
            drift = 0.042 * norm_t
            cam_scale = 1.01 + punch + drift
            tx, ty = 0.0, -12.0 * scale_ui * norm_t
        elif camera_mode == "parallax_pull":
            cam_scale = 1.07 - 0.048 * (1.0 - (1.0 - norm_t) ** 2)
            tx, ty = 10.0 * scale_ui * (0.5 - norm_t), 0.0
        else:
            punch = math.exp(-t * 8.0) * 0.03
            cam_scale = 1.00 + punch + 0.016 * norm_t
            tx, ty = 0.0, 0.0

        M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), 0.0, cam_scale)
        M[0, 2] += tx
        M[1, 2] += ty
        frame = cv2.warpAffine(base_f, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.uint8)

        # 2. Optional subtle optical rack-focus pull on opening frame
        if rack_focus_intro and t < 0.36:
            sigma = (1.0 - (t / 0.36)) * 5.0
            if sigma > 0.4:
                frame = cv2.GaussianBlur(frame, (0, 0), sigmaX=sigma)

        # 3. Fine 35mm optical grain
        if i % 2 == 0:
            grain = rng.normal(0, 0.85, (h // 4, w // 4)).astype(np.float32)
            grain_up = cv2.resize(grain, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]
        frame = np.clip(frame.astype(np.float32) + grain_up, 0, 255).astype(np.uint8)

        # 4. Subtle warm exposure swell on cut (replaces milky washed-out flash!)
        if flash_in and i < 4:
            swell = 1.0 + ((4 - i) / 4.0) * 0.09
            frame = np.clip(frame.astype(np.float32) * swell, 0, 255).astype(np.uint8)

        # 5. Frosted Glass Price Pill strictly in lower safe zone (y <= 0.768 * h)
        if price_pill:
            pw = int(w * 0.79)
            ph = int((136 if cta_sub else 96) * scale_ui)
            px = (w - pw) // 2
            py = int(h * 0.768) - ph
            frame = draw_frosted_glass_pill(
                frame,
                (px, py, px + pw, py + ph),
                radius=int(30 * scale_ui),
                border_rgb=accent_rgb,
            )

        # 6. Unobstructed Upper-Bokeh Vector Editorial Typography
        pil_rgb = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert("RGBA")
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        d.text(
            (w // 2, int(88 * scale_ui)),
            brand_kicker.upper(),
            font=f_kicker,
            fill=(255, 252, 246, 220),
            anchor="mm",
        )
        d.line(
            (w // 2 - int(28 * scale_ui), int(114 * scale_ui), w // 2 + int(28 * scale_ui), int(114 * scale_ui)),
            fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 210),
            width=max(1, int(2 * scale_ui)),
        )

        top_offset = 0
        if hook_badge:
            hb_y = int(152 * scale_ui)
            d.rounded_rectangle(
                (w // 2 - int(175 * scale_ui), hb_y - int(20 * scale_ui), w // 2 + int(175 * scale_ui), hb_y + int(20 * scale_ui)),
                radius=int(20 * scale_ui),
                fill=(99, 68, 245, 225),
            )
            d.text((w // 2, hb_y), hook_badge, font=f_cta, fill=(255, 255, 255, 255), anchor="mm")
            top_offset = int(56 * scale_ui)

        if watermark:
            wy = int(152 * scale_ui)
            d.rounded_rectangle(
                (int(w * 0.08), wy - int(22 * scale_ui), int(w * 0.92), wy + int(22 * scale_ui)),
                radius=int(12 * scale_ui),
                fill=(20, 18, 30, 215),
                outline=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 180),
                width=1,
            )
            d.text((w // 2, wy), watermark, font=f_cta, fill=(255, 255, 255, 245), anchor="mm")
            top_offset = int(60 * scale_ui)

        # Place editorial headline in clean UPPER negative-space zone (y ~ 196..266px) so food is 100% clear!
        base_text_y = int(196 * scale_ui) + top_offset
        enter_1 = min(1.0, t / 0.28)
        ease_1 = 1.0 - (1.0 - enter_1) ** 3
        y_off_1 = int((1.0 - ease_1) * 20 * scale_ui)

        if headline_sans:
            d.text((w // 2, base_text_y + y_off_1 + 3), headline_sans, font=f_sans, fill=(0, 0, 0, int(165 * ease_1)), anchor="mm")
            d.text((w // 2, base_text_y + y_off_1), headline_sans, font=f_sans, fill=(255, 253, 250, int(255 * ease_1)), anchor="mm")

        if headline_serif_italic:
            enter_2 = min(1.0, max(0.0, (t - 0.08) / 0.30))
            ease_2 = 1.0 - (1.0 - enter_2) ** 3
            y_off_2 = int((1.0 - ease_2) * 20 * scale_ui)
            sy = base_text_y + int(68 * scale_ui) + y_off_2
            d.text((w // 2, sy + 3), headline_serif_italic, font=f_serif, fill=(0, 0, 0, int(175 * ease_2)), anchor="mm")
            d.text((w // 2, sy), headline_serif_italic, font=f_serif, fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], int(255 * ease_2)), anchor="mm")

        if sub_caption and not price_pill:
            sub_y = base_text_y + int(128 * scale_ui)
            d.text((w // 2, sub_y), sub_caption, font=f_sub, fill=(232, 228, 222, int(230 * ease_1)), anchor="mm")

        if price_pill:
            ph = int((136 if cta_sub else 96) * scale_ui)
            py = int(h * 0.768) - ph
            d.text(
                (w // 2, py + int(48 * scale_ui)),
                price_pill,
                font=f_price,
                fill=(255, 253, 248, 255),
                anchor="mm",
            )
            if cta_sub:
                d.text(
                    (w // 2, py + int(96 * scale_ui)),
                    cta_sub.upper(),
                    font=f_cta,
                    fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 245),
                    anchor="mm",
                )

        merged = Image.alpha_composite(pil_rgb, ov).convert("RGB")
        frames.append(cv2.cvtColor(np.asarray(merged), cv2.COLOR_RGB2BGR))

    return frames
