"""Read local JSON input, print review-only JSON drafts to stdout."""

import argparse
import json
from pathlib import Path
from .core import draft_orders

MAX_INPUT_BYTES = 1024 * 1024


def _reject_duplicate_keys(pairs):
    """Reject ambiguous JSON objects instead of silently keeping the last key."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _load(path: str):
    file = Path(path)
    if file.stat().st_size > MAX_INPUT_BYTES:
        raise ValueError(f"input too large: {file.name}")
    return json.loads(file.read_text(encoding="utf-8"), object_pairs_hook=_reject_duplicate_keys)


def main() -> int:
    parser = argparse.ArgumentParser(description="Offline, human-approval-only order drafting")
    parser.add_argument("--catalog", required=True, help="JSON map of SKU to LKR price string")
    parser.add_argument("--messages", required=True, help="JSON array of {id,text} records")
    args = parser.parse_args()
    try:
        drafts = draft_orders(_load(args.messages), _load(args.catalog))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.exit(2, f"Invalid input: {exc}\n")
    print(json.dumps({"mode": "DRAFT_ONLY_NO_EXTERNAL_ACTIONS", "orders": drafts}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
