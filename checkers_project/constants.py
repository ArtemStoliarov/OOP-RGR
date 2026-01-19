import pygame

# Розміри
BOARD_WIDTH, BOARD_HEIGHT = 800, 800
SIDEBAR_WIDTH = 250
WINDOW_WIDTH = BOARD_WIDTH + SIDEBAR_WIDTH
WINDOW_HEIGHT = BOARD_HEIGHT

ROWS, COLS = 8, 8
SQUARE_SIZE = BOARD_WIDTH // COLS

# Шрифти (ініціалізуються після pygame.init)
FONT_SIZE = 30
SMALL_FONT_SIZE = 22

# Кольори
RED = (200, 33, 0)
WHITE = (240, 240, 240)
BLACK = (0, 0, 0)
GREEN = (84, 136, 30)
GREY = (50, 50, 50)
BUTTON_COLOR = (70, 70, 70)
BUTTON_HOVER = (100, 100, 100)
LAST_MOVE_COLOR = (255, 255, 0)
CREAM = (240, 230, 140)
GOLD = (220, 200, 55)

FPS = 60

# Патерн Singleton для конфігурації
class Config:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
            cls._instance.debug_mode = False
        return cls._instance