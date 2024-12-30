
import pygame
from config import Config
from snake_game import SnakeGame, GRID_SIZE
from bean_game3D import beanGame
from neural_network import NeuralNetwork
from genetic_algorithm import GeneticAlgorithm
import numpy as np
import time



def train_ai(config: Config,game_name):
    pygame.init()
    if game_name == 'bean':
        ga = GeneticAlgorithm(config.population_size, cfg={'input_size': 13, 'hidden_sizes': [8], 'output_size': 4})
        game = beanGame('train', config.map_config)
    elif game_name =='snake':
        ga = GeneticAlgorithm(config.population_size, cfg={'input_size': 19, 'hidden_sizes': [16,8], 'output_size': 4})
        game = SnakeGame(config.map_config)
    best_bean = None
    best_fitness = 0

    for generation in range(config.generations):
        fitnesses = []

        for i, individual in enumerate(ga.population):
            if game_name == 'snake':
                game.reset()
            elif game_name == 'bean':
                game.bean_reset()
            done = False
            while not done:
                state = game.get_state()
                action = np.argmax(individual.forward(state))
                reward, done = game.step(action)

                if config.vision_flag and ((i + 1) % config.render_every_n_individuals == 0 or generation == config.generations - 1):
                    if game_name == 'bean':
                        game.render2D(grid_size=GRID_SIZE)
                    elif game_name =='snake':
                        game.render()

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return

            current_fitness = reward
            fitnesses.append(current_fitness)

            if current_fitness > best_fitness:
                best_fitness = current_fitness
                best_bean = individual.copy()

        ga.evolve(fitnesses)
        print(f"Generation {generation + 1}, Best Fitness: {best_fitness}")

    return best_bean

def test_ai(model, config: Config,game_name):
    clock = pygame.time.Clock() 
    if game_name == 'bean':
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
    elif game_name =='snake':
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
def bean_player_control(config):
    pygame.init()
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
                    
                if not keyDown:
                    action = 5
                    
        
        if current_time - last_logic_update_time >= 1 / LOGIC_FPS:
            
                _, done = game.step(action)
                last_logic_update_time = current_time
                keyDown = False

       
        if current_time - last_render_time >= 1 / RENDER_FPS:
            if config.flag3D:
                game.render3D()
            else:
                game.render2D(grid_size=GRID_SIZE)
            last_render_time = current_time
            

        if done:
            if game.score > 2:
                print("游戏结束，你赢了！")
            else:print("游戏结束，你输了！")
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

def snake_player_control(config):
    pygame.init()
    game = SnakeGame( config.map_config)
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
                    if event.key == pygame.K_UP and action != 2:
                        action = 3
                    elif event.key == pygame.K_DOWN and action != 3:
                        action = 2
                    elif event.key == pygame.K_LEFT and action != 1:
                        action = 1
                    elif event.key == pygame.K_RIGHT and action != 0:
                        action = 0
                    
                elif not keyDown:
                    action = 5
                    
        
        if current_time - last_logic_update_time >= 1 / LOGIC_FPS:
            
                _, done = game.step(action)
                last_logic_update_time = current_time
                keyDown = False

       
        if current_time - last_render_time >= 1 / RENDER_FPS:
            game.render()
            last_render_time = current_time
            

        if done:
            print("游戏结束，得分为：", game.score)
            print("想要重新开始游戏吗？(按空格键继续/按1键退出)")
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
                        elif event.key == pygame.K_1:
                            gameStarted = False
                            done = False
                            break
                        else:
                            pass

        clock.tick(RENDER_FPS)  
    

    

    


    
if __name__ == "__main__":
   
    WIDTH, HEIGHT = 1400, 800
    GRID_SIZE = 20
    GRID_WIDTH = WIDTH // GRID_SIZE
    GRID_HEIGHT = HEIGHT // GRID_SIZE
    snake_config = Config(
        map_config={'bar': False, 'oddBar': False, 'randomBlock': True, 'obstacles_count': 30, 'rainbow_color': True},
        generations=50,
        population_size=700,
        render_every_n_individuals=35,
        vision_flag= False,
    )
    bean_config = Config(
        map_config={'map_size':(GRID_WIDTH, GRID_HEIGHT),"have_outlet":True},
        generations=70,
        population_size=100,
        render_every_n_individuals=9,
        vision_flag= True,
        flag3D= False,
    )
    
    bean_test_config = Config(
        map_config=bean_config.map_config.copy(),  
        num_games=3000
    )
    snake_test_config = Config(
        map_config=snake_config.map_config.copy(),  
        num_games=3000
    )

    game_map = {
        'bean': {'config': bean_config, 'test_config': bean_test_config, 'player_control': bean_player_control},
       'snake': {'config': snake_config, 'test_config': snake_test_config, 'player_control': snake_player_control}
    }
    while True:
        print("输入return返回上一层,输入exit退出程序")
        while True:    
            game_name = input("想要玩哪个游戏呢？(bean/snake): ").strip().lower()

            if game_name in game_map:
                game_config = game_map[game_name]['config']
                game_test_config = game_map[game_name]['test_config']
                game_player_control = game_map[game_name]['player_control']
                break
            elif game_name == 'exit':
                exit()
            
            else:
                print("没理解你的意思，能再说一遍吗？")
                continue
        while True:
            choice = input("想要训练AI还是自己游玩呢？(train/play): ").strip().lower()
            if choice == 'train':
                
                try:
                    best_model = NeuralNetwork.load(f"./game/model/{game_name}_best_model.npy")
                    print("加载模型成功！")
                except:
                    print("没有找到模型，开始训练！")
                    best_model = train_ai(game_config, game_name)
                    best_model.save(f"./game/model/{game_name}_best_model.npy")
                    print("保存模型成功！")
                test_ai(best_model, game_test_config,game_name)
                break
            elif choice == 'play':
                game_player_control(game_config)
                break
            elif choice == 'return':
                break
            elif choice == 'exit':
                exit()
            else:
                print("没理解你的意思，能再说一遍吗？")
                continue