import pandas as pd

from matplotlib import pyplot as plt

def drop_strange_values(df : pd.DataFrame) -> pd.DataFrame:
    """Remove valores nulos e valores que não combinam com a proposta do objetivo do trabalho"""
    df["Km"] = df["Km"].str.replace(" km", "", regex=False) #remove o Km da feature

    #transforma variaveis x em numericas
    df["Km"] = pd.to_numeric(df["Km"], errors="coerce")
    df["Preco"] = pd.to_numeric(df["Preco"], errors="coerce")

    df = df.dropna() #remove os valores nulos do dataset
    df = df.drop(columns=["ID"])
    df = df[(df["Km"] >= df["Km"].quantile(0.20)) & (df["Km"] <= df["Km"].quantile(0.80))] #remove outliers com km
    df = df[df["Modelo"] != 240] #remove valor 240 que nao há representação clara no dataset
    df = df[(df["Preco"] >= df["Preco"].quantile(0.20)) & (df["Preco"] <= df["Preco"].quantile(0.80))] #remove outliers de preço
    df = df[df["Fabricante"] != "სხვა"] #remove marca que nao existe

    return df


def fix_features(df: pd.DataFrame) -> pd.DataFrame:
    """Arruma nomes de features"""
    df["Combustivel"] = df["Combustivel"].replace({
        "GASOLINA" : "Gasolina",
        "Gasol." : "Gasolina",
        "gasolina" : "Gasolina",
    })
    df["Combustivel"] = df["Combustivel"].replace({
            "DIESEL" : "Diesel",
            "Dies." : "Diesel",
            "diesel" : "Diesel",
    })
    return df

def complete_dataset(df : pd.DataFrame) -> pd.DataFrame:
    df = drop_strange_values(df)
    df = fix_features(df)
    return df