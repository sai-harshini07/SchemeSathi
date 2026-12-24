"""Database-driven eligibility rule evaluator.

Supports:
- Mandatory and optional rules
- Rule groups with AND / OR logical operators
- Exception groups (is_exception=True): if an exception group evaluates to TRUE,
  it flags the applicant as excluded (NOT_ELIGIBLE) unless mandatory rules
  already failed.
- Missing user information detection (distinguishes FALSE from UNKNOWN so we
  can prompt users for missing details instead of silently rejecting them).
- Localized explanations sourced directly from the database.
"""

import json
from typing import Any, Dict, List, Optional, Tuple
from services.constants import INCOME_RANGE_MAP


# Rule evaluation states
PASSED = "PASSED"
FAILED = "FAILED"
UNKNOWN = "UNKNOWN"


def _parse_expected(raw_value: Optional[str]) -> Any:
    if raw_value is None:
        return None
    text = raw_value.strip()
    if not text:
        return None
    if text[0] in ("[", "{") or text.lower() in ("true", "false"):
        try:
            return json.loads(text)
        except ValueError:
            pass
    try:
        if "." in text:
            return float(text)
        return int(text)
    except ValueError:
        return text


def _normalize_profile_value(profile: Dict[str, Any], field_name: str) -> Any:
    val = profile.get(field_name)
    if field_name == "annual_income" and (val is None or val == ""):
        income_range = profile.get("income_range")
        if income_range and income_range in INCOME_RANGE_MAP:
            return INCOME_RANGE_MAP[income_range]
    if isinstance(val, str):
        val = val.strip()
        if val == "":
            return None
    return val


def _ci_equal(a: Any, b: Any) -> bool:
    if isinstance(a, str) and isinstance(b, str):
        return a.strip().lower() == b.strip().lower()
    return a == b


def evaluate_rule(rule, profile: Dict[str, Any], lang: str = "en") -> Dict[str, Any]:
    """Evaluate a single EligibilityRule ORM object against a profile dict."""
    actual = _normalize_profile_value(profile, rule.field_name)
    expected = _parse_expected(rule.expected_value)
    op = (rule.operator or "").upper()

    if actual is None:
        return {
            "rule_id": rule.id,
            "field_name": rule.field_name,
            "status": UNKNOWN,
            "is_mandatory": bool(rule.is_mandatory),
            "weight": rule.weight or 0,
            "explanation": rule.get_explanation(lang),
            "missing_prompt": rule.get_missing_prompt(lang),
        }

    status = FAILED
    try:
        if op == "EQ":
            status = PASSED if _ci_equal(actual, expected) else FAILED
        elif op == "NEQ":
            status = PASSED if not _ci_equal(actual, expected) else FAILED
        elif op == "GT":
            status = PASSED if float(actual) > float(expected) else FAILED
        elif op == "GTE":
            status = PASSED if float(actual) >= float(expected) else FAILED
        elif op == "LT":
            status = PASSED if float(actual) < float(expected) else FAILED
        elif op == "LTE":
            status = PASSED if float(actual) <= float(expected) else FAILED
        elif op == "IN":
            items = expected if isinstance(expected, list) else [expected]
            status = PASSED if any(_ci_equal(actual, item) for item in items) else FAILED
        elif op == "NOT_IN":
            items = expected if isinstance(expected, list) else [expected]
            status = PASSED if not any(_ci_equal(actual, item) for item in items) else FAILED
        elif op == "BETWEEN":
            if isinstance(expected, list) and len(expected) == 2:
                status = (
                    PASSED
                    if float(expected[0]) <= float(actual) <= float(expected[1])
                    else FAILED
                )
        elif op == "IS_TRUE":
            status = PASSED if bool(actual) is True else FAILED
        elif op == "IS_FALSE":
            status = PASSED if bool(actual) is False else FAILED
        else:
            status = UNKNOWN
    except (TypeError, ValueError):
        status = UNKNOWN

    return {
        "rule_id": rule.id,
        "field_name": rule.field_name,
        "status": status,
        "is_mandatory": bool(rule.is_mandatory),
        "weight": rule.weight or 0,
        "explanation": rule.get_explanation(lang),
        "missing_prompt": rule.get_missing_prompt(lang),
    }


def evaluate_group(group, profile: Dict[str, Any], lang: str = "en") -> Dict[str, Any]:
    """Evaluate an EligibilityRuleGroup using AND/OR logic with three-valued logic."""
    rule_results = [evaluate_rule(rule, profile, lang=lang) for rule in group.rules]
    if not rule_results:
        return {
            "group_id": group.id,
            "group_name": group.group_name,
            "description": group.get_description(lang),
            "logic_operator": group.logic_operator,
            "is_mandatory": bool(group.is_mandatory),
            "is_exception": bool(group.is_exception),
            "status": PASSED,
            "rule_results": [],
        }

    statuses = [r["status"] for r in rule_results]
    logic = (group.logic_operator or "AND").upper()

    if logic == "OR":
        if PASSED in statuses:
            group_status = PASSED
        elif UNKNOWN in statuses:
            group_status = UNKNOWN
        else:
            group_status = FAILED
    else:  # AND
        if FAILED in statuses:
            group_status = FAILED
        elif UNKNOWN in statuses:
            group_status = UNKNOWN
        else:
            group_status = PASSED

    return {
        "group_id": group.id,
        "group_name": group.group_name,
        "description": group.get_description(lang),
        "logic_operator": logic,
        "is_mandatory": bool(group.is_mandatory),
        "is_exception": bool(group.is_exception),
        "status": group_status,
        "rule_results": rule_results,
    }


