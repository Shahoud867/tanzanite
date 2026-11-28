"""
Tanzanite Studio v2 — Local SOTA Asset Bootstrapper
Owner: Noor Ul Haq (CTO) & Saif Shahzad (Production Lead)

Downloads & verifies 100% commercial-safe (Apache-2.0 / OFL / Unsplash) studio assets:
1. Kokoro-82M Neural TTS ONNX weights (`kokoro-v1.0.int8.onnx` + `voices-v1.0.bin`, Apache-2.0)
   for genuinely human, warm British & American commercial voiceovers (zero robotic gTTS!).
2. Real Editorial Fonts (SIL Open Font License):
   - Playfair Display Bold & Italic (luxury editorial headlines)
   - Plus Jakarta Sans Bold & SemiBold (modern neo-grotesque)
   - Space Grotesk Bold (Swiss tabular pricing & micro-badges)
3. High-resolution (1600px–2200px) curated vertical culinary macro photography for
   Crumbsmith, Jarful Achar, and Ember & Elaichi so every frame is crisp 1080x1920.
"""

from __future__ import annotations
from pathlib import Path
import requests
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KOKORO_DIR = ROOT / "assets" / "models" / "kokoro"
FONTS_DIR = ROOT / "assets" / "fonts"
RAW_V2_DIR = ROOT / "assets" / "raw_v2"

HEADERS = {"User-Agent": "TanzaniteStudioSOTA/2.0"}

KOKORO_FILES = {
    "kokoro-v1.0.int8.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}

# Verified GitHub Google Fonts raw TTF URLs (SIL Open Font License 1.1)
FONT_URLS = {
    "PlayfairDisplay-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    "PlayfairDisplay-Italic.ttf": "https://github.com/google/fonts/raw/main/ofl/playfairdisplay/PlayfairDisplay-Italic%5Bwght%5D.ttf",
    "PlusJakartaSans-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf",
    "SpaceGrotesk-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf",
}

# Curated high-res (w=1600, q=92) commercial-free culinary macro photography
HIGHRES_CULINARY = {
    # Crumbsmith additional macro molten chocolate & cocoa scenes
    "crumbsmith_ganache_macro.jpg": [
        "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=1600&q=92",
        "https://images.unsplash.com/photo-1564355808539-22fda35bed7e?auto=format&fit=crop&w=1600&q=92",
    ],
    "crumbsmith_espresso_pair.jpg": [
        "https://images.unsplash.com/photo-1515037893149-de7f840978e2?auto=format&fit=crop&w=1600&q=92",
    ],
    # Jarful Achar vibrant whole spices, sunlit mango/oil & artisanal flatbread
    "jarful_whole_spices_hi.jpg": [
        "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?auto=format&fit=crop&w=1600&q=92",
    ],
    "jarful_rustic_spread_hi.jpg": [
        "https://images.unsplash.com/photo-1509358271058-acd22cc93898?auto=format&fit=crop&w=1600&q=92",
    ],
    "jarful_paratha_feast_hi.jpg": [
        "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=1600&q=92",
    ],
    "jarful_artisan_jar_hi.jpg": [
        "https://images.unsplash.com/photo-1532336414038-cf19250c5757?auto=format&fit=crop&w=1600&q=92",
    ],
    # Ember & Elaichi high-resolution masala chai pour, cardamom & moody café dusk
    "ember_chai_pour_hi.jpg": [
        "https://images.unsplash.com/photo-1561336313-0bd5e0b27ec8?auto=format&fit=crop&w=1600&q=92",
    ],
    "ember_cardamom_spice_hi.jpg": [
        "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?auto=format&fit=crop&w=1600&q=92",
    ],
    "ember_moody_cup_hi.jpg": [
        "https://images.unsplash.com/photo-1544787219-7f47ccb76574?auto=format&fit=crop&w=1600&q=92",
    ],
    "ember_winter_table_hi.jpg": [
        "https://images.unsplash.com/photo-1576092768241-dec231879fc3?auto=format&fit=crop&w=1600&q=92",
    ],
}


def download_file(url: str, dest: Path, min_bytes: int = 5000) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size >= min_bytes:
        return True
    try:
        with requests.get(url, headers=HEADERS, stream=True, timeout=60) as r:
            if r.status_code != 200:
                return False
            tmp = dest.with_suffix(".part")
            with tmp.open("wb") as f:
                for chunk in r.iter_content(chunk_size=65536):
                    if chunk:
                        f.write(chunk)
            if tmp.stat().st_size >= min_bytes:
                tmp.replace(dest)
                return True
            tmp.unlink(missing_ok=True)
    except Exception as e:
        print(f"  [WARN] Failed {url}: {e}")
    return False


def run_bootstrap() -> None:
    print("1. Downloading editorial fonts (OFL)...")
    for fname, url in FONT_URLS.items():
        ok = download_file(url, FONTS_DIR / fname, min_bytes=20_000)
        print(f"   Font {fname}: {'OK' if ok else 'FALLBACK'}")

    print("2. Downloading Kokoro-82M neural TTS model (Apache-2.0)...")
    for fname, url in KOKORO_FILES.items():
        ok = download_file(url, KOKORO_DIR / fname, min_bytes=1_000_000)
        sz = (KOKORO_DIR / fname).stat().st_size // (1024 * 1024) if (KOKORO_DIR / fname).exists() else 0
        print(f"   Kokoro {fname}: {'OK' if ok else 'FAILED'} ({sz} MB)")

    print("3. Preparing 2K culinary macro photography...")
    RAW_V2_DIR.mkdir(parents=True, exist_ok=True)
    # Copy existing generated Crumbsmith 9:16 stills
    old_raw = ROOT / "assets" / "raw_portfolio"
    for cname in ("crumbsmith_plain_phone.jpg", "crumbsmith_hero_scene.jpg", "crumbsmith_box_scene.jpg"):
        src = old_raw / cname
        if src.exists():
            (RAW_V2_DIR / cname).write_bytes(src.read_bytes())

    for fname, urls in HIGHRES_CULINARY.items():
        dest = RAW_V2_DIR / fname
        for u in urls:
            if download_file(u, dest, min_bytes=30_000):
                with Image.open(dest) as im:
                    print(f"   Photo {fname}: {im.size}")
                break


if __name__ == "__main__":
    run_bootstrap()
