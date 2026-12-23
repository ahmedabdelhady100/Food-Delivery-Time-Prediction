# 🛵 Food Delivery Time Prediction — End-to-End ML & MLOps Pipeline

An end-to-end Machine Learning and MLOps system that predicts food delivery duration (`Time_taken_min`) using a **Random Forest Regression** pipeline, served via **Streamlit**, validated with **Pydantic**, containerized with **Docker Compose**, and monitored in real time using **SQLite** and **Grafana**.

---

## 🏗️ System Architecture

```text
┌───────────────────┐     ┌──────────────────────┐     ┌─────────────────────────┐
│   Streamlit UI    │────▶│  Pydantic Validation │────▶│  Random Forest Pipeline │
│ (localhost:8501)  │     │   (validation.py)    │     │  (ColumnTransformer)    │
└───────────────────┘     └──────────┬───────────┘     └────────────┬────────────┘
                                     │                              │
                              Invalid Input                  Valid Prediction
                                     │                       + Latency (ms)
                                     ▼                              ▼
                          ┌──────────────────────────────────────────────────┐
                          │         SQLite Telemetry (monitoring.py)         │
                          │              ./logs/monitoring.db                │
                          │   Tables: [predictions] & [validation_errors]    │
                          └─────────────────────────┬────────────────────────┘
                                                    │
                                       Shared Docker Volume (/logs)
                                                    │
                                                    ▼
                          ┌──────────────────────────────────────────────────┐
                          │           Grafana Live Dashboard                 │
                          │             (http://localhost:3000)              │
                          └──────────────────────────────────────────────────┘
```

---

## ✨ Key Features

* **Machine Learning Pipeline:** Trained on 50,000 delivery records using a leak-free `ColumnTransformer` (`OrdinalEncoder` for ordered traffic levels, `OneHotEncoder` for categorical attributes) paired with a `RandomForestRegressor`.
* **Interactive Web Interface (Streamlit):** Clean UI on port `8501` with quick-fill scenario presets and a built-in **Monitoring Metrics** summary panel.
* **Schema & Input Validation (Pydantic):** Enforces strict data types, positive numerical bounds (`Preparation_Time_Min`, `Road_Distance_km`), and valid categorical values (`Traffic_Level`, `Vehicle_Type`, `Pickup_Zone`) via `Front-End/validation.py` before reaching the model.
* **Real-Time MLOps Logging (SQLite):** Automatically logs every prediction, inference latency (`latency_ms`), high-latency alerts (`> 500 ms`), and rejected validation attempts into `logs/monitoring.db` via `Front-End/monitoring.py`.
* **Live Observability (Grafana):** Multi-container `docker-compose.yml` setup pre-configured with Grafana (`frser-sqlite-datasource`) reading directly from the shared SQLite volume to visualize latency, throughput, traffic/zone breakdowns, and validation error logs.

---

## 📂 Repository Structure

```text
Food-Delivery-Time-Prediction/
├── Data/
│   ├── Food_Delivery_Time_Prediction.csv   # Full dataset (50,000 records)
│   ├── X_test.csv                          # Test feature split
│   └── test_data.csv                       # Sample test records
├── Front-End/
│   ├── streamlit_app.py                    # Main Streamlit application & metrics UI
│   ├── app.py                              # Alternative frontend entry point
│   ├── validation.py                       # Pydantic input validation schema
│   └── monitoring.py                       # SQLite logging & metrics aggregation
├── docs/                                   # Project documentation & assets
├── Dockerfile                              # Container image definition for Streamlit app
├── docker-compose.yml                      # Multi-container orchestration (Streamlit + Grafana)
├── requirements.txt                        # Python dependencies
└── README.md
```

---

## 🚀 Quick Start (Docker Compose)

### 1. Clone the Repository
```bash
git clone [https://github.com/ahmedabdelhady100/Food-Delivery-Time-Prediction.git](https://github.com/ahmedabdelhady100/Food-Delivery-Time-Prediction.git)
cd Food-Delivery-Time-Prediction
```

### 2. Build and Run Containers
```bash
docker compose up --build -d
```

This launches two services sharing a persistent `./logs` volume:
* **Streamlit Prediction App:** `http://localhost:8501`
* **Grafana Monitoring Dashboard:** `http://localhost:3000` (Default credentials: `admin` / `admin`)

---

## 📊 Connecting Grafana to SQLite

1. Open **`http://localhost:3000`** and log in with `admin` / `admin`.
2. Go to **Connections → Data sources → Add data source** and select **SQLite**.
3. Set the database **Path** to:
   ```text
   /var/lib/grafana/logs/monitoring.db
   ```
4. Click **Save & test** (`Data source is working`), then import the dashboard JSON or query the `predictions` and `validation_errors` tables directly.

---

## 💻 Running Locally (Without Docker)

```bash
pip install -r requirements.txt
streamlit run Front-End/streamlit_app.py
```
