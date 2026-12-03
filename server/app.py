"""
Tanzanite Studio — Production Backend API & Founders Operations Server (`server/app.py`)
Owners: Noor Ul Haq (CTO), Shahoud Shahid (CEO), Saif Shahzad (Production Lead)

Zero-cost FastAPI + SQLite + Static Asset Server providing:
1. Public Website hosting (`/`, `/ops`, `/assets/...`)
2. `POST /api/free-idea` — Real photo upload + lead capture for "Get a Free 10-Second Idea" CTA,
   auto-inserting into SQLite CRM + CSV mirror, with optional instant 720p preview generation!
3. `POST /api/client-brief` — Full T9 Client Onboarding Brief intake (validates claims & photos, creates `jobs/` folder)
4. `GET /api/ops/dashboard` — Live CRM Leads, Production Tracker, Money Ledger, Scorecard KPIs & 9pm Decision Rules
5. `POST /api/ops/leads` & `PATCH /api/ops/leads/{id}` — Full CRM pipeline management
6. `POST /api/ops/proposal` — Instant T7 1-Page Proposal Markdown/HTML generator
7. `POST /api/ops/invoice` — Instant T12 Numbered Invoice generator (50/50 split & upfront tracking)
8. `POST /api/ops/preview` — Trigger Personal 720p Prospect Preview generator from uploaded photo
"""

from __future__ import annotations
import csv
import json
import os
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DB_PATH = ROOT / "ops" / "tanzanite_ops.db"
CSV_LEADS = ROOT / "ops" / "csv" / "leads_crm.csv"
UPLOADS_DIR = ROOT / "uploads"
WEBSITE_DIR = ROOT / "website"
MAX_UPLOAD_BYTES = 15 * 1024 * 1024
ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}

app = FastAPI(
    title="Tanzanite Studio API & Operations Hub",
    version="4.0.0",
    description="Backend infrastructure for Tanzanite Studio (AI Video & Ad Creatives for Food & D2C Brands).",
)

_raw_origins = os.getenv("TANZANITE_ALLOWED_ORIGINS", "*").strip()
_allowed_origins = ["*"] if _raw_origins == "*" else [o.strip() for o in _raw_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next: Any) -> Any:
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    return response


