# AgriNova - Database Schema Documentation

> **Complete Database Structure & Model Reference Guide**  
> **Version:** 1.0.0  
> **Generated:** August 2026  
> **Target Database Engine:** SQLite / PostgreSQL / MySQL Compliant (Django ORM)

---

## Table of Contents

1. [Database Architecture & Entity Relationship Overview](#1-database-architecture--entity-relationship-overview)
2. [Database Relationship Diagram](#2-database-relationship-diagram)
3. [Table Dependency Flow](#3-table-dependency-flow)
4. [Detailed Table Specifications](#4-detailed-table-specifications)
   - [4.1 Authentication Tables](#41-authentication-tables)
     - [`auth_user`](#411-auth_user-django-built-in-user)
     - [`authenticate_passwordresetotp`](#412-authenticate_passwordresetotp-passwordresetotp)
   - [4.2 Farm Tables](#42-farm-tables)
     - [`farms_farmerprofile`](#421-farms_farmerprofile-farmerprofile)
     - [`farms_farm`](#422-farms_farm-farm)
   - [4.3 Weather Cache Tables](#43-weather-cache-tables)
     - [`weather_weathercache`](#431-weather_weathercache-weathercache)
   - [4.4 Recommendation & History Tables](#44-recommendation--history-tables)
     - [`recommendation_recommendationhistory`](#441-recommendation_recommendationhistory-recommendationhistory)
   - [4.5 Market Cache & History Tables](#45-market-cache--history-tables)
     - [`market_forecast_marketcache`](#451-market_forecast_marketcache-marketcache)
     - [`market_forecast_marketforecasthistory`](#452-market_forecast_marketforecasthistory-marketforecasthistory)
   - [4.6 Profit Analysis Tables](#46-profit-analysis-tables)
     - [`profit_analysis_profitanalysishistory`](#461-profit_analysis_profitanalysishistory-profitanalysishistory)
   - [4.7 Fertilizer Recommendation Tables](#47-fertilizer-recommendation-tables)
     - [`fertilizer_recommendation_fertilizerrecommendationhistory`](#471-fertilizer_recommendation_fertilizerrecommendationhistory-fertilizerrecommendationhistory)
   - [4.8 Notification Tables](#48-notification-tables)
     - [`notifications_notification`](#481-notifications_notification-notification)
   - [4.9 AI Assistant Tables](#49-ai-assistant-tables)
     - [`ai_assistant_conversation`](#491-ai_assistant_conversation-conversation)
     - [`ai_assistant_message`](#492-ai_assistant_message-message)
   - [4.10 Disease Detection Tables](#410-disease-detection-tables)
     - [Disease Detection Database Model](#4101-disease-detection-database-model-not-implemented)
5. [Database Design Notes & Storage Strategy](#5-database-design-notes--storage-strategy)
6. [Cache Strategy & Maintenance](#6-cache-strategy--maintenance)
7. [Retention Policy](#7-retention-policy)

---

## 1. Database Architecture & Entity Relationship Overview

The AgriNova database schema is built using Django ORM. The data model follows a centralized user-and-farm hub design:

- **Core User Hub:** `auth_user` is the master identity record. `farms_farmerprofile` maintains a 1-to-1 extension link with `auth_user`.
- **Farm Ownership:** A single user can own multiple farms (`farms_farm`, 1-to-N).
- **Module Linkage:** Analytical operations (weather caching, crop recommendations, fertilizer plans, market forecasts, profit analyses, notifications, and AI assistant chats) directly reference both `auth_user` and `farms_farm` as foreign key targets.
- **Relational Cascading:** Cascading deletions (`ON DELETE CASCADE`) are enforced for user-owned sub-resources (farms, history records, OTPs), while `SET_NULL` is used for non-critical associations (e.g. notifications when a farm is removed).

---

## 2. Database Relationship Diagram

```mermaid
erDiagram
    auth_user ||--|| farms_farmerprofile : "has profile (1:1)"
    auth_user ||--o{ authenticate_passwordresetotp : "requests OTP (1:N)"
    auth_user ||--o{ farms_farm : "owns (1:N)"
    
    farms_farm ||--|| weather_weathercache : "caches weather (1:1)"
    
    auth_user ||--o{ recommendation_recommendationhistory : "generates (1:N)"
    farms_farm ||--o{ recommendation_recommendationhistory : "evaluated on (1:N)"
    
    auth_user ||--o{ fertilizer_recommendation_fertilizerrecommendationhistory : "receives (1:N)"
    farms_farm ||--o{ fertilizer_recommendation_fertilizerrecommendationhistory : "targets (1:N)"
    
    auth_user ||--o{ market_forecast_marketforecasthistory : "requests forecast (1:N)"
    farms_farm ||--o{ market_forecast_marketforecasthistory : "originates from (1:N)"
    recommendation_recommendationhistory ||--o| market_forecast_marketforecasthistory : "links recommendation (1:1)"
    
    auth_user ||--o{ profit_analysis_profitanalysishistory : "analyzes (1:N)"
    farms_farm ||--o{ profit_analysis_profitanalysishistory : "calculates for (1:N)"
    recommendation_recommendationhistory ||--o| profit_analysis_profitanalysishistory : "links recommendation (1:1)"
    
    auth_user ||--o{ notifications_notification : "notified (1:N)"
    farms_farm ||--o| notifications_notification : "alerts for (1:N)"
    
    auth_user ||--o{ ai_assistant_conversation : "initiates (1:N)"
    farms_farm ||--o| ai_assistant_conversation : "context farm (1:N)"
    ai_assistant_conversation ||--o{ ai_assistant_message : "contains (1:N)"
    
    market_forecast_marketcache }|--|| market_forecast_marketforecasthistory : "independent cache"
```

---

## 3. Table Dependency Flow

```
[auth_user]
   │
   ├──> [farms_farmerprofile]
   ├──> [authenticate_passwordresetotp]
   │
   └──> [farms_farm]
           │
           ├──> [weather_weathercache]
           ├──> [recommendation_recommendationhistory] ──┐
           ├──> [fertilizer_recommendation_...]         │
           ├──> [market_forecast_marketforecasthistory] ◄┼── (Optional FK)
           ├──> [profit_analysis_profitanalysishistory] ◄┘
           ├──> [notifications_notification]
           └──> [ai_assistant_conversation] ──> [ai_assistant_message]

[market_forecast_marketcache] (Independent Cache Table)
```

---

## 4. Detailed Table Specifications

### 4.1 Authentication Tables

#### 4.1.1 `auth_user` (Django Built-in User)
- **Model Name:** `django.contrib.auth.models.User`
- **Purpose:** Central Django authentication and user identity directory.
- **Used By Module:** Authentication, Profile, Dashboard, All History Modules.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | Integer | No | Auto Increment | Yes | None | Primary Key | Unique user identifier |
| `username` | VarChar(150) | No | None | No | None | Unique Index | User login handle (set to email) |
| `email` | VarChar(254) | No | `""` | No | None | Standard Index | User email address |
| `password` | VarChar(128) | No | None | No | None | None | Argon2 / PBKDF2 hashed password string |
| `first_name` | VarChar(150) | No | `""` | No | None | None | User given name |
| `last_name` | VarChar(150) | No | `""` | No | None | None | User family name |
| `is_staff` | Boolean | No | `False` | No | None | None | Django admin access flag |
| `is_active` | Boolean | No | `True` | No | None | None | Account activation status |
| `is_superuser` | Boolean | No | `False` | No | None | None | Superuser administrative status |
| `last_login` | DateTime | Yes | `NULL` | No | None | None | Timestamp of last authentication |
| `date_joined` | DateTime | No | `now()` | No | None | None | Account creation timestamp |

---

#### 4.1.2 `authenticate_passwordresetotp` (`PasswordResetOTP`)
- **Model Name:** `authenticate.models.PasswordResetOTP`
- **Purpose:** Stores 6-digit One-Time Passwords (OTPs) for password resets with expiration tracking.
- **Used By Module:** Authentication Module (Forgot Password / Verify OTP).

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Unique OTP record ID |
| `user_id` | Integer | No | None | No | `auth_user.id` | FK (`CASCADE`) | Target user requesting reset |
| `otp` | VarChar(6) | No | None | No | None | None | 6-digit numeric OTP code |
| `created_at` | DateTime | No | `now()` | No | None | Ordering `[-created_at]` | Timestamp of OTP generation |
| `expires_at` | DateTime | No | None | No | None | None | Expiration timestamp (created_at + 5 mins) |
| `is_verified` | Boolean | No | `False` | No | None | None | Flag indicating if OTP was successfully redeemed |
| `attempts` | Integer | No | `0` | No | None | None | Count of verification attempts |

---

### 4.2 Farm Tables

#### 4.2.1 `farms_farmerprofile` (`FarmerProfile`)
- **Model Name:** `farms.models.FarmerProfile`
- **Purpose:** Stores personal details, profile picture, and onboarding status linked 1-to-1 with `User`.
- **Used By Module:** Profile Module, Dashboard Module.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Profile record ID |
| `user_id` | Integer | No | None | No | `auth_user.id` | Unique FK (`CASCADE`) | 1-to-1 link to `auth_user` |
| `full_name` | VarChar(255) | No | None | No | None | None | Farmer's complete legal name |
| `phone_number` | VarChar(15) | No | None | No | None | None | Primary contact telephone number |
| `preferred_language` | VarChar(50) | No | `'English'` | No | None | None | Interface language preference |
| `profile_photo` | Image (VarChar) | Yes | `NULL` | No | None | None | Path to uploaded image in `media/profiles/` |
| `profile_completed` | Boolean | No | `False` | No | None | None | Indicates if initial onboarding is complete |
| `created_at` | DateTime | No | `now()` | No | None | None | Record creation timestamp |
| `updated_at` | DateTime | No | `now()` | No | None | None | Record last modification timestamp |

---

#### 4.2.2 `farms_farm` (`Farm`)
- **Model Name:** `farms.models.Farm`
- **Purpose:** Core table storing physical farm location, land area, soil primary/secondary/micronutrient test values, and active session status.
- **Used By Module:** Farm Management, Dashboard, Weather, Recommendation, Fertilizer, Market, Profit, Notifications, AI Assistant.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Unique farm identifier |
| `user_id` | Integer | No | None | No | `auth_user.id` | FK (`CASCADE`) | Owner user account ID |
| `farm_name` | VarChar(255) | No | None | No | None | None | User-assigned name for farm |
| `state` | VarChar(100) | No | None | No | None | None | State / Province name |
| `district` | VarChar(100) | No | None | No | None | None | District name |
| `taluka` | VarChar(100) | No | None | No | None | None | Sub-district / Taluka name |
| `village` | VarChar(100) | No | None | No | None | None | Village / Town name |
| `pincode` | VarChar(10) | Yes | `NULL` | No | None | None | Postal code |
| `latitude` | Float | Yes | `NULL` | No | None | None | GPS Latitude coordinate |
| `longitude` | Float | Yes | `NULL` | No | None | None | GPS Longitude coordinate |
| `farm_area` | Decimal(10,2) | No | None | No | None | None | Land area quantity |
| `area_unit` | VarChar(20) | No | `'Acres'` | No | None | None | Measurement unit (Acres/Hectares/Bigha/Guntha) |
| `soil_type` | VarChar(100) | No | None | No | None | None | Soil classification (Alluvial, Black, Red, etc.) |
| `irrigation_type` | VarChar(100) | No | None | No | None | None | Irrigation method (Drip, Sprinkler, Rainfed) |
| `water_availability` | VarChar(100) | No | None | No | None | None | Water supply reliability (High, Medium, Low) |
| `is_active` | Boolean | No | `False` | No | None | None | Active selection flag for user session |
| `nitrogen` | Float | Yes | `NULL` | No | None | Range `[0.0, 1000.0]` | Nitrogen (N) content in kg/ha |
| `phosphorus` | Float | Yes | `NULL` | No | None | Range `[0.0, 1000.0]` | Phosphorus (P) content in kg/ha |
| `potassium` | Float | Yes | `NULL` | No | None | Range `[0.0, 1000.0]` | Potassium (K) content in kg/ha |
| `soil_ph` | Float | Yes | `NULL` | No | None | Range `[0.0, 14.0]` | Soil pH reaction value |
| `sulphur` | Float | Yes | `NULL` | No | None | Range `[0.0, 500.0]` | Sulphur (S) content in kg/ha |
| `calcium` | Float | Yes | `NULL` | No | None | Range `[0.0, 2000.0]` | Calcium (Ca) content in kg/ha |
| `magnesium` | Float | Yes | `NULL` | No | None | Range `[0.0, 1000.0]` | Magnesium (Mg) content in kg/ha |
| `zinc` | Float | Yes | `NULL` | No | None | Range `[0.0, 100.0]` | Zinc (Zn) content in ppm |
| `boron` | Float | Yes | `NULL` | No | None | Range `[0.0, 100.0]` | Boron (B) content in ppm |
| `iron` | Float | Yes | `NULL` | No | None | Range `[0.0, 200.0]` | Iron (Fe) content in ppm |
| `manganese` | Float | Yes | `NULL` | No | None | Range `[0.0, 200.0]` | Manganese (Mn) content in ppm |
| `copper` | Float | Yes | `NULL` | No | None | Range `[0.0, 100.0]` | Copper (Cu) content in ppm |
| `organic_carbon` | Float | Yes | `NULL` | No | None | None | Organic Carbon percentage (%) |
| `electrical_conductivity`| Float | Yes | `NULL` | No | None | None | Soil Salinity EC in dS/m |
| `soil_moisture` | Float | Yes | `NULL` | No | None | None | Soil Moisture percentage (%) |
| `last_soil_test_date` | Date | Yes | `NULL` | No | None | None | Date of laboratory soil test |
| `created_at` | DateTime | No | `now()` | No | None | Ordering `[-created_at]`| Record creation timestamp |
| `updated_at` | DateTime | No | `now()` | No | None | None | Record update timestamp |

---

### 4.3 Weather Cache Tables

#### 4.3.1 `weather_weathercache` (`WeatherCache`)
- **Model Name:** `weather.models.WeatherCache`
- **Purpose:** Caches weather API payloads per farm to prevent redundant Open-Meteo requests.
- **Used By Module:** Weather Module, Dashboard, Notifications Engine.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Unique cache record ID |
| `farm_id` | BigInt | No | None | No | `farms_farm.id` | Unique FK (`CASCADE`)| 1-to-1 cache link per farm |
| `current_weather` | JSON | Yes | `NULL` | No | None | None | Live weather observation JSON |
| `yesterday_hourly_forecast`| JSON | Yes | `NULL` | No | None | None | 24-hour historical weather JSON |
| `today_hourly_forecast` | JSON | Yes | `NULL` | No | None | None | 24-hour today forecast JSON |
| `weekly_hourly_forecast` | JSON | Yes | `NULL` | No | None | None | 7-day hourly forecast JSON |
| `daily_forecast` | JSON | Yes | `NULL` | No | None | None | 7-day daily summary JSON |
| `current_updated_at` | DateTime | Yes | `NULL` | No | None | None | Timestamp of last live weather sync |
| `today_updated_at` | DateTime | Yes | `NULL` | No | None | None | Timestamp of last 6h forecast sync |
| `weekly_updated_at` | DateTime | Yes | `NULL` | No | None | None | Timestamp of last 24h weekly forecast sync |
| `daily_updated_at` | DateTime | Yes | `NULL` | No | None | None | Timestamp of last 24h daily summary sync |
| `api_provider` | VarChar(50) | No | `'open-meteo'`| No | None | None | Meteorological API provider name |

---

### 4.4 Recommendation & History Tables

#### 4.4.1 `recommendation_recommendationhistory` (`RecommendationHistory`)
- **Model Name:** `recommendation.models.RecommendationHistory`
- **Purpose:** Persistent log storing all crop recommendation predictions, soil snapshots, weather snapshots, confidence scores, and explanations.
- **Used By Module:** Crop Recommendation, Yield Prediction, Recommendation History, Dashboard, Profit Analysis.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Recommendation record ID |
| `user_id` | Integer | No | None | No | `auth_user.id` | FK (`CASCADE`) | User who generated recommendation |
| `farm_id` | BigInt | No | None | No | `farms_farm.id` | FK (`CASCADE`) | Target farm ID |
| `recommendation_mode` | VarChar(50) | No | `'AI'` | No | Choices `AI/Quick` | Evaluation mode (Soil vs Default) |
| `recommendation_type` | VarChar(50) | No | `'BEST'` | No | Choices `BEST/COMPARE` | Operation type (Best crop vs Compare) |
| `input_values` | JSON | No | `{}` | No | None | None | Input N, P, K, pH, and requested crops |
| `weather_snapshot` | JSON | No | `{}` | No | None | None | 7-day temp, humidity, rain snapshot |
| `recommended_crop` | VarChar(255) | No | None | No | None | Standard Index | Name of top recommended crop |
| `expected_yield` | Float | Yes | `NULL` | No | None | None | Calculated yield in kg/ha |
| `confidence` | Float | No | `0.0` | No | None | None | Prediction confidence percentage |
| `results_payload` | JSON | No | `{}` | No | None | None | Full structured ML prediction dictionary |
| `explanation` | JSON | No | `[]` | No | None | None | Array of agronomic explanation strings |
| `prediction_source` | VarChar(100) | No | `'ML Model'` | No | None | None | Engine label (ML Model vs Rule) |
| `created_at` | DateTime | No | `now()` | No | None | Ordering `[-created_at]`| Generation timestamp |
| `updated_at` | DateTime | No | `now()` | No | None | None | Modification timestamp |

---

### 4.5 Market Cache & History Tables

#### 4.5.1 `market_forecast_marketcache` (`MarketCache`)
- **Model Name:** `market_forecast.models.MarketCache`
- **Purpose:** Stores mandi price data and updates 7-day, 30-day, and 365-day rolling price histories per crop and market.
- **Used By Module:** Market Intelligence, Market Cache Service.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Cache entry ID |
| `crop` | VarChar(100) | No | None | No | None | Composite Unique `(crop, state, district, market)` | Target commodity name |
| `state` | VarChar(100) | No | None | No | None | Composite Unique | State location |
| `district` | VarChar(100) | No | None | No | None | Composite Unique | District location |
| `market` | VarChar(100) | No | None | No | None | Composite Unique | Mandi / Market name |
| `current_price` | JSON | No | `{}` | No | None | None | Latest price record (Min, Max, Modal) |
| `weekly_price_history` | JSON | No | `[]` | No | None | None | Rolling 7-day price array |
| `monthly_price_history` | JSON | No | `[]` | No | None | None | Rolling 30-day price array |
| `yearly_price_history` | JSON | No | `[]` | No | None | None | Rolling 365-day price array |
| `last_updated` | DateTime | No | `now()` | No | None | None | Auto-update timestamp |
| `api_provider` | VarChar(50) | No | `'data.gov.in'`| No | None | None | Price source API label |

---

#### 4.5.2 `market_forecast_marketforecasthistory` (`MarketForecastHistory`)
- **Model Name:** `market_forecast.models.MarketForecastHistory`
- **Purpose:** Stores generated market intelligence price forecasts and trend analytics.
- **Used By Module:** Market Intelligence Module, Market History View.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Forecast log ID |
| `user_id` | Integer | No | None | No | `auth_user.id` | FK (`CASCADE`) | User account ID |
| `farm_id` | BigInt | No | None | No | `farms_farm.id` | FK (`CASCADE`) | Associated farm ID |
| `recommendation_history_id`| BigInt | Yes | `NULL` | No | `recommendation...id`| FK (`CASCADE`)| Optional linked recommendation ID |
| `crop` | VarChar(100) | No | None | No | None | None | Commodity name |
| `state` | VarChar(100) | No | None | No | None | None | Target state |
| `district` | VarChar(100) | No | None | No | None | None | Target district |
| `best_market` | VarChar(255) | No | None | No | None | None | Top performing mandi name |
| `best_modal_price` | Decimal(10,2) | No | None | No | None | None | Current modal price (INR/Quintal) |
| `markets_data` | JSON | No | `[]` | No | None | None | Complete list of surrounding mandi prices |
| `forecast_price` | Decimal(10,2) | Yes | `NULL` | No | None | None | 3-month harvest price forecast (INR/Quintal)|
| `price_difference` | Decimal(10,2) | Yes | `NULL` | No | None | None | Predicted gain/loss vs current price |
| `trend` | VarChar(50) | Yes | `NULL` | No | None | None | Market trend (Bullish/Bearish/Stable) |
| `recommendation` | Text | Yes | `NULL` | No | None | None | Market timing advisory text |
| `forecast_source` | VarChar(100) | No | `'MarketEngine_V1'`| No | None | None | Prediction model version |
| `api_source` | VarChar(100) | No | `'data.gov.in'`| No | None | None | Source API platform |
| `resource_id` | VarChar(255) | No | `'9ef84268...'`| No | None | None | Data.gov.in resource UUID |
| `api_timestamp` | DateTime | Yes | `NULL` | No | None | None | Mandi data fetch timestamp |
| `analytics_data` | JSON | No | `{}` | No | None | None | Advanced market analytics dictionary |
| `created_at` | DateTime | No | `now()` | No | None | Ordering `[-created_at]`| Record creation timestamp |
| `updated_at` | DateTime | No | `now()` | No | None | None | Modification timestamp |

---

### 4.6 Profit Analysis Tables

#### 4.6.1 `profit_analysis_profitanalysishistory` (`ProfitAnalysisHistory`)
- **Model Name:** `profit_analysis.models.ProfitAnalysisHistory`
- **Purpose:** Stores comprehensive cost breakdowns, gross revenues, net profits, ROI metrics, and financial risk scenarios.
- **Used By Module:** Profit Analysis Module.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Profit log ID |
| `user_id` | Integer | No | None | No | `auth_user.id` | FK (`CASCADE`) | User account ID |
| `farm_id` | BigInt | No | None | No | `farms_farm.id` | FK (`CASCADE`) | Target farm ID |
| `recommendation_history_id`| BigInt | Yes | `NULL` | No | `recommendation...id`| FK (`CASCADE`)| Linked recommendation history record |
| `crop` | VarChar(100) | No | None | No | None | None | Cultivated crop name |
| `state` | VarChar(100) | No | None | No | None | None | Farm state location |
| `farm_area` | Float | No | None | No | None | None | Cultivated farm area magnitude |
| `area_unit` | VarChar(20) | No | `'Acre'` | No | None | None | Land measurement unit |
| `expected_yield_total` | Float | No | None | No | None | None | Total expected output (Quintals) |
| `predicted_market_price` | Float | No | None | No | None | None | Forecast harvest mandi price (INR/Quintal) |
| `cost_breakdown` | JSON | No | `{}` | No | None | None | Itemized expenses (Seeds, Fertilizer, Labor, etc)|
| `financial_summary` | JSON | No | `{}` | No | None | None | Revenue, Net Profit, ROI %, Break-even price |
| `scenarios` | JSON | No | `{}` | No | None | None | Financial metrics for Best, Avg, Worst cases |
| `risk_analysis` | JSON | No | `{}` | No | None | None | Risk score and risk factor list |
| `created_at` | DateTime | No | `now()` | No | None | Ordering `[-created_at]`| Calculation timestamp |
| `updated_at` | DateTime | No | `now()` | No | None | None | Modification timestamp |

---

### 4.7 Fertilizer Recommendation Tables

#### 4.7.1 `fertilizer_recommendation_fertilizerrecommendationhistory` (`FertilizerRecommendationHistory`)
- **Model Name:** `fertilizer_recommendation.models.FertilizerRecommendationHistory`
- **Purpose:** Stores multi-stage fertilizer recommendations, soil nutrient deficits, dosage calculations, split schedules, and protection plans.
- **Used By Module:** Fertilizer Planner Module, Fertilizer History Views.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Fertilizer plan ID |
| `user_id` | Integer | No | None | No | `auth_user.id` | FK (`CASCADE`) | User account ID |
| `farm_id` | BigInt | Yes | `NULL` | No | `farms_farm.id` | FK (`CASCADE`) | Targeted farm ID |
| `crop` | VarChar(100) | No | None | No | None | None | Target crop name |
| `growth_stage` | VarChar(100) | No | `'Basal / Sowing'`| No | None | Crop stage (Basal, Vegetative, Flowering) |
| `recommendation_type` | VarChar(20) | No | `'SOIL_BASED'` | No | Choices `SOIL_BASED/ESTIMATED` | Data accuracy mode |
| `confidence_score` | Float | No | `90.0` | No | None | Algorithm confidence score % |
| `recommended_fertilizer` | VarChar(150) | No | None | No | None | Primary fertilizer product (e.g. Urea + DAP) |
| `dosage_per_acre_kg` | Float | No | `0.0` | No | None | Recommended dose per acre in kg |
| `total_quantity_kg` | Float | No | `0.0` | No | None | Total required quantity for entire farm in kg |
| `estimated_cost_inr` | Float | No | `0.0` | No | None | Estimated total financial cost in INR |
| `price_per_kg_inr` | Float | No | `0.0` | No | None | Average price per kg in INR |
| `nitrogen` | Float | Yes | `NULL` | No | None | None | Soil N level snapshot |
| `phosphorus` | Float | Yes | `NULL` | No | None | None | Soil P level snapshot |
| `potassium` | Float | Yes | `NULL` | No | None | None | Soil K level snapshot |
| `soil_ph` | Float | Yes | `NULL` | No | None | None | Soil pH level snapshot |
| `soil_type` | VarChar(100) | Yes | `NULL` | No | None | None | Soil type description |
| `nutrient_analysis` | JSON | No | `{}` | No | None | None | Deficit comparison matrix |
| `nutrient_requirement` | JSON | No | `{}` | No | None | None | Crop nutrient requirement breakdown |
| `nutrient_gap` | JSON | No | `{}` | No | None | None | Calculated N, P, K deficit matrix |
| `application_schedule` | JSON | No | `[]` | No | None | None | Split application timeline array |
| `alternative_fertilizers`| JSON | No | `[]` | No | None | None | Alternative candidate fertilizer combinations |
| `protection_plan` | JSON | No | `{}` | No | None | None | Pest, weed, disease, micronutrient plan |
| `weather_snapshot` | JSON | No | `{}` | No | None | None | Weather advisory & rain risk status |
| `cost_summary` | JSON | No | `{}` | No | None | None | Itemized costs & total expenditure |
| `safety_warnings` | JSON | No | `[]` | No | None | None | Chemical handling safety instructions |
| `ai_explanation` | Text | No | `""` | No | None | None | Scientifically explainable text for farmer |
| `status` | VarChar(20) | No | `'PENDING'` | No | Choices `PENDING/APPLIED` | Application execution status |
| `created_at` | DateTime | No | `now()` | No | None | Ordering `[-created_at]`| Generation timestamp |

---

### 4.8 Notification Tables

#### 4.8.1 `notifications_notification` (`Notification`)
- **Model Name:** `notifications.models.Notification`
- **Purpose:** Stores user-facing operational alerts generated by background monitors. De-duplicates notifications using a unique hash.
- **Used By Module:** Notifications Module, Navbar Bell Component.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Notification record ID |
| `user_id` | Integer | No | None | No | `auth_user.id` | FK (`CASCADE`) | Target user recipient |
| `farm_id` | BigInt | Yes | `NULL` | No | `farms_farm.id` | FK (`SET_NULL`)| Associated farm ID |
| `title` | VarChar(255) | No | None | No | None | None | Alert heading string |
| `message` | Text | No | None | No | None | None | Detailed notification message body |
| `type` | VarChar(20) | No | None | No | Choices `weather/irrigation/market/disease/crop` | Category classification |
| `is_read` | Boolean | No | `False` | No | None | Standard Index | Read status flag |
| `created_at` | DateTime | No | `now()` | No | None | Ordering `[-created_at]`| Alert generation timestamp |
| `unique_hash` | VarChar(255) | No | None | No | None | Unique Index (`db_index=True`) | SHA256 hash of alert content preventing duplicates |

---

### 4.9 AI Assistant Tables

#### 4.9.1 `ai_assistant_conversation` (`Conversation`)
- **Model Name:** `ai_assistant.models.Conversation`
- **Purpose:** Stores RAG AI chatbot conversation threads linked to users and farms. Uses UUID primary keys.
- **Used By Module:** AI Assistant Module.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | UUID | No | `uuid4()` | Yes | None | Primary Key | Unique 128-bit UUID string |
| `user_id` | Integer | No | None | No | `auth_user.id` | FK (`CASCADE`) | Initiating user ID |
| `farm_id` | BigInt | Yes | `NULL` | No | `farms_farm.id` | FK (`SET_NULL`)| Active context farm ID |
| `title` | VarChar(255) | No | `""` | No | None | None | Conversation thread title |
| `created_at` | DateTime | No | `now()` | No | None | None | Session start timestamp |
| `updated_at` | DateTime | No | `now()` | No | None | Ordering `[-updated_at]`| Last message exchange timestamp |
| `language_code` | VarChar(10) | No | `'en'` | No | None | None | ISO language code |
| `is_weekly_report` | Boolean | No | `False` | No | None | None | Weekly automated summary flag |

---

#### 4.9.2 `ai_assistant_message` (`Message`)
- **Model Name:** `ai_assistant.models.Message`
- **Purpose:** Stores individual user and assistant messages within a chat thread.
- **Used By Module:** AI Assistant Module.

| Field Name | Field Type | Nullable | Default Value | PK | FK / Target Table | Indexes / Constraints | Description |
|---|---|---|---|---|---|---|---|
| `id` | BigInt | No | Auto Increment | Yes | None | Primary Key | Message record ID |
| `conversation_id`| UUID | No | None | No | `ai_assistant_conversation.id`| FK (`CASCADE`)| Parent conversation UUID |
| `role` | VarChar(20) | No | None | No | Choices `user/assistant/system` | Sender role tag |
| `content` | Text | No | None | No | None | None | Raw message body text |
| `metadata` | JSON | No | `{}` | No | None | None | RAG metadata (retrieved document sources)|
| `created_at` | DateTime | No | `now()` | No | None | Ordering `[created_at]`| Message transmission timestamp |

---

### 4.10 Disease Detection Tables

#### 4.10.1 Disease Detection Database Model: **Not Implemented**
- **Status:** **Not Implemented (Intentionally Stateless Design)**
- **Technical Explanation:** The Disease Detection module operates as a stateless real-time computer vision inference endpoint (`POST /api/disease/predict/`). Leaf images uploaded by farmers are processed directly in memory by OpenCV and the `disease_model.keras` MobileNetV2 Neural Network. Diagnostic results and treatments are returned immediately in the HTTP response payload without persisting image files or diagnosis logs in a dedicated database table.

---

## 5. Database Design Notes & Storage Strategy

1. **Relational Consistency:** Foreign key relationships maintain strict integrity across users, farms, and analytical predictions.
2. **Flexible Payloads via JSONFields:** Complex, variable-length nested objects (e.g. 7-day weather matrices, itemized cost breakdowns, split fertilizer schedules, RAG metadata) are stored natively using `JSONField` columns. This prevents schema clutter while maintaining fast JSON deserialization in Django views.
3. **Primary Key Strategy:** Standard incremental `BigAutoField` is used across operational tables, while 128-bit random `UUIDField` is utilized for chatbot `Conversation` identifiers to prevent conversation enumeration attacks.

---

## 6. Cache Strategy & Maintenance

- **Weather Cache (`WeatherCache`):**
  - Live current weather expires after **1 hour**.
  - Hourly forecast expires after **6 hours**.
  - Weekly and daily forecasts expire after **24 hours**.
  - Serves stale data if Open-Meteo API is unreachable.
- **Market Cache (`MarketCache`):**
  - Mandi prices update daily when queried.
  - Automatically rotates arrays to preserve exactly 7 days in `weekly_price_history`, 30 days in `monthly_price_history`, and 365 days in `yearly_price_history`.

---

## 7. Retention Policy

- **Operational History Tables:** Records stored in `RecommendationHistory`, `FertilizerRecommendationHistory`, `MarketForecastHistory`, and `ProfitAnalysisHistory` are retained indefinitely to enable long-term seasonal performance tracking.
- **Notifications:** Notifications are deduplicated by `unique_hash`. Cleared notifications are deleted from the database via user action.
- **User Accounts:** Deleting a user account (`auth_user`) triggers a cascading deletion (`ON DELETE CASCADE`) across all linked profiles, farms, recommendations, fertilizer plans, and chat logs.

---
*End of Database Schema Documentation.*
