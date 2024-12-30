import pygame
import numpy as np
import random
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
# 初始化Pygame
pygame.init()

# 定义常量
WIDTH, HEIGHT = 1400, 800
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE
GRID_SIZE = 20  # 地图网格大小

# 定义视角参数
FOV = math.pi / 3  
HALF_FOV = FOV / 2
DISTANCE_TO_PROJ_PLANE = GRID_SIZE / math.tan(HALF_FOV)  
MAX_RENDER_DISTANCE = 10 * GRID_SIZE

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
ORINGE = (255, 100, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (30, 30, 200)
PINK = (255, 192, 203)
SKYBLUE = (135, 206, 235)
YELLOW = (255, 255, 0)
HEAD_COLOR = BLUE


def distance(point1, point2):
                return ((point1[0] - point2[0]) ** 2 + (point1[1] - point2[1]) ** 2) ** 0.5
def random_odd(begin, end):
    return random.choice(list(range(begin | 1, end + 1, 2)))
class mapCreator:
    def __init__(self, map_set={'algorithm': 'DFS', "map_size": (20, 20),'have_outlet':False}):
        
        self.map_set = map_set
        self.inlet = self.map_set['map_size'][0]//2, self.map_set['map_size'][1]//2
        self.width, self.height = map_set['map_size']
        self.map = np.ones((self.width, self.height), dtype=int)
        self.map[1:self.width-1:2, 1:self.height-1:2] = 0
        self.direction = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        if self.map_set['algorithm'] == 'DFS':
            self.DFS()
            if self.map_set['have_outlet']:
                inlet = (0, random_odd(1, self.height-2))
                outlet = (self.width-1, random_odd(1, self.height-2))
                self.map[inlet] = self.map[outlet]  = self.map[outlet[0]-1, outlet[1]]= 2
                self.inlet = inlet
        elif self.map_set['algorithm'] == 'none':
            self.noneMap()

    
    def noneMap(self):
        self.map = np.zeros((self.width, self.height), dtype=int)
        self.map[1:self.width-1, 0] = 1
        self.map[1:self.width-1, self.height-1] = 1
        self.map[0, 1:self.height-1] = 1
        self.map[self.width-1, 1:self.height-1] = 1
    def DFS(self):
        start_x, start_y = random_odd(1, self.width-2), random_odd(1, self.height-2)
        stack = [(start_x, start_y)]
        self.map[start_x, start_y] = 2
        
        while stack:
            x, y = stack[-1]
            neighbors = []
            for dx, dy in self.direction:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height and self.map[nx, ny] == 0:
                    neighbors.append((dx//2, dy//2))
            
            if not neighbors:
                stack.pop()
            else:
                dx, dy = random.choice(neighbors)
                nx, ny = x + 2*dx, y + 2*dy
                self.map[x+dx, y+dy] = self.map[nx, ny] = 2
                stack.append((nx, ny))

    def get_map(self):
        return self.map,self.inlet
class beanGame:
    def __init__(self,mode,set = {
           'map_size':(20,20),
           'have_outlet':True,
           }):
        self.set = set
        self.map,self.map_inlet=mapCreator(map_set={'algorithm': 'DFS', "map_size": self.set['map_size'],'have_outlet':self.set['have_outlet']}).get_map()
        self.player_angle = 0
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
        
        pygame.display.set_caption("AI bean")
        self.clock = pygame.time.Clock()
        self.mode = mode if mode in ['train', 'play'] else 'train'
        self.reset()

    
    def reset(self):
        self.bean = [self.map_inlet]
        self.direction = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
        self.animationIndex = 0
        self.bean_color = [YELLOW]

        self.obstacles = self.place_obstacles()
        self.foodNum = 3
        self.food = []
        for i in range(self.foodNum):
            self.food.append(self.place_food())
        self.score = 1
        self.steps = 0
        self.max_steps = 500 * self.score
    def place_obstacles(self):
        obstacles = set()
        for i in range(self.set['map_size'][0]):
            for j in range(self.set['map_size'][1]):
                if self.map[i, j] == 1:
                    obstacles.add((i, j))
        return list(obstacles)
    def check_and_add_obstacles(self,obstacle,obstacles):
        if obstacle not in self.bean :
            obstacles.add(obstacle)
        return obstacles
    def place_food(self):
        
        
        while True:
            food =  (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            count = 0
            for dx, dy in ((0,1), (0,-1), (1,0), (-1,0
    )):
                nx, ny = food[0] + dx, food[1] + dy
                if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT and (nx, ny) not in self.obstacles:
                    count += 1
            
            if food not in self.bean and food not in self.obstacles and count >= 2:
                return food

    def step(self, action,angle):
        if action == 0:
            self.direction = (1,0) 
        elif action == 1:
            self.direction = (-1,0)
        elif action == 2:
            self.direction = (0,1)
        elif action == 3:
            self.direction = (0,-1)
        else:
            self.direction = (0,0)

        if angle == 1:
            self.player_angle += 0.1
        elif angle == 2:
            self.player_angle -= 0.1
        
        
        new_head = ((self.bean[0][0] + self.direction[0]) % GRID_WIDTH,
                    (self.bean[0][1] + self.direction[1]) % GRID_HEIGHT)
        if new_head in self.obstacles:
            new_head = ((self.bean[0][0] ) % GRID_WIDTH,
                    (self.bean[0][1]) % GRID_HEIGHT)
        self.bean.insert(0, new_head)

        self.steps += 1
        reward = 0
        done = False
        for i in range(self.foodNum):
            if new_head == self.food[i]:
                self.score += 1
                self.food[i] = self.place_food()
                reward = 10
                self.max_steps = 500 * self.score
        
        self.bean.pop()
        
        self.animationIndex += 1 if self.animationIndex < 60 else -60
        if new_head in self.bean[1:] or ((self.steps >= self.max_steps ) and self.mode == 'train') :
            reward = -10
            done = True

        return reward, done

    def get_state(self):
        min_distance_food = self.food[0]
        def get_food_distance():
            min_distance_food = self.food[0]
            
            
            for food in self.food:
                if distance(food, self.bean[0]) < distance(min_distance_food, self.bean[0]):
                    min_distance_food = food
                return  min_distance_food
        min_distance_food = get_food_distance()

        head = self.bean[0]
        

        dir_l = self.direction == (-1, 0)
        dir_r = self.direction == (1, 0)
        dir_u = self.direction == (0, -1)
        dir_d = self.direction == (0, 1)

        
        
        def get_windows(array, center):
            """
            从给定的二维数组中提取以指定点为中心的5x5子数组。
            
            参数:
            array (np.ndarray): 输入的二维数组。
            center (tuple): 中心点坐标 (x, y)。
            
            返回:
            np.ndarray: 5x5的子数组，如果接近边界则可能小于5x5。
            """
            x, y = center
            rows, cols = array.shape
            
           
            window_half_size = 2
            
            
            top = max(0, y - window_half_size)
            bottom = min(rows, y + window_half_size + 1)
            left = max(0, x - window_half_size)
            right = min(cols, x + window_half_size + 1)

            
            subarray = array[top:bottom, left:right]
            
            # 如果需要，可以通过填充使子数组达到5x5
            padded_subarray = np.pad(subarray, 
                                    ((window_half_size - (y - top), window_half_size - (bottom - y - 1)),
                                    (window_half_size - (x - left), window_half_size - (right - x - 1))),
                                    mode='constant', constant_values=0)
            padded_subarray[2,2] = 3
            return padded_subarray[:5, :5]
        vision_field =  get_windows(self.map.T, self.bean[0])
        
        
        
        
        state = [
            # 移动方向
            dir_l,
            dir_r,
            dir_u,
            dir_d,

            self.bean[0][0],
            self.bean[0][1],

            min_distance_food[0]>self.bean[0][0],
            min_distance_food[0]<self.bean[0][0],
            min_distance_food[1]>self.bean[0][1],
            min_distance_food[1]<self.bean[0][1],
            
        ]
        for i in vision_field.flatten():
            state.append(i)
        # for i in range(self.map.shape[0]):
        #     for j in range(self.map.shape[1]):
        #         print(self.map[i,j],end=' ')
        #     print()
        # print(self.bean[0])
        # print(vision_field)
        # print(min_distance_food)
        return np.array(state, dtype=int)

    def is_collision(self, point):
        return point in self.bean or point[0] < 0 or point[0] >= GRID_WIDTH or point[1] < 0 or point[1] >= GRID_HEIGHT or point in self.obstacles
    def draw_map(self,grid_size = 10):
        pygame.draw.rect(self.screen, self.bean_color[0], (self.bean[0][0]*grid_size, self.bean[0][1]*grid_size, grid_size, grid_size))
        for food in self.food:
            pygame.draw.rect(self.screen, PINK, (food[0]*grid_size, food[1]*grid_size, grid_size, grid_size))
        #吃豆人嘴部动画
        x,y = self.bean[0][0]*grid_size+grid_size/4+self.direction[0]*grid_size/4,self.bean[0][1]*grid_size+grid_size/4+self.direction[1]*grid_size/4
        if self.direction != (0,0):
            pygame.draw.rect(self.screen, BLACK if self.animationIndex % 2 == 0 else YELLOW, (x,y, grid_size/2, grid_size/2))
        
        for obstacle in self.obstacles:
            pygame.draw.rect(self.screen, ORINGE, (obstacle[0]*grid_size, obstacle[1]*grid_size, grid_size, grid_size))
        font = pygame.font.Font(None, 18)
        text = font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(text, (GRID_WIDTH-10, 10))
    def render2D(self,grid_size = 10):
        self.screen.fill(BLACK)
        self.draw_map(grid_size)
       

        pygame.display.flip()
        
    def render3D(self):
        self.screen.fill(BLACK)
        
        map = self.map.T
        
        
        for x in range(self.screen.get_width()):
            ray_angle = (self.player_angle - HALF_FOV) + ((float(x) / self.screen.get_width()) * FOV)
            
            distance_to_wall = 0
            hit_wall = False
            is_edge = False
            
            while not hit_wall and distance_to_wall < MAX_RENDER_DISTANCE:
                vec_eye_x = math.sin(ray_angle)
                vec_eye_y = math.cos(ray_angle)
                
                test_x = int(self.bean[0][0] + vec_eye_x * distance_to_wall)
                test_y = int(self.bean[0][1] + vec_eye_y * distance_to_wall)
                
                if (test_x < 0 or test_x >= self.set['map_size'][0] or 
                    test_y < 0 or test_y >= self.set['map_size'][1]):
                    break
                
                if map[test_y, test_x] == 1: 
                    hit_wall = True
                    
                    p = []
                    for tx in range(2):
                        for ty in range(2):
                            vy = test_y + ty - self.bean[0][1]
                            vx = test_x + tx - self.bean[0][0]
                            dis = math.sqrt(vx * vx + vy * vy) + 0.00000001
                            dot = (vec_eye_x * vx / dis) + (vec_eye_y * vy / dis)
                            p.append((dis, dot))
                    
                    p.sort(key=lambda item: item[0])
                    edge_threshold = 0.01
                    if abs(math.acos(p[0][1])) < edge_threshold or abs(math.acos(p[1][1])) < edge_threshold:
                        is_edge = True
                        
                    break  # 找到墙后退出循环
                    
                else:
                    distance_to_wall += 0.1
            
            if hit_wall:
                wall_height = self.screen.get_height() / max(distance_to_wall, 0.1)  # 避免除以零
                wall_height = min(int(wall_height), self.screen.get_height())
                
                shade = self.get_shade(distance_to_wall, is_edge)
                
                top = (self.screen.get_height() - wall_height) // 2
                bottom = top + wall_height
                
                # 计算要更新的矩形区域，并添加到脏矩形列表
                rect = pygame.Rect(x, top, 1, bottom - top)
                pygame.draw.line(self.screen, shade, (x, top), (x, bottom))
                

        # 绘制玩家
        
        self.draw_map(3)
        # 更新所有脏矩形区域
        
        pygame.display.flip()

    def get_shade(self, distance_to_wall, is_edge):
        # 根据距离返回不同的阴影颜色
        if is_edge:
            return 0x2591  
        elif distance_to_wall <= self.set['map_size'][0] / 4.0:
            return 0X2588
        elif distance_to_wall < self.set['map_size'][0] / 3.0:
            return 0X2593
        elif distance_to_wall < self.set['map_size'][0] / 2.0:
            return 0x2592
        elif distance_to_wall < self.set['map_size'][0]:
            return 0x2591
        else:
            return 0x20  # 默认颜色或空格字符
#%%测试用运行
def player_control(config):
    import time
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
    while gameStarted:
        current_time = time.time()
        done = False
        
        keyDown = False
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
                    elif event.key == pygame.K_SPACE:
                        print(len( game.get_state() ))
                else:
                    action = 5
        
        if current_time - last_logic_update_time >= 1 / LOGIC_FPS:
            
                _, done = game.step(action)
                last_logic_update_time = current_time

       
        if current_time - last_render_time >= 1 / RENDER_FPS:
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
class Config:
    def __init__(self, map_config=None, generations=50, population_size=100, render_every_n_individuals=10,
                 vision_flag=False, num_games=30):
        p_config = map_config or {}
        self.generations = generations
        self.population_size = population_size
        self.render_every_n_individuals = render_every_n_individuals
        self.vision_flag = vision_flag
        self.num_games = num_games

    
    def from_dict(cls, config_dict):
        return cls(**config_dict)   
#%%
if __name__ == '__main__':
    train_config = Config(
        map_config={'map_size':(GRID_WIDTH, GRID_HEIGHT),"have_outlet":True},
        generations=70,
        population_size=700,
        render_every_n_individuals=35,
        vision_flag=not True,
    )
    player_control(train_config)