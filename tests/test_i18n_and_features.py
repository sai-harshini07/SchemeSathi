from models import Application, ContactMessage, SavedScheme, Scheme, UserDocumentChecklist


def test_multilingual_switching(client):
    # Switch to Telugu
    resp_te = client.get("/set-language/te", follow_redirects=True)
    assert resp_te.status_code == 200
    assert "స్కీమ్‌సాథి".encode("utf-8") in resp_te.data

    # Scheme details in Telugu
    resp_scheme_te = client.get("/schemes/TG-EPASS-PMS")
    assert "తెలంగాణ ePASS పోస్ట్-మెట్రిక్ స్కాలర్‌షిప్".encode("utf-8") in resp_scheme_te.data

    # Switch to Hindi
    resp_hi = client.get("/set-language/hi", follow_redirects=True)
    assert "स्कीमसाथी".encode("utf-8") in resp_hi.data

    resp_scheme_hi = client.get("/schemes/IN-PM-KISAN")
    assert "प्रधानमंत्री किसान सम्मान निधि".encode("utf-8") in resp_scheme_hi.data


def test_saved_schemes_documents_and_applications(client, register_and_login, app):
    register_and_login(email="citizen@example.com", password="Password123!")
    with app.app_context():
        scheme = Scheme.query.filter_by(code="TG-EPASS-PMS").first()
        scheme_id = scheme.id
        doc_id = scheme.documents[0].id

    # Save scheme
    resp_save = client.post(f"/schemes/{scheme_id}/save", follow_redirects=True)
    assert resp_save.status_code == 200
    with app.app_context():
        assert SavedScheme.query.count() == 1

    # Toggle document checklist via AJAX JSON
    resp_doc = client.post(
        f"/schemes/{scheme_id}/documents/{doc_id}/toggle",
        headers={"X-Requested-With": "XMLHttpRequest"},
    )
    assert resp_doc.status_code == 200
    assert resp_doc.get_json()["is_prepared"] is True
    with app.app_context():
        assert UserDocumentChecklist.query.filter_by(is_prepared=True).count() == 1

    # Add application and update status
    client.post(f"/applications/add/{scheme_id}", follow_redirects=True)
    with app.app_context():
        app_rec = Application.query.first()
        app_id = app_rec.id

    resp_upd = client.post(
        f"/applications/{app_id}/update",
        data={
            "status": "Submitted",
            "reference_number": "TS-EPASS-2026-001",
            "submission_date": "2026-12-24",
            "notes": "Submitted at college portal",
        },
        follow_redirects=True,
    )
    assert resp_upd.status_code == 200
    assert b"TS-EPASS-2026-001" in resp_upd.data

    with app.app_context():
        refreshed = Application.query.get(app_id)
        assert refreshed.status == "Submitted"


def test_contact_form_persists_message(client, app):
    resp = client.post(
        "/contact",
        data={
            "name": "Priya",
            "email": "priya@example.com",
            "subject": "Scheme Suggestion",
            "message": "Please include new Telangana scholarship updates.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"recorded" in resp.data.lower()
    with app.app_context():
        assert ContactMessage.query.count() == 1
