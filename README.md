# Netwatch

Netwatch is a full-stack Django web application for home and small-office network owners who want to understand which registered devices are using unusually high amounts of data.

Owners record daily usage values manually or use clearly labelled sample data for demonstrations. Netwatch compares each device's usage with its own recent history and displays unusual-usage alerts. It is not a live router-monitoring, packet-inspection, or automatic device-blocking tool.

## Live deployment

- **Deployment URL:** https://netwatch-sunio-sam-nicole-g2.onrender.com/
- **GitHub repository:** https://github.com/zaine-bit/Netwatch-Sunio-Sam-Nicole-G2

The application is hosted on Render and uses Supabase PostgreSQL for its database. The live service may take a little time to respond after a period of inactivity on the free hosting tier.

## Demo accounts

The following accounts are provided for evaluation of the deployed application. Sign in using either the email address or username.

| Role | Login email | Test password |
|---|---|---|
| Network Owner | zainezira@gmail.com | IMALLALONE711 |
| Administrator | zirazaine@gmail.com | IMALLALONE711 |

These are demonstration credentials only. Do not reuse these passwords for personal accounts or store real personal information in the demo accounts. Change or disable the demo credentials after the evaluation period.

## Technology stack

- Backend: Python and Django
- Frontend: Django Templates (server-rendered HTML)
- Database: Supabase (managed PostgreSQL)
- Application accounts: Custom Netwatch `accounts.Account` model and session-based login
- Password security: Django password validation and secure password hashing/checking utilities
- Configuration: Environment variables loaded from a local `.env` file

## Development status

### Phase 1 — Account feature

Implemented:
- Custom account registration with username and email validation
- Login and logout using the Netwatch account system
- Secure password hashing and password validation using Django utilities
- Role-based dashboards for Network Owners and Administrators
- Protected pages and profile management

Netwatch users are stored in the custom `accounts.Account` model. Django's built-in `User` model is not used for Netwatch account login.

### Phase 2 — Network usage features

Implemented:
- Device registration, listing, editing, and soft removal
- MAC address validation and uniqueness checks
- Daily usage recording per device and usage history
- Validation for non-negative usage and prevention of future-dated records
- Automatic unusual-usage alerts when a device's daily usage is strictly greater than twice its average usage over the previous seven calendar days
- An alert center with Unread and Acknowledged statuses
- Network Owner dashboard summaries and in-app unread-alert notifications
- Owner-scoped access to devices, usage records, and alerts

Usage values are manually entered or simulated for demonstration. The application does not collect live traffic from routers or automatically block devices.

### Phase 3 — Validation, security, and data-integrity hardening

Implemented:
- Strengthened server-side form validation and user-facing validation feedback
- Custom 404 and 500 error pages
- Login and role checks for protected pages, with ownership checks to prevent access to another user's records
- POST-only handling for data-changing actions such as logout, device removal, and alert acknowledgement
- Database-level integrity constraints, including non-negative usage values
- Transaction handling for multi-step usage and alert creation
- Automated tests for validation, access control, error handling, and database integrity

See the [PD3 hardening report](docs/Netwatch-Sunio-Sam-Nicole-C-G2-PD3.pdf) for the checklist, test results, evidence screenshots, and remaining tasks.

## Project documentation

Project reports and supporting documents are stored in `docs/`:

- [PD2 Report](docs/Netwatch-Sunio-Sam-Nicole-G2-PD2.pdf)
- [PD3 Hardening Report](docs/Netwatch-Sunio-Sam-Nicole-C-G2-PD3.pdf)
- [Final PD4 Software Design Document (PDF)](docs/Netwatch-Sunio-Sam-Nicole-C-G2-SDD.pdf)

## Deploying on Render

The production service uses the same Django project and Supabase PostgreSQL database.

1. Create a **Web Service** in Render and connect this GitHub repository.
2. Select the `main` branch and choose the Python runtime.
3. Set the build command:

   ```bash
   pip install -r requirements.txt && python manage.py collectstatic --no-input
   ```

4. Set the start command:

   ```bash
   python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
   ```

5. Add the following environment variables in the Render service settings. Use the values from your own Django and Supabase configuration; never commit secret values.

   | Variable | Description |
   |---|---|
   | `SECRET_KEY` | A strong, unique Django secret key |
   | `DEBUG` | Set to `False` |
   | `ALLOWED_HOSTS` | Include the Render service hostname |
   | `CSRF_TRUSTED_ORIGINS` | The HTTPS Render service URL |
   | `SECURE_SSL_REDIRECT` | Set to `True` |
   | `DB_NAME` | Supabase database name |
   | `DB_USER` | Supabase database username |
   | `DB_PASSWORD` | Supabase database password |
   | `DB_HOST` | Supabase connection host |
   | `DB_PORT` | Supabase connection port |
   | `DB_SSLMODE` | Set to `require` |

6. Deploy the service and confirm that the deployment finishes successfully.
7. Open the public HTTPS URL and verify the login, role dashboards, device and usage features, alert generation, and custom 404 page.

## Supabase database setup

1. Create a project in Supabase.
2. In the Supabase Dashboard, open Project Settings → Database.
3. Choose the Session Pooler connection details.
4. Copy the host, port, database name, username, and password into your local `.env` file.
5. Copy `.env.example` to `.env` in the project root (beside `manage.py`).
6. Set a strong Django `SECRET_KEY` and the Supabase connection values. Keep `DB_SSLMODE=require`.

The example values in `.env.example` are placeholders. Never share or commit your local `.env` file, database password, or Django secret key.

## Local setup (Windows PowerShell)

1. Install Python 3.11+ and Git.
2. Clone the repository and enter its directory.
3. Switch to the integration branch and get the latest changes:

   ```powershell
   git switch develop
   git pull origin develop
   ```

4. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\\.venv\\Scripts\\Activate.ps1
   ```

   If PowerShell blocks activation for this session, run:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\\.venv\\Scripts\\Activate.ps1
   ```

5. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

   If you use `uv`, use your existing `uv` environment and dependency workflow.

6. Create and configure your local environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

7. After confirming the database migration state for your environment, run the checks and tests:

   ```powershell
   python manage.py check
   python manage.py makemigrations --check --dry-run
   python manage.py test --keepdb
   ```

8. Start the development server:

   ```powershell
   python manage.py runserver
   ```

Stop the server with Ctrl+C in the terminal where it is running.

## Running the automated tests

Run the following commands from the project root after configuring your `.env` file and installing the requirements:

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --keepdb
```

The test suite covers account registration and authentication, role-based access, device ownership, usage validation and recording, alert generation and acknowledgement, custom error pages, and database integrity. `--keepdb` reuses the test database, which can avoid PostgreSQL test-database teardown issues with pooled connections.

## Security notes

- Never commit `.env`, database passwords, Supabase service-role keys, or Django secret keys.
- `.env.example` must contain placeholders only.
- Django connects to Supabase PostgreSQL using SSL; SQLite is not configured as a fallback.
- Supabase provides the hosted PostgreSQL database; it is not the Netwatch account-authentication provider.
