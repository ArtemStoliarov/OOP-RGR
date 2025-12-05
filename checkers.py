import pygame

# --- КОНСТАНТИ ---
BOARD_WIDTH, BOARD_HEIGHT = 800, 800
SIDEBAR_WIDTH = 250
window_width = BOARD_WIDTH + SIDEBAR_WIDTH
window_height = BOARD_HEIGHT

ROWS, COLS = 8, 8
SQUARE_SIZE = BOARD_WIDTH // COLS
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

pygame.init()
pygame.font.init()
FONT = pygame.font.SysFont('Arial', FONT_SIZE, bold=True)
SMALL_FONT = pygame.font.SysFont('Arial', SMALL_FONT_SIZE, bold=True)
RULES_FONT = pygame.font.SysFont('Arial', 20)


# --- КЛАС КНОПКИ ---
class Button:
    def __init__(self, x, y, width, height, text, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.hover = False

    def draw(self, win):
        color = BUTTON_HOVER if self.hover else BUTTON_COLOR
        pygame.draw.rect(win, color, self.rect, border_radius=5)
        pygame.draw.rect(win, WHITE, self.rect, 2, border_radius=5)

        text_surf = FONT.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        win.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.hover = self.rect.collidepoint(pos)

    def click(self, pos):
        if self.rect.collidepoint(pos) and self.action:
            self.action()


# --- КЛАС ШАШКИ ---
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


# --- КЛАС ДОШКИ ---
class Board:
    def __init__(self):
        self.board = []
        self.red_left = self.white_left = 12
        self.last_move = None  # Зберігає координати (from_row, from_col, to_row, to_col)
        self.create_board()

    def create_board(self):
        for row in range(ROWS):
            self.board.append([])
            for col in range(COLS):
                if col % 2 == ((row + 1) % 2):
                    if row < 3:
                        self.board[row].append(Piece(row, col, RED))
                    elif row > 4:
                        self.board[row].append(Piece(row, col, WHITE))
                    else:
                        self.board[row].append(0)
                else:
                    self.board[row].append(0)

    def draw(self, win):
        win.fill(GREEN)
        square_num = 1
        for row in range(ROWS):
            for col in range(COLS):
                if row % 2 == 0:
                    if col % 2 == 0:
                        pygame.draw.rect(win, CREAM, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
                    else:
                        self.draw_number(win, square_num, col, row)
                        square_num += 1
                else:
                    if col % 2 != 0:
                        pygame.draw.rect(win, CREAM, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
                    else:
                        self.draw_number(win, square_num, col, row)
                        square_num += 1

        # Малюємо підсвітку останнього ходу (під шашками)
        self.draw_last_move(win)

        # Малюємо шашки
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0:
                    piece.draw(win)

    def draw_number(self, win, num, col, row):
        text = SMALL_FONT.render(str(num), True, (150, 100, 50))
        win.blit(text, (col * SQUARE_SIZE + 5, row * SQUARE_SIZE + 5))

    def draw_last_move(self, win):
        if self.last_move:
            from_row, from_col, to_row, to_col = self.last_move

            # Створюємо поверхню для напівпрозорості
            s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE))
            s.set_alpha(100)  # Прозорість (0-255)
            s.fill(LAST_MOVE_COLOR)

            win.blit(s, (from_col * SQUARE_SIZE, from_row * SQUARE_SIZE))
            win.blit(s, (to_col * SQUARE_SIZE, to_row * SQUARE_SIZE))

    def move(self, piece, row, col):
        self.last_move = (piece.row, piece.col, row, col)
        self.board[piece.row][piece.col], self.board[row][col] = self.board[row][col], self.board[piece.row][piece.col]
        piece.move(row, col)

        # БУЛО: if (row == ROWS - 1 and piece.color == WHITE_COLOR) or (row == 0 and piece.color == RED_COLOR):

        # СТАЛО: Білі стають дамками на горі (row 0), Червоні - внизу (ROWS - 1)
        if (row == 0 and piece.color == WHITE) or (row == ROWS - 1 and piece.color == RED):
            piece.make_king()

    def get_piece(self, row, col):
        return self.board[row][col]

    def remove(self, pieces):
        for piece in pieces:
            if piece != 0:
                self.board[piece.row][piece.col] = 0
                if piece.color == RED:
                    self.red_left -= 1
                else:
                    self.white_left -= 1

    def winner(self):
        if self.red_left <= 0:
            return "БІЛІ"
        elif self.white_left <= 0:
            return "ЧЕРВОНІ"
        return None

    def has_available_jumps(self, color):
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0 and piece.color == color:
                    moves = self.get_valid_moves(piece)
                    for move, skipped in moves.items():
                        if skipped:
                            return True
        return False

    def has_valid_moves(self, color):
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0 and piece.color == color:
                    valid_moves = self.get_valid_moves(piece)
                    if valid_moves:
                        return True
        return False

    def get_valid_moves(self, piece):
        moves = {}
        row = piece.row
        col = piece.col

        if piece.king:
            moves.update(self._get_king_moves(piece, row, col, -1, -1))
            moves.update(self._get_king_moves(piece, row, col, -1, 1))
            moves.update(self._get_king_moves(piece, row, col, 1, -1))
            moves.update(self._get_king_moves(piece, row, col, 1, 1))
        else:
            # Для звичайної шашки
            moves_rows = []
            if piece.color == RED:
                moves_rows = [1]
            else:
                moves_rows = [-1]

            for r_step in moves_rows:
                for c_step in [-1, 1]:
                    new_r = row + r_step
                    new_c = col + c_step
                    if 0 <= new_r < ROWS and 0 <= new_c < COLS:
                        if self.board[new_r][new_c] == 0:
                            moves[(new_r, new_c)] = []

            moves.update(self._get_pawn_captures(piece, row, col))

        return moves

    def _get_king_moves(self, piece, row, col, dr, dc):
        moves = {}
        cur_r, cur_c = row + dr, col + dc
        while 0 <= cur_r < ROWS and 0 <= cur_c < COLS:
            if self.board[cur_r][cur_c] == 0:
                moves[(cur_r, cur_c)] = []
            else:
                if self.board[cur_r][cur_c].color != piece.color:
                    next_r, next_c = cur_r + dr, cur_c + dc
                    skipped = [self.board[cur_r][cur_c]]
                    while 0 <= next_r < ROWS and 0 <= next_c < COLS:
                        if self.board[next_r][next_c] == 0:
                            moves[(next_r, next_c)] = skipped
                            next_r += dr
                            next_c += dc
                        else:
                            break
                break
            cur_r += dr
            cur_c += dc
        return moves

    def _get_pawn_captures(self, piece, row, col, skipped_base=[]):
        moves = {}
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for dr, dc in directions:
            mid_r, mid_c = row + dr, col + dc
            end_r, end_c = row + 2 * dr, col + 2 * dc

            if 0 <= end_r < ROWS and 0 <= end_c < COLS:
                mid_piece = self.board[mid_r][mid_c]
                end_piece = self.board[end_r][end_c]

                if mid_piece != 0 and mid_piece.color != piece.color and end_piece == 0:
                    captured = mid_piece
                    if captured in skipped_base:
                        continue

                    new_skipped = skipped_base + [captured]
                    moves[(end_r, end_c)] = new_skipped
                    moves.update(self._get_pawn_captures(piece, end_r, end_c, new_skipped))
        return moves


# --- КЛАС ГРИ ---
class Game:
    def __init__(self, win):
        self.win = win
        self.board = Board()
        self.turn = WHITE
        self.valid_moves = {}
        self.selected = None
        self.game_over = False
        self.winner_text = ""
        self.show_rules = False

        # Інтерфейс
        self.btn_resign = Button(BOARD_WIDTH + 25, 200, 200, 50, "ЗДАТИСЯ", self.resign)
        self.btn_rules = Button(BOARD_WIDTH + 25, 300, 200, 50, "ПРАВИЛА", self.toggle_rules)
        self.btn_restart = Button(BOARD_WIDTH + 25, 400, 200, 50, "РЕСТАРТ", self.reset)

    def update(self):
        # 1. Малюємо дошку
        self.board.draw(self.win)

        # 2. Підсвітка та ходи
        if self.selected:
            self.selected.draw_highlight(self.win)
        self.draw_valid_moves(self.valid_moves)

        # 3. Малюємо бічну панель
        self.draw_sidebar()

        # 4. Перевірка перемоги
        winner = self.check_win()
        if winner or self.game_over:
            self.game_over = True
            if not self.winner_text:
                self.winner_text = f"ПЕРЕМІГ: {winner}!"
            self.draw_game_over(self.winner_text)

        # 5. Вікно правил (якщо активне)
        if self.show_rules:
            self.draw_rules_overlay()

        pygame.display.update()

    def draw_sidebar(self):
        # Фон панелі
        sidebar_rect = pygame.Rect(BOARD_WIDTH, 0, SIDEBAR_WIDTH, BOARD_HEIGHT)
        pygame.draw.rect(self.win, GREY, sidebar_rect)
        pygame.draw.line(self.win, WHITE, (BOARD_WIDTH, 0), (BOARD_WIDTH, BOARD_HEIGHT), 2)

        # Текст чий хід
        turn_txt = "ЧЕРВОНІ" if self.turn == RED else "БІЛІ"
        label = FONT.render(f"ХІД: {turn_txt}", True, WHITE)
        self.win.blit(label, (BOARD_WIDTH + 20, 50))

        # Статистика
        info1 = SMALL_FONT.render(f"Червоні: {self.board.red_left}", True, RED)
        info2 = SMALL_FONT.render(f"Білі: {self.board.white_left}", True, WHITE)
        self.win.blit(info1, (BOARD_WIDTH + 20, 100))
        self.win.blit(info2, (BOARD_WIDTH + 20, 130))

        # Кнопки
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
        s = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT))
        s.set_alpha(230)
        s.fill(BLACK)
        self.win.blit(s, (0, 0))

        rules = [
            "ПРАВИЛА (Бразильські шашки):",
            "- Дошка 8x8, клітинки 1-32",
            "- Шашки ходять вперед на одну клітинку по діагоналі",
            "- Шашка, що дійшла до протилежного кінця дошки стає дамкою",
            "- Дамки ходять на всю діагональ.",
            "- Бити обов'язково максимальну кількість шашок",
            "- Можна бити назад",
            "",
            "Натисніть 'ПРАВИЛА' щоб закрити"
        ]

        start_y = 150
        for line in rules:
            txt = RULES_FONT.render(line, True, WHITE)
            self.win.blit(txt, (50, start_y))
            start_y += 40

    def toggle_rules(self):
        self.show_rules = not self.show_rules

    def resign(self):
        if not self.game_over:
            self.game_over = True
            loser = "ЧЕРВОНІ" if self.turn == RED else "БІЛІ"
            winner = "БІЛІ" if self.turn == RED else "ЧЕРВОНІ"
            self.winner_text = f"{loser} здалися. {winner} виграли!"

    def check_win(self):
        winner_by_count = self.board.winner()
        if winner_by_count:
            return winner_by_count

        if not self.board.has_valid_moves(self.turn):
            return "БІЛІ" if self.turn == RED else "ЧЕРВОНІ"

        return None

    def reset(self):
        self.board = Board()
        self.turn = RED
        self.valid_moves = {}
        self.selected = None
        self.game_over = False
        self.winner_text = ""
        self.show_rules = False

    def handle_click(self, pos):
        if self.show_rules:
            self.btn_rules.click(pos)
            return

        if pos[0] > BOARD_WIDTH:
            self.btn_resign.click(pos)
            self.btn_rules.click(pos)
            if self.game_over:
                self.btn_restart.click(pos)
            return

        if not self.game_over:
            row, col = get_row_col_from_mouse(pos)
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
            must_jump = self.board.has_available_jumps(self.turn)

            if must_jump:
                moves = {m: s for m, s in moves.items() if s}
                if not moves:
                    return False

            self.selected = piece
            self.valid_moves = moves
            return True

        return False

    def _move(self, row, col):
        piece = self.board.get_piece(row, col)
        if self.selected and piece == 0 and (row, col) in self.valid_moves:
            # 1. Робимо хід
            self.board.move(self.selected, row, col)
            skipped = self.valid_moves[(row, col)]

            # 2. Якщо було биття
            if skipped:
                self.board.remove(skipped)

                # --- ЛОГІКА МУЛЬТИ-СТРИБКА ---
                # Перевіряємо, чи можна бити далі з НОВОЇ позиції
                self.selected.move(row, col)  # Оновлюємо внутрішні координати шашки
                next_moves = self.board.get_valid_moves(self.selected)

                # Фільтруємо: залишаємо тільки биття
                next_captures = {m: s for m, s in next_moves.items() if s}

                if next_captures:
                    # Є продовження! Не міняємо хід, оновлюємо можливі ходи
                    self.valid_moves = next_captures
                    return True

                # Немає продовження - кінець ходу
                self.change_turn()
                self.selected = None
                return True

            # 3. Якщо це був звичайний тихий хід
            self.change_turn()
            self.selected = None
            return True

        return False

    def change_turn(self):
        self.valid_moves = {}
        if self.turn == WHITE:
            self.turn = RED
        else:
            self.turn = WHITE

    def draw_valid_moves(self, moves):
        for move in moves:
            row, col = move
            pygame.draw.circle(self.win, GOLD,
                               (col * SQUARE_SIZE + SQUARE_SIZE // 2,
                                row * SQUARE_SIZE + SQUARE_SIZE // 2), 15)

    def draw_game_over(self, text):
        s = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT))
        s.set_alpha(180)
        s.fill(BLACK)
        self.win.blit(s, (0, 0))

        words = text.split('.')
        y_offset = 0
        for line in words:
            if line.strip():
                txt = FONT.render(line.strip(), True, GOLD)
                rect = txt.get_rect(center=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2 + y_offset))
                self.win.blit(txt, rect)
                y_offset += 50


def get_row_col_from_mouse(pos):
    x, y = pos
    row = y // SQUARE_SIZE
    col = x // SQUARE_SIZE
    return row, col


def main():
    win = pygame.display.set_mode((window_width, window_height))
    pygame.display.set_caption('Бразильські Шашки')

    run = True
    clock = pygame.time.Clock()
    game = Game(win)

    while run:
        clock.tick(FPS)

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