import pandas as pd
from pathlib import Path
from utils.cte_paths import RAW_TRAIN_PATH, RAW_TEST_PATH
from preprocessing.cleaner import complete_dataset

DIR = Path(__file__).resolve().parents[0]
EXPORT_DATA = DIR / "data"

df_train = pd.read_csv(RAW_TRAIN_PATH)
df_test = pd.read_csv(RAW_TEST_PATH)

df_train = complete_dataset(df_train)
df_test = complete_dataset(df_test)

df_train.to_csv(EXPORT_DATA / "cleaned_train_data.csv", index=False)
df_test.to_csv(EXPORT_DATA / "cleaned_test_data.csv", index=False)
