
import os
import pandas as pd

from ml.predict import AttritionPredictor


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    BASE_DIR,
    "datasets",
    "IBM-HR-Analytics-Employee-Attrition-and-Performance.csv"
)


def test_predictions():

    # Load original dataset
    dataframe = pd.read_csv(DATASET_PATH)

    # Separate employee features and actual labels
    X = dataframe.drop(columns=["Attrition"])
    y_actual = dataframe["Attrition"].map({"Yes": 1, "No": 0})

    # Reproduce the same stratified split used during training
    _, temp_indices = __import__(
        "sklearn.model_selection",
        fromlist=["train_test_split"]
    ).train_test_split(
        dataframe.index,
        test_size=0.30,
        random_state=42,
        stratify=dataframe["Attrition"]
    )

    _, test_indices = __import__(
        "sklearn.model_selection",
        fromlist=["train_test_split"]
    ).train_test_split(
        temp_indices,
        test_size=0.50,
        random_state=42,
        stratify=dataframe.loc[temp_indices, "Attrition"]
    )

    # Select actual unseen test records
    X_test = X.loc[test_indices]
    y_test = y_actual.loc[test_indices]

    # Load trained predictor
    predictor = AttritionPredictor()

    print("\nActual Employee Prediction Results")
    print("----------------------------------")

    results = []

    for index, (_, employee) in enumerate(X_test.iterrows()):

        prediction = predictor.predict(employee.to_dict())

        actual = int(y_test.iloc[index])
        predicted = prediction["prediction_label"]

        results.append({
            "Employee": index + 1,
            "Actual": "Yes" if actual == 1 else "No",
            "Predicted": prediction["prediction"],
            "Probability_Yes": prediction["probability"]["Yes"],
            "Correct": actual == predicted
        })

    results_df = pd.DataFrame(results)

    print(results_df.to_string(index=False))

    print("\nOverall Results")
    print("---------------")
    print("Total employees:", len(results_df))
    print("Correct predictions:", results_df["Correct"].sum())
    print(
        "Accuracy:",
        round(results_df["Correct"].mean() * 100, 2),
        "%"
    )

    print("\nActual vs Predicted:")
    print(pd.crosstab(
        results_df["Actual"],
        results_df["Predicted"],
        rownames=["Actual"],
        colnames=["Predicted"]
    ))

    # Save results
    output_path = os.path.join(
        BASE_DIR,
        "ml",
        "models",
        "prediction_results.csv"
    )

    results_df.to_csv(output_path, index=False)

    print("\nResults saved to:", output_path)


if __name__ == "__main__":
    test_predictions()
