import pytest

from blog.models import Comment, Post


@pytest.mark.django_db
class TestPostModel:
    def test_slug_generated_from_title(self, alice):
        post = Post.objects.create(author=alice, title="My First Post!", body="x")
        assert post.slug == "my-first-post"

    def test_slug_is_unique_for_duplicate_titles(self, alice):
        a = Post.objects.create(author=alice, title="Same", body="x")
        b = Post.objects.create(author=alice, title="Same", body="y")
        c = Post.objects.create(author=alice, title="Same", body="z")
        assert {a.slug, b.slug, c.slug} == {"same", "same-2", "same-3"}

    def test_slug_fallback_when_title_has_no_slug_chars(self, alice):
        post = Post.objects.create(author=alice, title="!!!", body="x")
        assert post.slug == "post"

    def test_reserved_slug_is_avoided(self, alice):
        post = Post.objects.create(author=alice, title="New", body="x", status="published")
        assert post.slug == "new-2"

    def test_slug_is_stable_when_title_changes(self, alice):
        post = Post.objects.create(author=alice, title="Original", body="x")
        post.title = "Changed"
        post.save()
        assert post.slug == "original"

    def test_draft_has_no_published_date(self, draft_post):
        assert draft_post.published_at is None
        assert not draft_post.is_published

    def test_publishing_sets_published_date_once(self, draft_post):
        draft_post.status = Post.Status.PUBLISHED
        draft_post.save()
        first = draft_post.published_at
        assert first is not None
        draft_post.save()
        assert draft_post.published_at == first

    def test_unpublishing_clears_published_date(self, published_post):
        published_post.status = Post.Status.DRAFT
        published_post.save()
        assert published_post.published_at is None

    def test_published_queryset(self, published_post, draft_post):
        assert list(Post.objects.published()) == [published_post]

    def test_str_and_absolute_url(self, published_post):
        assert str(published_post) == "Hello World"
        assert published_post.get_absolute_url() == "/post/hello-world/"


@pytest.mark.django_db
def test_comment_str_and_cascade(published_post, bob):
    c = Comment.objects.create(post=published_post, author=bob, body="Nice")
    assert "bob" in str(c)
    published_post.delete()
    assert Comment.objects.count() == 0
