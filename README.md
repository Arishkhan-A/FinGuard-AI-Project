# FinGuard AI — Personal Finance Intelligence Platform

<p align="center">
  <strong>Secure transaction ingestion, financial analytics, machine-learning insights, and explainable decision support.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Streamlit-Application-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Turso-Cloud%20Database-4FF8D2" alt="Turso">
  <img src="https://img.shields.io/badge/SQLAlchemy-ORM-D71F00" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/Scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white" alt="Scikit-learn">
  <img src="https://img.shields.io/badge/Security-Defense%20in%20Depth-1E8E5A" alt="Security">
</p>

## Executive Summary

FinGuard AI is a multi-user personal-finance intelligence application built with Python and Streamlit. It converts transaction files into dashboards, forecasts, risk indicators, anomaly insights, reports, and educational financial guidance.

The project is designed as a polished enterprise demonstration with a maintainable modular structure. It includes user isolation, an administrator portal, encrypted sensitive fields, secure password storage, cloud database support, audit logging, file validation, model evaluation documents, and automated tests.

> **Positioning:** This package is suitable for academic evaluation, portfolio demonstration, internal proof-of-concept review, and controlled product discovery. It is not a certified banking production system, is not affiliated with any bank, and must undergo independent security, legal, model-risk, and infrastructure validation before handling live banking data.

---

## Business Problem

Users make payments through UPI, cards, subscriptions, online shopping, and multiple bank accounts. Although banks provide transaction histories, users may still struggle to understand:

- Where their money is going
- Which categories and merchants drive spending
- Whether expenses are rising
- How much they are saving
- Which transactions differ from normal behaviour
- How upcoming spending may affect cash flow
- Which habits are weakening their financial health

FinGuard AI brings these questions into one authenticated workspace.

---

## Core Capabilities

### User and Account Management

- Secure registration and login
- Multiple bank-account profiles
- User-scoped data access
- Administrator role with password step-up verification
- Account lockout after repeated failed logins
- Automatic administrator bootstrap and repair from secure configuration
- Session expiry and inactivity timeout

### Transaction Ingestion

- CSV upload
- XLSX upload
- Text-based PDF parsing
- Manual transaction entry
- Column mapping for different statement formats
- File signature validation
- File-size and row-count limits
- XLSX archive inspection and macro rejection
- Duplicate transaction handling
- Transaction categorization and merchant inference

### Dashboard and Analytics

- Income, expense, savings, balance, health score, and transaction KPIs
- Account-wise and statement-wise views
- Date, category, merchant, and description filters
- Monthly income, expense, and savings trends
- Category distribution and Pareto analysis
- Payment-mode and merchant analysis
- Weekday and time-based spending patterns
- Cash-flow and reported-balance trends
- Interactive Plotly charts with downloadable images

### Machine Learning

- Expense forecasting
- Savings estimation
- Transaction-category classification
- Financial-risk classification
- Isolation Forest anomaly detection
- Algorithm comparison and evaluation metrics
- Confusion matrices
- Per-user runtime model artifacts
- Five bundled demonstration models trained from the included synthetic dataset

### Financial Intelligence

- Financial Health Score from 0 to 100
- Personalized savings and budget suggestions
- Subscription candidate identification
- Expense-reduction simulator
- Educational investment allocation ideas
- Goal, horizon, and risk-preference settings

### Reports and Data Ownership

- CSV transaction export
- Excel dashboard export
- PDF financial report
- Privacy-safe personal data export
- Local SQLite backup in local mode
- Cloud-safe export guidance in Turso mode
- Permanent account-data deletion

---

## Security Controls Implemented

| Area | Implementation |
|---|---|
| Password storage | Argon2id with unique salt and server-side pepper |
| Sensitive fields | AES-256-GCM authenticated encryption |
| Authentication | Signed JWT stored in server-side Streamlit session state |
| Session security | Absolute token expiry and inactivity timeout |
| Admin security | Role checks plus time-limited password step-up verification |
| Brute-force protection | Failed-attempt tracking and temporary account lockout |
| Authorization | User ID ownership filtering in service/database operations |
| Auditability | Login, failure, lockout, admin, report, and database actions logged |
| File security | Extension, signature, size, archive, macro, and row-limit checks |
| Export security | Sensitive-column exclusion and spreadsheet-formula neutralization |
| Secret handling | `.streamlit/secrets.toml` excluded from Git |
| Admin privacy | Masked identifiers and privacy-safe database previews |

