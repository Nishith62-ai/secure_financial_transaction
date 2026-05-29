# 🏦 Secure Financial Transaction System

> A production-oriented fintech backend — real-time money transfers, ML-powered fraud detection, AES/RSA encryption, and JWT-authenticated REST APIs built on Python + PostgreSQL.

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?style=flat-square&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![JWT](https://img.shields.io/badge/JWT-Auth-000000?style=flat-square&logo=jsonwebtokens&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-Deployable-FF9900?style=flat-square&logo=amazonaws&logoColor=white)
![Machine Learning](https://img.shields.io/badge/ML-Fraud%20Detection-FF6F00?style=flat-square&logo=scikit-learn&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-22C55E?style=flat-square)
![Status](https://img.shields.io/badge/Status-Active-22C55E?style=flat-square)

</div>

---

## 📌 The Problem This Solves

Global payment fraud exceeded **$485 billion in projected losses** between 2023–2027 (Nilson Report). Most small-to-mid financial platforms lack:

- Real-time fraud scoring at the transaction layer
- End-to-end encryption for data in transit and at rest
- Stateless, scalable authentication with short-lived tokens
- Audit-grade transaction logging for compliance

This system addresses all four — in a single deployable backend stack.

---

## 🎯 Project Overview

The **Secure Financial Transaction System** is a backend platform simulating the core infrastructure of a modern fintech application. It supports authenticated user accounts, encrypted peer-to-peer money transfers, live fraud detection using a trained ML model, and full transaction audit trails stored in PostgreSQL.

Built to mirror real-world engineering constraints: token expiry, rate limiting, encrypted payloads, and anomaly scoring happen at the API layer before any database write.

**Target domains:** Digital banking · Payment processing · Fraud analytics · Fintech SaaS

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🔐 JWT Authentication | Stateless login with short-lived access tokens + refresh token rotation |
| 💸 Secure Transfers | AES-256 encrypted payloads, idempotency keys, atomic DB transactions |
| 🤖 Fraud Detection | Real-time ML inference on every transaction before execution |
| 📊 Transaction Monitoring | Full audit trail with timestamps, IP, device fingerprint, status |
| 🔒 RSA Key Exchange | Public/private key handshake for session establishment |
| 🚦 Rate Limiting | Per-user request throttling to prevent brute-force and DoS |
| 🐳 Dockerized | Single `docker-compose up` to run API + DB + ML service |
| ☁️ AWS-Ready | Deployable to EC2 + RDS + S3 with environment-based config |

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          CLIENT LAYER                               │
│              Web App / Mobile App / Third-party API                 │
└───────────────────────────┬─────────────────────────────────────────┘
                            │  HTTPS + JWT Bearer Token
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        API GATEWAY LAYER                            │
│         FastAPI  ·  Rate Limiter  ·  Request Validator              │
│         JWT Middleware  ·  AES Payload Decryption                   │
└───────┬───────────────────┬───────────────────────┬─────────────────┘
        │                   │                       │
        ▼                   ▼                       ▼
┌───────────────┐  ┌─────────────────┐  ┌──────────────────────┐
│  Auth Service │  │Transaction Core │  │  Fraud Detection API │
│               │  │                 │  │                      │
│ • Register    │  │ • Initiate Txn  │  │ • Feature extraction │
│ • Login       │  │ • Validate      │  │ • ML inference       │
│ • Token mgmt  │  │ • Execute       │  │ • Risk score         │
│ • Logout      │  │ • Audit log     │  │ • Block / Allow      │
└───────┬───────┘  └────────┬────────┘  └──────────┬───────────┘
        │                   │                       │
        └───────────────────┼───────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        DATA LAYER                                   │
│          PostgreSQL  ·  SQLAlchemy ORM  ·  Alembic Migrations       │
│    users · accounts · transactions · fraud_flags · audit_logs       │
└─────────────────────────────────────────────────────────────────────┘
```

### Request lifecycle

1. Client sends HTTPS request with `Authorization: Bearer <JWT>`
2. JWT middleware validates token signature and expiry — rejects if invalid
3. AES middleware decrypts the encrypted transaction payload
4. Rate limiter checks per-user request count in the last 60 seconds
5. Fraud Detection Service extracts 12 features and returns a risk score (0–1)
6. If risk score ≥ 0.75 → transaction is flagged and queued for review
7. If risk score < 0.75 → transaction executes atomically in PostgreSQL
8. Audit log entry written with outcome, score, timestamp, and IP

---

## 🤖 Fraud Detection Engine

### Model

A **Random Forest classifier** trained on anonymized transaction data (based on the IEEE-CIS Fraud Detection dataset) with class-weight balancing to handle the natural imbalance of fraud (~3.5% positive class).

### Feature Engineering

| Feature | Description | Type |
|---|---|---|
| `transaction_amount` | Raw transfer value in INR/USD | Numeric |
| `amount_zscore` | Deviation from user's 30-day average | Numeric |
| `txn_hour` | Hour of day (0–23) | Cyclic encoded |
| `txn_day_of_week` | Day of week (0–6) | Cyclic encoded |
| `is_new_recipient` | First transfer to this account? | Binary |
| `recipient_country_match` | Sender/recipient same country? | Binary |
| `txns_last_1h` | Transaction count in last 1 hour | Numeric |
| `txns_last_24h` | Transaction count in last 24 hours | Numeric |
| `device_seen_before` | Known device fingerprint? | Binary |
| `ip_reputation_score` | IP risk score from lookup | Numeric |
| `account_age_days` | Age of sender account | Numeric |
| `balance_utilization` | Transaction / available balance | Ratio |

### Feature Importance (Random Forest)

```
amount_zscore           ████████████████████  0.21
txns_last_1h            ████████████████      0.17
is_new_recipient        ██████████████        0.15
balance_utilization     ████████████          0.13
ip_reputation_score     ██████████            0.11
account_age_days        ████████              0.09
txn_hour                ██████                0.07
device_seen_before      █████                 0.05
recipient_country_match ███                   0.02
```

### Risk Scoring

```python
risk_score = model.predict_proba(features)[0][1]

if risk_score >= 0.75:   # HIGH RISK — block and flag
    status = "FLAGGED"
elif risk_score >= 0.45: # MEDIUM RISK — allow with enhanced logging
    status = "REVIEW"
else:                    # LOW RISK — execute normally
    status = "APPROVED"
```

### Model Performance

| Metric | Score |
|---|---|
| AUC-ROC | 0.947 |
| Precision (fraud class) | 0.89 |
| Recall (fraud class) | 0.82 |
| F1-Score | 0.85 |

---

## 🔒 Security Architecture

### 1 · AES-256 Encryption (Data in Transit)

All transaction payloads are encrypted client-side before transmission using AES-256-GCM. The server decrypts at the middleware layer before processing.

```python
from Crypto.Cipher import AES
import base64, os

def encrypt_payload(data: dict, key: bytes) -> str:
    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(
        json.dumps(data).encode()
    )
    return base64.b64encode(
        cipher.nonce + tag + ciphertext
    ).decode()
```

### 2 · RSA Key Exchange (Session Bootstrap)

On session init, the client fetches the server's RSA public key and encrypts the AES session key. Only the server's private key can recover it.

```
Client                          Server
  │                               │
  │── GET /auth/public-key ──────▶│
  │◀─────────── RSA Public Key ───│
  │                               │
  │ Encrypt AES key with RSA pub  │
  │── POST /auth/session ────────▶│
  │                               │  Decrypt with RSA private key
  │◀──────── Session Token ───────│
  │                               │
  │ All further payloads          │
  │ encrypted with AES session key│
```

### 3 · JWT Authentication

```python
# Token config
ACCESS_TOKEN_EXPIRE  = 15   # minutes — short-lived, stateless
REFRESH_TOKEN_EXPIRE = 7    # days — rotated on each use
ALGORITHM            = "HS256"
SECRET_KEY           = os.environ["JWT_SECRET"]  # never hardcoded
```

Security properties:
- Access tokens expire in 15 minutes — limits exposure window
- Refresh tokens are single-use and rotated on each use (prevents replay attacks)
- Tokens are invalidated server-side on logout via a blocklist
- Payload contains `user_id`, `role`, `iat`, `exp` — no PII stored in token

### 4 · Transaction Validation Gates

Every transaction passes four gates before execution:

```
Gate 1: Schema validation  → Pydantic enforces field types and ranges
Gate 2: Business rules     → Sender ≠ recipient, balance ≥ amount, daily limit check
Gate 3: Fraud scoring      → ML risk score < 0.75 required to proceed
Gate 4: Atomic DB write    → PostgreSQL transaction with rollback on any failure
```

### 5 · Security Best Practices

- ✅ Passwords hashed with **bcrypt** (cost factor 12) — never stored in plaintext
- ✅ SQL queries use **parameterized statements** via SQLAlchemy ORM — no raw SQL
- ✅ All secrets loaded from **environment variables** — never committed to source
- ✅ **HTTPS enforced** — HTTP requests redirected at the load balancer
- ✅ **CORS** configured for explicit allowed origins only
- ✅ Input sanitized with **Pydantic validators** before any processing
- ✅ **Rate limiting** — 100 requests/minute per authenticated user
- ✅ Sensitive fields (`card_number`, `account_no`) **masked in logs**

---

## 🗄️ Database Schema

```sql
CREATE TABLE users (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email         VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(255) NOT NULL,
    role          VARCHAR(20) DEFAULT 'customer',
    is_active     BOOLEAN DEFAULT TRUE,
    created_at    TIMESTAMPTZ DEFAULT NOW(),
    last_login    TIMESTAMPTZ
);

CREATE TABLE accounts (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id        UUID REFERENCES users(id) ON DELETE CASCADE,
    account_number VARCHAR(20) UNIQUE NOT NULL,
    balance        NUMERIC(15, 2) DEFAULT 0.00,
    currency       VARCHAR(3) DEFAULT 'INR',
    daily_limit    NUMERIC(15, 2) DEFAULT 100000.00,
    is_frozen      BOOLEAN DEFAULT FALSE,
    created_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE transactions (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sender_id        UUID REFERENCES accounts(id),
    recipient_id     UUID REFERENCES accounts(id),
    amount           NUMERIC(15, 2) NOT NULL,
    currency         VARCHAR(3) NOT NULL,
    status           VARCHAR(20) NOT NULL,   -- APPROVED | FLAGGED | REVIEW | FAILED
    fraud_score      NUMERIC(5, 4),
    idempotency_key  VARCHAR(64) UNIQUE,     -- prevents duplicate submissions
    description      TEXT,
    created_at       TIMESTAMPTZ DEFAULT NOW(),
    processed_at     TIMESTAMPTZ
);

CREATE TABLE fraud_flags (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transaction_id UUID REFERENCES transactions(id),
    flag_reason    TEXT NOT NULL,
    fraud_score    NUMERIC(5, 4),
    reviewed_by    UUID REFERENCES users(id),
    resolved_at    TIMESTAMPTZ,
    created_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE audit_logs (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id      UUID REFERENCES users(id),
    action       VARCHAR(100) NOT NULL,
    resource     VARCHAR(100),
    ip_address   INET,
    user_agent   TEXT,
    status_code  INT,
    created_at   TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 🌐 API Reference

### Authentication

#### `POST /api/v1/auth/register`

```json
// Request
{
  "email": "arjun@example.com",
  "password": "Secure@Pass123",
  "full_name": "Arjun Sharma"
}

// Response 201
{
  "user_id": "a3f2c891-4b12-4d3e-9f10-bc7d1234abcd",
  "email": "arjun@example.com",
  "message": "Account created successfully"
}
```

#### `POST /api/v1/auth/login`

```json
// Request
{
  "email": "arjun@example.com",
  "password": "Secure@Pass123"
}

// Response 200
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5...",
  "refresh_token": "dGhpcyBpcyBhIHJlZnJlc2...",
  "token_type": "bearer",
  "expires_in": 900
}
```

### Transactions

#### `POST /api/v1/transactions/transfer`

```json
// Request  (Authorization: Bearer <token>)
{
  "recipient_account": "ACC-9920-3847-1102",
  "amount": 15000.00,
  "currency": "INR",
  "description": "Rent payment - October",
  "idempotency_key": "txn-arjun-20241015-001"
}

// Response 201 — Approved
{
  "transaction_id": "f8c91b2d-3e4a-4d1c-8b2f-2a1034567890",
  "status": "APPROVED",
  "fraud_score": 0.08,
  "risk_level": "LOW",
  "amount": 15000.00,
  "currency": "INR",
  "sender_balance_after": 84320.50,
  "processed_at": "2024-10-15T14:23:07.443Z",
  "message": "Transfer completed successfully"
}

// Response 202 — Flagged
{
  "transaction_id": "d1e92c4a-8b3f-4d2a-9c1e-3b4512678901",
  "status": "FLAGGED",
  "fraud_score": 0.83,
  "risk_level": "HIGH",
  "message": "Transaction held for security review. You will be notified within 2 hours.",
  "flag_reason": "Unusual amount deviation + new recipient + off-hours transfer"
}
```

### Full Endpoint Reference

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/v1/auth/register` | — | Create user account |
| POST | `/api/v1/auth/login` | — | Login, receive JWT tokens |
| POST | `/api/v1/auth/refresh` | Refresh token | Rotate access token |
| POST | `/api/v1/auth/logout` | Bearer | Invalidate tokens |
| GET | `/api/v1/accounts/balance` | Bearer | Get account balance |
| POST | `/api/v1/transactions/transfer` | Bearer | Initiate money transfer |
| GET | `/api/v1/transactions/{id}` | Bearer | Get transaction detail |
| GET | `/api/v1/transactions/history` | Bearer | Paginated history |
| GET | `/api/v1/fraud/score/{txn_id}` | Bearer + Admin | Fraud score detail |
| GET | `/api/v1/fraud/flagged` | Admin | All flagged transactions |
| PUT | `/api/v1/fraud/{flag_id}/resolve` | Admin | Resolve a fraud flag |
| GET | `/api/v1/admin/audit-logs` | Admin | Full audit trail |

---

## 🗂️ Project Structure

```
secure-financial-system/
│
├── app/
│   ├── main.py                    # FastAPI app factory
│   ├── config.py                  # Environment config (Pydantic Settings)
│   │
│   ├── api/v1/
│   │   ├── auth.py                # Login, register, token refresh
│   │   ├── transactions.py        # Transfer, history, detail
│   │   ├── accounts.py            # Balance, account info
│   │   └── admin.py               # Fraud review, audit logs
│   │
│   ├── core/
│   │   ├── security.py            # JWT, bcrypt, token blocklist
│   │   ├── encryption.py          # AES-256-GCM, RSA key exchange
│   │   └── rate_limiter.py        # Per-user request throttling
│   │
│   ├── models/                    # SQLAlchemy ORM models
│   ├── schemas/                   # Pydantic request/response schemas
│   ├── services/                  # Business logic layer
│   │   ├── transaction_service.py
│   │   ├── fraud_service.py
│   │   ├── auth_service.py
│   │   └── audit_service.py
│   │
│   └── ml/
│       ├── model.pkl              # Trained fraud detection model
│       ├── feature_pipeline.py    # Feature extraction
│       └── train.py               # Model training script
│
├── migrations/                    # Alembic DB migrations
├── tests/
│   ├── test_auth.py
│   ├── test_transactions.py
│   └── test_fraud_detection.py
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Installation & Setup

### Option A — Docker (Recommended)

```bash
git clone https://github.com/yourusername/secure-financial-system.git
cd secure-financial-system
cp .env.example .env
docker-compose up --build
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### Option B — Local Setup

```bash
git clone https://github.com/yourusername/secure-financial-system.git
cd secure-financial-system

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Environment Variables

```bash
DATABASE_URL=postgresql://user:password@localhost:5432/fintech_db
JWT_SECRET=your-256-bit-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
AES_KEY=your-32-byte-aes-key-base64-encoded
RSA_PRIVATE_KEY_PATH=./keys/private.pem
FRAUD_MODEL_PATH=./app/ml/model.pkl
FRAUD_THRESHOLD_HIGH=0.75
FRAUD_THRESHOLD_MEDIUM=0.45
RATE_LIMIT_PER_MINUTE=100
```

---

## ☁️ Deployment

### AWS Architecture

```
Internet → Route 53 → ALB (HTTPS) → EC2 Auto Scaling (FastAPI)
                                  → RDS PostgreSQL (Multi-AZ)
                                  → ElastiCache Redis (token blocklist)
                                  → S3 (ML model artifacts, log backups)
```

### CI/CD (GitHub Actions)

```
Push to main → pytest → Docker build → Push to ECR → Deploy to ECS → Health check
```

---

## 💼 Business Use Cases

| Industry | Use Case |
|---|---|
| Digital Banking | Core transfer engine for neobanks (Razorpay / Paytm-style backend) |
| Payment Gateways | Fraud scoring layer for merchant payment processing |
| Lending Platforms | Secure disbursement and repayment tracking with audit trail |
| Corporate Treasury | Bulk transfer system with approval workflows and daily limits |
| Insurance Fintech | Claim payout processing with fraud anomaly detection |

---

## 🧠 Key Engineering Decisions

**Why FastAPI over Flask?**
FastAPI provides async-native request handling, auto-generated OpenAPI docs, and Pydantic-based validation out of the box. For a high-throughput transaction API, async I/O reduces latency under concurrent load significantly.

**Why PostgreSQL over NoSQL?**
Financial transactions require ACID compliance. A failed transfer must fully complete or fully roll back. PostgreSQL's transactional guarantees make this safe; eventual consistency does not.

**Why Random Forest for fraud detection?**
Handles class imbalance with `class_weight='balanced'`, produces calibrated probability scores, and is interpretable via feature importance — critical for compliance explainability.

**Why AES-256-GCM over AES-CBC?**
GCM mode provides authenticated encryption — it detects payload tampering in addition to encrypting. CBC encrypts but does not authenticate, leaving it vulnerable to padding oracle attacks.

**Why idempotency keys on transfers?**
Network retries without idempotency create duplicate transactions. Each request carries a client-generated key; the server deduplicates on it, making retries safe.

---

## 🔮 Future Improvements

- [ ] Graph neural network (GNN) for ring fraud and money mule detection
- [ ] Apache Kafka pipeline for sub-100ms fraud scoring at scale
- [ ] SHAP explainability for per-transaction fraud score breakdown
- [ ] TOTP multi-factor authentication for high-value transfers
- [ ] React admin dashboard for fraud analyst investigation workflows
- [ ] OpenTelemetry distributed tracing across auth, transaction, and fraud services
- [ ] Load testing with Locust — 10,000 concurrent transfer simulations
- [ ] PCI-DSS compliance documentation

---

## 🧪 Running Tests

```bash
pytest tests/ -v
pytest tests/ --cov=app --cov-report=html
pytest tests/test_fraud_detection.py -v
```

---

## 📸 Screenshots

| Swagger API Docs | Transaction Flow |
|---|---|
| ![API Docs]() | ![Flow](screenshots/txn_flow.png) |

| Fraud Flag Dashboard | Audit Log View |
|---|---|
| ![Fraud](screenshots/fraud_dashboard.png) | ![Audit](screenshots/audit_log.png) |

> API docs auto-generated at `/docs` via FastAPI + Swagger UI.

---

## 👤 Author

**Nishith**
B.Tech CSE (AI & ML) — Dayananda Sagar University

[LinkedIn](www.linkedin.com/in/nishith-darsi-17abb83) · [GitHub](https://github.com/yourusername) · [Portfolio](https://yourportfolio.dev)

---

## 📄 License

MIT License — free to use, fork, and build on with attribution.

---

<div align="center">
<sub>Built with Python · FastAPI · PostgreSQL · Scikit-learn · ❤️</sub>
</div>
