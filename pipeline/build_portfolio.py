"""
Tanzanite Studio v2 — Agency-Grade 9-Piece Cinema Portfolio, 3-Hook Variants,
Multi-Ratio Static Ad Sets & 45s Showreel Builder
Owners: Saif Shahzad (Production Lead) & Noor Ul Haq (CTO)

Powered by:
- Cinema Engine v2 (Filmic S-curve LUT, warm halation, 35mm fine grain, frosted backdrop-blur glass,
  Playfair Display Italic + Plus Jakarta Sans + Space Grotesk editorial typography)
- Kokoro-82M Neural Speech (`bf_emma`, `bf_isabella`, `af_heart`, `bm_fable` — ZERO robotic gTTS!)
- 48kHz Stereo Neo-Soul Rhodes / Nocturnal Lounge / Acoustic Groove + Culinary ASMR Foley
- 5-Dimension VBench Take Evaluator + 9-Point Automated QA + C2PA Content Credentials
"""

from __future__ import annotations
import json
import shutil
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeline.assembler import (
    encode_frames_with_audio,
    export_static_ad_creatives,
    render_before_after_frames,
    render_menu_motion_board_frames,
)
from pipeline.cinema_engine import (
    apply_cinema_grade_and_halation,
    build_luxury_packshot_plate,
    cover_crop_9x16,
    render_editorial_shot,
)
from pipeline.evaluator import score_take_vbench
from pipeline.preview_generator import generate_personal_preview
from pipeline.qa_checker import run_qa_checklist, write_c2pa_provenance_manifest
from pipeline.voice_audio import generate_music_and_foley_wav, generate_voiceover, mix_voice_and_music

RAW = ROOT / "assets" / "raw_v2"
PORTFOLIO_DIR = ROOT / "renders" / "portfolio"
WEB_VIDS = ROOT / "website" / "assets" / "videos"
WEB_IMGS = ROOT / "website" / "assets" / "images"


def _plate(filename: str, preset: str = "warm_bakery", focus_y: float = 0.5) -> np.ndarray:
    im = cover_crop_9x16(Image.open(RAW / filename), 1080, 1920, focus_y=focus_y)
    return apply_cinema_grade_and_halation(cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR), preset=preset)


def _master_piece(
    out_mp4: Path,
    shots_frames: list[list[np.ndarray]],
    mood: str,
    vo_text: str,
    voice_id: str | None,
    brand_name: str,
) -> tuple[dict, float]:
    frames = [fr for sh in shots_frames for fr in sh]
    dur_s = round(len(frames) / 30.0, 2)
    stem = out_mp4.stem
    vo_meta = generate_voiceover(
        vo_text,
        PORTFOLIO_DIR / f"_{stem}_vo.wav",
        voice_id=voice_id,
        gender="text_only" if not vo_text else "female",
    )
    music_wav = generate_music_and_foley_wav(PORTFOLIO_DIR / f"_{stem}_music.wav", duration_s=dur_s, mood=mood)
    mix_wav = mix_voice_and_music(
        music_wav,
        Path(vo_meta["voice_file"]) if vo_meta["voice_file"] else None,
        PORTFOLIO_DIR / f"_{stem}_mix.wav",
        duration_s=dur_s,
    )
    encode_frames_with_audio(frames, mix_wav, out_mp4, fps=30)

    # Compute genuine VBench telemetry across the assembled film
    # Score PER SHOT (cuts between shots are intentional edits, not flicker/jerk artefacts)
    per_shot = [score_take_vbench(sh[::3])["composite_videoscore"] for sh in shots_frames if len(sh) > 6]
    vb = round(float(np.mean(per_shot)), 4) if per_shot else 0.0
    write_c2pa_provenance_manifest(out_mp4, PORTFOLIO_DIR / f"{stem}_c2pa.json", brand_name, vb, vo_meta["voice_used"])
    qa = run_qa_checklist(out_mp4, evaluator_score=vb)
    return qa, vb


def _save_poster(video_path: Path, poster_path: Path, at_sec: float = 1.6) -> None:
    poster_path.parent.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(at_sec * fps))
    ok, fr = cap.read()
    if not ok:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 10)
        ok, fr = cap.read()
    cap.release()
    if ok and fr is not None:
        Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).save(poster_path, quality=92)


