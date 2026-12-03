# Tanzanite Studio — Speaking Script (10-12 min)

**Speakers:** Shahoud Shahid & Muhammad Noor
**Split:** Shahoud handles business/strategy/clients, Noor handles tech/marketing/data

---

## SHAHOUD — Opening & Business Concept (~2 min)

> Assalam o Alaikum everyone. We are Tanzanite Studio — an AI-powered video production studio for Pakistani food sellers on Instagram.
>
> Here's the problem. Pakistan has over 400,000 food-related Instagram business accounts — home bakers, achar brands, chai cafés, mithai shops. Their revenue directly depends on content quality. A well-shot Reel drives 3 to 5 times more engagement than a raw phone photo.
>
> But these sellers are stuck. Hiring a video agency costs 15 to 50 thousand rupees per shoot, needs a physical visit, and takes 1-2 weeks. Freelancers on Fiverr are inconsistent and miss local cultural nuance. And DIY tools like Canva look amateur.
>
> So what do we do? The client sends us 3 to 6 product photos on WhatsApp. Our AI pipeline generates cinematic video clips, adds Urdu or English voiceover, and locks in the real product packaging — no mockups, no photoshoots. A human creative director does the final assembly and QA. Delivered in 48 hours, starting at just PKR 4,000.
>
> Our TAM is PKR 4 billion — that's 400K food accounts spending an average of 10K a year on content. Our SAM is 600 million — filtering to active sellers in major cities with 500 to 50K followers. And our SOM for the first 3 months is PKR 1.8 million — about 120 clients with our current 3-person team.

---

## NOOR — Tech & Multi-Agent Pipeline (~1.5 min)

> Let me walk you through what happens under the hood — because our pipeline is itself a multi-agent system.
>
> We have 4 specialized AI models coordinating in a production pipeline. First, BiRefNet does background matting — it segments the product from the background, so the client's real packaging appears in every frame. No stock photos, no mockups.
>
> Second, Wan 2.2 14B — a 14-billion parameter model running on a Blackwell 96GB GPU — generates cinematic motion from the static product photo. This produces 10 to 20 second video clips.
>
> Third, Kokoro-82M synthesizes natural voiceover — in Urdu or English — from our script. And fourth, VBench does automated quality scoring. It gates the output — if quality doesn't pass threshold, the reel doesn't ship.
>
> No single model could do this alone. It's the coordination between them that produces studio-quality output. And the total compute cost per reel? About PKR 250. The rest of our PKR 1,100 variable cost is human assembly time.

---

## SHAHOUD — Business Model & Financials (~1.5 min)

> Our pricing is tiered. A single Trial Reel is PKR 4,000 — that's the entry point. The Founding Pilot is PKR 12,000 for 3 reels and 3 statics. And we upsell to monthly retainers — PKR 35 to 60 thousand per month.
>
> Unit economics: our variable cost per reel is PKR 1,100. That gives us a contribution margin of PKR 2,900 — which is 72.5%. Our break-even is just 7 reels per month to cover fixed costs of PKR 21,000.
>
> Customer acquisition cost is about PKR 600 — because we use organic channels. DMs are free, Instagram posts are free, and the free 10-second concept doubles as both marketing and lead qualification. Our estimated lifetime value per customer is PKR 29,800, giving us an LTV to CAC ratio of about 50 to 1.
>
> Month 1 projection: PKR 32K revenue, PKR 4.5K profit. By Month 3 we project PKR 196K revenue and PKR 130K profit. These are conservative — based on converting just 5 trial reels in Month 1.

---

## NOOR — Game Theory (~2 min)

> We applied 7 game-theoretic concepts — and I want to emphasize, these aren't just academic. Each one drove an actual business decision.
>
> First — Bertrand Competition. In a market of undifferentiated freelancers, everyone competes on price — classic race to the bottom. We escaped that equilibrium by differentiating on niche. We only do food. That means every pitch, every caption, every portfolio piece is more relevant than a generic "AI video for everyone."
>
> Second — Spence Signaling. Our free 10-second concept is a costly signal. Only a studio confident in its quality would give away work for free. This reduces information asymmetry — the client can see exactly what they'll get before paying anything.
>
> Third — Folk Theorem and Repeated Games. Our performance guarantee says "if your first reel doesn't outperform your last post, the next one is free." This is rational only because we expect repeated interactions — it signals long-term commitment, not a one-off transaction.
>
> Fourth — Anchoring. In every DM pitch, we lead with agency prices — 15 to 50 thousand rupees. That anchors the client's reference point high. When they see our PKR 4,000, it feels like a bargain rather than cheap.
>
> Fifth — Information Asymmetry. Food sellers can't evaluate AI video quality before purchase. The free concept resolves this — it shifts the information advantage to the buyer.
>
> Sixth — First-Mover Advantage. No one in Pakistan's food niche currently offers AI video production at this price. Early entry builds brand recognition and client relationships before competitors replicate.
>
> And seventh — Multi-Agent Systems. Our AI pipeline is literally a MAS — four specialized agents, each handling one production task, coordinated through a pipeline architecture.

---

## SHAHOUD — GTM Strategy & Marketing (~1.5 min)

