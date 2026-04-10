import pygame
import random
import sys
from enum import Enum
from typing import List, Tuple

pygame.init()

# ==================== 游戏常量配置 ====================
WINDOW_WIDTH = 800          # 窗口宽度（像素）
WINDOW_HEIGHT = 600         # 窗口高度（像素）
GRID_SIZE = 20              # 每个格子的大小（像素）
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE    # 横向格子数
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE  # 纵向格子数

# 颜色定义 (R, G, B)
BLACK = (0, 0, 0)           # 背景色
GREEN = (0, 255, 0)         # 蛇头颜色
DARK_GREEN = (0, 200, 0)    # 蛇身颜色
RED = (255, 0, 0)           # 食物颜色
WHITE = (255, 255, 255)     # 文字颜色
GRAY = (128, 128, 128)      # 网格线颜色

FPS = 10                    # 游戏帧率，控制蛇的移动速度


class Direction(Enum):
    """方向枚举，存储各方向的坐标偏移量 (dx, dy)"""
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class GameState(Enum):
    """游戏状态枚举"""
    START = 1       # 开始界面
    PLAYING = 2     # 游戏进行中
    GAME_OVER = 3   # 游戏结束


class Snake:
    """
    蛇类，管理蛇的身体、移动和生长逻辑
    
    Attributes:
        body: 蛇身各段的坐标列表，索引0为蛇头
        direction: 当前移动方向
        next_direction: 下一帧将要移动的方向（用于防止快速反向）
        grow: 是否需要在下次移动时增长身体
    """
    
    def __init__(self):
        self.reset()

    def reset(self):
        """重置蛇到初始状态，放置在屏幕中央"""
        self.body: List[Tuple[int, int]] = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.grow = False

    def change_direction(self, new_direction: Direction):
        """
        改变蛇的移动方向，防止直接反向移动
        
        Args:
            new_direction: 玩家输入的新方向
        """
        opposite = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT
        }
        # 只有当新方向不是当前方向的反方向时才允许改变
        if opposite[new_direction] != self.direction:
            self.next_direction = new_direction

    def move(self) -> bool:
        """
        移动蛇一格，更新身体坐标
        
        Returns:
            bool: 移动是否成功（撞到自己的身体返回False）
        """
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        dx, dy = self.direction.value
        new_head = (head_x + dx, head_y + dy)

        # 检查是否撞到自己（新头部位置已在身体中）
        if new_head in self.body:
            return False

        # 将新头部插入身体列表前端
        self.body.insert(0, new_head)

        # 如果没有吃到食物，移除尾部；否则保持尾部实现增长
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False

        return True

    def grow_snake(self):
        """标记蛇需要在下次移动时增长身体"""
        self.grow = True

    def check_collision(self) -> bool:
        """
        检查蛇头是否撞墙
        
        Returns:
            bool: 撞墙返回True，否则返回False
        """
        head = self.body[0]
        if head[0] < 0 or head[0] >= GRID_WIDTH:
            return True
        if head[1] < 0 or head[1] >= GRID_HEIGHT:
            return True
        return False


class Food:
    """
    食物类，管理食物的位置生成
    
    Attributes:
        position: 食物在网格中的坐标 (x, y)
    """
    
    def __init__(self):
        self.position: Tuple[int, int] = (0, 0)

    def spawn(self, snake_body: List[Tuple[int, int]]):
        """
        在随机位置生成食物，确保不生成在蛇身体上
        
        Args:
            snake_body: 当前蛇身的所有坐标，用于碰撞检测
        """
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in snake_body:
                self.position = pos
                break


