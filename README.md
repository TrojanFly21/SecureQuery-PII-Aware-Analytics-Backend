# SecureQuery – PII-Aware Analytics Backend

A FastAPI backend that allows authenticated users to upload datasets, detect and protect PII, and perform analytics on the sanitized data.

## Tech Stack

* Python
* FastAPI
* Pydantic
* SQLAlchemy
* PostgreSQL
* Pandas
* PyJWT
* Google Gemini
* Pytest

## Project Flow

```text
User
 ↓
Register / Login
 ↓
JWT Authentication
 ↓
Upload CSV / Excel
 ↓
PII Detection
 ↓
PII Sanitization
 ↓
Sanitized Dataset
 ↓
Analytics
 ↓
Safe Response
```

## PII Detection

PII detection uses two approaches:

### 1. Column Name Detection

The system checks column names for known PII-related keywords such as:

```text
email
phone
address
ssn
pan
passport
bank
credit_card
```

### 2. Value Pattern Detection

The system also checks sample values using regex patterns for identifiers such as:

```text
Email
Phone
Aadhaar
PAN
Passport
IFSC
IP Address
MAC Address
UUID
Credit Card
```

Detected PII columns are stored as metadata with their category, entity type, and confidence.

## PII Sanitization

Detected PII columns are replaced with:

```text
MASKED
```

Example:

```text
email                 department
-------------------   -----------
MASKED                Engineering
MASKED                Sales
```

Analytics are performed on the sanitized dataset.

## Security

* JWT authentication
* Password hashing
* Dataset ownership validation
* PII column protection
* PII analytics restrictions
* `.env` based secret management
* Original and sanitized datasets stored separately

## API Flow

```text
POST /auth/register
POST /auth/login
POST /datasets/upload
GET  /datasets/get-dataset-details
POST /qa/ask
```

## Running Locally

```bash
git clone <repository-url>
cd SecureQuery-PII-Aware-Analytics-Backend
cd app

python -m venv venv
```

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env`:

```env
DATABASE_URL=your_database_url
JWT_SECRET_KEY=your_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
GEMINI_API_KEY=your_api_key
```

Run:

```bash
uvicorn main:app --reload
```

Swagger:

```text
http://127.0.0.1:8000/docs
```


## Architecture

The main design principle is:

```text
Raw Dataset
     ↓
PII Detection
     ↓
Sanitization
     ↓
Sanitized Dataset
     ↓
Local Analytics
     ↓
Safe Result
```

The analytical layer works on sanitized data so that PII is not exposed during normal analytics processing.
