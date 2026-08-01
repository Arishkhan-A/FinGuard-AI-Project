"""Static, security, and model-artifact audit for the distributable package."""
from __future__ import annotations

import compileall
import json
from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "app.py",
    "requirements.txt",
    "README.md",
    "START_FINGUARD.bat",
    "RUN_TESTS.bat",
    "backend/config.py",
    "backend/database.py",
    "backend/security.py",
    "backend/services.py",
    "backend/ml_service.py",
    "frontend/pages/dashboard.py",
    "frontend/pages/intelligence.py",
    "frontend/pages/reports.py",
    "frontend/theme.py",
    "scripts/preflight.py",
    "scripts/test_turso_connection.py",
    "docs/SECURITY_AND_ARCHITECTURE.md",
    "docs/DEPLOYMENT_AND_OPERATIONS.md",
    "docs/BANK_DEMO_GUIDE.md",
    "docs/TEST_REPORT.md",
]

MODEL_FILES = [
    "expense_category_classifier.joblib",
    "monthly_expense_predictor.joblib",
    "savings_predictor.joblib",
    "financial_risk_classifier.joblib",
    "anomaly_detector.joblib",
]


def main() -> int:
    failures: list[str] = []

    for relative in REQUIRED_FILES:
        if not (ROOT / relative).exists():
            failures.append(f"Missing required file: {relative}")

    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8").lower()
    if "libsql==0.1.11" not in requirements:
        failures.append("Windows-compatible libsql dependency is missing")
    for legacy in (
        "pyturso",
        "sqlalchemy-libsql",
        "libsql-experimental",
        "pyargon2",
    ):
        if legacy in requirements:
            failures.append(f"Legacy or incompatible dependency remains: {legacy}")

    combined_source = "\n".join(
        path.read_text(encoding="utf-8")
        for folder in (ROOT / "backend", ROOT / "frontend")
        for path in folder.rglob("*.py")
    )
    forbidden_patterns = {
        "from turso.sqlalchemy": "obsolete Turso SQLAlchemy import",
        'size="anomaly_score"': "negative anomaly score used as marker size",
        "size='anomaly_score'": "negative anomaly score used as marker size",
    }
    for pattern, label in forbidden_patterns.items():
        if pattern in combined_source:
            failures.append(f"Found {label}: {pattern}")

    if not compileall.compile_dir(ROOT / "backend", quiet=1):
        failures.append("Backend Python compilation failed")
    if not compileall.compile_dir(ROOT / "frontend", quiet=1):
        failures.append("Frontend Python compilation failed")
    try:
        compile((ROOT / "app.py").read_text(encoding="utf-8"), "app.py", "exec")
    except SyntaxError as error:
        failures.append(f"app.py compilation failed: {error}")

    for name in MODEL_FILES:
        path = ROOT / "models" / name
        if not path.exists():
            failures.append(f"Missing model: {name}")
            continue
        try:
            joblib.load(path)
        except Exception as error:
            failures.append(f"Invalid model {name}: {type(error).__name__}")

    metadata = ROOT / "models" / "model_metadata.json"
    evaluation = ROOT / "models" / "model_evaluation_results.json"
    for path in (metadata, evaluation):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            if len(payload) != 5:
                failures.append(f"{path.name} must describe five models")
        except (OSError, json.JSONDecodeError):
            failures.append(f"Invalid JSON model document: {path.name}")

    forbidden_dirs = [ROOT / ".venv", ROOT / ".venv-wsl"]
    for directory in forbidden_dirs:
        if directory.exists():
            failures.append(f"Virtual environment must not be packaged: {directory.name}")

    secret_files = []
    for path in (ROOT / ".secrets").glob("*"):
        if path.is_file() and path.name != ".gitkeep":
            secret_files.append(path.name)
    if (ROOT / ".streamlit" / "secrets.toml").exists():
        secret_files.append(".streamlit/secrets.toml")
    if secret_files:
        failures.append("Runtime secrets are packaged: " + ", ".join(secret_files))

    packaged_databases = [
        path for path in ROOT.rglob("*.db") if ".venv" not in path.parts
    ]
    if packaged_databases:
        failures.append(
            "Runtime databases are packaged: "
            + ", ".join(str(path.relative_to(ROOT)) for path in packaged_databases)
        )

    log_files = [
        path for path in (ROOT / "logs").glob("*") if path.name != ".gitkeep"
    ]
    if log_files:
        failures.append("Runtime logs are packaged")

    if failures:
        print("AUDIT FAILED")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("AUDIT PASSED")
    print(f"- Required deliverables: {len(REQUIRED_FILES)}")
    print("- Python source compilation: passed")
    print(f"- ML model artifacts loaded: {len(MODEL_FILES)}")
    print("- Known chart-size and Turso compatibility regressions: absent")
    print("- Packaged secrets, databases, logs, and virtual environments: absent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
