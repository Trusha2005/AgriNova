# AgriNova — Backend

Django REST Framework API backend for the AgriNova smart farming platform. Provides authentication, farm management, crop recommendation, yield prediction, market intelligence, disease detection, fertilizer planning, profit analysis, AI assistant, and notification services.

---

## Purpose

The backend is the data and intelligence layer of AgriNova. It exposes a RESTful JSON API consumed by the React frontend, manages all persistent data in SQLite, orchestrates ML model inference, fetches external weather and market data, and handles OTP-based email authentication via a companion Node.js microservice.

---

## Framework & Language

| Item | Detail |
|---|---|
| Framework | Django 6.0.7 |
| REST Layer | Django REST Framework 3.17.1 |
| Auth | djangorestframework-simplejwt 5.3.1 |
| Language | Python (version not pinned in requirements — standard CPython) |

---

## Project Layout

```
AgriNova-Backend/
├── agrinova/                  # Django project root (manage.py lives here)
│   ├── manage.py
│   ├── db.sqlite3             # SQLite database file
│   ├── .env                   # Local environment variables
│   ├── .env.example           # Environment variable template
│   ├── agrinova/              # Django settings package
│   │   ├── settings.py
│   │   ├── urls.py            # Root URL configuration
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── authenticate/          # JWT auth, registration, password reset
│   ├── farms/                 # Farm CRUD, profile management, dashboard
│   ├── recommendation/        # Crop recommendation + yield summary
│   ├── weather/               # Weather data + cache
│   ├── market_forecast/       # Market intelligence + price cache + PDF report
│   ├── disease_detection/     # Plant disease image classification
│   ├── ai_assistant/          # Groq LLM chat assistant
│   ├── notifications/         # Smart farm notifications
│   ├── profit_analysis/       # Profit and financial analysis
│   ├── fertilizer_recommendation/ # Fertilizer planning
│   └── populate_crops.py      # Utility script to seed crop data
├── ml/                        # Shared ML module (outside agrinova/ package)
│   ├── models/                # Trained model files
│   │   ├── crop_model.pkl
│   │   ├── yield_model.pkl
│   │   ├── fertilizer_model.pkl
│   │   ├── fertilizer_encoders.pkl
│   │   ├── disease_model.keras
│   │   ├── class_indices.json
│   │   ├── market_prediction_model.pkl
│   │   ├── label_encoder.pkl
│   │   └── feature_encoder.pkl
│   ├── model_manager.py       # Crop + yield model loader (singleton)
│   ├── market_model_manager.py # Market model loader (singleton)
│   ├── predictor.py           # Crop prediction inference
│   ├── disease_predictor.py   # Disease classification inference
│   ├── market_predictor.py    # Market price prediction inference
│   ├── trainer.py             # Crop model training script
│   ├── train_disease_model.py # Disease model training script
│   ├── market_trainer.py      # Market model training script
│   ├── Crop_recommendation_extended.csv # Crop recommendation dataset
│   ├── crop_state_season_mapping.csv    # State/season crop filter dataset
│   ├── disease_info.csv                 # Disease information dataset
│   └── embeddings/            # FAISS vector embeddings (assistant RAG)
└── email-service/             # Node.js OTP email microservice
    ├── server.js
    └── package.json
```

> The `ml/` directory is added to `sys.path` in `settings.py` so Django apps can import it as `from ml.model_manager import ModelManager`.

---

## Installation

### 1. Create and activate a virtual environment

```bash
# From AgriNova-Backend/
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` inside `agrinova/` and fill in the required values:

```bash
cp agrinova/.env.example agrinova/.env
```

### 4. Run database migrations

```bash
cd agrinova
python manage.py migrate
```

### 5. (Optional) Seed crop data

```bash
python populate_crops.py
```

---

## Environment Variables

All variables are loaded from `agrinova/.env` via `python-dotenv`.

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | Yes | Django secret key |
| `DEBUG` | No | `True` or `False` (defaults to `True`) |
| `ALLOWED_HOSTS` | No | Comma-separated allowed hosts |
| `DATA_GOV_IN_API_KEY` | Yes | API key for data.gov.in mandi price API |
| `GROQ_API_KEY` | Yes | API key for Groq LLM (AI Assistant) |
| `NODE_MAIL_SERVICE_URL` | No | URL of the Node.js email service (default: `http://localhost:5001/send-otp`) |
| `MAIL_HOST` | Yes (email service) | SMTP host (used by the Node.js email microservice) |
| `MAIL_PORT` | Yes (email service) | SMTP port |
| `MAIL_USER` | Yes (email service) | SMTP username/email |
| `MAIL_PASSWORD` | Yes (email service) | SMTP app password |
| `MAIL_FROM` | No | Sender display name and address |

