# AgriNova — Frontend

React-based single-page application that provides farmers with an intelligent dashboard for crop recommendations, yield prediction, market intelligence, disease detection, fertilizer planning, profit analysis, and an AI-powered farming assistant.

---

## Purpose

The frontend is the user-facing layer of the AgriNova platform. It communicates exclusively with the Django REST API backend over HTTP and is responsible for all UI rendering, state management, routing, and PDF generation on the client side.

---

## Technology Stack

| Technology | Version | Purpose |
|---|---|---|
| React | ^19.2.7 | UI framework |
| Vite | ^8.1.1 | Build tool and dev server |
| React Router DOM | ^7.18.1 | Client-side routing |
| Tailwind CSS | ^4.3.2 | Utility-first styling (via `@tailwindcss/vite` plugin) |
| Framer Motion | ^12.42.2 | Page and component animations |
| Axios | ^1.18.1 | HTTP client for API communication |
| Chart.js + react-chartjs-2 | ^4.5.1 / ^5.3.1 | Data visualisation charts |
| Leaflet + react-leaflet | ^1.9.4 / ^5.0.0 | Interactive maps |
| Lucide React | ^1.23.0 | Icon library |
| React Markdown + remark-gfm | ^10.1.0 / ^4.0.1 | Markdown rendering (AI Assistant) |
| oxlint | ^1.71.0 | Linter (dev) |

---

## Installation

```bash
# From the AgriNova-Frontend directory
cd AgriNova-Frontend

# Install dependencies
npm install
```

**Node.js** is required. The project uses Vite with ES modules.

---

## Environment Variables

Create a `.env` file in `AgriNova-Frontend/` :

| Variable | Description |
|---|---|
| `VITE_API_BASE_URL` | Backend API base URL (for network/Wi-Fi hosting) |

Example:

```env
VITE_API_BASE_URL=http://<BACKEND_IP>:8000/api

> **Note:** The active API base URL in `src/services/api.js` is currently hardcoded to `http://localhost:8000/api`. The `.env` variable is a convenience reference for switching to a network IP.

---

## Running the Development Server

```bash
npm run dev
```

The app runs at `http://localhost:5173` by default (Vite).

---

## Build / Production

```bash
# Build for production
npm run build

# Preview the production build locally
npm run preview
```

Output is written to the `dist/` directory.

---

## Linting

```bash
npm run lint
```

Uses **oxlint** (configured via `.oxlintrc.json`).

---

## Folder Structure

```
AgriNova-Frontend/
├── public/                  # Static public assets
├── src/
│   ├── App.jsx              # Root component — router, providers, landing page
│   ├── main.jsx             # React entry point
│   ├── App.css              # App-level global styles
│   ├── index.css            # Base CSS / Tailwind directives
│   ├── assets/              # Static images and icons
│   ├── components/          # Shared layout and utility components
│   │   ├── MainLayout.jsx           # Sidebar + header shell for all protected pages
│   │   ├── MarketForecastResult.jsx # Market result detail component
│   │   ├── NotificationBell.jsx     # Real-time notification bell in the header
│   │   └── ProtectedRoute.jsx       # Route guard — redirects unauthenticated users
│   ├── context/             # React context providers
│   │   ├── AuthContext.jsx          # Authentication state and actions
│   │   ├── FarmContext.jsx          # Farm list and active-farm state
│   │   ├── auth-context.js          # AuthContext object export
│   │   └── farm-context.js          # FarmContext object export
│   ├── pages/               # Full page components (one per route)
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   ├── ForgotPassword.jsx
│   │   ├── Profile.jsx
│   │   ├── Dashboard.jsx
│   │   ├── AddFarm.jsx
│   │   ├── SelectFarm.jsx
│   │   ├── Weather.jsx
│   │   ├── CropRecommendation.jsx
│   │   ├── RecommendationHistory.jsx
│   │   ├── RecommendationResult.jsx
│   │   ├── YieldPrediction.jsx
│   │   ├── ProfitAnalysis.jsx
│   │   ├── FertilizerRecommendation.jsx
│   │   ├── MarketIntelligence.jsx
│   │   ├── MarketIntelligenceHistory.jsx
│   │   ├── DiseaseDetection.jsx
│   │   ├── Assistant.jsx
│   │   └── NotificationsPage.jsx
│   ├── services/            # API service layer
│   │   ├── api.js                   # Axios instance, interceptors, all API helpers
│   │   ├── assistantService.js      # Assistant-specific helpers
│   │   ├── mlService.js             # ML endpoint helpers
│   │   └── weatherService.js        # Weather helper stub
│   └── utils/               # Utility functions
│       ├── pdfGenerator.js          # Client-side fertilizer plan PDF generator
│       └── areaConverter.js         # Farm area unit conversion utility
├── index.html               # Vite HTML entry point
├── vite.config.js           # Vite + Tailwind CSS + React plugin configuration
├── package.json
└── .env                     # Environment variables (gitignored)
```

