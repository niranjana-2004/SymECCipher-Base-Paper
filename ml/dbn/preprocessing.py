
import pandas as pd
from sklearn.preprocessing import MinMaxScaler


class DatasetPreprocessor:

    def __init__(self):
        self.scaler = MinMaxScaler()
        self.feature_columns = None
        self.category_levels = None

    def load_dataset(self, file_path):
        return pd.read_csv(file_path)

    def prepare_features(self, dataframe):
        dataframe = dataframe.copy()

        columns_to_drop = [
            "EmployeeCount",
            "EmployeeNumber",
            "Over18",
            "StandardHours"
        ]

        dataframe.drop(
            columns=columns_to_drop,
            errors="ignore",
            inplace=True
        )

        if "Attrition" not in dataframe.columns:
            raise ValueError(
                "Dataset must contain an Attrition column."
            )

        y = dataframe["Attrition"].map({"Yes": 1, "No": 0})

        if y.isna().any():
            raise ValueError(
                "Attrition contains unexpected target values."
            )

        X = dataframe.drop(columns=["Attrition"])

        # Learn categorical levels from the training data
        if self.category_levels is None:
            categorical_columns = X.select_dtypes(
                include=["object", "category"]
            ).columns

            self.category_levels = {
                column: sorted(X[column].dropna().unique().tolist())
                for column in categorical_columns
            }

        # Apply the same category levels every time
        for column, categories in self.category_levels.items():
            X[column] = pd.Categorical(
                X[column],
                categories=categories
            )

        X = pd.get_dummies(
            X,
            columns=list(self.category_levels.keys()),
            drop_first=True,
            dtype=int
        )

        return X, y.to_numpy()

    def fit_transform(self, X):
        self.feature_columns = X.columns.tolist()
        return self.scaler.fit_transform(X)

    def transform(self, X):
        X = X.reindex(
            columns=self.feature_columns,
            fill_value=0
        )

        return self.scaler.transform(X)
