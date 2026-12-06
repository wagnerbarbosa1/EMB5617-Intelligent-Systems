#include "Perceptron.h"
#include <stdlib.h>

int perceptron_init(Perceptron *p, int num_features, float learning_rate, int max_epochs){
    p->num_features = num_features;
    p->learning_rate = learning_rate;
    p->max_epochs = max_epochs;
    p->bias = 0.0;

    //alocação de memoria para os pesos
    p->weights = malloc(num_features * sizeof(float));

    if (p->weights == NULL){
        return 0;
    }

    for (int i = 0; i < num_features; i++){
        p->weights[i] = 0.0;
    }

    return 1;
}

bool perceptron_predict(const Perceptron *p, const float *inputs){
    float sum = 0.0;

    //implementa a combinação linear das variaveis de entrada com os pesos do perceptron
    for (int i = 0; i < p->num_features; i++){
        sum += p->weights[i] * inputs[i];
    }

    //adicionando o bias
    sum += p->bias;

    //Função de ativação, se < retorna falso
    return sum >= 0.0;
}

int perceptron_train(Perceptron *p, float **X, const int *y, int num_samples, float *errors){
    
    if (p == NULL || p->weights == NULL || X == NULL || y == NULL || num_samples <=0) return 0;
    
    int epochs = 0;

    //treinamento
    for (int epoch = 0; epoch < p->max_epochs; epoch++){

        int total_errors = 0;

        for(int i = 0; i < num_samples; i++){

            //faz a predição
            bool prediction = perceptron_predict(p, X[i]);


            //calcula o erro
            int error = y[i] - (int)prediction;

            //atualiza os pesos
            if (error != 0){

                for (int j = 0; j < p->num_features; j++){
                    p->weights[j] += p->learning_rate * error * X[i][j];
                }

                //atualiza o bias
                p->bias += p->learning_rate * error;

                total_errors++;
            }
        }
        
        if(errors != NULL) {
            errors[epoch] = (float)total_errors;
        }

        epochs++;

        if (total_errors == 0){
            break;
        }
    }

    return epochs;

}

void perceptron_free(Perceptron *p){

    if (p == NULL){
        return;
    }

    free(p->weights);

    p->weights = NULL;

    p->num_features = 0;

}