# Deployment and Operations

## Supported Demonstration Runtime

- Windows 10 or 11
- Python 3.12 x64
- Streamlit
- Local SQLite or Turso Cloud

Python 3.14 is not recommended because the pinned Windows `libsql` package may not provide a compatible wheel.

## New Laptop Setup

1. Install Python 3.12 x64.
2. Extract the project ZIP.
3. Open the folder containing `app.py`.
4. Double-click `START_FINGUARD.bat`.
5. Add `.streamlit/secrets.toml` when using Turso.

Manual commands:

```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
python scripts\preflight.py
python -m streamlit run app.py
```

## Local SQLite Mode

Leave both values blank:

```toml
TURSO_DATABASE_URL = ""
TURSO_AUTH_TOKEN = ""
```

The application creates:

```text
data/finguard_ai.db
```

Local SQLite is appropriate for development and offline demonstration, not shared multi-user production.

## Turso Mode

Configure:

```toml
TURSO_DATABASE_URL = "libsql://..."
TURSO_AUTH_TOKEN = "..."
```

Run:

```powershell
.\.venv\Scripts\python.exe .\scripts\test_turso_connection.py
```

The application uses a local embedded replica and synchronizes it with the configured Turso database.

## Secrets

Required managed secrets:

```text
SECRET_KEY
HASH_PEPPER
FIELD_ENCRYPTION_KEY
ADMIN_EMAIL
ADMIN_PASSWORD
TURSO_DATABASE_URL
TURSO_AUTH_TOKEN
```

Rules:

- Never commit `.streamlit/secrets.toml`.
- Keep encryption keys stable after storing data.
- Use independent secrets for signing, peppering, and encryption.
- Rotate database tokens through the provider.
- Set `COOKIE_SECURE = true` and `APP_ENV = "production"` on HTTPS deployment.

## Administrator Login

The same sign-in page is used for users and administrators. After login, the Admin Portal appears only when the stored role is `ADMIN`.

If admin login fails:

1. Check `ADMIN_EMAIL` and `ADMIN_PASSWORD`.
2. Set `ADMIN_SYNC_PASSWORD = true`.
3. Stop the app.
4. Run:

```powershell
.\.venv\Scripts\python.exe .\scripts\preflight.py
```

5. Restart the app.

Preflight creates, promotes, unlocks, and synchronizes the configured admin account.

## Streamlit Community Cloud

1. Push the source to a private GitHub repository.
2. Create an app using `app.py`.
3. Select Python 3.12.
4. Paste secret values into the platform’s secrets settings.
5. Set:

```toml
APP_ENV = "production"
COOKIE_SECURE = true
```

6. Test Turso connectivity, user isolation, admin step-up, reports, and logout.

## Operational Commands

Start:

```powershell
.\.venv\Scripts\python.exe -m streamlit run .\app.py
```

Preflight:

```powershell
.\.venv\Scripts\python.exe .\scripts\preflight.py
```

Turso test:

```powershell
.\.venv\Scripts\python.exe .\scripts\test_turso_connection.py
```

Tests and audit:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe .\scripts\audit_project.py
```

Retrain demo models:

```powershell
.\.venv\Scripts\python.exe .\scripts\train_demo_models.py
```

Stop:

```text
Ctrl + C
```

## Common Errors

### `No module named sqlalchemy`, `dotenv`, `jwt`, or `streamlit`

Run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### `No matching distribution for libsql==0.1.11`

Verify:

```powershell
.\.venv\Scripts\python.exe --version
```

Use Python 3.12 x64 and recreate `.venv`.

### Negative Plotly marker size

The final project converts anomaly scores into a separate positive `marker_size`. Do not change chart code back to:

```python
size="anomaly_score"
```

### `No module named turso`

The project no longer uses `turso.sqlalchemy`. It uses the pinned `libsql` package through `backend/database.py`.

### Sidebar cannot reopen

The final theme keeps the Streamlit header, toolbar container, and both known collapsed-control selectors available.

## Backup Behaviour

- Local SQLite mode: a database-file backup can be generated.
- Turso mode: users download privacy-safe reports; platform-level backup is an administrator/provider operation.
