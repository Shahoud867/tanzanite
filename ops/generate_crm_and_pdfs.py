"""
Tanzanite Studio — CRM Dashboard (.xlsx + .csv) & 1-Page PDF Price Sheets (PKR + USD) Generator
Owner: Noor Ul Haq (CTO) & Shahoud Shahid (CEO)

Generates:
1. `ops/Tanzanite_CRM_Dashboard.xlsx` — 5-tab Google Sheets-ready workbook with live Excel/Sheets formulas,
   dropdown stage validation, conditional styling, all 35 named prospects from Handbook Section 3,
   and automated 9pm Decision Rules scorecard.
2. `ops/csv/*.csv` — Clean CSV mirrors for scripts, SQLite seeding, and BigQuery sandbox upload.
3. `ops/sales_assets/Tanzanite_Studio_Price_Sheet_PKR.pdf` — 1-page Pakistan Offer Ladder PDF.
4. `ops/sales_assets/Tanzanite_Studio_Price_Sheet_USD.pdf` — 1-page International USD Offer Ladder PDF.
"""

from __future__ import annotations
import csv
import json
import shutil
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
OPS_DIR = ROOT / "ops"
CSV_DIR = OPS_DIR / "csv"
SALES_DIR = OPS_DIR / "sales_assets"
WEB_DOCS_DIR = ROOT / "website" / "assets" / "docs"

