
#include "Perceptron.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Estrutura para armazenar um dataset
typedef struct {
    float **X;
    int *y;
    int num_samples;
    int num_features;
} Dataset;


// Libera a memoria de um dataset
void free_dataset(Dataset *data) {

    if (data == NULL) return;

    for (int i = 0; i < data->num_samples; i++) {
        free(data->X[i]);
    }

    free(data->X);
    free(data->y);

    data->X = NULL;
    data->y = NULL;
    data->num_samples = 0;
    data->num_features = 0;
}


// Le um arquivo CSV e armazena os dados
int read_dataset(const char *filename, Dataset *data) {

    FILE *file = fopen(filename, "r");

    if (file == NULL) {
        printf("Erro ao abrir: %s\n", filename);
        return 0;
    }

    char line[8192];

    // Inicializa o dataset
    data->X = NULL;
    data->y = NULL;
    data->num_samples = 0;
    data->num_features = 0;

    // Le o cabecalho
    if (fgets(line, sizeof(line), file) == NULL) {
        fclose(file);
        return 0;
    }

    // Conta as colunas do CSV
    int num_columns = 1;

    for (int i = 0; line[i] != '\0'; i++) {
        if (line[i] == ',') {
            num_columns++;
        }
    }

    // A ultima coluna representa a classe
    data->num_features = num_columns - 1;

    int capacity = 64;

    data->X = malloc(capacity * sizeof(float *));
    data->y = malloc(capacity * sizeof(int));

    if (data->X == NULL || data->y == NULL) {
        fclose(file);
        free_dataset(data);
        return 0;
    }

    // Le as amostras
    while (fgets(line, sizeof(line), file) != NULL) {

        // Ignora linhas vazias
        if (line[0] == '\n' || line[0] == '\r') {
            continue;
        }

        // Aumenta a capacidade quando necessario
        if (data->num_samples == capacity) {

            capacity *= 2;

            float **new_X = realloc(
                data->X,
                capacity * sizeof(float *)
            );

            if (new_X == NULL) {
                fclose(file);
                free_dataset(data);
                return 0;
            }

            data->X = new_X;

            int *new_y = realloc(
                data->y,
                capacity * sizeof(int)
            );

            if (new_y == NULL) {
                fclose(file);
                free_dataset(data);
                return 0;
            }

            data->y = new_y;
        }

        float *inputs = malloc(
            data->num_features * sizeof(float)
        );

        if (inputs == NULL) {
            fclose(file);
            free_dataset(data);
            return 0;
        }

        char *token;
        char *saveptr;

        token = strtok_r(line, ",\r\n", &saveptr);

        // Le as features
        int valid = 1;

        for (int j = 0; j < data->num_features; j++) {

            if (token == NULL) {
                valid = 0;
                break;
            }

            char *endptr;

            inputs[j] = strtof(token, &endptr);

            if (endptr == token || *endptr != '\0') {
                valid = 0;
                break;
            }

            token = strtok_r(NULL, ",\r\n", &saveptr);
        }

        // Le a classe
        int label = -1;

        if (valid && token != NULL) {

            char *endptr;

            float value = strtof(token, &endptr);

            if (endptr != token && *endptr == '\0' &&
                (value == 0.0f || value == 1.0f)) {

                label = (int)value;
            }
        }

        if (!valid || label == -1) {
            free(inputs);
            fclose(file);
            free_dataset(data);

            printf("Erro: linha invalida no arquivo %s\n", filename);
            return 0;
        }

        data->X[data->num_samples] = inputs;
        data->y[data->num_samples] = label;

        data->num_samples++;
    }

    fclose(file);

    return data->num_samples > 0;
}


// Calcula a acuracia e a matriz de confusao

void evaluate(
    const Perceptron *p,
    const Dataset *test,
    const char *dataset_name
) {

    char filename[256];

    snprintf(
        filename,
        sizeof(filename),
        "datasets/predictions_%s.csv",
        dataset_name
    );

    FILE *file = fopen(filename, "w");

    if (file == NULL) {
        printf("Erro ao criar arquivo de predicoes.\n");
        return;
    }

    fprintf(file, "y_true,y_pred\n");

    int correct = 0;
    int tp = 0;
    int fp = 0;
    int fn = 0;

    for (int i = 0; i < test->num_samples; i++) {

        int prediction = perceptron_predict(p, test->X[i]);
        int actual = test->y[i];

        fprintf(file, "%d,%d\n", actual, prediction);

        if (actual == prediction) {
            correct++;
        }

        if (actual == 1 && prediction == 1) tp++;
        else if (actual == 0 && prediction == 1) fp++;
        else if (actual == 1 && prediction == 0) fn++;
    }

    fclose(file);

    float accuracy = (float)correct / test->num_samples;

    float precision = 0.0f;
    float recall = 0.0f;
    float f1 = 0.0f;

    if (tp + fp > 0)
        precision = (float)tp / (tp + fp);

    if (tp + fn > 0)
        recall = (float)tp / (tp + fn);

    if (precision + recall > 0)
        f1 = 2.0f * precision * recall / (precision + recall);

    printf("\n========== RESULTADOS ==========\n");
    printf("Amostras de teste: %d\n", test->num_samples);
    printf("Accuracy:  %.4f\n", accuracy);
    printf("Precision: %.4f\n", precision);
    printf("Recall:    %.4f\n", recall);
    printf("F1-score:  %.4f\n", f1);
    printf("Predicoes salvas em: %s\n", filename);
    printf("================================\n");
}



