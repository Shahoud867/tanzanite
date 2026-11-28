# Tanzanite Studio — AI Cinema & Ad Creative Infrastructure (`v2.0`)

[![Open in molab](https://molab.marimo.io/molab-shield.svg)](https://molab.marimo.io/)

**Co-Founders:** Shahoud Shahid (CEO) · Saif Shahzad (Production Lead) · Noor Ul Haq (CTO)  
**Handle:** `@tanzanitestudio.pk` · **Email:** `tanzanitestudio.pk@gmail.com` · **Origin:** FAST-NUCES Islamabad

> **Positioning:** *Ordinary product photos in. Hyper-cinematic video ads out. In 48 hours.*  
> Done-for-you AI video studio for ambitious food, café, and D2C brands in Pakistan and worldwide—combining **100% real product packaging lock (`BiRefNet` MIT)**, **full `Wan 2.2 14B` motion synthesis on `MoLab` NVIDIA RTX Pro 6000 Blackwell (96 GB VRAM)**, **brand-calibrated `Kokoro-82M` neural narration & 48kHz culinary ASMR**, and **3 tested hooks per pack**.

---

## Architecture Overview (`v2.0` Upgrade)

```text
c:\dev\Tanzanite\
├── website/                                     # VisibleAI Dark-Cinema Storefront × Anime.js v4 Motion Engine
│   ├── index.html                               # Obsidian cinema storefront (48h Scrubber, Bento Proof Lab, 9 Films, PKR/USD)
│   ├── ops.html                                 # Dark Founders Command Center (35+ Prospects CRM, MoLab Hub, T7/T12 Generators)
│   ├── styles.css                               # Obsidian void (#050509), frosted glass bento, Instrument Serif + Plus Jakarta
│   ├── app.js                                   # Anime.js v4: splitText, createTimeline, onScroll, createSpring, createDrawable
│   └── assets/                                  # 1080×1920 Cinema Engine v2 MP4s, 9:16/4:5/1:1 frosted statics & PDF rate cards
├── pipeline/
│   ├── molab/tanzanite_blackwell_studio.py      # Reactive Marimo SOTA Studio for MoLab RTX Pro 6000 Blackwell (96 GB VRAM)
│   ├── cinema_engine.py                         # Filmic S-curve LUT, halation bloom, 35mm grain, frosted backdrop-blur & serif/sans
│   ├── voice_audio.py                           # Kokoro-82M ONNX neural speech (bf_emma, bf_isabella, af_heart, bm_fable) + 48kHz stereo ASMR
│   ├── assembler.py                             # Optical laser Before/After wipe, architectural café menus & multi-ratio static ads
│   ├── evaluator.py                             # 5-dimension VBench / VideoScore automatic take ranker
│   ├── qa_checker.py                            # 9-point automated QA sign-off + C2PA Content Credentials manifest
│   ├── preview_generator.py                     # 9s 720p private watermarked prospect concept generator
│   ├── build_portfolio.py                       # Renders all 9 luxury Reels + 3-hook variants + 45s Showreel + sample preview
│   └── bootstrap_sota_local.py                  # Downloads Kokoro-82M ONNX weights, OFL editorial fonts & 2K culinary macro plates
├── server/app.py                                # FastAPI + SQLite live intake & CRM backend
├── ops/
│   ├── MoLab_Blackwell_SOTA_Architecture.md     # Tier-1 MoLab 96GB Blackwell compute & socio-economic audio rules
│   ├── Tanzanite_CRM_Dashboard.xlsx             # 5-tab Google Sheets-ready CRM workbook w/ live formulas & 9pm standup alerts
│   ├── Platform_and_Outreach_Kit.md             # Copy-paste social/directory profiles & outreach scripts T1–T15
│   └── sales_assets/                            # 1-page PKR & USD PDF rate cards + Monthly Client Results Report PDF
└── tests/test_tanzanite_suite.py                # Automated intake, agent, media-QA, DOM asset & API test suite
```

---

## Quick Start

### 1. Run Live Studio Website & Ops Hub Locally
```powershell
& "C:\Users\shaho\AppData\Local\Programs\Python\Python311\python.exe" -m uvicorn server.app:app --host 127.0.0.1 --port 8765
```
- **Flagship Website:** `http://127.0.0.1:8765/`
- **Founders Command Center:** `http://127.0.0.1:8765/ops`

### 2. Run SOTA 96 GB Blackwell Pipeline on MoLab (`molab.marimo.io`) or Locally
```powershell
# Validate reactive DAG locally:
marimo check pipeline\molab\tanzanite_blackwell_studio.py

# Edit locally with PEP 723 sandbox dependencies:
marimo edit --sandbox pipeline\molab\tanzanite_blackwell_studio.py
```
On **[molab.marimo.io](https://molab.marimo.io/)**, mirror this GitHub repo, open `pipeline/molab/tanzanite_blackwell_studio.py`, and attach the **NVIDIA RTX Pro 6000 Blackwell (96 GB VRAM)** via the top-right hardware selector to run full `bfloat16` `BiRefNet` + `FLUX.1` + `Wan 2.2 14B`.

### 3. Generate a Private 720p Prospect Concept in Seconds
```powershell
& "C:\Users\shaho\AppData\Local\Programs\Python\Python311\python.exe" -m pipeline.cli preview `
  --photo assets\raw_v2\crumbsmith_hero_scene.jpg `
  --business "Baked Islamabad" `
  --product "Signature Belgian Fudge Cake" `
  --offer "WINTER ORDERS · F-7" `
  --lang english
```
