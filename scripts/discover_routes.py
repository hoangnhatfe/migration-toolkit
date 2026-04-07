#!/usr/bin/env python3
"""
discover_routes.py — Extract routes/endpoints from legacy projects.

Supports: Laravel, CodeIgniter, CakePHP, Symfony, raw PHP, Express.js, Django, Flask, Rails.

Usage:
  python3 discover_routes.py --project ~/projects/legacy-php/
  python3 discover_routes.py --project ~/projects/legacy-php/ --framework laravel
  python3 discover_routes.py --project ~/projects/legacy-php/ --framework auto

Output: migration/legacy/api-surface.md
"""

import argparse
import os
import re
import sys
from pathlib import Path
from datetime import datetime
from collections import defaultdict

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", Path.home() / ".openclaw" / "workspace"))
OUTPUT_DIR = WORKSPACE / "migration" / "legacy"


def detect_framework(project_path: Path) -> str:
    """Auto-detect framework from project files."""
    indicators = {
        "laravel": ["artisan", "app/Http/Kernel.php", "routes/web.php"],
        "codeigniter": ["system/core/CodeIgniter.php", "application/config/routes.php"],
        "cakephp": ["config/routes.php", "src/Controller/AppController.php"],
        "symfony": ["bin/console", "config/routes.yaml", "config/routes.php"],
        "express": ["node_modules/express", "package.json"],
        "django": ["manage.py", "urls.py"],
        "flask": ["app.py", "wsgi.py"],
        "rails": ["Gemfile", "config/routes.rb"],
        "raw-php": [],  # fallback
    }

    for framework, files in indicators.items():
        if not files:
            continue
        matches = sum(1 for f in files if (project_path / f).exists())
        if matches >= 2 or (len(files) == 1 and matches == 1):
            return framework

    # Check for raw PHP
    php_files = list(project_path.glob("*.php"))
    if php_files:
        return "raw-php"

    return "unknown"


def scan_laravel(project_path: Path) -> list:
    """Extract routes from Laravel project."""
    routes = []
    route_files = list(project_path.glob("routes/*.php"))

    route_pattern = re.compile(
        r"Route::(get|post|put|patch|delete|any|match|resource|apiResource)\s*\(\s*['\"]([^'\"]+)['\"]"
        r"(?:.*?['\"]([^'\"]*Controller(?:@\w+)?)['\"])?"
        , re.IGNORECASE
    )

    group_pattern = re.compile(
        r"Route::(?:group|prefix|middleware)\s*\(\s*(?:\[([^\]]*)\]|['\"]([^'\"]+)['\"])"
    )

    for route_file in route_files:
        source = route_file.name
        content = route_file.read_text(encoding="utf-8", errors="ignore")

        for match in route_pattern.finditer(content):
            method = match.group(1).upper()
            if method == "RESOURCE":
                # Resource routes expand to multiple
                url = match.group(2)
                controller = match.group(3) or ""
                for m, suffix in [("GET", ""), ("GET", "/{id}"), ("POST", ""),
                                   ("PUT", "/{id}"), ("DELETE", "/{id}")]:
                    routes.append({
                        "method": m,
                        "url": f"/{url}{suffix}".replace("//", "/"),
                        "controller": controller,
                        "source": source,
                        "middleware": "",
                    })
            elif method == "APIRESOURCE":
                url = match.group(2)
                controller = match.group(3) or ""
                for m, suffix in [("GET", ""), ("GET", "/{id}"), ("POST", ""),
                                   ("PUT", "/{id}"), ("DELETE", "/{id}")]:
                    routes.append({
                        "method": m,
                        "url": f"/api/{url}{suffix}".replace("//", "/"),
                        "controller": controller,
                        "source": source,
                        "middleware": "",
                    })
            else:
                if method == "ANY":
                    method = "ANY"
                routes.append({
                    "method": method,
                    "url": f"/{match.group(2)}".replace("//", "/"),
                    "controller": match.group(3) or "",
                    "source": source,
                    "middleware": "",
                })

    return routes


def scan_raw_php(project_path: Path) -> list:
    """Extract routes from raw PHP files (no framework)."""
    routes = []
    php_files = list(project_path.rglob("*.php"))

    # Exclude vendor, node_modules
    php_files = [f for f in php_files if "vendor" not in str(f) and "node_modules" not in str(f)]

    for php_file in php_files:
        try:
            content = php_file.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        rel_path = php_file.relative_to(project_path)

        # Detect request method handling
        methods = set()
        if re.search(r"\$_POST\b|file_get_contents.*php://input", content):
            methods.add("POST")
        if re.search(r"\$_GET\b|\$_REQUEST\b", content):
            methods.add("GET")
        if re.search(r"header\s*\(\s*['\"]Location:", content, re.IGNORECASE):
            pass  # redirect, not an endpoint itself

        # Detect if file handles requests directly (has output or DB queries)
        is_endpoint = bool(re.search(
            r"echo\s|print\s|json_encode|header\s*\(|mysql_query|mysqli_|PDO|->query\(",
            content
        ))

        if is_endpoint and methods:
            for method in methods:
                url = "/" + str(rel_path).replace(".php", "").replace("index", "").rstrip("/")
                routes.append({
                    "method": method,
                    "url": url or "/",
                    "controller": str(rel_path),
                    "source": str(rel_path),
                    "middleware": "",
                })
        elif is_endpoint:
            url = "/" + str(rel_path).replace(".php", "").replace("index", "").rstrip("/")
            routes.append({
                "method": "GET",
                "url": url or "/",
                "controller": str(rel_path),
                "source": str(rel_path),
                "middleware": "",
            })

    return routes


