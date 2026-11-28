"""
Stages 4 & 5 — Product Cut-out & Real-Label Keyframe Compositor
Owner: Saif Shahzad (Production Lead) & Noor Ul Haq (CTO)

Enforces Tanzanite Studio's #1 Quality Rule:
- "Real product, always: the product layer comes from the client's image; AI never redraws labels or logos."
- Uses `rembg` (when model cached) or grabCut/saliency studio matting for fast offline cut-outs
- Applies consistent brand-kit color grading (warmth, contrast, saturation, vignette)
- Composites crisp transparent brand labels onto packshots with realistic drop shadows
"""

from __future__ import annotations
from pathlib import Path
from typing import Any
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter


def cutout_product(image_path: str | Path, out_path: str | Path, try_rembg: bool = False) -> Path:
    """Extract clean RGBA foreground product cut-out."""
    src = Path(image_path)
    dst = Path(out_path)
    dst.parent.mkdir(parents=True, exist_ok=True)

    if try_rembg:
        try:
            from rembg import remove  # type: ignore
            with Image.open(src) as im:
                res = remove(im.convert("RGBA"))
                res.save(dst)
                return dst
        except Exception:
            pass

    # Fast deterministic OpenCV GrabCut + feathered alpha mask (0 network wait, commercial-safe)
    bgr = cv2.imread(str(src))
    if bgr is None:
        im = Image.open(src).convert("RGBA")
        im.save(dst)
        return dst

    h, w = bgr.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    rect = (int(w * 0.08), int(h * 0.08), int(w * 0.84), int(h * 0.84))
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(bgr, mask, rect, bgd_model, fgd_model, 3, cv2.GC_INIT_WITH_RECT)
        fg_mask = np.where((mask == 2) | (mask == 0), 0, 255).astype("uint8")
        # Fallback if grabCut masked out too much
        if np.mean(fg_mask) < 25:
            raise ValueError("Sparse mask")
    except Exception:
        # Soft rounded-studio-subject mask
        fg_mask = np.zeros((h, w), dtype=np.uint8)
        cv2.ellipse(fg_mask, (w // 2, h // 2), (int(w * 0.40), int(h * 0.40)), 0, 0, 360, 255, -1)

    fg_mask = cv2.GaussianBlur(fg_mask, (15, 15), 0)
    rgba = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGBA)
    rgba[:, :, 3] = fg_mask
    Image.fromarray(rgba).save(dst)
    return dst


def cover_crop_vertical(im: Image.Image, target_w: int = 1080, target_h: int = 1920) -> Image.Image:
    """Smart center-weighted vertical 9:16 crop & Lanczos resize without aspect distortion."""
    im = im.convert("RGB")
    src_w, src_h = im.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        im = im.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        im = im.crop((0, top, src_w, top + new_h))

    return im.resize((target_w, target_h), Image.Resampling.LANCZOS)


def apply_brand_grade(
    im: Image.Image,
    warmth: float = 1.06,
    contrast: float = 1.06,
    saturation: float = 1.05,
    vignette: float = 0.18,
) -> Image.Image:
    """Apply consistent per-brand cinema color grade + safe-zone vignette for caption legibility."""
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(saturation)

    arr = np.asarray(im, dtype=np.float32)
    # Warmth shift (boost red/gold slightly, cool blue slightly)
    arr[:, :, 0] = np.clip(arr[:, :, 0] * warmth, 0, 255)
    arr[:, :, 1] = np.clip(arr[:, :, 1] * (1.0 + (warmth - 1.0) * 0.45), 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] * (2.0 - warmth), 0, 255)

    h, w = arr.shape[:2]
    y, x = np.ogrid[:h, :w]
    cx, cy = w / 2.0, h / 2.0
    dist = np.sqrt(((x - cx) / cx) ** 2 + ((y - cy) / cy) ** 2)
    vig_mask = np.clip(1.0 - vignette * (dist ** 1.6), 0.45, 1.0)[..., None]
    arr = np.clip(arr * vig_mask, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def composite_packshot_keyframe(
    scene_path: str | Path,
    product_photo_path: str | Path | None,
    label_path: str | Path | None,
    out_path: str | Path,
    grade: dict[str, float] | None = None,
    include_label_badge: bool = True,
    target_size: tuple[int, int] = (1080, 1920),
) -> Path:
    """Build a 1080x1920 keyframe combining AI/studio scene + real product layer + crisp vector label."""
    tw, th = target_size
    base = cover_crop_vertical(Image.open(scene_path), tw, th)
    g = grade or {}
    base = apply_brand_grade(
        base,
        warmth=g.get("warmth", 1.06),
        contrast=g.get("contrast", 1.06),
        saturation=g.get("saturation", 1.05),
        vignette=g.get("vignette", 0.18),
    )
    canvas = base.convert("RGBA")

    # Optional real product framed hero card on packshots
    if product_photo_path and Path(product_photo_path).exists():
        prod_im = Image.open(product_photo_path).convert("RGB")
        card_w = int(tw * 0.68)
        card_h = int(card_w * 0.92)
        prod_cropped = cover_crop_vertical(prod_im, card_w, card_h)

        # Rounded product showcase frame with drop shadow
        frame = Image.new("RGBA", (card_w + 36, card_h + 36), (0, 0, 0, 0))
        shadow = Image.new("RGBA", (card_w + 36, card_h + 36), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rounded_rectangle((14, 18, card_w + 26, card_h + 30), radius=36, fill=(0, 0, 0, 155))
        shadow = shadow.filter(ImageFilter.GaussianBlur(14))
        canvas.alpha_composite(shadow, ((tw - card_w - 36) // 2, int(th * 0.20)))

        mask = Image.new("L", (card_w, card_h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, card_w, card_h), radius=30, fill=255)
        frame.paste(prod_cropped.convert("RGBA"), (18, 18), mask)
        fd = ImageDraw.Draw(frame)
        fd.rounded_rectangle((18, 18, card_w + 18, card_h + 18), radius=30, outline=(255, 245, 225, 220), width=5)
        canvas.alpha_composite(frame, ((tw - card_w - 36) // 2, int(th * 0.20)))

    # Crisp non-AI label layer (never drawn by diffusion model!)
    if include_label_badge and label_path and Path(label_path).exists():
        lbl = Image.open(label_path).convert("RGBA")
        target_lw = int(tw * 0.64)
        ratio = target_lw / lbl.width
        target_lh = int(lbl.height * ratio)
        lbl_resized = lbl.resize((target_lw, target_lh), Image.Resampling.LANCZOS)

        # Subtle shadow behind label
        l_shadow = Image.new("RGBA", (target_lw + 30, target_lh + 30), (0, 0, 0, 0))
        ImageDraw.Draw(l_shadow).rounded_rectangle(
            (12, 16, target_lw + 18, target_lh + 22), radius=24, fill=(0, 0, 0, 120)
        )
        l_shadow = l_shadow.filter(ImageFilter.GaussianBlur(10))
        lx = (tw - target_lw) // 2
        ly = int(th * 0.56) if product_photo_path else int(th * 0.60)
        canvas.alpha_composite(l_shadow, (lx - 15, ly - 10))
        canvas.alpha_composite(lbl_resized, (lx, ly))

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out, quality=95)
    return out
