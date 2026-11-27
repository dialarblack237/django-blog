# Architecture

Two Django apps on a single SQLite database, rendered server-side with Django templates.

- `accounts` - signup (`SignUpForm` adds a unique, lower-cased e-mail), login and logout using Django's built-in auth views. Logout is POST-only.
- `blog` - `Post` and `Comment` models and class-based views.
- `config` - settings (all secrets/hosts from environment variables), URLs. `settings_test.py` is used only by pytest (in-memory DB, fast hasher).

## Data model

- `Post`: author (FK), title, slug (unique, generated once from the title, never changes afterwards; `new` is reserved because `/post/new/` is a fixed route), body, status (`draft`/`published`), timestamps. `published_at` is set the first time a post is published and cleared when it goes back to draft.
- `Comment`: post (FK), author (FK), body (max 1000 chars), created_at. Deleted with its post.

## Access rules

| Action | Who |
| --- | --- |
| View published posts | everyone |
| View a draft | its author only (others get 404) |
| Create post / comment | logged-in users |
| Edit / delete post | the post's author only (403 for others, redirect to login for anonymous) |
| Delete comment | comment author or staff |

## Notes

- Lists are paginated (`POSTS_PER_PAGE`, default 5); search uses `?q=` over title and body.
- Templates auto-escape user content; no `|safe` is used.
- Static files are served by WhiteNoise in production (`collectstatic` in the Docker build).
- With `DJANGO_DEBUG=False` the app refuses to start without `DJANGO_SECRET_KEY` and enables secure cookies by default.