---

## Routing

All routing is handled by **React Router DOM v7** (`BrowserRouter`). Routes are defined in `App.jsx`.

| Path | Page | Auth Required |
|---|---|---|
| `/` | Landing Page | No |
| `/login` | Login | No |
| `/register` | Register | No |
| `/forgot-password` | Forgot Password / OTP Reset | No |
| `/dashboard` | Dashboard | **Yes** |
| `/profile` | Profile | **Yes** |
| `/complete-profile` | Profile (completion flow) | **Yes** |
| `/add-farm` | Add/Edit Farm | **Yes** |
| `/select-farm` | Farm Selection | **Yes** |
| `/farms` | Farm Selection (alias) | **Yes** |
| `/notifications` | Notifications | **Yes** |
| `/crop-recommendation` | Crop Recommendation | **Yes** |
| `/recommendation-history` | Recommendation History | **Yes** |
| `/weather` | Weather | **Yes** |
| `/market-intelligence` | Market Intelligence | **Yes** |
| `/market-intelligence/history` | Market Intelligence History | **Yes** |
| `/yield-prediction` | Yield Prediction | **Yes** |
| `/profit-prediction` | Profit Analysis | **Yes** |
| `/fertilizers` | Fertilizer Planner | **Yes** |
| `/disease-detection` | Disease Detection | **Yes** |
| `/assistant` | AI Assistant | **Yes** |
| `/settings` | Redirects to Dashboard | **Yes** |

Protected routes are wrapped in `<ProtectedRoute />`, which checks for a valid access token in `localStorage` or `sessionStorage` and redirects to `/login` if absent.

Page transitions use **Framer Motion** `AnimatePresence` in `AnimatedRoutes`.

---

## Authentication Flow

Authentication uses **JWT tokens** (access + refresh) issued by the backend.

1. **Register** — `POST /api/auth/register/` creates a new account, then auto-logs in.
2. **Login** — `POST /api/auth/login/` returns `access` and `refresh` tokens.
   - Tokens stored in `localStorage` (Remember Me) or `sessionStorage` (session only).
3. **Token Refresh** — The Axios response interceptor automatically retries a 401 request after refreshing via `POST /api/auth/token/refresh/`.
4. **Profile Check** — After login, `GET /api/profile/` is called. If `profile_completed` is `false`, the user is redirected to `/complete-profile`.
5. **Logout** — `POST /api/auth/logout/` blacklists the refresh token; tokens are removed from storage and the user is navigated to `/login`.
6. **Forgot Password** — Three-step OTP flow:
   - `POST /api/auth/forgot-password/` → sends OTP email
   - `POST /api/auth/verify-otp/` → validates the OTP
   - `POST /api/auth/reset-password/` → updates the password

---

## State Management

### AuthContext (`src/context/AuthContext.jsx`)

Provides global authentication state. Exposed values:

| Value | Type | Description |
|---|---|---|
| `user` | Object / null | Mapped user profile object |
| `loading` | boolean | True while the initial auth check is running |
| `login(username, password, rememberMe)` | async function | Logs in and navigates |
| `register(name, email, password)` | async function | Registers then auto-logs in |
| `logout()` | async function | Clears tokens and navigates to `/login` |
| `refreshUserProfile()` | async function | Re-fetches the profile from the backend |

