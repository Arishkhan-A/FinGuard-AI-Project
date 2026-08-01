from __future__ import annotations

from datetime import datetime

from sqlalchemy import select

from backend.database import initialize_database, session_scope
from backend.models import AuditLog, Transaction
from backend.services import add_transaction, list_transactions, register_user


def test_user_transaction_isolation_and_audit_logs():
    initialize_database()
    with session_scope() as session:
        first = register_user(session, "First Demo User", "first.isolation@example.com", "Strong@123")
        second = register_user(session, "Second Demo User", "second.isolation@example.com", "Strong@123")
        session.flush()
        add_transaction(session, first.id, {"transaction_date": datetime(2026, 1, 1), "description": "First salary", "transaction_type": "INCOME", "amount": 50000, "category": "Salary", "transaction_id": "ISO-FIRST"})
        add_transaction(session, second.id, {"transaction_date": datetime(2026, 1, 2), "description": "Second salary", "transaction_type": "INCOME", "amount": 60000, "category": "Salary", "transaction_id": "ISO-SECOND"})
        session.flush()
        first_rows = list_transactions(session, first.id)
        second_rows = list_transactions(session, second.id)
        assert len(first_rows) == 1 and first_rows[0].user_id == first.id
        assert len(second_rows) == 1 and second_rows[0].user_id == second.id
        assert first_rows[0].transaction_id_encrypted != "ISO-FIRST"
        assert session.scalar(select(AuditLog).where(AuditLog.user_id == first.id)) is not None
        assert session.scalar(select(Transaction).where(Transaction.user_id == first.id, Transaction.user_id == second.id)) is None


def test_admin_bootstrap_repairs_existing_account(monkeypatch):
    """Configured admin identity is promoted, unlocked, and password-synced."""
    from types import SimpleNamespace

    from sqlalchemy import select

    from backend.models import AuditLog, UserRole, UserStatus
    from backend.security import verify_password
    from backend.services import seed_admin_from_environment

    initialize_database()
    admin_email = "admin.bootstrap@example.com"
    configured_password = "NewAdmin@12345"

    monkeypatch.setattr(
        "backend.services.settings",
        SimpleNamespace(
            admin_email=admin_email,
            admin_password=configured_password,
            admin_sync_password=True,
        ),
    )

    with session_scope() as session:
        user = register_user(
            session,
            "Existing Demo User",
            admin_email,
            "OldUser@12345",
        )
        user.status = UserStatus.LOCKED
        user.failed_login_attempts = 5
        user.locked_until = datetime(2026, 12, 31)
        session.flush()

        seed_admin_from_environment(session)
        session.flush()

        assert user.role == UserRole.ADMIN
        assert user.status == UserStatus.ACTIVE
        assert user.failed_login_attempts == 0
        assert user.locked_until is None
        assert verify_password(configured_password, user.password_hash)
        assert session.scalar(
            select(AuditLog).where(
                AuditLog.user_id == user.id,
                AuditLog.action == "ADMIN_BOOTSTRAP_REPAIRED",
            )
        ) is not None
