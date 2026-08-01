# Security and Architecture

## Security Position

FinGuard AI is engineered as a defense-in-depth proof of concept for sensitive financial analytics. It demonstrates secure design practices but does not claim regulatory certification or bank-production approval.

The security baseline is informed by:

- OWASP Application Security Verification Standard 5.0, with Level 2-oriented controls
- NIST Secure Software Development Framework, SP 800-218
- OWASP Password Storage guidance for Argon2id
- Least-privilege and privacy-by-design principles

## Trust Boundaries

```text
Untrusted user input
    |
    v
Upload and form validation
    |
    v
Authenticated application session
    |
    v
Service-layer ownership checks
    |
    v
SQLAlchemy parameterized database operations
    |
    v
Encrypted sensitive fields / user-scoped records
```

## Implemented Controls

### Identity and Authentication

- Argon2id password hashes
- Per-password salt provided by Argon2
- Server-side HMAC pepper before Argon2 hashing
- Legacy hash migration after successful login
- Signed JWT session identity
- Token issuer, audience, expiry, type, and unique ID validation
- Session inactivity timeout
- Five-attempt temporary account lockout
- Administrator role repair from controlled secrets
- Administrator password step-up for sensitive pages

### Authorization

- Normal users are restricted by authenticated `user_id`
- Ownership checks are performed in service functions
- Administrator pages require both role validation and step-up verification
- Database table names are allow-listed before dynamic administrative queries
- Sensitive admin pages use privacy-safe views

### Cryptography

- AES-256-GCM for sensitive profile and account fields
- Unique 96-bit nonce per encrypted value
- Authenticated additional data binds ciphertext to the application format
- Legacy Fernet read compatibility for existing data
- Secret keys remain outside source control

### File and Input Security

- Allowed file formats: CSV, XLSX, and text-based PDF
- File-size limit
- Row-count limit
- CSV binary-content rejection
- XLSX ZIP signature validation
- XLSX expansion-size protection
- Macro and executable-content rejection
- PDF signature validation
- Date, amount, account number, IFSC, PAN, email, and phone validation
- Duplicate import controls

### Logging and Audit

The following events are recorded without passwords, tokens, account numbers, or decrypted identifiers:

- Registration
- Successful and failed login
- Unknown-email login attempts using a deterministic hash
- Account lockout
- Logout
- Administrator bootstrap and repair
- Administrator step-up success and failure
- Report generation
- User drilldown access
- Database integrity and maintenance actions

### Export Security

- Sensitive columns are removed
- Account numbers and identifiers are masked
- Encrypted fields are not displayed in the database console
- CSV and Excel formula injection is neutralized
- Raw cloud database files are not downloadable by users

## Data Model

Principal tables:

```text
users
user_profiles
user_preferences
bank_accounts
statement_imports
categories
transactions
budgets
predictions
reports
audit_logs
```

Foreign keys and ownership relationships isolate user data. The application uses encrypted columns for sensitive values and hashes for matching or duplicate detection.

## Threat Model Summary

| Threat | Current Mitigation | Production Requirement |
|---|---|---|
| Credential stuffing | Lockout, Argon2id | MFA, identity provider, bot protection |
| Database theft | Field encryption, password hashing | Managed KMS/HSM, database encryption, rotation |
| Broken access control | User-scoped service queries | Independent authorization testing |
| Malicious upload | Signature, size, archive, format checks | Malware scanning and content sandboxing |
| SQL injection | ORM parameters and allow-listed identifiers | SAST/DAST and penetration testing |
| Sensitive export | Masking, exclusions, formula neutralization | DLP controls and export approval workflow |
| Admin misuse | Step-up and audit records | PAM, dual control, immutable logs, SIEM |
| Model misuse | Educational disclaimers and metrics | Model risk management and human review |
| Secret leakage | Git exclusions and deployment secrets | Vault, KMS, automated secret scanning |
| Service disruption | Upload limits and bounded previews | WAF, quotas, autoscaling, monitoring, DR |

## Production Gaps

A financial institution should not deploy this package directly with real customer data. A production programme requires:

1. Enterprise SSO and phishing-resistant MFA
2. Privileged access management
3. Managed key custody and rotation
4. Centralized immutable audit logging
5. Network segmentation and WAF
6. Dependency, container, SAST, DAST, and secret scanning
7. Independent penetration test
8. Privacy impact assessment and data-classification policy
9. Retention, consent, legal-hold, and deletion procedures
10. Incident response, disaster recovery, and business continuity
11. Formal model inventory, validation, monitoring, and approvals
12. Regulatory and third-party risk assessment

## Important Claim Boundary

Use the phrase:

> “FinGuard AI is a security-conscious proof of concept aligned with recognized secure-development practices.”

Do not say:

> “FinGuard AI is bank-grade, certified, compliant, or approved by a financial institution.”
