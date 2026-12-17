
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from xgboost import XGBClassifier

from ml.dbn.preprocessing import DatasetPreprocessor
from ml.dbn.dbn_model import DBN


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    BASE_DIR,
    "datasets",
    "IBM-HR-Analytics-Employee-Attrition-and-Performance.csv"
)

MODEL_DIR = os.path.join(BASE_DIR, "ml", "models")
MODEL_PATH = os.path.join(MODEL_DIR, "xgboost_model.pkl")
DBN_MODEL_PATH = os.path.join(MODEL_DIR, "dbn_model.pkl")


def train_xgboost():

    # Load dataset
    preprocessor = DatasetPreprocessor()
    dataframe = preprocessor.load_dataset(DATASET_PATH)

    # Validate target column
    if "Attrition" not in dataframe.columns:
        raise ValueError("Dataset must contain an Attrition column.")

    # Split dataset into training, validation and testing sets
    train_df, temp_df = train_test_split(
        dataframe,
        test_size=0.30,
        random_state=42,
        stratify=dataframe["Attrition"]
    )

    val_df, test_df = train_test_split(
        temp_df,
        test_size=0.50,
        random_state=42,
        stratify=temp_df["Attrition"]
    )

    # Prepare features and target labels
    X_train_raw, y_train = preprocessor.prepare_features(train_df)
    X_val_raw, y_val = preprocessor.prepare_features(val_df)
    X_test_raw, y_test = preprocessor.prepare_features(test_df)

    # Fit preprocessing using training data
    X_train = preprocessor.fit_transform(X_train_raw)

    # Transform validation and testing data
    X_val = preprocessor.transform(X_val_raw)
    X_test = preprocessor.transform(X_test_raw)

    print("\nDataset split:")
    print("Training samples:", X_train.shape[0])
    print("Validation samples:", X_val.shape[0])
    print("Testing samples:", X_test.shape[0])

    # Initialize DBN
    dbn = DBN(
        hidden_layers=(64, 32),
        learning_rate=0.01,
        n_iter=20,
        random_state=42
    )

    # Train DBN
    print("\nTraining DBN...")
    dbn.fit(X_train)

    # Extract learned features
    X_train_dbn = dbn.transform(X_train)
    X_val_dbn = dbn.transform(X_val)
    X_test_dbn = dbn.transform(X_test)

    print("\nDBN feature shapes:")
    print("Training:", X_train_dbn.shape)
    print("Validation:", X_val_dbn.shape)
    print("Testing:", X_test_dbn.shape)

    # Initialize XGBoost classifier
    xgb_model = XGBClassifier(
        n_estimators=100,
        max_depth=3,
        learning_rate=0.1,
        random_state=42,
        eval_metric="logloss"
    )

    # Train XGBoost using DBN features
    print("\nTraining XGBoost...")
    xgb_model.fit(X_train_dbn, y_train)

    # Evaluate using the test dataset
    y_pred = xgb_model.predict(X_test_dbn)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)

    print("\nFinal Test Evaluation")
    print("---------------------")
    print("Accuracy:", round(accuracy * 100, 2), "%")
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1-score:", round(f1, 4))

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    # Save trained models and preprocessing information
    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump(
        {
            "dbn": dbn,
            "preprocessor": preprocessor
        },
        DBN_MODEL_PATH
    )

    joblib.dump(
        {
            "model": xgb_model
        },
        MODEL_PATH
    )

    print("\nModels saved successfully.")
    print("DBN model:", DBN_MODEL_PATH)
    print("XGBoost model:", MODEL_PATH)


if __name__ == "__main__":
    train_xgboost()