class Game:
    """
    游戏主类，负责游戏循环、事件处理、渲染等核心逻辑
    
    Attributes:
        screen: Pygame显示窗口
        clock: 游戏时钟，控制帧率
        snake: 蛇对象
        food: 食物对象
        score: 当前得分
        state: 当前游戏状态
    """
    
    def __init__(self):
        # 初始化显示窗口
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("贪吃蛇 Snake Game")
        
        # 初始化游戏时钟和字体
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)

        # 初始化游戏对象和状态
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.state = GameState.START

    def handle_events(self):
        """处理所有输入事件（键盘、窗口关闭等）"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                # 开始界面：空格键开始游戏
                if self.state == GameState.START:
                    if event.key == pygame.K_SPACE:
                        self.start_game()

                # 游戏进行中：方向键控制移动
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction(Direction.UP)
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction(Direction.DOWN)
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction(Direction.LEFT)
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction(Direction.RIGHT)

                # 游戏结束界面：空格键重新开始，ESC返回主菜单
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.start_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.START

    def start_game(self):
        """初始化新游戏，重置所有游戏状态"""
        self.snake.reset()
        self.score = 0
        self.food.spawn(self.snake.body)
        self.state = GameState.PLAYING

    def update(self):
        """更新游戏逻辑（移动、碰撞检测、得分等）"""
        if self.state != GameState.PLAYING:
            return

        # 移动蛇，如果撞到自己则游戏结束
        if not self.snake.move():
            self.state = GameState.GAME_OVER
            return

        # 检查撞墙
        if self.snake.check_collision():
            self.state = GameState.GAME_OVER
            return

        # 检查是否吃到食物
        if self.snake.body[0] == self.food.position:
            self.snake.grow_snake()
            self.score += 10
            self.food.spawn(self.snake.body)

    def draw_grid(self):
        """绘制背景网格线"""
        for x in range(0, WINDOW_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (WINDOW_WIDTH, y))

    def draw_snake(self):
        """绘制蛇的身体，蛇头使用亮绿色，身体使用暗绿色"""
        for i, segment in enumerate(self.snake.body):
            color = GREEN if i == 0 else DARK_GREEN
            rect = pygame.Rect(
                segment[0] * GRID_SIZE,
                segment[1] * GRID_SIZE,
                GRID_SIZE - 1,  # 减1留出间隙，形成网格效果
                GRID_SIZE - 1
            )
            pygame.draw.rect(self.screen, color, rect)

    def draw_food(self):
        """绘制食物（红色方块）"""
        rect = pygame.Rect(
            self.food.position[0] * GRID_SIZE,
            self.food.position[1] * GRID_SIZE,
            GRID_SIZE - 1,
            GRID_SIZE - 1
        )
        pygame.draw.rect(self.screen, RED, rect)

    def draw_score(self):
        """在左上角绘制当前得分"""
        score_text = self.font_small.render(f"得分: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

    def draw_start_screen(self):
        """绘制开始界面，显示标题和操作提示"""
        title = self.font_large.render("贪吃蛇", True, GREEN)
        subtitle = self.font_medium.render("按空格键开始游戏", True, WHITE)
        hint = self.font_small.render("使用方向键控制蛇的移动", True, GRAY)

        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 80))
        subtitle_rect = subtitle.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        hint_rect = hint.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 60))

        self.screen.blit(title, title_rect)
        self.screen.blit(subtitle, subtitle_rect)
        self.screen.blit(hint, hint_rect)

    def draw_game_over_screen(self):
        """绘制游戏结束界面，显示最终得分和操作选项"""
        game_over = self.font_large.render("游戏结束", True, RED)
        final_score = self.font_medium.render(f"最终得分: {self.score}", True, WHITE)
        restart = self.font_small.render("按空格键重新开始", True, GRAY)
        menu = self.font_small.render("按 ESC 返回主菜单", True, GRAY)

        game_over_rect = game_over.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 80))
        score_rect = final_score.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        restart_rect = restart.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 60))
        menu_rect = menu.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 100))

        self.screen.blit(game_over, game_over_rect)
        self.screen.blit(final_score, score_rect)
        self.screen.blit(restart, restart_rect)
        self.screen.blit(menu, menu_rect)

    def draw(self):
        """主绘制函数，根据当前状态渲染对应画面"""
        self.screen.fill(BLACK)

        if self.state == GameState.START:
            self.draw_start_screen()
        elif self.state == GameState.PLAYING:
            self.draw_grid()
            self.draw_food()
            self.draw_snake()
            self.draw_score()
        elif self.state == GameState.GAME_OVER:
            self.draw_grid()
            self.draw_food()
            self.draw_snake()
            self.draw_score()
            self.draw_game_over_screen()

        pygame.display.flip()

    def run(self):
        """主游戏循环"""
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = Game()
    game.run()