# All 35 verified prospects from Founders' Handbook Section 3 (Groups 1-6)
PROSPECTS = [
    # Group 1: Hubs (Partners that lead to 100+ vendors)
    (1, "Feeka (Ahmed Ikram)", "1 - Café Hub", "Islamabad", "@feeka.pk / Email", 5, "A", "Stocks ~400 products from 100+ women-led vendors; pitch Café Vendor Reel Program (PKR 3,000/vendor + free café Reel)", "DM + Email", "Shahoud", "Y", "New", "Send 2 samples + T5 hub pitch", 30000),
    (2, "Baked Islamabad (Sara Kaleem)", "1 - Café Hub", "Islamabad", "@baked.pk / Email", 5, "A", "100+ local home-baker vendors; offer online vendor upload form + free café Reel", "DM + Email", "Shahoud", "Y", "New", "Send T5 hub pitch Saturday", 30000),
    (3, "Coffeemistry", "1 - Café Hub", "Islamabad", "@coffeemistry.pk", 4, "B", "Carries local artisanal brands; pitch Vendor Reel Day online program", "DM + Email", "Shahoud", "N", "New", "Contact Sunday with sample", 15000),
    (4, "Macs & Co. — Maryam Malik (Cakenic)", "1 - Café Hub", "Islamabad", "@macsandco / IG", 5, "A", "Organised 300-person / 175-cake Cakenic meetup; offer 1 free bakery Reel to share founding offer with baker community", "Instagram DM", "Shahoud", "Y", "New", "DM today (Priority #1)", 24000),
    # Group 2: Islamabad Home Bakers & Home Kitchens
    (5, "Milo's Bakeshop (Maliha)", "2 - Home Baker", "Islamabad", "@milosbakeshop", 5, "A", "Cakenic prize winner; check latest cake photo -> send 10s private preview", "Instagram DM", "Shahoud", "Y", "New", "Send T2 + 720p preview", 12000),
    (6, "Midnight Bakes (Aminah)", "2 - Home Baker", "Islamabad", "@midnightbakes", 5, "A", "Cakenic first prize winner; winter dessert boxes perfect for 48h Reel", "Instagram DM", "Shahoud", "Y", "New", "Send T2 + 720p preview", 12000),
    (7, "accidental baker (Faria)", "2 - Home Baker", "Islamabad", "@accidentalbaker", 5, "A", "Cakenic prize winner; pitch Founding Pilot (3 videos + 3 statics PKR 12,000)", "Instagram DM", "Shahoud", "Y", "New", "Send T2 + 720p preview", 12000),
    (8, "Pink Ivy (Fareeha Hassan Shamsi)", "2 - Home Baker", "Islamabad (E-11)", "Instagram DM", 3, "B", "Dessert delivery in E-11; verify active post in last 14 days first", "Instagram DM", "Shahoud", "N", "New", "Verify active -> DM", 4000),
    (9, "Kublai's Kitchen", "2 - Home Baker", "Islamabad", "Instagram DM", 3, "C", "Home oriental bowls; verify active menu post before outreach", "Instagram DM", "Shahoud", "N", "New", "Verify active -> DM", 4000),
    (10, "Noor's Kitchen (Noorain Khalid)", "2 - Home Baker", "Islamabad", "Instagram DM", 3, "C", "Frozen snacks (perfect for Ramadan pre-book pack too); verify active", "Instagram DM", "Shahoud", "N", "New", "Verify active -> DM", 12000),
    # Group 3: Small Packaged Food Brands (Online)
    (11, "Farm Jars Co.", "3 - Packaged Brand", "Pakistan Online", "@farmjarsco", 5, "A", "Achar, chutney, chilli oil, nut butters, gift baskets; real label layer pitch!", "DM + Email", "Noor", "Y", "New", "Send T3 + jar label preview", 15000),
    (12, "The Soul Food Company", "3 - Packaged Brand", "Pakistan Online", "@soulfoodpk", 5, "A", "Nut butters, honey, oils, jams, teas; high repeat SKU potential", "DM + Email", "Noor", "Y", "New", "Send T3 + 10s preview", 15000),
    (13, "N'eco's Naturals", "3 - Packaged Brand", "Karachi", "@necosnaturals", 4, "B", "Oatmeal, quinoa, jam, honey; pitch Founding Pilot PKR 12,000", "Instagram DM", "Noor", "N", "New", "Send T3 Sunday", 12000),
    (14, "Lal's Chocolates", "3 - Packaged Brand", "Karachi / Lahore", "@lalschocolates", 4, "B", "Jam, chocolate spread, winter gift boxes; strong visual fit", "Instagram DM", "Noor", "N", "New", "Send T3 Sunday", 15000),
    (15, "Test Kitchen by Okra", "3 - Packaged Brand", "Karachi", "@testkitchenbyokra", 4, "B", "Artisanal bakes, preserves, chilli oil; aesthetic brand kit match", "Instagram DM", "Noor", "N", "New", "Send T3 Sunday", 15000),
    (16, "The Nani's Secret", "3 - Packaged Brand", "Pakistan Online", "DM + Email", 5, "B", "Pickles & chutneys; already invests in paid PR -> pitch Ad Creative Set PKR 15,000", "DM + Email", "Shahoud", "Y", "New", "Send Jarful sample + T3", 15000),
    (17, "Soghat e Khas", "3 - Packaged Brand", "Pakistan Online", "Instagram DM", 3, "C", "Desi chutneys online; pitch E-commerce Product Videos (5 clips PKR 10,000)", "Instagram DM", "Noor", "N", "New", "Contact Monday", 10000),
    # Group 4: Islamabad Cafés & Restaurants
    (18, "Shaghf Café (Rana Tauseef)", "4 - Café/Restaurant", "Islamabad", "Instagram DM", 4, "B", "UAE specialty café; pitch date-latte / saffron tres leches winter Reel", "DM + Call", "Shahoud", "N", "New", "Send Ember cinematic sample", 12000),
    (19, "Tea O'Clock (Imran Khan)", "4 - Café/Restaurant", "F-7 Jinnah Market, ISB", "Instagram DM", 4, "B", "Winter chai & snacks concept; show Ember & Elaichi 3-hook sample", "DM + Call", "Shahoud", "N", "New", "Send winter chai pitch", 6000),
    (20, "Chai Kada", "4 - Café/Restaurant", "Islamabad", "Instagram DM", 4, "B", "Truck-art chai café; pitch Menu & Offer Motion screen (PKR 6,000)", "Instagram DM", "Shahoud", "N", "New", "Send Piece #9 menu board", 6000),
    (21, "Sattar Buksh", "4 - Café/Restaurant", "F-7 Gol Market, ISB", "Instagram DM", 3, "B", "Iconic café; pitch seasonal deal motion Reels", "Instagram DM", "Shahoud", "N", "New", "DM Sunday", 12000),
    (22, "Chaaye Khana (Bahria Town)", "4 - Café/Restaurant", "Bahria Town, ISB", "Instagram DM", 3, "C", "Branch-specific winter nasta & chai promos", "Instagram DM", "Shahoud", "N", "New", "DM Monday", 12000),
    (23, "Ethiopian Café Islamabad", "4 - Café/Restaurant", "Islamabad / RWP", "Instagram DM", 4, "C", "Opened Sep 2026; pitch 'New Café Launch' 3-Reel Pilot", "Instagram DM", "Shahoud", "N", "New", "Find exact handle -> DM", 12000),
    # Group 5: Islamabad Agencies (White-label)
    (24, "Media Sniffers", "5 - Agency White-Label", "Islamabad", "Email + LinkedIn", 5, "A", "Lists F&B video production; pitch PKR 3,500 white-label 48h Reel ('pay only if used' test)", "Email", "Shahoud", "N", "New", "Send T5b + showreel link", 17500),
    (25, "PeakFocus", "5 - Agency White-Label", "Gulberg Greens, ISB", "Email + LinkedIn", 5, "A", "Active 2026 F&B growth-plan portfolio; strong white-label overflow partner", "Email", "Shahoud", "N", "New", "Send T5b + showreel link", 17500),
    (26, "Media Initiation", "5 - Agency White-Label", "Bahria Town Ph 8", "Email + LinkedIn", 4, "B", "Lists Food & Beverage clients; pitch PKR 3,000 volume rate (5+ videos)", "Email", "Shahoud", "N", "New", "Email Sunday", 15000),
    (27, "1920 Agency", "5 - Agency White-Label", "Islamabad", "Email + LinkedIn", 4, "B", "SME focus + F&B vertical; white-label partner pitch", "Email", "Shahoud", "N", "New", "Email Sunday", 15000),
    (28, "Kliktree Media", "5 - Agency White-Label", "Islamabad", "Email + LinkedIn", 3, "C", "Islamabad SMM listing generative AI; overflow production pitch", "Email", "Shahoud", "N", "New", "Email Monday", 10500),
    (29, "Media Elves", "5 - Agency White-Label", "Islamabad", "Email + LinkedIn", 3, "C", "Full-service Islamabad agency; white-label F&B video capacity", "Email", "Shahoud", "N", "New", "Email Monday", 10500),
    # Group 6: D2C Food Startups
    (30, "Nutrilov (Hamna Haqqi)", "6 - D2C Startup", "Karachi / Retail", "LinkedIn", 5, "B", "Healthy snack bars entering Shell Select marts; pitch retail launch Ad Creative Set", "LinkedIn", "Shahoud", "N", "New", "Send T5c connection note", 15000),
    (31, "Bright Bites Foods", "6 - D2C Startup", "Pakistan", "LinkedIn", 4, "B", "Newly launched F&B company; pitch Founding Pilot + 3-hook testing", "LinkedIn", "Shahoud", "N", "New", "Send T5c connection note", 15000),
    (32, "The Himalayan Foods", "6 - D2C Startup", "Pakistan", "LinkedIn + Email", 4, "C", "Nut bars & granola; crisp packaging packshot pitch", "LinkedIn", "Shahoud", "N", "New", "Contact Monday", 15000),
    (33, "Lo-Kal Bites", "6 - D2C Startup", "Karachi", "Instagram DM", 4, "C", "Artisanal snacks featured in The News; pitch PKR 4,000 Trial Reel", "Instagram DM", "Shahoud", "N", "New", "Contact Monday", 4000),
    (34, "96nm Coffee", "6 - D2C Startup", "Karachi", "Instagram DM", 4, "C", "Specialty coffee brand; pitch Winter Cinematic Reel", "Instagram DM", "Shahoud", "N", "New", "Contact Monday", 12000),
    (35, "Khausey Extreme", "6 - D2C Startup", "Karachi", "Instagram DM", 4, "C", "Desi specialty food brand; pitch Urdu AI voice story Reel", "Instagram DM", "Shahoud", "N", "New", "Contact Monday", 4000),
]


