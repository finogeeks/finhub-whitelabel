#!/usr/bin/env python3
"""Flag schema + .env hygiene validator for finhub-whitelabel (no network)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from validate_flags_lib import print_flag_result, run_flag_validation  # noqa: E402


def main() -> int:
    return print_flag_result(run_flag_validation(ROOT))


if __name__ == "__main__":
    raise SystemExit(main())
