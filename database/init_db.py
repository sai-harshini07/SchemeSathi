"""Initialize database tables and seed verified SchemeSathi records.

Usage:
    python database/init_db.py
    python database/init_db.py --export-sql   # Also writes database/seed.sql
"""

import argparse
import os
import sys

# Ensure project root is importable
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import create_app
from extensions import db
from services.seed_service import CATEGORIES_DATA, SCHEMES_DATA, VERIFIED_DATE, seed_all


def _sql_escape(val) -> str:
    if val is None:
        return "NULL"
    if isinstance(val, bool):
        return "TRUE" if val else "FALSE"
    if isinstance(val, (int, float)):
        return str(val)
    text = str(val).replace("\\", "\\\\").replace("'", "''").replace("\n", "\\n")
    return f"'{text}'"


def export_seed_sql(output_path: str) -> None:
    lines = [
        "-- ============================================================================",
        "-- SchemeSathi - Verified Seed Data (MySQL 8.0 / utf8mb4)",
        f"-- Last Verified Date: {VERIFIED_DATE.isoformat()}",
        "-- Includes 9 categories, 19 verified real schemes, and 1 clearly labeled",
        "-- fictional expired demonstration entry (DEMO-EXPIRED-SAMPLE).",
        "-- ============================================================================",
        "",
        "USE schemesathi;",
        "SET NAMES utf8mb4;",
        "",
        "-- Categories",
    ]

    for c in CATEGORIES_DATA:
        lines.append(
            "INSERT IGNORE INTO categories "
            "(slug, name_en, name_te, name_hi, description_en, description_te, description_hi, icon, color_hex, display_order, is_active) "
            f"VALUES ({_sql_escape(c['slug'])}, {_sql_escape(c['name_en'])}, {_sql_escape(c['name_te'])}, "
            f"{_sql_escape(c['name_hi'])}, {_sql_escape(c['description_en'])}, {_sql_escape(c['description_te'])}, "
            f"{_sql_escape(c['description_hi'])}, {_sql_escape(c['icon'])}, {_sql_escape(c['color_hex'])}, "
            f"{c['display_order']}, TRUE);"
        )

    lines.append("")
    lines.append("-- Schemes, Translations, Eligibility Rules, and Documents")

    for s in SCHEMES_DATA:
        verified_dt = _sql_escape(VERIFIED_DATE.isoformat()) if s.get("is_verified") else "NULL"
        deadline = _sql_escape(s["application_deadline"].isoformat()) if s.get("application_deadline") else "NULL"
        lines.append("")
        lines.append(f"-- Scheme: {s['code']}")
        lines.append(
            "INSERT IGNORE INTO schemes "
            "(code, category_id, scheme_type, state, department, status, official_url, source_url, application_deadline, last_verified_date, is_featured, is_verified, verification_note) "
            f"VALUES ({_sql_escape(s['code'])}, (SELECT id FROM categories WHERE slug = {_sql_escape(s['category_slug'])} LIMIT 1), "
            f"{_sql_escape(s['scheme_type'])}, {_sql_escape(s['state'])}, {_sql_escape(s['department'])}, "
            f"{_sql_escape(s['status'])}, {_sql_escape(s['official_url'])}, {_sql_escape(s.get('source_url'))}, "
            f"{deadline}, {verified_dt}, {_sql_escape(bool(s.get('is_featured')))}, "
            f"{_sql_escape(bool(s.get('is_verified', True)))}, {_sql_escape(s.get('verification_note'))});"
        )
        lines.append(f"SET @sid = (SELECT id FROM schemes WHERE code = {_sql_escape(s['code'])} LIMIT 1);")

        for lang_code, tr in s["translations"].items():
            lines.append(
                "INSERT IGNORE INTO scheme_translations "
                "(scheme_id, language_code, name, short_description, description, benefits, eligibility_summary, application_process) "
                f"VALUES (@sid, {_sql_escape(lang_code)}, {_sql_escape(tr['name'])}, {_sql_escape(tr['short_description'])}, "
                f"{_sql_escape(tr['description'])}, {_sql_escape(tr['benefits'])}, "
                f"{_sql_escape(tr['eligibility_summary'])}, {_sql_escape(tr['application_process'])});"
            )

        for idx, g in enumerate(s.get("rule_groups", [])):
            lines.append(
                "INSERT INTO eligibility_rule_groups "
                "(scheme_id, group_name, logic_operator, is_mandatory, is_exception, description_en, description_te, description_hi, display_order) "
                f"VALUES (@sid, {_sql_escape(g['group_name'])}, {_sql_escape(g.get('logic_operator', 'AND'))}, "
                f"{_sql_escape(bool(g.get('is_mandatory', True)))}, {_sql_escape(bool(g.get('is_exception', False)))}, "
                f"{_sql_escape(g.get('description_en'))}, {_sql_escape(g.get('description_te'))}, "
                f"{_sql_escape(g.get('description_hi'))}, {idx});"
            )
            lines.append("SET @gid = LAST_INSERT_ID();")
            for r in g.get("rules", []):
                lines.append(
                    "INSERT INTO eligibility_rules "
                    "(group_id, field_name, operator, expected_value, is_mandatory, weight, is_sensitive, missing_prompt_en, missing_prompt_te, missing_prompt_hi, explanation_en, explanation_te, explanation_hi) "
                    f"VALUES (@gid, {_sql_escape(r['field_name'])}, {_sql_escape(r['operator'])}, "
                    f"{_sql_escape(r['expected_value'])}, {_sql_escape(bool(r['is_mandatory']))}, "
                    f"{r['weight']}, {_sql_escape(bool(r['is_sensitive']))}, "
                    f"{_sql_escape(r['missing_prompt_en'])}, {_sql_escape(r['missing_prompt_te'])}, {_sql_escape(r['missing_prompt_hi'])}, "
                    f"{_sql_escape(r['explanation_en'])}, {_sql_escape(r['explanation_te'])}, {_sql_escape(r['explanation_hi'])});"
                )

        for didx, d in enumerate(s.get("documents", [])):
            lines.append(
                "INSERT INTO scheme_documents "
                "(scheme_id, doc_code, name_en, name_te, name_hi, description_en, description_te, description_hi, is_required, display_order) "
                f"VALUES (@sid, {_sql_escape(d['doc_code'])}, {_sql_escape(d['name_en'])}, "
                f"{_sql_escape(d['name_te'])}, {_sql_escape(d['name_hi'])}, "
                f"{_sql_escape(d['description_en'])}, {_sql_escape(d['description_te'])}, {_sql_escape(d['description_hi'])}, "
                f"{_sql_escape(bool(d['is_required']))}, {didx});"
            )

    lines.append("")
    lines.append("-- Note: Create admin user via `python database/init_db.py` so password is securely hashed with Werkzeug.")
    with open(output_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"Exported SQL seed file to {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Initialize SchemeSathi database")
    parser.add_argument("--export-sql", action="store_true", help="Generate database/seed.sql")
    args = parser.parse_args()

    if args.export_sql:
        export_seed_sql(os.path.join(os.path.dirname(__file__), "seed.sql"))
        return

    app = create_app()
    with app.app_context():
        db.create_all()
        counts = seed_all()
        print("Database initialized and seeded successfully!")
        print(f"Inserted -> {counts}")


if __name__ == "__main__":
    main()