See [`docs/SECURITY_AND_ARCHITECTURE.md`](docs/SECURITY_AND_ARCHITECTURE.md) for the threat model, architecture, control boundaries, and production gaps.

---

## System Architecture

```text
+------------------------------------------------------------------+
|                      Streamlit User Interface                    |
| Auth | Dashboard | Upload | Analytics | Predictions | Reports   |
+-------------------------------+----------------------------------+
                                |
                                v
+------------------------------------------------------------------+
|                  Application and Service Layer                   |
| Validation | Access Control | Audit | Reporting | Preferences    |
+-------------------------+------------------+---------------------+
                          |                  |
                          v                  v
+--------------------------------+  +------------------------------+
| Financial Analytics           |  | Machine Learning             |
| Pandas | NumPy | KPIs          |  | Forecasting | Classification|
| Categories | Cash Flow        |  | Risk | Isolation Forest      |
+-------------------------+------+  +----------------------+-------+
                          |                                |
                          +---------------+----------------+
                                          |
                                          v
+------------------------------------------------------------------+
|                 SQLAlchemy Data Access Layer                     |
+-------------------------------+----------------------------------+
                                |
                  +-------------+-------------+
                  |                           |
                  v                           v
+--------------------------------+  +------------------------------+
| Local SQLite                   |  | Turso Cloud / libSQL         |
| Development and offline demo   |  | Shared deployment database   |
+--------------------------------+  +------------------------------+
```

---

## Machine-Learning Artifacts

The package contains five reproducible demonstration artifacts:

```text
models/expense_category_classifier.joblib
models/monthly_expense_predictor.joblib
models/savings_predictor.joblib
models/financial_risk_classifier.joblib
models/anomaly_detector.joblib
```

Training data:

```text
datasets/FinGuard_Transactions_10000.csv
```

Rebuild the artifacts:

```powershell
.\.venv\Scripts\python.exe .\scripts\train_demo_models.py
```

Evaluation and model-governance notes:

```text
models/MODEL_EVALUATION.md
models/model_evaluation_results.json
models/model_metadata.json
```

The included labels and data are synthetic. Risk and anomaly outputs are indicators for review, not fraud determinations.

---

## Project Structure

```text
FinGuard_AI_Bank_Demo_Ready/
│
├── app.py
├── README.md
├── requirements.txt
├── START_FINGUARD.bat
├── RUN_TESTS.bat
├── TEST_TURSO_CONNECTION.bat
│
├── backend/
│   ├── analytics.py
│   ├── config.py
│   ├── data_processing.py
│   ├── database.py
│   ├── eda.py
│   ├── ml_service.py
│   ├── models.py
│   ├── reporting.py
│   ├── security.py
│   ├── services.py
│   ├── sqlite_manager.py
│   └── validation.py
│
├── frontend/
│   ├── charting.py
│   ├── components.py
│   ├── theme.py
│   └── pages/
│       ├── auth.py
│       ├── budget.py
│       ├── dashboard.py
│       ├── data.py
│       ├── intelligence.py
│       ├── profile.py
│       ├── reports.py
│       └── storage.py
│
├── scripts/
│   ├── audit_project.py
│   ├── generate_key.py
│   ├── migrate_sqlite_to_turso.py
│   ├── preflight.py
│   ├── test_turso_connection.py
│   └── train_demo_models.py
│
├── models/
├── datasets/
├── database/
├── notebooks/
├── tests/
└── docs/
```

The code is intentionally modular: interface changes are under `frontend`, business logic is under `backend`, and configuration is centralized in `backend/config.py`. This keeps changes quick without placing the entire application in one unmaintainable file.

---

## Windows Quick Start

### Requirements

- Windows 10 or 11
- Python 3.12, 64-bit
- Internet access for first dependency installation

### One-Click Setup

