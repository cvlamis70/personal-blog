# My Blog

A personal blog web application. Users can register, log in, write, edit and delete their own posts, and read posts from everyone else.

- **Backend:** Django 5 (Python), PostgreSQL, WhiteNoise for static files
- **Front-end:** React 19 + TypeScript, built with Vite

## How it fits together

Django renders every page from the templates in `templates/`, exactly as a normal Django site does. Template tags (`{% csrf_token %}`, `{% url %}`, `{% for post in posts %}`, …) still do the work of authentication, CSRF protection, messages and passing data.

Each template contains a mount point like `<div data-component="PostList" ...>` that exposes its data as `data-*` attributes. The compiled React bundle (`static/frontend/main.js`) finds these elements and renders the interactive UI on top. Forms are still normal HTML forms that post to the Django views, so redirects and messages behave as usual. If JavaScript fails to load, each page falls back to its plain server-rendered HTML.

```
personal-blog/
├── project_blog/        Django project settings and root URLs
├── users/               accounts: register, login, account, passwords
├── blog/                posts
├── templates/           Django templates (one mount point per page)
├── static/
│   ├── assets/          images
│   └── frontend/        compiled React bundle (generated, not committed)
├── frontend/            React + TypeScript source
│   └── src/
│       ├── main.tsx            mounts components onto [data-component] elements
│       ├── islands/            one component per page; index.ts maps template data to props
│       ├── components/         navbar, toasts, buttons, form fields, post cards…
│       ├── lib/                helpers (reading template data, dates, messages)
│       └── styles/             design tokens (light/dark) and global styles
├── Dockerfile           builds the front-end, then the Django image
├── docker-compose.yml   Django + PostgreSQL
└── .env                 configuration and secrets (not committed)
```

## Configuration: `.env`

Both ways of running the app read a single `.env` file in the project root. Create it with these variables:

```dotenv
# PostgreSQL
DB_HOST=localhost        # use "db" when running with Docker Compose
DB_NAME=blog_db
DB_USER=postgres
DB_PASSWORD=change-me

# Django secret key (see "Generating a SECRET_KEY" below)
SECRET_KEY='paste-your-generated-key-here'

# SMTP for password-reset emails (see "Enabling password-reset emails" below)
EMAIL_HOST='smtp.gmail.com'   # optional: defaults to smtp.gmail.com
EMAIL_PORT='587'              # optional: defaults to 587 (TLS)
EMAIL_HOST_USER=you@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Admin account, created automatically when the Docker container starts.
# docker-compose.yml passes these to the container as DJANGO_SUPERUSER_*.
ADMIN_USERNAME=admin
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=choose-a-strong-password
```

- `.env` is listed in `.gitignore`. Never commit it.
- `.env` is only read by Django. The React front-end doesn't use any environment variables.

### Generating a `SECRET_KEY`

Django uses `SECRET_KEY` to sign session cookies and password-reset links, so every installation needs its own random, private key. `project_blog/settings.py` reads it from `.env`.

Generate one with Python (no project setup needed):

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copy the printed value into `.env`:

```dotenv
SECRET_KEY='the-value-you-just-generated'
```

Alternatively, use Django's own generator (needs Django installed, e.g. with your virtual environment active):

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Keys from this generator can contain `#` and `$`, so **keep the value in single quotes** in `.env`. Without them, `#` can start a comment and `$` can be read as a variable by Docker Compose.

- Never commit the key, paste it into code or share it. Anyone who has it can forge logins and password-reset links.
- Don't use a key starting with `django-insecure-`. Those are Django's starter keys, and `python manage.py check --deploy` warns about them.
- Changing the key logs everyone out and invalidates password-reset links that were already sent. That's expected; people just log in again.

### Enabling password-reset emails

The "Forgot password?" link on the login page (`/reset_password`) emails the user a link to set a new password. `project_blog/settings.py` reads the mail server from `.env` and defaults to **Gmail's SMTP server** (`smtp.gmail.com`, port 587, TLS). For Gmail you only need to supply an account and an **app password**; `EMAIL_HOST` and `EMAIL_PORT` can be left out.

Google doesn't let apps log in with your normal Gmail password; you need a 16-character app password instead.

#### 1. Turn on 2-Step Verification

App passwords only exist for accounts with 2-Step Verification.

