import pygame
from constants import Config
from board import Board
from button import Button

class Game:
    def __init__(self, win):
        self.cfg = Config()
        self.win = win
        self.board = Board()
        self.turn = self.cfg.WHITE
        self.valid_moves = {}
        self.selected = None
        self.game_over = False
        self.winner_text = ""
        self.show_rules = False

        self.font = pygame.font.SysFont('Arial', self.cfg.FONT_SIZE, bold=True)
        self.small_font = pygame.font.SysFont('Arial', self.cfg.SMALL_FONT_SIZE, bold=True)
        self.rules_font = pygame.font.SysFont('Arial', 20)

        self.btn_resign = Button(self.cfg.BOARD_WIDTH + 25, 200, 200, 50, "ЗДАТИСЯ", self.font, self.resign)
        self.btn_rules = Button(self.cfg.BOARD_WIDTH + 25, 300, 200, 50, "ПРАВИЛА", self.font, self.toggle_rules)
        self.btn_restart = Button(self.cfg.BOARD_WIDTH + 25, 400, 200, 50, "РЕСТАРТ", self.font, self.reset)

    def update(self):
        self.board.draw(self.win, self.small_font)
        if self.selected:
            self.selected.draw_highlight(self.win)
        self.draw_valid_moves(self.valid_moves)
        self.draw_sidebar()

        winner = self.check_win()
        if winner or self.game_over:
            self.game_over = True
            if not self.winner_text:
                self.winner_text = f"ПЕРЕМІГ: {winner}!"
            self.draw_game_over(self.winner_text)

        if self.show_rules:
            self.draw_rules_overlay()
        pygame.display.update()

    def draw_sidebar(self):
        sidebar_rect = pygame.Rect(self.cfg.BOARD_WIDTH, 0, self.cfg.SIDEBAR_WIDTH, self.cfg.BOARD_HEIGHT)
        pygame.draw.rect(self.win, self.cfg.GREY, sidebar_rect)
        pygame.draw.line(self.win, self.cfg.WHITE, (self.cfg.BOARD_WIDTH, 0), (self.cfg.BOARD_WIDTH, self.cfg.BOARD_HEIGHT), 2)

        turn_txt = "ЧЕРВОНІ" if self.turn == self.cfg.RED else "БІЛІ"
        label = self.font.render(f"ХІД: {turn_txt}", True, self.cfg.WHITE)
        self.win.blit(label, (self.cfg.BOARD_WIDTH + 20, 50))

        info1 = self.small_font.render(f"Червоні: {self.board.red_left}", True, self.cfg.RED)
        info2 = self.small_font.render(f"Білі: {self.board.white_left}", True, self.cfg.WHITE)
        self.win.blit(info1, (self.cfg.BOARD_WIDTH + 20, 100))
        self.win.blit(info2, (self.cfg.BOARD_WIDTH + 20, 130))

        pos = pygame.mouse.get_pos()
        self.btn_resign.check_hover(pos)
        self.btn_rules.check_hover(pos)
        self.btn_restart.check_hover(pos)

        if not self.game_over:
            self.btn_resign.draw(self.win)
        else:
            self.btn_restart.draw(self.win)
        self.btn_rules.draw(self.win)

    def draw_rules_overlay(self):
        s = pygame.Surface((self.cfg.BOARD_WIDTH, self.cfg.BOARD_HEIGHT))
        s.set_alpha(230)
        s.fill(self.cfg.BLACK)
        self.win.blit(s, (0, 0))
        rules = [
            "ПРАВИЛА (Бразильські шашки):", "- Дошка 8x8, клітинки 1-32", "- Шашки ходять вперед на одну клітинку",
            "- Шашка, що дійшла до кінця, стає дамкою", "- Дамки ходять на всю діагональ",
            "- Бити обов'язково", "- Можна бити назад", "", "Натисніть 'ПРАВИЛА' щоб закрити"
        ]
        start_y = 150
        for line in rules:
            txt = self.rules_font.render(line, True, self.cfg.WHITE)
            self.win.blit(txt, (50, start_y))
            start_y += 40

    def toggle_rules(self):
        self.show_rules = not self.show_rules

    def resign(self):
        if not self.game_over:
            self.game_over = True
            loser = "ЧЕРВОНІ" if self.turn == self.cfg.RED else "БІЛІ"
            winner = "БІЛІ" if self.turn == self.cfg.RED else "ЧЕРВОНІ"
            self.winner_text = f"{loser} здалися. {winner} виграли!"

    def check_win(self):
        winner_by_count = self.board.winner()
        if winner_by_count: return winner_by_count
        if not self.board.has_valid_moves(self.turn):
            return "БІЛІ" if self.turn == self.cfg.RED else "ЧЕРВОНІ"
        return None

    def reset(self):
        self.board = Board()
        self.turn = self.cfg.RED
        self.valid_moves = {}
        self.selected = None
        self.game_over = False
        self.winner_text = ""
        self.show_rules = False

    def handle_click(self, pos):
        if self.show_rules:
            self.btn_rules.click(pos)
            return
        if pos[0] > self.cfg.BOARD_WIDTH:
            self.btn_resign.click(pos)
            self.btn_rules.click(pos)
            if self.game_over: self.btn_restart.click(pos)
            return
        if not self.game_over:
            row, col = pos[1] // self.cfg.SQUARE_SIZE, pos[0] // self.cfg.SQUARE_SIZE
            self.select(row, col)

    def select(self, row, col):
        if self.game_over: return
        if self.selected:
            result = self._move(row, col)
            if not result:
                self.selected = None
                self.select(row, col)

        piece = self.board.get_piece(row, col)
        if piece != 0 and piece.color == self.turn:
            moves = self.board.get_valid_moves(piece)
            if self.board.has_available_jumps(self.turn):
                moves = {m: s for m, s in moves.items() if s}
                if not moves: return False
            self.selected = piece
            self.valid_moves = moves
            return True
        return False

    def _move(self, row, col):
        piece = self.board.get_piece(row, col)
        if self.selected and piece == 0 and (row, col) in self.valid_moves:
            self.board.move(self.selected, row, col)
            skipped = self.valid_moves[(row, col)]
            if skipped:
                self.board.remove(skipped)
                self.selected.move(row, col)
                next_captures = {m: s for m, s in self.board.get_valid_moves(self.selected).items() if s}
                if next_captures:
                    self.valid_moves = next_captures
                    return True
                self.change_turn()
                self.selected = None
                return True
            self.change_turn()
            self.selected = None
            return True
        return False

    def change_turn(self):
        self.valid_moves = {}
        self.turn = self.cfg.RED if self.turn == self.cfg.WHITE else self.cfg.WHITE

    def draw_valid_moves(self, moves):
        for move in moves:
            row, col = move
            pygame.draw.circle(self.win, self.cfg.GOLD,
                               (col * self.cfg.SQUARE_SIZE + self.cfg.SQUARE_SIZE // 2, row * self.cfg.SQUARE_SIZE + self.cfg.SQUARE_SIZE // 2), 15)

    def draw_game_over(self, text):
        s = pygame.Surface((self.cfg.BOARD_WIDTH, self.cfg.BOARD_HEIGHT))
        s.set_alpha(180)
        s.fill(self.cfg.BLACK)
        self.win.blit(s, (0, 0))
        words = text.split('.')
        y_offset = 0
        for line in words:
            if line.strip():
                txt = self.font.render(line.strip(), True, self.cfg.GOLD)
                rect = txt.get_rect(center=(self.cfg.BOARD_WIDTH // 2, self.cfg.BOARD_HEIGHT // 2 + y_offset))
                self.win.blit(txt, rect)
                y_offset += 50