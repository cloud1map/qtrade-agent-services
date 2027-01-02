"""Offline top-level input check. Never send or echo input values."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUIRED = json.loads((HERE / "required.json").read_text(encoding="utf8"))
ROWS = {r["id"]: r for r in json.loads(
    (HERE.parents[1] / "catalog.json").read_text(encoding="utf8"))["services"]}


def check(service, body):
    if service not in ROWS or service not in REQUIRED:
        return {"error": "unknown_service"}
    if not isinstance(body, dict):
        return {"error": "expected_json_object"}
    fields = ROWS[service]["requestBodyFields"]
    missing = [k for k in REQUIRED[service] if body.get(k) is None
               or isinstance(body[k], str) and not body[k].strip()]
    return {"missing": missing, "unknownCount": len(body.keys() - fields.keys()),
            "optional": sorted(fields.keys() - set(REQUIRED[service])),
            "scope": "top_level_only", "autoRetry": False}


if __name__ == "__main__":
    try:
        result = check(sys.argv[1], json.load(sys.stdin))
    except (IndexError, ValueError, RecursionError):
        result = {"error": "provide_service_id_and_json_on_stdin"}
    print(json.dumps(result))
    sys.exit(1 if result.get("error") or result.get("missing") or result.get("unknownCount") else 0)
