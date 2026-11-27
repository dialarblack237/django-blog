import pytest
from django.urls import reverse

from blog.models import Comment, Post


@pytest.mark.django_db
class TestPostList:
    def test_lists_only_published(self, client, published_post, draft_post):
        r = client.get(reverse("blog:post_list"))
        assert r.status_code == 200
        assert b"Hello World" in r.content
        assert b"Secret Draft" not in r.content

    def test_empty_state(self, client):
        r = client.get(reverse("blog:post_list"))
        assert b"No posts found" in r.content

    def test_search_filters_title_and_body(self, client, alice):
        Post.objects.create(author=alice, title="Python tips", body="x", status="published")
        Post.objects.create(author=alice, title="Cooking", body="about python snakes", status="published")
        Post.objects.create(author=alice, title="Gardening", body="roses", status="published")
        r = client.get(reverse("blog:post_list"), {"q": "python"})
        assert b"Python tips" in r.content and b"Cooking" in r.content
        assert b"Gardening" not in r.content

    def test_pagination(self, client, alice, settings):
        for i in range(7):
            Post.objects.create(author=alice, title=f"Post {i}", body="x", status="published")
        r1 = client.get(reverse("blog:post_list"))
        assert len(r1.context["posts"]) == settings.POSTS_PER_PAGE
        assert r1.context["is_paginated"]
        r2 = client.get(reverse("blog:post_list"), {"page": 2})
        assert len(r2.context["posts"]) == 2

    def test_invalid_page_is_404(self, client, published_post):
        assert client.get(reverse("blog:post_list"), {"page": 99}).status_code == 404


@pytest.mark.django_db
class TestPostDetail:
    def test_published_visible_to_anonymous(self, client, published_post):
        r = client.get(published_post.get_absolute_url())
        assert r.status_code == 200
        assert b"First post body" in r.content
        assert b"to comment" in r.content  # login prompt

    def test_draft_hidden_from_anonymous_and_others(self, client, draft_post, bob):
        assert client.get(draft_post.get_absolute_url()).status_code == 404
        client.force_login(bob)
        assert client.get(draft_post.get_absolute_url()).status_code == 404

    def test_draft_visible_to_author(self, client, draft_post, alice):
        client.force_login(alice)
        assert client.get(draft_post.get_absolute_url()).status_code == 200

    def test_unknown_slug_404(self, client):
        assert client.get("/post/nope/").status_code == 404

    def test_html_in_body_is_escaped(self, client, alice):
        p = Post.objects.create(author=alice, title="XSS", body="<script>alert(1)</script>", status="published")
        r = client.get(p.get_absolute_url())
        assert b"<script>alert(1)</script>" not in r.content
        assert b"&lt;script&gt;" in r.content


