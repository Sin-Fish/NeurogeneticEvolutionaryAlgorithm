import pygame
import numpy as np
import random

# 初始化Pygame
pygame.init()

# 定义常量
WIDTH, HEIGHT = 1400, 800
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE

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
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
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
        self.max_steps = 100 * self.score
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

    def step(self, action):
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
                self.max_steps = 100 * self.score
        
        self.bean.pop()
        
        self.animationIndex += 1 if self.animationIndex < 60 else -60
        if new_head in self.bean[1:] or ((self.steps >= self.max_steps or new_head in self.obstacles) and self.mode == 'train') :
            reward = -10
            done = True

        return reward, done

    def get_state(self):
        min_distance_food = self.food[0]
        second_min_distance_food = min_distance_food
        def get_food_distance(food):
            min_distance_food = self.food[0]
            second_min_distance_food = min_distance_food
            
            for food in self.food:
                if distance(food, self.bean[0]) < distance(min_distance_food, self.bean[0]):
                    second_min_distance_food = min_distance_food
                    min_distance_food = food
                return second_min_distance_food, min_distance_food
                     


        head = self.bean[0]
        point_l = ((head[0] - 1) % GRID_WIDTH, head[1])
        point_r = ((head[0] + 1) % GRID_WIDTH, head[1])
        point_u = (head[0], (head[1] - 1) % GRID_HEIGHT)
        point_d = (head[0], (head[1] + 1) % GRID_HEIGHT)

        dir_l = self.direction == (-1, 0)
        dir_r = self.direction == (1, 0)
        dir_u = self.direction == (0, -1)
        dir_d = self.direction == (0, 1)

        
        obstacle_l = point_l in self.obstacles
        obstacle_r = point_r in self.obstacles
        obstacle_u = point_u in self.obstacles
        obstacle_d = point_d in self.obstacles

        state = [
            # 危险直行
            (dir_l and self.is_collision(point_l)) or
            (dir_r and self.is_collision(point_r)) or
            (dir_u and self.is_collision(point_u)) or
            (dir_d and self.is_collision(point_d)),

            # 危险右转
            (dir_u and self.is_collision(point_l)) or
            (dir_d and self.is_collision(point_r)) or
            (dir_l and self.is_collision(point_d)) or
            (dir_r and self.is_collision(point_u)),

            # 危险左转
            (dir_d and self.is_collision(point_l)) or
            (dir_u and self.is_collision(point_r)) or
            (dir_r and self.is_collision(point_d)) or
            (dir_l and self.is_collision(point_u)),

            # 移动方向
            dir_l,
            dir_r,
            dir_u,
            dir_d,

            # 食物位置
            distance(head,min_distance_food),

            # 第二近食物位置
            distance(head,second_min_distance_food),

            # 障碍物位置
            obstacle_l,
            obstacle_r,
            obstacle_u,
            obstacle_d,

           
        ]
        return np.array(state, dtype=int)

    def is_collision(self, point):
        return point in self.bean or point[0] < 0 or point[0] >= GRID_WIDTH or point[1] < 0 or point[1] >= GRID_HEIGHT or point in self.obstacles

    def render3D(self,grid_size = 10):
        self.screen.fill(BLACK)
        
        pygame.draw.rect(self.screen, self.bean_color[0], (self.bean[0][0]*grid_size, self.bean[0][1]*grid_size, grid_size, grid_size))
        for food in self.food:
            pygame.draw.rect(self.screen, PINK, (food[0]*grid_size, food[1]*grid_size, grid_size, grid_size))
        #吃豆人嘴部动画
        x,y = self.bean[0][0]*grid_size+grid_size/4+self.direction[0]*grid_size/4,self.bean[0][1]*grid_size+grid_size/4+self.direction[1]*grid_size/4
        pygame.draw.rect(self.screen, BLACK if self.animationIndex % 2 == 0 else YELLOW, (x,y, grid_size/2, grid_size/2))
        
        for obstacle in self.obstacles:
            pygame.draw.rect(self.screen, ORINGE, (obstacle[0]*grid_size, obstacle[1]*grid_size, grid_size, grid_size))
        font = pygame.font.Font(None, 36)
        text = font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(text, (10, 10))

        pygame.display.flip()
        self.clock.tick(30)
    
if __name__ == '__main__':
    newmap = mapCreator({'algorithm': 'DFS', "map_size": (GRID_WIDTH, GRID_HEIGHT)})
    print(newmap.get_map())