def get_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            business TEXT NOT NULL,
            segment_group TEXT DEFAULT 'Inbound Website',
            city TEXT DEFAULT 'Pakistan',
            contact TEXT DEFAULT '',
            score INTEGER DEFAULT 4,
            priority TEXT DEFAULT 'A',
            note TEXT DEFAULT '',
            channel TEXT DEFAULT 'Website Form',
            owner TEXT DEFAULT 'Shahoud',
            preview_sent TEXT DEFAULT 'N',
            date_contacted TEXT DEFAULT '',
            stage TEXT DEFAULT 'New',
            next_step TEXT DEFAULT 'Send 10s Preview on WhatsApp',
            value_pkr INTEGER DEFAULT 4000,
            photo_path TEXT DEFAULT '',
            language TEXT DEFAULT 'roman_urdu',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_no TEXT UNIQUE NOT NULL,
            business TEXT NOT NULL,
            offer TEXT NOT NULL,
            amount_pkr INTEGER NOT NULL,
            upfront_pkr INTEGER NOT NULL,
            balance_pkr INTEGER NOT NULL,
            status TEXT DEFAULT 'Pending Upfront',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Seed from CSV if empty
    cur.execute("SELECT COUNT(*) AS cnt FROM leads")
    if cur.fetchone()["cnt"] == 0 and CSV_LEADS.exists():
        with CSV_LEADS.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                cur.execute(
                    """INSERT INTO leads (business, segment_group, city, contact, score, priority, note, channel, owner, preview_sent, date_contacted, stage, next_step, value_pkr)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        r["Business"], r["Group (1-6)"], r["City"], r["Instagram/Contact"],
                        int(r["Score (0-5)"] or 4), r["Priority (A/B/C)"], r["Note (Specific Post / Hook)"],
                        r["Channel"], r["Owner"], r["Preview Sent (Y/N)"], r["Date Contacted"],
                        r["Stage"], r["Next Step"], int(r["Value (PKR)"] or 4000),
                    ),
                )
    conn.commit()
    conn.close()


init_db()


@app.get("/api/health")
def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "studio": "Tanzanite Studio",
        "handle": "@tanzanitestudio.pk",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/api/free-idea")
async def submit_free_idea(
    name: str = Form(...),
    business: str = Form(...),
    instagram_or_web: str = Form(""),
    whatsapp: str = Form(...),
    language: str = Form("roman_urdu"),
    product_note: str = Form(""),
    generate_preview_now: bool = Form(False),
    photo: UploadFile | None = File(None),
) -> dict[str, Any]:
    """Handle 'Send one photo. Get a free 10-second idea today.' form from the website."""
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    saved_photo = ""
    if photo and photo.filename:
        ext = Path(photo.filename).suffix.lower() or ".jpg"
        if ext not in (".jpg", ".jpeg", ".png", ".webp"):
            ext = ".jpg"
        fname = f"idea_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}{ext}"
        dest = UPLOADS_DIR / fname
        content = await photo.read()
        if len(content) > 15 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image file must be under 15 MB.")
        dest.write_bytes(content)
        saved_photo = str(dest)

    conn = get_db()
    cur = conn.cursor()
    note = f"Inbound Free 10s Idea from {name}. {product_note}".strip()
    cur.execute(
        """INSERT INTO leads (business, segment_group, city, contact, score, priority, note, channel, owner, preview_sent, date_contacted, stage, next_step, value_pkr, photo_path, language)
           VALUES (?, 'Inbound - Website', 'Pakistan', ?, 5, 'A', ?, 'Website Free Idea Form', 'Shahoud', 'N', ?, 'Replied', 'Generate & WhatsApp 10s Preview within 30m', 4000, ?, ?)""",
        (
            business,
            f"{whatsapp} | {instagram_or_web}".strip(" |"),
            note,
            datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            saved_photo,
            language,
        ),
    )
    lead_id = cur.lastrowid
    conn.commit()
    conn.close()

    preview_url = None
    if generate_preview_now and saved_photo:
        try:
            from pipeline.preview_generator import generate_personal_preview
            out_name = f"preview_lead_{lead_id}_720p.mp4"
            res = generate_personal_preview(
                product_image_path=saved_photo,
                business_name=business,
                product_name=product_note or "Signature Special",
                language=language,
                out_filename=out_name,
            )
            # Expose in website previews folder for founder review
            web_prev = WEBSITE_DIR / "assets" / "videos" / out_name
            web_prev.parent.mkdir(parents=True, exist_ok=True)
            Path(web_prev).write_bytes(Path(res["preview_video"]).read_bytes())
            preview_url = f"/assets/videos/{out_name}"
        except Exception:
            preview_url = None

    wa_msg = f"Assalam o Alaikum Tanzanite Studio! I just submitted my photo for {business} ({language}) — excited to see the 10-second Reel idea!"
    return {
        "ok": True,
        "lead_id": lead_id,
        "message": f"Received! Tanzanite Studio has your brief for {business}. Your custom 10-second concept will arrive on WhatsApp ({whatsapp}).",
        "photo_received": bool(saved_photo),
        "preview_url": preview_url,
        "whatsapp_prefill": wa_msg,
    }


@app.post("/api/client-brief")
async def submit_client_brief(
    business_name: str = Form(...),
    instagram_or_web: str = Form(""),
    whatsapp_number: str = Form(...),
    product_name: str = Form(...),
    price_and_offer: str = Form(...),
    main_goal: str = Form("orders"),
    offer_package: str = Form("Trial Reel"),
    language: str = Form("roman_urdu"),
    voice_preference: str = Form("female"),
    forbidden_words: str = Form(""),
    claims_confirmed: bool = Form(...),
    public_page_permission: bool = Form(False),
    photos: list[UploadFile] = File(default=[]),
) -> dict[str, Any]:
    """Stage 1 T9 Client Onboarding Form -> validates claims & creates pipeline job folder."""
    from pipeline.intake import create_job_from_brief

import utils.transport
import utils.session
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    saved_paths: list[str] = []
    for up in photos:
        if up and up.filename:
            ext = Path(up.filename).suffix.lower() or ".jpg"
            if ext not in ALLOWED_IMAGE_EXTS:
                raise HTTPException(status_code=400, detail=f"Unsupported file type '{ext}'. Upload JPG, PNG, or WEBP.")
            data = await up.read()
            if len(data) > MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=400, detail="Each uploaded image must be under 15 MB.")
            dest = UPLOADS_DIR / f"brief_{uuid.uuid4().hex[:8]}{ext}"
            dest.write_bytes(data)
            saved_paths.append(str(dest))

    try:
        job = create_job_from_brief({
            "business_name": business_name,
            "instagram_or_web": instagram_or_web,
            "whatsapp_number": whatsapp_number,
            "product_name": product_name,
            "photo_paths": saved_paths,
            "public_page_permission": public_page_permission,
            "price_and_offer": price_and_offer,
            "main_goal": main_goal,
            "offer_package": offer_package,
            "language": language,
            "voice_preference": voice_preference,
            "forbidden_words": [w.strip() for w in forbidden_words.split(",") if w.strip()],
            "claims_confirmed": claims_confirmed,
        })
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {"ok": True, "job_id": job["job_id"], "status": job["status"]}


class LeadStageUpdate(BaseModel):
    stage: str | None = None
    preview_sent: str | None = None
    next_step: str | None = None
    value_pkr: int | None = None
    note: str | None = None


@app.get("/api/ops/dashboard")
def get_ops_dashboard() -> dict[str, Any]:
    conn = get_db()
    leads = [dict(r) for r in conn.execute("SELECT * FROM leads ORDER BY priority ASC, score DESC, id DESC").fetchall()]
    invoices = [dict(r) for r in conn.execute("SELECT * FROM invoices ORDER BY id DESC").fetchall()]
    conn.close()

    total_leads = len(leads)
    contacted = sum(1 for l in leads if l["stage"] != "New")
    previews = sum(1 for l in leads if l["preview_sent"] == "Y")
    replied = sum(1 for l in leads if l["stage"] in ("Replied", "Positive", "Meeting", "Proposal", "Won", "Paid"))
    meetings = sum(1 for l in leads if l["stage"] in ("Meeting", "Proposal", "Won", "Paid"))
    proposals = sum(1 for l in leads if l["stage"] in ("Proposal", "Won", "Paid"))
    paid_deals = sum(1 for l in leads if l["stage"] == "Paid")
    pipeline_pkr = sum(int(l["value_pkr"] or 0) for l in leads)
    reply_rate = round((replied / contacted) * 100, 1) if contacted > 0 else 0.0

    # Automated Section 13 9pm Call Decision Rules
    alerts: list[str] = []
    if contacted >= 50 and reply_rate < 5.0:
        alerts.append("RULE TRIGGERED (<5% replies after 50 contacts): Change opening line and attach personal 720p previews to ALL prospects.")
    if replied >= 10 and meetings == 0:
        alerts.append("RULE TRIGGERED (10+ replies, 0 calls): Lower friction — offer 'Send 1 photo, get a free 10s idea in 2 hours'.")
    if meetings >= 5 and paid_deals == 0:
        alerts.append("RULE TRIGGERED (5+ calls, 0 deals): Add written 'If it doesn't beat your last post, next Reel is free' guarantee.")
    if not alerts:
        alerts.append("Pipeline healthy: Prioritize Priority-A hubs (Feeka, Baked, Macs & Co.) and send 50 DMs/day with personal previews.")

    # Inspect rendered portfolio jobs
    portfolio_manifest = {}
    mf_path = WEBSITE_DIR / "assets" / "portfolio_manifest.json"
    if mf_path.exists():
        portfolio_manifest = json.loads(mf_path.read_text(encoding="utf-8"))

    return {
        "kpis": {
            "total_prospects": total_leads,
            "contacted": contacted,
            "previews_ready_or_sent": previews,
            "replies": replied,
            "reply_rate_pct": reply_rate,
            "meetings": meetings,
            "proposals": proposals,
            "paid_deals": paid_deals,
            "pipeline_value_pkr": pipeline_pkr,
        },
        "decision_alerts": alerts,
        "leads": leads,
        "invoices": invoices,
        "portfolio": portfolio_manifest,
    }


@app.patch("/api/ops/leads/{lead_id}")
def update_lead(lead_id: int, payload: LeadStageUpdate) -> dict[str, Any]:
    conn = get_db()
    cur = conn.cursor()
    fields = []
    vals: list[Any] = []
    for k, v in payload.model_dump(exclude_none=True).items():
        fields.append(f"{k} = ?")
        vals.append(v)
    if fields:
        if payload.stage and payload.stage != "New":
            fields.append("date_contacted = COALESCE(NULLIF(date_contacted, ''), ?)")
            vals.append(datetime.now(timezone.utc).strftime("%Y-%m-%d"))
        vals.append(lead_id)
        cur.execute(f"UPDATE leads SET {', '.join(fields)} WHERE id = ?", vals)
        conn.commit()
    conn.close()
    return {"ok": True, "lead_id": lead_id}


class ProposalReq(BaseModel):
    business: str
    goal: str = "More WhatsApp & Instagram orders for winter menu items"
    offer_name: str = "Founding Pilot (3 AI Reels + 3 Static Ad Images)"
    price_pkr: int = 12000
    turnaround_h: int = 72
    language: str = "Urdu / Roman Urdu"


@app.post("/api/ops/proposal")
def generate_proposal(req: ProposalReq) -> dict[str, str]:
    upfront = req.price_pkr if req.price_pkr <= 6000 else req.price_pkr // 2
    balance = req.price_pkr - upfront
    pay_terms = "100% upfront" if balance == 0 else f"50% upfront (PKR {upfront:,}), 50% before final HD files (PKR {balance:,})"
    credit_remaining = max(0, 35000 - req.price_pkr)
    today = datetime.now(timezone.utc).strftime("%d %b %Y")
    text = f"""TANZANITE STUDIO — Proposal for {req.business}          Date: {today}

Goal: {req.goal}
What we deliver: {req.offer_name} — vertical 1080x1920 videos (10-20s), burned safe-zone captions, licensed music, {req.language} AI voiceover, and your REAL product & label locked in the final shot.
Timeline: First watermarked draft within {req.turnaround_h} hours of receiving photos and upfront payment.
Revisions: 1 round per video included (extra rounds: PKR 1,000).
You provide: 3-6 existing product photos, logo, exact prices/offer, and written confirmation of product claims.
Price: PKR {req.price_pkr:,} — {pay_terms}.
Optional next step: Starter Monthly (8 Reels/month, PKR 35,000) — your PKR {req.price_pkr:,} fee credits toward Month 1 (pay just PKR {credit_remaining:,}).
Accept: Reply "Approved" on WhatsApp and share the upfront transfer screenshot."""
    return {"proposal_text": text}


class InvoiceReq(BaseModel):
    business: str
    offer_name: str = "Founding Pilot — 3 AI Videos + 3 Static Ads"
    amount_pkr: int = 12000


@app.post("/api/ops/invoice")
def create_invoice(req: InvoiceReq) -> dict[str, Any]:
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS cnt FROM invoices")
    nxt = cur.fetchone()["cnt"] + 1
    inv_no = f"TS-{nxt:04d}"
    upfront = req.amount_pkr if req.amount_pkr <= 6000 else req.amount_pkr // 2
    balance = req.amount_pkr - upfront
    cur.execute(
        "INSERT INTO invoices (invoice_no, business, offer, amount_pkr, upfront_pkr, balance_pkr) VALUES (?, ?, ?, ?, ?, ?)",
        (inv_no, req.business, req.offer_name, req.amount_pkr, upfront, balance),
    )
    conn.commit()
    conn.close()
    today = datetime.now(timezone.utc).strftime("%d %b %Y")
    text = f"""INVOICE #{inv_no}                         Date: {today}
From: Tanzanite Studio | +92 330 3077077 | tanzanitestudio.pk@gmail.com | @tanzanitestudio.pk
To: {req.business}

Item: {req.offer_name} (Qty: 1) — PKR {req.amount_pkr:,}
Upfront Due to Start: PKR {upfront:,}
Balance Due Before Final HD Delivery: PKR {balance:,}
Payment Methods: Raast / Bank Transfer / Easypaisa / JazzCash
Thank you for partnering with Tanzanite Studio!"""
    return {"invoice_no": inv_no, "invoice_text": text, "upfront_pkr": upfront, "balance_pkr": balance}


# Serve Website Routes
@app.get("/robots.txt")
def robots_txt() -> Any:
    p = WEBSITE_DIR / "robots.txt"
    if p.exists():
        return FileResponse(p, media_type="text/plain")
    raise HTTPException(status_code=404, detail="robots.txt not found")


@app.get("/sitemap.xml")
def sitemap_xml() -> Any:
    p = WEBSITE_DIR / "sitemap.xml"
    if p.exists():
        return FileResponse(p, media_type="application/xml")
    raise HTTPException(status_code=404, detail="sitemap.xml not found")


@app.get("/ops", response_class=HTMLResponse)
def ops_page() -> Any:
    ops_html = WEBSITE_DIR / "ops.html"
    if ops_html.exists():
        return FileResponse(ops_html)
    return HTMLResponse("<h1>Ops Dashboard loading...</h1>")


@app.get("/", response_class=HTMLResponse)
def home_page() -> Any:
    idx = WEBSITE_DIR / "index.html"
    if idx.exists():
        return FileResponse(idx)
    return HTMLResponse("<h1>Tanzanite Studio</h1>")


if WEBSITE_DIR.exists():
    app.mount("/", StaticFiles(directory=str(WEBSITE_DIR), html=True), name="website")
