import time
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from monitoring import get_monitoring_stats, log_prediction, log_validation_error
from validation import (
    PICKUP_ZONES,
    TRAFFIC_LEVELS,
    VEHICLE_TYPES,
    ValidationError,
    validate_delivery_input,
)

PIPELINE_PATH = Path(__file__).resolve().parent.parent / "model" / "delivery_time_pipeline.joblib"

EXAMPLES = [
    {"prep": 15.0, "dist": 6.5, "traffic": "Moderate", "vehicle": "Bike", "zone": "CBD"},
    {"prep": 25.0, "dist": 12.0, "traffic": "High", "vehicle": "Scooter", "zone": "Commercial"},
    {"prep": 10.0, "dist": 3.0, "traffic": "Low", "vehicle": "Electric Scooter", "zone": "Residential"},
]

st.set_page_config(page_title="Food Delivery Time Prediction", page_icon="🛵")


@st.cache_resource
def load_pipeline():
    return joblib.load(PIPELINE_PATH)


pipeline = load_pipeline()

defaults = {
    "prep": 15.0,
    "dist": 6.5,
    "traffic": "Moderate",
    "vehicle": "Bike",
    "zone": "CBD",
}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)


def load_example(example):
    for key, value in example.items():
        st.session_state[key] = value


st.title("🛵 Food Delivery Time Prediction")

col1, col2, col3 = st.columns(3)
with col1:
    prep_time = st.number_input("Preparation_Time_Min", min_value=0.0, step=1.0, key="prep")
with col2:
    distance = st.number_input("Road_Distance_km", min_value=0.1, step=0.5, key="dist")
with col3:
    traffic = st.selectbox("Traffic_Level", TRAFFIC_LEVELS, key="traffic")

col4, col5 = st.columns(2)
with col4:
    vehicle = st.selectbox("Vehicle_Type", VEHICLE_TYPES, key="vehicle")
with col5:
    zone = st.selectbox("Pickup_Zone", PICKUP_ZONES, key="zone")

st.caption("Examples")
ex_cols = st.columns(len(EXAMPLES))
for i, example in enumerate(EXAMPLES):
    label = f"{example['vehicle']} / {example['zone']} / {example['traffic']}"
    ex_cols[i].button(label, key=f"ex_{i}", on_click=load_example, args=(example,))

if st.button("Predict Delivery Time"):
    raw_inputs = {
        "Preparation_Time_Min": prep_time,
        "Road_Distance_km": distance,
        "Traffic_Level": traffic,
        "Vehicle_Type": vehicle,
        "Pickup_Zone": zone,
    }
    try:
        validated_data = validate_delivery_input(
            preparation_time_min=prep_time,
            road_distance_km=distance,
            traffic_level=traffic,
            vehicle_type=vehicle,
            pickup_zone=zone,
        )

        start_time = time.perf_counter()
        input_df = pd.DataFrame([validated_data.model_dump()])
        prediction = float(pipeline.predict(input_df)[0])
        latency_ms = (time.perf_counter() - start_time) * 1000

        log_prediction(
            input_data=validated_data.model_dump(),
            prediction=prediction,
            latency_ms=latency_ms,
        )

        st.success(f"Predicted Delivery Time: {prediction:.2f} mins")
        st.caption(f"Inference Latency: {latency_ms:.2f} ms")

    except ValidationError as e:
        formatted_errors = [
            {"field": str(err["loc"][0]), "message": err["msg"]}
            for err in e.errors()
        ]
        log_validation_error(raw_input=raw_inputs, errors=formatted_errors)

        for err in formatted_errors:
            st.error(f"Invalid input in '{err['field']}': {err['message']}")

with st.expander("📊 Monitoring Metrics"):
    stats = get_monitoring_stats()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Requests", stats["total_predictions"])
    m2.metric("Avg Time (min)", stats["avg_prediction_min"])
    m3.metric("Avg Latency (ms)", stats["avg_latency_ms"])
    m4.metric("Latency Alerts", stats["high_latency_count"])
