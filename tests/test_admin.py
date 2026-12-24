from models import Category, Scheme


def test_citizen_cannot_access_admin(client, register_and_login):
    register_and_login(email="normal@example.com", password="Password123!")
    resp = client.get("/admin/dashboard", follow_redirects=False)
    assert resp.status_code == 302
    assert "/admin/login" in resp.headers["Location"]


def test_admin_login_and_scheme_crud(client, login_admin, app):
    resp_login = login_admin()
    assert resp_login.status_code == 200
    assert b"Admin Dashboard" in resp_login.data

    with app.app_context():
        cat = Category.query.filter_by(slug="healthcare").first()
        cat_id = cat.id

    # Create new scheme
    resp_new = client.post(
        "/admin/schemes/new",
        data={
            "code": "TG-TEST-SCHEME",
            "category_id": str(cat_id),
            "scheme_type": "STATE",
            "state": "Telangana",
            "department": "Test Health Dept",
            "status": "ACTIVE",
            "official_url": "https://www.telangana.gov.in/",
            "name_en": "Test Healthcare Scheme",
            "short_description_en": "Short description for testing",
            "description_en": "Full test description",
            "benefits_en": "Test benefit",
            "eligibility_summary_en": "Test eligibility",
            "application_process_en": "1. Apply online",
        },
        follow_redirects=True,
    )
    assert resp_new.status_code == 200
    assert b"TG-TEST-SCHEME" in resp_new.data

    with app.app_context():
        scheme = Scheme.query.filter_by(code="TG-TEST-SCHEME").first()
        assert scheme is not None
        sid = scheme.id

    # Archive scheme
    client.post(f"/admin/schemes/{sid}/archive", follow_redirects=True)
    with app.app_context():
        assert Scheme.query.get(sid).status == "ARCHIVED"

    # Delete scheme
    client.post(f"/admin/schemes/{sid}/delete", follow_redirects=True)
    with app.app_context():
        assert Scheme.query.get(sid) is None
