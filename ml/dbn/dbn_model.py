
from sklearn.neural_network import BernoulliRBM


class DBN:
    def __init__(
        self,
        hidden_layers=(64, 32),
        learning_rate=0.01,
        n_iter=20,
        random_state=42
    ):
        self.hidden_layers = hidden_layers
        self.learning_rate = learning_rate
        self.n_iter = n_iter
        self.random_state = random_state
        self.rbms = []

        for index, hidden_units in enumerate(hidden_layers):
            rbm = BernoulliRBM(
                n_components=hidden_units,
                learning_rate=learning_rate,
                n_iter=n_iter,
                random_state=random_state + index,
                verbose=False
            )
            self.rbms.append(rbm)

    def fit(self, X):
        transformed_data = X

        for rbm in self.rbms:
            rbm.fit(transformed_data)
            transformed_data = rbm.transform(transformed_data)

        return self

    def transform(self, X):
        transformed_data = X

        for rbm in self.rbms:
            transformed_data = rbm.transform(transformed_data)

        return transformed_data

    def fit_transform(self, X):
        self.fit(X)
        return self.transform(X)
