# Tanzanite Studio — Commercial Cinema SOTA Architecture v4.0 (`MoLab RTX Pro 6000 Blackwell`)

**Owners:** Noor Ul Haq (CTO) & Saif Shahzad (Production Lead) · **Updated:** Nov 28, 2026

---

## 1. Compute Breakthrough: MoLab (`molab.marimo.io`) Tier-1 Engine

With **[MoLab (`molab.marimo.io`)](https://molab.marimo.io/)**, every co-founder runs `pipeline/molab/tanzanite_blackwell_studio.py` at **`PKR 0`** on:
- **NVIDIA RTX Pro 6000 Blackwell GPU (96 GB GDDR7 VRAM · 125 TFLOPS)**
- **4 CPUs + 32 GB System RAM** · **12-hour sessions** · **Native GitHub sync**

### Commercial Cinema v4.0 Pipeline Graph (100% Commercial-Permissive Weights)
| Pipeline Stage | Active SOTA Architecture (v4.0) | Commercial Licence | Root Cause Fixed vs v3.0 |
| :--- | :--- | :--- | :--- |
| **1. Multimodal Director** | **`Qwen/Qwen2.5-VL-7B-Instruct`** | Apache-2.0 | Reserves clean upper-third bokeh (`y = 0%–30%`) so editorial titles never cover hero food. |
| **2. 2K Alpha & Border Gate** | **`ZhengPeng7/BiRefNet` @ 2048px** | MIT | Enforces border-integrity gate; **never** pastes cropped pour streams or floating stickers mid-air. |
| **3. Grounded Studio Plates** | **`Qwen/Qwen-Image` (20B)** & **`Qwen/Qwen-Image-Edit`** | Apache-2.0 | 4 cohesive studio shots + 1:1 registered `QwenImageEditPipeline` relighting for custom client packaging. |
| **4. Dual-Expert 81f Cinema** | **`Wan-AI/Wan2.2-I2V-A14B-Diffusers`** | Apache-2.0 | Explicit `UniPCMultistepScheduler(flow_shift=5.0)` + `guidance_scale=3.5 / guidance_scale_2=3.5` + `81` native frames played **1:1 at `24fps`** (**zero Farneback optical-flow smearing**). |
| **5. GPU 2× Super-Resolution** | **`RealESRGAN_x2plus` (`spandrel`) + `VideoScore-v1.1`** | BSD-3 / MIT | GPU `720p → 1440p → 1080p` supersampling + ROI in-focus tile VBench evaluation. |
| **6. Broadcast `-14 LUFS` Audio** | **`ACE-Step` 48kHz Music + `Kokoro-82M FP32` + Ducking** | Apache-2.0 | Neural studio instrumental score (`ACE-Step` + Karplus-Strong acoustic fallback), `TangoFlux` off by default (band-limited `140Hz–3.6kHz` + cosine fade when enabled), Pakistani phonetic lexicon, FFmpeg `sidechaincompress` & `-14 LUFS` `loudnorm`. |
| **7. Unobstructed Editorial** | **Upper-Bokeh Titles + Geometric Numerals + 6f Dissolves** | OFL / Proprietary | `Plus Jakarta Sans Bold` prices (`1` never looks like `7`), 6-frame S-curve optical film dissolves. |

---

## 2. Socio-Economic Audio & Language Positioning Rule (Saif's Creative Law)

1. **Affluent Urban Cafés, Artisanal Bakeries & Premium D2C (*Feeka, Baked, Crumbsmith, Ember & Elaichi, Soul Food, Test Kitchen by Okra, Nutrilov*):**
   - **NEVER use Urdu TTS on luxury urban brands.** Use velvety British/Editorial English (`Kokoro-82M FP32` `signature_blend`: `65% bf_emma × 35% af_heart`) or pure studio instrumental + subtle culinary foley.
2. **Artisanal Heritage & Packaged Desi Brands (*Farm Jars Co., Jarful Achar, The Nani's Secret*):**
   - Pair **poetic Roman-Urdu visual titles** (*"Garmiyon Ki Dhoop · Sun-Cured Heritage"*) with warm acoustic guitar/percussion and refined storytelling narration (`bf_isabella`).
3. **Mass-Market Urdu Campaigns:**
   - Only deploy spoken Urdu via natural expressive audio (`Chatterbox Multilingual` / Gemini Native Audio), never robotic synthesizers.
