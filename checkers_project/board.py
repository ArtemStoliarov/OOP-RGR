import pygame
from constants import ROWS, COLS, SQUARE_SIZE, RED, WHITE, CREAM, GREEN, LAST_MOVE_COLOR
from piece import Piece

class Board:
    def __init__(self):
        self.board = []
        self.red_left = self.white_left = 12
        self.last_move = None
        self.create_board()

    def create_board(self):
        # Патерн Factory Method (створення фігур)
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

    def draw(self, win, small_font):
        win.fill(GREEN)
        square_num = 1
        for row in range(ROWS):
            for col in range(COLS):
                if (row % 2 == 0 and col % 2 == 0) or (row % 2 != 0 and col % 2 != 0):
                     pygame.draw.rect(win, CREAM, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
                else:
                     self.draw_number(win, square_num, col, row, small_font)
                     square_num += 1

        self.draw_last_move(win)
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0:
                    piece.draw(win)

    def draw_number(self, win, num, col, row, font):
        text = font.render(str(num), True, (150, 100, 50))
        win.blit(text, (col * SQUARE_SIZE + 5, row * SQUARE_SIZE + 5))

    def draw_last_move(self, win):
        if self.last_move:
            from_row, from_col, to_row, to_col = self.last_move
            s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE))
            s.set_alpha(100)
            s.fill(LAST_MOVE_COLOR)
            win.blit(s, (from_col * SQUARE_SIZE, from_row * SQUARE_SIZE))
            win.blit(s, (to_col * SQUARE_SIZE, to_row * SQUARE_SIZE))

    def move(self, piece, row, col):
        self.last_move = (piece.row, piece.col, row, col)
        self.board[piece.row][piece.col], self.board[row][col] = self.board[row][col], self.board[piece.row][piece.col]
        piece.move(row, col)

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
        if self.red_left <= 0: return "БІЛІ"
        elif self.white_left <= 0: return "ЧЕРВОНІ"
        return None

    def has_available_jumps(self, color):
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0 and piece.color == color:
                    moves = self.get_valid_moves(piece)
                    for move, skipped in moves.items():
                        if skipped: return True
        return False

    def has_valid_moves(self, color):
         for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0 and piece.color == color:
                    if self.get_valid_moves(piece): return True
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
            moves_rows = [1] if piece.color == RED else [-1]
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
                        else: break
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
                    if captured in skipped_base: continue
                    new_skipped = skipped_base + [captured]
                    moves[(end_r, end_c)] = new_skipped
                    moves.update(self._get_pawn_captures(piece, end_r, end_c, new_skipped))
        return moves