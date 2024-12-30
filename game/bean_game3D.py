import pygame
import numpy as np
import random
from pygame.locals import *
import math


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
        self.outlet = self.map_set['map_size'][0]//2, self.map_set['map_size'][1]//2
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
                self.outlet = outlet
        elif self.map_set['algorithm'] == 'none':
            self.noneMap()

    
    def noneMap(self):
        self.map = np.zeros((self.width, self.height), dtype=int)
        self.map[1:self.width-1, 0] = 1
        self.map[1:self.width-1, self.height-1] = 1
        self.map[0, 1:self.height-1] = 1
        self.map[self.width-1, 1:self.height-1] = 1
        self.inlet = (self.width//2, self.height//2)
        self.outlet = (10,10)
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
        return self.map,self.inlet,self.outlet
class beanGame:
    def __init__(self,mode,set = {
           'map_size':(20,20),
           'have_outlet':True,
           }):
        self.set = set
        self.angle_t = 0       
        self.rotation_speed = 0.25  
        
        self.map,self.map_inlet,self.map_outlet =mapCreator(map_set={'algorithm': 'DFS', "map_size": self.set['map_size'],'have_outlet':self.set['have_outlet']}).get_map()
        self.player_angle = 0
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
        
        pygame.display.set_caption("AI bean")
        self.clock = pygame.time.Clock()
        self.mode = mode if mode in ['train', 'play'] else 'train'
        self.reset()

    def bean_reset(self):
        self.bean = [self.map_inlet]
        self.direction = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
        self.camera_direction = self.direction
        self.food = self.all_place_food()
        self.animationIndex = 0
        

        self.score = 1
        self.steps = 0
        self.max_steps = 500 * self.score
    def reset(self):
        self.bean_color = [YELLOW]
        self.obstacles = self.place_obstacles()
        self.foodNum = 1000
        self.food = []
        
        self.bean_reset()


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
        food =  self.map_outlet
        return food
        
    def all_place_food(self):
        for i in range(self.map.shape[0]):
            for j in range(self.map.shape[1]):
                if self.map[i,j] == 2:
                    self.food.append((i,j))
        return self.food
   

    def step(self, action):
        angle_map = {(1,0):math.pi/2,(-1,0):3*math.pi/2,(0,1):0,(0,-1):math.pi,(0,0):self.player_angle}
        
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
        
        if self.direction != (0,0):
            self.camera_direction = self.direction
        def rotate_player():
            target_angle = angle_map[self.camera_direction]
            diff_angle = (target_angle - self.player_angle) % (2 * math.pi)
            if diff_angle > math.pi:
                diff_angle -= 2 * math.pi  
            
            if abs(diff_angle) > 0.01:  
                self.angle_t = min(1, self.angle_t + self.rotation_speed)  
                self.player_angle = self.player_angle + diff_angle * self.angle_t
                self.player_angle %= 2 * math.pi  
            else:
                self.angle_t = 0  
        rotate_player()

        
        
        
       
        
        new_head = ((self.bean[0][0] + self.direction[0]) % GRID_WIDTH,
                    (self.bean[0][1] + self.direction[1]) % GRID_HEIGHT)
        if new_head in self.obstacles:
            new_head = ((self.bean[0][0] ) % GRID_WIDTH,
                    (self.bean[0][1]) % GRID_HEIGHT)
            

        self.bean.insert(0, new_head)
        if self.mode == 'train' and action == 5:
            self.steps += 2
        elif self.mode == 'train' or (self.mode == 'play' and action!=5) :
            self.steps += 1
        reward = 0
        done = False
        foods_to_remove = []
        for i in range(len(self.food)-1):
            if new_head == self.food[i]:
                self.score += 1
                reward = 5
                foods_to_remove.append(i)
                self.max_steps = 500 * self.score
        for i in foods_to_remove[::-1]:
            self.food.pop(i)
       
        if distance(new_head, self.map_outlet)<distance(self.bean[0], self.map_outlet):
            reward += 10
        else:
            reward -= 3
        self.bean.pop()
        
        self.animationIndex += 1 if self.animationIndex < 60 else -60
        if self.bean[0] == self.map_outlet:
            reward += 100
            done = True
        if  self.steps >= 1000  :
            reward = -10
            done = True

        return reward, done

    def get_state(self):
        
        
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
        
        head = self.bean[0]
        point_l = ((head[0] - 1) % GRID_WIDTH, head[1])
        point_r = ((head[0] + 1) % GRID_WIDTH, head[1])
        point_u = (head[0], (head[1] - 1) % GRID_HEIGHT)
        point_d = (head[0], (head[1] + 1) % GRID_HEIGHT)

        dir_l = self.direction == (-1, 0)
        dir_r = self.direction == (1, 0)
        dir_u = self.direction == (0, -1)
        dir_d = self.direction == (0, 1)

       
        # 检查障碍物是否在附近
        obstacle_l = point_l in self.obstacles
        obstacle_r = point_r in self.obstacles
        obstacle_u = point_u in self.obstacles
        obstacle_d = point_d in self.obstacles

        state = [
            

            # 移动方向
            dir_l,
            dir_r,
            dir_u,
            dir_d,

            # 食物位置
            self.map_outlet[0] < head[0],
            self.map_outlet[0] > head[0],
            self.map_outlet[1] < head[1],
            self.map_outlet[1] > head[1],

            # 障碍物位置
            obstacle_l,
            obstacle_r,
            obstacle_u,
            obstacle_d,

            distance(head, self.map_outlet)

            
        ]
        return np.array(state, dtype=int)

    def is_collision(self, point):
        return point in self.bean or point[0] < 0 or point[0] >= GRID_WIDTH or point[1] < 0 or point[1] >= GRID_HEIGHT or point in self.obstacles
    def draw_map(self,grid_size = 10):
        
        for food in self.food:
            pygame.draw.rect(self.screen, (200,200,169), (food[0]*grid_size, food[1]*grid_size, grid_size, grid_size))
        
        x,y = self.bean[0][0]*grid_size+grid_size/4+self.direction[0]*grid_size/4,self.bean[0][1]*grid_size+grid_size/4+self.direction[1]*grid_size/4
        
        
        for obstacle in self.obstacles:
            pygame.draw.rect(self.screen, (131,175,155), (obstacle[0]*grid_size, obstacle[1]*grid_size, grid_size, grid_size))
        pygame.draw.rect(self.screen, self.bean_color[0], (self.bean[0][0]*grid_size, self.bean[0][1]*grid_size, grid_size, grid_size))
        if self.direction != (0,0):
            pygame.draw.rect(self.screen, BLACK if self.animationIndex % 2 == 0 else YELLOW, (x,y, grid_size/2, grid_size/2))
        font = pygame.font.Font(None, 36)
        text = font.render(f"Step: {self.steps}", True, WHITE)
        self.screen.blit(text, (WIDTH - 100, HEIGHT - 30))
        
        
        
    def render2D(self,grid_size = 10):
        self.screen.fill(BLACK)
        self.draw_map(grid_size)
       

        pygame.display.flip()
        
    def render3D(self):
        self.screen.fill(BLACK)
        
        map = self.map.T
        
        screen_width = self.screen.get_width()
        
       
        
        # 渲染地板和天花板（分段式）
        screen_height = self.screen.get_height()
        segments = [
            (screen_height // 10 * 6, (20, 20, 20)),
            (screen_height // 10 * 7, (40, 40, 40)),
            (screen_height // 10 * 8, (60, 60, 60)),
            (screen_height // 10 * 9, (70, 70, 70)),
            
            
           
        ]
        
        # 添加一个哨兵段，确保最后一段能够正确绘制
        segments.append((screen_height, (0, 0, 0)))  # 使用黑色作为哨兵段的颜色

        # 绘制地板（分段式）
        for i, (threshold, color) in enumerate(segments[:-1]):
            start_y = max(screen_height // 2, threshold)
            end_y = min(screen_height, segments[i + 1][0])
            for y in range(start_y, end_y):
                pygame.draw.line(self.screen, color, (0, y), (screen_width, y))
        

        
        
            
        for x in range(self.screen.get_width()):
            ray_angle = (self.player_angle - HALF_FOV) + ((float(x) / self.screen.get_width()) * FOV)
            
            distance_to_wall = 0
            hit_wall = False
            is_edge = False
            
            
            while not hit_wall and distance_to_wall < MAX_RENDER_DISTANCE:
                
                vec_eye_x = math.sin(ray_angle)
                
                vec_eye_y = math.cos(ray_angle)
                
                test_x = int(self.bean[0][0] +0.5+ vec_eye_x * distance_to_wall)
                test_y = int(self.bean[0][1] +0.5+ vec_eye_y * distance_to_wall)
                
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
                        
                    break  
                    
                else:
                    distance_to_wall += 0.1
            
            if hit_wall:
                wall_height = self.screen.get_height() / max(distance_to_wall, 0.1)  
                wall_height = min(int(wall_height), self.screen.get_height())
                
                shade = self.get_shade(distance_to_wall, is_edge)
                
                top = (self.screen.get_height() - wall_height) // 2
                bottom = top + wall_height
                
                
                pygame.draw.line(self.screen, shade, (x, top), (x, bottom))
                
        
        
        self.draw_map(3)
        pygame.display.flip()

    def get_shade(self, distance_to_wall, is_edge):
        
        # if is_edge:
        #     return (200, 200, 0)  # 边缘颜色

        map_size = self.set['map_size'][0]
        if distance_to_wall <= map_size / 32:
            return (170, 80, 0)
        elif distance_to_wall <= map_size / 28:
            return(160, 70, 0)
        elif distance_to_wall <= map_size / 22:
            return (150, 60, 0)
        elif distance_to_wall <= map_size /18:
            return (140, 50, 0)
        elif distance_to_wall <= map_size / 14:
            return (130, 40, 0)
        elif distance_to_wall <= map_size / 10:
            return (120, 30, 0)  # 这个条件现在与上一个相同，可以合并或者调整以提供不同的颜色。
        else:
            return (110, 20, 0)  # 默认颜色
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
    #player_control(train_config)