def generate_excel_and_csvs() -> dict[str, str]:
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    header_fill = PatternFill("solid", fgColor="3422B5")
    sub_fill = PatternFill("solid", fgColor="F3F1FF")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=11, bold=True, color="14131A")
    reg_font = Font(name="Calibri", size=10, color="1F2937")
    thin_border = Border(
        left=Side(style="thin", color="E5E7EB"),
        right=Side(style="thin", color="E5E7EB"),
        top=Side(style="thin", color="E5E7EB"),
        bottom=Side(style="thin", color="E5E7EB"),
    )

    # TAB 1: Leads (CRM)
    ws_leads = wb.active
    ws_leads.title = "Leads (CRM)"
    lead_headers = [
        "ID", "Business", "Group (1-6)", "City", "Instagram/Contact", "Score (0-5)",
        "Priority (A/B/C)", "Note (Specific Post / Hook)", "Channel", "Owner",
        "Preview Sent (Y/N)", "Date Contacted", "Follow-up 1 (Day 2)", "Follow-up 2 (Day 5)",
        "Stage", "Next Step", "Value (PKR)", "Lost Reason",
    ]
    ws_leads.append(lead_headers)
    for col_idx in range(1, len(lead_headers) + 1):
        c = ws_leads.cell(row=1, column=col_idx)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    csv_leads_rows = [lead_headers]
    for p in PROSPECTS:
        row = [
            p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8], p[9],
            "N", "", "", "", p[11], p[12], p[13], "",
        ]
        ws_leads.append(row)
        csv_leads_rows.append(row)

    for r in range(2, len(PROSPECTS) + 2):
        for c in range(1, len(lead_headers) + 1):
            cell = ws_leads.cell(row=r, column=c)
            cell.font = reg_font
            cell.border = thin_border
            if c in (1, 6, 7, 11, 15):
                cell.alignment = Alignment(horizontal="center")

    # Stage dropdown validation (Section 13 exact stages)
    dv_stage = DataValidation(
        type="list",
        formula1='"New,Contacted,Replied,Positive,Meeting,Proposal,Won,Paid,Lost,Later"',
        allow_blank=False,
    )
    ws_leads.add_data_validation(dv_stage)
    dv_stage.add("O2:O250")
    ws_leads.freeze_panes = "A2"

    # Set column widths
    widths = [6, 30, 20, 18, 22, 11, 13, 48, 15, 12, 15, 14, 16, 16, 14, 28, 14, 20]
    for i, w in enumerate(widths, start=1):
        ws_leads.column_dimensions[ws_leads.cell(row=1, column=i).column_letter].width = w

    # TAB 2: Production
    ws_prod = wb.create_sheet("Production")
    prod_headers = [
        "Client / Brand", "Video ID", "Offer", "Brief Received", "Script OK",
        "Draft Due", "Draft Sent", "Revisions Used", "QA By", "Final Sent",
        "Hours Spent", "On Time (Y/N)",
    ]
    ws_prod.append(prod_headers)
    sample_prod_rows = [
        ["Crumbsmith Bakery (Sample)", "PF-01..03", "Portfolio Trio", "2026-11-27", "Y", "2026-11-28", "2026-11-27", 0, "Shahoud", "2026-11-27", 1.2, "Y"],
        ["Jarful Achar Co. (Sample)", "PF-04..06", "Ad Creative Set", "2026-11-27", "Y", "2026-11-28", "2026-11-27", 0, "Shahoud", "2026-11-27", 1.4, "Y"],
        ["Ember & Elaichi Chai (Sample)", "PF-07..09", "3-Hook + Menu", "2026-11-27", "Y", "2026-11-28", "2026-11-27", 0, "Noor", "2026-11-27", 1.3, "Y"],
    ]
    for row in sample_prod_rows:
        ws_prod.append(row)
    for c in range(1, len(prod_headers) + 1):
        ws_prod.cell(row=1, column=c).fill = header_fill
        ws_prod.cell(row=1, column=c).font = header_font
        ws_prod.column_dimensions[ws_prod.cell(row=1, column=c).column_letter].width = 18

    # TAB 3: Money
    ws_money = wb.create_sheet("Money")
    money_headers = [
        "Client", "Offer", "Invoice No.", "Amount (PKR)", "Upfront Paid Date",
        "Balance Paid Date", "Total Hours", "PKR per Hour",
    ]
    ws_money.append(money_headers)
    # Pre-built formula template row
    ws_money.append(["[First Paying Client]", "Trial Reel", "TS-0001", 4000, "", "", 2.0, "=IF(G2>0, D2/G2, 0)"])
    for c in range(1, len(money_headers) + 1):
        ws_money.cell(row=1, column=c).fill = header_fill
        ws_money.cell(row=1, column=c).font = header_font
        ws_money.column_dimensions[ws_money.cell(row=1, column=c).column_letter].width = 20

    # TAB 4: Scorecard (Live Formulas + 9pm Call Decision Rules!)
    ws_score = wb.create_sheet("Scorecard")
    ws_score.append(["Metric / KPI", "Live Value", "27-30 Nov Target", "Status / 9pm Call Decision Rule"])
    for c in range(1, 5):
        ws_score.cell(row=1, column=c).fill = header_fill
        ws_score.cell(row=1, column=c).font = header_font

    score_rows = [
        ["Prospects Identified", "=COUNTA('Leads (CRM)'!B2:B250)", 200, "Target 30 Fri · 60 Sat · 60 Sun · 50 Mon"],
        ["Outreach Contacted", '=COUNTIF(\'Leads (CRM)\'!O2:O250,"<>New")', 200, "50 contacts/day across DM, WhatsApp, Email, LinkedIn"],
        ["Personal Previews Prepared/Sent", '=COUNTIF(\'Leads (CRM)\'!K2:K250,"Y")', 20, "A-priority prospects receive custom 720p preview"],
        ["Replies Received", '=COUNTIF(\'Leads (CRM)\'!O2:O250,"Replied")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Positive")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Meeting")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Proposal")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Won")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Paid")', 20, '=IF(AND(B3>=50, B5/MAX(1,B3)<0.05), "ALERT: <5% reply rate -> shorten first line & send previews to all!", "Healthy / Building volume")'],
        ["Reply Rate (%)", "=IF(B3>0, B5/B3, 0)", 0.10, "Target >= 10%"],
        ["Meetings / Closing Calls", '=COUNTIF(\'Leads (CRM)\'!O2:O250,"Meeting")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Proposal")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Won")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Paid")', 6, "Offer 10-min WhatsApp / Meet call"],
        ["Proposals Sent", '=COUNTIF(\'Leads (CRM)\'!O2:O250,"Proposal")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Won")+COUNTIF(\'Leads (CRM)\'!O2:O250,"Paid")', 5, "Send 1-page T7 proposal same day as call"],
        ["Paid Deals Closed", '=COUNTIF(\'Leads (CRM)\'!O2:O250,"Paid")', 2, '=IF(AND(B7>=5, B9=0), "ALERT: 5+ meetings, 0 deals -> add Next-One-Free guarantee in writing!", "Track upfront payment before starting work")'],
        ["Pipeline Potential (PKR)", "=SUM('Leads (CRM)'!Q2:Q250)", 100000, "Total value across qualified pipeline"],
        ["On-Time Delivery (%)", '=IF(COUNTA(Production!L2:L100)>0, COUNTIF(Production!L2:L100,"Y")/COUNTA(Production!L2:L100), 1)', 1.00, "Target: 100% on-time"],
        ["Avg Human Hours per Video", "=AVERAGE(Production!K2:K100)", 2.0, "Target <2h week 1 -> <1h January"],
    ]
    for r_idx, srow in enumerate(score_rows, start=2):
        ws_score.append(srow)
        ws_score.cell(row=r_idx, column=1).font = bold_font
        ws_score.cell(row=r_idx, column=2).fill = sub_fill
    ws_score.column_dimensions["A"].width = 32
    ws_score.column_dimensions["B"].width = 18
    ws_score.column_dimensions["C"].width = 18
    ws_score.column_dimensions["D"].width = 62

    # TAB 5: Results_Dataset (MAGE / Evaluative Moat — Part 2 Section 4 & 11)
    ws_res = wb.create_sheet("Results_Dataset")
    res_headers = [
        "Campaign_ID", "Segment", "Language", "Hook_Type", "Style_Preset",
        "VBench_Score", "3s_Hold_Rate_Pct", "Avg_Watch_Pct", "Saves_per_1K",
        "CTR_Pct", "Reported_Orders", "Winning_Hook (Y/N)",
    ]
    ws_res.append(res_headers)
    for c in range(1, len(res_headers) + 1):
        ws_res.cell(row=1, column=c).fill = header_fill
        ws_res.cell(row=1, column=c).font = header_font
        ws_res.column_dimensions[ws_res.cell(row=1, column=c).column_letter].width = 18

    xlsx_path = OPS_DIR / "Tanzanite_CRM_Dashboard.xlsx"
    wb.save(xlsx_path)

    # Export clean CSVs
    with (CSV_DIR / "leads_crm.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(csv_leads_rows)
    with (CSV_DIR / "production_tracker.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(prod_headers)
        w.writerows(sample_prod_rows)
    with (CSV_DIR / "results_learning_dataset.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(res_headers)

    return {"xlsx": str(xlsx_path), "leads_csv": str(CSV_DIR / "leads_crm.csv")}


def _build_pdf_price_sheet(
    out_pdf: Path,
    title: str,
    subtitle: str,
    rows: list[list[str]],
    upsells: str,
    footer_note: str,
) -> Path:
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=A4,
        leftMargin=34,
        rightMargin=34,
        topMargin=32,
        bottomMargin=28,
    )
    styles = getSampleStyleSheet()
    st_kicker = ParagraphStyle("kicker", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9, textColor=colors.HexColor("#4F39F6"), spaceAfter=4)
    st_title = ParagraphStyle("title", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=20, alignment=0, textColor=colors.HexColor("#14131A"), spaceAfter=4)
    st_sub = ParagraphStyle("sub", parent=styles["Normal"], fontName="Helvetica", fontSize=10, textColor=colors.HexColor("#4B5563"), spaceAfter=14)
    st_cell = ParagraphStyle("cell", parent=styles["Normal"], fontName="Helvetica", fontSize=8.6, leading=11.5, textColor=colors.HexColor("#1F2937"))
    st_cell_b = ParagraphStyle("cellb", parent=st_cell, fontName="Helvetica-Bold", textColor=colors.HexColor("#14131A"))
    st_head = ParagraphStyle("head", parent=st_cell, fontName="Helvetica-Bold", textColor=colors.white)
    st_foot = ParagraphStyle("foot", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=12, textColor=colors.HexColor("#374151"))

    story = [
        Paragraph("TANZANITE STUDIO · AI VIDEO & AD CREATIVES FOR FOOD & D2C BRANDS", st_kicker),
        Paragraph(title, st_title),
        Paragraph(subtitle, st_sub),
    ]

    formatted_rows = [[Paragraph(h, st_head) for h in rows[0]]]
    for r in rows[1:]:
        formatted_rows.append([
            Paragraph(r[0], st_cell_b),
            Paragraph(r[1], st_cell),
            Paragraph(r[2], st_cell_b),
            Paragraph(r[3], st_cell),
            Paragraph(r[4], st_cell),
        ])

    tbl = Table(formatted_rows, colWidths=[108, 202, 78, 58, 80])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3422B5")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F7FF")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"<b>Add-ons &amp; Guarantees:</b> {upsells}", st_foot))
    story.append(Spacer(1, 6))
    story.append(Paragraph(footer_note, st_foot))
    doc.build(story)
    return out_pdf


