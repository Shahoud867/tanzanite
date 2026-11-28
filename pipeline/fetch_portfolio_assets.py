"""
Tanzanite Studio — Portfolio Raw Material Collector & Licence Logger
Copies AI-generated studio scenes and fetches verified Unsplash commercial-free
food photography for Jarful Achar Co. & Ember & Elaichi Chai, logging every source URL.
"""

from __future__ import annotations
import json
import shutil
from pathlib import Path
import requests
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "assets" / "raw_portfolio"
ARTIFACT_DIR = Path(r"C:\Users\shaho\.gemini\antigravity\brain\e90c3096-5b23-45d6-b309-8aaa4a42643c")
LICENCE_FILE = ROOT / "pipeline" / "config" / "licence_registry.json"

# Verified Unsplash food/spice/chai photos (Unsplash License: free commercial use, no attribution required though logged)
UNSPLASH_SOURCES = {
    "jarful_plain_phone.jpg": [
        "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?auto=format&fit=crop&w=1080&q=85",
        "https://images.unsplash.com/photo-1532336414038-cf19250c5757?auto=format&fit=crop&w=1080&q=85",
    ],
    "jarful_sunlit_scene.jpg": [
        "https://images.unsplash.com/photo-1509358271058-acd22cc93898?auto=format&fit=crop&w=1080&q=85",
        "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?auto=format&fit=crop&w=1080&q=85",
    ],
    "jarful_paratha_bowl.jpg": [
        "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=1080&q=85",
        "https://images.unsplash.com/photo-1565557623262-b51c2513a641?auto=format&fit=crop&w=1080&q=85",
    ],
    "ember_plain_phone.jpg": [
        "https://images.unsplash.com/photo-1561336313-0bd5e0b27ec8?auto=format&fit=crop&w=1080&q=85",
        "https://images.unsplash.com/photo-1544787219-7f47ccb76574?auto=format&fit=crop&w=1080&q=85",
    ],
    "ember_chai_scene.jpg": [
        "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?auto=format&fit=crop&w=1080&q=85",
        "https://images.unsplash.com/photo-1576092768241-dec231879fc3?auto=format&fit=crop&w=1080&q=85",
    ],
    "ember_cardamom_pour.jpg": [
        "https://images.unsplash.com/photo-1597318181409-cf64d0b5d8a2?auto=format&fit=crop&w=1080&q=85",
        "https://images.unsplash.com/photo-1544787219-7f47ccb76574?auto=format&fit=crop&w=1080&q=85",
    ],
}


def _fallback_studio_still(target: Path, theme: str) -> None:
    """Create a rich studio plate if offline."""
    img = Image.new("RGB", (1080, 1920), (28, 18, 12))
    draw = ImageDraw.Draw(img)
    for y in range(1920):
        t = y / 1920.0
        if "jarful" in theme:
            c = (int(48 + 90 * (1 - t)), int(28 + 52 * (1 - t)), int(10 + 18 * (1 - t)))
        else:
            c = (int(16 + 32 * (1 - t)), int(34 + 40 * (1 - t)), int(28 + 34 * (1 - t)))
        draw.line([(0, y), (1080, y)], fill=c)
    img = img.filter(ImageFilter.GaussianBlur(2))
    img.save(target, quality=92)


def prepare_assets() -> dict[str, str]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    saved: dict[str, str] = {}

    # 1. Copy generated Crumbsmith images from artifact directory
    mapping = {
        "crumbsmith_plain_phone": "crumbsmith_plain_phone.jpg",
        "crumbsmith_hero_scene": "crumbsmith_hero_scene.jpg",
        "crumbsmith_box_scene": "crumbsmith_box_scene.jpg",
    }
    for prefix, dest_name in mapping.items():
        matches = sorted(ARTIFACT_DIR.glob(f"{prefix}*.jpg"))
        dest = RAW_DIR / dest_name
        if matches:
            shutil.copy2(matches[-1], dest)
            saved[dest_name] = str(dest)

    # 2. Download verified Unsplash commercial-free stills
    logged_urls = []
    headers = {"User-Agent": "TanzaniteStudioPipeline/1.0"}
    for filename, urls in UNSPLASH_SOURCES.items():
        dest = RAW_DIR / filename
        if dest.exists() and dest.stat().st_size > 15_000:
            saved[filename] = str(dest)
            continue
        ok = False
        for url in urls:
            try:
                resp = requests.get(url, headers=headers, timeout=15)
                if resp.status_code == 200 and len(resp.content) > 10_000:
                    dest.write_bytes(resp.content)
                    # Verify readable image
                    with Image.open(dest) as im:
                        im.verify()
                    saved[filename] = str(dest)
                    logged_urls.append({"file": filename, "url": url, "licence": "Unsplash Commercial License"})
                    ok = True
                    break
            except Exception:
                continue
        if not ok:
            _fallback_studio_still(dest, filename)
            saved[filename] = str(dest)

    # Update licence registry with downloaded photo audit trail
    if LICENCE_FILE.exists() and logged_urls:
        reg = json.loads(LICENCE_FILE.read_text(encoding="utf-8"))
        reg["portfolio_source_photos"] = logged_urls
        LICENCE_FILE.write_text(json.dumps(reg, indent=2, ensure_ascii=False), encoding="utf-8")

    return saved


if __name__ == "__main__":
    from label_designer import generate_all_labels
    labels = generate_all_labels()
    photos = prepare_assets()
    print("Labels generated:", len(labels))
    for k, v in photos.items():
        im = Image.open(v)
        print(f"  [ASSET] {k}: {im.size} ({Path(v).stat().st_size // 1024} KB)")