def scan_django(project_path: Path) -> list:
    """Extract routes from Django project."""
    routes = []
    url_files = list(project_path.rglob("urls.py"))

    pattern = re.compile(
        r"(?:path|re_path|url)\s*\(\s*['\"]([^'\"]*)['\"].*?(\w+(?:\.\w+)?)"
    )

    for url_file in url_files:
        content = url_file.read_text(encoding="utf-8", errors="ignore")
        rel_path = url_file.relative_to(project_path)

        for match in pattern.finditer(content):
            url = match.group(1)
            view = match.group(2)
            routes.append({
                "method": "ANY",
                "url": f"/{url}".replace("//", "/"),
                "controller": view,
                "source": str(rel_path),
                "middleware": "",
            })

    return routes


def scan_express(project_path: Path) -> list:
    """Extract routes from Express.js project."""
    routes = []
    js_files = list(project_path.rglob("*.js")) + list(project_path.rglob("*.ts"))
    js_files = [f for f in js_files if "node_modules" not in str(f)]

    pattern = re.compile(
        r"(?:app|router|route)\.(get|post|put|patch|delete|all)\s*\(\s*['\"]([^'\"]+)['\"]"
        , re.IGNORECASE
    )

    for js_file in js_files:
        try:
            content = js_file.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        rel_path = js_file.relative_to(project_path)

        for match in pattern.finditer(content):
            routes.append({
                "method": match.group(1).upper(),
                "url": match.group(2),
                "controller": str(rel_path),
                "source": str(rel_path),
                "middleware": "",
            })

    return routes


def routes_to_markdown(routes: list, framework: str, project_path: str) -> str:
    """Convert routes to markdown document."""
    lines = [
        f"# API Surface",
        f"\n> Extracted: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"> Source: `{project_path}`",
        f"> Framework: {framework}",
        f"> Total routes: {len(routes)}",
        ""
    ]

    # Group by URL prefix
    groups = defaultdict(list)
    for route in routes:
        parts = route["url"].strip("/").split("/")
        prefix = parts[0] if parts and parts[0] else "root"
        groups[prefix].append(route)

    # Summary
    lines.append("## Route Groups\n")
    for prefix in sorted(groups.keys()):
        count = len(groups[prefix])
        lines.append(f"- **/{prefix}** — {count} routes")
    lines.append("")

    # Detail per group
    lines.append("## Routes Detail\n")
    for prefix in sorted(groups.keys()):
        lines.append(f"### /{prefix}\n")
        lines.append("| Method | URL | Controller | Source |")
        lines.append("|---|---|---|---|")
        for route in sorted(groups[prefix], key=lambda r: (r["url"], r["method"])):
            lines.append(
                f"| {route['method']} | `{route['url']}` | {route['controller']} | {route['source']} |"
            )
        lines.append("")

    # Module suggestions
    lines.append("## Suggested Module Boundaries\n")
    lines.append("Based on route prefixes, potential modules:\n")
    for prefix in sorted(groups.keys()):
        count = len(groups[prefix])
        lines.append(f"- **{prefix}** ({count} routes) → possible module")
    lines.append("")
    lines.append("*Review these groupings. Some prefixes may need merging or splitting.*")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Extract routes from legacy project")
    parser.add_argument("--project", required=True, help="Path to legacy project")
    parser.add_argument("--framework", default="auto", help="Framework: auto, laravel, raw-php, django, express")
    parser.add_argument("--output", help="Output file path")
    args = parser.parse_args()

    project_path = Path(args.project).resolve()
    if not project_path.exists():
        print(f"ERROR: Project path does not exist: {project_path}")
        sys.exit(1)

    # Detect framework
    framework = args.framework
    if framework == "auto":
        framework = detect_framework(project_path)
        print(f"Detected framework: {framework}")

    # Scan routes
    scanners = {
        "laravel": scan_laravel,
        "raw-php": scan_raw_php,
        "django": scan_django,
        "express": scan_express,
    }

    scanner = scanners.get(framework)
    if not scanner:
        print(f"WARNING: No scanner for '{framework}'. Falling back to raw-php scanner.")
        scanner = scan_raw_php

    routes = scanner(project_path)
    print(f"Found {len(routes)} routes")

    # Generate markdown
    markdown = routes_to_markdown(routes, framework, str(project_path))

    # Write output
    output_path = Path(args.output) if args.output else OUTPUT_DIR / "api-surface.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
