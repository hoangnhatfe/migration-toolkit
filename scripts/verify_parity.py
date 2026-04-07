#!/usr/bin/env python3
"""
verify_parity.py — Compare old vs new API responses for migration verification.

Usage:
  python3 verify_parity.py --old http://localhost:8000 --new http://localhost:8001 --spec migration/specs/auth-spec.md
  python3 verify_parity.py --old http://localhost:8000 --new http://localhost:8001 --endpoints endpoints.json
  python3 verify_parity.py --old http://localhost:8000 --new http://localhost:8001 --endpoints endpoints.json --auth-old "Bearer old_token" --auth-new "Bearer new_token"

Output: migration/progress/verify-log.md (append)
"""

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

try:
    import requests
except ImportError:
    print("ERROR: pip install requests")
    sys.exit(1)

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", Path.home() / ".openclaw" / "workspace"))
OUTPUT_PATH = WORKSPACE / "migration" / "progress" / "verify-log.md"


def extract_endpoints_from_spec(spec_path: str) -> list:
    """Parse a spec markdown file to extract endpoint definitions."""
    content = Path(spec_path).read_text(encoding="utf-8")
    endpoints = []

    # Pattern: ### METHOD /api/v1/path
    pattern = re.compile(r"###\s+(GET|POST|PUT|PATCH|DELETE)\s+(/\S+)")

    for match in pattern.finditer(content):
        method = match.group(1)
        url = match.group(2)

        # Try to find input JSON block after this endpoint
        pos = match.end()
        input_data = None
        input_match = re.search(r"```json\s*\n(\{.*?\})\s*\n```", content[pos:pos + 2000], re.DOTALL)
        if input_match and method in ("POST", "PUT", "PATCH"):
            try:
                input_data = json.loads(input_match.group(1))
            except json.JSONDecodeError:
                pass

        endpoints.append({
            "method": method,
            "url": url,
            "input": input_data,
            "description": ""
        })

    return endpoints


def load_endpoints_from_json(json_path: str) -> list:
    """Load endpoint definitions from JSON file."""
    with open(json_path) as f:
        return json.load(f)


def call_endpoint(base_url: str, endpoint: dict, auth_header: str = None) -> dict:
    """Call an endpoint and return result."""
    url = urljoin(base_url.rstrip("/") + "/", endpoint["url"].lstrip("/"))
    method = endpoint["method"].upper()
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    if auth_header:
        headers["Authorization"] = auth_header

    input_data = endpoint.get("input")

    try:
        start = time.time()
        if method == "GET":
            resp = requests.get(url, headers=headers, timeout=30, params=input_data if isinstance(input_data, dict) else None)
        elif method == "POST":
            resp = requests.post(url, headers=headers, json=input_data, timeout=30)
        elif method == "PUT":
            resp = requests.put(url, headers=headers, json=input_data, timeout=30)
        elif method == "PATCH":
            resp = requests.patch(url, headers=headers, json=input_data, timeout=30)
        elif method == "DELETE":
            resp = requests.delete(url, headers=headers, timeout=30)
        else:
            return {"error": f"Unknown method: {method}"}
        elapsed = time.time() - start

        try:
            body = resp.json()
        except Exception:
            body = resp.text[:500]

        return {
            "status": resp.status_code,
            "body": body,
            "headers": dict(resp.headers),
            "time_ms": round(elapsed * 1000),
            "error": None
        }
    except requests.exceptions.ConnectionError:
        return {"status": 0, "body": None, "headers": {}, "time_ms": 0, "error": "Connection refused"}
    except requests.exceptions.Timeout:
        return {"status": 0, "body": None, "headers": {}, "time_ms": 30000, "error": "Timeout"}
    except Exception as e:
        return {"status": 0, "body": None, "headers": {}, "time_ms": 0, "error": str(e)}


