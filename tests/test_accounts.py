import pytest
from django.urls import reverse

from apps.accounts.models import User


@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self):
        user = User.objects.create_user(
            username="john", email="john@example.com", password="pass123!"
        )
        assert user.email == "john@example.com"
        assert user.check_password("pass123!")

    def test_full_name_property(self):
        user = User(username="john", first_name="John", last_name="Doe")
        assert user.full_name == "John Doe"

    def test_full_name_fallback(self):
        user = User(username="john")
        assert user.full_name == "john"

    def test_str(self):
        user = User(username="john", email="john@example.com")
        assert str(user) == "john@example.com"


@pytest.mark.django_db
class TestRegistration:
    def test_register_page_loads(self, client):
        resp = client.get(reverse("accounts:register"))
        assert resp.status_code == 200

    def test_register_success(self, client):
        resp = client.post(reverse("accounts:register"), {
            "username": "newuser",
            "email": "new@example.com",
            "password1": "complexPass123!",
            "password2": "complexPass123!",
        })
        assert resp.status_code == 302
        assert User.objects.filter(email="new@example.com").exists()

    def test_register_duplicate_email(self, client, user):
        resp = client.post(reverse("accounts:register"), {
            "username": "another",
            "email": "test@example.com",
            "password1": "complexPass123!",
            "password2": "complexPass123!",
        })
        assert resp.status_code == 200  # form re-rendered with errors


@pytest.mark.django_db
class TestLogin:
    def test_login_page_loads(self, client):
        resp = client.get(reverse("accounts:login"))
        assert resp.status_code == 200

    def test_login_success(self, client, user):
        resp = client.post(reverse("accounts:login"), {
            "username": "testuser",
            "password": "testpass123!",
        })
        assert resp.status_code == 302

    def test_login_wrong_password(self, client, user):
        resp = client.post(reverse("accounts:login"), {
            "username": "testuser",
            "password": "wrongpass",
        })
        assert resp.status_code == 200  # form re-rendered


@pytest.mark.django_db
class TestProfile:
    def test_profile_requires_auth(self, client):
        resp = client.get(reverse("accounts:profile"))
        assert resp.status_code == 302

    def test_profile_loads(self, auth_client):
        resp = auth_client.get(reverse("accounts:profile"))
        assert resp.status_code == 200

    def test_profile_update(self, auth_client):
        resp = auth_client.post(reverse("accounts:profile"), {
            "first_name": "Updated",
            "last_name": "User",
            "email": "test@example.com",
            "company_name": "Acme Corp",
            "job_title": "Analyst",
        })
        assert resp.status_code == 302
        user = User.objects.get(email="test@example.com")
        assert user.company_name == "Acme Corp"
