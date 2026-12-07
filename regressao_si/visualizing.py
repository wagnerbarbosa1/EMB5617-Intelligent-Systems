import matplotlib.pyplot as plt
from utils.cte_paths import TRAIN_PATH, TEST_PATH, RAW_TEST_PATH, RAW_TRAIN_PATH
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[0]
EXPLORE_DATA = BASE_DIR / "explore_data"


df = pd.read_csv(TRAIN_PATH)
df_test = pd.read_csv(TEST_PATH)

print(df.describe())

df.describe().to_markdown(EXPLORE_DATA / "descricoes_train.md")

df_test.describe().to_markdown(EXPLORE_DATA / "descricoes_test.md")
