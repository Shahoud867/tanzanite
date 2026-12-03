# Final Business Report — Tanzanite Studio

**CS4012 Multi-Agent Systems & Game Theory — Course Project**
**Team:** Muhammad Noor (i232520), Saif Shahzad, Shahoud
**FAST-NUCES Islamabad — December 2026**

---

## 1. Executive Summary

Tanzanite Studio is an AI-powered video production studio that transforms product photos into professional, scroll-stopping Instagram Reels for Pakistani food and beverage sellers. Founded in November 2026 at FAST-NUCES Islamabad, the studio addresses a critical gap: small food sellers on Instagram need professional video content to compete but cannot afford traditional agencies (PKR 15,000–50,000 per shoot) or find reliable freelancers.

Our solution uses a vertically integrated AI pipeline — Wan 2.2 14B for video generation, Kokoro-82M for Urdu/English narration, BiRefNet for background matting, and VBench for quality assurance — to deliver studio-quality Reels from phone photos in 48 hours, starting at PKR 4,000.

During the project period, we built the complete product, established an online presence, executed a go-to-market strategy, and engaged with real customers in the Islamabad food seller market.

## 2. Business Development Journey

### Week 1–2: Concept & Build (Early November)
- Identified the problem: Pakistani food Instagram sellers lack affordable professional video content
- Built the AI video pipeline (Shahoud — backend engineering)
- Created storyboards and brand kits (Saif — creative direction)
- Produced motion clips, voiceovers, and assembled reels (Noor — production)
- Developed the Crumbsmith brownie as a proof-of-concept brand

### Week 3: Launch Preparation (Mid-Late November)
- Deployed business website at shahoud867.github.io/tanzanite with pricing, portfolio, and contact
- Designed rate cards (PKR and USD versions)
- Wrote business documentation: dossier, financial model, game theory analysis, GTM strategy
- Prepared marketing materials: WhatsApp pitches, DM templates, Instagram captions

### Week 4: Market Entry & Revenue (29 Nov — 1 Dec)
- Launched Instagram page with 9 portfolio Reels + 1 teaser post
- Executed DM blitz: 29 personalized pitches to food sellers across 4 cities
- Engaged with prospects, delivered free concepts, pursued conversions
- [UPDATE: Revenue outcomes here]

## 3. Product & Technology

### AI Pipeline Architecture
Our multi-agent system coordinates four specialized AI models in a production pipeline:

1. **BiRefNet** (Background Matting) — Segments product from background, ensuring the client's real packaging appears in every frame
2. **Wan 2.2 14B** (Image-to-Video) — Generates cinematic motion from static product photos, producing 10–20 second clips
3. **Kokoro-82M** (Neural Narration) — Synthesizes natural Urdu and English voiceover from script text
4. **VBench** (Quality Assurance) — Automated quality scoring to ensure output meets professional standards

Human creative directors assemble, grade, and finalize deliverables. The pipeline runs on consumer GPU hardware, keeping marginal costs at ~PKR 1,100 per reel.

### Portfolio Produced
| Reel | Description | Duration |
|------|-------------|----------|
| Tanzanite Showreel | Full studio capability demo | 45s |
| Crumbsmith Hero | Brownie product hero reel | 15s |
| Before/After | Phone photo vs. Tanzanite output | 10s |
| Crumbsmith Deal | Animated deal card | 10s |
| Jarful Story (Urdu) | Achar brand story with Urdu VO | 20s |
| Jarful Ad Set | Multi-ratio ad creatives | 15s |
| Hook Testing | 3 hooks for A/B testing | 10s |
| Ember Winter | Chai cinematic brand film | 15s |
| Ember Menu Board | Animated menu display | 15s |
| Crumbsmith Blackwell v4 | Polished outreach reel (latest pipeline) | ~15s |

## 4. Marketing Execution

### Online Presence
- **Website:** shahoud867.github.io/tanzanite — includes pricing, portfolio videos, process explainer, WhatsApp contact
- **Instagram:** Launched with 9-post grid + coming soon teaser, optimized captions with 5 hashtags per post
- **GitHub:** Public repository at github.com/Shahoud867/tanzanite with full documentation

### Go-to-Market Strategy Executed
1. **Free concept lead magnet** — Offered a free 10-second AI reel from one product photo to lower trial barrier
2. **Direct DM outreach** — Personalized pitches to 29 food sellers in Islamabad, Rawalpindi, Lahore, and Faisalabad
3. **Portfolio-first selling** — Attached the polished Crumbsmith reel to every DM to demonstrate quality before asking for commitment
4. **Performance guarantee** — "If your first reel doesn't outperform your last post, the next one is free"

### Customer Segments Targeted
| Segment | Examples | Pitch Angle |
|---------|----------|-------------|
| Home bakers (500–5K followers) | @sarahh_bakers, @faiza.cakes | Grow your page with pro content |
| Food delivery pages | @fatima_food_service, @no_fuss_foodie | Boost orders with video |
| Packaged food brands | @pachasifoods, @za_frozen_foods_1 | Product packaging in motion |

## 5. Financial Performance

