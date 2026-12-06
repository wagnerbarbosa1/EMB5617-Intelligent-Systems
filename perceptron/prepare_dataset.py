
import numpy as np
from pathlib import Path
import subprocess

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.datasets import make_moons, make_circles
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import confusion_matrix

from ucimlrepo import fetch_ucirepo


# Configurações
NUM_SAMPLES = 1000
TEST_SIZE = 0.2
RANDOM_STATE = 42

PROJECT_DIR = Path(__file__).parent
DATASET_DIR = PROJECT_DIR / "datasets"
GRAPH_DIR = PROJECT_DIR / "graficos"
EXECUTABLE = PROJECT_DIR / "output" / "main"


def generate_linear():
    """Gera uma base 2D linearmente separável."""

    rng = np.random.default_rng(RANDOM_STATE)

    X = rng.uniform(-2, 2, size=(NUM_SAMPLES, 2))

    # Equação da reta
    y = (X[:, 1] >= 0.7 * X[:, 0] + 0.2).astype(int)

    return X, y


def generate_moons():
    """Gera uma base com duas classes em formato de luas."""

    X, y = make_moons(
        n_samples=NUM_SAMPLES,
        noise=0.15,
        random_state=RANDOM_STATE
    )

    return X, y


def generate_uci():
    """Carrega o dataset Breast Cancer Wisconsin da UCI."""

    dataset = fetch_ucirepo(id=17)

    X = dataset.data.features.to_numpy(dtype=float)

    # B = benigno (0)
    # M = maligno (1)
    y = dataset.data.targets["Diagnosis"].map({
        "B": 0,
        "M": 1
    }).to_numpy(dtype=int)

    return X, y


def save_dataset(X, y, name, standardize=False):

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y
    )

    if standardize:
        scaler = StandardScaler()

        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)

    train_data = np.column_stack((X_train, y_train))
    test_data = np.column_stack((X_test, y_test))

    columns = [f"x{i+1}" for i in range(X.shape[1])]
    header = ",".join(columns + ["label"])

    np.savetxt(
        DATASET_DIR / f"{name}_train.csv",
        train_data,
        delimiter=",",
        header=header,
        comments="",
        fmt="%.6f"
    )

    np.savetxt(
        DATASET_DIR / f"{name}_test.csv",
        test_data,
        delimiter=",",
        header=header,
        comments="",
        fmt="%.6f"
    )

    print(f"\n{name}:")
    print(f"  Features: {X.shape[1]}")
    print(f"  Treinamento: {len(X_train)} amostras")
    print(f"  Teste: {len(X_test)} amostras")


def plot_confusion_matrix(dataset_name):

    path = DATASET_DIR / f"predictions_{dataset_name}.csv"

    df = pd.read_csv(path)

    cm = confusion_matrix(
        df["y_true"],
        df["y_pred"],
        labels=[0, 1]
    )

    plt.figure(figsize=(6, 5))

    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Classe 0", "Classe 1"],
        yticklabels=["Classe 0", "Classe 1"]
    )

    plt.xlabel("Predição")
    plt.ylabel("Classe real")
    plt.title(f"Matriz de Confusão - {dataset_name}")

    plt.tight_layout()

    plt.savefig(
        GRAPH_DIR / f"{dataset_name}_confusion_matrix.png",
        dpi=300
    )

    plt.close()

    print(f"  Matriz salva: graficos/{dataset_name}_confusion_matrix.png")

def plot_training_error(dataset_name):

    path = DATASET_DIR / f"errors_{dataset_name}.csv"

    df = pd.read_csv(path)

    plt.figure(figsize=(8, 5))

    plt.plot(
        df["epoch"],
        df["errors"],
        markersize=3
    )

    plt.xlabel("Época")
    plt.ylabel("Número de erros")
    plt.title(f"Erro de treinamento - {dataset_name}")

    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        GRAPH_DIR / f"{dataset_name}_training_error.png",
        dpi=300
    )

    plt.close()


def main():

    DATASET_DIR.mkdir(exist_ok=True)
    GRAPH_DIR.mkdir(exist_ok=True)

    if not EXECUTABLE.exists():
        raise FileNotFoundError(
            "Executável não encontrado. Compile o programa C primeiro."
        )

    datasets = {
        "linear": generate_linear,
        "moons": generate_moons,
        "uci": generate_uci
    }

    for name, generator in datasets.items():

        print(f"\n========== DATASET: {name} ==========")

        X, y = generator()

        save_dataset(
            X,
            y,
            name,
            standardize=(name == "uci")
        )

        # Executa o Perceptron em C
        subprocess.run(
            [str(EXECUTABLE), name],
            cwd=PROJECT_DIR,
            check=True
        )

        # Gera a matriz de confusão em Python
        plot_training_error(name)
        plot_confusion_matrix(name)


if __name__ == "__main__":
    main()
