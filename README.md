# 🛵 Food Delivery Time Prediction (Gradio + Docker)

An end-to-end machine learning deployment project that predicts food delivery duration (`Time_taken_min`) at order placement time using pre-order operational features.

- **GitHub Repository:** https://github.com/ahmedabdelhady100/Food-Delivery-Time-Prediction
- **Live Cloud Demo:** Hosted on Render (Docker Web Service)

---

## 📌 Problem Formulation & Leakage Prevention

In real-world delivery systems, variables such as `Average_Speed_kmph` are only known *after* a trip ends. Including them during training causes **data leakage** and makes the model unusable at order time.

This pipeline predicts delivery time strictly from **5 pre-order features** available when an order is placed:

| Feature | Type | Encoding / Handling | Description |
| :--- | :--- | :--- | :--- |
| `Preparation_Time_Min` | Numerical | Pass-through | Restaurant food preparation duration (minutes) |
| `Road_Distance_km` | Numerical | Pass-through | Estimated road distance to customer (km) |
| `Traffic_Level` | Categorical (Ordinal) | `OrdinalEncoder` | Traffic congestion level (`Low`, `Moderate`, `High`, `Jam`) |
| `Vehicle_Type` | Categorical (Nominal) | `OneHotEncoder` | Delivery vehicle (`Bike`, `Scooter`, `Car`) |
| `Pickup_Zone` | Categorical (Nominal) | `OneHotEncoder` | Restaurant pickup area (`CBD`, `Suburban`, `Industrial`, etc.) |

---

## 🏗️ System Architecture

```text
User Input (Gradio Web UI)
       │
       ▼
Input Validation Layer (Range & Category Checks)
       │
       ▼
Serialized Scikit-Learn Pipeline (delivery_time_pipeline.joblib)
 ├── ColumnTransformer (OrdinalEncoder + OneHotEncoder)
 └── RandomForestRegressor
       │
       ▼
Prediction Output (Minutes) + JSON Inference Latency Logging (ms)
