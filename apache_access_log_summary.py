"""Summarize saved Apache combined access logs."""
from __future__ import annotations
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

PATTERN = re.compile(r'^(\S+) \S+ \S+ \[([^]]+)\] "((?:\\.|[^"\\])*)" (\d{3}) (\S+) "((?:\\.|[^"\\])*)" "((?:\\.|[^"\\])*)"$')
def summarize(text: str) -> dict[str, object]:
    statuses: Counter[str] = Counter()
    paths: Counter[str] = Counter()
    clients: Counter[str] = Counter()
    total_bytes = 0
    records = 0
    errors = []
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.strip(): continue
        match = PATTERN.match(line)
        if not match:
            errors.append({"line": line_no, "message": "malformed combined log record"})
            continue
        client, _, request, status, size, _, _ = match.groups()
        parts = request.split()
        path = parts[1] if len(parts) >= 2 else "-"
        statuses[status] += 1
        paths[path] += 1
        clients[client] += 1
        if size.isdigit(): total_bytes += int(size)
        records += 1
    return {"recordCount": records, "malformedCount": len(errors), "statusCounts": dict(sorted(statuses.items())),
            "topPaths": [{"path": path, "count": count} for path, count in paths.most_common(10)],
            "topClients": [{"client": client, "count": count} for client, count in clients.most_common(10)],
            "numericResponseBytes": total_bytes, "errors": errors}

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize a saved Apache combined access log without network access.")
    parser.add_argument("input", type=Path)
    args = parser.parse_args(argv)
    try: text = args.input.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr); return 2
    result = {"file": str(args.input), **summarize(text)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["malformedCount"] else 0

if __name__ == "__main__": raise SystemExit(main())
