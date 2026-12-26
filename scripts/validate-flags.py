#!/usr/bin/env python3
"""Flag schema + .env hygiene validator for finhub-whitelabel (no network)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from validate_flags_lib import print_flag_result, run_flag_validation  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate FinHub white-label flag schema and .env hygiene.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings (legacy .env templates or custom rollout defaults) as failures.",
    )
    args = parser.parse_args(argv)
    return print_flag_result(run_flag_validation(ROOT), strict=args.strict)


if __name__ == "__main__":
    raise SystemExit(main())
