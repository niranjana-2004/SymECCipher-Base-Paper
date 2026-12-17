from ml.dbn.preprocessing import DatasetPreprocessor
import numpy as np
preprocessor = DatasetPreprocessor()

dataframe = preprocessor.load_dataset(
    "datasets/IBM-HR-Analytics-Employee-Attrition-and-Performance.csv"
)

X, y = preprocessor.preprocess(dataframe)

print("Dataset shape:", dataframe.shape)
print("Processed features shape:", X.shape)
print("Target shape:", y.shape)
print("Target classes:", set(y))
print("Missing values in features:", np.isnan(X).any())
print("First 5 target values:", y[:5])