def compare_responses(old_resp: dict, new_resp: dict) -> dict:
    """Compare two API responses and classify the difference."""
    if old_resp.get("error") or new_resp.get("error"):
        if old_resp.get("error") and new_resp.get("error"):
            return {"status": "BOTH_ERROR", "details": f"Old: {old_resp['error']}, New: {new_resp['error']}"}
        if new_resp.get("error"):
            return {"status": "REGRESSION", "details": f"New system error: {new_resp['error']}"}
        return {"status": "OLD_ERROR", "details": f"Old system error: {old_resp['error']}"}

    result = {"status": "MATCH", "details": "", "diffs": []}

    # Compare status codes
    if old_resp["status"] != new_resp["status"]:
        result["diffs"].append(f"Status: old={old_resp['status']}, new={new_resp['status']}")
        if new_resp["status"] >= 500:
            result["status"] = "REGRESSION"
        else:
            result["status"] = "MISMATCH"

    # Compare response bodies
    old_body = old_resp.get("body")
    new_body = new_resp.get("body")

    if old_body == new_body:
        pass  # exact match
    elif isinstance(old_body, dict) and isinstance(new_body, dict):
        # Check if new wraps old in {data: ...}
        if new_body.get("data") == old_body:
            result["diffs"].append("Response wrapped in {data: ...} — likely ACCEPTABLE")
            if result["status"] == "MATCH":
                result["status"] = "ACCEPTABLE"
        else:
            # Compare keys
            old_keys = set(flatten_keys(old_body))
            new_keys = set(flatten_keys(new_body))
            # Also check inside data wrapper
            if "data" in new_body and isinstance(new_body["data"], dict):
                new_keys |= set(flatten_keys(new_body["data"], "data."))

            missing = old_keys - new_keys
            extra = new_keys - old_keys

            if missing:
                result["diffs"].append(f"Missing keys in new: {missing}")
                result["status"] = "MISMATCH"
            if extra:
                result["diffs"].append(f"Extra keys in new: {extra}")
                if result["status"] == "MATCH":
                    result["status"] = "ACCEPTABLE"

            # Compare values for shared keys
            if not missing:
                value_diffs = compare_dicts(old_body, new_body)
                if value_diffs:
                    result["diffs"].extend(value_diffs)
                    if result["status"] == "MATCH":
                        result["status"] = "ACCEPTABLE"
    elif old_body != new_body:
        result["diffs"].append(f"Bodies differ (types: old={type(old_body).__name__}, new={type(new_body).__name__})")
        result["status"] = "MISMATCH"

    # Performance comparison
    time_ratio = new_resp["time_ms"] / max(old_resp["time_ms"], 1)
    if time_ratio > 3:
        result["diffs"].append(f"Performance: new is {time_ratio:.1f}x slower ({old_resp['time_ms']}ms → {new_resp['time_ms']}ms)")

    result["details"] = "; ".join(result["diffs"]) if result["diffs"] else "Exact match"
    return result


def flatten_keys(d: dict, prefix: str = "") -> list:
    """Flatten dict keys for comparison."""
    keys = []
    for k, v in d.items():
        full_key = f"{prefix}{k}"
        keys.append(full_key)
        if isinstance(v, dict):
            keys.extend(flatten_keys(v, f"{full_key}."))
    return keys


def compare_dicts(old: dict, new: dict, path: str = "") -> list:
    """Deep compare two dicts, return list of differences."""
    diffs = []
    # If new has a "data" wrapper, compare inside it
    compare_new = new.get("data", new) if "data" in new and isinstance(new.get("data"), dict) else new

    for key in old:
        if key not in compare_new:
            continue
        old_val = old[key]
        new_val = compare_new[key]
        full_path = f"{path}.{key}" if path else key

        if type(old_val) != type(new_val):
            # Check string vs number coercion
            if str(old_val) == str(new_val):
                diffs.append(f"{full_path}: type differs but string value matches ({type(old_val).__name__}→{type(new_val).__name__})")
            else:
                diffs.append(f"{full_path}: type and value differ ({old_val!r} → {new_val!r})")
        elif isinstance(old_val, dict):
            diffs.extend(compare_dicts(old_val, new_val, full_path))
        elif old_val != new_val:
            # Truncate long values
            old_str = str(old_val)[:100]
            new_str = str(new_val)[:100]
            diffs.append(f"{full_path}: {old_str} → {new_str}")

    return diffs


