"""CLI entrypoint for Unitree G1 + Dex3-1 Grasp Force Envelope Calculator."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .calculator import build_demo_grasp_json, evaluate_grasp_file, evaluate_grasp_json_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-dex3-grasp",
        description="Zero-dependency Unitree G1 + Dex3-1 three-finger grasp force envelope, friction-cone slip & CoM calculator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_eval = sub.add_parser("evaluate", help="Evaluate a Dex3-1 grasp JSON file.")
    p_eval.add_argument("--input", "-i", required=True, help="Path to grasp config JSON file.")
    p_eval.add_argument("--min-sf", type=float, default=1.50, help="Minimum Coulomb safety factor (default 1.50).")
    p_eval.add_argument("--max-torque-nm", type=float, default=1.60, help="Max finger joint torque Nm (default 1.60).")
    p_eval.add_argument("--strict", action="store_true", help="Exit non-zero on WARN as well as REJECT.")
    p_eval.add_argument("--format", choices=["text", "json"], default="text")
    p_eval.add_argument("--out", help="Optional output file path.")

    p_demo = sub.add_parser("demo", help="Evaluate built-in healthy Unitree G1 + Dex3-1 bottle pick config.")
    p_demo.add_argument("--format", choices=["text", "json"], default="text")
    p_demo.add_argument("--out", help="Optional output file path.")
    return parser


def _emit(payload: str, out_path: Optional[str]) -> None:
    if out_path:
        dest = Path(out_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "demo":
            report = evaluate_grasp_json_text(build_demo_grasp_json())
            strict_fail = False
        else:
            report = evaluate_grasp_file(
                args.input,
                min_safety_factor=args.min_sf,
                max_joint_torque_nm=args.max_torque_nm,
            )
            strict_fail = bool(args.strict and report.status == "WARN")
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    output = json.dumps(report.to_dict(), indent=2, ensure_ascii=False) if args.format == "json" else report.to_text()
    _emit(output, getattr(args, "out", None))

    if report.status == "REJECT" or strict_fail:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