---

## Database Configuration

The project uses **SQLite** (`db.sqlite3`) located at `agrinova/db.sqlite3`.

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
        'OPTIONS': {'timeout': 30}
    }
}
```

No additional database setup is required for local development.

---

## Running the Backend

```bash
# From AgriNova-Backend/agrinova/
python manage.py runserver
```

API is available at `http://localhost:8000/api/`.

Django admin is at `http://localhost:8000/admin/`.

---

## Email Service (Node.js)

The OTP password-reset flow delegates email sending to a lightweight Node.js/Express/Nodemailer microservice in `email-service/`.

```bash
# From AgriNova-Backend/email-service/
npm install
node server.js
```

Runs at `http://localhost:5001` by default. The backend calls `NODE_MAIL_SERVICE_URL` (`/send-otp`) for OTP delivery.

---

## API Structure

Root URL configuration in `agrinova/urls.py`:

| Prefix | App |
|---|---|
| `/api/auth/` | `authenticate` |
| `/api/` | `farms` (profile, farm CRUD, dashboard) |
| `/api/recommendation/` | `recommendation` |
| `/api/weather/` | `weather` |
| `/api/market-forecast/` | `market_forecast` |
| `/api/disease/` | `disease_detection` |
| `/api/assistant/` | `ai_assistant` |
| `/api/notifications/` | `notifications` |
| `/api/profit-analysis/` | `profit_analysis` |
| `/api/fertilizer/` | `fertilizer_recommendation` |
| `/admin/` | Django admin |

All API endpoints (except public auth endpoints) require a valid **JWT Bearer token** in the `Authorization` header.

### Authentication (`/api/auth/`)

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register a new user |
| POST | `/api/auth/login/` | Login — returns access + refresh tokens |
| POST | `/api/auth/logout/` | Blacklist the refresh token |
| GET / PUT | `/api/auth/profile/` | Get or update the farmer profile |
| POST | `/api/auth/token/refresh/` | Refresh the access token |
| POST | `/api/auth/forgot-password/` | Send OTP to email |
| POST | `/api/auth/verify-otp/` | Verify the OTP code |
| POST | `/api/auth/reset-password/` | Set a new password |

### Farms & Profile (`/api/`)

| Method | Endpoint | Description |
|---|---|---|
| GET / PUT | `/api/profile/` | Get or update the farmer profile |
| GET / POST | `/api/farms/` | List all farms or create a new farm |
| GET / PATCH / DELETE | `/api/farms/<id>/` | Retrieve, update, or delete a farm |
| POST | `/api/farms/select/<id>/` | Set the specified farm as active |
| GET | `/api/dashboard/` | Dashboard summary data |

### Crop Recommendation (`/api/recommendation/`)

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/recommendation/predict/` | Run crop recommendation (AI or Quick mode) |
| GET | `/api/recommendation/crops/<farm_id>/` | Get available crops for a farm's state/season |
| GET | `/api/recommendation/history/` | List recommendation history |
| GET | `/api/recommendation/history/<id>/` | Recommendation history detail |
| GET | `/api/recommendation/yield-summary/` | Yield summary for a farm/crop/recommendation |

### Weather (`/api/weather/`)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/weather/current/` | Current weather + 7-day forecast for a farm |

### Market Forecast (`/api/market-forecast/`)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/market-forecast/intelligence/` | Market intelligence for a farm/crop |
| GET | `/api/market-forecast/report/` | Download PDF market report (blob) |
| GET | `/api/market-forecast/crop-price/` | Current price for a specific crop |
| GET | `/api/market-forecast/explorer/` | Historical price explorer |
| GET | `/api/market-forecast/history/` | List forecast history |
| GET | `/api/market-forecast/history/<id>/` | Forecast history detail |

### Disease Detection (`/api/disease/`)

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/disease/predict/` | Upload a leaf image and get disease prediction |

### AI Assistant (`/api/assistant/`)

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/assistant/chat/` | Send a message and receive an LLM reply |
| GET | `/api/assistant/conversations/` | List all conversations (paginated) |
| GET / PATCH / DELETE | `/api/assistant/conversations/<uuid>/` | Get, rename, or delete a conversation |

