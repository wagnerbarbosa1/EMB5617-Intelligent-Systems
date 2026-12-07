import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler

from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, mean_absolute_percentage_error

from sklearn.model_selection import GridSearchCV, KFold, cross_val_predict

models = {
    "linear_regression": LinearRegression(),
    "KNN": KNeighborsRegressor(),
    "decision_tree": DecisionTreeRegressor(random_state=42),
    "random_forest": RandomForestRegressor(random_state=42)
}

parameters = {
    "linear_regression": {},

    "KNN": {
        "n_neighbors": [3, 5, 10, 20, 50, 80, 120],
        "weights": ["uniform", "distance"],
        "metric": ["euclidean", "manhattan"]
    },

    "decision_tree": {
        "max_depth": [None, 5, 20, 50],
        "min_samples_split": [2, 10, 15],
        "min_samples_leaf": [1, 5, 10]
    },

    "random_forest": {
        "n_estimators": [50, 100, 150],
        "max_depth": [None, 10, 20, 30, 40],
        "min_samples_leaf": [1, 3, 8, 16]
    }
}

def search_parameters(df: pd.DataFrame, df_target : pd.DataFrame, models : dict, parameters : dict):
    results = {}

    for name, model in models.items():

        if name not in parameters:
            continue

        grid = GridSearchCV(
            estimator=model,
            param_grid=parameters[name],
            cv=KFold(n_splits=5, shuffle=True, random_state=42),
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

    y_true = scaler.inverse_transform(df_target.reshape(-1, 1)).ravel()

    predictions_data = {"y_true" : y_true}
    
    for name, model in models.items():

        predictions_normalized = model.predict(df_test)

        predictions = scaler.inverse_transform(predictions_normalized.reshape(-1, 1)).ravel()

        target = scaler.inverse_transform(df_target.reshape(-1, 1)).ravel()

        results[name] = {
            "MAPE": mean_absolute_percentage_error(target, predictions),
            "RMSE": mean_squared_error(target, predictions) ** 0.5,
            "MAE": mean_absolute_error(target, predictions),
            "R2": r2_score(target, predictions),
            "y_true" : y_true,
            "y_hat" : predictions
        }

        predictions_data[name] = predictions

        #Salva metricas em markdown e y_hat e y_true em csv
        metrics = {}

        for name, values in results.items():
            metrics[name] = {}
            for key, value in values.items():
                if key not in ["y_true", "y_hat"]:
                    metrics[name][key] = value

        df_metrics = pd.DataFrame(metrics).T
        df_metrics.to_markdown("results.md")

        df_predictions = pd.DataFrame(predictions_data)
        df_predictions.to_csv("predictions.csv", index=False)

    return results









