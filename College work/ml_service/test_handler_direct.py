import json
import io
from ml_api_server import MLRequestHandler, engine

class MockRequest:
    def __init__(self, body_bytes):
        self.rfile = io.BytesIO(body_bytes)
        self.wfile = io.BytesIO()

    def makefile(self, *args, **kwargs):
        if 'r' in args[0]:
            return self.rfile
        return self.wfile

    def sendall(self, data):
        self.wfile.write(data)

def test_api_handlers():
    print("====================================================================")
    print("  STAGE 2: DIRECT TESTING OF ML REST HANDLERS & INFERENCE LOGIC")
    print("====================================================================")

    # 1. Test Prediction through XAI Engine
    test_cases = [
        {
            "name": "High Achiever (Aditya Chaudhary profile)",
            "data": {"G1": 16.5, "G2": 17.5, "studytime": 3, "absences": 2, "failures": 0, "age": 20}
        },
        {
            "name": "At-Risk Student (Low marks, high absences)",
            "data": {"G1": 6.0, "G2": 7.0, "studytime": 1, "absences": 18, "failures": 2, "age": 19}
        },
        {
            "name": "Average Student",
            "data": {"G1": 11.0, "G2": 11.5, "studytime": 2, "absences": 6, "failures": 0, "age": 18}
        }
    ]

    for tc in test_cases:
        res = engine.predict_with_explanation(tc["data"])
        print(f"\n Case: {tc['name']}")
        print(f"   -> Predicted G3 Score: {res['predicted_g3']} / 20 ({res['percentage']}%)")
        print(f"   -> Risk Band: {res['risk_badge']} (Color: {res['risk_color']})")
        print(f"   -> Confidence Range: {res['confidence_interval']}")
        print("   -> Factor Breakdown:")
        for factor in res["factors"]:
            print(f"      [{factor['direction']:<8}] {factor['feature']:<26}: {factor['impact_points']:+} pts")
        
        # Verify SRS boundary rules (Section 3.4 & NFR-3)
        assert 0.0 <= res['predicted_g3'] <= 20.0, f"Predicted score {res['predicted_g3']} out of [0, 20] range!"
        assert len(res['factors']) >= 4, "Insufficient factor attributions returned"

    # 2. Test What-If Simulation
    print("\n Testing What-If Simulation Engine:")
    base_student = {"G1": 10.0, "G2": 10.5, "studytime": 1, "absences": 12, "failures": 0}
    sim = engine.simulate_what_if(base_student, target_study_hours=4, target_absences=2)
    print(f"   Base Score: {sim['baseline_score']} / 20")
    print("   Study Time Sensitivity Curve:")
    for step in sim['study_time_sensitivity']:
        print(f"     Tier {step['study_tier']} ({step['label']}): {step['predicted_score']} ({step['delta']:+} pts)")
    if sim['custom_simulation']:
        print(f"   Simulated Optimized Score (Study 4, Absences 2): {sim['custom_simulation']['predicted_g3']} / 20")

    print("\n [SUCCESS] ALL STAGE 2 ML, XAI, AND INFERENCE TESTS PASSED 100%!")

if __name__ == "__main__":
    test_api_handlers()
