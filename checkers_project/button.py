import pygame
from constants import BUTTON_COLOR, BUTTON_HOVER, WHITE

class Button:
    def __init__(self, x, y, width, height, text, font, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.hover = False
        self.font = font

    def draw(self, win):
        color = BUTTON_HOVER if self.hover else BUTTON_COLOR
        pygame.draw.rect(win, color, self.rect, border_radius=5)
        pygame.draw.rect(win, WHITE, self.rect, 2, border_radius=5)

        text_surf = self.font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        win.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.hover = self.rect.collidepoint(pos)

    def click(self, pos):
        if self.rect.collidepoint(pos) and self.action:
            self.action()