def generate_price_sheet_pdfs() -> dict[str, str]:
    SALES_DIR.mkdir(parents=True, exist_ok=True)
    WEB_DOCS_DIR.mkdir(parents=True, exist_ok=True)

    pkr_rows = [
        ["Package", "What You Get (100% Remote — Send 3-6 Photos)", "Price (PKR)", "Turnaround", "Payment"],
        ["Trial Reel", "1 vertical AI Reel (10-20s), Urdu or English AI voiceover, burned captions, licensed music, 1 revision", "PKR 4,000", "48 Hours", "100% Upfront"],
        ["Founding Pilot (First 5 Clients)", "3 vertical AI Reels + 3 matching Static Ad Images from the same scenes (1 rev/video)", "PKR 12,000", "72 Hours", "50% / 50%"],
        ["Ad Creative Set", "2 Video Ads (15s) + 6 Static Ads (Story 9:16, Feed 4:5, Square 1:1) with distinct hooks", "PKR 15,000", "72 Hours", "50% / 50%"],
        ["E-Com Product Pack", "5 crisp product videos (6-10s) from listing photos for Daraz, Shopify & IG Shop", "PKR 10,000", "72 Hours", "50% / 50%"],
        ["Menu & Offer Motion", "3 animated menu or deal screens (razor-sharp code typography) for Reels & café TVs", "PKR 6,000", "48 Hours", "100% Upfront"],
        ["Starter Monthly", "8 AI Reels/month (2 weekly batches) + captions + hashtags + saved Brand Kit (2 rev/vid)", "PKR 35,000/mo", "Weekly", "Monthly Upfront"],
        ["Growth Monthly", "12 AI Reels x 3 tested hooks + 8 Static Ads + 1-page Monthly Results Report", "PKR 60,000/mo", "Weekly", "Monthly Upfront"],
        ["Ramadan 2027 Pack", "8 Sehri/Iftar themed AI Reels delivered in January ahead of Ramadan rush", "PKR 45,000", "Jan Delivery", "PKR 10k Deposit"],
        ["Agency White-Label", "15s real-product AI Reel delivered unbranded under your agency's name", "PKR 3,500 (5+: 3,000)", "48 Hours", "1st on Delivery"],
    ]
    pkr_pdf = _build_pdf_price_sheet(
        SALES_DIR / "Tanzanite_Studio_Price_Sheet_PKR.pdf",
        title="Pakistan Founding Price Sheet (PKR)",
        subtitle="Your real product in every shot. AI scenes, Urdu & English voiceover, tested hooks — zero shoot needed.",
        rows=pkr_rows,
        upsells="Extra hook version: PKR 1,000 · Second language version (Urdu <-> English): +PKR 1,500 · Extra static ad: PKR 500 · Deal-of-the-Week subscription: PKR 2,500/wk.",
        footer_note="<b>Product Truth &amp; Honesty Commitment:</b> We never redraw your packaging/labels with AI, never use real faces without consent, and include platform-compliant AI disclosures. Contact: tanzanitestudio.pk@gmail.com · IG @tanzanitestudio.pk · Founded at FAST-NUCES Islamabad.",
    )

    usd_rows = [
        ["Package", "Deliverables (Real Product Layer + AI Scenes + Tested Hooks)", "Price (USD)", "Turnaround", "Revisions"],
        ["Trial Social Ad", "1 vertical 15s AI product ad exported in 3 ratios (9:16, 4:5, 1:1), voiceover + captions", "$99", "48-72 Hours", "2 Rounds"],
        ["Launch Pack (Best Value)", "4 vertical AI video ads with 4 distinct scroll-stopping hooks + matching static frames", "$349", "4 Days", "2 Rounds"],
        ["Premium 30s Brand Spot", "Cinematic 30s product story ad with bespoke sound design, voiceover & multi-size master", "From $600", "5 Days", "2 Rounds"],
        ["Monthly Creative Retainer", "12 AI video ads/month + hook variations + Brand Kit + 1-page creative performance report", "$899 / mo", "Weekly Batches", "2 Rounds"],
        ["Fiverr Starter Tiers", "Basic 15s Ad ($40) · Standard 30s + 3 Hooks ($90) · Premium 3 Ads ($180)", "$40 / $90 / $180", "3 Days", "1-2 Rounds"],
    ]
    usd_pdf = _build_pdf_price_sheet(
        SALES_DIR / "Tanzanite_Studio_Price_Sheet_USD.pdf",
        title="International D2C & E-Commerce Rate Card (USD)",
        subtitle="High-converting product video ads built from your existing SKU photos. Zero shoots, zero warped labels, C2PA-compliant.",
        rows=usd_rows,
        upsells="Additional hook variant: $25 · Bilingual voiceover & captions (EN / UR / AR): $35 · Code-animated SaaS/App explainer: from $150.",
        footer_note="<b>Commercial &amp; Provenance Guarantee:</b> 100% commercially licensed models &amp; audio, C2PA Content Credentials preserved, EU AI Act Art. 50 role disclosure ready. Contact: tanzanitestudio.pk@gmail.com · @tanzanitestudio.pk · Islamabad, Pakistan.",
    )

    shutil.copy2(pkr_pdf, WEB_DOCS_DIR / pkr_pdf.name)
    shutil.copy2(usd_pdf, WEB_DOCS_DIR / usd_pdf.name)
    return {"pkr_pdf": str(pkr_pdf), "usd_pdf": str(usd_pdf)}


if __name__ == "__main__":
    crm_out = generate_excel_and_csvs()
    pdf_out = generate_price_sheet_pdfs()
    print(json.dumps({**crm_out, **pdf_out}, indent=2))
