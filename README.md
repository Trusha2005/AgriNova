# AgriNova

AI-powered smart farming platform that combines machine learning, real-time weather data, and live market intelligence to help Indian farmers make data-driven decisions about crops, fertilizers, and profitability.

---

## What is AgriNova?

Indian farmers face compounding challenges: unpredictable monsoons, soil variability, volatile market prices, and limited access to agronomic expertise. AgriNova addresses these by combining a React web frontend with a Django REST backend that runs multiple ML models and integrates real-time external data sources.

A farmer registers, adds their farm (with detailed soil test data and GPS location), and immediately gains access to AI-driven crop recommendations, yield forecasts, fertilizer plans, market price intelligence, plant disease detection, profit projections, and a context-aware AI farming assistant — all through a single platform.

---

## Key Features

| Feature | Description |
|---|---|
| **Smart Farm Management** | Create and manage multiple farms with full soil nutrient profiles, GPS location, irrigation type, and area details. |
| **Weather Intelligence** | Real-time weather and 7-day forecast fetched from Open-Meteo using the farm's GPS coordinates. Data is cached per farm. |
| **Crop Recommendation** | ML model (crop_model.pkl) recommends the top 4 crops ranked by probability using soil data (N, P, K, pH) and current weather. Supports AI (soil test) and Quick modes, plus crop comparison. |
| **Yield Prediction** | Yields expected crop output (kg/ha) per farm using a dedicated yield ML model. Integrated into the crop recommendation pipeline. |
| **Profit Analysis** | Combines yield prediction, 3-month market price forecast, and government (CACP/DES) cost data to compute gross income, net profit, ROI, break-even price, and best/average/worst case scenarios. |
| **Smart Fertilizer Planner** | Generates a detailed crop-specific fertilizer plan with nutrient deficit analysis, application schedule, alternative options, cost summary, weather advisory, and a downloadable field-ready PDF. |
| **Market Intelligence** | Fetches real-time mandi prices from data.gov.in and applies an ML price forecast model. Displays best market, trend, predicted 3-month price, and historical charts. Supports PDF report download. |
| **Disease Detection** | Upload a plant leaf image; a Keras CNN model classifies the disease and returns its name, confidence, and treatment advice. |
| **AI Assistant** | Persistent multi-conversation chat powered by Groq LLM (Llama 3.3 70B). Context-aware: knows the farmer's soil data, recent recommendations, and current weather. |
| **Notifications** | Smart farm-specific alerts for weather events, irrigation reminders, market signals, disease risk, and crop advisories. Deduplication via hash. |

---

## System Architecture

```
Browser (React SPA)
        |
        | HTTPS / REST JSON
        v
Django REST Framework API  (http://localhost:8000/api)
        |
   ┌────┴──────────────────────────────────────────┐
   |                                               |
SQLite Database                          External APIs
(farms, users, history,                 ├── Open-Meteo (weather)
 recommendations, market               └── data.gov.in (mandi prices)
 cache, notifications,
 conversations)
        |
   ML Models (ml/models/)
   ├── crop_model.pkl         (scikit-learn / XGBoost)
   ├── yield_model.pkl        (scikit-learn / XGBoost)
   ├── fertilizer_model.pkl   (scikit-learn)
   ├── disease_model.keras    (TensorFlow / Keras CNN)
   └── market_prediction_model.pkl
        |
Node.js Email Microservice
(OTP delivery via Nodemailer / SMTP)
```

```mermaid
graph TD
    Browser["React Frontend\n(Vite + React Router)"] -->|REST JSON| API["Django REST API\n(DRF + JWT)"]
    API --> DB[("SQLite Database")]
    API --> ML["ML Models\n(scikit-learn, XGBoost,\nTensorFlow/Keras)"]
    API --> Weather["Open-Meteo\nWeather API"]
    API --> Market["data.gov.in\nMandi Price API"]
    API --> Groq["Groq LLM\n(Llama 3.3 70B)"]
    API --> Email["Node.js Email\nMicroservice\n(Nodemailer)"]
    DB --> Cache["Market Cache\nWeather Cache\n(SQLite models)"]
```

---

## Complete Workflow

```
1. Register / Login
        ↓
2. Complete Profile
        ↓
3. Add Farm
   (soil data, location, area, irrigation)
        ↓
4. Crop Recommendation
   (ML model → top crops ranked by probability)
        ↓
5. Yield Prediction
   (yield model → expected output per acre/hectare)
        ↓
6. Market Intelligence
   (data.gov.in mandi prices + ML price forecast)
        ↓
7. Fertilizer Planning
   (nutrient gap analysis → fertilizer plan + PDF)
        ↓
8. Profit Analysis
   (yield × price − costs → ROI, scenarios, risk)
        ↓
9. Disease Detection / AI Assistant
   (image upload → CNN diagnosis)
   (LLM chat → contextual farming advice)
```

---

## Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 19, Vite 8, React Router DOM 7, Tailwind CSS 4, Framer Motion, Axios, Chart.js, Leaflet, React Markdown |
| **Backend** | Django 6.0.7, Django REST Framework 3.17.1, djangorestframework-simplejwt 5.3.1, django-cors-headers |
| **Database** | SQLite (via Django ORM) |
| **Machine Learning** | scikit-learn 1.5.2, XGBoost 2.1.4, TensorFlow 2.21.0 (Keras), joblib, pandas, numpy, OpenCV, Pillow |
| **AI / LLM** | Groq API (`llama-3.3-70b-versatile` / `llama-3.1-8b-instant` fallback) |
| **External APIs** | Open-Meteo (weather, free), data.gov.in (mandi prices, API key required) |
| **Email** | Node.js + Express + Nodemailer (OTP delivery microservice) |
| **PDF Generation** | ReportLab + Matplotlib (backend market report), browser print (frontend fertilizer plan) |
| **Vector Search** | FAISS (embeddings for assistant RAG — `faiss-cpu`) |

---

## Machine Learning

| Module | Model | What It Does |
|---|---|---|
| Crop Recommendation | `crop_model.pkl` | Classifies the best crop from soil (N, P, K, pH) and weather inputs. Returns top 4 crops ranked by `predict_proba`. |
| Yield Prediction | `yield_model.pkl` | Predicts expected yield (kg/ha) for a given crop, soil, and weather combination. |
| Fertilizer Planner | `fertilizer_model.pkl` | Recommends the optimal fertilizer type based on crop and soil nutrient profile. |
| Disease Detection | `disease_model.keras` | CNN image classifier trained on plant disease images. Outputs disease class and confidence. |
| Market Forecast | `market_prediction_model.pkl` | Predicts the 3-month future crop price based on historical mandi data. Used by Profit Analysis and Market Intelligence. |

Training scripts are in `AgriNova-Backend/ml/` (`trainer.py`, `train_disease_model.py`, `market_trainer.py`).

---

## External APIs

| API | Provider | Purpose | Key Required |
|---|---|---|---|
| Weather | Open-Meteo (`api.open-meteo.com`) | Real-time weather and 7-day forecast by GPS coordinates | No |
| Mandi Prices | data.gov.in | Daily crop market prices from AGMARKNET | **Yes** (`DATA_GOV_IN_API_KEY`) |
| LLM | Groq (`api.groq.com`) | AI farming assistant chat completions | **Yes** (`GROQ_API_KEY`) |
| Geocoding | OpenStreetMap Nominatim | Converts village/district/state to GPS coordinates (used in farm creation) | No |

---

## Database & Cache

The project uses **SQLite** for all persistent storage. Key caching mechanisms implemented as database models:

- **WeatherCache** — One record per farm. Stores current, hourly, and daily forecast data with timestamps to control refresh intervals (6-hour hourly refresh, 24-hour daily refresh).
- **MarketCache** — One record per `(crop, state, district, market)` combination. Stores weekly (7-day), monthly (30-day), and yearly (365-day) rolling price histories. Updated on each data.gov.in API call to minimise external requests.

---

## Installation

### Prerequisites

- Python (CPython, standard)
- Node.js (for the email microservice and frontend)
- npm

### 1. Clone / Open the Project

```bash
cd AgriNova
```

### 2. Backend Setup

```bash
cd AgriNova-Backend

# Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

```bash
# Copy the example env file
cp agrinova/.env.example agrinova/.env
```

Edit `agrinova/.env` and set:

```env
SECRET_KEY=your-django-secret-key
DATA_GOV_IN_API_KEY=your-data-gov-in-key
GROQ_API_KEY=your-groq-api-key
MAIL_HOST=smtp.gmail.com
MAIL_PORT=587
MAIL_USER=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

### 4. Database Setup

```bash
cd agrinova
python manage.py migrate
```

### 5. Email Service Setup

```bash
cd ../email-service
npm install
```

### 6. Frontend Setup

```bash
cd ../../AgriNova-Frontend
npm install
```

---

## Running the Project

Open three terminals:

**Terminal 1 — Backend**
```bash
cd AgriNova-Backend/agrinova
# Activate venv first
python manage.py runserver
```

**Terminal 2 — Email Service**
```bash
cd AgriNova-Backend/email-service
node server.js
```

**Terminal 3 — Frontend**
```bash
cd AgriNova-Frontend
npm run dev
```

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000/api |
| Django Admin | http://localhost:8000/admin |
| Email Service | http://localhost:5001 |

---

## Project Structure

