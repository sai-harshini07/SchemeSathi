from models import Recommendation
from services.recommendation_engine import generate_recommendations


def test_student_telangana_recommendations(app):
    with app.app_context():
        profile = {
            "state": "Telangana",
            "age": 20,
            "occupation": "Student",
            "education_level": "Undergraduate",
            "income_range": "1l_1.5l",
            "social_category": "BC / OBC",
        }
        results, token = generate_recommendations(profile, lang="en", persist=True)
        codes = {r["scheme"].code: r for r in results}

        assert "TG-EPASS-PMS" in codes
        assert codes["TG-EPASS-PMS"]["match_status"] == "STRONG_MATCH"
        assert "IN-PMUSP-CSSS" in codes
        assert codes["IN-PMUSP-CSSS"]["match_status"] == "STRONG_MATCH"
        assert "IN-PMKVY-4" in codes
        # Expired fictional scheme must never appear
        assert "DEMO-EXPIRED-SAMPLE" not in codes
        # Persisted in recommendations table
        assert Recommendation.query.filter_by(session_token=token).count() > 0


def test_farmer_and_income_tax_exclusion_rule(app):
    with app.app_context():
        farmer = {
            "state": "Telangana",
            "age": 42,
            "occupation": "Farmer",
            "is_landowner": True,
            "is_income_tax_payer": False,
            "is_government_employee": False,
        }
        res_ok, _ = generate_recommendations(farmer, lang="en", persist=False, include_not_eligible=True)
        map_ok = {r["scheme"].code: r for r in res_ok}
        assert map_ok["TG-RYTHU-BHAROSA"]["match_status"] == "STRONG_MATCH"
        assert map_ok["IN-PM-KISAN"]["match_status"] == "STRONG_MATCH"

        # Now mark farmer as income tax payer -> PM-KISAN exception must exclude!
        farmer["is_income_tax_payer"] = True
        res_tax, _ = generate_recommendations(farmer, lang="en", persist=False, include_not_eligible=True)
        map_tax = {r["scheme"].code: r for r in res_tax}
        assert map_tax["IN-PM-KISAN"]["match_status"] == "NOT_ELIGIBLE"
        assert map_tax["IN-PM-KISAN"]["exception_triggered"] is True


def test_pmjay_or_logic_and_missing_fields(app):
    with app.app_context():
        # Senior citizen 72 without ration card -> passes PM-JAY via OR condition!
        senior = {
            "state": "Telangana",
            "age": 72,
            "occupation": "Senior Citizen / Retired",
            "has_white_ration_card": False,
        }
        res, _ = generate_recommendations(senior, lang="en", persist=False, include_not_eligible=True)
        rmap = {r["scheme"].code: r for r in res}
        assert rmap["IN-PMJAY"]["match_status"] == "STRONG_MATCH"

        # Missing income info for student -> must prompt for missing field (not silently reject)
        incomplete = {
            "state": "Telangana",
            "age": 20,
            "occupation": "Student",
            "education_level": "Undergraduate",
        }
        res_inc, _ = generate_recommendations(incomplete, lang="en", persist=False, include_not_eligible=True)
        imap = {r["scheme"].code: r for r in res_inc}
        assert imap["TG-EPASS-PMS"]["match_status"] in ("PARTIAL_MATCH", "NEEDS_INFO")
        assert len(imap["TG-EPASS-PMS"]["missing_fields"]) >= 1


def test_state_scoping_for_non_telangana_user(app):
    with app.app_context():
        profile = {
            "state": "Karnataka",
            "age": 20,
            "occupation": "Student",
            "education_level": "Undergraduate",
            "income_range": "below_1l",
        }
        res, _ = generate_recommendations(profile, lang="en", persist=False)
        codes = {r["scheme"].code for r in res}
        assert "TG-EPASS-PMS" not in codes
        assert "IN-PMUSP-CSSS" in codes
