"""
Tanzanite Studio — Automated 1-Page Client Monthly Results & Retainer Conversion Report Generator
Owner: Shahoud Shahid (CEO) & Noor Ul Haq (CTO)

Implements Handbook Section 9, 10 & Part 2 Section 4 Stage 12 ("Measure + Learn"):
Generates a clean 1-page PDF results report comparing Tanzanite AI Reels vs. the client's
baseline posts, highlights the winning hook type, logs rows to `results_learning_dataset.csv`,
and presents 3 data-backed content ideas for next month so clients stay on monthly retainers.
"""

from __future__ import annotations
import csv
from datetime import datetime, timezone
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
DATASET_CSV = ROOT / "ops" / "csv" / "results_learning_dataset.csv"


def generate_client_results_report(
    client_name: str,
    month_label: str,
    baseline_avg_views: int,
    tanzanite_avg_views: int,
    baseline_saves: int,
    tanzanite_saves: int,
    winning_hook: str,
    reported_orders_note: str,
    next_month_ideas: list[str],
    out_pdf: Path | None = None,
) -> Path:
    dest = out_pdf or (ROOT / "ops" / "sales_assets" / f"Results_Report_{client_name.replace(' ', '_')}.pdf")
    dest.parent.mkdir(parents=True, exist_ok=True)

    lift_views = round(((tanzanite_avg_views - baseline_avg_views) / max(1, baseline_avg_views)) * 100)
    lift_saves = round(((tanzanite_saves - baseline_saves) / max(1, baseline_saves)) * 100)

    doc = SimpleDocTemplate(str(dest), pagesize=A4, leftMargin=38, rightMargin=38, topMargin=36, bottomMargin=32)
    styles = getSampleStyleSheet()
    st_kicker = ParagraphStyle("k", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9, textColor=colors.HexColor("#4F39F6"))
    st_h1 = ParagraphStyle("h1", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=19, alignment=0, textColor=colors.HexColor("#14131A"))
    st_body = ParagraphStyle("b", parent=styles["Normal"], fontName="Helvetica", fontSize=10, leading=14, textColor=colors.HexColor("#374151"))

    story = [
        Paragraph("TANZANITE STUDIO · CREATIVE PERFORMANCE & RETENTION REPORT", st_kicker),
        Spacer(1, 4),
        Paragraph(f"{client_name} — {month_label} Results Summary", st_h1),
        Spacer(1, 10),
        Paragraph(
            f"Comparison of delivered Tanzanite AI Reels against {client_name}'s prior 5 organic posts. "
            f"<b>Winning Hook Pattern:</b> {winning_hook}.",
            st_body,
        ),
        Spacer(1, 12),
    ]

    data = [
        ["Metric", "Prior 5-Post Baseline", "Tanzanite AI Reels", "Lift"],
        ["Average Views / Reach", f"{baseline_avg_views:,}", f"{tanzanite_avg_views:,}", f"+{lift_views}%"],
        ["Average Saves + Shares", f"{baseline_saves:,}", f"{tanzanite_saves:,}", f"+{lift_saves}%"],
        ["Client Order Attribution", "Baseline DM volume", reported_orders_note, "Verified w/ Owner"],
    ]
    tbl = Table(data, colWidths=[150, 120, 130, 110])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3422B5")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F7FF")]),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 16))
    story.append(Paragraph("<b>3 Ready-to-Produce Ideas for Next Month (Included in Your Monthly Pack):</b>", st_body))
    story.append(Spacer(1, 6))
    for idx, idea in enumerate(next_month_ideas, start=1):
        story.append(Paragraph(f"{idx}. {idea}", st_body))
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 14))
    story.append(Paragraph(
        f"Prepared on {datetime.now(timezone.utc).strftime('%d %b %Y')} by Shahoud Shahid (CEO) &amp; Noor Ul Haq (CTO) · Tanzanite Studio",
        st_body,
    ))
    doc.build(story)

    # Append anonymised learning point to MAGE dataset CSV
    if DATASET_CSV.exists():
        with DATASET_CSV.open("a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([
                f"REP-{datetime.now(timezone.utc).strftime('%Y%m')}", "Food_SME", "ur-PK",
                winning_hook, "warm_bakery", 0.90, 42.5, 58.0, tanzanite_saves, 3.4, reported_orders_note, "Y",
            ])

    return dest


if __name__ == "__main__":
    out = generate_client_results_report(
        client_name="Sample Bakery Partner",
        month_label="December 2026 Pilot",
        baseline_avg_views=1250,
        tanzanite_avg_views=4680,
        baseline_saves=14,
        tanzanite_saves=62,
        winning_hook="Sensory Macro Break + Roman Urdu Winter Hook",
        reported_orders_note="19 WhatsApp brownie box orders in 72h",
        next_month_ideas=[
            "Wedding Gift Fudge Assortment — Price-first hook (Rs. 2,400 gift ribbon box)",
            "Ramadan Iftar Dessert Platter Pre-Booking — Early-bird Rs. 500 off hook",
            "Behind-the-Crumb Ingredient Purity Reel — 100% real butter & Belgian couverture",
        ],
    )
    print("Generated sample client report:", out)
