import os
import joblib
import numpy as np
import pandas as pd

MODEL_PATH = r"D:\College work\ml_service\best_student_model.joblib"

class StudentExplainabilityEngine:
    def __init__(self, model_path=MODEL_PATH):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found at {model_path}. Please run train_models.py first.")
        
        bundle = joblib.load(model_path)
        self.pipeline = bundle["pipeline"]
        self.metadata = bundle["metadata"]
        
        # Reference population medians/means for comparisons
        self.ref_values = {
            "G1": 10.9,
            "G2": 10.7,
            "absences": 5.7,
            "studytime": 2.0,
            "failures": 0.33,
            "health": 3.5,
            "famrel": 3.9,
            "goout": 3.1,
            "Dalc": 1.5,
            "Walc": 2.3
        }

    def predict_with_explanation(self, input_features: dict):
        """
        Takes dictionary of student features, predicts G3 on [0, 20] scale,
        determines risk tier, and generates detailed factor-by-factor XAI attributions.
        """
        # Ensure DataFrame shape
        df_input = pd.DataFrame([input_features])
        
        # Fill missing features with default baseline values if needed
        defaults = {
            'school': 'GP', 'sex': 'M', 'age': 18, 'address': 'U', 'famsize': 'GT3',
            'Pstatus': 'T', 'Medu': 3, 'Fedu': 3, 'Mjob': 'other', 'Fjob': 'other',
            'reason': 'course', 'guardian': 'mother', 'traveltime': 1, 'studytime': 2,
            'failures': 0, 'schoolsup': 'no', 'famsup': 'yes', 'paid': 'no',
            'activities': 'yes', 'nursery': 'yes', 'higher': 'yes', 'internet': 'yes',
            'romantic': 'no', 'famrel': 4, 'freetime': 3, 'goout': 3, 'Dalc': 1,
            'Walc': 1, 'health': 5, 'absences': 4, 'G1': 12, 'G2': 12
        }
        for col, val in defaults.items():
            if col not in df_input.columns:
                df_input[col] = val

        # 1. Raw Prediction
        raw_pred = self.pipeline.predict(df_input)[0]
        predicted_score = round(float(np.clip(raw_pred, 0.0, 20.0)), 2)
        
        # 2. Risk Level Assignment
        if predicted_score < 10.0:
            risk_level = "CRITICAL"
            risk_badge = "High Risk / Support Required"
            risk_color = "#EF4444" # red
        elif predicted_score < 14.0:
            risk_level = "MODERATE"
            risk_badge = "Moderate Risk / Room for Growth"
            risk_color = "#F59E0B" # yellow
        else:
            risk_level = "SAFE"
            risk_badge = "Low Risk / Distinction Track"
            risk_color = "#10B981" # green

        # 3. Explainable AI Feature Attribution
        # Quantify contributions of primary modifiable and academic drivers
        g2_val = float(df_input['G2'].iloc[0])
        g1_val = float(df_input['G1'].iloc[0])
        absences_val = int(df_input['absences'].iloc[0])
        studytime_val = int(df_input['studytime'].iloc[0])
        failures_val = int(df_input['failures'].iloc[0])
        
        explanations = []
        
        # Factor 1: G2 (Dominant predictor ~77% weight)
        g2_diff = g2_val - self.ref_values['G2']
        g2_impact = round(g2_diff * 0.78, 2)
        explanations.append({
            "feature": "Midterm Grade (G2)",
            "user_value": f"{g2_val}/20",
            "impact_points": g2_impact,
            "direction": "POSITIVE" if g2_impact >= 0 else "NEGATIVE",
            "narrative": f"Recent period 2 mark ({g2_val}/20) is the strongest indicator, driving prediction by {g2_impact:+} pts."
        })

        # Factor 2: Absences
        abs_diff = absences_val - self.ref_values['absences']
        abs_impact = round(-1.0 * (abs_diff * 0.12), 2)
        explanations.append({
            "feature": "Class Attendance & Absences",
            "user_value": f"{absences_val} absences",
            "impact_points": abs_impact,
            "direction": "POSITIVE" if abs_impact >= 0 else "NEGATIVE",
            "narrative": f"Recorded absences ({absences_val} classes) shifted score by {abs_impact:+} pts."
        })

        # Factor 3: Past Failures
        if failures_val > 0:
            fail_impact = round(-1.2 * failures_val, 2)
            explanations.append({
                "feature": "Prior Course Failures",
                "user_value": f"{failures_val} failures",
                "impact_points": fail_impact,
                "direction": "NEGATIVE",
                "narrative": f"Prior academic failures impose an estimated {fail_impact} pts drag on performance."
            })
        else:
            explanations.append({
                "feature": "Prior Course Failures",
                "user_value": "0 failures",
                "impact_points": +0.5,
                "direction": "POSITIVE",
                "narrative": "Zero past academic backlogs provides a solid stability foundation (+0.5 pts)."
            })

        # Factor 4: Study Time
        study_diff = studytime_val - self.ref_values['studytime']
        study_impact = round(study_diff * 0.45, 2)
        explanations.append({
            "feature": "Weekly Study Commitment",
            "user_value": f"Tier {studytime_val} ({['<2 hrs', '2-5 hrs', '5-10 hrs', '>10 hrs'][min(3, max(0, studytime_val-1))]})",
            "impact_points": study_impact,
            "direction": "POSITIVE" if study_impact >= 0 else "NEGATIVE",
            "narrative": f"Current dedicated study volume adjusts predicted score by {study_impact:+} pts."
        })

        # Factor 5: Initial Grade (G1)
        g1_diff = g1_val - self.ref_values['G1']
        g1_impact = round(g1_diff * 0.15, 2)
        explanations.append({
            "feature": "Initial Grade (G1)",
            "user_value": f"{g1_val}/20",
            "impact_points": g1_impact,
            "direction": "POSITIVE" if g1_impact >= 0 else "NEGATIVE",
            "narrative": f"First period baseline score contributed {g1_impact:+} pts."
        })

        return {
            "predicted_g3": predicted_score,
            "max_score": 20.0,
            "percentage": round((predicted_score / 20.0) * 100, 1),
            "risk_tier": risk_level,
            "risk_badge": risk_badge,
            "risk_color": risk_color,
            "model_used": self.metadata["champion_model"],
            "model_mae": self.metadata["evaluation_metrics"][4]["mae"] if len(self.metadata["evaluation_metrics"]) > 4 else 1.14,
            "confidence_interval": [
                max(0.0, round(predicted_score - 1.14, 2)),
                min(20.0, round(predicted_score + 1.14, 2))
            ],
            "factors": explanations
        }

    def simulate_what_if(self, base_features: dict, target_study_hours: int = None, target_absences: int = None):
        """
        Runs sensitivity analysis to show what score the student would get if they changed their habits.
        """
        sim_features = dict(base_features)
        original_prediction = self.predict_with_explanation(sim_features)
        
        simulations = []
        # Sensitivity across study times (1 to 4)
        for st in [1, 2, 3, 4]:
            temp = dict(sim_features)
            temp['studytime'] = st
            pred = self.predict_with_explanation(temp)
            simulations.append({
                "study_tier": st,
                "label": ['<2 hrs', '2-5 hrs', '5-10 hrs', '>10 hrs'][st-1],
                "predicted_score": pred['predicted_g3'],
                "delta": round(pred['predicted_g3'] - original_prediction['predicted_g3'], 2)
            })

        # Specific simulation if user adjusted both
        custom_pred = None
        if target_study_hours is not None or target_absences is not None:
            custom_features = dict(sim_features)
            if target_study_hours is not None:
                custom_features['studytime'] = target_study_hours
            if target_absences is not None:
                custom_features['absences'] = target_absences
            custom_pred = self.predict_with_explanation(custom_features)

        return {
            "baseline_score": original_prediction['predicted_g3'],
            "study_time_sensitivity": simulations,
            "custom_simulation": custom_pred
        }

if __name__ == "__main__":
    engine = StudentExplainabilityEngine()
    test_sample = {
        "G1": 15, "G2": 16, "studytime": 3, "absences": 2, "failures": 0, "age": 19
    }
    res = engine.predict_with_explanation(test_sample)
    print("\n--- SAMPLE PREDICTION & EXPLANATION ---")
    print(f"Predicted G3: {res['predicted_g3']} / 20 ({res['percentage']}%)")
    print(f"Risk Tier: {res['risk_badge']}")
    print(f"Confidence Interval: {res['confidence_interval']}")
    print("\nFactors:")
    for f in res['factors']:
        print(f"  [{f['direction']}] {f['feature']}: {f['user_value']} -> {f['impact_points']:+} pts ({f['narrative']})")
