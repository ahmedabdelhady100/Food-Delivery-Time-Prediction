import json
import logging
import time
import joblib
import pandas as pd
import gradio as gr

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("delivery-deploy")

PIPELINE_PATH = "delivery_time_pipeline.joblib"
pipeline = joblib.load(PIPELINE_PATH)

TRAFFIC_LEVELS = ["Low", "Moderate", "High", "Severe"]
VEHICLE_TYPES = ["Bicycle", "Bike", "Electric Scooter", "Scooter"]
PICKUP_ZONES = ["CBD", "Commercial", "Industrial", "Residential", "Suburban"]


def predict_delivery_time(
    preparation_time_min,
    road_distance_km,
    traffic_level,
    vehicle_type,
    pickup_zone,
):
    start = time.perf_counter()

    if preparation_time_min is None or preparation_time_min < 0:
        raise gr.Error("Preparation_Time_Min لازم يكون رقم أكبر من أو يساوي 0.")
    if road_distance_km is None or road_distance_km <= 0:
        raise gr.Error("Road_Distance_km لازم يكون أكبر من 0.")
    if traffic_level not in TRAFFIC_LEVELS:
        raise gr.Error("Traffic_Level غير صالح.")
    if vehicle_type not in VEHICLE_TYPES:
        raise gr.Error("Vehicle_Type غير صالح.")
    if pickup_zone not in PICKUP_ZONES:
        raise gr.Error("Pickup_Zone غير صالح.")

    input_df = pd.DataFrame([
        {
            "Preparation_Time_Min": float(preparation_time_min),
            "Road_Distance_km": float(road_distance_km),
            "Traffic_Level": traffic_level,
            "Vehicle_Type": vehicle_type,
            "Pickup_Zone": pickup_zone,
        }
    ])

    pred = float(pipeline.predict(input_df)[0])
    latency_ms = (time.perf_counter() - start) * 1000

    logger.info(
        json.dumps({
            "pred_min": round(pred, 2),
            "latency_ms": round(latency_ms, 2),
            "traffic_level": traffic_level,
            "vehicle_type": vehicle_type,
            "pickup_zone": pickup_zone,
        })
    )

    return f"{pred:.2f} دقيقة", f"{latency_ms:.1f} ms"


with gr.Blocks(title="Food Delivery Time Prediction") as demo:
    gr.Markdown("## Food Delivery Time Prediction (Gradio + Docker)")
    gr.Markdown("أدخل بيانات الطلب الحالية (بدون `Average_Speed_kmph`) لحساب زمن التوصيل المتوقع.")

    with gr.Row():
        prep_time = gr.Number(label="Preparation_Time_Min", value=15, minimum=0)
        distance = gr.Number(label="Road_Distance_km", value=6.5, minimum=0.1)
        traffic = gr.Dropdown(label="Traffic_Level", choices=TRAFFIC_LEVELS, value="Moderate")

    with gr.Row():
        vehicle = gr.Dropdown(label="Vehicle_Type", choices=VEHICLE_TYPES, value="Bike")
        pickup_zone = gr.Dropdown(label="Pickup_Zone", choices=PICKUP_ZONES, value="CBD")

    btn = gr.Button("Predict Delivery Time", variant="primary")

    with gr.Row():
        prediction_out = gr.Textbox(label="Predicted Time_taken_min")
        latency_out = gr.Textbox(label="Inference Latency")

    gr.Examples(
        examples=[
            [15, 6.5, "Moderate", "Bike", "CBD"],
            [25, 12.0, "High", "Scooter", "Commercial"],
            [10, 3.0, "Low", "Electric Scooter", "Residential"],
        ],
        inputs=[prep_time, distance, traffic, vehicle, pickup_zone],
    )

    btn.click(
        fn=predict_delivery_time,
        inputs=[prep_time, distance, traffic, vehicle, pickup_zone],
        outputs=[prediction_out, latency_out],
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
