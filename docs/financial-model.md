# Business Model & Financial Analysis — Tanzanite Studio

## 1. Revenue Model

Tanzanite generates revenue through a tiered service model:

| Stream | Price (PKR) | Type |
|--------|-------------|------|
| Trial Reel | 4,000 | One-time |
| Founding Pilot | 12,000 | One-time (credits to retainer) |
| Ad Creative Set | 15,000 | One-time |
| E-Com Product Pack | 10,000 | One-time |
| Menu & Offer Motion | 6,000 | One-time |
| Starter Monthly | 35,000/mo | Recurring |
| Growth Monthly | 60,000/mo | Recurring |
| Agency White-Label | 3,500/vid | Per-unit |

**Primary revenue driver:** One-time packages (Trial + Pilot) for acquisition, converting to monthly retainers for sustainable revenue.

---

## 2. Cost Structure

### Fixed Costs (Monthly)
| Item | Cost (PKR) | Notes |
|------|-----------|-------|
| GPU compute (RTX Pro 6000 access) | 15,000 | Cloud/shared access |
| Domain & hosting | 1,000 | GitHub Pages (free) + domain |
| AI tool subscriptions (Kling, Runway credits) | 5,000 | As needed |
| Instagram/WhatsApp business | 0 | Free tier |
| **Total Fixed** | **21,000** | |

### Variable Costs (Per Reel)
| Item | Cost (PKR) | Notes |
|------|-----------|-------|
| GPU compute per reel | 200 | Wan 2.2 inference |
| Kokoro voiceover generation | 50 | Negligible compute |
| Human time (1.5 hrs @ PKR 500/hr) | 750 | Assembly, QA, delivery |
| Stock music/SFX | 100 | Licensed library |
| **Total Variable per Reel** | **~1,100** | |

### Unit Economics
| Metric | Value |
|--------|-------|
| Trial Reel revenue | PKR 4,000 |
| Variable cost per reel | PKR 1,100 |
| **Contribution margin** | **PKR 2,900 (72.5%)** |
| Founding Pilot revenue | PKR 12,000 (3 reels + 3 statics) |
| Variable cost (3 reels) | PKR 3,300 |
| **Pilot contribution margin** | **PKR 8,700 (72.5%)** |

---

## 3. Break-Even Analysis

**Monthly break-even (covering fixed costs):**

Break-even = Fixed Costs / Contribution Margin per Reel
= PKR 21,000 / PKR 2,900
= **~7.2 Trial Reels per month**

Or equivalently: **2 Founding Pilots per month** (PKR 8,700 × 2 = PKR 17,400) + 1 Trial Reel covers fixed costs.

With a Starter Monthly retainer (PKR 35,000): a single retainer client covers all fixed costs and generates PKR 14,000+ monthly profit after variable costs for 8 reels.

---

## 4. Customer Acquisition Cost (CAC) & Lifetime Value (LTV)

### CAC Estimate
| Channel | Cost | Expected Conversions | CAC |
|---------|------|---------------------|-----|
| WhatsApp cold DM | PKR 0 (time only) | 1 per 20 DMs | ~PKR 0 cash |
| Instagram portfolio posts | PKR 0 (organic) | 1 per 50 views | ~PKR 0 cash |
| Free 10s concept | PKR 200 (compute) | 1 per 3 samples | ~PKR 600 |
| **Blended CAC** | | | **~PKR 600** |

Our CAC is extremely low because we use organic channels (WhatsApp, Instagram) and the free sample doubles as both marketing and qualification.

### LTV Estimate
- **Trial-only customer:** PKR 4,000 (one-time)
- **Trial → Pilot conversion (est. 40%):** PKR 4,000 + PKR 12,000 = PKR 16,000
- **Pilot → Retainer conversion (est. 20%):** PKR 16,000 + (PKR 35,000 × 3 months avg) = PKR 121,000
- **Blended LTV:** PKR 4,000 × 0.6 + PKR 16,000 × 0.2 + PKR 121,000 × 0.2 = **PKR 29,800**

**LTV/CAC ratio:** PKR 29,800 / PKR 600 = **~50x** (healthy; >3x is considered good)

---

## 5. Three-Month Revenue Projection

### Month 1 — Launch & First Sales
| Source | Quantity | Revenue (PKR) |
|--------|----------|---------------|
| Trial Reels | 5 | 20,000 |
| Founding Pilot | 1 | 12,000 |
| **Total Revenue** | | **32,000** |
| Total Costs (fixed + variable) | | 27,500 |
| **Net Profit** | | **4,500** |

### Month 2 — Growth & Retainer Conversion
| Source | Quantity | Revenue (PKR) |
|--------|----------|---------------|
| Trial Reels | 8 | 32,000 |
| Founding Pilot | 2 | 24,000 |
| Starter Retainer | 1 | 35,000 |
| Ad Creative Set | 1 | 15,000 |
| **Total Revenue** | | **106,000** |
| Total Costs | | 42,200 |
| **Net Profit** | | **63,800** |

### Month 3 — Scaling
| Source | Quantity | Revenue (PKR) |
|--------|----------|---------------|
| Trial Reels | 10 | 40,000 |
| Founding Pilot | 3 | 36,000 |
| Starter Retainer | 2 | 70,000 |
| Growth Retainer | 1 | 60,000 |
| Ad Creative Sets | 2 | 30,000 |
| Agency White-Label | 5 | 17,500 |
| **Total Revenue** | | **253,500** |
| Total Costs | | 61,500 |
| **Net Profit** | | **192,000** |

### Summary
| Month | Revenue | Costs | Profit | Cumulative |
|-------|---------|-------|--------|-----------|
| 1 | 32,000 | 27,500 | 4,500 | 4,500 |
| 2 | 106,000 | 42,200 | 63,800 | 68,300 |
| 3 | 253,500 | 61,500 | 192,000 | 260,300 |

---

## 6. Business Model Canvas

| Block | Description |
|-------|-------------|
| **Value Proposition** | Professional AI video ads for food/bev Instagram sellers — 48h delivery, real packaging, no photo shoot needed |
| **Customer Segments** | Pakistani food/beverage Instagram sellers (500-10K followers), D2C brands, cafés |
| **Channels** | WhatsApp DM, Instagram portfolio, website (shahoud867.github.io/tanzanite), Fiverr |
| **Revenue Streams** | Trial reels, pilot packages, monthly retainers, white-label |
| **Key Resources** | AI pipeline (Wan 2.2, Kokoro, BiRefNet), GPU compute, prompt library, brand kits |
| **Key Activities** | Content production, client acquisition, pipeline optimization |
| **Key Partners** | GPU cloud providers, stock music libraries, Instagram platform |
| **Cost Structure** | GPU compute, AI subscriptions, founder time |
| **Customer Relationships** | WhatsApp-first communication, dedicated brand kits for retainer clients, monthly reports |
