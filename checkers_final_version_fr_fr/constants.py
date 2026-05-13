import pygame


#Singleton
class Config:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
            cls._init_config(cls._instance)
        return cls._instance

    @staticmethod
    def _init_config(instance):
        # Розміри
        instance.BOARD_WIDTH, instance.BOARD_HEIGHT = 800, 800
        instance.SIDEBAR_WIDTH = 250
        instance.WINDOW_WIDTH = instance.BOARD_WIDTH + instance.SIDEBAR_WIDTH
        instance.WINDOW_HEIGHT = instance.BOARD_HEIGHT

        # Клітинки
        instance.ROWS, instance.COLS = 8, 8
        instance.SQUARE_SIZE = instance.BOARD_WIDTH // instance.COLS

        # Шрифти
        instance.FONT_SIZE = 30
        instance.SMALL_FONT_SIZE = 22

        # Відступи
        instance.PADDING = 15
        instance.OUTLINE = 3

        # Кольори
        instance.RED = (200, 33, 0)
        instance.WHITE = (240, 240, 240)
        instance.BLACK = (0, 0, 0)
        instance.GREEN = (84, 136, 30)
        instance.GREY = (50, 50, 50)
        instance.BUTTON_COLOR = (70, 70, 70)
        instance.BUTTON_HOVER = (100, 100, 100)
        instance.LAST_MOVE_COLOR = (255, 255, 0)
        instance.CREAM = (240, 230, 140)
        instance.GOLD = (220, 200, 55)

        instance.FPS = 60
        instance.DEBUG_MODE = False