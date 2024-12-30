import numpy as np
from neural_network import NeuralNetwork

class GeneticAlgorithm:
    def __init__(self, population_size, cfg):
        self.population_size = population_size
        self.cfg = cfg  # 使用配置字典初始化神经网络
        self.population = [NeuralNetwork(cfg) for _ in range(population_size)]
        self.best_fitness = 0
        self.best_individual = None

    def selection(self, fitnesses):
        fitnesses = np.array(fitnesses) + 1e-7  # 防止除零错误
        probs = fitnesses / fitnesses.sum()
        return np.random.choice(len(self.population), size=2, p=probs, replace=False)

    def crossover(self, parent1, parent2):
        child_cfg = parent1.cfg.copy()  
        child = NeuralNetwork(child_cfg)
        
        weights1 = parent1.get_weights()
        weights2 = parent2.get_weights()

        
        if weights1 is None or weights2 is None:
            raise ValueError("One of the parents has no weights.")

        new_weights = np.where(np.random.rand(weights1.size) > 0.5, weights1, weights2)
        child.set_weights(new_weights)
        return child

    def mutation(self, individual, mutation_rate=0.1):
        weights = individual.get_weights()
        mask = np.random.rand(weights.size) < mutation_rate
        weights[mask] += np.random.randn(mask.sum()) * 0.1
        individual.set_weights(weights)

    def evolve(self, fitnesses):
        new_population = []
        best_idx = np.argmax(fitnesses)
        if fitnesses[best_idx] > self.best_fitness:
            self.best_fitness = fitnesses[best_idx]
            self.best_individual = self.population[best_idx].copy()

        new_population.append(self.best_individual)

        while len(new_population) < self.population_size:
            parent1_idx, parent2_idx = self.selection(fitnesses)
            parent1 = self.population[parent1_idx]
            parent2 = self.population[parent2_idx]

            # 确保选择的父母不是 None
            if parent1 is None or parent2 is None:
                print("Warning: Invalid parent selected, skipping this iteration.")
                continue

            child = self.crossover(parent1, parent2)
            self.mutation(child)
            new_population.append(child)

        self.population = new_population