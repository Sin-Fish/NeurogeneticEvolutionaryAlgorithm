import numpy as np

class NeuralNetwork:
    def __init__(self, cfg=None):
        self.cfg = cfg or {'input_size': 19, 'hidden_sizes': [16, 8], 'output_size': 4}
        input_size = self.cfg['input_size']
        hidden_sizes = self.cfg['hidden_sizes']
        output_size = self.cfg['output_size']

        
        sizes = [input_size] + hidden_sizes + [output_size]
        self.weights = []
        for i in range(len(sizes) - 1):
            self.weights.append(np.random.randn(sizes[i], sizes[i + 1]))

    def forward(self, x):
        self.layers = [x]
        for i, w in enumerate(self.weights[:-1]):
            z = np.dot(self.layers[-1], w)
            a = self.sigmoid(z)
            self.layers.append(a)

        
        output = self.sigmoid(np.dot(self.layers[-1], self.weights[-1]))
        return output

    def sigmoid(self, x):
        return 1 / (1 + np.exp(-x))

    def get_weights(self):
        return np.concatenate([w.flatten() for w in self.weights])

    def set_weights(self, weights):
        start = 0
        for i, w in enumerate(self.weights):
            size = w.size
            self.weights[i] = weights[start:start + size].reshape(w.shape)
            start += size

    def copy(self):
        nn = NeuralNetwork(self.cfg.copy())
        nn.weights = [w.copy() for w in self.weights]
        return nn
    
    def save(self, filename):
        np.save(filename, self.get_weights())
    @staticmethod
    def load(filename, cfg=None):
        
        weights = np.load(filename)
        return NeuralNetwork.from_weights(cfg, weights)

    @staticmethod
    def from_weights(cfg, weights):
        nn = NeuralNetwork(cfg)
        nn.set_weights(weights)
        return nn