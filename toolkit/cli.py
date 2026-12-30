import argparse
import json
from pathlib import Path

from tools.b1_coach import check_b1_text
from tools.cv_match import compare_cv_to_jd
from tools.doc_qa import read_local_text, search_passages
from tools.log_sanitizer import sanitize_text


def main() -> int:
    parser = argparse.ArgumentParser(description="Local utility toolkit")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_b1 = sub.add_parser("b1", help="Check German B1 connectors and sentence lengths")
    p_b1.add_argument("--input", required=True)

    p_qa = sub.add_parser("qa", help="Search matching passages in a local txt/md/pdf file")
    p_qa.add_argument("--input", required=True)
    p_qa.add_argument("--query", required=True)

    p_cv = sub.add_parser("cv", help="Compare CV against a job description")
    p_cv.add_argument("--cv", required=True)
    p_cv.add_argument("--jd", required=True)

    p_log = sub.add_parser("sanitize", help="Redact IPs, emails, and secrets from a file")
    p_log.add_argument("--input", required=True)
    p_log.add_argument("--output", default="")

    args = parser.parse_args()

    if args.cmd == "b1":
        print(json.dumps(check_b1_text(Path(args.input).read_text(encoding="utf-8")), indent=2, ensure_ascii=False))
    elif args.cmd == "qa":
        print(json.dumps(search_passages(read_local_text(Path(args.input)), args.query), indent=2, ensure_ascii=False))
    elif args.cmd == "cv":
        cv_txt = read_local_text(Path(args.cv))
        jd_txt = read_local_text(Path(args.jd))
        print(json.dumps(compare_cv_to_jd(cv_txt, jd_txt), indent=2, ensure_ascii=False))
    elif args.cmd == "sanitize":
        raw = Path(args.input).read_text(encoding="utf-8", errors="replace")
        cleaned, count = sanitize_text(raw)
        if args.output:
            Path(args.output).write_text(cleaned, encoding="utf-8")
            print(f"Wrote {args.output} ({count} redacted)")
        else:
            print(cleaned)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
