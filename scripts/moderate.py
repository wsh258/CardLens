"""Run with python -m scripts.moderate [--approve ID | --reject ID]."""

import argparse
import json
from app.community import connect


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--approve", type=int)
    group.add_argument("--reject", type=int)
    args = parser.parse_args()
    with connect() as db:
        if args.approve or args.reject:
            n = db.execute(
                "UPDATE submissions SET status=? WHERE id=? AND status='pending' AND kind='report'",
                (
                    "approved" if args.approve else "rejected",
                    args.approve or args.reject,
                ),
            ).rowcount
            print("Changed", n)
        else:
            for r in db.execute(
                "SELECT id,kind,content FROM submissions WHERE status='pending' ORDER BY id"
            ):
                print(
                    r["id"],
                    r["kind"],
                    json.dumps(json.loads(r["content"]), ensure_ascii=True),
                )


if __name__ == "__main__":
    main()