### Notifications (`/api/notifications/`)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/notifications/` | List all notifications for the user |
| PATCH | `/api/notifications/<id>/read/` | Mark a notification as read |
| DELETE | `/api/notifications/<id>/` | Delete a notification |
| POST | `/api/notifications/mark-all-read/` | Mark all notifications as read |
| DELETE | `/api/notifications/clear-all/` | Delete all notifications |
| POST | `/api/notifications/generate/` | Generate smart farm notifications (AI-driven) |
| POST | `/api/notifications/test-generate/` | Generate a test notification |

### Profit Analysis (`/api/profit-analysis/`)

| Method | Endpoint | Description |
|---|---|---|
| POST / GET | `/api/profit-analysis/` | Run profit analysis for a farm/crop |

### Fertilizer Recommendation (`/api/fertilizer/`)

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/fertilizer/plan/` | Generate a fertilizer plan |
| POST | `/api/fertilizer/recommend/` | Recommend a fertilizer |
| GET | `/api/fertilizer/history/` | List fertilizer recommendation history |
| GET / DELETE | `/api/fertilizer/history/<id>/` | Get or delete a history record |
| GET | `/api/fertilizer/master/` | List all fertilizer master data |
| GET | `/api/fertilizer/crops/` | List all supported crops |

---

## Authentication

- **JWT** via `djangorestframework-simplejwt`.
- Access token lifetime: **15 minutes**.
- Refresh token lifetime: **7 days**.
- Refresh tokens are **rotated** and **blacklisted** after use.
- Token blacklisting requires the `rest_framework_simplejwt.token_blacklist` app (included in `INSTALLED_APPS`).
- All protected endpoints use `IsAuthenticated` permission class by default.

---

## Database Models Overview

### `authenticate` app
- **PasswordResetOTP** — Stores OTP codes for password reset with expiry, verification status, and attempt count.

### `farms` app
- **FarmerProfile** — One-to-one with Django's `User`. Stores full name, phone, preferred language, profile photo, and `profile_completed` flag.
- **Farm** — Stores farm name, geographic location (state, district, taluka, village, pincode, lat/lon), area, soil type, irrigation type, water availability, soil nutrient data (N, P, K, pH, S, Ca, Mg, Zn, B, Fe, Mn, Cu, organic carbon, EC, moisture), and `is_active` flag.

### `recommendation` app
- **RecommendationHistory** — Stores each crop recommendation run: mode (AI/Quick), type (BEST/COMPARE), soil input values, weather snapshot, recommended crop, expected yield, confidence, full results payload, and explanation list.

### `weather` app
- **WeatherCache** — One-to-one with `Farm`. Caches current weather, today's hourly forecast, weekly hourly forecast, and daily forecast as JSON. Cache timestamps control refresh intervals (current: per-request; hourly: 6 h; weekly/daily: 24 h).

### `market_forecast` app
- **MarketForecastHistory** — Stores a market intelligence run: crop, state, district, best market, best modal price, full markets data, forecast price, trend, and analytics data.
- **MarketCache** — Per crop/state/district/market combination. Stores weekly, monthly, and yearly rolling price histories. Unique constraint on `(crop, state, district, market)`.

### `disease_detection` app
- No persistent model. Disease predictions are stateless (image upload → inference → response).

### `ai_assistant` app
- **Conversation** — UUID primary key, linked to user and optionally a farm. Stores title, language code.
- **Message** — Belongs to a `Conversation`. Stores role (`user`/`assistant`/`system`), content text, and metadata JSON.

### `notifications` app
- **Notification** — Stores notification title, message, type (`weather`/`irrigation`/`market`/`disease`/`crop`), read status, and a `unique_hash` to prevent duplicate notifications.

### `profit_analysis` app
- **ProfitAnalysisHistory** — Stores crop, farm area, expected yield total, predicted market price, cost breakdown, financial summary, scenarios (best/average/worst), and risk analysis.

### `fertilizer_recommendation` app
- **FertilizerRecommendationHistory** — Stores crop, growth stage, recommendation type (SOIL_BASED/ESTIMATED), recommended fertilizer, dosage, total quantity, cost, soil health snapshot, nutrient analysis, application schedule, alternative fertilizers, protection plan, weather snapshot, cost summary, safety warnings, and AI explanation.

---

## ML Models

All trained models are stored in `ml/models/`.

| Model File | Used By | Description |
|---|---|---|
| `crop_model.pkl` | Recommendation | Random Forest / XGBoost classifier. Predicts the best crop given soil (N, P, K, pH) and weather features. Returns `predict_proba` for confidence ranking. |
| `yield_model.pkl` | Recommendation / Yield Prediction | Predicts expected yield (kg/ha) for a given crop, soil, and weather combination. |
| `fertilizer_model.pkl` + `fertilizer_encoders.pkl` | Fertilizer Recommendation | Classifies and recommends fertilizer type based on crop, soil nutrients, and farm parameters. |
| `disease_model.keras` | Disease Detection | Keras CNN (TensorFlow 2.21.0). Image classification model trained on plant disease images. |
| `class_indices.json` | Disease Detection | Maps class indices to disease names for the Keras model output. |
| `market_prediction_model.pkl` | Market Forecast / Profit Analysis | Predicts future crop market price based on historical mandi data. |
| `label_encoder.pkl` + `feature_encoder.pkl` | Recommendation | Label and feature encoders used with the crop/yield models. |

---

## Dataset Usage

| Dataset | Path | Used By |
|---|---|---|
| `Crop_recommendation_extended.csv` | `ml/` | Crop recommendation model training |
| `crop_state_season_mapping.csv` | `ml/` | Filters available crops by Indian state and season |
| `disease_info.csv` | `ml/` | Disease information lookup for treatment advice |

---

## Model Training

Training scripts are in `ml/`:

```bash
# Train the crop recommendation and yield model
python ml/trainer.py

