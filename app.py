from __future__ import annotations

import time

import streamlit as st

from backend.config import settings
from backend.database import initialize_database, session_scope
from backend.logging_config import configure_logging
from backend.models import User, UserStatus
from backend.security import create_access_token, decode_access_token, verify_password
from backend.services import log_audit
from frontend.components import brand
from frontend.pages.auth import render_auth_page
from frontend.pages.budget import render_budget_page
from frontend.pages.dashboard import render_analytics_page, render_dashboard_page
from frontend.pages.data import render_data_page
from frontend.pages.intelligence import (
    render_advisor_page,
    render_health_page,
    render_investment_page,
    render_predictions_page,
)
from frontend.pages.profile import render_profile_page
from frontend.pages.reports import (
    render_admin_page,
    render_reports_page,
    render_settings_page,
)
from frontend.pages.storage import (
    render_my_data_page,
    render_sqlite_admin_console,
)
from frontend.theme import apply_theme

st.set_page_config(
    page_title="FinGuard AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"Get Help": None, "Report a bug": None, "About": None},
)
configure_logging()


@st.cache_resource(show_spinner=False)
def initialize_application() -> bool:
    initialize_database()
    return True


@st.cache_data(ttl=30, show_spinner=False, max_entries=100)
def _session_identity(user_id: int) -> tuple[str, str, str, str] | None:
    with session_scope() as session:
        user = session.get(User, user_id)
        if not user:
            return None
        return (
            user.full_name,
            user.email,
            user.role.value,
            user.status.value,
        )


