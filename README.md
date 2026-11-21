# Bloglet

A personal blog web application. Users can register (confirming their email address), log in with a password or with Google, write, edit and delete their own posts, read posts from everyone else, and like and comment on any post.

- **Backend:** Django 5 (Python), PostgreSQL, WhiteNoise for static files, django-allauth for optional Google sign-in
- **Front-end:** React 19 + TypeScript, built with Vite

## How it fits together

Django renders every page from the templates in `templates/`, exactly as a normal Django site does. Template tags (`{% csrf_token %}`, `{% url %}`, `{% for post in posts %}`, …) still do the work of authentication, CSRF protection, messages and passing data.

Each template contains a mount point like `<div data-component="PostList" ...>` that exposes its data as `data-*` attributes. The compiled React bundle (`static/frontend/main.js`) finds these elements and renders the interactive UI on top. Forms are still normal HTML forms that post to the Django views, so redirects and messages behave as usual. If JavaScript fails to load, each page falls back to its plain server-rendered HTML.

```
personal-blog/
├── project_blog/        Django project settings and root URLs
├── users/               accounts: register, login, account, passwords, Google sign-in hooks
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

# SMTP for account-confirmation and password-reset emails (see "Enabling emails" below)
EMAIL_HOST='smtp.gmail.com'   # optional: defaults to smtp.gmail.com
EMAIL_PORT='587'              # optional: defaults to 587 (TLS)
EMAIL_HOST_USER=you@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
# optional, for development without Gmail: print emails in the terminal instead
# EMAIL_BACKEND='django.core.mail.backends.console.EmailBackend'

# Admin account, created automatically when the Docker container starts.
# docker-compose.yml passes these to the container as DJANGO_SUPERUSER_*.
ADMIN_USERNAME=admin
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=choose-a-strong-password

# Optional: "Continue with Google" (see "Sign in with Google" below)
GOOGLE_CLIENT_ID='your-client-id.apps.googleusercontent.com'
GOOGLE_CLIENT_SECRET='your-client-secret'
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

### Enabling emails

The blog sends two kinds of email: the **confirmation link** every new account needs before it can log in (see [Email confirmation](#email-confirmation)), and the **"Forgot password?"** link. **Registration only works when email sending is set up**, either with Gmail as below or, for development, by [printing emails in the terminal](#developing-without-gmail).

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
2. Enter a name, e.g. `Bloglet`, and click **Create**.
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

#### Developing without Gmail

Add this to `.env` and restart the server:

```dotenv
EMAIL_BACKEND='django.core.mail.backends.console.EmailBackend'
```

Emails are then printed in the `runserver` terminal (or `docker compose logs web`) instead of being sent. Copy the confirmation or reset link from there into the browser. Remove the line to send real emails again. Tests never send real emails either way.

### Email confirmation

Anyone can type any email address into a sign-up form. Without a check, someone could register with *your* address, and the blog would treat that account as yours, for example when you later sign in with Google. So every new account must prove it owns its email:

1. **Register** creates the account **inactive** and emails a confirmation link to the address. The page says *Check your email*.
2. Until the link is used, the account **can't log in**. With the right password, the login page says *Please confirm your email address* and offers to resend the link.
3. **Opening the link** shows a *Confirm my email* button. Clicking it activates the account and marks the email confirmed. (Opening the link alone does nothing, so email scanners that open links automatically can't confirm anyone.)

Details:

- The link is signed with `SECRET_KEY`, works **once**, and expires after **3 days** (Django's `PASSWORD_RESET_TIMEOUT`). It also stops working if the account's email changes.
- **Resend:** `/confirm-email/resend` (linked from the login and *Check your email* pages) sends a new link. It always answers *Check your email*, whether or not the address has an account, and sends at most one email per address per minute.
- **Someone registered with your address?** Their account never activates, because the link goes to you. It doesn't block you either: you can still register (or sign in with Google) with that address. As soon as you confirm, their unconfirmed account is deleted.
- **Clean-up:** registrations never confirmed are deleted once their link has expired, by `python manage.py delete_unconfirmed_users` (`--days N` to choose the age). Docker runs it on every start. Locally, run it now and then, or schedule it. Accounts an admin deactivated are never deleted.
- **Accounts created before this feature** (and ones made with `createsuperuser` or the Docker admin) keep working as before. Their Account page shows the email as *Not confirmed* with a **Confirm your email** button that sends the same kind of link. Admins never need to confirm.
- If the confirmation email can't be sent (wrong Gmail settings, no internet), registration fails with *We couldn't send the confirmation email* and no account is created.
- Admins and unconfirmed registrations: admin accounts (superusers and staff) are never treated as unconfirmed, so the clean-up never deletes them.

### Reserved usernames

Usernames containing **"admin"** can't be chosen when registering or when picking a username during a Google sign-up, so nobody can pose as the site's administrator. Disguised versions are caught too: any upper/lower case, separators (`ad.min`, `a_d_m_i_n`), digits and symbols (`4dm1n`, `@dmin`, `adm!n`), repeated letters (`aaddmmiinn`), accents, full-width and Cyrillic look-alikes. Ordinary words that contain the letters "admin" are blocked as well (e.g. `badminton`), while names like `admiral` or `domain` are fine.

Admin accounts are created by hand (`createsuperuser`, the Docker start-up, or `/admin`), which don't apply this rule, so an admin can still be called `admin`. The rule lives in `users/usernames.py`.

### Likes and comments

- **Likes:** any logged-in user can like any post, their own included, once per post. Liking again removes the like. The database enforces one like per user per post (`unique_like_per_user`).
- **Comments:** any logged-in user can comment on any post (1–1000 characters). Only a comment's author can edit it; edited comments are marked *(edited)*. A comment can be deleted by its author or by the owner of the post it's on.
- Admins can't like or comment (the blog pages are for regular users), but they can moderate both under **Like posts** and **Comment on posts** in `/admin`.
- Deleting a post or a user also deletes their likes and comments.
- The tables are `blog_likepost` and `blog_commentonpost` (migrations `blog/0013`–`0015`). After pulling this change, run `python manage.py migrate`. Docker does this on start-up.

### Sign in with Google (optional)

The login and register pages can show a **Continue with Google** button, so anyone with a Gmail or Google account can sign in without creating a password. It uses **OAuth 2.0 / OpenID Connect** through the [`django-allauth`](https://docs.allauth.org/) library: the browser goes to Google, the user agrees, and Google sends them back to the blog with proof of their verified email address. The button only appears when both `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are set; without them the site works as before.

