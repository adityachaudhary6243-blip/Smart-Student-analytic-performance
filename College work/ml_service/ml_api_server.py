import json
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from xai_engine import StudentExplainabilityEngine

HOST = "0.0.0.0"
PORT = 5001

print(f"Initializing ML Prediction & XAI REST Service on port {PORT}...")
try:
    engine = StudentExplainabilityEngine()
    print(" ML Model Pipeline & XAI Engine loaded successfully!")
except Exception as e:
    print(f" Failed to initialize ML engine: {e}")
    sys.exit(1)

class MLRequestHandler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def _reply_json(self, status_code: int, data: dict):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self._send_cors_headers()
        self.end_headers()
        response_bytes = json.dumps(data, indent=2).encode("utf-8")
        self.wfile.write(response_bytes)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip('/')

        # 1. Health check (FR-4 / NFR-4)
        if path == "/health" or path == "":
            response = {
                "status": "UP",
                "service": "Smart Student ML & Analytics Engine",
                "model_name": engine.metadata.get("champion_model", "Gradient Boosting Regressor"),
                "version": "1.1",
                "timestamp": "2026-11-14T11:25:00+05:30"
            }
            self._reply_json(200, response)

        # 2. Model Metrics & Benchmarking Arena
        elif path == "/metrics" or path == "/models":
            self._reply_json(200, engine.metadata)

        else:
            self._reply_json(404, {"error": "Endpoint not found", "available_endpoints": ["/health", "/predict", "/simulate", "/models"]})

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip('/')

        # Read JSON body
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            self._reply_json(400, {"error": "Missing JSON request body"})
            return

        try:
            body_data = self.rfile.read(content_length).decode("utf-8")
            payload = json.loads(body_data)
        except Exception as e:
            self._reply_json(400, {"error": f"Invalid JSON payload: {str(e)}"})
            return

        # 1. Prediction Endpoint (FR-4, Section 5.6)
        if path == "/predict" or path == "/prediction":
            try:
                # Validation of inputs (NFR-3)
                if "G1" in payload and (payload["G1"] < 0 or payload["G1"] > 20):
                    self._reply_json(400, {"error": "G1 mark must be within range 0 to 20"})
                    return
                if "G2" in payload and (payload["G2"] < 0 or payload["G2"] > 20):
                    self._reply_json(400, {"error": "G2 mark must be within range 0 to 20"})
                    return

                result = engine.predict_with_explanation(payload)
                self._reply_json(200, result)
            except Exception as e:
                self._reply_json(500, {"error": f"Inference error: {str(e)}"})

        # 2. What-If Simulator Endpoint
        elif path == "/simulate":
            try:
                study_hours = payload.get("study_hours") or payload.get("studytime")
                absences = payload.get("absences")
                result = engine.simulate_what_if(payload, target_study_hours=study_hours, target_absences=absences)
                self._reply_json(200, result)
            except Exception as e:
                self._reply_json(500, {"error": f"Simulation error: {str(e)}"})

        else:
            self._reply_json(404, {"error": "Endpoint not found"})

def run_server():
    server_address = (HOST, PORT)
    httpd = HTTPServer(server_address, MLRequestHandler)
    print(f" REST ML Server listening on http://127.0.0.1:{PORT}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.server_close()

if __name__ == "__main__":
    run_server()
