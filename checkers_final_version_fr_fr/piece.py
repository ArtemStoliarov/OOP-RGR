import pygame
from constants import Config

class Piece:
    def __init__(self, row, col, color):
        self.cfg = Config()
        self.row = row
        self.col = col
        self.color = color
        self.king = False
        self.x = 0
        self.y = 0
        self.calc_pos()

    def calc_pos(self):
        self.x = self.cfg.SQUARE_SIZE * self.col + self.cfg.SQUARE_SIZE // 2
        self.y = self.cfg.SQUARE_SIZE * self.row + self.cfg.SQUARE_SIZE // 2

    def make_king(self):
        self.king = True

    def draw(self, win):
        radius = self.cfg.SQUARE_SIZE // 2 - 15 # PADDING
        pygame.draw.circle(win, self.cfg.BLACK, (self.x, self.y), radius + 3) # OUTLINE
        pygame.draw.circle(win, self.color, (self.x, self.y), radius)

        if self.king:
            crown_radius = radius // 2.5
            pygame.draw.circle(win, self.cfg.GOLD, (self.x, self.y), crown_radius)

    def draw_highlight(self, win):
        radius = self.cfg.SQUARE_SIZE // 2 -  self.cfg.PADDING +  self.cfg.OUTLINE
        pygame.draw.circle(win,  self.cfg.GOLD, (self.x, self.y), radius, 5)

    def move(self, row, col):
        self.row = row
        self.col = col
        self.calc_pos()