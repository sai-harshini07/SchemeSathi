"""Personalized government scheme recommendation engine.

Workflow:
1. Receive normalized user profile dict (from logged-in UserProfile or guest form).
2. Query ACTIVE schemes from the database (filtering state-specific schemes cleanly).
3. Evaluate every scheme through eligibility_checker (database-backed AND/OR/exception rules).
4. Rank potentially suitable schemes (STRONG_MATCH > PARTIAL_MATCH > NEEDS_INFO > NOT_ELIGIBLE).
5. Persist recommendations in the `recommendations` table.
6. Return rich, localized recommendation results explaining WHY each scheme matched
   and which missing details would confirm potential suitability.
"""

import json
import uuid
from typing import Any, Dict, List, Optional, Tuple
from extensions import db
from models import Scheme, Recommendation
from services.eligibility_checker import check_scheme_eligibility


STATUS_RANK = {
    "STRONG_MATCH": 3,
    "PARTIAL_MATCH": 2,
    "NEEDS_INFO": 1,
    "NOT_ELIGIBLE": 0,
}


def generate_recommendations(
    profile: Dict[str, Any],
    lang: str = "en",
    user_id: Optional[int] = None,
    session_token: Optional[str] = None,
    persist: bool = True,
    include_not_eligible: bool = False,
) -> Tuple[List[Dict[str, Any]], str]:
    """Generate ranked recommendations for the given profile.

    Returns (results_list, session_token).
    """
    if not session_token:
        session_token = uuid.uuid4().hex

    # Fetch active schemes from database with eager-loaded rule groups and documents
    active_schemes = (
        Scheme.query.filter_by(status="ACTIVE")
        .order_by(Scheme.is_featured.desc(), Scheme.id.asc())
        .all()
    )

    user_state = (profile.get("state") or "").strip().lower()
    evaluated: List[Dict[str, Any]] = []

    for scheme in active_schemes:
        # State relevance check (still run eligibility checker for full transparency)
        result = check_scheme_eligibility(scheme, profile, lang=lang)

        # If scheme is strictly for another state and user provided a state, exclude from top matches
        scheme_state = (scheme.state or "ALL").strip().lower()
        if (
            scheme.scheme_type == "STATE"
            and scheme_state != "all"
            and user_state
            and scheme_state != user_state
        ):
            result["match_status"] = "NOT_ELIGIBLE"
            result["match_score"] = 0.0
            result["failed_reasons"].insert(
                0, f"This scheme is only applicable to residents of {scheme.state}."
            )

        translation = scheme.get_translation(lang)
        evaluated.append(
            {
                "scheme": scheme,
                "translation": translation,
                "category": scheme.category,
                "documents": list(scheme.documents),
                **result,
            }
        )

    # Sort by status priority, then match score desc, then featured flag
    evaluated.sort(
        key=lambda item: (
            STATUS_RANK.get(item["match_status"], 0),
            item["match_score"],
            1 if item["scheme"].is_featured else 0,
        ),
        reverse=True,
    )

    # Persist recommendation snapshot to DB
    if persist:
        if user_id is not None:
            Recommendation.query.filter_by(user_id=user_id).delete()
        else:
            Recommendation.query.filter_by(session_token=session_token).delete()

        for item in evaluated:
            reasons_payload = {
                "matched": item["matched_reasons"],
                "failed": item["failed_reasons"],
                "exception_triggered": item["exception_triggered"],
            }
            rec = Recommendation(
                user_id=user_id,
                session_token=session_token if user_id is None else None,
                scheme_id=item["scheme"].id,
                match_status=item["match_status"],
                match_score=item["match_score"],
                mandatory_passed=item["mandatory_passed"],
                mandatory_total=item["mandatory_total"],
                optional_passed=item["optional_passed"],
                optional_total=item["optional_total"],
                missing_fields_json=json.dumps(item["missing_fields"], ensure_ascii=False),
                reasons_json=json.dumps(reasons_payload, ensure_ascii=False),
            )
            db.session.add(rec)
        db.session.commit()

    if not include_not_eligible:
        visible = [item for item in evaluated if item["match_status"] != "NOT_ELIGIBLE"]
    else:
        visible = evaluated

    return visible, session_token


def summarize_recommendations(results: List[Dict[str, Any]]) -> Dict[str, int]:
    counts = {
        "STRONG_MATCH": 0,
        "PARTIAL_MATCH": 0,
        "NEEDS_INFO": 0,
        "NOT_ELIGIBLE": 0,
    }
    for r in results:
        status = r.get("match_status", "NOT_ELIGIBLE")
        if status in counts:
            counts[status] += 1
    return counts
