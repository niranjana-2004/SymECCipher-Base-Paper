
import os
import joblib

from .preprocessing import DatasetPreprocessor
from .dbn_model import DBN


# Project paths
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

DATASET_PATH = os.path.join(
    BASE_DIR,
    "datasets",
    "IBM-HR-Analytics-Employee-Attrition-and-Performance.csv"
)

MODEL_DIR = os.path.join(BASE_DIR, "ml", "models")
MODEL_PATH = os.path.join(MODEL_DIR, "dbn_model.pkl")


def train_dbn():
    # Load and preprocess the dataset
    preprocessor = DatasetPreprocessor()
    dataframe = preprocessor.load_dataset(DATASET_PATH)

    X, y = preprocessor.preprocess(dataframe)

    print("Dataset loaded successfully.")
    print("Input feature shape:", X.shape)

    # Initialize the DBN
    dbn = DBN(
        hidden_layers=(64, 32),
        learning_rate=0.01,
        n_iter=20,
        random_state=42
    )

    # Train the DBN using unsupervised learning
    print("\nTraining DBN...")

    dbn.fit(X)

    # Generate learned feature representations
    transformed_features = dbn.transform(X)

    print("\nDBN training completed.")
    print("Learned feature shape:", transformed_features.shape)

    # Save the trained model and preprocessing information
    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump(
        {
            "dbn": dbn,
            "preprocessor": preprocessor
        },
        MODEL_PATH
    )

    print("\nDBN model saved successfully at:")
    print(MODEL_PATH)


if __name__ == "__main__":
    train_dbn()
