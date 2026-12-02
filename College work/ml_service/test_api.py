import threading
import time
import requests
import json
from ml_api_server import run_server

def test_endpoints():
    print("Testing ML Microservice REST Endpoints...")
    base_url = "http://127.0.0.1:5001"
    
    # Wait for server startup
    time.sleep(1.5)
    
    # 1. Health check
    t0 = time.time()
    res = requests.get(f"{base_url}/health")
    latency = (time.time() - t0) * 1000
    assert res.status_code == 200, f"Health check failed: {res.text}"
    health_data = res.json()
    print(f" [PASS] GET /health returned 200 OK ({latency:.1f} ms) | Model: {health_data['model_name']}")

    # 2. Model Arena Metrics
    res = requests.get(f"{base_url}/metrics")
    assert res.status_code == 200
    metrics_data = res.json()
    print(f" [PASS] GET /metrics returned {len(metrics_data['evaluation_metrics'])} benchmarked models")

    # 3. Prediction Endpoint (FR-4)
    student_payload = {
        "G1": 16.0,
        "G2": 17.0,
        "studytime": 3,
        "absences": 3,
        "failures": 0,
        "age": 20
    }
    t0 = time.time()
    res = requests.post(f"{base_url}/predict", json=student_payload)
    latency = (time.time() - t0) * 1000
    assert res.status_code == 200, f"Prediction failed: {res.text}"
    pred_data = res.json()
    print(f" [PASS] POST /predict returned 200 OK ({latency:.1f} ms)")
    print(f"        Predicted G3: {pred_data['predicted_g3']} / 20 ({pred_data['percentage']}%)")
    print(f"        Risk Tier: {pred_data['risk_badge']}")
    print(f"        Explainability Factors: {len(pred_data['factors'])} factor attributions returned")

    # 4. What-If Simulator Endpoint
    res = requests.post(f"{base_url}/simulate", json={"study_hours": 4, "absences": 1, "G1": 14, "G2": 14})
    assert res.status_code == 200
    sim_data = res.json()
    print(f" [PASS] POST /simulate returned 200 OK | Sensitivity Steps: {len(sim_data['study_time_sensitivity'])}")

    print("\nALL STAGE 2 REST API CHECKS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    test_endpoints()
