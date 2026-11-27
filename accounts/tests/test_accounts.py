import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()
VALID = {"username": "newuser", "email": "New@Example.com", "password1": "Str0ngPass!word", "password2": "Str0ngPass!word"}


@pytest.mark.django_db
class TestSignUp:
    def test_page_renders(self, client):
        assert client.get(reverse("signup")).status_code == 200

    def test_signup_creates_user_and_logs_in(self, client):
        r = client.post(reverse("signup"), VALID)
        assert r.status_code == 302
        user = User.objects.get(username="newuser")
        assert user.email == "new@example.com"  # normalised to lower case
        assert client.get(reverse("blog:my_posts")).status_code == 200  # logged in

    def test_password_mismatch(self, client):
        r = client.post(reverse("signup"), {**VALID, "password2": "different"})
        assert r.status_code == 200 and User.objects.count() == 0

    def test_weak_password_rejected(self, client):
        r = client.post(reverse("signup"), {**VALID, "password1": "12345678", "password2": "12345678"})
        assert r.status_code == 200 and User.objects.count() == 0

    def test_duplicate_email_rejected(self, client, alice):
        r = client.post(reverse("signup"), {**VALID, "email": "ALICE@example.com"})
        assert r.status_code == 200
        assert b"already exists" in r.content
        assert User.objects.count() == 1

    def test_duplicate_username_rejected(self, client, alice):
        r = client.post(reverse("signup"), {**VALID, "username": "alice"})
        assert r.status_code == 200 and User.objects.count() == 1

    def test_logged_in_user_is_redirected(self, client, alice):
        client.force_login(alice)
        assert client.get(reverse("signup")).status_code == 302


@pytest.mark.django_db
class TestLoginLogout:
    def test_login_success(self, client, alice):
        r = client.post(reverse("login"), {"username": "alice", "password": "S3cretpass!"})
        assert r.status_code == 302 and r["Location"] == reverse("blog:post_list")

    def test_login_wrong_password(self, client, alice):
        r = client.post(reverse("login"), {"username": "alice", "password": "nope"})
        assert r.status_code == 200 and b"correct username and password" in r.content

    def test_login_redirects_to_next(self, client, alice):
        r = client.post(reverse("login") + "?next=/my-posts/", {"username": "alice", "password": "S3cretpass!", "next": "/my-posts/"})
        assert r["Location"] == "/my-posts/"

    def test_logout_requires_post_and_logs_out(self, client, alice):
        client.force_login(alice)
        assert client.get(reverse("logout")).status_code == 405
        assert client.post(reverse("logout")).status_code == 302
        assert client.get(reverse("blog:my_posts")).status_code == 302
