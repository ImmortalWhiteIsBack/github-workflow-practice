"""Count distinct pull requests from a GitHub CLI JSON export."""

import json
import sys

STATES = ("OPEN", "MERGED", "CLOSED")


def summarize(rows):
    by_url = {}
    for row in rows:
        url, state = row["url"], row["state"]
        if not isinstance(url, str) or not url or state not in STATES:
            raise ValueError("each pull request needs a URL and a recognized state")
        if by_url.setdefault(url, state) != state:
            raise ValueError("a pull request appears with conflicting states")
    counts = {state.lower(): 0 for state in STATES}
    for state in by_url.values():
        counts[state.lower()] += 1
    return {"total": len(by_url), **counts}


def main():
    try:
        rows = json.load(sys.stdin)
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise ValueError("expected a JSON array of pull requests")
        print(json.dumps(summarize(rows)))
    except (KeyError, TypeError, ValueError) as error:
        print(f"Cannot summarize pull requests: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
