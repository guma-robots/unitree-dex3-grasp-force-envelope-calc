"""Public exports for unitree_dex3_grasp."""

from typing import List, Optional

from .calculator import (
    DEX3_DEFAULT_LIMITS,
    Dex3GraspReport,
    build_demo_grasp_json,
    evaluate_grasp_dict,
    evaluate_grasp_file,
    evaluate_grasp_json_text,
)


def cli_main(argv: Optional[List[str]] = None) -> int:
    from .cli import main

    return main(argv)


__all__ = [
    "DEX3_DEFAULT_LIMITS",
    "Dex3GraspReport",
    "build_demo_grasp_json",
    "cli_main",
    "evaluate_grasp_dict",
    "evaluate_grasp_file",
    "evaluate_grasp_json_text",
]
__version__ = "1.0.0"