def check_scheme_eligibility(scheme, profile: Dict[str, Any], lang: str = "en") -> Dict[str, Any]:
    """Check a scheme against a user profile dictionary.

    Returns a structured dict containing:
    - match_status: STRONG_MATCH | PARTIAL_MATCH | NEEDS_INFO | NOT_ELIGIBLE
    - match_score: float 0..100
    - mandatory_passed / mandatory_total
    - optional_passed / optional_total
    - matched_reasons: list[str]
    - failed_reasons: list[str]
    - exception_triggered: bool
    - missing_fields: list[dict(field_name, prompt)]
    - group_results: list[dict]
    """
    matched_reasons: List[str] = []
    failed_reasons: List[str] = []
    missing_fields_map: Dict[str, str] = {}

    mandatory_total = 0
    mandatory_passed = 0
    mandatory_failed = 0
    mandatory_unknown = 0

    optional_total = 0
    optional_passed = 0
    optional_weight_total = 0
    optional_weight_passed = 0

    exception_triggered = False
    group_results: List[Dict[str, Any]] = []

    for group in scheme.rule_groups:
        g_res = evaluate_group(group, profile, lang=lang)
        group_results.append(g_res)

        if g_res["is_exception"]:
            if g_res["status"] == PASSED:
                exception_triggered = True
                failed_reasons.append(f"Exclusion applies: {g_res['description']}")
            elif g_res["status"] == UNKNOWN:
                for rr in g_res["rule_results"]:
                    if rr["status"] == UNKNOWN:
                        missing_fields_map.setdefault(rr["field_name"], rr["missing_prompt"])
            continue

        if g_res["is_mandatory"]:
            mandatory_total += 1
            if g_res["status"] == PASSED:
                mandatory_passed += 1
                matched_reasons.append(g_res["description"])
            elif g_res["status"] == FAILED:
                mandatory_failed += 1
                failed_reasons.append(g_res["description"])
            else:
                mandatory_unknown += 1
                for rr in g_res["rule_results"]:
                    if rr["status"] == UNKNOWN:
                        missing_fields_map.setdefault(rr["field_name"], rr["missing_prompt"])
        else:
            optional_total += 1
            group_weight = sum(max(1, r["weight"]) for r in g_res["rule_results"]) or 10
            optional_weight_total += group_weight
            if g_res["status"] == PASSED:
                optional_passed += 1
                optional_weight_passed += group_weight
                matched_reasons.append(g_res["description"])
            elif g_res["status"] == UNKNOWN:
                for rr in g_res["rule_results"]:
                    if rr["status"] == UNKNOWN:
                        missing_fields_map.setdefault(rr["field_name"], rr["missing_prompt"])

    # Determine status & score
    if exception_triggered or mandatory_failed > 0:
        match_status = "NOT_ELIGIBLE"
        base_score = (
            (mandatory_passed / mandatory_total) * 35.0 if mandatory_total > 0 else 0.0
        )
        match_score = round(max(0.0, min(39.0, base_score)), 1)
    elif mandatory_total == 0:
        if optional_total > 0:
            ratio = optional_weight_passed / optional_weight_total if optional_weight_total else 0
            match_score = round(50.0 + ratio * 45.0, 1)
            match_status = "STRONG_MATCH" if ratio >= 0.5 else "PARTIAL_MATCH"
        else:
            match_status = "NEEDS_INFO"
            match_score = 50.0
    elif mandatory_unknown == 0:
        # All mandatory criteria passed!
        opt_bonus = (
            (optional_weight_passed / optional_weight_total) * 20.0
            if optional_weight_total > 0
            else 15.0
        )
        match_score = round(min(100.0, 80.0 + opt_bonus), 1)
        match_status = "STRONG_MATCH"
    else:
        # No failures, some mandatory fields missing
        known_ratio = mandatory_passed / mandatory_total
        opt_bonus = (
            (optional_weight_passed / optional_weight_total) * 15.0
            if optional_weight_total > 0
            else 0.0
        )
        if mandatory_passed > 0 and known_ratio >= 0.5:
            match_status = "PARTIAL_MATCH"
            match_score = round(min(79.0, 45.0 + known_ratio * 25.0 + opt_bonus), 1)
        else:
            match_status = "NEEDS_INFO"
            match_score = round(min(64.0, 30.0 + known_ratio * 25.0 + opt_bonus), 1)

    missing_fields = [
        {"field_name": k, "prompt": v} for k, v in missing_fields_map.items()
    ]

    return {
        "scheme_id": scheme.id,
        "scheme_code": scheme.code,
        "match_status": match_status,
        "match_score": match_score,
        "mandatory_passed": mandatory_passed,
        "mandatory_total": mandatory_total,
        "optional_passed": optional_passed,
        "optional_total": optional_total,
        "matched_reasons": matched_reasons,
        "failed_reasons": failed_reasons,
        "exception_triggered": exception_triggered,
        "missing_fields": missing_fields,
        "group_results": group_results,
    }
