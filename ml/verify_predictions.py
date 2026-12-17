
import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from ml.predict import AttritionPredictor


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    BASE_DIR,
    "datasets",
    "IBM-HR-Analytics-Employee-Attrition-and-Performance.csv"
)

MODEL_DIR = os.path.join(BASE_DIR, "ml", "models")

# Load dataset
dataframe = pd.read_csv(DATASET_PATH)

# Recreate the original test split
_, temp_df = train_test_split(
    dataframe,
    test_size=0.30,
    random_state=42,
    stratify=dataframe["Attrition"]
)

_, test_df = train_test_split(
    temp_df,
    test_size=0.50,
    random_state=42,
    stratify=temp_df["Attrition"]
)

# Load saved models
dbn_data = joblib.load(
    os.path.join(MODEL_DIR, "dbn_model.pkl")
)

xgb_data = joblib.load(
    os.path.join(MODEL_DIR, "xgboost_model.pkl")
)

dbn = dbn_data["dbn"]
preprocessor = dbn_data["preprocessor"]
xgb_model = xgb_data["model"]

# Prepare complete test dataset
X_test_raw, y_test = preprocessor.prepare_features(test_df)

X_test = preprocessor.transform(X_test_raw)
X_test_dbn = dbn.transform(X_test)

batch_predictions = xgb_model.predict(X_test_dbn)

# Test individual predictions
predictor = AttritionPredictor()

individual_predictions = []

for _, employee in test_df.drop(columns=["Attrition"]).iterrows():
    result = predictor.predict(employee.to_dict())
    individual_predictions.append(result["prediction_label"])

individual_predictions = pd.Series(individual_predictions)


# Compare results
comparison = batch_predictions == individual_predictions.to_numpy()

print("\nPrediction Consistency Check")
print("----------------------------")
print("Total records:", len(comparison))
print("Matching predictions:", comparison.sum())
print("Different predictions:", (~comparison).sum())
print("All predictions match:", comparison.all())

# Show only mismatched records
mismatch_indices = [
    i for i, match in enumerate(comparison) if not match
]

print("\nMismatched Records")
print("------------------")

for i in mismatch_indices:
    print(f"\nTest record position: {i}")
    print("Actual Attrition:", test_df["Attrition"].iloc[i])
    print("Batch prediction:", batch_predictions[i])
    print("Individual prediction:", individual_predictions.iloc[i])

    employee = test_df.drop(columns=["Attrition"]).iloc[i]

    employee_df = employee.to_frame().T

    print("\nCategorical values:")
    print(
    employee_df.select_dtypes(include=["object"]).iloc[0].to_dict()
)

    print("\nEmployee details:")
    print(employee.to_dict())
