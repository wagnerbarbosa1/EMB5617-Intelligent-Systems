import pandas as pd
from matplotlib import pyplot as plt
from sklearn.preprocessing import StandardScaler
from catboost import CatBoostRegressor


def feature_w_catboost(df : pd.DataFrame):

    #codifica variaveis categóricas
    df_target = df[["Preco"]].copy()
    df_k = df.copy()
    df_k.drop(columns=["Preco", "ID", "Faixa_Preco"], inplace=True)

    #identifica variáveis categóricas
    cat_features = df_k.select_dtypes(include=["object", "category", "bool"]).columns.to_list()

    select = CatBoostRegressor(
        iterations=500,
        depth=6,
        learning_rate=0.05,
        verbose=False
    )

    select.fit(df_k, df_target, cat_features=cat_features)

    main_features = pd.Series(select.feature_importances_, index=df_k.columns).sort_values(ascending=False).head(10).index.to_list()

    return main_features

def normalize_and_discretize(df : pd.DataFrame, scaler=None, columns=None):
    df = df.copy()

    categorical = df.select_dtypes(include=["object", "category", "bool"]).columns

    numerical = df.select_dtypes(include=["number"]).columns

    if scaler is None:
        scaler = StandardScaler()
        df[numerical] = scaler.fit_transform(df[numerical])
    else:
        df[numerical] = scaler.transform(df[numerical])

    df = pd.get_dummies(df, columns=categorical, dtype=int)

    #alinha as colunas
    if columns is not None:
        df = df.reindex(columns=columns, fill_value=0)

    return df, scaler
