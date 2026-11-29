# Netwatch

Netwatch is a full-stack Django web application for home and small-office network owners who want to understand which registered devices are using unusually high amounts of data.

Owners record daily usage values manually or use clearly labelled sample data for demonstrations. Netwatch compares each device's usage with its own recent history and displays unusual-usage alerts. It is not a live router-monitoring, packet-inspection, or automatic device-blocking tool.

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
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation for this session, run:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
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
