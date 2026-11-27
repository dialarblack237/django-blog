# django-blog

A beginner-friendly blog built with Django and SQLite: user accounts, posts with author-only editing, comments and pagination.

![Python](https://img.shields.io/badge/python-3.13-blue)
![Django](https://img.shields.io/badge/django-5.2-092E20)
![License](https://img.shields.io/badge/license-MIT-green)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-lightgrey)

## Features

- Sign up (unique e-mail), log in and log out
- Create, read, update and delete posts; only the author can edit or delete
- Draft / published status; drafts are visible only to their author
- Comments from logged-in users; delete by comment author or staff
- Pagination and keyword search on the post list
- Django admin for moderation
- Automatic unique slugs, HTML-escaped output, CSRF protection

## Tech Stack

Python 3.13, Django 5.2, SQLite, WhiteNoise + Gunicorn (production), pytest + pytest-django.

## Project Structure

```
django-blog/
├── accounts/        # signup / login / logout
├── blog/            # Post and Comment models, views, forms, tests
├── config/          # settings, urls, wsgi/asgi, test settings
├── templates/       # base, blog and registration templates
├── static/css/      # stylesheet
├── docs/            # architecture note
├── Dockerfile, docker-compose.yml
└── .github/workflows/ci.yml
```

## Quick Start

```bash
git clone https://github.com/dialarblack237/django-blog.git
cd django-blog
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DJANGO_DEBUG=True        # dev mode: uses an insecure built-in key
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | none (required when `DJANGO_DEBUG` is off) | Django secret key |
| `DJANGO_DEBUG` | `False` | Enable debug mode |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated hosts |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | empty | Comma-separated origins (needed behind HTTPS proxies) |
| `DJANGO_SECURE_COOKIES` | `True` when not debug | Secure session/CSRF cookies |
| `SQLITE_PATH` | `db.sqlite3` | SQLite file location |

See `.env.example`.

## Running tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Docker

```bash
export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')"
docker compose up --build
```

Note: the Dockerfile and docker-compose.yml were written but **not run** in the build workspace (no Docker daemon was available). Treat them as untested.

## Roadmap

- Post categories/tags and a markdown editor
- Comment moderation queue
- User profile pages and avatars
- REST API

## Author

Alvares Arcel DIFFOUO - [github.com/dialarblack237](https://github.com/dialarblack237)

Licensed under the MIT License.
