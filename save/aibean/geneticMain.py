
import pygame
from bean_game3D import beanGame
from neural_network import NeuralNetwork
from genetic_algorithm import GeneticAlgorithm
import numpy as np
import time
class Config:
    def __init__(self, map_config=None, generations=50, population_size=100, render_every_n_individuals=10,
                 vision_flag=False, num_games=30, flag3D=False):
        self.map_config = map_config or {}
        self.generations = generations
        self.population_size = population_size
        self.render_every_n_individuals = render_every_n_individuals
        self.vision_flag = vision_flag
        self.num_games = num_games
        self.flag3D = flag3D

    
    def from_dict(cls, config_dict):
        return cls(**config_dict)
def train_ai(config: Config):
    ga = GeneticAlgorithm(config.population_size, cfg={'input_size': 35, 'hidden_sizes': [16,8], 'output_size': 4})
    game = beanGame('train', config.map_config)
    best_bean = None
    best_fitness = 0

    for generation in range(config.generations):
        fitnesses = []

        for i, individual in enumerate(ga.population):
            game.score = 0
            done = False
            while not done:
                state = game.get_state()
                action = np.argmax(individual.forward(state))
                _, done = game.step(action)

                if config.vision_flag and ((i + 1) % config.render_every_n_individuals == 0 or generation == config.generations - 1):
                    game.render2D(grid_size=GRID_SIZE)

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return

            current_fitness = game.score
            fitnesses.append(current_fitness)

            if current_fitness > best_fitness:
                best_fitness = current_fitness
                best_bean = individual.copy()

        ga.evolve(fitnesses)
        print(f"Generation {generation + 1}, Best Fitness: {best_fitness}")

    return best_bean

def test_ai(model, config: Config):
    clock = pygame.time.Clock() 
    game = beanGame('train', config.map_config)
    total_score = 0

    for _ in range(config.num_games):
        game.reset()
        done = False
        while not done:
            state = game.get_state()
            action = np.argmax(model.forward(state))
            _, done = game.step(action)
            game.render2D(GRID_SIZE)
            clock.tick(30)  

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

        total_score += game.score
        print(f"Game Score: {game.score}")

    print(f"Average Score: {total_score / config.num_games}")
def player_control(config):
    game = beanGame('play', config.map_config)
    gameStarted = False
    clock = pygame.time.Clock()  

    LOGIC_FPS = 15  
    RENDER_FPS = 60  

    last_logic_update_time = time.time()
    last_render_time = time.time()

    while not gameStarted:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                gameStarted = True
    action = 5
    angle = 0
    keyDown = False
    
    while gameStarted:
        current_time = time.time()
        done = False
        
        
        for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                elif event.type == pygame.KEYDOWN:
                    keyDown = True
                    if event.key == pygame.K_UP :
                        action = 3
                    elif event.key == pygame.K_DOWN :
                        action = 2
                    elif event.key == pygame.K_LEFT :
                        action = 1
                    elif event.key == pygame.K_RIGHT :
                        action = 0
                    elif event.key == pygame.K_1:
                        angle = 1
                    elif event.key == pygame.K_2:
                        angle = 2
                elif not keyDown:
                    action = 5
                    angle = 0
        
        if current_time - last_logic_update_time >= 1 / LOGIC_FPS:
            
                _, done = game.step(action,angle)
                last_logic_update_time = current_time
                keyDown = False

       
        if current_time - last_render_time >= 1 / RENDER_FPS:
            if config.flag3D:
                game.render3D()
            else:
                game.render2D(grid_size=GRID_SIZE)
            last_render_time = current_time
            

        if done:
            print("游戏结束，得分为：", game.score)
            print("想要重新开始游戏吗？(按空格键继续)")
            while done:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_SPACE:
                            game.reset()
                            gameStarted = True
                            done = False
                            break
                        else:
                            pygame.quit()
                            return

        clock.tick(RENDER_FPS)  



    

    


    
if __name__ == "__main__":
   
    WIDTH, HEIGHT = 1400, 800
    GRID_SIZE = 20
    GRID_WIDTH = WIDTH // GRID_SIZE
    GRID_HEIGHT = HEIGHT // GRID_SIZE
    
    train_config = Config(
        map_config={'map_size':(GRID_WIDTH, GRID_HEIGHT),"have_outlet":True},
        generations=70,
        population_size=700,
        render_every_n_individuals=35,
        vision_flag=not True,
        flag3D=False,
    )
    
    test_config = Config(
        map_config=train_config.map_config.copy(),  
        num_games=3000
    )
    #test_config.map_config['obstacles_count'] = 0  
    print("想要训练AI还是自己游玩呢？(play/train)")
    while True:
        choice = input()
        if choice == 'train':
            best_model = train_ai(train_config)
            test_ai(best_model, test_config)
        elif choice == 'play':
            player_control(train_config)
        else:
            print("没理解你的意思，能再说一遍吗？")