int main(int argc, char *argv[]) {

    // Parametros padrao
    float learning_rate = 0.1;
    int max_epochs = 1000;

    if (argc < 2 || argc > 4) {

        printf("Uso: %s <dataset> [learning_rate] [max_epochs]\n", argv[0]);

        printf("Datasets: linear, moons, circles, uci\n");

        return 1;
    }

    const char *dataset_name = argv[1];

    // Permite configurar os parametros pela linha de comando
    if (argc >= 3) {
        char *endptr;
        learning_rate = strtof(argv[2], &endptr);

        if (endptr == argv[2] || *endptr != '\0' ||
            learning_rate <= 0.0) {
            printf("Learning rate invalido.\n");
            return 1;
        }
    }

    if (argc >= 4) {
        char *endptr;
        long value = strtol(argv[3], &endptr, 10);

        if (endptr == argv[3] || *endptr != '\0' ||
            value <= 0 || value > 1000000) {
            printf("Numero de epocas invalido.\n");
            return 1;
        }

        max_epochs = (int)value;
    }

    // Monta os caminhos dos arquivos
    char train_path[256];
    char test_path[256];

    snprintf(
        train_path,
        sizeof(train_path),
        "datasets/%s_train.csv",
        dataset_name
    );

    snprintf(
        test_path,
        sizeof(test_path),
        "datasets/%s_test.csv",
        dataset_name
    );

    Dataset train = {0};
    Dataset test = {0};

    // Le os datasets
    if (!read_dataset(train_path, &train)) {
        printf("Erro ao carregar treinamento.\n");
        return 1;
    }

    if (!read_dataset(test_path, &test)) {
        printf("Erro ao carregar teste.\n");
        free_dataset(&train);
        return 1;
    }

    printf("\n========== PERCEPTRON ==========\n");

    printf("Dataset: %s\n", dataset_name);
    printf("Features: %d\n", train.num_features);
    printf("Amostras de treinamento: %d\n", train.num_samples);
    printf("Amostras de teste: %d\n", test.num_samples);

    printf("Learning rate: %.4f\n", learning_rate);
    printf("Max epochs: %d\n", max_epochs);

    // Inicializa o Perceptron
    Perceptron p;

    if (!perceptron_init(
        &p,
        train.num_features,
        learning_rate,
        max_epochs
    )) {

        printf("Erro ao inicializar o Perceptron.\n");

        free_dataset(&train);
        free_dataset(&test);

        return 1;
    }

    // Armazena a quantidade de erros por epoca
    float *errors = malloc(max_epochs * sizeof(float));

    if (errors == NULL) {

        printf("Erro ao alocar memoria para os erros.\n");

        perceptron_free(&p);
        free_dataset(&train);
        free_dataset(&test);

        return 1;
    }

    // Treinamento
    printf("\nIniciando treinamento...\n");

    int epochs = perceptron_train(
        &p,
        train.X,
        train.y,
        train.num_samples,
        errors
    );

    printf("Treinamento finalizado.\n");
    printf("Epocas executadas: %d\n", epochs);

    // Salva os erros de treinamento para gerar o grafico em Python
    char error_path[256];

    snprintf(
        error_path,
        sizeof(error_path),
        "datasets/errors_%s.csv",
        dataset_name
    );

    FILE *error_file = fopen(error_path, "w");

    if (error_file == NULL) {
        printf("Erro ao salvar os erros de treinamento.\n");
    } else {

        fprintf(error_file, "epoch,errors\n");

        for (int i = 0; i < epochs; i++) {
            fprintf(error_file, "%d,%.0f\n", i + 1, errors[i]);
        }

        fclose(error_file);

        printf("Erros salvos em: %s\n", error_path);
    }

    // Exibe os erros por epoca
    printf("\nErros por epoca:\n");

    for (int i = 0; i < epochs; i++) {
        printf("Epoca %d: %.0f erros\n", i + 1, errors[i]);
    }

    // Avaliacao no conjunto de teste
    evaluate(&p, &test, dataset_name);

    // Libera memoria
    free(errors);

    perceptron_free(&p);

    free_dataset(&train);
    free_dataset(&test);

    return 0;
}