def generate_report(results: list, module_name: str) -> str:
    """Generate markdown report."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    counts = {"MATCH": 0, "ACCEPTABLE": 0, "INTENTIONAL": 0, "MISMATCH": 0, "MISSING": 0, "REGRESSION": 0, "BOTH_ERROR": 0, "OLD_ERROR": 0}
    for r in results:
        status = r["comparison"]["status"]
        counts[status] = counts.get(status, 0) + 1

    total = len(results)
    passed = counts["MATCH"] + counts["ACCEPTABLE"] + counts["INTENTIONAL"]
    parity_pct = round(passed / total * 100) if total else 0

    lines = [
        f"\n## Module: {module_name} — Verified {now}\n",
        "### Summary",
        f"- Endpoints tested: {total}",
    ]
    for status, count in counts.items():
        if count > 0:
            lines.append(f"- {status}: {count}")
    lines.append(f"- **Parity score: {parity_pct}%**\n")

    lines.append("### Details\n")
    for r in results:
        ep = r["endpoint"]
        comp = r["comparison"]
        icon = "✅" if comp["status"] in ("MATCH", "ACCEPTABLE", "INTENTIONAL") else "❌"
        lines.append(f"#### {icon} {ep['method']} {ep['url']}")
        lines.append(f"- Status: **{comp['status']}**")
        if r.get("old_resp"):
            lines.append(f"- Old: HTTP {r['old_resp']['status']} ({r['old_resp']['time_ms']}ms)")
        if r.get("new_resp"):
            lines.append(f"- New: HTTP {r['new_resp']['status']} ({r['new_resp']['time_ms']}ms)")
        if comp["details"]:
            lines.append(f"- Details: {comp['details']}")
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Verify API parity between old and new systems")
    parser.add_argument("--old", required=True, help="Old system base URL")
    parser.add_argument("--new", required=True, help="New system base URL")
    parser.add_argument("--spec", help="Spec file to extract endpoints from")
    parser.add_argument("--endpoints", help="JSON file with endpoint definitions")
    parser.add_argument("--module", default="unknown", help="Module name for report")
    parser.add_argument("--auth-old", help="Authorization header for old system")
    parser.add_argument("--auth-new", help="Authorization header for new system")
    parser.add_argument("--output", help="Output file path")
    args = parser.parse_args()

    # Load endpoints
    if args.spec:
        endpoints = extract_endpoints_from_spec(args.spec)
        if not args.module or args.module == "unknown":
            args.module = Path(args.spec).stem.replace("-spec", "")
    elif args.endpoints:
        endpoints = load_endpoints_from_json(args.endpoints)
    else:
        print("ERROR: Provide --spec or --endpoints")
        sys.exit(1)

    if not endpoints:
        print("No endpoints found to test")
        sys.exit(1)

    print(f"Testing {len(endpoints)} endpoints: {args.old} vs {args.new}\n")

    # Test each endpoint
    results = []
    for ep in endpoints:
        print(f"  {ep['method']} {ep['url']} ... ", end="", flush=True)

        old_resp = call_endpoint(args.old, ep, args.auth_old)
        new_resp = call_endpoint(args.new, ep, args.auth_new)
        comparison = compare_responses(old_resp, new_resp)

        print(comparison["status"])

        results.append({
            "endpoint": ep,
            "old_resp": old_resp,
            "new_resp": new_resp,
            "comparison": comparison
        })

    # Generate report
    report = generate_report(results, args.module)

    # Write output
    output_path = Path(args.output) if args.output else OUTPUT_PATH
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.exists():
        # Append to existing log
        with open(output_path, "a", encoding="utf-8") as f:
            f.write(report)
    else:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("# Migration Verification Log\n")
            f.write(report)

    # Summary
    total = len(results)
    passed = sum(1 for r in results if r["comparison"]["status"] in ("MATCH", "ACCEPTABLE", "INTENTIONAL"))
    parity = round(passed / total * 100) if total else 0
    print(f"\nParity: {parity}% ({passed}/{total})")
    print(f"Report: {output_path}")

    # Exit code: 0 if >=90% parity, 1 otherwise
    sys.exit(0 if parity >= 90 else 1)


if __name__ == "__main__":
    main()
