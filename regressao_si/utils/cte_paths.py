from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
TRAIN_PATH = (BASE_DIR / "data" / "cleaned_train_data.csv")
TEST_PATH = (BASE_DIR / "data" / "cleaned_test_data.csv")
RAW_TRAIN_PATH = (BASE_DIR / "data" / "train_mod.csv")
RAW_TEST_PATH = (BASE_DIR / "data" / "test.csv")