```
AgriNova/
├── AgriNova-Frontend/         # React + Vite SPA
│   ├── src/
│   │   ├── pages/             # One component per route
│   │   ├── components/        # Shared layout components
│   │   ├── context/           # AuthContext, FarmContext
│   │   ├── services/          # Axios API helpers
│   │   └── utils/             # PDF generator, area converter
│   ├── package.json
│   └── README.md              # Frontend documentation
├── AgriNova-Backend/          # Django REST Framework API
│   ├── agrinova/              # Django project (manage.py, settings, apps)
│   │   ├── authenticate/      # JWT auth, OTP password reset
│   │   ├── farms/             # Farm CRUD, profile, dashboard
│   │   ├── recommendation/    # Crop recommendation + yield
│   │   ├── weather/           # Weather data + cache
│   │   ├── market_forecast/   # Market intelligence + cache + PDF
│   │   ├── disease_detection/ # CNN disease image classification
│   │   ├── ai_assistant/      # Groq LLM chat assistant
│   │   ├── notifications/     # Smart farm notifications
│   │   ├── profit_analysis/   # Profit and financial modelling
│   │   └── fertilizer_recommendation/ # Fertilizer planner
│   ├── ml/                    # Shared ML module + trained models + datasets
│   ├── email-service/         # Node.js OTP email microservice
│   ├── requirements.txt
│   └── README.md              # Backend documentation
├── CHANGELOG.md               # Project changelog
├── DATABASE_SCHEMA_DOCUMENTATION.md
├── PROJECT_MODULE_DOCUMENTATION.md
├── docs/                      # Additional documentation
└── README.md                  # This file
```

---

## Module Documentation

- [Frontend README](AgriNova-Frontend/README.md) — React app setup, routing, state management, API helpers, and module details.
- [Backend README](AgriNova-Backend/README.md) — Django setup, all API endpoints, ML models, datasets, caching, and services.
- [DATABASE_SCHEMA_DOCUMENTATION.md](DATABASE_SCHEMA_DOCUMENTATION.md) — Detailed database schema reference.
- [PROJECT_MODULE_DOCUMENTATION.md](PROJECT_MODULE_DOCUMENTATION.md) — Extended module-level documentation.
- [CHANGELOG.md](CHANGELOG.md) — Project change history.

---

## Important Notes

### Required API Keys
- `DATA_GOV_IN_API_KEY` — Required for all market intelligence and profit analysis features. Obtain from [data.gov.in](https://data.gov.in/).
- `GROQ_API_KEY` — Required for the AI Assistant. Obtain from [console.groq.com](https://console.groq.com/).

### ML Model Requirements
- Trained model files must exist in `AgriNova-Backend/ml/models/` before starting the backend.
- The disease detection model (`disease_model.keras`) is loaded at Django startup. If it is missing, disease detection will be unavailable.
- TensorFlow 2.21.0 is required for the disease model. Ensure your Python environment satisfies TensorFlow's system requirements.

### Dataset Requirements
- `Crop_recommendation_extended.csv` and `crop_state_season_mapping.csv` must be present in `AgriNova-Backend/ml/` for crop recommendation to function.
- `disease_info.csv` must be present for disease treatment lookup.

### Environment Variables
- Never commit `agrinova/.env` or `AgriNova-Frontend/.env` to version control.
- The `.gitignore` files in both directories exclude these files.

### CORS
- `CORS_ALLOW_ALL_ORIGINS = True` is set for local development. Restrict this before deploying to production.

---

## Troubleshooting

| Problem | Likely Cause | Solution |
|---|---|---|
| Backend fails to start | Missing model files or TF not installed | Ensure `ml/models/` has all `.pkl` and `.keras` files; verify TensorFlow installation |
| Disease detection returns error | `disease_model.keras` not found at startup | Check the Django startup log for `[ERROR] Failed to load DiseasePredictor` |
| Market data not loading | Missing or invalid `DATA_GOV_IN_API_KEY` | Set a valid key in `agrinova/.env` |
| AI Assistant not responding | Missing or invalid `GROQ_API_KEY` | Set a valid key in `agrinova/.env` |
| OTP email not received | Email service not running or wrong SMTP credentials | Ensure `node server.js` is running and SMTP credentials in `.env` are correct |
| Frontend cannot reach backend | Backend not running or wrong base URL | Confirm `python manage.py runserver` is running; check `api.js` base URL |
| Token refresh loops | Refresh token expired or blacklisted | Log out and log in again |

---

## Development Guidelines

- **Do not break existing API contracts.** Frontend components depend on the current response shapes. Any backend response change must be reflected in the corresponding frontend service helper.
- **Keep frontend/backend responsibilities separated.** Business logic (ML inference, price forecasting, cost calculations) belongs in the backend. The frontend is responsible only for rendering, state, and navigation.
- **Keep environment secrets outside source code.** All API keys, passwords, and secret keys must remain in `.env` files and must not be committed.
- **Maintain existing database compatibility.** Add new fields as nullable where possible to avoid breaking existing migrations. Run `python manage.py makemigrations` and `migrate` after any model change.
- **Cache external API data.** New external API integrations should follow the existing cache model pattern (WeatherCache, MarketCache) to avoid excessive external calls.

---

## License

License: Not specified.
