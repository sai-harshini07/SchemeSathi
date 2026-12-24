def test_home_and_live_db_stats(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Government Benefits Made Simple" in resp.data
    assert b"Telangana ePASS" in resp.data


def test_explore_search_and_filters(client):
    # Search by keyword
    resp = client.get("/schemes?q=Rythu")
    assert resp.status_code == 200
    assert b"Rythu Bharosa" in resp.data
    assert b"Sukanya Samriddhi" not in resp.data

    # Category filter
    resp_edu = client.get("/schemes?category=education-scholarships")
    assert resp_edu.status_code == 200
    assert b"ePASS" in resp_edu.data
    assert b"CSSS" in resp_edu.data

    # Central vs State filter
    resp_central = client.get("/schemes?type=CENTRAL")
    assert b"PM-KISAN" in resp_central.data
    assert b"Telangana Rythu Bharosa" not in resp_central.data

    # Active vs Expired filter (fictional demo expired scheme should only appear in EXPIRED / ALL)
    resp_active = client.get("/schemes?status=ACTIVE&q=DEMO")
    assert b"Expired Digital Youth Grant" not in resp_active.data

    resp_expired = client.get("/schemes?status=EXPIRED")
    assert b"Expired Digital Youth Grant" in resp_expired.data


def test_scheme_detail_page_and_404(client):
    resp = client.get("/schemes/TG-EPASS-PMS")
    assert resp.status_code == 200
    assert b"https://telanganaepass.cgg.gov.in/" in resp.data
    assert b"Apply on Official Website" in resp.data

    resp_404 = client.get("/schemes/NON-EXISTENT-CODE")
    assert resp_404.status_code == 404
