"""Run one automatic Lava.top payment recovery pass."""

import argparse
import json
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-list",
        action="store_true",
        help="Validate provider list and control without applying payments or updating recovery state.",
    )
    args = parser.parse_args(argv or [])
    try:
        from app.core.db import SessionLocal
        from app.services.lava_top_payment_recovery_service import (
            run_lava_top_payment_recovery,
        )

        with SessionLocal() as db:
            if args.check_list:
                summary = run_lava_top_payment_recovery(db, check_list=True)
            else:
                summary = run_lava_top_payment_recovery(db)
    except Exception:
        print(
            json.dumps({"error": "lava_top_payment_recovery_failed"}), file=sys.stderr
        )
        return 1

    print(json.dumps(summary, sort_keys=True))
    batch = summary.get("batch", {})
    if args.check_list:
        return int(summary["status"] != "validated")
    return int(batch.get("status") not in {None, "completed", "not_due", "cooldown"})


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
