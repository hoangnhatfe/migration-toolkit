#!/usr/bin/env python3
"""
discover_tables.py — Extract database schema to markdown.

Usage:
  python3 discover_tables.py --db mysql://user:pass@host:3306/dbname
  python3 discover_tables.py --db postgresql://user:pass@host:5432/dbname
  python3 discover_tables.py --db sqlite:///path/to/db.sqlite
  python3 discover_tables.py --sql-dump /path/to/dump.sql

Output: migration/legacy/DB-SCHEMA.md
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from datetime import datetime

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", Path.home() / ".openclaw" / "workspace"))
OUTPUT_DIR = WORKSPACE / "migration" / "legacy"


def extract_from_mysql(connection_string: str) -> dict:
    """Connect to MySQL/MariaDB and extract schema."""
    try:
        import pymysql
    except ImportError:
        print("ERROR: pip install pymysql")
        sys.exit(1)

    # Parse: mysql://user:pass@host:port/dbname
    pattern = r"mysql://([^:]+):([^@]+)@([^:]+):?(\d+)?/(.+)"
    m = re.match(pattern, connection_string)
    if not m:
        print(f"ERROR: Cannot parse connection string: {connection_string}")
        sys.exit(1)

    user, password, host, port, dbname = m.groups()
    port = int(port) if port else 3306

    conn = pymysql.connect(host=host, user=user, password=password, database=dbname, port=port)
    cursor = conn.cursor()

    schema = {"tables": {}, "foreign_keys": [], "database": dbname}

    # Get tables
    cursor.execute("SHOW TABLES")
    tables = [row[0] for row in cursor.fetchall()]

    for table in tables:
        cursor.execute(f"DESCRIBE `{table}`")
        columns = []
        for row in cursor.fetchall():
            columns.append({
                "name": row[0],
                "type": row[1],
                "nullable": row[2] == "YES",
                "key": row[3],  # PRI, UNI, MUL
                "default": row[4],
                "extra": row[5]  # auto_increment, etc.
            })
        schema["tables"][table] = columns

        # Get foreign keys
        cursor.execute(f"""
            SELECT COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            AND REFERENCED_TABLE_NAME IS NOT NULL
        """, (dbname, table))
        for fk in cursor.fetchall():
            schema["foreign_keys"].append({
                "from_table": table,
                "from_column": fk[0],
                "to_table": fk[1],
                "to_column": fk[2]
            })

    conn.close()
    return schema


def extract_from_postgresql(connection_string: str) -> dict:
    """Connect to PostgreSQL and extract schema."""
    try:
        import psycopg2
    except ImportError:
        print("ERROR: pip install psycopg2-binary")
        sys.exit(1)

    conn = psycopg2.connect(connection_string)
    cursor = conn.cursor()

    schema = {"tables": {}, "foreign_keys": [], "database": ""}

    # Get database name
    cursor.execute("SELECT current_database()")
    schema["database"] = cursor.fetchone()[0]

    # Get tables
    cursor.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """)
    tables = [row[0] for row in cursor.fetchall()]

    for table in tables:
        cursor.execute("""
            SELECT column_name, data_type, is_nullable, column_default,
                   character_maximum_length, numeric_precision
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = %s
            ORDER BY ordinal_position
        """, (table,))
        columns = []
        for row in cursor.fetchall():
            col_type = row[1]
            if row[4]:  # character_maximum_length
                col_type += f"({row[4]})"
            columns.append({
                "name": row[0],
                "type": col_type,
                "nullable": row[2] == "YES",
                "default": row[3],
                "key": "",
                "extra": ""
            })
        schema["tables"][table] = columns

    # Get PKs
    cursor.execute("""
        SELECT tc.table_name, kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name
        WHERE tc.constraint_type = 'PRIMARY KEY' AND tc.table_schema = 'public'
    """)
    pk_map = {}
    for row in cursor.fetchall():
        pk_map.setdefault(row[0], []).append(row[1])
    for table, pks in pk_map.items():
        if table in schema["tables"]:
            for col in schema["tables"][table]:
                if col["name"] in pks:
                    col["key"] = "PRI"

    # Get foreign keys
    cursor.execute("""
        SELECT
            tc.table_name, kcu.column_name,
            ccu.table_name AS foreign_table, ccu.column_name AS foreign_column
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name
        JOIN information_schema.constraint_column_usage ccu
            ON ccu.constraint_name = tc.constraint_name
        WHERE tc.constraint_type = 'FOREIGN KEY' AND tc.table_schema = 'public'
    """)
    for row in cursor.fetchall():
        schema["foreign_keys"].append({
            "from_table": row[0],
            "from_column": row[1],
            "to_table": row[2],
            "to_column": row[3]
        })

    conn.close()
    return schema


