import pytest
from app import create_app
from config import TestConfig
from extensions import db
from models import AdminUser, User, UserProfile
from services.seed_service import seed_all


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        seed_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def register_and_login(client):
    def _helper(email="student@example.com", password="Password123!", full_name="Ravi Kumar"):
        client.post(
            "/register",
            data={
                "full_name": full_name,
                "email": email,
                "password": password,
                "confirm_password": password,
            },
            follow_redirects=True,
        )
        return email, password

    return _helper


@pytest.fixture
def login_admin(client):
    def _helper():
        return client.post(
            "/admin/login",
            data={"username": "admin", "password": "Admin@12345"},
            follow_redirects=True,
        )

    return _helper
