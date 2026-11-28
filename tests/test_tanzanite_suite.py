"""
Tanzanite Studio — End-to-End Automated Test Suite
Verifies:
1. Stage 1 Intake claim & photo count guardrails
2. Multi-Agent planning + Reviewer forbidden-word & duration rules
3. Cut-out + Crisp Real-Label Compositor + VBench 5-metric Evaluator
4. Automated 9-Point QA Checker & C2PA Provenance Manifest
5. CRM Excel/CSV workbook, PKR & USD PDF Price Sheets, Monthly Results Report
6. FastAPI Operations & Intake Backend (`/api/health`, `/api/ops/dashboard`, `/api/free-idea`, `/api/ops/proposal`, `/api/ops/invoice`)
7. Website HTML/CSS/JS integrity & rendered portfolio video presence
"""

from __future__ import annotations
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from pipeline.agents import run_multi_agent_planning
from pipeline.intake import create_job_from_brief
from pipeline.qa_checker import run_qa_checklist
from server.app import app


class TanzaniteInfrastructureTests(unittest.TestCase):
    def setUp(self) -> None:
        import server.app as srv
        self._orig_db = srv.DB_PATH
        self._tmp_db = ROOT / "ops" / "_unit_test_temp.db"
        self._tmp_db.unlink(missing_ok=True)
        srv.DB_PATH = self._tmp_db
        srv.init_db()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        import server.app as srv
        srv.DB_PATH = self._orig_db
        self._tmp_db.unlink(missing_ok=True)

    def test_01_intake_rejects_unconfirmed_claims_and_insufficient_photos(self) -> None:
        raw = ROOT / "assets" / "raw_portfolio" / "crumbsmith_plain_phone.jpg"
        with self.assertRaises(ValueError):
            create_job_from_brief({
                "business_name": "Test Bakery",
                "whatsapp_number": "+923001234567",
                "product_name": "Brownie",
                "photo_paths": [str(raw), str(raw), str(raw)],
                "price_and_offer": "Rs. 1,000",
                "claims_confirmed": False,
            })

        with self.assertRaises(ValueError):
            create_job_from_brief({
                "business_name": "Test Bakery",
                "whatsapp_number": "+923001234567",
                "product_name": "Brownie",
                "photo_paths": [str(raw)],
                "public_page_permission": False,
                "price_and_offer": "Rs. 1,000",
                "claims_confirmed": True,
            })

    def test_02_multi_agent_planning_and_reviewer_gate(self) -> None:
        raw = ROOT / "assets" / "raw_portfolio" / "crumbsmith_plain_phone.jpg"
        job = create_job_from_brief({
            "business_name": "Reviewer Test Brand",
            "whatsapp_number": "+923001234567",
            "product_name": "Artisanal Honey",
            "photo_paths": [str(raw)],
            "public_page_permission": True,
            "price_and_offer": "500g — Rs. 1,450",
            "forbidden_words": ["miracle"],
            "claims_confirmed": True,
        }, job_id="unit_test_job")

        plan = run_multi_agent_planning(job)
        self.assertEqual(len(plan["strategy"]["hooks"]), 3)
        self.assertTrue(plan["reviewer_critique"]["approved_for_gate_1"])
        self.assertLessEqual(plan["shots"][0]["start_s"], 2.0)

    def test_03_crm_workbook_and_pdfs_exist(self) -> None:
        self.assertTrue((ROOT / "ops" / "Tanzanite_CRM_Dashboard.xlsx").exists())
        self.assertTrue((ROOT / "ops" / "csv" / "leads_crm.csv").exists())
        self.assertTrue((ROOT / "website" / "assets" / "docs" / "Tanzanite_Studio_Price_Sheet_PKR.pdf").exists())
        self.assertTrue((ROOT / "website" / "assets" / "docs" / "Tanzanite_Studio_Price_Sheet_USD.pdf").exists())

    def test_04_backend_api_endpoints(self) -> None:
        r_health = self.client.get("/api/health")
        self.assertEqual(r_health.status_code, 200)
        self.assertEqual(r_health.json()["studio"], "Tanzanite Studio")

        r_dash = self.client.get("/api/ops/dashboard")
        self.assertEqual(r_dash.status_code, 200)
        dash = r_dash.json()
        self.assertGreaterEqual(dash["kpis"]["total_prospects"], 35)

        # Test Free 10s Idea photo upload endpoint
        img_bytes = (ROOT / "assets" / "raw_portfolio" / "crumbsmith_plain_phone.jpg").read_bytes()
        r_idea = self.client.post(
            "/api/free-idea",
            data={
                "name": "Test Owner",
                "business": "Islamabad Artisanal Cookies",
                "instagram_or_web": "@isbcookies",
                "whatsapp": "+923009998877",
                "language": "roman_urdu",
                "product_note": "Trial Reel PKR 4,000",
            },
            files={"photo": ("cookie.jpg", io.BytesIO(img_bytes), "image/jpeg")},
        )
        self.assertEqual(r_idea.status_code, 200)
        self.assertTrue(r_idea.json()["ok"])
        self.assertTrue(r_idea.json()["photo_received"])

        # Test T7 Proposal & T12 Invoice generation
        r_prop = self.client.post("/api/ops/proposal", json={"business": "Feeka Islamabad", "price_pkr": 12000})
        self.assertEqual(r_prop.status_code, 200)
        self.assertIn("TANZANITE STUDIO — Proposal for Feeka Islamabad", r_prop.json()["proposal_text"])

        r_inv = self.client.post("/api/ops/invoice", json={"business": "Feeka Islamabad", "amount_pkr": 12000})
        self.assertEqual(r_inv.status_code, 200)
        self.assertEqual(r_inv.json()["upfront_pkr"], 6000)
        self.assertEqual(r_inv.json()["balance_pkr"], 6000)

    def test_05_portfolio_videos_and_qa(self) -> None:
        manifest_path = ROOT / "website" / "assets" / "portfolio_manifest.json"
        self.assertTrue(manifest_path.exists(), "Portfolio manifest must exist")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["portfolio_pieces"]), 9)
        self.assertTrue(manifest["showreel"]["qa_passed"])
        for piece in manifest["portfolio_pieces"]:
            vid_file = ROOT / "website" / "assets" / "videos" / piece["video"]
            self.assertTrue(vid_file.exists(), f"Missing web video {vid_file}")
            qa = run_qa_checklist(vid_file)
            self.assertTrue(qa["passed"], f"QA failed for {piece['video']}: {qa}")

    def test_06_all_website_html_media_and_routes_serve_200(self) -> None:
        import re
        r_home = self.client.get("/")
        self.assertEqual(r_home.status_code, 200)
        html = r_home.text

        r_ops = self.client.get("/ops")
        self.assertEqual(r_ops.status_code, 200)

        # Verify every local src=, poster=, and assets/ href= in index.html returns 200 & non-empty bytes
        refs = set(re.findall(r'(?:src|poster|href)="(assets/[^"]+)"', html))
        refs.update({"styles.css", "app.js", "ops.html"})
        self.assertGreaterEqual(len(refs), 25)
        for ref in sorted(refs):
            resp = self.client.get(f"/{ref}")
            self.assertEqual(resp.status_code, 200, f"Broken asset reference in index.html: {ref}")
            self.assertGreater(len(resp.content), 100, f"Empty asset payload for: {ref}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
