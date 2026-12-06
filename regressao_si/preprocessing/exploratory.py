import pandas as pd

#analisa a ocorrência de cada variável

def visualize_columns(df: pd.DataFrame) -> pd.DataFrame:
    for col in df.select_dtypes(include=["object", "category", "bool"]).columns:
        print(f"\n{col}")
        print(df[col].value_counts())