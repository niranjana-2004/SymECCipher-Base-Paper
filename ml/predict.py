
import os
import joblib
import pandas as pd


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_DIR = os.path.join(BASE_DIR, "ml", "models")

DBN_MODEL_PATH = os.path.join(MODEL_DIR, "dbn_model.pkl")
XGBOOST_MODEL_PATH = os.path.join(MODEL_DIR, "xgboost_model.pkl")


class AttritionPredictor:

    def __init__(self):

        # Load saved DBN and preprocessing objects
        dbn_data = joblib.load(DBN_MODEL_PATH)

        self.dbn = dbn_data["dbn"]
        self.preprocessor = dbn_data["preprocessor"]

        # Load saved XGBoost classifier
        xgb_data = joblib.load(XGBOOST_MODEL_PATH)

        self.xgb_model = xgb_data["model"]

    def predict(self, employee_data):

        # Convert employee details into a DataFrame
        dataframe = pd.DataFrame([employee_data])

        # Prepare employee features
        X, _ = self.preprocessor.prepare_features(
            dataframe.assign(Attrition="No")
        )

        # Apply the saved preprocessing
        X_processed = self.preprocessor.transform(X)

        # Extract DBN features
        X_dbn = self.dbn.transform(X_processed)

        # Predict attrition
        prediction = int(self.xgb_model.predict(X_dbn)[0])

        probability = self.xgb_model.predict_proba(X_dbn)[0]

        return {
            "prediction": "Yes" if prediction == 1 else "No",
            "prediction_label": prediction,
            "probability": {
                "No": round(float(probability[0]), 4),
                "Yes": round(float(probability[1]), 4)
            }
        }


if __name__ == "__main__":

    predictor = AttritionPredictor()

    sample_employee = {
        "Age": 35,
        "BusinessTravel": "Travel_Rarely",
        "DailyRate": 800,
        "Department": "Research & Development",
        "DistanceFromHome": 10,
        "Education": 3,
        "EducationField": "Medical",
        "EnvironmentSatisfaction": 3,
        "Gender": "Male",
        "HourlyRate": 65,
        "JobInvolvement": 3,
        "JobLevel": 2,
        "JobRole": "Research Scientist",
        "JobSatisfaction": 3,
        "MaritalStatus": "Married",
        "MonthlyIncome": 5000,
        "MonthlyRate": 15000,
        "NumCompaniesWorked": 2,
        "OverTime": "No",
        "PercentSalaryHike": 12,
        "PerformanceRating": 3,
        "RelationshipSatisfaction": 3,
        "StockOptionLevel": 1,
        "TotalWorkingYears": 10,
        "TrainingTimesLastYear": 3,
        "WorkLifeBalance": 3,
        "YearsAtCompany": 5,
        "YearsInCurrentRole": 3,
        "YearsSinceLastPromotion": 1,
        "YearsWithCurrManager": 3
    }

    result = predictor.predict(sample_employee)

    print("\nEmployee Attrition Prediction")
    print("-----------------------------")
    print("Prediction:", result["prediction"])
    print("Prediction Label:", result["prediction_label"])
    print("Probabilities:", result["probability"])