### FarmContext (`src/context/FarmContext.jsx`)

Provides the farm list and the currently active farm. Exposed values:

| Value | Type | Description |
|---|---|---|
| `farms` | Array | All farms belonging to the user |
| `selectedFarm` | Object / null | The currently active farm |
| `isFarmsLoaded` | boolean | True once the first farm fetch completes |
| `selectFarm(farmId)` | async function | Sets a farm as active |
| `changeFarm(farmId)` | async function | Alias for `selectFarm` |
| `addFarm(farmData)` | async function | Creates a new farm |
| `editFarm(farmId, data)` | async function | Updates an existing farm |
| `deleteFarm(farmId)` | async function | Deletes a farm |
| `refreshFarms()` | async function | Re-fetches all farms from the backend |

`FarmContext` re-syncs whenever the `AuthContext` user changes.

---

## API / Service Integration

All API calls go through a single **Axios instance** in `src/services/api.js` with base URL `http://localhost:8000/api`.

**Request interceptor** — attaches `Authorization: Bearer <access_token>` to every request.  
**Response interceptor** — on `401`, silently refreshes the access token and retries the original request. If the refresh also fails, tokens are cleared and the user is redirected to `/login`.

### Exported API Helpers

| Helper | Method | Endpoint |
|---|---|---|
| `fetchUserProfile` | GET | `/profile/` |
| `updateUserProfile` | PUT | `/profile/` |
| `fetchFarms` | GET | `/farms/` |
| `createFarmApi` | POST | `/farms/` |
| `selectFarmApi` | POST | `/farms/select/<id>/` |
| `deleteFarmApi` | DELETE | `/farms/<id>/` |
| `fetchDashboardApi` | GET | `/dashboard/` |
| `forgotPassword` | POST | `/auth/forgot-password/` |
| `verifyOTP` | POST | `/auth/verify-otp/` |
| `resetPassword` | POST | `/auth/reset-password/` |
| `geocodeLocation` | GET | OpenStreetMap Nominatim (external) |
| `predictCropApi` | POST | `/recommendation/predict/` |
| `fetchAvailableCropsApi` | GET | `/recommendation/crops/<farm_id>/` |
| `fetchRecommendationHistoryApi` | GET | `/recommendation/history/` |
| `fetchRecommendationDetailApi` | GET | `/recommendation/history/<id>/` |
| `fetchYieldSummaryApi` | GET | `/recommendation/yield-summary/` |
| `fetchProfitAnalysisApi` | POST | `/profit-analysis/` |
| `fetchMarketIntelligenceApi` | GET | `/market-forecast/intelligence/` |
| `downloadMarketReportApi` | GET | `/market-forecast/report/` |
| `fetchCropMarketPriceApi` | GET | `/market-forecast/crop-price/` |
| `fetchHistoricalMarketDataApi` | GET | `/market-forecast/explorer/` |
| `fetchMarketForecastHistoryApi` | GET | `/market-forecast/history/` |
| `fetchMarketForecastDetailApi` | GET | `/market-forecast/history/<id>/` |
| `fetchNotificationsApi` | GET | `/notifications/` |
| `markNotificationReadApi` | PATCH | `/notifications/<id>/read/` |
| `markAllNotificationsReadApi` | POST | `/notifications/mark-all-read/` |
| `deleteNotificationApi` | DELETE | `/notifications/<id>/` |
| `clearAllNotificationsApi` | DELETE | `/notifications/clear-all/` |
| `generateSmartNotificationsApi` | POST | `/notifications/generate/` |
| `generateTestNotificationApi` | POST | `/notifications/test-generate/` |
| `chatWithAssistantApi` | POST | `/assistant/chat/` |
| `fetchConversationsApi` | GET | `/assistant/conversations/` |
| `fetchConversationDetailApi` | GET | `/assistant/conversations/<id>/` |
| `renameConversationApi` | PATCH | `/assistant/conversations/<id>/` |
| `deleteConversationApi` | DELETE | `/assistant/conversations/<id>/` |
| `recommendFertilizerApi` | POST | `/fertilizer/plan/` |
| `fetchFertilizerHistoryApi` | GET | `/fertilizer/history/` |
| `deleteFertilizerHistoryApi` | DELETE | `/fertilizer/history/<id>/` |
| `fetchFertilizerMasterApi` | GET | `/fertilizer/master/` |
| `fetchCropsApi` | GET | `/fertilizer/crops/` |

