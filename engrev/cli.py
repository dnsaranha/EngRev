"""EngRev command line entry point."""
import argparse
import json
from pathlib import Path

from .analyzer import analyze_apk


def main():
    parser = argparse.ArgumentParser(prog="engrev")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("analyze")
    cmd.add_argument("apk", type=Path)
    cmd.add_argument("--work-dir", type=Path, default=Path("artifacts"))
    cmd.add_argument("--output", type=Path, default=Path("reports/analysis.json"))
    args = parser.parse_args()
    if args.command == "analyze":
        result = analyze_apk(args.apk, args.work_dir)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(result["summary"], ensure_ascii=False))

if __name__ == "__main__":
    main()