1. Sign in to the Gmail account the emails should be sent from. A separate account just for the blog is a good idea.
2. Go to **https://myaccount.google.com/security**.
3. Under *How you sign in to Google*, turn on **2-Step Verification** and follow the steps.

#### 2. Create an app password (this is your `EMAIL_HOST_PASSWORD`)

`EMAIL_HOST_USER` is simply the Gmail address you're signed in with. `EMAIL_HOST_PASSWORD` is **not** that account's normal password: it's an app password that Google generates for the blog alone, and you can revoke it at any time without changing your real password.

1. Go to **https://myaccount.google.com/apppasswords**. You may be asked to sign in again.
2. Enter a name, e.g. `My Blog`, and click **Create**.
3. Google shows a 16-character password like `abcd efgh ijkl mnop`. Copy it now; Google won't show it again.

Lost it? You can't view it again; delete it on the same page and create a new one.

If the page says app passwords aren't available, 2-Step Verification isn't on yet. On work or school accounts, your administrator may have disabled them; use a personal Gmail account instead.

#### 3. Add both to `.env`

```dotenv
EMAIL_HOST='smtp.gmail.com'
EMAIL_PORT='587'
EMAIL_HOST_USER='your.blog.account@gmail.com'
EMAIL_HOST_PASSWORD='abcdefghijklmnop'
```

- `EMAIL_HOST` and `EMAIL_PORT` are Gmail's public server settings. They aren't secrets, and if you leave them out, these values are used anyway.
- `EMAIL_HOST_USER` is the full Gmail address you created the app password for.
- `EMAIL_HOST_PASSWORD` is the app password **without the spaces**, not your normal Gmail password.
- Write each line as `NAME='value'` with **no spaces around `=`**. Django and Docker Compose tolerate spaces, but other tools that read `.env` files don't.

**Using a provider other than Gmail?** Set `EMAIL_HOST` and `EMAIL_PORT` to its SMTP server, and `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` to its credentials. `settings.py` always enables TLS, so use the provider's **TLS port, usually 587**. Port 465 (SSL) needs `EMAIL_USE_SSL = True` instead of `EMAIL_USE_TLS` in `settings.py`.

Then restart the server (`python manage.py runserver`, or `docker compose up` for Docker). With Docker, `env_file: .env` passes both values into the container automatically, so no changes to `docker-compose.yml` are needed.

#### 4. Test it

1. Make sure a user exists whose email address you can read (register one, or set an email on your admin account).
2. Log out, go to **Log in → Forgot password?** and enter that address.
3. You should land on the "Check your email" page, and the email should arrive within a minute. Check the spam folder too.
4. Open the link in the email, set a new password, and log in with it.

Things to know:

- Django only sends the email if the address belongs to an **active user with a password**. For any other address it still shows "Check your email" but sends nothing, so nobody can use the form to find out which emails are registered.
- The link in the email uses the address you opened the site with (e.g. `http://127.0.0.1:8000/...` locally). Open it on the same machine, or run the site on a real domain.
- Reset links expire after 3 days (Django's default) and stop working once used or after the `SECRET_KEY` changes.
- The sender address isn't set in settings, so Django uses `webmaster@localhost`. Gmail replaces it with your Gmail address when sending, so emails arrive from `EMAIL_HOST_USER`.

---

## Option 1: Run locally

### Prerequisites

- Python 3.12 or newer
- Node.js 20.19 or newer (22 LTS recommended)
- PostgreSQL, running and reachable with the `DB_*` values in `.env`

### 1. Create the database (first time only)

```bash
createdb -U postgres blog_db      # or create it in pgAdmin; the name must match DB_NAME
```

### 2. Install dependencies (first time only)

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

cd frontend
npm install
cd ..
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cd frontend
npm install
cd ..
```

### 3. Build the front-end

```bash
cd frontend
npm run build      # type-checks, then writes static/frontend/main.js and main.css
cd ..
```

### 4. Set up the database and an admin account

```bash
python manage.py migrate
python manage.py createsuperuser     # optional: lets you log in to /admin (prompts for the details)
```

### 5. Start the server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000**.

### Working on the front-end

Use two terminals:

```bash
# Terminal 1: rebuild the front-end whenever you save a file
cd frontend
npm run watch

# Terminal 2: Django
python manage.py runserver
```

> **Restart `runserver` after each front-end rebuild.** `DEBUG` is `False` in `project_blog/settings.py`, so static files are served by WhiteNoise, which only picks up changed files when the server starts. Template (`.html`) changes appear without a restart.

Other front-end commands:

| Command | What it does |
|---|---|
| `npm run build` | Type-check with TypeScript, then build into `static/frontend/` |
| `npm run watch` | Rebuild on every save (no type-check) |
| `npm run typecheck` | Type-check only |

---

## Option 2: Run with Docker

### Prerequisites

- Docker Desktop (or Docker Engine with the Compose plugin)

You don't need Python, Node.js or PostgreSQL installed locally; everything runs in containers.

### 1. Point Django at the database container

In `.env`, set:

```dotenv
DB_HOST=db
```

`db` is the name of the PostgreSQL service in `docker-compose.yml`. The same `DB_NAME`, `DB_USER` and `DB_PASSWORD` values are used to create the database inside the container.

### 2. Build and start

```bash
docker compose up --build
```

Open **http://localhost:8000**.

What this does:

1. **Builds the front-end** in a Node container (`npm ci && npm run build`).
2. **Builds the Django image** and copies the compiled bundle into it.
3. **Starts PostgreSQL** (port 5432) and the Django app (port 8000).
4. Runs `entrypoint.sh`, which:
   - applies migrations
   - creates a superuser from `ADMIN_USERNAME`, `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `.env`. `docker-compose.yml` maps them to the `DJANGO_SUPERUSER_*` variables that `entrypoint.sh` reads. If any of them is missing, `docker compose up` stops with an error naming it.
   - runs the test suite
   - starts the server

> The superuser is only created if that username **doesn't exist yet**. Changing `ADMIN_PASSWORD` later does **not** update an existing account; use `docker compose exec web python manage.py changepassword <username>` instead.

### Everyday Docker commands

| Command | What it does |
|---|---|
| `docker compose up --build` | Rebuild (front-end and back-end) and start |
| `docker compose up -d` | Start in the background |
| `docker compose logs -f web` | Follow the Django logs |
| `docker compose down` | Stop and remove the containers |
| `docker compose exec web python manage.py createsuperuser` | Create another admin account |

Run `docker compose up --build` again after changing any code, so both the front-end bundle and the Django image are rebuilt. After changing only `.env`, `docker compose up` is enough; Compose recreates the containers with the new values.

> The database has no volume configured in `docker-compose.yml`, so **its data is lost when the containers are removed** (`docker compose down`). Uncomment the `volumes` section under `db` to keep it.

---

## Running the tests

```bash
python manage.py test
```

The tests use your configured PostgreSQL database server (Django creates and destroys a separate test database). With Docker, they also run automatically on every start.

## Troubleshooting

| Problem | Fix |
|---|---|
| Pages show plain, unstyled HTML | The front-end hasn't been built. Run `npm run build` in `frontend/`, then restart `runserver`. |
| Front-end changes don't appear | Restart `runserver` after rebuilding (see the note above), then hard-refresh the browser (Ctrl+Shift+R). |
| `could not connect to server` / database errors | Check PostgreSQL is running and `DB_HOST` is right: `localhost` locally, `db` in Docker. |
| A form error shows as a pop-up instead of under the field | Forms recognise server messages by their exact text. If you reword a message in `users/views.py`, update the matching line in `frontend/src/islands/index.ts`. |
| Everyone gets logged out / `SECRET_KEY` errors on start-up | `SECRET_KEY` is missing or changed in `.env`. Generate one as shown in [Generating a `SECRET_KEY`](#generating-a-secret_key). |
| Password-reset emails aren't sent | Check `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD`; Gmail requires an app password (see [Enabling password-reset emails](#enabling-password-reset-emails)). The address entered must belong to an existing user. Check the spam folder. |
| `SMTPAuthenticationError: Username and Password not accepted` | You used your normal Gmail password, the app password still has spaces, or the app password was revoked. Create a new app password. |
| Submitting "Forgot password?" shows the 500 error page | Sending the email failed: the Gmail login was rejected or Gmail couldn't be reached. Check the two `EMAIL_*` values and your internet connection, then restart the server. |