This is separate from the Gmail app password above: that one *sends* emails, this one *signs users in*.

#### 1. Create a Google Cloud project and consent screen

1. Go to **https://console.cloud.google.com/** and sign in. Create a project, e.g. `Bloglet`, from the project picker at the top.
2. Open **APIs & Services → OAuth consent screen** (shown as *Google Auth Platform* on newer consoles) and click **Get started**.
3. Fill in the app name and a support email, choose **External** as the audience, add a developer contact email, and finish.
4. Under **Data access** (or *Scopes*), you need only `openid`, `.../auth/userinfo.email` and `.../auth/userinfo.profile`. These are the defaults and don't require Google's review.
5. Under **Audience**, the app starts in **Testing**: only the Google accounts listed as **test users** can sign in. Add your own Gmail address there. When you're ready for anyone to sign in, click **Publish app**.

#### 2. Create the OAuth client (this gives you the ID and secret)

1. Open **APIs & Services → Credentials → Create credentials → OAuth client ID** (or *Clients → Create client*).
2. Application type: **Web application**. Name: e.g. `Bloglet web`.
3. Under **Authorised redirect URIs**, add every address you open the blog with, each ending in `/accounts/google/login/callback/`:

   ```
   http://localhost:8000/accounts/google/login/callback/
   http://127.0.0.1:8000/accounts/google/login/callback/
   ```

   Later add your real site, e.g. `https://myblog.example.com/accounts/google/login/callback/`. Google compares these **character by character**: `localhost` and `127.0.0.1` are different, and the trailing `/` matters.
