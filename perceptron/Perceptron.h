#ifndef PERCEPTRON_H
#define PERCEPTRON_H

#include <stdbool.h>

typedef struct {
    int num_features;
    float *weights;
    float bias;
    float learning_rate;
    int max_epochs;
} Perceptron;

// Inicializa o Perceptron
int perceptron_init(
    Perceptron *p,
    int num_features,
    float learning_rate,
    int max_epochs
);

bool perceptron_predict(
    const Perceptron *p,
    const float *inputs
);

int perceptron_train(
    Perceptron *p,
    float **X,
    const int *y,
    int num_samples,
    float *errors
);

void perceptron_free(Perceptron *p);

#endif