def initialize_state() -> None:
    defaults = {
        "authenticated": False,
        "auth_token": "",
        "user_id": None,
        "user_name": "",
        "user_email": "",
        "user_role": "USER",
        "active_page": "Dashboard",
        "last_activity_at": 0.0,
        "admin_step_up_until": 0.0,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _clear_session() -> None:
    st.cache_data.clear()
    st.session_state.clear()


def refresh_authenticated_session() -> bool:
    """Validate the signed server-side session token on every rerun."""
    user_id = st.session_state.get("user_id")
    token = st.session_state.get("auth_token")
    if not st.session_state.get("authenticated") or not user_id or not token:
        return False

    try:
        payload = decode_access_token(str(token))
        if int(payload.get("sub", 0)) != int(user_id):
            raise ValueError("Session identity mismatch")
    except Exception:
        _clear_session()
        return False

    now = time.time()
    last_activity = float(st.session_state.get("last_activity_at") or now)
    if now - last_activity > settings.session_idle_minutes * 60:
        _clear_session()
        return False

    identity = _session_identity(int(user_id))
    if not identity or identity[3] != UserStatus.ACTIVE.value:
        _clear_session()
        return False

    token_role = str(payload.get("role", "")).upper()
    if token_role and token_role != identity[2].upper():
        # The role may have changed after the token was issued. Reissue safely.
        st.session_state.auth_token = create_access_token(int(user_id), identity[2])

    # Refresh a token shortly before expiry while the session remains active.
    expires_at = float(payload.get("exp", 0) or 0)
    if expires_at and expires_at - now < 300:
        st.session_state.auth_token = create_access_token(int(user_id), identity[2])

    (
        st.session_state.user_name,
        st.session_state.user_email,
        st.session_state.user_role,
        _,
    ) = identity
    st.session_state.last_activity_at = now
    return True


def logout() -> None:
    user_id = st.session_state.get("user_id")
    if user_id:
        try:
            with session_scope() as session:
                log_audit(
                    session,
                    "LOGOUT",
                    int(user_id),
                    "USER",
                    str(user_id),
                )
        except Exception:
            pass
    _clear_session()
    st.rerun()


def _pages() -> list[str]:
    pages = [
        "Dashboard",
        "Profile & Accounts",
        "Upload & Transactions",
        "Analytics",
        "Budgets",
        "Predictions",
        "Financial Health",
        "AI Advisor",
        "Investment Ideas",
        "Reports",
        "My Stored Data",
        "Settings",
    ]
    if st.session_state.user_role == "ADMIN":
        pages.extend(["Admin Portal", "Database Console"])
    return pages


def _display_name(page: str) -> str:
    return {
        "Profile & Accounts": "👤 Profile & Accounts",
        "Upload & Transactions": "💳 Upload & Transactions",
        "Dashboard": "🏠 Dashboard",
        "Analytics": "📊 Analytics",
        "Budgets": "🎯 Budgets",
        "Predictions": "🔮 Predictions",
        "Financial Health": "💚 Financial Health",
        "AI Advisor": "🧠 AI Advisor",
        "Investment Ideas": "📈 Investment Ideas",
        "Reports": "🧾 Reports",
        "My Stored Data": "🗂️ My Stored Data",
        "Settings": "⚙️ Settings",
        "Admin Portal": "🛡️ Admin Portal",
        "Database Console": "🗄️ Database Console",
    }.get(page, page)


def render_sidebar_navigation() -> str:
    pages = _pages()
    current = (
        st.session_state.active_page
        if st.session_state.active_page in pages
        else "Dashboard"
    )

    with st.sidebar:
        brand()
        st.markdown("---")
        st.markdown(f"**{st.session_state.user_name}**")
        st.caption(st.session_state.user_email)
        st.caption(f"Access level: {st.session_state.user_role.title()}")
        selected = st.radio(
            "Navigation",
            pages,
            index=pages.index(current),
            format_func=_display_name,
            key="sidebar_navigation",
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.caption(
            f"Session timeout: {settings.session_idle_minutes} minutes of inactivity"
        )
        if st.button("Logout", type="primary", width="stretch"):
            logout()

    if selected != st.session_state.active_page:
        st.session_state.active_page = selected
        st.rerun()
    return st.session_state.active_page


def require_admin_step_up(user_id: int) -> bool:
    """Require recent password verification before sensitive admin views."""
    now = time.time()
    if float(st.session_state.get("admin_step_up_until") or 0) > now:
        return True

    st.warning(
        "Administrator re-verification is required before viewing sensitive "
        "operational data. This authorization is valid for a limited time."
    )
    with st.form("admin_step_up_form"):
        password = st.text_input("Confirm administrator password", type="password")
        submitted = st.form_submit_button(
            "Verify administrator access",
            type="primary",
            width="stretch",
        )

    if not submitted:
        return False

    verified = False
    with session_scope() as session:
        user = session.get(User, int(user_id))
        verified = bool(
            user
            and user.role.value == "ADMIN"
            and user.status.value == "ACTIVE"
            and verify_password(password, user.password_hash)
        )
        log_audit(
            session,
            "ADMIN_STEP_UP_SUCCESS" if verified else "ADMIN_STEP_UP_FAILED",
            int(user_id),
            "USER",
            str(user_id),
        )

    if not verified:
        st.error("Administrator verification failed.")
        return False

    st.session_state.admin_step_up_until = (
        now + settings.admin_step_up_minutes * 60
    )
    st.success("Administrator access verified.")
    st.rerun()
    return False


def main() -> None:
    apply_theme()
    initialize_state()
    initialize_application()

    if not st.session_state.authenticated or not refresh_authenticated_session():
        render_auth_page()
        return

    page = render_sidebar_navigation()
    user_id = int(st.session_state.user_id)

    routes = {
        "Dashboard": lambda: render_dashboard_page(
            user_id,
            st.session_state.user_name,
        ),
        "Profile & Accounts": lambda: render_profile_page(user_id),
        "Upload & Transactions": lambda: render_data_page(user_id),
        "Analytics": lambda: render_analytics_page(user_id),
        "Budgets": lambda: render_budget_page(user_id),
        "Predictions": lambda: render_predictions_page(user_id),
        "Financial Health": lambda: render_health_page(user_id),
        "AI Advisor": lambda: render_advisor_page(user_id),
        "Investment Ideas": lambda: render_investment_page(user_id),
        "Reports": lambda: render_reports_page(
            user_id,
            st.session_state.user_name,
        ),
        "My Stored Data": lambda: render_my_data_page(user_id),
        "Settings": lambda: render_settings_page(user_id),
    }

    if page in {"Admin Portal", "Database Console"}:
        if st.session_state.user_role != "ADMIN":
            st.error("Administrator access is required.")
            return
        if not require_admin_step_up(user_id):
            return
        if page == "Admin Portal":
            render_admin_page(user_id)
        else:
            render_sqlite_admin_console(user_id)
        return

    routes.get(page, routes["Dashboard"])()


if __name__ == "__main__":
    main()