4. Click **Create**. Copy the **Client ID** and **Client secret**. (You can view the ID again later; download the JSON if the console says the secret won't be shown again.)

#### 3. Add them to `.env`

```dotenv
GOOGLE_CLIENT_ID='1234567890-abc123.apps.googleusercontent.com'
GOOGLE_CLIENT_SECRET='GOCSPX-your-secret'
```

- The client secret is a secret: keep it only in `.env`. The client ID is visible to users in the sign-in URL, which is normal.
- With Docker, `env_file: .env` passes both into the container; no change to `docker-compose.yml` is needed.
- Restart the server. Run `python manage.py migrate` once if you haven't since updating (allauth adds its own tables); Docker does this on start-up.

#### 4. Test it

1. Open **http://localhost:8000/login** (use an address you registered in step 2.3).
2. Click **Continue with Google**, pick a test-user account and agree. You land on **Posts**, signed in.
3. In **/admin**, the new user appears under *Users*, and the link under *Social accounts*.

How accounts behave:

- **New users:** a first Google sign-in creates a blog account. Its username comes from the email (`jane.doe@gmail.com` → `jane.doe`). If that username already belongs to someone else, the person is shown a **Choose a username** page and nothing is created until they pick a free one. The email on that page is fixed to the Google address. The account has **no password** (so no *Change password* on the Account page) and its email counts as confirmed, because Google verified it.
- **One Google account, one blog user:** once a Google account is linked, it always signs into that same blog account (matched by Google's account ID, never by username or email). Trying to connect it to a second blog account fails with *The third-party account is already connected to a different account.*
- **Email already registered:** if the Google email belongs to **any** existing blog account (confirmed or not, admin or not), Google sign-in and sign-up are **refused** with *An account with this email already exists*, and nothing is changed. The owner logs in with their username and password and clicks **Connect Google account** on the Account page; from then on Google signs them in too, and their password keeps working. The only exception is a registration that was never confirmed: it's deleted (whoever made it never proved they own the address) and the Google sign-up goes ahead.
- **Admins never use Google** (superusers and staff): they can't sign in or sign up with Google, the Account page doesn't offer *Connect Google account*, and the server refuses the link even if requested directly. If a Google user is later made staff or superuser, their Google sign-in stops working (*Admin accounts must log in with their username and password*); set them a password in `/admin` or with `python manage.py changepassword <username>`.
- **Admins don't confirm their email:** they're created from the terminal (`createsuperuser` or the Docker start-up), so their Account page shows no confirmation badge or button.
- Password login, registration and "Forgot password?" keep working for password accounts.

**Going live (HTTPS):** Google only accepts `http://` redirect URIs for `localhost`. On a real domain, serve the site over HTTPS, add the `https://` redirect URI in step 2.3, and add `ACCOUNT_DEFAULT_HTTP_PROTOCOL='https'` to `.env`. Behind a reverse proxy that terminates HTTPS, also set `SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')` in `settings.py`.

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
| Password-reset emails aren't sent | Check `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD`; Gmail requires an app password (see [Enabling emails](#enabling-emails)). The address entered must belong to an existing user. Check the spam folder. |
| `SMTPAuthenticationError: Username and Password not accepted` | You used your normal Gmail password, the app password still has spaces, or the app password was revoked. Create a new app password. |
| Submitting "Forgot password?" shows the 500 error page | Sending the email failed: the Gmail login was rejected or Gmail couldn't be reached. Check the two `EMAIL_*` values and your internet connection, then restart the server. |
| Google says `Error 400: redirect_uri_mismatch` | The address in the browser isn't registered. Add `http://<the-host-you-used>/accounts/google/login/callback/` exactly (`localhost` and `127.0.0.1` differ) under the OAuth client's *Authorised redirect URIs*. Changes can take a few minutes. |
| Google says `Access blocked` / "app has not completed verification" / `access_denied` | The consent screen is in *Testing* and this Google account isn't a test user. Add it under *Audience → Test users*, or publish the app. |
| No "Continue with Google" button | `GOOGLE_CLIENT_ID` or `GOOGLE_CLIENT_SECRET` is missing from `.env`, or the server wasn't restarted after adding them. |
| "Google sign-in failed" page | The client secret is wrong, the sign-in took too long, or the page was opened twice. Check both `GOOGLE_*` values and try again. |
| `relation "socialaccount_socialaccount" does not exist` | Run `python manage.py migrate` (allauth's tables are missing). |
| `relation "blog_likepost" does not exist` / `"blog_commentonpost" does not exist` | Run `python manage.py migrate` (the likes and comments tables are missing). |
| Registering says *We couldn't send the confirmation email* | Email isn't set up. Configure Gmail ([Enabling emails](#enabling-emails)) or, for development, set `EMAIL_BACKEND` to the console backend ([Developing without Gmail](#developing-without-gmail)). |
| Can't log in right after registering | The account isn't confirmed yet. Open the link in the email (check spam), or use *Resend the confirmation email* on the login page. With the console backend, the link is in the server terminal. |
| The confirmation link says *This link doesn't work* | It was already used, is older than 3 days, or `SECRET_KEY` changed. If you already confirmed, just log in; otherwise request a new link. |
| Google sign-in says *An account with this email already exists* | That email already has a blog account. Log in with its username and password, then use *Connect Google account* on the Account page. |
| Google sign-in says *Admin accounts must log in with their username and password* | Admins can't use Google. Log in with the password; if the account has none, set one with `python manage.py changepassword <username>`. |