def build_all_portfolio_assets() -> dict:
    PORTFOLIO_DIR.mkdir(parents=True, exist_ok=True)
    WEB_VIDS.mkdir(parents=True, exist_ok=True)
    WEB_IMGS.mkdir(parents=True, exist_ok=True)

    gold = (238, 192, 126)
    saffron = (244, 190, 92)
    champagne = (232, 188, 122)

    # Pre-build luxury gallery packshot plates (100% real product photos!)
    pack_crumb = build_luxury_packshot_plate(RAW / "crumbsmith_hero_scene.jpg", RAW / "crumbsmith_box_scene.jpg", "CRUMBSMITH", "Walnut Fudge", gold)
    pack_jarful = build_luxury_packshot_plate(RAW / "jarful_whole_spices_hi.jpg", RAW / "jarful_artisan_jar_hi.jpg", "JARFUL ACHAR", "Sun-Cured Achar", saffron)
    pack_ember = build_luxury_packshot_plate(RAW / "ember_winter_table_hi.jpg", RAW / "ember_moody_cup_hi.jpg", "EMBER & ELAICHI", "Winter Karak", champagne)

    items = []

    # 1. CRUMBSMITH — Luxury Product Hero (15s · Kokoro bf_emma London Luxury Voice)
    p1 = PORTFOLIO_DIR / "01_crumbsmith_hero_15s.mp4"
    qa1, vb1 = _master_piece(
        p1,
        [
            render_editorial_shot(_plate("crumbsmith_hero_scene.jpg", "warm_bakery"), 3.0, brand_kicker="CRUMBSMITH · ISLAMABAD", headline_sans="Dark Belgian", headline_serif_italic="Couverture.", rack_focus_intro=True, accent_rgb=gold),
            render_editorial_shot(_plate("crumbsmith_ganache_macro.jpg", "warm_bakery"), 3.2, brand_kicker="CRUMBSMITH · SMALL BATCH", headline_sans="Molten Center.", headline_serif_italic="Roasted Walnut.", flash_in=True, accent_rgb=gold),
            render_editorial_shot(_plate("crumbsmith_box_scene.jpg", "warm_bakery"), 3.0, brand_kicker="CRUMBSMITH · FRESH DAILY", headline_sans="Baked Warm", headline_serif_italic="On Every Order.", camera_mode="parallax_pull", flash_in=True, accent_rgb=gold),
            render_editorial_shot(_plate("crumbsmith_espresso_pair.jpg", "warm_bakery"), 2.8, brand_kicker="CRUMBSMITH · WINTER DROP", headline_sans="Four Signature", headline_serif_italic="Fudge Squares.", price_pill="BOX OF 4 · PKR 1,200", cta_sub="Same-Evening Delivery · F-6 & F-7", flash_in=True, accent_rgb=gold),
            render_editorial_shot(pack_crumb, 3.0, brand_kicker="CRUMBSMITH · ORDER NOW", headline_sans="", headline_serif_italic="", price_pill="TAP TO ORDER ON WHATSAPP", cta_sub="Fresh Batch Closes 8 PM", camera_mode="packshot_lock", accent_rgb=gold),
        ],
        mood="warm_bakery",
        vo_text="Winter evenings in Islamabad call for dark Belgian couverture. Baked warm on every order—four walnut fudge squares, twelve hundred rupees.",
        voice_id="bf_emma",
        brand_name="Crumbsmith Bakery",
    )
    items.append({"id": 1, "brand": "Crumbsmith Bakery", "title": "Belgian Couverture Hero Film", "format": "15s Luxury Reel · Kokoro Neural VO", "promise": "Luxury bakery art direction", "video": p1.name, "qa": qa1["passed"], "vbench": vb1})

    # 2. CRUMBSMITH — Before -> After Optical Laser Wipe (10s · Pure Neo-Soul Beat + ASMR)
    p2 = PORTFOLIO_DIR / "02_crumbsmith_before_after_10s.mp4"
    ba_frames = render_before_after_frames(RAW / "crumbsmith_plain_phone.jpg", RAW / "crumbsmith_hero_scene.jpg", duration_s=10.0)
    m2 = generate_music_and_foley_wav(PORTFOLIO_DIR / "_p2_m.wav", 10.0, mood="warm_bakery")
    encode_frames_with_audio(ba_frames, m2, p2, fps=30)
    vb2 = score_take_vbench(ba_frames[::10])["composite_videoscore"]
    write_c2pa_provenance_manifest(p2, PORTFOLIO_DIR / "02_c2pa.json", "Crumbsmith Bakery", vb2, "pure_asmr_and_music")
    qa2 = run_qa_checklist(p2, evaluator_score=vb2)
    items.append({"id": 2, "brand": "Crumbsmith Bakery", "title": "Phone Snapshot → Cinema Reel", "format": "10s Optical Wipe · Pure Groove", "promise": "Starts from 1 ordinary phone photo", "video": p2.name, "qa": qa2["passed"], "vbench": vb2})

    # 3. CRUMBSMITH — Weekend Double-Box Drop (10s · Kokoro af_heart Crisp D2C Voice)
    p3 = PORTFOLIO_DIR / "03_crumbsmith_deal_10s.mp4"
    qa3, vb3 = _master_piece(
        p3,
        [
            render_editorial_shot(_plate("crumbsmith_box_scene.jpg", "warm_bakery"), 3.2, brand_kicker="WEEKEND DROP · ISLAMABAD", headline_sans="The Friday", headline_serif_italic="Fudge Ritual.", rack_focus_intro=True, accent_rgb=gold),
            render_editorial_shot(_plate("crumbsmith_ganache_macro.jpg", "warm_bakery"), 3.4, brand_kicker="LIMITED 40 BOXES", headline_sans="Share One.", headline_serif_italic="Keep One.", price_pill="2 BOXES · PKR 2,100", cta_sub="Save PKR 300 Until Sunday Night", flash_in=True, accent_rgb=gold),
            render_editorial_shot(pack_crumb, 3.4, brand_kicker="CRUMBSMITH · RESERVE", headline_sans="", headline_serif_italic="", price_pill="PRE-BOOK VIA WHATSAPP", cta_sub="100% Belgian Dark Chocolate", camera_mode="packshot_lock", accent_rgb=gold),
        ],
        mood="warm_bakery",
        vo_text="The Friday fudge drop is live. Reserve two signature boxes for twenty-one hundred rupees before tonight's batch sells out.",
        voice_id="af_heart",
        brand_name="Crumbsmith Bakery",
    )
    items.append({"id": 3, "brand": "Crumbsmith Bakery", "title": "Friday Batch Offer Drop", "format": "10s Conversion Reel · D2C VO", "promise": "Sells weekly drops without looking cheap", "video": p3.name, "qa": qa3["passed"], "vbench": vb3})

    # 4. JARFUL ACHAR CO. — Elevated Artisanal Heritage Story (20s · Kokoro bf_isabella + Poetic Roman-Urdu Titles)
    p4 = PORTFOLIO_DIR / "04_jarful_story_urdu_20s.mp4"
    qa4, vb4 = _master_piece(
        p4,
        [
            render_editorial_shot(_plate("jarful_whole_spices_hi.jpg", "desi_rustic"), 4.0, brand_kicker="JARFUL ACHAR CO. · LAHORE", headline_sans="Garmiyon Ki Dhoop.", headline_serif_italic="Sun-Cured Heritage.", rack_focus_intro=True, accent_rgb=saffron),
            render_editorial_shot(_plate("jarful_rustic_spread_hi.jpg", "desi_rustic"), 4.0, brand_kicker="COLD-PRESSED SARSON OIL", headline_sans="Sabut Masalay.", headline_serif_italic="Hand-Roasted Whole.", flash_in=True, accent_rgb=saffron),
            render_editorial_shot(_plate("jarful_artisan_jar_hi.jpg", "desi_rustic"), 4.0, brand_kicker="SMALL-BATCH GLASS CURED", headline_sans="Zero Chemicals.", headline_serif_italic="Only Patience.", camera_mode="parallax_pull", flash_in=True, accent_rgb=saffron),
            render_editorial_shot(_plate("jarful_paratha_feast_hi.jpg", "desi_rustic"), 4.0, brand_kicker="HAR NIWALA · GHAR JAISA", headline_sans="Crisp Tawa Paratha.", headline_serif_italic="Pure Nostalgia.", flash_in=True, accent_rgb=saffron),
            render_editorial_shot(pack_jarful, 4.0, brand_kicker="JARFUL ACHAR CO. · NATIONWIDE", headline_sans="", headline_serif_italic="", price_pill="500G GLASS JAR · PKR 950", cta_sub="Shipped Nationwide · Zero Preservatives", camera_mode="packshot_lock", accent_rgb=saffron),
        ],
        mood="desi_rustic",
        vo_text="Summer sunlight, hand-roasted whole spices, and cold-pressed mustard oil. Slow-cured in small glass batches—just like home.",
        voice_id="bf_isabella",
        brand_name="Jarful Achar Co.",
    )
    items.append({"id": 4, "brand": "Jarful Achar Co.", "title": "Sun-Cured Heritage Film", "format": "20s Bilingual Editorial · Warm VO", "promise": "Elevates desi heritage for premium buyers", "video": p4.name, "qa": qa4["passed"], "vbench": vb4})

    # 5. JARFUL ACHAR CO. — Zero-Distortion E-Com Packshot (12s · Kokoro bm_fable Editorial Male Voice)
    p5 = PORTFOLIO_DIR / "05_jarful_packshot_label_12s.mp4"
    qa5, vb5 = _master_piece(
        p5,
        [
            render_editorial_shot(pack_jarful, 4.0, brand_kicker="PRODUCT TRUTH GUARANTEE", headline_sans="", headline_serif_italic="", price_pill="100% REAL PACKAGING", cta_sub="Zero AI Typography Distortion", camera_mode="packshot_lock", accent_rgb=saffron),
            render_editorial_shot(_plate("jarful_whole_spices_hi.jpg", "desi_rustic"), 4.0, brand_kicker="STUDIO RELIGHTING", headline_sans="AI Builds the Light.", headline_serif_italic="Your Jar Stays Real.", flash_in=True, accent_rgb=saffron),
            render_editorial_shot(_plate("jarful_artisan_jar_hi.jpg", "desi_rustic"), 4.0, brand_kicker="SHOPIFY · DARAZ · META", headline_sans="500g Heritage Jar", headline_serif_italic="Ready to Ship.", price_pill="PKR 950 · CASH ON DELIVERY", cta_sub="Order Direct at JarfulAchar", flash_in=True, accent_rgb=saffron),
        ],
        mood="desi_rustic",
        vo_text="Your real jar, your exact photography—lit like a studio commercial, with zero warped AI text.",
        voice_id="bm_fable",
        brand_name="Jarful Achar Co.",
    )
    items.append({"id": 5, "brand": "Jarful Achar Co.", "title": "Real-Packaging SKU Showcase", "format": "12s Shopify & Daraz Packshot", "promise": "100% real product pixels preserved", "video": p5.name, "qa": qa5["passed"], "vbench": vb5})

    # 6. JARFUL ACHAR CO. — Meta Performance Ad Set (15s + 3 Luxury Static Ratios)
    p6 = PORTFOLIO_DIR / "06_jarful_ad_creative_set_15s.mp4"
    qa6, vb6 = _master_piece(
        p6,
        [
            render_editorial_shot(_plate("jarful_paratha_feast_hi.jpg", "desi_rustic"), 3.6, brand_kicker="PAID SOCIAL CREATIVE", headline_sans="One Spoonful", headline_serif_italic="Changes Dinner.", rack_focus_intro=True, accent_rgb=saffron),
            render_editorial_shot(_plate("jarful_whole_spices_hi.jpg", "desi_rustic"), 3.8, brand_kicker="100% NATURAL", headline_sans="Cold-Pressed Oil.", headline_serif_italic="Zero Vinegar Bite.", flash_in=True, accent_rgb=saffron),
            render_editorial_shot(_plate("jarful_rustic_spread_hi.jpg", "desi_rustic"), 3.8, brand_kicker="WINTER PANTRY DUO", headline_sans="Mango + Chilli", headline_serif_italic="Tasting Duo.", price_pill="DUO PACK · PKR 1,750", cta_sub="Free Delivery Across Pakistan", flash_in=True, accent_rgb=saffron),
            render_editorial_shot(pack_jarful, 3.8, brand_kicker="JARFUL ACHAR CO.", headline_sans="", headline_serif_italic="", price_pill="SHOP THE DUO BUNDLE", cta_sub="9:16 · 4:5 · 1:1 Ad Ratios Included", camera_mode="packshot_lock", accent_rgb=saffron),
        ],
        mood="desi_rustic",
        vo_text="One spoonful transforms weeknight dinner. Pure cold-pressed mustard oil, zero preservatives—get the tasting duo delivered free for seventeen-fifty.",
        voice_id="af_heart",
        brand_name="Jarful Achar Co.",
    )
    statics = export_static_ad_creatives(
        RAW / "jarful_paratha_feast_hi.jpg",
        PORTFOLIO_DIR / "static_ads",
        brand_name="Jarful Achar Co.",
        headline_sans="Sun-Cured in",
        headline_serif="Pure Sarson Oil.",
        price_text="Tasting Duo · PKR 1,750",
        cta_text="Free Nationwide Delivery · Zero Preservatives",
        accent_rgb=saffron,
        preset="desi_rustic",
    )
    for sp in statics.values():
        shutil.copy2(sp, WEB_IMGS / Path(sp).name)
    items.append({"id": 6, "brand": "Jarful Achar Co.", "title": "Meta Ad Creative Set (Video + 3 Ratios)", "format": "15s Paid Ad + 9:16 / 4:5 / 1:1 Statics", "promise": "Complete Meta & TikTok ad sets", "video": p6.name, "qa": qa6["passed"], "vbench": vb6})

    # 7. EMBER & ELAICHI — 3-Hook Performance Split Test (3 × 10s Variants!)
    hook_specs = [
        ("hook_a", "HOOK A · CURIOSITY", "Doodh Patti", "Or Crushed Karak?", "Doodh patti, or crushed elaichi karak? F-7's favourite nine PM pour.", "bf_emma"),
        ("hook_b", "HOOK B · PURE ASMR", "9:00 PM Pour.", "Listen Closely.", "", None),
        ("hook_c", "HOOK C · VALUE ANCHOR", "F-7's Richest Cup.", "Still PKR 199.", "Slow-simmered green cardamom chai on our F-7 terrace—still just a hundred and ninety-nine rupees.", "bm_fable"),
    ]
    hook_names = []
    vb7 = 0.88
    qa7_all = True
    for h_slug, h_badge, h1, h2, h_vo, h_voice in hook_specs:
        h_mp4 = PORTFOLIO_DIR / f"07_ember_{h_slug}_10s.mp4"
        qah, vbh = _master_piece(
            h_mp4,
            [
                render_editorial_shot(_plate("ember_chai_pour_hi.jpg", "winter_cinematic"), 3.2, brand_kicker="EMBER & ELAICHI · F-7", headline_sans=h1, headline_serif_italic=h2, rack_focus_intro=True, hook_badge=h_badge, accent_rgb=champagne),
                render_editorial_shot(_plate("ember_cardamom_spice_hi.jpg", "winter_cinematic"), 3.4, brand_kicker="FRESH GREEN ELAICHI", headline_sans="Crushed Whole.", headline_serif_italic="Slow-Simmered.", flash_in=True, accent_rgb=champagne),
                render_editorial_shot(pack_ember, 3.4, brand_kicker="TERRACE OPEN TILL 1 AM", headline_sans="", headline_serif_italic="", price_pill="WINTER CUP · PKR 199", cta_sub="F-7 Markaz Rooftop · Islamabad", camera_mode="packshot_lock", accent_rgb=champagne),
            ],
            mood="winter_cinematic",
            vo_text=h_vo,
            voice_id=h_voice,
            brand_name="Ember & Elaichi Chai",
        )
        shutil.copy2(h_mp4, WEB_VIDS / h_mp4.name)
        hook_names.append(h_mp4.name)
        vb7 = vbh
        qa7_all = qa7_all and qah["passed"]

    p7 = PORTFOLIO_DIR / "07_ember_3hooks_test_10s.mp4"
    shutil.copy2(PORTFOLIO_DIR / "07_ember_hook_a_10s.mp4", p7)
    items.append({"id": 7, "brand": "Ember & Elaichi Chai", "title": "3-Hook Creative Split Test", "format": "3 × 10s Variants (Question / ASMR / Offer)", "promise": "Scientific hook testing built into every pack", "video": p7.name, "hook_variants": hook_names, "qa": qa7_all, "vbench": vb7})

    # 8. EMBER & ELAICHI — Margalla Nocturnal Cinema Film (15s · Kokoro bf_emma)
    p8 = PORTFOLIO_DIR / "08_ember_winter_cinematic_15s.mp4"
    qa8, vb8 = _master_piece(
        p8,
        [
            render_editorial_shot(_plate("ember_winter_table_hi.jpg", "winter_cinematic"), 3.8, brand_kicker="DECEMBER IN ISLAMABAD", headline_sans="Margalla Mist.", headline_serif_italic="9 PM Warmth.", rack_focus_intro=True, accent_rgb=champagne),
            render_editorial_shot(_plate("ember_cardamom_spice_hi.jpg", "winter_cinematic"), 3.8, brand_kicker="ROASTED SPICE HOUSE", headline_sans="Green Cardamom.", headline_serif_italic="Ceylon Cinnamon.", flash_in=True, accent_rgb=champagne),
            render_editorial_shot(_plate("ember_moody_cup_hi.jpg", "winter_cinematic"), 3.6, brand_kicker="HANDCRAFTED STONEWARE", headline_sans="Built for Unhurried", headline_serif_italic="Conversations.", camera_mode="parallax_pull", flash_in=True, accent_rgb=champagne),
            render_editorial_shot(pack_ember, 3.8, brand_kicker="EMBER & ELAICHI · F-7", headline_sans="", headline_serif_italic="", price_pill="SIGNATURE POUR · PKR 199", cta_sub="Jinnah Super & F-7 Terrace", camera_mode="packshot_lock", accent_rgb=champagne),
        ],
        mood="winter_cinematic",
        vo_text="When December mist settles over the Margalla hills, pull up a chair on our F-7 terrace. Crushed green cardamom, slow-simmered until one AM.",
        voice_id="bf_emma",
        brand_name="Ember & Elaichi Chai",
    )
    items.append({"id": 8, "brand": "Ember & Elaichi Chai", "title": "Margalla Winter Cinema Spot", "format": "15s Atmospheric Film · London VO", "promise": "VisibleAI-grade cinema mood from stills", "video": p8.name, "qa": qa8["passed"], "vbench": vb8})

    # 9. EMBER & ELAICHI — Architectural Café Menu Motion Screen (15s · Pure Nocturnal Lounge)
    p9 = PORTFOLIO_DIR / "09_ember_menu_board_15s.mp4"
    menu_fr = render_menu_motion_board_frames(
        RAW / "ember_winter_table_hi.jpg",
        brand_name="Ember & Elaichi",
        title="Winter Evening Pour",
        items=[
            ("Roasted Elaichi Karak", "Slow-simmered milk · crushed green pods", "PKR 199"),
            ("Zafrani Kashmiri Pink", "Salted saffron infusion · crushed pistachio", "PKR 290"),
            ("Shakargarh Gur Chai", "Unrefined organic jaggery · cinnamon bark", "PKR 240"),
            ("Flaky Shakar Paratha", "Tawa-layered desi ghee · served piping hot", "PKR 320"),
        ],
        duration_s=15.0,
        accent_rgb=champagne,
    )
    m9 = generate_music_and_foley_wav(PORTFOLIO_DIR / "_p9_m.wav", 15.0, mood="winter_cinematic")
    encode_frames_with_audio(menu_fr, m9, p9, fps=30)
    vb9 = score_take_vbench(menu_fr[::10])["composite_videoscore"]
    write_c2pa_provenance_manifest(p9, PORTFOLIO_DIR / "09_c2pa.json", "Ember & Elaichi Chai", vb9, "pure_asmr_and_music")
    qa9 = run_qa_checklist(p9, evaluator_score=vb9)
    items.append({"id": 9, "brand": "Ember & Elaichi Chai", "title": "Architectural Café Menu Screen", "format": "15s Frosted-Glass Motion Display", "promise": "Razor-sharp café TV & Story menus", "video": p9.name, "qa": qa9["passed"], "vbench": vb9})

    # 00. MASTER SHOWREEL (45s VisibleAI-Style Agency Showreel)
    showreel = PORTFOLIO_DIR / "00_tanzanite_showreel_45s.mp4"
    sr_frames = []
    sr_frames.extend(render_before_after_frames(RAW / "crumbsmith_plain_phone.jpg", RAW / "crumbsmith_hero_scene.jpg", duration_s=8.5, brand_kicker="01 · CRUMBSMITH BAKEHOUSE", accent_rgb=gold, preset="warm_bakery")[:255])
    sr_frames.extend(render_before_after_frames(RAW / "jarful_whole_spices_hi.jpg", RAW / "jarful_paratha_feast_hi.jpg", duration_s=8.5, brand_kicker="02 · JARFUL ACHAR CO.", accent_rgb=saffron, preset="desi_rustic")[:255])
    sr_frames.extend(render_before_after_frames(RAW / "ember_chai_pour_hi.jpg", RAW / "ember_winter_table_hi.jpg", duration_s=8.5, brand_kicker="03 · EMBER & ELAICHI F-7", accent_rgb=champagne, preset="winter_cinematic")[:255])

    # Fast-cut highlights from Pieces 1, 4, 8, 9 (19.5s -> total 45.0s = 1350 frames)
    for src_vid, n_fr in ((p1, 150), (p4, 150), (p8, 150), (p9, 135)):
        cap = cv2.VideoCapture(str(src_vid))
        cap.set(cv2.CAP_PROP_POS_FRAMES, 12)
        c = 0
        while c < n_fr:
            ok, fr = cap.read()
            if not ok:
                break
            sr_frames.append(fr)
            c += 1
        cap.release()

    sr_dur = round(len(sr_frames) / 30.0, 2)
    vo_sr = generate_voiceover(
        "Every film you are watching started as a single ordinary product photo. Real packaging, AI cinema lighting, and three tested hooks—delivered in forty-eight hours by Tanzanite Studio.",
        PORTFOLIO_DIR / "_sr_vo.wav",
        voice_id="bf_emma",
    )
    m_sr = generate_music_and_foley_wav(PORTFOLIO_DIR / "_sr_m.wav", sr_dur, mood="warm_bakery")
    mix_sr = mix_voice_and_music(m_sr, Path(vo_sr["voice_file"]) if vo_sr["voice_file"] else None, PORTFOLIO_DIR / "_sr_mix.wav", sr_dur)
    encode_frames_with_audio(sr_frames, mix_sr, showreel, fps=30)
    qa_sr = run_qa_checklist(showreel)

    # Sample 720p Private Prospect Preview (Milo's Bakeshop)
    preview_res = generate_personal_preview(
        RAW / "crumbsmith_hero_scene.jpg",
        business_name="Milo's Bakeshop",
        product_name="Signature Belgian Fudge Box",
        price_or_hook="WINTER ORDERS · ISLAMABAD",
        out_filename="preview_milos_bakeshop_720p.mp4",
    )

    # Sync all MP4s + high-res posters + comparison plates to `website/assets/`
    shutil.copy2(showreel, WEB_VIDS / showreel.name)
    _save_poster(showreel, WEB_IMGS / "poster_showreel.jpg", at_sec=4.2)

    for it in items:
        src_v = PORTFOLIO_DIR / it["video"]
        shutil.copy2(src_v, WEB_VIDS / it["video"])
        p_jpg = it["video"].replace(".mp4", ".jpg")
        _save_poster(src_v, WEB_IMGS / p_jpg, at_sec=1.8)
        it["poster"] = p_jpg

    # Before/After interactive drag comparison images (4:5 crisp high-res)
    b_im = cover_crop_9x16(Image.open(RAW / "crumbsmith_plain_phone.jpg"), 1080, 1350)
    b_im.save(WEB_IMGS / "compare_before_phone.jpg", quality=92)
    a_im = cover_crop_9x16(Image.open(RAW / "crumbsmith_hero_scene.jpg"), 1080, 1350)
    a_bgr = apply_cinema_grade_and_halation(cv2.cvtColor(np.asarray(a_im), cv2.COLOR_RGB2BGR), preset="warm_bakery")
    Image.fromarray(cv2.cvtColor(a_bgr, cv2.COLOR_BGR2RGB)).save(WEB_IMGS / "compare_after_studio.jpg", quality=94)

    summary = {
        "engine_version": "2.0-kokoro-cinema-blackwell",
        "showreel": {"video": showreel.name, "duration_s": sr_dur, "qa_passed": qa_sr["passed"], "voice": vo_sr["voice_used"]},
        "portfolio_pieces": items,
        "sample_private_preview": preview_res,
    }
    (PORTFOLIO_DIR / "portfolio_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (ROOT / "website" / "assets" / "portfolio_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = build_all_portfolio_assets()
    print("=== CINEMA ENGINE V2 PORTFOLIO COMPLETE ===")
    print("Showreel:", res["showreel"])
    for p in res["portfolio_pieces"]:
        print(f"  #{p['id']} {p['brand']} — {p['title']} | QA={p['qa']} | VBench={p['vbench']}")
    print("Preview Voice:", res["sample_private_preview"]["voice"], "| QA:", res["sample_private_preview"]["qa"]["passed"])
