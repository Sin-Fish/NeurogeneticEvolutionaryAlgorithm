
import pygame
from game.snake_game import SnakeGame
from neural_network import NeuralNetwork
from genetic_algorithm import GeneticAlgorithm
import numpy as np
class Config:
    def __init__(self, map_config=None, generations=50, population_size=100, render_every_n_individuals=10,
                 vision_flag=False, num_games=30):
        self.map_config = map_config or {}
        self.generations = generations
        self.population_size = population_size
        self.render_every_n_individuals = render_every_n_individuals
        self.vision_flag = vision_flag
        self.num_games = num_games

    
    def from_dict(cls, config_dict):
        return cls(**config_dict)
def train_ai(config: Config):
    ga = GeneticAlgorithm(config.population_size, cfg={'input_size': 19, 'hidden_sizes': [16,8], 'output_size': 4})
    game = SnakeGame(config.map_config)
    best_snake = None
    best_fitness = 0

    for generation in range(config.generations):
        fitnesses = []

        for i, individual in enumerate(ga.population):
            game.reset()
            done = False
            while not done:
                state = game.get_state()
                action = np.argmax(individual.forward(state))
                _, done = game.step(action)

                if config.vision_flag and ((i + 1) % config.render_every_n_individuals == 0 or generation == config.generations - 1):
                    game.render()

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return

            current_fitness = game.score
            fitnesses.append(current_fitness)

            if current_fitness > best_fitness:
                best_fitness = current_fitness
                best_snake = individual.copy()

        ga.evolve(fitnesses)
        print(f"Generation {generation + 1}, Best Fitness: {best_fitness}")

    return best_snake

def test_ai(model, config: Config):
    game = SnakeGame(config.map_config)
    total_score = 0

    for _ in range(config.num_games):
        game.reset()
        done = False
        while not done:
            state = game.get_state()
            action = np.argmax(model.forward(state))
            _, done = game.step(action)
            game.render()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

        total_score += game.score
        print(f"Game Score: {game.score}")

    print(f"Average Score: {total_score / config.num_games}")

def player_control(config):
    
    game = SnakeGame(config)
    gameStarted = False
    while not gameStarted:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    gameStarted = True
    while gameStarted:
        
        action = 5
        for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP:
                            action = 3
                        elif event.key == pygame.K_DOWN:
                            action = 2
                        elif event.key == pygame.K_LEFT:
                            action = 1
                        elif event.key == pygame.K_RIGHT:
                            action = 0
        _,done=game.step(action)
        game.render()
        if done:
            print("游戏结束，得分为：",game.score)
            print("想要重新开始游戏吗？(yes/no)")
            choice = input()
            if choice == 'yes':
                gameStarted = True
            else:
                gameStarted = False
    

    


    
if __name__ == "__main__":
    
    train_config = Config(
        map_config={'bar': False, 'oddBar': False, 'randomBlock': True, 'obstacles_count': 10, 'rainbow_color': True},
        generations=70,
        population_size=700,
        render_every_n_individuals=35,
        vision_flag=False,
    )
    
    test_config = Config(
        map_config=train_config.map_config.copy(),  
        num_games=3000
    )
    #test_config.map_config['obstacles_count'] = 0  
    print("想要训练AI还是自己游玩呢？(play/train)")
    choice = input()
    if choice == 'train':
        best_model = train_ai(train_config)
        test_ai(best_model, test_config)
    elif choice == 'play':
        player_control(train_config)
    else:
        print("没理解你的意思，能再说一遍吗？")