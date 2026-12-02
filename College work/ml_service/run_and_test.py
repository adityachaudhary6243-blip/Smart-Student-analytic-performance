import threading
import time
import requests
import json
from http.server import HTTPServer
from ml_api_server import HOST, PORT, MLRequestHandler

def start_server_in_thread():
    server = HTTPServer((HOST, PORT), MLRequestHandler)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server

def run_tests():
    print("====================================================================")
    print("  STAGE 2: TESTING PYTHON ML REST MICROSERVICE & XAI ENGINE")
    print("====================================================================")
    
    server = start_server_in_thread()
    time.sleep(1.0)
    base_url = f"http://127.0.0.1:{PORT}"

    try:
        # 1. Health check
        t0 = time.time()
        res = requests.get(f"{base_url}/health", timeout=3)
        lat = (time.time() - t0) * 1000
        assert res.status_code == 200
        h_data = res.json()
        print(f" [PASS] GET /health returned 200 OK ({lat:.1f} ms) | Model: {h_data['model_name']}")

        # 2. Benchmarks
        res = requests.get(f"{base_url}/metrics", timeout=3)
        assert res.status_code == 200
        m_data = res.json()
        print(f" [PASS] GET /metrics returned {len(m_data['evaluation_metrics'])} benchmarked models")

        # 3. Prediction
        payload = {"G1": 16.0, "G2": 17.0, "studytime": 3, "absences": 3, "failures": 0, "age": 20}
        t0 = time.time()
        res = requests.post(f"{base_url}/predict", json=payload, timeout=3)
        lat = (time.time() - t0) * 1000
        assert res.status_code == 200
        p_data = res.json()
        print(f" [PASS] POST /predict returned 200 OK ({lat:.1f} ms)")
        print(f"        Predicted Score: {p_data['predicted_g3']} / 20 ({p_data['percentage']}%)")
        print(f"        Risk Tier: {p_data['risk_badge']}")
        print(f"        Explainability Factors: {len(p_data['factors'])} factor attributions returned")

        # 4. What-If Simulation
        res = requests.post(f"{base_url}/simulate", json={"study_hours": 4, "absences": 1, "G1": 14, "G2": 14}, timeout=3)
        assert res.status_code == 200
        s_data = res.json()
        print(f" [PASS] POST /simulate returned 200 OK | Sensitivity Steps: {len(s_data['study_time_sensitivity'])}")

        print("\n ALL STAGE 2 ACCEPTANCE CRITERIA VERIFIED (AC-6, AC-8, FR-4, NFR-1)!")
    finally:
        server.shutdown()
        server.server_close()
        print("Test server shutdown cleanly.")

if __name__ == "__main__":
    run_tests()
