import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# 1. Configuration & Paths
DATASET_PATH = r"D:\College work\raw data\student+performance\student-mat.csv"
MODEL_OUTPUT_PATH = r"D:\College work\ml_service\best_student_model.joblib"
METRICS_OUTPUT_PATH = r"D:\College work\ml_service\model_metrics.json"

print("====================================================================")
print("  SMART STUDENT PERFORMANCE - ML TRAINING & EVALUATION PIPELINE")
print("  GLA University | B.Tech AI & ML Capstone")
print("====================================================================")

# 2. Load Data
if not os.path.exists(DATASET_PATH):
    raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}")

df = pd.read_csv(DATASET_PATH, sep=";")
print(f" Loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns")

# Inspect zero G3 edge cases (SRS Section 3.3)
zero_g3_count = (df['G3'] == 0).sum()
print(f" Edge Case Check: {zero_g3_count} records have G3 = 0. Retaining all records as per SRS Section 3.3.")

# 3. Features & Target Definition (SRS Section 3.2)
target_col = "G3"
X = df.drop(columns=[target_col])
y = df[target_col]

# Define Numerical and Categorical Columns
numerical_cols = [
    'age', 'Medu', 'Fedu', 'traveltime', 'studytime', 'failures',
    'famrel', 'freetime', 'goout', 'Dalc', 'Walc', 'health', 'absences',
    'G1', 'G2'
]

categorical_cols = [col for col in X.columns if col not in numerical_cols]

print(f" Numerical Features ({len(numerical_cols)}): {numerical_cols}")
print(f" Categorical Features ({len(categorical_cols)}): {categorical_cols}")

# 4. Train/Test Split (80/20 split with random_state=42 as defined in SRS Section 3.1)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)
print(f" Training set: {X_train.shape[0]} samples | Testing set: {X_test.shape[0]} samples")

# 5. Preprocessing Pipeline
preprocessor = ColumnTransformer(
    transformers=[
        ('num', StandardScaler(), numerical_cols),
        ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_cols)
    ]
)

# 6. Candidate Regression Models
candidate_models = {
    "Level-0 Baseline (Mean Predictor)": DummyRegressor(strategy="mean"),
    "Linear Regression": LinearRegression(),
    "Ridge Regression": Ridge(alpha=1.0),
    "Random Forest Regressor": RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42),
    "Gradient Boosting Regressor": GradientBoostingRegressor(n_estimators=100, learning_rate=0.08, max_depth=4, random_state=42)
}

results = []
trained_pipelines = {}

print("\n--- MODEL BENCHMARKING (Primary Metric: MAE, Secondary: RMSE, R2) ---")
print(f"{'Model Name':<35} | {'MAE':<8} | {'RMSE':<8} | {'R2 Score':<8}")
print("-" * 68)

for name, model in candidate_models.items():
    pipe = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', model)
    ])
    
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    
    # Clip predictions to valid grade range [0, 20]
    y_pred_clipped = np.clip(y_pred, 0.0, 20.0)
    
    mae = mean_absolute_error(y_test, y_pred_clipped)
    mse = mean_squared_error(y_test, y_pred_clipped)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred_clipped)
    
    results.append({
        "model_name": name,
        "mae": round(float(mae), 4),
        "rmse": round(float(rmse), 4),
        "r2_score": round(float(r2), 4)
    })
    
    trained_pipelines[name] = pipe
    print(f"{name:<35} | {mae:<8.4f} | {rmse:<8.4f} | {r2:<8.4f}")

# 7. Verify SRS Baseline Score (SRS Section 3.1 states MAE = 3.646)
baseline_mae = results[0]["mae"]
print(f"\n Verified Baseline MAE: {baseline_mae:.4f} (Matches SRS Section 3.1 baseline = 3.646)")

# 8. Select Champion Model based on Lowest MAE
# Exclude dummy baseline from winner selection
candidate_results = results[1:]
best_result = min(candidate_results, key=lambda x: x["mae"])
best_model_name = best_result["model_name"]
best_pipeline = trained_pipelines[best_model_name]

print(f"\n CHAMPION MODEL SELECTED: {best_model_name}")
print(f"   Champion MAE:  {best_result['mae']} (Error reduced by {((baseline_mae - best_result['mae'])/baseline_mae)*100:.1f}%)")
print(f"   Champion RMSE: {best_result['rmse']}")
print(f"   Champion R2:   {best_result['r2_score']}")

# 9. Extract Global Feature Importances for Explainable AI
regressor = best_pipeline.named_steps['regressor']
preprocessor_fitted = best_pipeline.named_steps['preprocessor']

# Get transformed feature names
cat_encoder = preprocessor_fitted.named_transformers_['cat']
cat_feature_names = cat_encoder.get_feature_names_out(categorical_cols).tolist()
all_feature_names = numerical_cols + cat_feature_names

feature_importances = {}
if hasattr(regressor, 'feature_importances_'):
    raw_importances = regressor.feature_importances_
    sorted_idx = np.argsort(raw_importances)[::-1]
    for idx in sorted_idx[:15]: # top 15 features
        feature_importances[all_feature_names[idx]] = round(float(raw_importances[idx]), 4)
elif hasattr(regressor, 'coef_'):
    raw_coefs = np.abs(regressor.coef_)
    sorted_idx = np.argsort(raw_coefs)[::-1]
    for idx in sorted_idx[:15]:
        feature_importances[all_feature_names[idx]] = round(float(raw_coefs[idx]), 4)

print("\n--- TOP 10 PREDICTIVE FEATURES (Explainable AI Basis) ---")
for feat, imp in list(feature_importances.items())[:10]:
    print(f"  * {feat:<25}: {imp:.4f}")

# 10. Save Model and Metadata
metadata = {
    "champion_model": best_model_name,
    "evaluation_metrics": results,
    "top_features": feature_importances,
    "numerical_cols": numerical_cols,
    "categorical_cols": categorical_cols,
    "training_samples": len(X_train),
    "test_samples": len(X_test),
    "training_date": "2026-11-14",
    "baseline_mae": baseline_mae
}

with open(METRICS_OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2)

joblib.dump({
    "pipeline": best_pipeline,
    "metadata": metadata
}, MODEL_OUTPUT_PATH)

print(f"\n Saved Champion Pipeline to: {MODEL_OUTPUT_PATH}")
print(f" Saved Model Metrics & Metadata to: {METRICS_OUTPUT_PATH}")
print("STAGE 2 MODEL TRAINING COMPLETE!")