@pytest.mark.django_db
class TestPostCrud:
    def test_create_requires_login(self, client):
        r = client.get(reverse("blog:post_create"))
        assert r.status_code == 302 and "/accounts/login/" in r["Location"]

    def test_create_post(self, client, alice):
        client.force_login(alice)
        r = client.post(reverse("blog:post_create"), {"title": "New one", "body": "Body", "status": "published"})
        post = Post.objects.get(title="New one")
        assert r.status_code == 302 and r["Location"] == post.get_absolute_url()
        assert post.author == alice and post.published_at is not None

    def test_create_validation_short_title(self, client, alice):
        client.force_login(alice)
        r = client.post(reverse("blog:post_create"), {"title": "ab", "body": "Body", "status": "draft"})
        assert r.status_code == 200
        assert Post.objects.count() == 0
        assert b"at least 3 characters" in r.content

    def test_create_rejects_invalid_status(self, client, alice):
        client.force_login(alice)
        r = client.post(reverse("blog:post_create"), {"title": "Valid title", "body": "b", "status": "hacked"})
        assert r.status_code == 200 and Post.objects.count() == 0

    def test_author_can_edit(self, client, alice, published_post):
        client.force_login(alice)
        r = client.post(reverse("blog:post_update", args=[published_post.slug]),
                        {"title": "Hello World", "body": "Edited", "status": "published"})
        assert r.status_code == 302
        published_post.refresh_from_db()
        assert published_post.body == "Edited"

    def test_other_user_cannot_edit_or_delete(self, client, bob, published_post):
        client.force_login(bob)
        assert client.get(reverse("blog:post_update", args=[published_post.slug])).status_code == 403
        assert client.post(reverse("blog:post_update", args=[published_post.slug]),
                           {"title": "Hacked", "body": "x", "status": "published"}).status_code == 403
        assert client.post(reverse("blog:post_delete", args=[published_post.slug])).status_code == 403
        published_post.refresh_from_db()
        assert published_post.title == "Hello World"

    def test_anonymous_edit_redirects_to_login(self, client, published_post):
        r = client.get(reverse("blog:post_update", args=[published_post.slug]))
        assert r.status_code == 302 and "/accounts/login/" in r["Location"]

    def test_author_can_delete(self, client, alice, published_post):
        client.force_login(alice)
        r = client.post(reverse("blog:post_delete", args=[published_post.slug]))
        assert r.status_code == 302
        assert not Post.objects.filter(pk=published_post.pk).exists()

    def test_my_posts_shows_only_own_including_drafts(self, client, alice, bob, draft_post, published_post):
        Post.objects.create(author=bob, title="Bobs post", body="x", status="published")
        client.force_login(alice)
        r = client.get(reverse("blog:my_posts"))
        assert b"Secret Draft" in r.content and b"Hello World" in r.content
        assert b"Bobs post" not in r.content

    def test_my_posts_requires_login(self, client):
        assert client.get(reverse("blog:my_posts")).status_code == 302


@pytest.mark.django_db
class TestComments:
    def url(self, post):
        return reverse("blog:comment_create", args=[post.slug])

    def test_anonymous_cannot_comment(self, client, published_post):
        r = client.post(self.url(published_post), {"body": "hi"})
        assert r.status_code == 302 and "/accounts/login/" in r["Location"]
        assert Comment.objects.count() == 0

    def test_logged_in_user_can_comment(self, client, bob, published_post):
        client.force_login(bob)
        r = client.post(self.url(published_post), {"body": "Great post"})
        assert r.status_code == 302
        c = Comment.objects.get()
        assert c.author == bob and c.post == published_post
        page = client.get(published_post.get_absolute_url())
        assert b"Great post" in page.content

    def test_empty_comment_rejected(self, client, bob, published_post):
        client.force_login(bob)
        client.post(self.url(published_post), {"body": "   "})
        assert Comment.objects.count() == 0

    def test_too_long_comment_rejected(self, client, bob, published_post):
        client.force_login(bob)
        client.post(self.url(published_post), {"body": "x" * 1001})
        assert Comment.objects.count() == 0

    def test_cannot_comment_on_draft(self, client, bob, draft_post):
        client.force_login(bob)
        assert client.post(self.url(draft_post), {"body": "hi"}).status_code == 404

    def test_comment_get_not_allowed(self, client, bob, published_post):
        client.force_login(bob)
        assert client.get(self.url(published_post)).status_code == 405

    def test_author_can_delete_own_comment(self, client, bob, published_post):
        c = Comment.objects.create(post=published_post, author=bob, body="mine")
        client.force_login(bob)
        assert client.post(reverse("blog:comment_delete", args=[c.pk])).status_code == 302
        assert Comment.objects.count() == 0

    def test_others_cannot_delete_comment(self, client, alice, bob, published_post):
        c = Comment.objects.create(post=published_post, author=bob, body="bobs")
        client.force_login(alice)
        assert client.post(reverse("blog:comment_delete", args=[c.pk])).status_code == 403
        assert Comment.objects.count() == 1

    def test_staff_can_delete_any_comment(self, client, bob, published_post, django_user_model):
        staff = django_user_model.objects.create_user("mod", "mod@example.com", "S3cretpass!", is_staff=True)
        c = Comment.objects.create(post=published_post, author=bob, body="bad")
        client.force_login(staff)
        assert client.post(reverse("blog:comment_delete", args=[c.pk])).status_code == 302
        assert Comment.objects.count() == 0
