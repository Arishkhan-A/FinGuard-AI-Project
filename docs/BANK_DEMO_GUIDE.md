# Enterprise Bank Demo Guide

## Positioning

Present FinGuard AI as:

> “A security-conscious personal-finance intelligence proof of concept that demonstrates how transaction data can be transformed into explainable insights, predictions, and review workflows.”

Do not claim that the project is affiliated with, approved by, certified by, or ready for direct production use at any bank.

## Recommended 10-Minute Demonstration

### 1. Problem and Value — 60 seconds

Explain that digital transactions are easy to make but difficult for users to interpret across accounts, merchants, categories, subscriptions, and time periods.

Value statement:

> “FinGuard AI does not merely list transactions. It converts them into understandable financial behaviour, reviewable risk indicators, and personalized actions.”

### 2. Authentication and Security — 60 seconds

Show:

- User login
- Password-hidden fields
- Role-based menu
- Session timeout message
- Administrator step-up prompt, without revealing the password

Say:

> “Sensitive fields are encrypted, passwords use Argon2id with a server-side pepper, user records are ownership-scoped, and sensitive administrator views require recent password re-verification.”

### 3. Upload and Data Quality — 90 seconds

Upload the included sample or 10,000-row synthetic CSV.

Show:

- Bank-account selection
- Column mapping
- Validation preview
- Income and expense counts
- Duplicate handling

Say:

> “The import layer validates format, file signature, size, archive expansion, row limits, dates, and amounts before data is persisted.”

### 4. Dashboard and Analytics — 120 seconds

Show:

- KPIs
- Account/statement scope
- Date and category filters
- Monthly trend
- Category analysis
- Merchant analysis
- Cash-flow trend

Emphasize that charts are interactive and downloadable.

### 5. Machine Learning — 120 seconds

Show:

- Prediction readiness
- Expense and savings forecast
- Model comparison for an admin
- Financial-risk classification
- Unusual activity chart

Say:

> “The application separates the anomaly score from the visualization marker size, so negative model scores remain analytically correct while charts remain valid.”

Model-governance statement:

> “These are synthetic-data demonstration models. In a production bank environment, they would require approved data, independent validation, drift monitoring, and a human-review process.”

### 6. Financial Health and Advisor — 60 seconds

Show:

- Health score
- Component contributions
- Subscription alerts
- Expense-reduction simulator
- Educational investment scenario

Explain that the guidance is educational and not regulated investment advice.

### 7. Reports and Data Ownership — 60 seconds

Generate:

- CSV
- Excel dashboard
- PDF report

Mention that exports remove sensitive fields and neutralize spreadsheet formulas.

### 8. Administrator and Audit — 60 seconds

Show the privacy-safe admin portal:

- User and account counts
- Masked user details
- Bank and statement activity
- Audit events
- Database integrity status

Do not show real secrets, full account numbers, PAN, phone, address, or tokens.

## Strong Talking Points

- Modular Python architecture
- Centralized configuration
- Turso and local SQLite modes
- User-level data isolation
- Encrypted sensitive fields
- Secure file ingestion
- Explainable ML evaluation
- Privacy-safe exports
- Audit logging
- Clear production-readiness roadmap

## Questions You May Receive

### “Is this ready for a bank production environment?”

Answer:

> “It is a robust proof of concept, not a certified production banking platform. The next phase would add enterprise SSO and MFA, managed keys, independent penetration testing, SIEM integration, immutable audit logs, formal model governance, and regulatory review.”

### “Can the anomaly model confirm fraud?”

Answer:

> “No. It identifies statistical outliers for investigation. Fraud determination requires additional signals, approved models, case management, and human review.”

### “How is customer data separated?”

Answer:

> “Normal-user queries are scoped by the authenticated user ID. Administrator access is role-restricted, password-step-up protected, privacy-safe by default, and audited.”

### “Why Turso?”

Answer:

> “It provides a lightweight shared database for the demonstration while retaining SQLite-compatible development. An enterprise deployment could replace the data layer behind SQLAlchemy without rewriting the application interface.”

### “Why Streamlit?”

Answer:

> “It enables rapid validation of analytics and workflow design. For enterprise scale, the same services and model logic can be exposed through an approved API and integrated into the bank’s standard web platform.”

### “How can changes be made quickly?”

Answer:

> “Configuration is centralized, presentation logic is separated from business services, and the database is accessed through SQLAlchemy. A requested chart, field, or rule can be changed in the relevant module without modifying the entire system.”

## Demo Safety Checklist

Before the meeting:

- Use only synthetic data
- Verify admin login
- Run `RUN_TESTS.bat`
- Run `TEST_TURSO_CONNECTION.bat`
- Keep the 10,000-row dataset ready
- Preload a user account and bank profile
- Close any terminals that display paths or environment values
- Do not open `secrets.toml`
- Confirm every main page loads
- Keep a local SQLite fallback in case the network fails
