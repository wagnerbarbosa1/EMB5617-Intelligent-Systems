import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler

from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

from sklearn.model_selection import GridSearchCV, KFold, cross_val_predict

models = {
    "Linear Regression": LinearRegression(),
    "KNN": KNeighborsRegressor(),
    "MLP": MLPRegressor(max_iter=1000, random_state=42),
    "Decision Tree": DecisionTreeRegressor(random_state=42),
    "Random Forest": RandomForestRegressor(random_state=42)
}

parameters = {
    "KNN": {
        "n_neighbors": [3, 5, 7, 8, 15, 20],
        "weights": ["uniform", "distance"],
        "metric": ["minkowski", "euclidean"]
    },

    #"MLP": {
    #    "hidden_layer_sizes": [(5,2)],
    #    "activation": ["relu", "identity"],
    #    "learning_rate": ["adaptive", "constant"]
    #},

    #"Decision Tree": {
    #    "max_depth": [2],
    #    "min_samples_split": [2,],
    #    "criterion": ["squared_error", "absolute_error"]
    #},

    #"Random Forest": {
    #    "n_estimators": [2],
    #    "max_depth": [None, 2],
    #    "min_samples_split": [2, 3]
    #}
}

def search_parameters(df: pd.DataFrame, df_target : pd.DataFrame, models : dict, parameters : dict):
    results = {}

    for name, model in models.items():

        if name not in parameters:
            continue

        grid = GridSearchCV(
            estimator=model,
            param_grid=parameters[name],
            cv=5,
            scoring="neg_mean_squared_error",
            n_jobs=-1
        )

        grid.fit(df, df_target)

        results[name] = grid.best_estimator_

        print(f"model == {name}")
        print(f"Best parameters == {grid.best_params_}")
        print(f"Best score == {grid.best_score_}")

    return results

def evaluate_models(df_test : pd.DataFrame, df_target : pd.DataFrame, models : dict, scaler):
    results = {}

    for name, model in models.items():


        predictions_normalized = model.predict(df_test)

        predictions = scaler.inverse_transform(predictions_normalized.reshape(-1, 1)).ravel()

        target = scaler.inverse_transform(df_target.reshape(-1, 1)).ravel()

        results[name] = {
            "MSE": mean_squared_error(target, predictions),
            "RMSE": mean_squared_error(target, predictions) ** 0.5,
            "MAE": mean_absolute_error(target, predictions),
            "R2": r2_score(target, predictions)
        }

        print(results)

    return results









