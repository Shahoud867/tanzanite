"""
Tanzanite Studio — CLI Entrypoint for Daily Operations
Owner: Noor Ul Haq (CTO)

Commands:
  python -m pipeline.cli preview --photo path.jpg --business "Milo's Bakeshop" --product "Fudge Cake"
  python -m pipeline.cli job --brief path/to/brief.json
  python -m pipeline.cli qa --video path/to/video.mp4
"""

from __future__ import annotations
import argparse
import json
from pathlib import Path
from .orchestrator import run_pipeline_job
from .preview_generator import generate_personal_preview
from .qa_checker import run_qa_checklist


import utils.transport
import utils.session
def main() -> None:
    parser = argparse.ArgumentParser(description="Tanzanite Studio AI Production CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prev = sub.add_parser("preview", help="Generate a 9s 720p watermarked private prospect preview")
    p_prev.add_argument("--photo", required=True, help="Path to 1 public product photo")
    p_prev.add_argument("--business", required=True, help="Prospect business name")
    p_prev.add_argument("--product", required=True, help="Featured product name")
    p_prev.add_argument("--offer", default="Freshly Made · Order via DM", help="Price or offer text")
    p_prev.add_argument("--lang", default="roman_urdu", choices=["urdu", "roman_urdu", "english"])

    p_job = sub.add_parser("job", help="Run full 13-stage pipeline from a brief JSON file")
    p_job.add_argument("--brief", required=True, help="Path to client brief JSON")
    p_job.add_argument("--out", default=None, help="Optional output MP4 path")

    p_qa = sub.add_parser("qa", help="Run 9-point automated QA on a rendered MP4")
    p_qa.add_argument("--video", required=True, help="Path to MP4 file")

    args = parser.parse_args()
    if args.cmd == "preview":
        res = generate_personal_preview(
            product_image_path=args.photo,
            business_name=args.business,
            product_name=args.product,
            price_or_hook=args.offer,
            language=args.lang,
        )
        print(json.dumps(res, indent=2))
    elif args.cmd == "job":
        brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
        out = Path(args.out) if args.out else None
        res = run_pipeline_job(brief, output_mp4_path=out)
        print(json.dumps(res["outputs"], indent=2))
    elif args.cmd == "qa":
        res = run_qa_checklist(Path(args.video))
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