# Train the disease classification model
python ml/train_disease_model.py

# Train the market price prediction model
python ml/market_trainer.py
```

Outputs (`.pkl`, `.keras`, `.json`) are written to `ml/models/`.

---

## Model Loading

- **Crop/Yield model** — Loaded lazily via `ml/model_manager.py` (`ModelManager` singleton) on first inference call.
- **Market model** — Loaded via `ml/market_model_manager.py` (`MarketModelManager` singleton).
- **Disease model** — Loaded eagerly on Django startup in `disease_detection/apps.py` `ready()` hook via `DiseasePredictor._load_resources()`.

---

## Weather API and Cache

- **Provider:** [Open-Meteo](https://open-meteo.com/) (free, no API key required).
- **Implementation:** `weather/providers/open_meteo.py`.
- **Caching:** `WeatherCache` model (one record per farm).
  - Current weather: refreshed on every request (falls back to estimates from hourly data if the API fails).
  - Today's hourly forecast: refreshed every **6 hours**.
  - Weekly/daily forecast: refreshed every **24 hours**.

---

## Market API and Cache

- **Provider:** [data.gov.in](https://data.gov.in/) mandi price API. Requires `DATA_GOV_IN_API_KEY`.
- **Resource ID:** `9ef84268-d588-465a-a308-a864a43d0070` (agri mandi prices).
- **Caching:** `MarketCache` model — one record per `(crop, state, district, market)` combination. Stores weekly (7-day), monthly (30-day), and yearly (365-day) rolling price histories updated automatically on each fetch.
- **Services:**
  - `market_cache_service.py` — manages cache reads and writes.
  - `market_service.py` — orchestrates API fetch and cache update.
  - `historical_service.py` — serves historical price data for the explorer.
  - `report_service.py` — generates a PDF market report using **ReportLab** and **Matplotlib**.

---

## Crop Recommendation

**App:** `recommendation`

The `generate_crop_recommendation` function in `recommendation/services/recommendation_service.py` orchestrates the full flow:

1. Load the target farm.
2. Fetch current weather (Open-Meteo).
3. Determine the current season.
4. Build soil feature input from the farm's soil data (or user-supplied Quick-mode values).
5. Call `ModelManager` to run the crop classifier (`crop_model.pkl`).
6. For **BEST** mode: return top 4 crops ranked by `predict_proba`.
7. For **COMPARE** mode: evaluate only the farmer-selected crops.
8. For each ranked crop, call the yield model (`yield_model.pkl`) to estimate yield.
9. Persist the result to `RecommendationHistory`.

Available crops for a farm are filtered from `crop_state_season_mapping.csv` by state and current season.

---

## Yield Prediction

**Endpoint:** `GET /api/recommendation/yield-summary/`

Yield is predicted using `yield_model.pkl` as part of the recommendation pipeline. The yield summary endpoint allows querying predicted yield for a specific farm, recommendation ID, or crop.

---

## Profit Analysis

**App:** `profit_analysis`

The `ProfitAnalysisView` combines:

1. Farm data (area, soil, location).
2. Yield prediction (from `yield_model.pkl`).
3. Market price prediction (3-month forecast from `market_prediction_model.pkl`).
4. Cost data loaded by `CostLoaderService` from government CACP/DES average cost datasets.
5. Optional custom cost overrides from the request payload.

The `ProfitEngine` produces:
- Gross income, net profit, ROI, profit margin, break-even price.
- Best/average/worst case scenarios.
- Risk analysis.

Results are saved to `ProfitAnalysisHistory`.

---

## Fertilizer Planner

**App:** `fertilizer_recommendation`

The `CropNutritionPlanView` (`POST /api/fertilizer/plan/`) uses:

1. Farm soil nutrient data (N, P, K, pH) from the `Farm` model.
2. Crop nutrient requirements (from the fertilizer dataset).
3. `fertilizer_model.pkl` + `fertilizer_encoders.pkl` for classification.
4. Nutrient deficit calculation → recommended fertilizer, dosage, total quantity, and cost.
5. Application schedule (split application timeline by growth stage).
6. Alternative fertilizer options.
7. Protection plan (pest, weed, disease, micronutrient measures).
8. Weather snapshot advisory.
9. Cost summary (itemised).
10. Safety warnings.

Results are saved to `FertilizerRecommendationHistory`.

---

## Disease Detection

**App:** `disease_detection`

`PredictDiseaseView` (`POST /api/disease/predict/`) accepts a multipart image upload and:

1. Decodes the image using OpenCV and PIL.
2. Preprocesses and runs inference via `DiseasePredictor` (Keras CNN — `disease_model.keras`).
3. Maps the predicted class index to a disease name using `class_indices.json`.
4. Looks up treatment and description from `disease_info.csv`.
5. Returns disease name, confidence score, and treatment advice.

The `DiseasePredictor` is loaded into memory once at Django startup (`disease_detection/apps.py`).

---

## AI Assistant

**App:** `ai_assistant`

`ChatAPIView` (`POST /api/assistant/chat/`) processes user messages through:

1. `context_builder.py` — builds farm context (soil data, weather, latest recommendation) to enrich the prompt.
2. `prompt_builder.py` — constructs the system prompt with farm context.
3. `groq_client.py` — calls the **Groq API** (`llama-3.3-70b-versatile` primary, `llama-3.1-8b-instant` fallback).
4. Saves the user message and assistant reply to `Conversation` / `Message` models.

Conversations are listed (`GET /api/assistant/conversations/`), retrieved, renamed (PATCH), or deleted per user.

**Required env:** `GROQ_API_KEY`

---

## Notifications

**App:** `notifications`

`NotificationGenerateView` (`POST /api/notifications/generate/`) generates context-aware smart notifications for the active farm based on:
- Weather data (temperature extremes, rain alerts).
- Crop recommendation status.
- Market price signals.
- Disease risk indicators.

A `unique_hash` field prevents duplicate notifications from being stored. Notifications are typed: `weather`, `irrigation`, `market`, `disease`, or `crop`.

---

## PDF Generation

**Backend (Market Report):**  
`market_forecast/services/report_service.py` — Uses **ReportLab** (A4 layout, tables, paragraphs) and **Matplotlib** to generate a structured PDF market intelligence report. Returned as a binary blob to the frontend (`Content-Type: application/pdf`).

**Frontend (Fertilizer Plan):**  
`src/utils/pdfGenerator.js` — Client-side HTML-to-print PDF generation for the fertilizer field schedule. Does not use the backend.

---

## Error Handling

- A **custom DRF exception handler** is registered in `settings.py` (`authenticate.services.custom_exception_handler`) to standardise all error responses.
- Views return structured JSON with `success`, `message`, and `errors` fields.
- Model loading failures (disease model, ML models) are caught at startup with console error messages; the server continues to run.
- Weather and market API failures fall back to cached data where available.

---

## Development Commands

```bash
# Run the development server
python manage.py runserver

# Create and apply migrations
python manage.py makemigrations
python manage.py migrate

# Create a superuser for Django admin
python manage.py createsuperuser

# Open the Django shell
python manage.py shell

# Run tests
python manage.py test
```

---

## CORS

`CORS_ALLOW_ALL_ORIGINS = True` is set in `settings.py` for local development. Restrict this in production using `CORS_ALLOWED_ORIGINS`.
