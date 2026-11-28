"""
Stage 1 — Intake & Claim Verification Processor
Owner: Noor Ul Haq (CTO) & Shahoud Shahid (CEO)

Implements Handbook Section 7 & Part 2 Section 4 Stage 1:
- Validates >= 3 product photos (or explicit public-page permission)
- Requires written approval of product claims (halal, prices, ingredients)
- Creates structured job folder (`jobs/<job_id>/`) + `job.json` + licence audit file
"""

from __future__ import annotations
import json
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from pydantic import BaseModel, Field, field_validator

ROOT = Path(__file__).resolve().parent.parent
JOBS_DIR = ROOT / "jobs"
BRAND_KITS_PATH = ROOT / "pipeline" / "config" / "brand_kits.json"
LICENCE_PATH = ROOT / "pipeline" / "config" / "licence_registry.json"


class ClientBrief(BaseModel):
    business_name: str = Field(..., min_length=2)
    instagram_or_web: str = Field(default="")
    whatsapp_number: str = Field(..., min_length=7)
    product_name: str = Field(..., min_length=2)
    photo_paths: list[str] = Field(default_factory=list)
    public_page_permission: bool = Field(default=False)
    price_and_offer: str = Field(..., min_length=2)
    main_goal: str = Field(default="orders")  # orders | new_item | deal | brand_image
    offer_package: str = Field(default="Trial Reel")
    language: str = Field(default="roman_urdu")  # urdu | roman_urdu | english
    voice_preference: str = Field(default="female")  # male | female | text_only
    style_preset: str = Field(default="warm_bakery")  # warm_bakery | desi_rustic | winter_cinematic
    reference_links: list[str] = Field(default_factory=list)
    forbidden_words: list[str] = Field(default_factory=list)
    approved_claims: list[str] = Field(default_factory=list)
    claims_confirmed: bool = Field(..., description="Client checkbox confirming all claims/prices are true")
    brand_kit_id: str | None = Field(default=None)
    label_path: str | None = Field(default=None)
    is_sample_brand: bool = Field(default=False)

    @field_validator("claims_confirmed")
    @classmethod
    def must_confirm_claims(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Job rejected: Written confirmation of product claims, prices, and halal status is mandatory.")
        return v


def create_job_from_brief(brief_data: dict[str, Any], job_id: str | None = None) -> dict[str, Any]:
    brief = ClientBrief(**brief_data)
    if len(brief.photo_paths) < 3 and not brief.public_page_permission:
        raise ValueError(
            f"Job rejected: At least 3 product photos are required (got {len(brief.photo_paths)}), "
            "unless explicit written permission to use public page photos is checked."
        )

    jid = job_id or f"job_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    job_dir = JOBS_DIR / jid
    for sub in ("input_photos", "cutouts", "keyframes", "takes", "audio", "renders", "static_ads", "provenance"):
        (job_dir / sub).mkdir(parents=True, exist_ok=True)

    copied_photos: list[str] = []
    for idx, src in enumerate(brief.photo_paths):
        p = Path(src)
        if p.exists():
            dst = job_dir / "input_photos" / f"photo_{idx+1}{p.suffix.lower()}"
            shutil.copy2(p, dst)
            copied_photos.append(str(dst))

    brand_kits = json.loads(BRAND_KITS_PATH.read_text(encoding="utf-8")).get("brand_kits", {})
    brand_kit = brand_kits.get(brief.brand_kit_id or "", {
        "brand_name": brief.business_name,
        "is_sample_brand": brief.is_sample_brand,
        "style_preset": brief.style_preset,
        "palette": {
            "primary": "#4F39F6",
            "secondary": "#EAB308",
            "background": "#14131A",
            "text_light": "#FFFFFF",
            "accent": "#FACC15",
        },
        "offer": {
            "product": brief.product_name,
            "price_text": brief.price_and_offer,
            "cta": f"WhatsApp {brief.whatsapp_number}",
            "contact": brief.instagram_or_web or brief.whatsapp_number,
        },
        "approved_claims": brief.approved_claims,
    })

    job_payload = {
        "job_id": jid,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "intake_complete",
        "human_gates": {
            "G1_concept_approved": False,
            "G2_qa_signed_off": False,
            "G3_client_approved": False,
        },
        "brief": brief.model_dump(),
        "local_photos": copied_photos,
        "brand_kit": brand_kit,
        "human_minutes_logged": 2.0,
    }

    job_file = job_dir / "job.json"
    job_file.write_text(json.dumps(job_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    # Copy commercial licence registry snapshot into job folder (Handbook Section 4 & 7 rule)
    if LICENCE_PATH.exists():
        shutil.copy2(LICENCE_PATH, job_dir / "provenance" / "commercial_licences.json")

    return job_payload