A simple in-memory cache (`availableCropsCache`) is used for the available crops endpoint to avoid repeated API calls.

---

## Pages / Modules

### Dashboard
Overview panel showing farm summary, recent activity, and quick navigation to the main modules.

### Farm Management (`/add-farm`, `/select-farm`, `/farms`)
- **AddFarm** — Multi-step form for creating or editing a farm. Captures soil nutrient data (N, P, K, pH, and micronutrients), irrigation type, water availability, area, and location. Includes a Leaflet map with geocoding via OpenStreetMap Nominatim.
- **SelectFarm** — Lists all user farms, allows selecting the active farm or deleting farms.

### Weather (`/weather`)
Fetches real-time weather and a 7-day forecast from the backend (`GET /api/weather/current/`) using the active farm's GPS coordinates.

### Crop Recommendation (`/crop-recommendation`, `/recommendation-history`)
- **Modes:** AI (soil test data) or Quick (no soil data).
- **Types:** Best Crop (top 4 ML predictions ranked by probability) or Compare (user selects specific crops).
- History is viewable in `RecommendationHistory` and `RecommendationResult`.

### Yield Prediction (`/yield-prediction`)
Displays expected yield estimates for the active farm and crop using the yield ML model output returned by the recommendation service.

### Profit Analysis (`/profit-prediction`)
Combines yield, market price prediction, and government cost datasets (CACP/DES) to display gross income, net profit, ROI, profit margin, break-even price, and optimistic/average/pessimistic scenarios.

### Fertilizer Planner (`/fertilizers`)
Generates a crop-specific fertilizer plan including nutrient deficit analysis, application schedule, alternative fertilizer options, cost summary, weather advisory, and a downloadable PDF field schedule.

### Market Intelligence (`/market-intelligence`, `/market-intelligence/history`)
Displays current and historical mandi prices sourced from the data.gov.in API via the backend cache. Shows best market, price trend, and predicted 3-month price. Supports downloading a backend-generated PDF market report.

### Disease Detection (`/disease-detection`)
User uploads a plant leaf image. The backend classifies it using a Keras CNN model and returns the disease name, confidence, and treatment advice.

### AI Assistant (`/assistant`)
Persistent multi-conversation chat interface powered by Groq LLM (`llama-3.3-70b-versatile`). Conversations are saved per user. Supports listing, renaming, and deleting conversations. Responses are rendered as Markdown.

### Notifications (`/notifications`)
Displays farm-specific smart notifications (weather alerts, irrigation reminders, market signals, disease risk, crop advice). Supports read/unread management and bulk clear.

### Profile (`/profile`, `/complete-profile`)
User profile management — full name, phone number, preferred language, and profile photo upload. Profile completion is required before accessing the main modules.

---

## Main UI Features

- Animated landing page with Framer Motion and a background overlay.
- Collapsible sidebar navigation (`MainLayout.jsx`) with active route highlighting.
- Notification bell with unread count badge.
- Leaflet interactive map in the farm creation form.
- Chart.js charts in Market Intelligence and Profit Analysis.
- Client-side PDF generation for the fertilizer plan.
- Markdown rendering for AI Assistant responses.
- Multi-step wizard forms for crop recommendation.

---

## Error and Loading Handling

- All API calls are wrapped in `try/catch` with inline error messages.
- Loading states are managed with local `useState` booleans showing spinners or skeletons.
- The Axios interceptor handles silent 401 token refresh. On refresh failure, the user is redirected to `/login`.
- `ProtectedRoute` blocks access until the auth check (`loading === false`) completes.
- `FarmContext` gracefully resets to an empty state on fetch failures.
