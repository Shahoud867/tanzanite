"""
Stages 9, 10 & 11 (v4) — Unobstructed Editorial Motion Graphics, Optical Laser Before/After,
Architectural Café Menu Screens, Multi-Ratio Static Ads & High-Bitrate H.264 Master Encoder
Owners: Saif Shahzad (Production Lead) & Noor Ul Haq (CTO)
"""

from __future__ import annotations
import math
import subprocess
from pathlib import Path
import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

from .cinema_engine import (
    apply_cinema_grade_and_halation,
    cover_crop_9x16,
    draw_frosted_glass_pill,
    get_editorial_font,
    render_editorial_shot,
)

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()


def render_before_after_frames(
    before_img_path: Path,
    after_img_path: Path,
    duration_s: float = 10.0,
    fps: int = 30,
    brand_kicker: str = "CRUMBSMITH · RAW INPUT → STUDIO REEL",
    accent_rgb: tuple[int, int, int] = (238, 192, 126),
    preset: str = "warm_bakery",
) -> list[np.ndarray]:
    """Render a sleek optical-laser Before (Phone Snapshot) -> After (Cinema Grade) wipe."""
    w, h = 1080, 1920
    before_pil = cover_crop_9x16(Image.open(before_img_path), w, h)
    before_bgr = cv2.cvtColor(np.asarray(before_pil), cv2.COLOR_RGB2BGR)

    after_pil = cover_crop_9x16(Image.open(after_img_path), w, h)
    after_bgr = apply_cinema_grade_and_halation(cv2.cvtColor(np.asarray(after_pil), cv2.COLOR_RGB2BGR), preset=preset)

    wipe_frames_count = int(round(5.4 * fps))
    frames: list[np.ndarray] = []
    f_kicker = get_editorial_font("mono_bold", 20)
    f_tag = get_editorial_font("sans_bold", 19)
    f_sans = get_editorial_font("sans_bold", 52)
    f_serif = get_editorial_font("serif_italic", 58)

    for i in range(wipe_frames_count):
        t = i / fps
        if t < 1.4:
            split_x = w
            h1, h2 = "One Ordinary", "Phone Snapshot."
        else:
            prog = min(1.0, (t - 1.4) / 3.4)
            ease = 0.5 - 0.5 * math.cos(math.pi * prog)
            split_x = int(w * (1.0 - ease))
            h1, h2 = "Transformed Into", "Cinema Motion."

        comp = after_bgr.copy()
        if split_x > 0:
            comp[:, :split_x] = before_bgr[:, :split_x]

        if 4 < split_x < w - 4:
            glow_strip = comp[:, max(0, split_x - 18):min(w, split_x + 18)].copy()
            laser_color = np.full_like(glow_strip, (accent_rgb[2], accent_rgb[1], accent_rgb[0]), dtype=np.uint8)
            comp[:, max(0, split_x - 18):min(w, split_x + 18)] = cv2.addWeighted(glow_strip, 0.55, laser_color, 0.45, 0)
            cv2.line(comp, (split_x, 0), (split_x, h), (255, 252, 245), 3)

        pil_im = Image.fromarray(cv2.cvtColor(comp, cv2.COLOR_BGR2RGB)).convert("RGBA")
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        d.text((w // 2, 88), brand_kicker.upper(), font=f_kicker, fill=(255, 252, 246, 225), anchor="mm")
        if split_x > 210:
            d.rounded_rectangle((46, 134, 276, 178), radius=22, fill=(18, 17, 24, 215))
            d.text((161, 156), "RAW PHONE PHOTO", font=f_tag, fill=(225, 225, 232, 255), anchor="mm")
        if split_x < w - 240:
            d.rounded_rectangle((w - 304, 134, w - 46, 178), radius=22, fill=(99, 68, 245, 225))
            d.text((w - 175, 156), "AI STUDIO PIPELINE", font=f_tag, fill=(255, 255, 255, 255), anchor="mm")

        # Keep headline cleanly in upper zone (y=242..306) so the food wipe below stays unobstructed!
        d.text((w // 2, 242 + 3), h1, font=f_sans, fill=(0, 0, 0, 165), anchor="mm")
        d.text((w // 2, 242), h1, font=f_sans, fill=(255, 253, 250, 255), anchor="mm")
        d.text((w // 2, 306 + 3), h2, font=f_serif, fill=(0, 0, 0, 165), anchor="mm")
        d.text((w // 2, 306), h2, font=f_serif, fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 255), anchor="mm")

        merged = Image.alpha_composite(pil_im, ov).convert("RGB")
        frames.append(cv2.cvtColor(np.asarray(merged), cv2.COLOR_RGB2BGR))

    rem_s = max(1.0, duration_s - 5.4)
    tail_frames = render_editorial_shot(
        after_bgr,
        duration_s=rem_s,
        fps=fps,
        brand_kicker=brand_kicker,
        headline_sans="Zero Shoots.",
        headline_serif_italic="Ready in 48 Hours.",
        price_pill="TRIAL REEL · PKR 4,000",
        cta_sub="Tanzanite Studio · Real Product Layer",
        accent_rgb=accent_rgb,
        camera_mode="speed_ramp_in",
        flash_in=True,
    )
    frames.extend(tail_frames)
    return frames


def render_menu_motion_board_frames(
    bg_img_path: Path,
    brand_name: str,
    title: str,
    items: list[tuple[str, str, str]],
    duration_s: float = 15.0,
    fps: int = 30,
    accent_rgb: tuple[int, int, int] = (232, 184, 114),
) -> list[np.ndarray]:
    """Render an architectural frosted-glass Café Menu & Offer Display (Piece #9)."""
    w, h = 1080, 1920
    bg_pil = cover_crop_9x16(Image.open(bg_img_path), w, h)
    bg_bgr = apply_cinema_grade_and_halation(cv2.cvtColor(np.asarray(bg_pil), cv2.COLOR_RGB2BGR), preset="winter_cinematic")

    n = int(round(duration_s * fps))
    frames: list[np.ndarray] = []
    f_kicker = get_editorial_font("mono_bold", 20)
    f_title = get_editorial_font("serif_italic", 62)
    f_item = get_editorial_font("sans_bold", 34)
    f_desc = get_editorial_font("sans_bold", 21)
    f_price = get_editorial_font("price_bold", 33)

    for i in range(n):
        t = i / fps
        M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), 0.0, 1.01 + 0.04 * (t / duration_s))
        warped = cv2.warpAffine(bg_bgr, M, (w, h), borderMode=cv2.BORDER_REFLECT_101)

        frosted = draw_frosted_glass_pill(
            warped,
            (68, 165, w - 68, 1455),
            radius=40,
            tint_bgr=(12, 20, 17),
            tint_alpha=0.74,
            border_rgb=accent_rgb,
        )

        pil_im = Image.fromarray(cv2.cvtColor(frosted, cv2.COLOR_BGR2RGB)).convert("RGBA")
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        d.text((w // 2, 242), f"{brand_name.upper()} · F-7 MARKAZ", font=f_kicker, fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 240), anchor="mm")
        d.text((w // 2, 316), title, font=f_title, fill=(255, 252, 246, 255), anchor="mm")
        d.line((150, 376, w - 150, 376), fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 120), width=2)

        for idx, (name, desc, price) in enumerate(items):
            appear_t = 0.45 + idx * 0.55
            if t < appear_t:
                continue
            prog = min(1.0, (t - appear_t) / 0.42)
            ease = 1.0 - (1.0 - prog) ** 3
            alpha = int(255 * ease)
            ry = 438 + idx * 218 + int((1.0 - ease) * 24)

            d.text((132, ry + 32), name, font=f_item, fill=(255, 253, 248, alpha), anchor="lm")
            d.text((132, ry + 84), desc, font=f_desc, fill=(192, 204, 198, int(215 * ease)), anchor="lm")
            d.text((w - 132, ry + 52), price, font=f_price, fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], alpha), anchor="rm")
            d.line((132, ry + 138, w - 132, ry + 138), fill=(255, 255, 255, int(34 * ease)), width=1)

        if t > 2.6:
            d.text((w // 2, 1388), "SLOW-SIMMERED NIGHTLY · TERRACE OPEN TILL 1:00 AM", font=f_kicker, fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 235), anchor="mm")

        comp = Image.alpha_composite(pil_im, ov).convert("RGB")
        frames.append(cv2.cvtColor(np.asarray(comp), cv2.COLOR_RGB2BGR))

    return frames


def encode_frames_with_audio(
    frames_bgr: list[np.ndarray],
    audio_path: Path | None,
    out_mp4: Path,
    fps: int = 30,
) -> Path:
    """Encode high-bitrate H.264 + 192kbps AAC stereo MP4 with web faststart."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    h, w = frames_bgr[0].shape[:2]

    cmd = [
        FFMPEG_EXE, "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{w}x{h}",
        "-pix_fmt", "bgr24",
        "-r", str(fps),
        "-i", "-",
    ]
    if audio_path and audio_path.exists():
        cmd.extend(["-i", str(audio_path), "-c:a", "aac", "-b:a", "192k", "-shortest"])
    else:
        cmd.extend(["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100", "-c:a", "aac", "-shortest"])

    cmd.extend([
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-maxrate", "6.0M",
        "-bufsize", "12M",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(out_mp4),
    ])

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    for frame in frames_bgr:
        try:
            proc.stdin.write(frame.tobytes())
        except (BrokenPipeError, OSError):
            break
    try:
        proc.stdin.close()
    except OSError:
        pass
    _, stderr = proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed on {out_mp4}: {stderr.decode('utf-8', errors='ignore')[-500:]}")
    return out_mp4


def export_static_ad_creatives(
    photo_path: Path,
    out_dir: Path,
    brand_name: str,
    headline_sans: str,
    headline_serif: str,
    price_text: str,
    cta_text: str,
    accent_rgb: tuple[int, int, int] = (242, 190, 92),
    preset: str = "desi_rustic",
) -> dict[str, str]:
    """Export Static Ad Creatives in 9:16 Story, 4:5 Feed, and 1:1 Square with unobstructed upper titles."""
    out_dir.mkdir(parents=True, exist_ok=True)
    sizes = {
        "story_9x16": (1080, 1920),
        "feed_4x5": (1080, 1350),
        "square_1x1": (1080, 1080),
    }
    exported: dict[str, str] = {}
    src = Image.open(photo_path)

    for tag, (tw, th) in sizes.items():
        cropped = cover_crop_9x16(src, tw, th)
        bgr = apply_cinema_grade_and_halation(cv2.cvtColor(np.asarray(cropped), cv2.COLOR_RGB2BGR), preset=preset)

        by = th - 188
        bgr = draw_frosted_glass_pill(bgr, (76, by, tw - 76, th - 52), radius=28, border_rgb=accent_rgb)

        pil_im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
        d = ImageDraw.Draw(pil_im)
        f_kicker = get_editorial_font("mono_bold", 19)
        f_h1 = get_editorial_font("sans_bold", 48 if th >= 1350 else 40)
        f_h2 = get_editorial_font("serif_italic", 54 if th >= 1350 else 44)
        f_pr = get_editorial_font("price_bold", 35)
        f_ct = get_editorial_font("sans_bold", 20)

        d.text((tw // 2, 64), f"{brand_name.upper()} · SMALL BATCH", font=f_kicker, fill=(255, 252, 245, 235), anchor="mm")
        hy = 142 if th >= 1350 else 126
        d.text((tw // 2, hy + 2), headline_sans, font=f_h1, fill=(0, 0, 0, 150), anchor="mm")
        d.text((tw // 2, hy), headline_sans, font=f_h1, fill=(255, 253, 250, 255), anchor="mm")
        d.text((tw // 2, hy + 56 + 2), headline_serif, font=f_h2, fill=(0, 0, 0, 150), anchor="mm")
        d.text((tw // 2, hy + 56), headline_serif, font=f_h2, fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 255), anchor="mm")

        d.text((tw // 2, by + 48), price_text.upper(), font=f_pr, fill=(255, 253, 248, 255), anchor="mm")
        d.text((tw // 2, by + 98), cta_text.upper(), font=f_ct, fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 245), anchor="mm")

        slug = brand_name.lower().replace(" ", "_").replace(".", "")
        out_file = out_dir / f"{slug}_{tag}.jpg"
        pil_im.convert("RGB").save(out_file, quality=95)
        exported[tag] = str(out_file)
    return exported


def overlay_shot_graphics(
    frame_bgr: np.ndarray,
    t_in_shot: float,
    shot_dur: float,
    brand_name: str,
    caption: str,
    price_text: str | None = None,
    cta_text: str | None = None,
    accent_hex: str = "#EEC07E",
    primary_hex: str = "#14121A",
    is_sample_brand: bool = True,
    hook_tag: str | None = None,
    watermark_text: str | None = None,
) -> np.ndarray:
    h_hex = accent_hex.lstrip("#")
    acc = (int(h_hex[0:2], 16), int(h_hex[2:4], 16), int(h_hex[4:6], 16)) if len(h_hex) == 6 else (238, 192, 126)
    out_frames = render_editorial_shot(
        frame_bgr,
        duration_s=1.0 / 30.0,
        fps=30,
        brand_kicker=brand_name,
        headline_sans=caption[:28],
        headline_serif_italic=caption[28:58] if len(caption) > 28 else "",
        price_pill=price_text,
        cta_sub=cta_text,
        accent_rgb=acc,
        hook_badge=hook_tag,
        watermark=watermark_text,
    )
    return out_frames[0]
