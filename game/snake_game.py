import pygame
import numpy as np
import random





WIDTH, HEIGHT = 1400, 800
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE


BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
ORINGE = (255, 100, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (30, 30, 200)
PINK = (255, 192, 203)
SKYBLUE = (135, 206, 235)
HEAD_COLOR = BLUE

class SnakeGame:
    def __init__(self,map = {
           'bar': False,
           'oddBar':False,
           'randomBlock':False,
           'obstacles_count':10,
           'rainbow_color':False,
           }):
        self.map=map
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("AI Snake")
        self.clock = pygame.time.Clock()
       
        self.reset()

    
    def reset(self):
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
        if self.map['rainbow_color']:
            self.snake_color = [(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))]
        else:
            self.snake_color = [BLUE]

        self.obstacles = self.place_obstacles(self.map['obstacles_count'])
        self.food = self.place_food()
        self.score = 0
        self.steps = 0
        self.max_steps = 100 * len(self.snake)
    def place_obstacles(self, count):
        obstacles = set() 
        while len(obstacles) < count and self.map['randomBlock']:
            obstacle = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            obstacles = self.check_and_add_obstacles(obstacle,obstacles)
        if self.map['bar']:
            for i in range(GRID_WIDTH-1):
                if i%2 and self.map['oddBar'] :
                    continue
                obstacle = (i, 0)
                obstacles = self.check_and_add_obstacles(obstacle,obstacles)
                obstacle = (i, GRID_HEIGHT-1)
                obstacles = self.check_and_add_obstacles(obstacle,obstacles)
            for i in range(GRID_HEIGHT-1):
                if i % 2 and self.map['oddBar'] :
                    continue
                obstacle = (0, i)
                obstacles = self.check_and_add_obstacles(obstacle,obstacles)
                obstacle = (GRID_WIDTH-1, i)
                obstacles = self.check_and_add_obstacles(obstacle,obstacles)
            obstacle = (GRID_WIDTH-1, GRID_HEIGHT-1)
            obstacles = self.check_and_add_obstacles(obstacle,obstacles)
       
        return list(obstacles)
    def check_and_add_obstacles(self,obstacle,obstacles):
        if obstacle not in self.snake :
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
            
            if food not in self.snake and food not in self.obstacles and count >= 2:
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

        # if action == 1:
        #     self.direction = (-self.direction[1], self.direction[0])
        # elif action == 0:
        #     self.direction = (self.direction[1], -self.direction[0])
        
        new_head = ((self.snake[0][0] + self.direction[0]) % GRID_WIDTH,
                    (self.snake[0][1] + self.direction[1]) % GRID_HEIGHT)

        self.snake.insert(0, new_head)

        self.steps += 1
        reward = 0
        done = False
        def ColorNormalization(color = (),changeNum = ()):
            newColor=[0]*3
            for i in range(3):
                newColor[i]=changeNum[i]+color[i]
                if newColor[i]>255:
                    newColor[i] = 255-(newColor[i]-255)
                elif newColor[i]<0:
                    newColor[i] = -newColor[i]
            return tuple(newColor)
        if new_head == self.food:
            self.score += 1
            def choose_color():
                if self.map['rainbow_color']:
                    count = len(self.snake_color)-1
                    colorChange = 10
                    color=ColorNormalization(self.snake_color[count],(random.randint(-colorChange, colorChange),random.randint(-colorChange, colorChange),random.randint(-colorChange, colorChange)))
                    return color
                else:
                    return (SKYBLUE)
            color = choose_color()
            self.snake_color.append(color)
                
            self.food = self.place_food()
            reward = 10
            self.max_steps = 100 * len(self.snake)
        else:
            self.snake.pop()

        if new_head in self.snake[1:] or self.steps >= self.max_steps or new_head in self.obstacles:
            
            # if new_head in self.obstacles:
            #     print("Game Over! You hit an obstacle!")
            # elif self.steps >= self.max_steps:
            #     print("Game Over! You ran out of time!")
            # else:
            #     print("Game Over! You ate yourself!")
            reward = -10
            done = True

        return reward, done

    def get_state(self):
        
        head = self.snake[0]
        point_l = ((head[0] - 1) % GRID_WIDTH, head[1])
        point_r = ((head[0] + 1) % GRID_WIDTH, head[1])
        point_u = (head[0], (head[1] - 1) % GRID_HEIGHT)
        point_d = (head[0], (head[1] + 1) % GRID_HEIGHT)

        dir_l = self.direction == (-1, 0)
        dir_r = self.direction == (1, 0)
        dir_u = self.direction == (0, -1)
        dir_d = self.direction == (0, 1)

        body_l = point_d in self.snake[1:]
        body_r = point_u in self.snake[1:]
        body_u = point_r in self.snake[1:]
        body_d = point_l in self.snake[1:]
        # 检查障碍物是否在附近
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
            self.food[0] < head[0],
            self.food[0] > head[0],
            self.food[1] < head[1],
            self.food[1] > head[1],

            # 障碍物位置
            obstacle_l,
            obstacle_r,
            obstacle_u,
            obstacle_d,

            # 身体位置
            body_l,
            body_r,
            body_u, 
            body_d,
        ]
        return np.array(state, dtype=int)

    def is_collision(self, point):
        return point in self.snake or point[0] < 0 or point[0] >= GRID_WIDTH or point[1] < 0 or point[1] >= GRID_HEIGHT or point in self.obstacles

    def render(self):
        self.screen.fill(BLACK)

        for segment, color in zip(self.snake, self.snake_color):
            pygame.draw.rect(self.screen, color, (segment[0]*GRID_SIZE, segment[1]*GRID_SIZE, GRID_SIZE, GRID_SIZE))

        pygame.draw.rect(self.screen, PINK, (self.food[0]*GRID_SIZE, self.food[1]*GRID_SIZE, GRID_SIZE, GRID_SIZE))
        for obstacle in self.obstacles:
            pygame.draw.rect(self.screen, ORINGE, (obstacle[0]*GRID_SIZE, obstacle[1]*GRID_SIZE, GRID_SIZE, GRID_SIZE))
        font = pygame.font.Font(None, 36)
        text = font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(text, (10, 10))

        pygame.display.flip()
        self.clock.tick(30)