import pygame
from constants import SQUARE_SIZE, BLACK, GOLD, RED, WHITE

class Piece:
    PADDING = 15
    OUTLINE = 3

    def __init__(self, row, col, color):
        self.row = row
        self.col = col
        self.color = color
        self.king = False
        self.x = 0
        self.y = 0
        self.calc_pos()

    def calc_pos(self):
        self.x = SQUARE_SIZE * self.col + SQUARE_SIZE // 2
        self.y = SQUARE_SIZE * self.row + SQUARE_SIZE // 2

    def make_king(self):
        self.king = True

    def draw(self, win):
        radius = SQUARE_SIZE // 2 - self.PADDING
        pygame.draw.circle(win, BLACK, (self.x, self.y), radius + self.OUTLINE)
        pygame.draw.circle(win, self.color, (self.x, self.y), radius)

        if self.king:
            crown_radius = radius // 2.5
            pygame.draw.circle(win, GOLD, (self.x, self.y), crown_radius)
            pygame.draw.circle(win, BLACK, (self.x, self.y), crown_radius, 1)

    def draw_highlight(self, win):
        radius = SQUARE_SIZE // 2 - self.PADDING + self.OUTLINE
        pygame.draw.circle(win, GOLD, (self.x, self.y), radius, 5)

    def move(self, row, col):
        self.row = row
        self.col = col
        self.calc_pos()