def extract_from_sqlite(db_path: str) -> dict:
    """Extract schema from SQLite database."""
    import sqlite3

    # Parse sqlite:///path
    path = db_path.replace("sqlite:///", "").replace("sqlite://", "")
    conn = sqlite3.connect(path)
    cursor = conn.cursor()

    schema = {"tables": {}, "foreign_keys": [], "database": Path(path).stem}

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    tables = [row[0] for row in cursor.fetchall()]

    for table in tables:
        cursor.execute(f"PRAGMA table_info(`{table}`)")
        columns = []
        for row in cursor.fetchall():
            columns.append({
                "name": row[1],
                "type": row[2],
                "nullable": not row[3],
                "default": row[4],
                "key": "PRI" if row[5] else "",
                "extra": ""
            })
        schema["tables"][table] = columns

        cursor.execute(f"PRAGMA foreign_key_list(`{table}`)")
        for fk in cursor.fetchall():
            schema["foreign_keys"].append({
                "from_table": table,
                "from_column": fk[3],
                "to_table": fk[2],
                "to_column": fk[4]
            })

    conn.close()
    return schema


def parse_sql_dump(dump_path: str) -> dict:
    """Parse a SQL dump file for CREATE TABLE statements."""
    with open(dump_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    schema = {"tables": {}, "foreign_keys": [], "database": Path(dump_path).stem}

    # Find CREATE TABLE statements
    create_pattern = r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"']?(\w+)[`\"']?\s*\((.*?)\)\s*(?:ENGINE|;)"
    for match in re.finditer(create_pattern, content, re.DOTALL | re.IGNORECASE):
        table_name = match.group(1)
        body = match.group(2)

        columns = []
        for line in body.split("\n"):
            line = line.strip().rstrip(",")
            if not line or line.upper().startswith(("PRIMARY KEY", "UNIQUE", "INDEX", "KEY ", "CONSTRAINT", "FOREIGN KEY")):
                # Parse FK constraints
                fk_match = re.search(
                    r"FOREIGN\s+KEY\s*\([`\"']?(\w+)[`\"']?\)\s*REFERENCES\s+[`\"']?(\w+)[`\"']?\s*\([`\"']?(\w+)[`\"']?\)",
                    line, re.IGNORECASE
                )
                if fk_match:
                    schema["foreign_keys"].append({
                        "from_table": table_name,
                        "from_column": fk_match.group(1),
                        "to_table": fk_match.group(2),
                        "to_column": fk_match.group(3)
                    })
                continue

            col_match = re.match(r"[`\"']?(\w+)[`\"']?\s+(\w+(?:\([^)]+\))?)(.*)", line)
            if col_match:
                name = col_match.group(1)
                col_type = col_match.group(2)
                rest = col_match.group(3).upper()
                columns.append({
                    "name": name,
                    "type": col_type,
                    "nullable": "NOT NULL" not in rest,
                    "key": "PRI" if "PRIMARY KEY" in rest else ("UNI" if "UNIQUE" in rest else ""),
                    "default": None,
                    "extra": "auto_increment" if "AUTO_INCREMENT" in rest else ""
                })

        if columns:
            schema["tables"][table_name] = columns

    return schema


def schema_to_markdown(schema: dict) -> str:
    """Convert schema dict to markdown document."""
    lines = [
        f"# Database Schema: {schema['database']}",
        f"\n> Extracted: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"> Tables: {len(schema['tables'])}",
        f"> Foreign keys: {len(schema['foreign_keys'])}",
        ""
    ]

    # Table of contents
    lines.append("## Tables\n")
    for table in sorted(schema["tables"].keys()):
        col_count = len(schema["tables"][table])
        lines.append(f"- [{table}](#{table}) ({col_count} columns)")
    lines.append("")

    # FK dependency graph
    if schema["foreign_keys"]:
        lines.append("## Relationships\n")
        lines.append("```")
        for fk in schema["foreign_keys"]:
            lines.append(f"{fk['from_table']}.{fk['from_column']} → {fk['to_table']}.{fk['to_column']}")
        lines.append("```\n")

        # Cluster suggestion
        lines.append("## Table Clusters (FK-based)\n")
        # Build adjacency
        adj = {}
        for fk in schema["foreign_keys"]:
            adj.setdefault(fk["from_table"], set()).add(fk["to_table"])
            adj.setdefault(fk["to_table"], set()).add(fk["from_table"])

        visited = set()
        clusters = []
        for table in sorted(adj.keys()):
            if table not in visited:
                cluster = set()
                stack = [table]
                while stack:
                    t = stack.pop()
                    if t in visited:
                        continue
                    visited.add(t)
                    cluster.add(t)
                    for neighbor in adj.get(t, []):
                        if neighbor not in visited:
                            stack.append(neighbor)
                clusters.append(sorted(cluster))

        # Orphan tables
        all_fk_tables = set()
        for fk in schema["foreign_keys"]:
            all_fk_tables.add(fk["from_table"])
            all_fk_tables.add(fk["to_table"])
        orphans = sorted(set(schema["tables"].keys()) - all_fk_tables)

        for i, cluster in enumerate(clusters, 1):
            lines.append(f"**Cluster {i}**: {', '.join(cluster)}")
        if orphans:
            lines.append(f"\n**Orphan tables** (no FK): {', '.join(orphans)}")
        lines.append("")

    # Detail per table
    lines.append("## Table Details\n")
    for table in sorted(schema["tables"].keys()):
        columns = schema["tables"][table]
        lines.append(f"### {table}\n")
        lines.append("| Column | Type | Nullable | Key | Default | Extra |")
        lines.append("|---|---|---|---|---|---|")
        for col in columns:
            key = col.get("key", "")
            default = str(col.get("default", "")) if col.get("default") is not None else ""
            extra = col.get("extra", "")
            nullable = "YES" if col.get("nullable") else "NO"
            lines.append(f"| {col['name']} | {col['type']} | {nullable} | {key} | {default} | {extra} |")

        # FKs from this table
        table_fks = [fk for fk in schema["foreign_keys"] if fk["from_table"] == table]
        if table_fks:
            lines.append(f"\n**Foreign keys:**")
            for fk in table_fks:
                lines.append(f"- `{fk['from_column']}` → `{fk['to_table']}.{fk['to_column']}`")

        # Referenced by
        refs = [fk for fk in schema["foreign_keys"] if fk["to_table"] == table]
        if refs:
            lines.append(f"\n**Referenced by:**")
            for fk in refs:
                lines.append(f"- `{fk['from_table']}.{fk['from_column']}`")

        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Extract database schema to markdown")
    parser.add_argument("--db", help="Database connection string (mysql://, postgresql://, sqlite:///)")
    parser.add_argument("--sql-dump", help="Path to SQL dump file")
    parser.add_argument("--output", help="Output file path (default: migration/legacy/DB-SCHEMA.md)")
    args = parser.parse_args()

    if not args.db and not args.sql_dump:
        parser.print_help()
        sys.exit(1)

    # Extract schema
    if args.sql_dump:
        print(f"Parsing SQL dump: {args.sql_dump}")
        schema = parse_sql_dump(args.sql_dump)
    elif args.db.startswith("mysql://"):
        print(f"Connecting to MySQL...")
        schema = extract_from_mysql(args.db)
    elif args.db.startswith("postgresql://") or args.db.startswith("postgres://"):
        print(f"Connecting to PostgreSQL...")
        schema = extract_from_postgresql(args.db)
    elif args.db.startswith("sqlite"):
        print(f"Reading SQLite database...")
        schema = extract_from_sqlite(args.db)
    else:
        print(f"ERROR: Unsupported database type. Use mysql://, postgresql://, or sqlite:///")
        sys.exit(1)

    # Generate markdown
    markdown = schema_to_markdown(schema)

    # Write output
    output_path = Path(args.output) if args.output else OUTPUT_DIR / "DB-SCHEMA.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
    print(f"\nSchema extracted: {len(schema['tables'])} tables, {len(schema['foreign_keys'])} foreign keys")
    print(f"Output: {output_path}")

    # Also save raw JSON for programmatic use
    json_path = output_path.with_suffix(".json")
    # Convert sets to lists for JSON serialization
    json_schema = json.loads(json.dumps(schema, default=str))
    json_path.write_text(json.dumps(json_schema, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"JSON:   {json_path}")


if __name__ == "__main__":
    main()