Double-click:

```text
START_FINGUARD.bat
```

The launcher:

1. Confirms Python 3.12 x64
2. Creates `.venv`
3. Installs dependencies
4. Runs preflight checks
5. Opens the application at `http://127.0.0.1:8501`

### Manual Setup

```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
python scripts\preflight.py
python -m streamlit run app.py
```

---

## Turso Cloud Configuration

Copy:

```text
.streamlit/secrets.toml.example
```

as:

```text
.streamlit/secrets.toml
```

Configure:

```toml
TURSO_DATABASE_URL = "libsql://your-database.turso.io"
TURSO_AUTH_TOKEN = "your-read-write-token"

SECRET_KEY = "a-long-independent-random-secret"
HASH_PEPPER = "a-different-long-random-secret"
FIELD_ENCRYPTION_KEY = "generated-fernet-compatible-key"

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "StrongAdministratorPassword@123"
ADMIN_SYNC_PASSWORD = true

COOKIE_SECURE = false
APP_ENV = "development"
```

Generate an encryption key:

```powershell
.\.venv\Scripts\python.exe .\scripts\generate_key.py
```

Test Turso:

```powershell
.\.venv\Scripts\python.exe .\scripts\test_turso_connection.py
```

### Administrator Login Repair

The configured `ADMIN_EMAIL` is authoritative. During initialization, FinGuard will:

- Create the account if it does not exist
- Promote an existing account to `ADMIN`
- Unlock and reactivate the configured account
- Synchronize its password when `ADMIN_SYNC_PASSWORD = true`

After changing administrator secrets, restart the application or run:

```powershell
.\.venv\Scripts\python.exe .\scripts\preflight.py
```

---

## Testing and Audit

Run:

```text
RUN_TESTS.bat
```

or:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe .\scripts\audit_project.py
```

The audit checks:

- Python source compilation
- Required project files
- Five loadable ML artifacts
- Absence of packaged secrets, databases, logs, and virtual environments
- Absence of obsolete Turso imports
- Absence of the negative Plotly anomaly-size regression

See [`docs/TEST_REPORT.md`](docs/TEST_REPORT.md) for the validation scope and limitations.

---

## Demonstration Guide

Use [`docs/BANK_DEMO_GUIDE.md`](docs/BANK_DEMO_GUIDE.md) for:

- Recommended presentation flow
- Live-demo sequence
- Security talking points
- Model-risk explanations
- Expected evaluator questions
- Claims that must be avoided

---

## Deployment

For Streamlit Community Cloud:

1. Push the source code to a private GitHub repository.
2. Do not commit `.streamlit/secrets.toml`.
3. Create a Streamlit application with `app.py` as the entry point.
4. Select Python 3.12.
5. Add the secret values in the deployment settings.
6. Set `APP_ENV = "production"` and `COOKIE_SECURE = true`.
7. Test user isolation, admin access, exports, and Turso synchronization.

Detailed instructions are in [`docs/DEPLOYMENT_AND_OPERATIONS.md`](docs/DEPLOYMENT_AND_OPERATIONS.md).

---

## Production Readiness Boundary

Before a regulated financial institution can use the system with real customer data, the following are still required:

- Enterprise identity provider, SSO, and MFA
- Managed KMS/HSM key custody and rotation
- Independent penetration testing
- Secure code and dependency scanning in CI/CD
- SIEM integration and immutable security logs
- Formal privacy impact assessment
- Data-retention and deletion policies
- Disaster recovery and regional resilience
- Model validation, drift monitoring, bias review, and governance approval
- Regulatory, legal, procurement, and third-party risk reviews
- Production-grade infrastructure, WAF, network segmentation, and monitoring

These gaps are documented rather than hidden. The package is a serious proof of concept, not a claim of banking certification.

---

## Author

**Arish Khan A**  
B.Sc. Computer Science Graduate  
Interests: Python, Data Analytics, Machine Learning, Artificial Intelligence, FinTech, Web Applications, and Cybersecurity.

---

<p align="center">
  <strong>FinGuard AI turns transaction history into understandable insights, reviewable predictions, and better financial decisions.</strong>
</p>
