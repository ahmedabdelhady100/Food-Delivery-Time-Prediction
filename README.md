# 🛵 Food Delivery Time Prediction (Streamlit + Docker)

An end-to-end machine learning deployment project that predicts food delivery duration (`Time_taken_min`) at order placement time using pre-order operational features.

- **GitHub Repository:** https://github.com/ahmedabdelhady100/Food-Delivery-Time-Prediction
- **Live Cloud Demo:** Hosted on Streamlit Community Cloud (https://food-delivery-time-prediction-mcrjuqmukuappbjw2tqncsf.streamlit.app/)

---

## 📌 Problem Formulation & Data Leakage Prevention

In real-world delivery systems, post-trip variables such as `Average_Speed_kmph` are only known *after* a delivery is completed. Including them during training introduces **data leakage** and makes the model unusable at order placement time.

To ensure realistic production inference, `Average_Speed_kmph` was excluded, and the deployed pipeline predicts delivery time strictly from **5 pre-order features** available when an order is placed:

| Feature | Type | Preprocessing | Description |
| :--- | :--- | :--- | :--- |
| `Preparation_Time_Min` | Numerical | Pass-through | Restaurant food preparation time (minutes) |
| `Road_Distance_km` | Numerical | Pass-through | Estimated road distance to customer (km) |
| `Traffic_Level` | Categorical (Ordinal) | `OrdinalEncoder` | Traffic congestion level (`Low`, `Moderate`, `High`, `Jam`) |
| `Vehicle_Type` | Categorical (Nominal) | `OneHotEncoder` | Delivery vehicle (`Bike`, `Scooter`, `Car`) |
| `Pickup_Zone` | Categorical (Nominal) | `OneHotEncoder` | Restaurant pickup area (`CBD`, `Suburban`, `Industrial`, etc.) |

---

## 📊 Model & Evaluation Summary

- **Algorithm:** `RandomForestRegressor` wrapped inside a unified Scikit-learn `Pipeline` (`ColumnTransformer` + Regressor) to prevent training-serving skew.
- **Validation Performance (Leakage-Free):**
  - **Train $R^2$:** `0.9013`
  - **Test $R^2$:** `0.9027`
  - **MAE:** `~8.13 minutes`
  - **RMSE:** `~11.17 minutes`

---

## 🏗️ System Architecture

```text
User Input (Streamlit Web UI)
       │
       ▼
Input Validation Layer (Range & Category Checks)
       │
       ▼
Serialized Scikit-Learn Pipeline (model/delivery_time_pipeline.joblib)
 ├── ColumnTransformer (OrdinalEncoder + OneHotEncoder)
 └── RandomForestRegressor
       │
       ▼
Prediction Output (Minutes) + JSON Inference Latency Logging (ms)
```

1. **Frontend & Serving (`Front-End/streamlit_app.py`):** Built with Streamlit to provide an interactive web interface with pre-configured test examples.
2. **Input Validation:** Verifies positive numerical values (e.g., `Road_Distance_km > 0`) and valid categorical selections before running inference.
3. **Unified Pipeline (`model/delivery_time_pipeline.joblib`):** Bundles preprocessing encoders and the trained `RandomForestRegressor` into a single `joblib` artifact.
4. **Monitoring:** Logs structured JSON records for every request, tracking predicted minutes and inference latency (`ms`).

---

## 🛠️ Tech Stack

- **Language:** Python 3.13 (`python:3.13-slim`)
- **Machine Learning:** Scikit-learn `1.6.1`, Pandas `2.2.3`, NumPy `2.4.6`, Joblib `1.6.0`
- **Web Interface:** Streamlit
- **Containerization & Hosting:** Docker, Streamlit Community Cloud

---

## 📂 Repository Structure

```text
Food-Delivery-Time-Prediction/
├── Front-End/
│   └── streamlit_app.py                # Streamlit UI, input validation, inference & JSON logging
├── model/
│   └── delivery_time_pipeline.joblib   # Serialized sklearn Pipeline
├── notebooks/
│   └── training.ipynb                  # EDA, feature selection, model training & evaluation
├── docs/
│   └── architecture.png                # Deployment architecture diagram
├── Dockerfile                          # Container build instructions
├── requirements.txt                    # Pinned Python dependencies
├── .gitignore                          # Ignored cache and OS files
└── README.md                           # Project documentation
```
### Option 1: Run the Prebuilt Image from Docker Hub

```bash
docker run -d --name delivery_app -p 8501:8501 amrdesouki/delivery-time-streamlit:latest
```

Once running, open `http://localhost:8501` in your browser.

---
### Option 2: Build and Run from Source

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/ahmedabdelhady100/Food-Delivery-Time-Prediction.git](https://github.com/ahmedabdelhady100/Food-Delivery-Time-Prediction.git)
   cd Food-Delivery-Time-Prediction
   ```

2. **Build the Docker image:**
   ```bash
   docker build -t delivery-time-streamlit .
   ```

3. **Run the container:**
   ```bash
   docker run -d --name delivery_app -p 8501:8501 delivery-time-streamlit
   ```

Once running, open `http://localhost:8501` in your browser.