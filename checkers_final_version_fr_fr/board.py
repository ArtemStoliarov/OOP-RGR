import pygame
from constants import Config
from piece import Piece


class Board:
    def __init__(self):
        self.cfg = Config()
        self.board = []
        self.red_left = self.white_left = 12
        self.last_move = None
        self.create_board()

    def create_board(self):
        for row in range(self.cfg.ROWS):
            self.board.append([])
            for col in range(self.cfg.COLS):
                if col % 2 == ((row + 1) % 2):
                    if row < 3:
                        self.board[row].append(Piece(row, col, self.cfg.RED))
                    elif row > 4:
                        self.board[row].append(Piece(row, col, self.cfg.WHITE))
                    else:
                        self.board[row].append(0)
                else:
                    self.board[row].append(0)

    def draw(self, win, small_font):
        win.fill(self.cfg.GREEN)
        square_num = 1
        for row in range(self.cfg.ROWS):
            for col in range(self.cfg.COLS):
                if (row % 2 == 0 and col % 2 == 0) or (row % 2 != 0 and col % 2 != 0):
                    pygame.draw.rect(win, self.cfg.CREAM,
                                     (col * self.cfg.SQUARE_SIZE, row * self.cfg.SQUARE_SIZE, self.cfg.SQUARE_SIZE,
                                      self.cfg.SQUARE_SIZE))
                else:
                    self.draw_number(win, square_num, col, row, small_font)
                    square_num += 1

        self.draw_last_move(win)
        for row in range(self.cfg.ROWS):
            for col in range(self.cfg.COLS):
                piece = self.board[row][col]
                if piece != 0:
                    piece.draw(win)

    def draw_number(self, win, num, col, row, font):
        text = font.render(str(num), True, (150, 100, 50))
        win.blit(text, (col * self.cfg.SQUARE_SIZE + 5, row * self.cfg.SQUARE_SIZE + 5))

    def draw_last_move(self, win):
        if self.last_move:
            from_row, from_col, to_row, to_col = self.last_move
            s = pygame.Surface((self.cfg.SQUARE_SIZE, self.cfg.SQUARE_SIZE))
            s.set_alpha(100)
            s.fill(self.cfg.LAST_MOVE_COLOR)
            win.blit(s, (from_col * self.cfg.SQUARE_SIZE, from_row * self.cfg.SQUARE_SIZE))
            win.blit(s, (to_col * self.cfg.SQUARE_SIZE, to_row * self.cfg.SQUARE_SIZE))

    def move(self, piece, row, col):
        self.last_move = (piece.row, piece.col, row, col)
        self.board[piece.row][piece.col], self.board[row][col] = self.board[row][col], self.board[piece.row][piece.col]
        piece.move(row, col)

        if (row == 0 and piece.color == self.cfg.WHITE) or (row == self.cfg.ROWS - 1 and piece.color == self.cfg.RED):
            piece.make_king()

    def get_piece(self, row, col):
        return self.board[row][col]

    def remove(self, pieces):
        for piece in pieces:
            if piece != 0:
                self.board[piece.row][piece.col] = 0
                if piece.color == self.cfg.RED:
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
        for row in range(self.cfg.ROWS):
            for col in range(self.cfg.COLS):
                piece = self.board[row][col]
                if piece != 0 and piece.color == color:
                    moves = self.get_valid_moves(piece)
                    for move, skipped in moves.items():
                        if skipped: return True
        return False

    def has_valid_moves(self, color):
        for row in range(self.cfg.ROWS):
            for col in range(self.cfg.COLS):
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

            captures = self._get_king_captures(piece, row, col)
            if captures:
                moves.update(captures)
        else:
            moves_rows = [1] if piece.color == self.cfg.RED else [-1]
            for r_step in moves_rows:
                for c_step in [-1, 1]:
                    new_r = row + r_step
                    new_c = col + c_step
                    if 0 <= new_r < self.cfg.ROWS and 0 <= new_c < self.cfg.COLS:
                        if self.board[new_r][new_c] == 0:
                            moves[(new_r, new_c)] = []

            captures = self._get_pawn_captures(piece, row, col)
            if captures:
                moves.update(captures)

        max_skipped = 0
        for move, skipped in moves.items():
            if len(skipped) > max_skipped:
                max_skipped = len(skipped)

        if max_skipped > 0:
            moves = {m: s for m, s in moves.items() if len(s) == max_skipped}

        return moves

    def _get_king_moves(self, piece, row, col, dr, dc):
        moves = {}
        cur_r, cur_c = row + dr, col + dc
        while 0 <= cur_r < self.cfg.ROWS and 0 <= cur_c < self.cfg.COLS:
            if self.board[cur_r][cur_c] == 0:
                moves[(cur_r, cur_c)] = []
            else:
                break
            cur_r += dr
            cur_c += dc
        return moves

    def _get_king_captures(self, piece, row, col, skipped_base=None):
        if skipped_base is None:
            skipped_base = []
        moves = {}
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for dr, dc in directions:
            cur_r, cur_c = row + dr, col + dc
            skipped_in_dir = None

            while 0 <= cur_r < self.cfg.ROWS and 0 <= cur_c < self.cfg.COLS:
                target_piece = self.board[cur_r][cur_c]

                if target_piece != 0:
                    if target_piece.color == piece.color or target_piece in skipped_base:
                        break
                    else:
                        if skipped_in_dir is None:
                            skipped_in_dir = target_piece
                        else:
                            break
                else:
                    if skipped_in_dir is not None:
                        new_skipped = skipped_base + [skipped_in_dir]

                        if (cur_r, cur_c) not in moves or len(new_skipped) > len(moves[(cur_r, cur_c)]):
                            moves[(cur_r, cur_c)] = new_skipped

                        further_captures = self._get_king_captures(piece, cur_r, cur_c, new_skipped)
                        for m, skipped in further_captures.items():
                            if m not in moves or len(skipped) > len(moves[m]):
                                moves[m] = skipped

                cur_r += dr
                cur_c += dc

        return moves

    def _get_pawn_captures(self, piece, row, col, skipped_base=None):
        if skipped_base is None: skipped_base = []
        moves = {}
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for dr, dc in directions:
            mid_r, mid_c = row + dr, col + dc
            end_r, end_c = row + 2 * dr, col + 2 * dc
            if 0 <= end_r < self.cfg.ROWS and 0 <= end_c < self.cfg.COLS:
                mid_piece = self.board[mid_r][mid_c]
                end_piece = self.board[end_r][end_c]
                if mid_piece != 0 and mid_piece.color != piece.color and end_piece == 0:
                    captured = mid_piece
                    if captured in skipped_base: continue
                    new_skipped = skipped_base + [captured]

                    if (end_r, end_c) not in moves or len(new_skipped) > len(moves[(end_r, end_c)]):
                        moves[(end_r, end_c)] = new_skipped

                    further_captures = self._get_pawn_captures(piece, end_r, end_c, new_skipped)
                    for m, skipped in further_captures.items():
                        if m not in moves or len(skipped) > len(moves[m]):
                            moves[m] = skipped
        return moves