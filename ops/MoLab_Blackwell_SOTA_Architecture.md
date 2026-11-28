# Tanzanite Studio — SOTA Compute & Creative Upgrade (`MoLab RTX Pro 6000 Blackwell`)

**Owners:** Noor Ul Haq (CTO) & Saif Shahzad (Production Lead) · **Updated:** Nov 28, 2026

---

## 1. Compute Breakthrough: Why MoLab (`molab.marimo.io`) Is Our Tier-1 Engine

In our initial handbook draft, we budgeted around Kaggle's 15 GB T4 GPUs—which forced compressed 5B models because full **Wan 14B** requires 40–54+ GB VRAM. With **[MoLab (`molab.marimo.io`)](https://molab.marimo.io/)**, every founder gets free access to:
- **NVIDIA RTX Pro 6000 Blackwell GPU (96 GB GDDR7 VRAM · 125 TFLOPS)**
- **4 CPUs + 32 GB System RAM**
- **12-hour continuous sessions** (90-minute idle auto-shutdown) & sub-5-second startup
- **Native GitHub integration** (`pipeline/molab/tanzanite_blackwell_studio.py` syncs directly with GitHub & supports `[![Open in molab](https://molab.marimo.io/molab-shield.svg)]`)

### What 96 GB VRAM Unlocks at `PKR 0` Cost
| Pipeline Stage | Old 15 GB T4 Constraint | New 96 GB Blackwell SOTA Stack | Commercial Licence |
| :--- | :--- | :--- | :--- |
| **Product Cut-Out** | `rembg` (u2net — soft/halo edges on jars) | **`ZhengPeng7/BiRefNet`** at 1024–2048px (hair-sharp glass & box edges) | **MIT** |
| **Scene & Relighting** | Cropped stills only | **`FLUX.1 [schnell]`** + specular edge light matching (zero label modification) | **Apache-2.0** |
| **Image-to-Video** | Compressed 1.3B / 5B models | **Full `Wan 2.1 / 2.2 I2V-14B` in native `bfloat16`** (4 seeds/shot) | **Apache-2.0** |
| **Foley & Sound** | Basic loop | **`declare-lab/TangoFlux`** text-to-foley + studio multi-stem mastering *(Note: `MMAudio` is blocked due to CC-BY-NC-4.0)* | **Apache-2.0** |
| **Voiceover** | Robotic cloud fallback | **`Kokoro-82M`** (`bf_emma`, `bf_isabella`, `af_heart`) locally + **`ResembleAI/chatterbox`** on Blackwell | **Apache-2.0 / MIT** |
| **Quality Ranking** | Heuristic only | **`VideoScore` + 5-dimension `VBench`** offline-to-online selection | **MIT / Apache-2.0** |

---

## 2. Socio-Economic Audio & Language Positioning Rule (Saif's Creative Law)

Research (`AI in Disguise`, *Marketing Science* 2025; `Le et al.`, *Psychology & Marketing* 2026) proves that audiences punish ads that *feel* synthetic or culturally mismatched:

1. **Affluent Urban Cafés, Artisanal Bakeries & Premium D2C (*Feeka, Baked, Crumbsmith, Ember & Elaichi, Soul Food, Test Kitchen by Okra, Nutrilov*):**
   - **NEVER use Urdu TTS on luxury urban brands.** Affluent Islamabad (F-6/F-7/E-7), Lahore (Gulberg/DHA), and Karachi (Clifton/DHA) buyers expect **sleek minimalist English editorial copy, pure culinary ASMR + beat-synced music, or warm human-grade British/International English narration (`Kokoro-82M` `bf_emma` / `af_heart`)**.
2. **Artisanal Heritage & Packaged Desi Brands (*Farm Jars Co., Jarful Achar, The Nani's Secret*):**
   - Pair **poetic Roman-Urdu / Nastaliq visual titles** (*"Dhoop, Sarson, Aur Sabr"*) with **warm acoustic percussion, real spice/oil foley, and refined narration**—just like *Shan*, *Khaadi*, and *Sapphire* brand films.
3. **Mass-Market Urdu Campaigns:**
   - Only deploy spoken Urdu when voiced by natural expressive audio (**Gemini 2.5 Native Audio** or **Chatterbox Multilingual** checked word-by-word by `faster-whisper`)—never robotic speech synthesizers.
