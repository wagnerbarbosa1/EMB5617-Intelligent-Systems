import pandas as pd

from utils.cte_paths import TRAIN_PATH, TEST_PATH
from models.feature_selection import feature_w_catboost, normalize_and_discretize
from models.models_kfold import search_parameters, evaluate_models, models, parameters
from sklearn.preprocessing import StandardScaler


df_train = pd.read_csv(TRAIN_PATH)
df_test = pd.read_csv(TEST_PATH)

scaler_target = StandardScaler()

#separando o target das features
df_train_target = df_train[["Preco"]].copy()
df_test_target = df_test[["Preco"]].copy()

#filtrando as features dos datasets para as mais relevantes
features = feature_w_catboost(df_train)

df_train = df_train[features]
df_test = df_test[features]

vector_of_features = df_train.columns.to_list()
print(vector_of_features) #colocar no trabalho as features encontradas


#normalizando e discretizando as variaveis
df_processed_train, scaler, columns = normalize_and_discretize(df_train)
df_processed_test, _, _ = normalize_and_discretize(df_test, scaler=scaler, columns=columns)



df_processed_train_target = scaler_target.fit_transform(df_train_target).ravel()

df_processed_test_target = scaler_target.transform(df_test_target).ravel()




best_models = search_parameters(df_processed_train, df_processed_train_target, models=models, parameters=parameters)

results = evaluate_models(df_processed_test, df_processed_test_target, best_models, scaler_target)

df_results = pd.DataFrame(results).T

df_results.to_csv("results.csv")