> Let me walk you through what we actually did — not just planned, but executed.
>
> On November 29th we launched our Instagram page with 9 portfolio Reels and 1 teaser post, across 3 fictional brands we created: Crumbsmith for brownies, Jarful for achar, and Ember for chai. Each post had optimized captions with 5 hashtags.
>
> Then we executed a DM blitz — 29 personalized pitches across 2 rounds. Round 1 was 15 sellers in Islamabad and Rawalpindi. We found that about 47% of accounts in that first list were inactive or outdated, so we generated Round 2 — 14 fresh accounts in Lahore and Faisalabad.
>
> Every DM was customized to the seller's specific product. We referenced their brand, attached our Crumbsmith demo reel, and offered a free 10-second AI concept from one of their photos.
>
> We also deployed our website at shahoud867.github.io/tanzanite — let me show you.

*[OPEN WEBSITE LIVE]*

> Here you can see — hero section with our value proposition, the process explained step by step, transparent pricing for all our tiers, the full portfolio of 10 AI-generated reels, and a WhatsApp call-to-action button for instant contact. It's fully responsive — works on mobile and desktop.
>
> And we also produced a 2-minute advert video with female voiceover for social media promotion.

---

## NOOR — Traction & Customer Evidence (~1.5 min)

> Now the results. We operated through two channels — online and offline.
>
> Online: out of 29 DMs, our best lead was Milo's Bake Shop in Islamabad. They replied the same day — and unprompted, offered to send us brownie photos. They sent 6 product photos — Roasted Peanut Caramel and Coconut triple-layer brownies — and asked "do these work or should I send from some other angle?"
>
> We delivered a free 10-second concept reel crafted from their photos — studio lighting, editorial titles, luxury voiceover. Then we pitched our Founding Pilot package at PKR 12,000, or a single Trial Reel at PKR 4,000. That conversion is pending.
>
> Offline: Shahoud approached Castor directly — in person. They agreed to have Tanzanite manage their marketing reels on a commission-based model. That work is currently in progress.
>
> Instagram analytics — all organic, zero ad spend: 493 total views, 283 unique viewers, 18 profile visits, 3 bio link taps to our website. Our top reel — "Send us ONE photo, get a FREE 10-second concept" — hit 142 views and 110 unique viewers. The before/after comparison reel was second at 122 views.
>
> Here are the evidence screenshots — *[show DM conversation screenshots, Instagram insights dashboard]*.

---

## SHAHOUD — Challenges, Lessons & Future (~1.5 min)

> Let's be real about what was hard.
>
> Cold DM conversion is slow. Small sellers don't check their DMs every day. Many are skeptical of unsolicited offers. Our initial prospect list had 47% inactive accounts — we learned to verify before pitching.
>
> Instagram has a DM limitation — you can't attach video files to new contacts. Our workaround was sharing posted Reels through the paper plane icon.
>
> And the biggest challenge: doing everything in 4 weeks — building the product, the marketing materials, and acquiring customers simultaneously.
>
> What we learned: ship fast, iterate later. The free 10-second concept was our most powerful tool — when a seller sees their OWN product in an AI reel, that's more convincing than any pitch we could write. Niche beats general every time — focusing on food made us more relevant than any generic "AI video" service. And our AI cost structure at PKR 1,100 per reel is a moat — it lets us profitably serve a market segment that traditional agencies completely ignore.
>
> Going forward — we're completing the Castor deliverables, following up with Milo's and other leads, and building towards monthly retainers. We plan to expand to Lahore and Karachi, and eventually launch on Fiverr and Upwork for USD clients. The long-term vision is a self-service portal where clients upload photos and receive reels automatically.

---

## SHAHOUD — Close (~15 sec)

> Tanzanite Studio. One photo in, one Reel out. We're live at tanzanitestudio.pk on Instagram, and our website is at shahoud867.github.io/tanzanite. Thank you.

---

## Speaker Split Summary

| Section | Speaker | Time |
|---------|---------|------|
| Opening & Business Concept | Shahoud | ~2 min |
| Tech & Multi-Agent Pipeline | Noor | ~1.5 min |
| Business Model & Financials | Shahoud | ~1.5 min |
| Game Theory (7 concepts) | Noor | ~2 min |
| GTM, Marketing & Live Demo | Shahoud | ~1.5 min |
| Traction & Customer Evidence | Noor | ~1.5 min |
| Challenges, Lessons & Future | Shahoud | ~1.5 min |
| Close | Shahoud | ~15 sec |
| **Total** | | **~11.5 min** |

---

## Tips

- **Shahoud:** You handle client-facing stuff — you got Castor, you know the business model, you lead the demo. Own the story.
- **Noor:** You handle the technical depth — pipeline, game theory, data/analytics. You make it sound like real engineering, not just a wrapper.
- **Both:** When showing evidence, don't apologize for no revenue — say "we have an active client (Castor, commission-based) and a qualified lead in the pipeline." The PDF says no minimum target.
- **Live demo:** Have the website open in a browser tab BEFORE you present. Don't waste time typing the URL.
- **DM screenshots:** Have them ready in a folder or in the report PDF — flip to appendix when needed.
- **2-min video:** Decide beforehand if you're playing it during the presentation or submitting separately. If playing, cue it up before you start.
