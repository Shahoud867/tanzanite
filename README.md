# Tanzanite Studio — Commercial AI Video & Ad Creative Infrastructure (`v4.0`)

[![Live Storefront](https://img.shields.io/badge/Live_Storefront-GitHub_Pages-111111?style=flat-square)](https://shahoud867.github.io/tanzanite/)
[![Open in molab](https://molab.marimo.io/molab-shield.svg)](https://molab.marimo.io/)

**Co-Founders:** Shahoud Shahid (CEO) · Saif Shahzad (Production Lead) · Noor Ul Haq (CTO)  
**Handle:** `@tanzanitestudio.pk` · **Email:** `tanzanitestudio.pk@gmail.com` · **Origin:** FAST-NUCES Islamabad

> **Positioning:** *Ordinary product photos in. Broadcast-finish vertical films and Meta ad sets out. In 48 hours.*  
> Done-for-you AI video studio for ambitious food, café, and D2C brands in Pakistan and worldwide—combining **100% real product packaging preservation (`BiRefNet 2K` + `Qwen-Image-Edit`)**, **full `Wan 2.2 I2V-A14B` (`flow_shift=5.0`, `1:1` `24 fps`) + `RealESRGAN_x2plus` on MoLab NVIDIA RTX Pro 6000 Blackwell (`96 GB VRAM`)**, **`ACE-Step 48 kHz` studio music + `Kokoro-82M FP32` narration**, and **3 tested hooks per pack** at **`PKR 0`** infrastructure cost.

---

## Architecture Overview (`v4.0`)

```text
Tanzanite/
├── website/                                     # Editorial Monochrome Storefront × Anime.js v4.5.0
│   ├── index.html                               # Live client storefront (JSON-LD SEO, 9 Films, 3-Hook Switcher, PKR/USD)
│   ├── ops.html                                 # Founders Ops & CRM Hub (35+ Prospects, T7/T12 Proposal & Invoice)
│   ├── styles.css & app.js                      # Responsive Swiss grid + bundled anime.esm.min.js (zero lag)
│   ├── robots.txt & sitemap.xml                 # Search engine crawl & indexing config for GitHub Pages
│   └── assets/                                  # 1080×1920 Blackwell & Cinema v4 MP4s, progressive posters, PDF rate cards
├── pipeline/
│   ├── molab/tanzanite_blackwell_studio.py      # 7-Stage SOTA Marimo Studio for MoLab RTX Pro 6000 Blackwell (96 GB)
│   ├── cinema_engine.py                         # Filmic S-curve LUT, upper-bokeh unobstructed typography, frosted glass pills
│   ├── voice_audio.py                           # Kokoro-82M neural speech + phonetic lexicon + FFmpeg sidechaincompress -14 LUFS
│   ├── assembler.py                             # Optical laser Before/After wipe, café menu boards & 9:16/4:5/1:1 static ads
│   ├── evaluator.py                             # 5-dimension VBench / VideoScore take ranker
│   ├── qa_checker.py                            # 9-point automated QA sign-off + C2PA provenance manifest
│   ├── preview_generator.py                     # 9s 720p watermarked prospect concept generator
│   └── build_portfolio.py                       # Builds all 9 portfolio films, 3 hook variants, 45s showreel & web posters
├── server/app.py                                # Production-hardened FastAPI + SQLite intake & Founders Ops server
├── ops/
│   ├── MoLab_Blackwell_SOTA_Architecture.md     # Blackwell v4.0 technical spec & socio-economic audio rules
│   ├── Tanzanite_CRM_Dashboard.xlsx             # 5-tab CRM workbook (35 verified prospects + 9pm standup alerts)
│   ├── Platform_and_Outreach_Kit.md             # Social profiles & outreach scripts T1–T15
│   └── sales_assets/                            # 1-page PKR & USD PDF rate cards + sample client results report
├── docs/                                        # Business dossier, financial model, GTM strategy & WhatsApp pitches
├── .github/workflows/
│   ├── deploy-pages.yml                         # Automatic GitHub Pages deployment for ./website
│   └── ci.yml                                   # Automated Marimo DAG check & pytest suite on push/PR
└── tests/test_tanzanite_suite.py                # End-to-end intake, agent, QA, API & DOM asset verification suite
```

---

## Quick Start

### 1. Install Dependencies
```bash
python -m pip install -r requirements.txt
```

### 2. Run Live Storefront & Founders Ops Hub Locally
```bash
python -m uvicorn server.app:app --host 127.0.0.1 --port 8765
```
- **Client Storefront:** `http://127.0.0.1:8765/`
- **Founders Command Center:** `http://127.0.0.1:8765/ops`
- **Health Check:** `http://127.0.0.1:8765/api/health`

### 3. Run the 96 GB Blackwell SOTA Pipeline on MoLab (`molab.marimo.io`)
```bash
# Validate Marimo reactive DAG locally:
marimo check pipeline/molab/tanzanite_blackwell_studio.py
```
On **[molab.marimo.io](https://molab.marimo.io/)**, open `pipeline/molab/tanzanite_blackwell_studio.py`, attach the **NVIDIA RTX Pro 6000 Blackwell (96 GB)** GPU, and click **Render Commercial v4.0 Blackwell Master** to run `Qwen2.5-VL-7B` + `BiRefNet 2K` + `Qwen-Image 20B / Qwen-Image-Edit` + `Wan 2.2 I2V-A14B` + `RealESRGAN_x2plus` + `ACE-Step 48kHz` + `Kokoro-82M FP32`.

### 4. Run Automated Verification
```bash
pytest tests -v
```
