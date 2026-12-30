# VERIFAI – AI Trust Marketplace

> **Tagline:** Shop Smart. Verify First. Buy with Trust.

VERIFAI combines three systems in a modular, production-oriented architecture:
1. **AI Product Authentication Platform** (Serial number lookup, Barcode/QR check, Image metadata/CV pipeline hook, Signed digital certificates)
2. **Multi-Vendor E-Commerce Marketplace** (Separate **Product Trust** and **Seller Trust** assessments, Seller Portal, Admin Control Center)
3. **Bilingual AI Shopping Assistant** (English & Tamil, grounded strictly in live marketplace database records)

## Project Structure

- `backend/` — Python **FastAPI** + **SQLAlchemy** (27 normalized entities, JWT auth, RBAC, REST APIs, pytest suite)
- `frontend/` — **Next.js 14** + **React** + **TypeScript** + **Tailwind CSS** responsive web application
- `mobile/` — **Flutter / Dart** Android-first mobile client sharing the backend REST APIs
- `docker-compose.yml` — PostgreSQL, Redis, backend, and frontend container stack
- `.env.example` — Environment configuration template (never commit real secrets)

## Quick Start (Local Development)

### 1. Backend (FastAPI)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install email-validator
python seed.py
PYTHONPATH=. pytest -v
uvicorn app.main:app --reload --port 8000
```
API docs: `http://127.0.0.1:8000/docs`

### 2. Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```
Web app: `http://localhost:3000`

### 3. Mobile (Flutter Android-first)
```bash
cd mobile
flutter pub get
flutter run --dart-define=VERIFAI_API_URL=http://10.0.2.2:8000
```

## Demo Accounts (Development Only)
| Role | Email | Password |
| :--- | :--- | :--- |
| Customer | `customer@verifai.demo` | `Customer@123` |
| Seller | `seller@verifai.demo` | `Seller@123` |
| Admin | `admin@verifai.demo` | `Admin@123` |

## Demo Verification Serials
- `SNY-XM5-2026-001` → **VERIFIED** (matched demo Sony registry)
- `ARS-FLAG-009` → **SUSPICIOUS** (flagged in demo brand alerts)
- Any unknown serial → **UNVERIFIED** (insufficient trusted evidence)

## External Integrations Required for Production
- **Payments:** Razorpay/Stripe live credentials and verified webhook secret.
- **Object Storage / CDN:** Cloudinary or S3-compatible bucket for product images.
- **AI / CV Models:** Labeled, lawfully authorized genuine/counterfeit datasets for PyTorch/OpenCV model deployment.
- **Manufacturer Registries:** Official brand/OEM API partnerships for live serial verification.
