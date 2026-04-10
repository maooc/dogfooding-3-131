import pygame
import random
import sys
from enum import Enum
from collections import deque

class GameState(Enum):
    WAITING = 1
    PLAYING = 2
    GAME_OVER = 3

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

class Snake:
    def __init__(self, grid_width, grid_height, cell_size):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.cell_size = cell_size
        self.reset()
    
    def reset(self):
        center_x = self.grid_width // 2
        center_y = self.grid_height // 2
        self.body = deque([(center_x, center_y)])
        self.direction = Direction.RIGHT
        self.grow_pending = False
    
    def get_head(self):
        return self.body[0]
    
    def move(self):
        head_x, head_y = self.get_head()
        dx, dy = self.direction.value
        new_head = (head_x + dx, head_y + dy)
        
        self.body.appendleft(new_head)
        
        if not self.grow_pending:
            self.body.pop()
        else:
            self.grow_pending = False
    
    def grow(self):
        self.grow_pending = True
    
    def set_direction(self, new_direction):
        dx, dy = self.direction.value
        new_dx, new_dy = new_direction.value
        
        if (dx, dy) != (-new_dx, -new_dy):
            self.direction = new_direction
    
    def check_collision(self):
        head = self.get_head()
        
        if head[0] < 0 or head[0] >= self.grid_width:
            return True
        if head[1] < 0 or head[1] >= self.grid_height:
            return True
        
        if head in list(self.body)[1:]:
            return True
        
        return False
    
    def draw(self, screen):
        for i, (x, y) in enumerate(self.body):
            rect = pygame.Rect(
                x * self.cell_size,
                y * self.cell_size,
                self.cell_size - 1,
                self.cell_size - 1
            )
            color = (0, 200, 0) if i == 0 else (0, 150, 0)
            pygame.draw.rect(screen, color, rect, border_radius=3)

class Food:
    def __init__(self, grid_width, grid_height, cell_size):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.cell_size = cell_size
        self.position = None
    
    def spawn(self, snake_body):
        available_positions = []
        for x in range(self.grid_width):
            for y in range(self.grid_height):
                if (x, y) not in snake_body:
                    available_positions.append((x, y))
        
        if available_positions:
            self.position = random.choice(available_positions)
        else:
            self.position = None
    
    def draw(self, screen):
        if self.position:
            x, y = self.position
            rect = pygame.Rect(
                x * self.cell_size,
                y * self.cell_size,
                self.cell_size - 1,
                self.cell_size - 1
            )
            pygame.draw.rect(screen, (255, 50, 50), rect, border_radius=5)

class Game:
    def __init__(self):
        pygame.init()
        
        self.cell_size = 20
        self.grid_width = 30
        self.grid_height = 20
        self.screen_width = self.grid_width * self.cell_size
        self.screen_height = self.grid_height * self.cell_size
        
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("贪吃蛇游戏")
        
        self.clock = pygame.time.Clock()
        self.fps = 10
        
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 28)
        
        self.snake = Snake(self.grid_width, self.grid_height, self.cell_size)
        self.food = Food(self.grid_width, self.grid_height, self.cell_size)
        
        self.state = GameState.WAITING
        self.score = 0
        self.high_score = 0
        
        self.food.spawn(self.snake.body)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.WAITING:
                    if event.key == pygame.K_SPACE:
                        self.start_game()
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.snake.set_direction(Direction.UP)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.snake.set_direction(Direction.DOWN)
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        self.snake.set_direction(Direction.LEFT)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        self.snake.set_direction(Direction.RIGHT)
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.start_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.WAITING
        
        return True
    
    def start_game(self):
        self.snake.reset()
        self.food.spawn(self.snake.body)
        self.score = 0
        self.state = GameState.PLAYING
    
    def update(self):
        if self.state != GameState.PLAYING:
            return
        
        self.snake.move()
        
        if self.snake.check_collision():
            self.state = GameState.GAME_OVER
            if self.score > self.high_score:
                self.high_score = self.score
            return
        
        if self.snake.get_head() == self.food.position:
            self.snake.grow()
            self.score += 10
            self.food.spawn(self.snake.body)
    
    def draw(self):
        self.screen.fill((30, 30, 50))
        
        for x in range(0, self.screen_width, self.cell_size):
            pygame.draw.line(self.screen, (40, 40, 60), (x, 0), (x, self.screen_height))
        for y in range(0, self.screen_height, self.cell_size):
            pygame.draw.line(self.screen, (40, 40, 60), (0, y), (self.screen_width, y))
        
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        
        score_text = self.font_small.render(f"分数: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 10))
        
        if self.state == GameState.WAITING:
            self.draw_centered_text("贪吃蛇游戏", self.font_large, self.screen_height // 2 - 60)
            self.draw_centered_text("按 空格键 开始游戏", self.font_medium, self.screen_height // 2)
            self.draw_centered_text("使用 方向键 或 WASD 控制移动", self.font_small, self.screen_height // 2 + 40)
            if self.high_score > 0:
                self.draw_centered_text(f"最高分: {self.high_score}", self.font_small, self.screen_height // 2 + 80)
        
        elif self.state == GameState.GAME_OVER:
            overlay = pygame.Surface((self.screen_width, self.screen_height))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            self.draw_centered_text("游戏结束!", self.font_large, self.screen_height // 2 - 60)
            self.draw_centered_text(f"最终分数: {self.score}", self.font_medium, self.screen_height // 2 - 10)
            if self.score == self.high_score and self.score > 0:
                self.draw_centered_text("新纪录!", self.font_medium, self.screen_height // 2 + 30, (255, 215, 0))
            self.draw_centered_text("按 空格键 重新开始", self.font_small, self.screen_height // 2 + 70)
            self.draw_centered_text("按 ESC 返回主菜单", self.font_small, self.screen_height // 2 + 100)
        
        pygame.display.flip()
    
    def draw_centered_text(self, text, font, y, color=(255, 255, 255)):
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(center=(self.screen_width // 2, y))
        self.screen.blit(text_surface, text_rect)
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.fps)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
