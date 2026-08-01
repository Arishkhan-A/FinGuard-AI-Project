"""Validate runtime configuration, storage, administrator access, and models."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import func, select

from backend.config import get_field_encryption_key, runtime_security_issues, settings
from backend.database import initialize_database, session_scope
from backend.ml_service import load_model_registry
from backend.models import User, UserRole, UserStatus
from backend.sqlite_manager import database_overview


def main() -> int:
    if sys.version_info[:2] != (3, 12):
        print(
            f"WARNING: This package is validated for Python 3.12 x64; "
            f"current runtime is {sys.version.split()[0]}."
        )

    for directory in (
        settings.data_dir,
        settings.backup_dir,
        settings.secret_dir,
        settings.log_dir,
        settings.model_dir,
        settings.user_model_dir,
        settings.report_dir,
    ):
        directory.mkdir(parents=True, exist_ok=True)

    get_field_encryption_key()

    try:
        initialize_database()
        overview = database_overview()
    except Exception as error:
        print(f"ERROR: Database initialization failed: {error}")
        if settings.is_turso:
            print(
                "Check .streamlit/secrets.toml, the Turso URL/token, "
                "Python 3.12 x64, and the libsql dependency."
            )
        return 3

    invalid_models = [
        row for row in load_model_registry() if row["Status"] != "Ready"
    ]
    if invalid_models:
        print("WARNING: Some ML model artifacts are missing or invalid:")
        for row in invalid_models:
            print(f" - {row['Artifact']}: {row['Status']}")

    admin_status = "not configured"
    if settings.admin_email and settings.admin_password:
        with session_scope() as session:
            user = session.scalar(
                select(User).where(func.lower(User.email) == settings.admin_email.lower())
            )
            if (
                user
                and user.role == UserRole.ADMIN
                and user.status == UserStatus.ACTIVE
            ):
                admin_status = "ready"
            else:
                admin_status = "configuration found, but account is not ready"

    findings = runtime_security_issues()
    if findings:
        print("SECURITY CONFIGURATION WARNINGS:")
        for finding in findings:
            print(f" - {finding}")

    print(f"Database mode: {overview['mode']}")
    print(
        f"Tables: {overview['tables']} | Rows: {overview['rows']} | "
        f"Integrity: {overview['integrity']}"
    )
    print(f"Administrator bootstrap: {admin_status}")
    print(f"ML artifacts ready: {5 - len(invalid_models)}/5")
    print("Preflight completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