### Unit Economics
| Metric | Value |
|--------|-------|
| Revenue per Trial Reel | PKR 4,000 |
| Variable cost per reel | PKR 1,100 |
| Contribution margin | PKR 2,900 (72.5%) |
| Break-even (monthly fixed costs) | ~7 reels/month |
| Customer Acquisition Cost (CAC) | ~PKR 600 |
| Lifetime Value (LTV) | ~PKR 29,800 |
| LTV:CAC ratio | ~50:1 |

### Revenue Generated
| Item | Amount |
|------|--------|
| [Transaction 1] | PKR [X] |
| [Transaction 2] | PKR [X] |
| **Total Revenue** | **PKR [X]** |

### Marketing Expenditure
Total marketing spend was near-zero: all creatives were AI-generated, outreach was organic DMs, and the website was deployed on free GitHub Pages hosting. The only cost was GPU compute time for rendering the portfolio (~PKR 2,000 estimated).

## 6. Strategic Analysis & Game Theory

We applied seven game-theoretic concepts to real business decisions:

1. **Bertrand Competition** — In a market of undifferentiated freelancers competing on price, we differentiated on niche specialization (food-only) and speed (48h), escaping the price war equilibrium.

2. **Spence Signaling Model** — The free 10-second concept acts as a costly signal: only a studio confident in its quality would give away work. This reduces information asymmetry between us (knowing our quality) and the client (uncertain about AI output).

3. **Repeated Games & Folk Theorem** — Our performance guarantee ("next reel free if the first doesn't outperform") is rational only if we expect repeated interactions. This signals long-term commitment, not a one-off transaction.

4. **Anchoring (Behavioral Game Theory)** — Leading with agency prices (PKR 15,000–50,000) in pitches anchors the client's reference point, making our PKR 4,000 starting price feel like a bargain rather than cheap.

5. **Multi-Agent Systems** — Our AI pipeline is itself a multi-agent system: four specialized models coordinated through a pipeline architecture, each handling one production task (matting, generation, narration, QA).

6. **Information Asymmetry** — Food sellers cannot evaluate AI video quality before purchase. We resolve this by offering a free concept, shifting the information advantage to the buyer.

7. **First-Mover Advantage** — No competitor in Pakistan's food niche currently offers AI video production at this price point. Early entry builds brand recognition and client relationships before competitors can replicate.

## 7. Challenges & Lessons Learned

### Challenges
1. **Cold outreach conversion is slow** — Many small sellers don't check DMs regularly or are skeptical of unsolicited offers. Response rates from cold DMs were lower than expected.
2. **Account quality in prospect lists** — Initial research found ~47% of targeted accounts were inactive, out of Pakistan, or outdated. We had to generate a second round of fresh prospects.
3. **Instagram DM limitations** — Cannot attach video files directly in DMs to new contacts. Workaround: share posted Reels via the paper plane icon.
4. **Time pressure** — Building product, marketing materials, and acquiring customers all within a 4-week window required aggressive prioritization.

### Lessons Learned
1. **Ship fast, iterate later** — Launching with a working product and real outreach > perfecting every detail before going to market.
2. **Free trials convert skeptics** — The free 10s concept was our most effective sales tool. Seeing their own product in an AI reel is more convincing than any pitch.
3. **Niche beats general** — Focusing exclusively on food sellers made every pitch, caption, and portfolio piece more relevant than a generic "AI video for everyone" positioning.
4. **AI cost structure is a moat** — Our ~PKR 1,100 marginal cost lets us profitably serve a market segment that traditional agencies ignore entirely.

## 8. Future Growth Strategy

### Short-term (Month 1–3)
- Convert free concept recipients into paying clients
- Build case studies from first paying customers
- Launch retainer packages (PKR 35,000–60,000/month) for repeat clients
- Expand to Lahore and Karachi markets

### Medium-term (Month 3–6)
- Hire 1 freelance creative director to increase capacity
- Launch Fiverr/Upwork gig for international (USD) clients
- Build agency white-label relationships
- Develop Brand Kit product (style guide + templates per client)

### Long-term (6–12 months)
- Scale to 50+ reels/month with multi-GPU setup
- Expand beyond food: fashion, cosmetics, home décor
- Build self-service portal where clients upload photos and receive reels automatically
- Explore Meta ad creative partnerships

## 9. Conclusion

Tanzanite Studio demonstrates that AI-powered video production can serve an underserved market segment — small Pakistani food sellers who need professional content but can't afford traditional agencies. By combining cutting-edge AI models (Wan 2.2, Kokoro, BiRefNet) with food-niche specialization, Urdu localization, and aggressive go-to-market execution, we built and launched a functioning business within four weeks.

The business model is financially viable (72.5% contribution margin, break-even at 7 reels/month), the product is proven (10 portfolio reels across 3 brands), and the market opportunity is real (400,000+ food-related Instagram business accounts in Pakistan). With continued outreach and client delivery, Tanzanite Studio is positioned to grow from a university project into a sustainable creative studio.

---

*Tanzanite Studio — AI Video Production for Food Brands*
*Founded at FAST-NUCES Islamabad, November 2026*
*Muhammad Noor · Saif Shahzad · Shahoud*
