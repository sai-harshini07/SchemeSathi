from models import User


def test_user_registration_and_duplicate_prevention(client, app):
    # Register new user
    resp = client.post(
        "/register",
        data={
            "full_name": "Ananya Reddy",
            "email": "ananya@example.com",
            "password": "StrongPassword1",
            "confirm_password": "StrongPassword1",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Account created successfully" in resp.data

    with app.app_context():
        u = User.query.filter_by(email="ananya@example.com").first()
        assert u is not None
        assert u.password_hash != "StrongPassword1"
        assert u.check_password("StrongPassword1")
        assert u.profile is not None

    # Logout and attempt duplicate email registration
    client.get("/logout", follow_redirects=True)
    resp_dup = client.post(
        "/register",
        data={
            "full_name": "Duplicate User",
            "email": "ananya@example.com",
            "password": "StrongPassword1",
            "confirm_password": "StrongPassword1",
        },
        follow_redirects=True,
    )
    assert b"already exists" in resp_dup.data


def test_login_logout_and_invalid_credentials(client, register_and_login):
    register_and_login(email="testuser@example.com", password="Password123!")
    resp_out = client.get("/logout", follow_redirects=True)
    assert b"logged out" in resp_out.data.lower()

    # Wrong password
    resp_bad = client.post(
        "/login",
        data={"email": "testuser@example.com", "password": "WrongPassword"},
        follow_redirects=True,
    )
    assert b"Invalid email or password" in resp_bad.data

    # Valid login
    resp_ok = client.post(
        "/login",
        data={"email": "testuser@example.com", "password": "Password123!"},
        follow_redirects=True,
    )
    assert resp_ok.status_code == 200
    assert b"Welcome" in resp_ok.data


def test_profile_update_and_protected_routes(client, register_and_login, app):
    # Unauthenticated redirect
    resp_anon = client.get("/profile", follow_redirects=False)
    assert resp_anon.status_code == 302
    assert "/login" in resp_anon.headers["Location"]

    register_and_login(email="profile@example.com", password="Password123!")
    resp = client.post(
        "/profile",
        data={
            "full_name": "Srinivas Rao",
            "age": "21",
            "state": "Telangana",
            "district": "Hyderabad",
            "residence_type": "Urban",
            "occupation": "Student",
            "education_level": "Undergraduate",
            "income_range": "1l_1.5l",
            "preferred_language": "en",
            "social_category": "BC / OBC",
            "has_white_ration_card": "yes",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"profile has been updated" in resp.data.lower()

    with app.app_context():
        u = User.query.filter_by(email="profile@example.com").first()
        assert u.profile.district == "Hyderabad"
        assert u.profile.age == 21
        assert u.profile.has_white_ration_card is True
