import pytest
from django.contrib.auth import get_user_model

from blog.models import Post

User = get_user_model()


@pytest.fixture
def alice(db):
    return User.objects.create_user("alice", "alice@example.com", "S3cretpass!")


@pytest.fixture
def bob(db):
    return User.objects.create_user("bob", "bob@example.com", "S3cretpass!")


@pytest.fixture
def published_post(alice):
    return Post.objects.create(author=alice, title="Hello World", body="First post body", status=Post.Status.PUBLISHED)


@pytest.fixture
def draft_post(alice):
    return Post.objects.create(author=alice, title="Secret Draft", body="Not ready", status=Post.Status.DRAFT)
