# Django PettyCash

<div align="center">
    <img src="src/static/images/logo.png" width="150" height="100">
</div>

<br>

<div align="center">

![last commit](https://badgen.net/github/last-commit/zenpeaky/django_pettycash/main)
![count commit](https://badgen.net/github/commits/zenpeaky/django_pettycash/main)
![star](https://badgen.net/github/stars/zenpeaky/django_pettycash)
![forks](https://badgen.net/github/forks/zenpeaky/django_pettycash)
![issues](https://badgen.net/github/open-issues/zenpeaky/django_pettycash)
![python](https://badgen.net/badge/python/3.14/blue)
![django](https://badgen.net/badge/django/5.2%20LTS/green)

</div>

<br>

> [!WARNING]
> **This project is for learning only.** It is a sample app for practising Django and is not
> meant for production use or for keeping real financial records. It is provided as is, without
> any warranty. Use it at your own risk.

## Features

- Manage locations, petty cash accounts and transactions, with receipt uploads
- Dashboard with yearly totals and charts
- Profile page with a transaction calendar
- Weekly and monthly reports with PDF download
- Email sign-in with verification, plus optional Google sign-in
- Live notifications over websockets

## Known limitations

Among the reasons not to use it for real data:

- Every signed-in user can see and change all data, and anyone can sign up.
- Adding a transaction does not update the account balance.
- The demo account and the passwords in `compose.yaml` are public. They are for local use only.

## Tech stack

| Layer | Used |
| --- | --- |
| Language | Python 3.14 |
| Framework | Django 5.2 LTS, django-allauth, Channels (Daphne) |
| Database | MySQL 8.4 (SQLite when `DATABASE_URL` is not set) |
| Front end | Django templates, htmx 2, Bootstrap 5.3, Bootstrap Icons, ApexCharts 4, SweetAlert2 |
| Services | Valkey (notifications), RustFS or any S3 (receipts), MailCrab (local email) |
| Tooling | [uv](https://docs.astral.sh/uv/), [Ruff](https://docs.astral.sh/ruff/), [ty](https://docs.astral.sh/ty/), Docker Compose, Make |

The front end has no build step. Third-party files are committed in `src/static/vendor/`
(Bootstrap 5.3.9, Bootstrap Icons 1.13.2, htmx 2.0.11, ApexCharts 4.7.0, SweetAlert2 11.27.2). The app's own styles are in
`src/static/css/styles.css`.

## Getting started

You need [Docker](https://docs.docker.com/get-docker/) with Compose, and Make.

```bash
make seed   # first time: create the database and demo data
make up     # start at http://localhost:8000
```

Demo account: `admin@example.com` / `pettycash-demo-123`. `make seed` creates it only when `DEBUG`
is on.

| Service | URL |
| --- | --- |
| App | http://localhost:8000 |
| MailCrab (emails the app sends) | http://localhost:1080 |
| RustFS console (`pettycash` / `pettycash-dev-only`) | http://localhost:9001 |

If a port is busy: `WEB_PORT=8002 make up` (also `MAIL_PORT`, `RUSTFS_CONSOLE_PORT`).

### Without Docker

Uses SQLite, local file uploads and console email.

```bash
uv sync
```

```bash
printf 'SECRET_KEY=local-only\nDEBUG=True\n' > .env
```

```bash
uv run python src/manage.py migrate
```

```bash
uv run python src/manage.py runserver
```

## Commands

Run `make` to list them all.

| Command | What it does |
| --- | --- |
| `make up` / `make start` / `make down` | Start (foreground / background) and stop |
| `make logs` / `make shell` / `make dbshell` | App logs, Django shell, MySQL shell |
| `make migrations` / `make migrate` | Create / apply migrations |
| `make superuser` / `make seed` | Create an admin / load demo data |
| `make test` / `make lint` / `make typecheck` / `make check` | Tests, Ruff, ty, or all three |
| `make format` | Auto-fix and format |
| `make lock` / `make upgrade` | Refresh / upgrade `uv.lock` (needs uv) |
| `make prod` | Build the production image |
| `make reset` | **Delete** the local database and uploads |

## Project layout

| Path | Contents |
| --- | --- |
| `src/django_pettycash/` | Settings, URLs and the ASGI app |
| `src/core/` | Shared views, forms, template tags and the tests |
| `src/dashboard/`, `location/`, `pettycash_account/`, `transaction/`, `report/`, `user/` | One app per area |
| `src/templates/`, `src/static/` | Shared templates, styles, scripts and images |

## Configuration

Settings come from environment variables or a `.env` file at the repository root.
See [.env.example](.env.example).

## Deploying

These steps are here to learn how a Django deployment works; see the warning at the top.

```bash
make prod
```

Set `SECRET_KEY`, `ALLOWED_HOSTS`, `DATABASE_URL`, the S3 and SMTP variables and `HTTPS=True`.
Run `python manage.py migrate` (and `ensure_bucket`) once before serving traffic.
Set `REDIS_URL` if you run more than one app process. Without `S3_BUCKET`, receipts are written to
`/app/media-root`, which needs a persistent volume.

## Upgrading from the previous version

1. **Back up the database and MongoDB first.**
2. Move your settings to the new variable names, in `.env` at the repository root:

| Old | New |
| --- | --- |
| `ENGINE`, `NAME`, `USER`, `PASSWORD`, `HOST`, `PORT` | `DATABASE_URL`, e.g. `mysql://user:pass@host:3306/name` |
| `EMAILUSER`, `EMAILPASS` | `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` |
| `GOOGLE_KEY` | no longer used |

3. Run `python manage.py migrate`.
4. Copy old receipts from MongoDB GridFS to file storage. Old files stay in MongoDB.

   With the S3 and database variables of the target environment set:

```bash
MONGO_HOST=mongodb://host:27017 MONGO_DB=name uv run --group gridfs --group mysql python src/manage.py migrate_gridfs_receipts --dry-run
```

   Drop `--dry-run` to copy. For the local Docker stack use `make migrate-receipts`.
5. If the `SECRET_KEY` from the old `.env.example` was ever used on a server, replace it.
