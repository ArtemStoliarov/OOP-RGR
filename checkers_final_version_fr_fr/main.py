import pygame
from constants import Config
from game import Game

def main():
    pygame.init()

    cfg = Config()

    win = pygame.display.set_mode((cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT))
    pygame.display.set_caption('Бразильські Шашки')

    run = True
    clock = pygame.time.Clock()
    game = Game(win)

    while run:
        clock.tick(cfg.FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                game.handle_click(pos)

        game.update()

    pygame.quit()


if __name__ == '__main__':
    main()